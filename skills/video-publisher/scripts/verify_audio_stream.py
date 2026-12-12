#!/usr/bin/env python3
"""Verify that an edited video preserved the original audio stream unchanged.

This script hashes the decoded audio payload from the source and edited files with ffmpeg's
MD5 muxer. If hashes match, the edited export has the same audio content as the source.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


def audio_md5(path: Path) -> str:
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-i",
        str(path),
        "-map",
        "0:a:0",
        "-f",
        "md5",
        "-",
    ]
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {path}: {completed.stderr.strip()}")
    output = completed.stdout.strip()
    if not output.startswith("MD5="):
        raise RuntimeError(f"Unexpected ffmpeg MD5 output for {path}: {output}")
    return output.split("=", 1)[1]


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify source and edited video audio streams match.")
    parser.add_argument("--source", required=True, help="Original source video path")
    parser.add_argument("--edited", required=True, help="Edited/exported video path")
    parser.add_argument("--out", default=None, help="Optional JSON report path")
    args = parser.parse_args()

    source = Path(args.source)
    edited = Path(args.edited)
    report = {
        "source": str(source),
        "edited": str(edited),
        "source_audio_md5": audio_md5(source),
        "edited_audio_md5": audio_md5(edited),
    }
    report["audio_preserved"] = report["source_audio_md5"] == report["edited_audio_md5"]

    print(json.dumps(report, indent=2))
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=2), encoding="utf-8")

    return 0 if report["audio_preserved"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
