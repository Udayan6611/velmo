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
import re
import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw


def probe_duration(ffmpeg: str, clip: Path, fallback: float = 8.0) -> float:
    """Read clip duration from `ffmpeg -i` stderr so ffprobe is not required."""
    res = subprocess.run([ffmpeg, "-i", str(clip)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return fallback
    hrs, mins, secs = float(m.group(1)), float(m.group(2)), float(m.group(3))
    total = hrs * 3600 + mins * 60 + secs
    return total if total > 0.1 else fallback


def build_contact_sheet(frames: list[tuple[str, float, Path]], dst: Path) -> Path:
    """Stitch start/mid/end frames side-by-side with timestamp labels."""
    tile_w, tile_h = 480, 270
    pad, label_h = 12, 28
    sheet_w = pad + len(frames) * (tile_w + pad)
    sheet_h = pad + label_h + tile_h + pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (18, 20, 24))
    draw = ImageDraw.Draw(sheet)

    for idx, (label, ts, img_path) in enumerate(frames):
        x = pad + idx * (tile_w + pad)
        draw.text((x + 4, pad + 4), f"{label}  ({ts:.1f}s)", fill=(235, 238, 245))
        with Image.open(img_path) as im:
            im = im.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
            sheet.paste(im, (x, pad + label_h))

    sheet.save(dst)
    return dst


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract start/mid/end QC & handoff frames from a clip.")
    parser.add_argument("clip", type=Path, help="Path to generated video clip (.mp4/.webm).")
    parser.add_argument("--out", type=Path, required=True, help="Output directory for PNG frames.")
    parser.add_argument("--duration", type=float, default=None, help="Override clip duration in seconds (auto-probed if omitted).")
    parser.add_argument("--sheet", action="store_true", help="Also save a side-by-side contact_sheet.png for fast review.")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ERROR: ffmpeg not found on PATH.", file=sys.stderr)
        return 1

    dur = args.duration if args.duration is not None else probe_duration(ffmpeg, args.clip)
    args.out.mkdir(parents=True, exist_ok=True)
    marks = [
        ("start.png", min(0.5, dur * 0.1)),
        ("mid.png", round(dur * 0.5, 2)),
        ("end.png", max(0.1, round(dur - min(0.5, dur * 0.1), 2))),
    ]
    extracted: list[tuple[str, float, Path]] = []
    for name, ts in marks:
        dst = args.out / name
        cmd = [ffmpeg, "-y", "-ss", f"{ts:.2f}", "-i", str(args.clip), "-frames:v", "1", str(dst), "-loglevel", "error"]
        subprocess.run(cmd, check=True)
        print(f"[qc] {ts:5.1f}s -> {dst}")
        extracted.append((name.replace(".png", ""), ts, dst))

    if args.sheet:
        sheet_path = build_contact_sheet(extracted, args.out / "contact_sheet.png")
        print(f"[qc] sheet  -> {sheet_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
