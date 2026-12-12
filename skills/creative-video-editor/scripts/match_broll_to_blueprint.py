#!/usr/bin/env python3
"""Match B-roll vault assets to a YOUR_BRAND edit blueprint."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Set


def words(value: str) -> Set[str]:
    return set(re.findall(r"[a-z0-9]+", (value or "").lower()))


def load_assets(index: Path) -> List[Dict[str, str]]:
    if not index.exists():
        raise SystemExit(f"B-roll index not found: {index}")
    with index.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def score_asset(asset: Dict[str, str], beat: Dict[str, Any]) -> int:
    search = set(beat.get("broll_need", {}).get("search_tags", [])) | words(beat.get("transcript", "")) | {beat.get("beat_role", "")}
    asset_terms = words(asset.get("tags", "")) | words(asset.get("visual_description", "")) | words(asset.get("ideal_use", "")) | words(asset.get("emotional_trigger", "")) | words(asset.get("offer_context", ""))
    score = len(search & asset_terms) * 5
    preferred = set(beat.get("broll_need", {}).get("preferred_asset_types", []))
    if asset.get("asset_type", "") in preferred:
        score += 8
    if asset.get("paid_ads_safe", "unknown") == "yes":
        score += 2
    if asset.get("rights_status", "unknown") in {"owned", "licensed"}:
        score += 3
    if asset.get("orientation", "") == "vertical":
        score += 2
    if beat.get("beat_role") in words(asset.get("ideal_use", "")):
        score += 4
    return score


def main() -> None:
    parser = argparse.ArgumentParser(description="Match B-roll assets to an edit_blueprint.json.")
    parser.add_argument("--blueprint", required=True, help="Path to edit_blueprint.json.")
    parser.add_argument("--vault-index", required=True, help="Path to broll_index.csv.")
    parser.add_argument("--output", required=True, help="Path for matched blueprint JSON.")
    parser.add_argument("--min-score", type=int, default=5, help="Minimum score for an asset recommendation.")
    parser.add_argument("--max-assets", type=int, default=3, help="Maximum recommended assets per beat.")
    args = parser.parse_args()

    blueprint_path = Path(args.blueprint)
    blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
    assets = load_assets(Path(args.vault_index))
    for beat in blueprint.get("beats", []):
        ranked = sorted(
            ((score_asset(asset, beat), asset) for asset in assets),
            key=lambda item: item[0],
            reverse=True,
        )
        matches = []
        for score, asset in ranked[: args.max_assets]:
            if score >= args.min_score:
                matches.append({
                    "score": score,
                    "asset_id": asset.get("asset_id", ""),
                    "file_path": asset.get("file_path", ""),
                    "asset_type": asset.get("asset_type", ""),
                    "visual_description": asset.get("visual_description", ""),
                    "rights_status": asset.get("rights_status", ""),
                    "paid_ads_safe": asset.get("paid_ads_safe", ""),
                })
        beat["matched_broll_assets"] = matches
        if beat.get("broll_need", {}).get("required") and not matches:
            beat["broll_status"] = "missing_required_broll"
        elif matches:
            beat["broll_status"] = "matched"
        else:
            beat["broll_status"] = "not_required"

    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    missing = sum(1 for beat in blueprint.get("beats", []) if beat.get("broll_status") == "missing_required_broll")
    print(f"Wrote matched blueprint: {out}")
    print(f"Required B-roll gaps: {missing}")


if __name__ == "__main__":
    main()
