"""
HighLevel Social Planner — Post to All Active Channels
Usage: python post_to_highlevel.py --caption "Your caption" --image-url "https://..." [--minutes-ahead 15] [--type post|story|reel]

This script:
1. Fetches all connected accounts for the location
2. Filters to active accounts only
3. Posts to each active account with the given caption and image
4. Reports success/failure per channel

Required env vars (or edit the constants below):
  GHL_KEY      — Private Integration Token (pit-...)
  GHL_LOC_ID   — Location ID
  GHL_USER_ID  — User ID (from GET /users/?locationId=...)
"""

import argparse
import json
import os
import sys
from datetime import datetime, timezone, timedelta

import requests

# ── Constants (override via env vars or edit directly) ──────────────────────
GHL_KEY     = os.getenv("GHL_KEY",     "")
GHL_LOC_ID  = os.getenv("GHL_LOC_ID",  "")
GHL_USER_ID = os.getenv("GHL_USER_ID", "")
BASE_URL    = "https://services.leadconnectorhq.com/social-media-posting"

HEADERS = {
    "Authorization": f"Bearer {GHL_KEY}",
    "Version": "2021-07-28",
    "Content-Type": "application/json",
}

# Platforms that do NOT support image captions in story mode
NO_CAPTION_STORY_PLATFORMS = {"instagram", "facebook"}


def get_active_accounts() -> list[dict]:
    """Fetch all connected accounts and return only active ones."""
    r = requests.get(f"{BASE_URL}/{GHL_LOC_ID}/accounts", headers=HEADERS, timeout=10)
    r.raise_for_status()
    data = r.json()
    # GHL response: { results: { accounts: [...], groups: [...] } }
    results = data.get("results", {})
    if isinstance(results, dict):
        accounts = results.get("accounts", [])
    elif isinstance(results, list):
        accounts = results
    else:
        accounts = data.get("accounts", data.get("data", []))
    # Filter to real social platforms only (skip community/group channels)
    SOCIAL_PLATFORMS = {"facebook", "instagram", "tiktok", "pinterest", "youtube", "linkedin", "twitter", "gmb"}
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    active = []
    for a in accounts:
        # Skip non-social platforms (community, group, etc.)
        platform = a.get("platform", "").lower()
        if platform not in SOCIAL_PLATFORMS:
            continue
        # Skip expired accounts (GHL 'expire' field)
        expire = a.get("expire")
        if expire:
            try:
                exp_dt = datetime.fromisoformat(expire.replace("Z", "+00:00"))
                if exp_dt < now:
                    continue  # token expired
            except Exception:
                pass
        active.append(a)
    return active


def build_payload(
    account_id: str,
    platform: str,
    caption: str,
    image_url: str | None,
    schedule_date: str,
    post_type: str = "post",
) -> dict:
    """Build the correct payload for a given platform and post type."""
    payload: dict = {
        "accountIds": [account_id],
        "type": post_type,
        "userId": GHL_USER_ID,
        "createdBy": GHL_USER_ID,
        "status": "scheduled",
        "scheduleDate": schedule_date,
    }

    # Caption: skip for stories on Instagram/Facebook
    if not (post_type == "story" and platform in NO_CAPTION_STORY_PLATFORMS):
        payload["summary"] = caption

    # Media — GHL requires media field always present (empty array if no image)
    if image_url:
        payload["media"] = [{"url": image_url, "type": "image/jpeg"}]
    else:
        payload["media"] = []

    # Platform-specific details
    if platform == "tiktok":
        payload["tiktokPostDetails"] = {
            "privacyLevel": "PUBLIC_TO_EVERYONE",
            "enableComment": True,
            "enableDuet": False,
        }

    return payload


def post_to_channel(account: dict, caption: str, image_url: str | None,
                    schedule_date: str, post_type: str = "post") -> dict:
    """Post to a single channel. Returns result dict."""
    account_id = account.get("id", "")
    platform   = account.get("platform", "unknown").lower()
    name       = account.get("name", account_id)

    payload = build_payload(account_id, platform, caption, image_url, schedule_date, post_type)

    r = requests.post(
        f"{BASE_URL}/{GHL_LOC_ID}/posts",
        headers=HEADERS,
        json=payload,
        timeout=15,
    )

    success = r.status_code in (200, 201)
    try:
        resp = r.json()
    except Exception:
        resp = {"raw": r.text}

    return {
        "channel": name,
        "platform": platform,
        "status_code": r.status_code,
        "success": success,
        "response": resp,
    }


def run(caption: str, image_url: str | None, minutes_ahead: int = 15,
        post_type: str = "post", dry_run: bool = False) -> list[dict]:
    """Main entry point. Returns list of result dicts."""
    schedule_dt   = datetime.now(timezone.utc) + timedelta(minutes=minutes_ahead)
    schedule_date = schedule_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

    print(f"Fetching active accounts for location {GHL_LOC_ID}...")
    accounts = get_active_accounts()
    print(f"Found {len(accounts)} active channel(s): {[a.get('name') for a in accounts]}")
    print(f"Scheduled for: {schedule_date} UTC  |  Type: {post_type}")
    print()

    results = []
    for account in accounts:
        if dry_run:
            print(f"[DRY RUN] Would post to: {account.get('name')} ({account.get('platform')})")
            results.append({"channel": account.get("name"), "success": True, "dry_run": True})
            continue

        result = post_to_channel(account, caption, image_url, schedule_date, post_type)
        results.append(result)
        icon = "✅" if result["success"] else "❌"
        print(f"{icon} {result['channel']} ({result['platform']}): HTTP {result['status_code']}")
        if not result["success"]:
            msgs = result["response"].get("message", result["response"])
            if isinstance(msgs, list):
                for m in msgs:
                    print(f"   • {m}")
            else:
                print(f"   Error: {json.dumps(result['response'])[:300]}")

    success_count = sum(1 for r in results if r.get("success"))
    print()
    print(f"Summary: {success_count}/{len(results)} posts scheduled successfully")
    return results


# ── CLI ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not (GHL_KEY and GHL_LOC_ID and GHL_USER_ID) and "--dry-run" not in sys.argv:
        raise SystemExit("Set GHL_KEY, GHL_LOC_ID and GHL_USER_ID environment variables first.")
    parser = argparse.ArgumentParser(description="Post to active HighLevel social channels")
    parser.add_argument("--caption",      required=True,  help="Post caption/text")
    parser.add_argument("--image-url",    default=None,   help="Public image URL (optional)")
    parser.add_argument("--minutes-ahead",type=int, default=15, help="Minutes from now to schedule (default: 15)")
    parser.add_argument("--type",         default="post", choices=["post", "story", "reel"], help="Post type")
    parser.add_argument("--dry-run",      action="store_true", help="Preview without posting")
    args = parser.parse_args()

    run(
        caption=args.caption,
        image_url=args.image_url,
        minutes_ahead=args.minutes_ahead,
        post_type=args.type,
        dry_run=args.dry_run,
    )
