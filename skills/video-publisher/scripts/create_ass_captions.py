#!/usr/bin/env python3
"""Create styled ASS captions and a cleaned transcript from a timed transcription JSON file.

Expected input formats are intentionally flexible. The script accepts a root-level `segments`
array, a nested `transcription.segments` array, or any list of objects containing start/end/text.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def find_segments(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, dict):
        if isinstance(data.get("segments"), list):
            return data["segments"]
        if isinstance(data.get("transcription"), dict) and isinstance(data["transcription"].get("segments"), list):
            return data["transcription"]["segments"]
        for value in data.values():
            found = find_segments(value)
            if found:
                return found
    if isinstance(data, list) and all(isinstance(item, dict) for item in data):
        if any("text" in item and ("start" in item or "start_time" in item) for item in data):
            return data
    return []


def seconds(value: Any) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        value = value.strip()
        if ":" in value:
            parts = [float(part) for part in value.split(":")]
            total = 0.0
            for part in parts:
                total = total * 60 + part
            return total
        return float(value)
    return 0.0


def ass_time(total_seconds: float) -> str:
    total_seconds = max(0.0, total_seconds)
    hours = int(total_seconds // 3600)
    minutes = int((total_seconds % 3600) // 60)
    secs = int(total_seconds % 60)
    centis = int(round((total_seconds - int(total_seconds)) * 100))
    return f"{hours}:{minutes:02d}:{secs:02d}.{centis:02d}"


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "").strip()
    text = text.replace("{", "(").replace("}", ")")
    return text


def wrap_caption(text: str, max_chars: int = 32) -> str:
    words = clean_text(text).split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join(current + [word])
        if current and len(candidate) > max_chars:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    return r"\N".join(lines[:3])


def main() -> int:
    parser = argparse.ArgumentParser(description="Create ASS captions from transcription JSON.")
    parser.add_argument("--transcript-json", required=True)
    parser.add_argument("--ass-out", required=True)
    parser.add_argument("--text-out", required=True)
    parser.add_argument("--font-size", type=int, default=72)
    parser.add_argument("--margin-v", type=int, default=260)
    args = parser.parse_args()

    data = json.loads(Path(args.transcript_json).read_text(encoding="utf-8"))
    segments = find_segments(data)
    if not segments:
        raise SystemExit("No timed transcript segments found.")

    header = f"""[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\nStyle: Default,Arial,{args.font_size},&H00FFFFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,1,2,80,80,{args.margin_v},1\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"""

    lines = [header]
    transcript_parts: list[str] = []
    for segment in segments:
        text = clean_text(str(segment.get("text", "")))
        if not text:
            continue
        start = seconds(segment.get("start", segment.get("start_time", segment.get("offset", 0))))
        end = seconds(segment.get("end", segment.get("end_time", start + 2.0)))
        if end <= start:
            end = start + 1.8
        lines.append(f"Dialogue: 0,{ass_time(start)},{ass_time(end)},Default,,0,0,0,,{wrap_caption(text)}\n")
        transcript_parts.append(text)

    Path(args.ass_out).write_text("".join(lines), encoding="utf-8")
    Path(args.text_out).write_text("\n".join(transcript_parts) + "\n", encoding="utf-8")
    print(json.dumps({"segments": len(transcript_parts), "ass_out": args.ass_out, "text_out": args.text_out}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
