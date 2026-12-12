#!/usr/bin/env python3
"""Merge multiple clips into one normalized 9:16 social video.

This helper intentionally uses FFmpeg for deterministic processing. It is designed
for the common workflow where a creator records a hook in one clip, flips camera
or location, and continues in a second clip.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".avi", ".mkv"}


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def validate_inputs(paths: list[Path]) -> None:
    if len(paths) < 2:
        raise SystemExit("Provide at least two input clips for a multi-clip merge.")
    for path in paths:
        if not path.exists():
            raise SystemExit(f"Missing input file: {path}")
        if path.suffix.lower() not in VIDEO_EXTENSIONS:
            raise SystemExit(f"Unsupported video extension: {path}")


def normalize_clip(src: Path, dst: Path, fps: int, width: int, height: int, loudnorm: bool = False) -> None:
    vf = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},fps={fps},setsar=1"
    )
    run([
        "ffmpeg", "-y", "-i", str(src),
        "-vf", vf,
        "-af", "aresample=48000,loudnorm=I=-16:TP=-1.5:LRA=11" if loudnorm else "aresample=48000",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        str(dst),
    ])


def concat_clips(normalized: list[Path], output: Path) -> None:
    concat_file = output.parent / "concat_list.txt"
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in normalized), encoding="utf-8")
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
        "-c", "copy", str(output),
    ])


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge raw clips into a normalized vertical Reel.")
    parser.add_argument("--inputs", nargs="+", required=True, help="Input video clips in the desired story order.")
    parser.add_argument("--output", required=True, help="Output MP4 path.")
    parser.add_argument("--fps", type=int, default=30, help="Output frame rate. Default: 30.")
    parser.add_argument("--width", type=int, default=1080, help="Output width. Default: 1080.")
    parser.add_argument("--height", type=int, default=1920, help="Output height. Default: 1920.")
    parser.add_argument("--loudnorm", action="store_true", help="Opt in to EBU R128 loudness normalisation (off by default so speech audio stays untouched).")
    args = parser.parse_args()

    if shutil.which("ffmpeg") is None:
        raise SystemExit("ffmpeg is required but was not found in PATH.")

    inputs = [Path(p).expanduser().resolve() for p in args.inputs]
    output = Path(args.output).expanduser().resolve()
    validate_inputs(inputs)
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="merge_vertical_clips_") as tmpdir:
        tmp = Path(tmpdir)
        normalized: list[Path] = []
        for idx, src in enumerate(inputs, start=1):
            dst = tmp / f"normalized_{idx:03d}.mp4"
            normalize_clip(src, dst, args.fps, args.width, args.height, args.loudnorm)
            normalized.append(dst)
        concat_clips(normalized, output)

    print(f"Merged video written to: {output}")


if __name__ == "__main__":
    main()
