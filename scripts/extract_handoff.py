#!/usr/bin/env python3
"""
Extract multi-point QC frames (start, mid, end) from a generated clip so you can
visually inspect continuity, speaker identity, logo spelling, and borders, and
chain the next shot directly from `end.png`.

Usage:
    python scripts/extract_handoff.py shots/s1.mp4 --out qc/s1
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract start/mid/end QC & handoff frames from a clip.")
    parser.add_argument("clip", type=Path, help="Path to generated video clip (.mp4/.webm).")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for PNG frames.")
    parser.add_argument("--duration", type=float, default=8.0, help="Clip duration in seconds (default: 8.0).")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ERROR: ffmpeg not found on PATH.", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    marks = [
        ("start.png", 0.5),
        ("mid.png", round(args.duration * 0.5, 2)),
        ("end.png", max(0.5, round(args.duration - 0.5, 2))),
    ]
    for name, ts in marks:
        dst = args.out / name
        cmd = [ffmpeg, "-y", "-ss", f"{ts:.2f}", "-i", str(args.clip), "-frames:v", "1", str(dst), "-loglevel", "error"]
        subprocess.run(cmd, check=True)
        print(f"[qc] {ts:4.1f}s -> {dst}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
