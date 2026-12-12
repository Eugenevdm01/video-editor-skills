#!/usr/bin/env python3
"""Initialize a YOUR_BRAND B-roll vault folder tree and asset index."""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

CATEGORIES = [
    "01_talking_head_cutaways",
    "02_lifestyle_travel_freedom",
    "03_product_screen_recordings",
    "04_community",
    "05_webinar_challenge",
    "06_testimonials_proof_results",
    "07_money_business_income",
    "08_problem_pain_points",
    "09_process_frameworks",
    "10_brand_cta_cards",
    "99_unsorted_to_tag",
]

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

README = """# YOUR_BRAND B-Roll Vault\n\nUse this vault to store approved visual assets for short-form editing. Add every clip, screenshot, screen recording, proof asset, lifestyle shot, and CTA card to `broll_index.csv` before using it in an edit.\n\nDefault rule: B-roll is visual only. Do not alter mic audio in source or final exports unless the creator separately approves a fixed audio workflow.\n"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize the YOUR_BRAND B-roll vault.")
    parser.add_argument("--vault", required=True, help="Path to create/use as the B-roll vault root.")
    args = parser.parse_args()

    root = Path(args.vault)
    root.mkdir(parents=True, exist_ok=True)
    for category in CATEGORIES:
        (root / category).mkdir(parents=True, exist_ok=True)
    index = root / "broll_index.csv"
    if not index.exists():
        with index.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=INDEX_FIELDS)
            writer.writeheader()
    readme = root / "README.md"
    if not readme.exists():
        readme.write_text(README, encoding="utf-8")
    print(f"Initialized B-roll vault: {root}")
    print(f"Index: {index}")


if __name__ == "__main__":
    main()
