#!/usr/bin/env python3
"""
Split long dialogue lines into <= 8s shot-safe chunks so AI video models
never rush or cut off speech mid-sentence.

Usage:
    python scripts/split_dialogue.py dialogue.txt --max-words 16
"""
from __future__ import annotations

import argparse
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
    args = parser.parse_args()

    text = args.input.read_text(encoding="utf-8")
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
            suffix = f" (part {idx}/{len(chunks)})" if len(chunks) > 1 else ""
            print(f"[S{shot_num:02d}] {speaker}{suffix}: \"{chunk}\"  ({len(chunk.split())} words)")
            shot_num += 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
