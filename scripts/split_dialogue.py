#!/usr/bin/env python3
"""
Split long dialogue lines into <= 8s shot-safe chunks so AI video models
never rush or cut off speech mid-sentence.

Usage:
    python scripts/split_dialogue.py dialogue.txt --max-words 16
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def split_line(line: str, max_words: int) -> list[str]:
    words = line.split()
    if len(words) <= max_words:
        return [line.strip()]

    # Prefer splitting at sentence/clause boundaries first
    parts = re.split(r"(?<=[.!?,;:])\s+", line.strip())
    chunks: list[str] = []
    cur: list[str] = []

    for part in parts:
        pw = part.split()
        if not pw:
            continue
        if len(cur) + len(pw) <= max_words:
            cur.extend(pw)
        else:
            if cur:
                chunks.append(" ".join(cur))
                cur = []
            # If a single clause exceeds max_words, split evenly by words
            while len(pw) > max_words:
                chunks.append(" ".join(pw[:max_words]))
                pw = pw[max_words:]
            cur.extend(pw)

    if cur:
        chunks.append(" ".join(cur))
    return chunks


def main() -> int:
    parser = argparse.ArgumentParser(description="Split dialogue lines into <= 8s shot-safe chunks.")
    parser.add_argument("input", type=Path, help="Plain text script file (one line per turn, e.g. 'NAME: line').")
    parser.add_argument("--max-words", type=int, default=16, help="Max words per 8s shot (default: 16).")
    parser.add_argument("--json", dest="json_out", type=Path, default=None, help="Optional path to write a scene manifest JSON.")
    parser.add_argument("--clip-duration", type=float, default=8.0, help="Target clip duration per shot in seconds (default: 8.0).")
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8-sig")
    shots: list[dict] = []
    shot_num = 1
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if ":" in line:
            speaker, spoken = line.split(":", 1)
            speaker = speaker.strip()
            spoken = spoken.strip().strip('"')
        else:
            speaker, spoken = "SPEAKER", line

        chunks = split_line(spoken, args.max_words)
        for idx, chunk in enumerate(chunks, start=1):
            shot_id = f"S{shot_num:02d}"
            suffix = f" (part {idx}/{len(chunks)})" if len(chunks) > 1 else ""
            wc = len(chunk.split())
            print(f"[{shot_id}] {speaker}{suffix}: \"{chunk}\"  ({wc} words)")
            shots.append({
                "id": shot_id,
                "file": f"{shot_id.lower()}.mp4",
                "speaker": speaker,
                "line": chunk,
                "words": wc,
                "part": idx,
                "total_parts": len(chunks),
                "duration": args.clip_duration,
                "crop_border": False,
                "refs": [],
            })
            shot_num += 1

    if args.json_out:
        manifest = {
            "title": "",
            "kicker": "",
            "xfade": 0.30,
            "auto_crop_border": True,
            "shots": shots,
        }
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        print(f"[velmo] wrote manifest ({len(shots)} shots) -> {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
