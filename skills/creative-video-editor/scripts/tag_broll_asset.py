#!/usr/bin/env python3
"""Add or update an asset in the YOUR_BRAND B-roll vault index."""

from __future__ import annotations

import argparse
import csv
import hashlib
import shutil
from pathlib import Path
from typing import Dict, List

INDEX_FIELDS = [
    "asset_id",
    "file_path",
    "category",
    "asset_type",
    "visual_description",
    "tags",
    "emotional_trigger",
    "funnel_stage",
    "offer_context",
    "ideal_use",
    "orientation",
    "duration_seconds",
    "rights_status",
    "paid_ads_safe",
    "source",
    "notes",
]


def make_asset_id(path: Path) -> str:
    digest = hashlib.sha1(str(path).encode("utf-8")).hexdigest()[:10]
    stem = "".join(ch.lower() if ch.isalnum() else "_" for ch in path.stem).strip("_")[:32]
    return f"br_{stem}_{digest}"


def read_index(index: Path) -> List[Dict[str, str]]:
    if not index.exists():
        return []
    with index.open("r", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_index(index: Path, rows: List[Dict[str, str]]) -> None:
    index.parent.mkdir(parents=True, exist_ok=True)
    with index.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=INDEX_FIELDS)
        writer.writeheader()
        for row in rows:
            writer.writerow({field: row.get(field, "") for field in INDEX_FIELDS})


def main() -> None:
    parser = argparse.ArgumentParser(description="Tag a B-roll asset and add it to broll_index.csv.")
    parser.add_argument("--vault", required=True, help="B-roll vault root path.")
    parser.add_argument("--asset", required=True, help="Path to source asset file.")
    parser.add_argument("--category", required=True, help="Vault category folder, e.g. 02_lifestyle_travel_freedom.")
    parser.add_argument("--asset-type", required=True, choices=["clip", "screenshot", "screen_recording", "testimonial", "cta_card", "image", "other"])
    parser.add_argument("--description", required=True, help="Visual description of the asset.")
    parser.add_argument("--tags", required=True, help="Comma-separated search tags.")
    parser.add_argument("--emotional-trigger", default="", help="e.g. freedom, proof, pain, simplicity, urgency.")
    parser.add_argument("--funnel-stage", default="tof", choices=["tof", "mof", "bof", "retention", "any"])
    parser.add_argument("--offer-context", default="", help="e.g. challenge, webinar, affiliate, HighLevel, community platform.")
    parser.add_argument("--ideal-use", default="", help="Where this asset should be used in an edit.")
    parser.add_argument("--orientation", default="vertical", choices=["vertical", "horizontal", "square", "unknown"])
    parser.add_argument("--duration-seconds", default="", help="Asset duration if known.")
    parser.add_argument("--rights-status", default="owned", choices=["owned", "licensed", "stock", "ai_generated", "unknown"])
    parser.add_argument("--paid-ads-safe", default="unknown", choices=["yes", "no", "unknown"])
    parser.add_argument("--source", default="", help="Original source or acquisition note.")
    parser.add_argument("--notes", default="")
    parser.add_argument("--copy", action="store_true", help="Copy asset into the selected vault category before indexing.")
    args = parser.parse_args()

    vault = Path(args.vault)
    index = vault / "broll_index.csv"
    source = Path(args.asset).expanduser().resolve()
    if not source.exists():
        raise SystemExit(f"Asset not found: {source}")
    category_dir = vault / args.category
    category_dir.mkdir(parents=True, exist_ok=True)
    indexed_path = category_dir / source.name if args.copy else source
    if args.copy:
        shutil.copy2(source, indexed_path)

    rows = read_index(index)
    asset_id = make_asset_id(indexed_path)
    new_row = {
        "asset_id": asset_id,
        "file_path": str(indexed_path),
        "category": args.category,
        "asset_type": args.asset_type,
        "visual_description": args.description,
        "tags": args.tags,
        "emotional_trigger": args.emotional_trigger,
        "funnel_stage": args.funnel_stage,
        "offer_context": args.offer_context,
        "ideal_use": args.ideal_use,
        "orientation": args.orientation,
        "duration_seconds": args.duration_seconds,
        "rights_status": args.rights_status,
        "paid_ads_safe": args.paid_ads_safe,
        "source": args.source,
        "notes": args.notes,
    }
    rows = [row for row in rows if row.get("asset_id") != asset_id and row.get("file_path") != str(indexed_path)]
    rows.append(new_row)
    write_index(index, rows)
    print(f"Tagged asset: {asset_id}")
    print(f"Indexed path: {indexed_path}")


if __name__ == "__main__":
    main()
