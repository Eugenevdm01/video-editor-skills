#!/usr/bin/env python3
"""Dry-run or schedule approved video Reels through HighLevel / GoHighLevel Social Planner.

The script requires a public MP4 URL. Use `your file host (S3, R2, Dropbox direct link, etc.) <video.mp4>` first when needed.
It defaults to dry-run. Add `--live` only after explicit approval.
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

GHL_KEY = os.getenv("GHL_KEY", "")
GHL_LOC_ID = os.getenv("GHL_LOC_ID", "")
GHL_USER_ID = os.getenv("GHL_USER_ID", "")
BASE_URL = "https://services.leadconnectorhq.com/social-media-posting"
HEADERS = {
    "Authorization": f"Bearer {GHL_KEY}",
    "Version": "2021-07-28",
    "Content-Type": "application/json",
}
VIDEO_PLATFORMS = {"facebook", "instagram", "tiktok", "youtube", "linkedin", "twitter"}


def load_caption(caption: str | None, handoff_json: str | None) -> str:
    if caption:
        return caption.strip()
    if not handoff_json:
        raise SystemExit("Provide --caption or --handoff-json.")
    data = json.loads(Path(handoff_json).read_text(encoding="utf-8"))
    text = data.get("caption", "").strip()
    hashtags = " ".join(data.get("hashtags", []))
    return f"{text}\n\n{hashtags}".strip()


def get_accounts() -> list[dict]:
    if not (GHL_KEY and GHL_LOC_ID and GHL_USER_ID):
        raise SystemExit("Set GHL_KEY, GHL_LOC_ID and GHL_USER_ID environment variables (see skills/highlevel-social-planner).")
    if not GHL_KEY:
        raise SystemExit("GHL_KEY environment variable is required for HighLevel publishing.")
    response = requests.get(f"{BASE_URL}/{GHL_LOC_ID}/accounts", headers=HEADERS, timeout=20)
    response.raise_for_status()
    data = response.json()
    results = data.get("results", {})
    accounts = results.get("accounts", []) if isinstance(results, dict) else results
    now = datetime.now(timezone.utc)
    active: list[dict] = []
    for account in accounts:
        platform = account.get("platform", "").lower()
        if platform not in VIDEO_PLATFORMS:
            continue
        expire = account.get("expire")
        if expire:
            try:
                if datetime.fromisoformat(expire.replace("Z", "+00:00")) < now:
                    continue
            except Exception:
                pass
        active.append(account)
    return active


def matches(account: dict, target: str) -> bool:
    needle = target.lower()
    return needle in account.get("name", "").lower() or needle in account.get("platform", "").lower() or needle in account.get("id", "").lower()


def build_payload(account: dict, caption: str, video_url: str, schedule_date: str, post_type: str) -> dict:
    payload = {
        "accountIds": [account.get("id")],
        "type": post_type,
        "userId": GHL_USER_ID,
        "createdBy": GHL_USER_ID,
        "status": "scheduled",
        "scheduleDate": schedule_date,
        "summary": caption,
        "media": [{"url": video_url, "type": "video/mp4"}],
    }
    if account.get("platform", "").lower() == "tiktok":
        payload["tiktokPostDetails"] = {"privacyLevel": "PUBLIC_TO_EVERYONE", "enableComment": True, "enableDuet": False}
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Schedule approved Reels through HighLevel (GHL) Social Planner.")
    parser.add_argument("--video-url", required=True)
    parser.add_argument("--caption")
    parser.add_argument("--handoff-json")
    parser.add_argument("--target", action="append", required=True, help="Channel/platform filter. Repeat for multiple targets.")
    parser.add_argument("--minutes-ahead", type=int, default=60, help="Use at least 60 minutes to avoid HighLevel future-date rejection.")
    parser.add_argument("--type", default="reel", choices=["reel", "post", "story"])
    parser.add_argument("--live", action="store_true", help="Actually schedule. Without this flag, output is dry-run only.")
    parser.add_argument("--out", default="highlevel_reel_result.json")
    args = parser.parse_args()

    caption = load_caption(args.caption, args.handoff_json)
    accounts = get_accounts()
    selected = [account for account in accounts if any(matches(account, target) for target in args.target)]
    if not selected:
        raise SystemExit(f"No active matching accounts for targets: {args.target}")

    schedule_date = (datetime.now(timezone.utc) + timedelta(minutes=args.minutes_ahead)).strftime("%Y-%m-%dT%H:%M:%SZ")
    results: list[dict] = []
    for account in selected:
        payload = build_payload(account, caption, args.video_url, schedule_date, args.type)
        if not args.live:
            results.append({"dry_run": True, "channel": account.get("name"), "platform": account.get("platform"), "payload_preview": payload})
            continue
        response = requests.post(f"{BASE_URL}/{GHL_LOC_ID}/posts", headers=HEADERS, json=payload, timeout=30)
        try:
            body = response.json()
        except Exception:
            body = {"raw": response.text}
        results.append({"dry_run": False, "channel": account.get("name"), "platform": account.get("platform"), "status_code": response.status_code, "success": response.status_code in (200, 201), "response": body})

    report = {"count": len(results), "live": args.live, "results": results}
    Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if all(item.get("dry_run") or item.get("success") for item in results) else 2


if __name__ == "__main__":
    raise SystemExit(main())
