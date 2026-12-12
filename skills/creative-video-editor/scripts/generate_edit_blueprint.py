#!/usr/bin/env python3
"""Generate a timestamped YOUR_BRAND creative edit blueprint from a timed transcript.

This script creates the planning layer before rendering. It does not edit media and never
changes audio. It outputs an edit_blueprint.json with creative beats, B-roll needs,
transition suggestions, and caption emphasis notes.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any, Dict, List

HOOK_WORDS = {"stop", "why", "how", "mistake", "secret", "truth", "problem", "broke", "stuck", "listen", "watch"}
PROBLEM_WORDS = {"struggle", "hard", "problem", "stuck", "confused", "overwhelmed", "failed", "mistake", "risk"}
SOLUTION_WORDS = {"system", "process", "framework", "steps", "solution", "simple", "repeatable", "automate", "highlevel", "funnel"}
PROOF_WORDS = {"result", "proof", "client", "case", "testimonial", "made", "earned", "booked", "sales", "income"}
LIFESTYLE_WORDS = {"freedom", "travel", "laptop", "beach", "family", "time", "lifestyle", "anywhere"}
CTA_WORDS = {"comment", "click", "join", "register", "dm", "follow", "link", "book", "apply", "message"}

DEFAULT_PROJECT = "YOUR_BRAND"
DEFAULT_PLATFORM = "instagram_reels_facebook_reels"


def load_transcript(path: Path) -> List[Dict[str, Any]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    segments = data.get("segments") or data.get("chunks") or data.get("transcript") or []
    if isinstance(segments, str):
        return [{"start": 0.0, "end": 60.0, "text": segments}]
    normalized = []
    for idx, seg in enumerate(segments):
        text = str(seg.get("text") or seg.get("sentence") or seg.get("transcript") or "").strip()
        if not text:
            continue
        start = float(seg.get("start", seg.get("timestamp", [idx * 3, idx * 3 + 3])[0] if isinstance(seg.get("timestamp"), list) else idx * 3))
        end = float(seg.get("end", seg.get("timestamp", [start, start + 3])[1] if isinstance(seg.get("timestamp"), list) else start + 3))
        normalized.append({"start": round(start, 3), "end": round(max(end, start + 0.5), 3), "text": text})
    return normalized


def tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def classify_beat(text: str, beat_index: int, total: int) -> str:
    words = tokenize(text)
    if beat_index == 0 or words & HOOK_WORDS:
        return "hook"
    if words & CTA_WORDS or beat_index >= max(total - 1, 0):
        return "cta"
    if words & PROOF_WORDS:
        return "proof"
    if words & SOLUTION_WORDS:
        return "solution"
    if words & PROBLEM_WORDS:
        return "problem"
    if words & LIFESTYLE_WORDS:
        return "lifestyle"
    return "context"


def visual_treatment_for(category: str, duration: float, index: int) -> Dict[str, str]:
    treatment = {
        "hook": ("fast punch-in with bold open caption", "hard_cut_or_zoom_punch", "face plus disruptive visual proof within first 2 seconds"),
        "problem": ("tight crop plus relevant pain-point B-roll", "push_cut", "show friction, confusion, messy desk, failed funnel, or overwhelm"),
        "solution": ("picture-in-picture or process overlay", "slide_push", "show your product screen, funnel map, checklist, dashboard, or simple framework"),
        "proof": ("screen insert, testimonial, result screenshot, or social proof", "snap_zoom", "show evidence, numbers, booked calls, comments, or client outcome"),
        "lifestyle": ("cinematic lifestyle B-roll over talking head", "smooth_push", "show travel, laptop lifestyle, location, freedom, or behind-the-scenes"),
        "cta": ("clean CTA frame with comment/action cue", "hard_cut", "make the next step visually obvious"),
        "context": ("subtle crop change with optional supporting B-roll", "hard_cut", "use only if it clarifies the message"),
    }
    style, transition, note = treatment.get(category, treatment["context"])
    if duration > 3.2:
        note += "; add pattern interrupt before the beat exceeds 3 seconds"
    if index % 3 == 2:
        note += "; consider a visual reset to avoid static talking-head fatigue"
    return {"visual_treatment": style, "transition": transition, "editor_note": note}


def broll_need_for(category: str, text: str) -> Dict[str, Any]:
    words = tokenize(text)
    required = category in {"problem", "solution", "proof", "lifestyle"}
    tags = sorted((words & (PROBLEM_WORDS | SOLUTION_WORDS | PROOF_WORDS | LIFESTYLE_WORDS | CTA_WORDS)) or {category})
    return {
        "required": required,
        "search_tags": tags,
        "preferred_asset_types": {
            "hook": ["talking_head", "proof_screenshot", "pattern_interrupt"],
            "problem": ["stock_clip", "lifestyle_clip", "screen_recording"],
            "solution": ["screen_recording", "funnel_diagram", "process_overlay"],
            "proof": ["testimonial_clip", "screenshot", "analytics_screen"],
            "lifestyle": ["lifestyle_clip", "travel_clip", "behind_the_scenes"],
            "cta": ["branded_cta_card", "comment_trigger_overlay"],
            "context": ["optional_supporting_clip", "talking_head"],
        }.get(category, ["talking_head"]),
    }


def build_blueprint(segments: List[Dict[str, Any]], project: str, platform: str, objective: str) -> Dict[str, Any]:
    beats = []
    for idx, seg in enumerate(segments):
        category = classify_beat(seg["text"], idx, len(segments))
        duration = round(float(seg["end"]) - float(seg["start"]), 3)
        treatment = visual_treatment_for(category, duration, idx)
        beats.append({
            "beat_id": f"beat_{idx + 1:03d}",
            "start": seg["start"],
            "end": seg["end"],
            "duration": duration,
            "transcript": seg["text"],
            "beat_role": category,
            "retention_goal": {
                "hook": "stop the scroll and create curiosity",
                "problem": "make the pain visible and relatable",
                "solution": "make the mechanism feel simple and doable",
                "proof": "increase trust and commercial intent",
                "lifestyle": "make the outcome emotionally desirable",
                "cta": "drive the next action",
                "context": "support the story without adding noise",
            }[category],
            "visual_treatment": treatment["visual_treatment"],
            "transition": treatment["transition"],
            "broll_need": broll_need_for(category, seg["text"]),
            "caption_emphasis": extract_caption_emphasis(seg["text"]),
            "editor_note": treatment["editor_note"],
        })
    return {
        "project": project,
        "platform": platform,
        "objective": objective,
        "audio_policy": "preserve_original_mic_audio_no_audio_editing",
        "render_boundary": "This blueprint plans visuals only. Audio must be copied unchanged by the publisher/render skill.",
        "quality_gates": [
            "Blueprint exists before render.",
            "B-roll assets are approved or marked missing.",
            "Original mic audio must be preserved unchanged in final handoff.",
        ],
        "beats": beats,
    }


def extract_caption_emphasis(text: str) -> List[str]:
    candidates = re.findall(r"\b[A-Za-z][A-Za-z0-9'’-]{4,}\b", text)
    priority = []
    for word in candidates:
        lw = word.lower()
        if lw in HOOK_WORDS | PROBLEM_WORDS | SOLUTION_WORDS | PROOF_WORDS | LIFESTYLE_WORDS | CTA_WORDS:
            priority.append(word)
    return priority[:4]


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a YOUR_BRAND creative edit blueprint from timed transcript JSON.")
    parser.add_argument("--transcript", required=True, help="Path to timed transcript JSON.")
    parser.add_argument("--output", required=True, help="Path for output edit_blueprint.json.")
    parser.add_argument("--project", default=DEFAULT_PROJECT)
    parser.add_argument("--platform", default=DEFAULT_PLATFORM)
    parser.add_argument("--objective", default="short_form_lead_generation")
    args = parser.parse_args()

    segments = load_transcript(Path(args.transcript))
    if not segments:
        raise SystemExit("No transcript segments found. Provide a timed transcript JSON with segments.")
    blueprint = build_blueprint(segments, args.project, args.platform, args.objective)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(blueprint, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote edit blueprint: {out}")
    print(f"Beats: {len(blueprint['beats'])}")


if __name__ == "__main__":
    main()
