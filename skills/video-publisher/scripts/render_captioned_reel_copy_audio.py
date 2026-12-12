#!/usr/bin/env python3
"""Render a portrait captioned Reel while copying the source audio stream unchanged.

This helper is intentionally strict. It uses `-c:a copy` and does not apply any audio filters.
If ffmpeg cannot copy the audio stream into MP4, stop and ask the creator before re-encoding.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, check=False)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render captioned Reel with original audio copied unchanged.")
    parser.add_argument("--source", required=True, help="Source video path")
    parser.add_argument("--captions", required=True, help="ASS captions path")
    parser.add_argument("--out", required=True, help="Output MP4 path")
    parser.add_argument("--crf", default="20")
    parser.add_argument("--preset", default="medium")
    parser.add_argument("--report", default=None)
    args = parser.parse_args()

    source = Path(args.source)
    captions = Path(args.captions)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)

    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        f"ass={captions.as_posix()}"
    )
    command = [
        "ffmpeg", "-y",
        "-i", str(source),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", args.preset,
        "-crf", args.crf,
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "copy",
        str(out),
    ]
    completed = run(command)
    report = {
        "source": str(source),
        "captions": str(captions),
        "out": str(out),
        "audio_action": "copy_original_audio_stream_no_filters",
        "command": command,
        "returncode": completed.returncode,
        "stderr_tail": completed.stderr[-2000:],
    }
    if args.report:
        Path(args.report).write_text(json.dumps(report, indent=2), encoding="utf-8")
    if completed.returncode != 0:
        print(completed.stderr)
        raise SystemExit(completed.returncode)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
