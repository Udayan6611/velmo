#!/usr/bin/env python3
"""
Assemble continuous AI drama clips into a broadcast-ready master MP4:
- Auto-probes every clip's real duration via ffmpeg (works without ffprobe).
- Normalizes every clip to 1280x720 @ 24fps, 48kHz stereo.
- Optional --auto-crop-border (numpy edge/corner check) or manual --crop-border.
- Optional --manifest scene.json for reproducible multi-shot builds.
- Smooth 0.30s xfade=fade video dissolves + acrossfade audio crossfades.
- Optional understated Skia title card fading over the final shot.
- Broadcast loudness normalization (-16 LUFS) + smooth fade-out to black.

Usage:
    python scripts/assemble_scene.py shots/ -o master.mp4 --auto-crop-border --kicker "STUDIO · EP 1" --title "SCENE ONE"
    python scripts/assemble_scene.py shots/ --manifest scene.json -o master.mp4
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image
import skia


def probe_duration(ffmpeg: str, clip: Path, fallback: float = 8.0) -> float:
    """Read clip duration from `ffmpeg -i` stderr so ffprobe is not required."""
    res = subprocess.run([ffmpeg, "-i", str(clip)], capture_output=True, text=True)
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", res.stderr)
    if not m:
        return fallback
    hrs, mins, secs = float(m.group(1)), float(m.group(2)), float(m.group(3))
    total = hrs * 3600 + mins * 60 + secs
    return total if total > 0.1 else fallback


def detect_dark_border(ffmpeg: str, clip: Path, dur: float, tmp_dir: Path) -> bool:
    """Return True if corners/edges look like thin dark film borders or letterboxing."""
    sample_png = tmp_dir / f"_probe_{clip.stem}.png"
    ts = max(0.2, min(dur - 0.2, dur * 0.5))
    subprocess.run(
        [ffmpeg, "-y", "-ss", f"{ts:.2f}", "-i", str(clip), "-frames:v", "1", str(sample_png), "-loglevel", "error"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    if not sample_png.exists():
        return False
    try:
        with Image.open(sample_png) as im:
            arr = np.asarray(im.convert("L"), dtype=np.float32)
    finally:
        sample_png.unlink(missing_ok=True)

    h, w = arr.shape
    if h < 40 or w < 40:
        return False
    band = max(4, int(min(h, w) * 0.015))
    corners = [
        arr[:band, :band].mean(),
        arr[:band, -band:].mean(),
        arr[-band:, :band].mean(),
        arr[-band:, -band:].mean(),
    ]
    edge_mean = (
        arr[:band, :].mean() + arr[-band:, :].mean() + arr[:, :band].mean() + arr[:, -band:].mean()
    ) / 4.0
    center_mean = arr[int(h * 0.2):int(h * 0.8), int(w * 0.2):int(w * 0.8)].mean()

    dark_corners = sum(1 for c in corners if c < 14.0) >= 3
    very_dark_edges = edge_mean < 12.0 and center_mean > 28.0
    return (dark_corners and center_mean > 24.0) or very_dark_edges


def make_title_overlay(path: Path, kicker: str, title: str, w: int = 1280, h: int = 720) -> Path:
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    c = surf.getCanvas()
    c.clear(skia.Color(0, 0, 0, 0))

    f_sub = skia.Font(skia.Typeface.MakeFromName("Segoe UI", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault(), 18)
    f_title = skia.Font(skia.Typeface.MakeFromName("Segoe UI", skia.FontStyle.Bold()) or skia.Typeface.MakeDefault(), 42)
    f_sub.setSubpixel(True)
    f_title.setSubpixel(True)

    p_shadow = skia.Paint(Color=skia.Color(0, 0, 0, 175), AntiAlias=True)
    p_amber = skia.Paint(Color=skia.Color(245, 190, 75, 255), AntiAlias=True)
    p_white = skia.Paint(Color=skia.Color(250, 250, 252, 255), AntiAlias=True)

    cx = w * 0.59
    if kicker:
        kw = f_sub.measureText(kicker)
        c.drawString(kicker, cx - kw / 2 + 1, 148, f_sub, p_shadow)
        c.drawString(kicker, cx - kw / 2, 147, f_sub, p_amber)
        c.drawLine(cx - 120, 166, cx + 120, 166, skia.Paint(Color=skia.Color(245, 190, 75, 185), StrokeWidth=2.0, AntiAlias=True))
    if title:
        tw = f_title.measureText(title)
        c.drawString(title, cx - tw / 2 + 2, 214, f_title, p_shadow)
        c.drawString(title, cx - tw / 2, 212, f_title, p_white)

    surf.makeImageSnapshot().save(str(path), skia.kPNG)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Assemble continuous multi-shot scene with smooth xfade + loudnorm.")
    parser.add_argument("shots_dir", type=Path, help="Folder containing ordered .mp4 clips (e.g. 01.mp4, 02.mp4...).")
    parser.add_argument("-o", "--output", type=Path, required=True, help="Output master MP4 path.")
    parser.add_argument("--manifest", type=Path, default=None, help="Optional JSON scene manifest (from split_dialogue.py --json).")
    parser.add_argument("--clip-duration", type=float, default=None, help="Override per-clip duration (auto-probed via ffmpeg if omitted).")
    parser.add_argument("--xfade", type=float, default=None, help="Dissolve duration in seconds (default: 0.30).")
    parser.add_argument("--crop-border", nargs="*", default=[], help="Clip filenames to crop 3.5%% thin rounded borders from.")
    parser.add_argument("--auto-crop-border", action="store_true", help="Auto-detect and trim dark/rounded outer film borders.")
    parser.add_argument("--kicker", default="", help="Optional small amber kicker above title card.")
    parser.add_argument("--title", default="", help="Optional closing title card text.")
    args = parser.parse_args()

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ERROR: ffmpeg not found on PATH.", file=sys.stderr)
        return 1

    manifest_data = {}
    if args.manifest:
        manifest_data = json.loads(args.manifest.read_text(encoding="utf-8-sig"))

    xf = args.xfade if args.xfade is not None else float(manifest_data.get("xfade", 0.30))
    kicker = args.kicker or str(manifest_data.get("kicker", ""))
    title = args.title or str(manifest_data.get("title", ""))
    auto_crop = args.auto_crop_border or bool(manifest_data.get("auto_crop_border", False))
    crop_set = set(args.crop_border)

    clip_entries: list[dict] = []
    if manifest_data.get("shots"):
        for shot in manifest_data["shots"]:
            p = args.shots_dir / shot["file"]
            if not p.exists():
                print(f"ERROR: Missing clip from manifest: {p}", file=sys.stderr)
                return 1
            clip_entries.append({
                "path": p,
                "trim_start": float(shot.get("trim_start", 0.0)),
                "duration": float(shot["duration"]) if shot.get("duration") else None,
                "crop_border": bool(shot.get("crop_border", False)),
            })
    else:
        clips = sorted(p for p in args.shots_dir.iterdir() if p.suffix.lower() in (".mp4", ".webm", ".mov"))
        if len(clips) < 1:
            print(f"ERROR: No video clips found in {args.shots_dir}", file=sys.stderr)
            return 1
        for p in clips:
            clip_entries.append({
                "path": p,
                "trim_start": 0.0,
                "duration": None,
                "crop_border": p.name in crop_set,
            })

    tmp = args.output.parent / "_velmo_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    norm_paths: list[Path] = []
    durs: list[float] = []

    for i, entry in enumerate(clip_entries):
        src: Path = entry["path"]
        probed = probe_duration(ffmpeg, src)
        trim_start = entry["trim_start"]
        avail = max(0.5, probed - trim_start)
        dur = args.clip_duration or entry["duration"] or avail
        dur = min(dur, avail)

        do_crop = entry["crop_border"] or src.name in crop_set
        crop_note = ""
        if not do_crop and auto_crop:
            if detect_dark_border(ffmpeg, src, probed, tmp):
                do_crop = True
                crop_note = " [auto-crop]"

        dst = tmp / f"n{i:02d}.mp4"
        base_vf = "scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24,format=yuv420p,setsar=1"
        vf = f"crop=iw*0.93:ih*0.93:iw*0.035:ih*0.035,{base_vf}" if do_crop else base_vf
        cmd = [ffmpeg, "-y"]
        if trim_start > 0:
            cmd += ["-ss", f"{trim_start:.2f}"]
        cmd += [
            "-i", str(src),
            "-vf", vf,
            "-af", "aresample=48000,aformat=channel_layouts=stereo",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "pcm_s16le",
            "-t", f"{dur:.3f}",
            str(dst),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        norm_paths.append(dst)
        durs.append(dur)
        print(f"[velmo] normalized {i+1}/{len(clip_entries)}: {src.name} ({dur:.2f}s){crop_note}", flush=True)

    total_dur = sum(durs) - (len(norm_paths) - 1) * xf if len(norm_paths) > 1 else durs[0]

    inputs = []
    for p in norm_paths:
        inputs += ["-i", str(p)]

    parts = []
    cum = 0.0
    prev_v, prev_a = "[0:v]", "[0:a]"
    for i in range(len(norm_paths) - 1):
        cum += durs[i] - xf
        nv, na = f"[vx{i+1}]", f"[ax{i+1}]"
        parts.append(f"{prev_v}[{i+1}:v]xfade=transition=fade:duration={xf}:offset={cum:.3f}{nv}")
        parts.append(f"{prev_a}[{i+1}:a]acrossfade=d={xf}:c1=tri:c2=tri{na}")
        prev_v, prev_a = nv, na

    t_out = max(0.5, total_dur - 0.8)
    if kicker or title:
        title_png = make_title_overlay(tmp / "title.png", kicker, title)
        inputs += ["-loop", "1", "-t", f"{total_dur + 1.0:.2f}", "-i", str(title_png)]
        ov_idx = len(norm_paths)
        t_in = max(0.2, total_dur - 4.2)
        parts.append(f"[{ov_idx}:v]format=rgba,fade=t=in:st={t_in:.2f}:d=0.9:alpha=1,fade=t=out:st={t_out:.2f}:d=0.6:alpha=1[ov]")
        parts.append(f"{prev_v}[ov]overlay=0:0:shortest=1,fade=t=out:st={t_out:.2f}:d=0.75[vout]")
    else:
        parts.append(f"{prev_v}fade=t=out:st={t_out:.2f}:d=0.75[vout]")

    parts.append(f"{prev_a}loudnorm=I=-16:TP=-1.5:LRA=11,afade=t=out:st={max(0.1, t_out - 0.2):.2f}:d=0.9[aout]")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    res = subprocess.run(
        [
            ffmpeg, "-y", *inputs,
            "-filter_complex", ";".join(parts),
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            str(args.output),
        ],
        capture_output=True, text=True,
    )
    shutil.rmtree(tmp, ignore_errors=True)
    if res.returncode != 0:
        print(f"ERROR ffmpeg exit {res.returncode}:\n{res.stderr[-2000:]}", file=sys.stderr)
        return res.returncode

    mb = args.output.stat().st_size / (1024 * 1024)
    print(f"[velmo] DONE -> {args.output} ({mb:.2f} MB, {total_dur:.1f}s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
