#!/usr/bin/env python3
"""
velmo Virality & Retention Finder (original MIT implementation).

Analyzes a scene script or dialogue file BEFORE you spend video generation
credits and outputs a concrete score (0-100) plus specific fixes across:
  1. Hook strength (opening 1-2 lines: stakes, curiosity, conflict, zero filler)
  2. Pacing & shot density (flags lines > 16 words that get cut off in 8s clips)
  3. Emotional tension & friction (questions, pushback, stakes, contrast)
  4. Plain-English clarity (flags heavy jargon/lecture phrasing)
  5. Ending pull / cliffhanger (unresolved beat, decision, forward momentum)

Usage:
    python scripts/virality_finder.py scene.txt
    python scripts/virality_finder.py scene.txt --json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

FILLER_OPENERS = (
    "hello", "hi everyone", "welcome", "today we", "in this video",
    "let us discuss", "let's talk about", "chapter", "episode",
)
STAKES_WORDS = {
    "fail", "failed", "break", "broke", "broken", "wrong", "dead", "lost",
    "deadline", "tomorrow", "tonight", "friday", "morning", "fire", "quit",
    "risk", "waste", "wasting", "crash", "error", "bug", "bet", "last",
    "stop", "never", "nobody", "impossible", "problem", "replace", "guess",
}
TENSION_WORDS = {
    "wait", "but", "honestly", "actually", "seriously", "instead", "until",
    "unless", "what if", "why", "how", "deal", "fine", "fair enough",
}
JARGON_WORDS = {
    "backpropagation", "eigenvalue", "stochastic", "hyperparameter",
    "regularization", "asymptotic", "orthogonality", "transformer",
    "perplexity", "multimodal", "autoregressive", "factorization",
}


def parse_lines(raw: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for ln in raw.splitlines():
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if ":" in s:
            speaker, spoken = s.split(":", 1)
            out.append((speaker.strip(), spoken.strip().strip('"')))
        else:
            out.append(("SPEAKER", s.strip('"')))
    return out


def score_script(raw: str) -> dict:
    turns = parse_lines(raw)
    if not turns:
        return {"score": 0, "error": "No dialogue lines found."}

    all_text = " ".join(t for _, t in turns)
    all_lower = all_text.lower()
    words_all = re.findall(r"[a-zA-Z0-9']+", all_lower)
    total_words = len(words_all)

    # 1. Hook Strength (0-25)
    hook_text = " ".join(t for _, t in turns[:2]).lower()
    hook_score = 12
    issues: list[str] = []
    wins: list[str] = []

    if any(hook_text.startswith(f) or f in hook_text[:40] for f in FILLER_OPENERS):
        hook_score -= 10
        issues.append("Opening uses slow/generic filler ('welcome', 'today we', etc.). Start mid-conflict.")
    else:
        hook_score += 5
        wins.append("Hook skips generic intro filler.")

    if "?" in hook_text:
        hook_score += 4
        wins.append("Opening poses an immediate question.")
    if any(w in STAKES_WORDS for w in re.findall(r"[a-z]+", hook_text)):
        hook_score += 4
        wins.append("Opening establishes concrete stakes/failure fast.")
    hook_score = max(0, min(25, hook_score))

    # 2. Pacing & 8s Shot Safety (0-20)
    long_turns = [(i + 1, spk, len(t.split())) for i, (spk, t) in enumerate(turns) if len(t.split()) > 16]
    avg_len = total_words / max(1, len(turns))
    pacing_score = 20 - min(14, len(long_turns) * 3)
    if avg_len > 22:
        pacing_score -= 4
    pacing_score = max(0, pacing_score)
    if long_turns:
        issues.append(
            f"{len(long_turns)} line(s) exceed 16 words (risk cutting off in 8s clips): "
            + ", ".join(f"L{idx} {spk} ({wc}w)" for idx, spk, wc in long_turns[:5])
            + ". Run scripts/split_dialogue.py."
        )
    else:
        wins.append("Every line fits cleanly inside an 8s clip.")

    # 3. Conflict & Emotional Friction (0-25)
    speakers = {spk.lower() for spk, _ in turns}
    q_count = all_text.count("?")
    stakes_hits = sum(1 for w in words_all if w in STAKES_WORDS)
    tension_hits = sum(1 for w in TENSION_WORDS if w in all_lower)
    friction_score = 6
    if len(speakers) >= 2:
        friction_score += 7
        wins.append(f"Multi-speaker friction ({len(speakers)} distinct voices).")
    else:
        issues.append("Single speaker monologue. Add a challenger or skeptical listener for natural tension.")
    friction_score += min(6, q_count * 2)
    friction_score += min(6, (stakes_hits + tension_hits) // 2)
    friction_score = max(0, min(25, friction_score))

    # 4. Clarity / Low Jargon (0-15)
    jargon_hits = sorted({w for w in words_all if w in JARGON_WORDS})
    clarity_score = max(0, 15 - len(jargon_hits) * 3)
    if jargon_hits:
        issues.append(f"Heavy jargon detected ({', '.join(jargon_hits[:5])}). Lead with plain-English intuition first.")
    else:
        wins.append("Zero heavy jargon walls; accessible to beginners.")

    # 5. Ending Pull / Cliffhanger (0-15)
    end_text = " ".join(t for _, t in turns[-2:]).lower()
    end_score = 5
    if any(k in end_text for k in ("tomorrow", "before", "morning", "next", "if not", "deal", "fair enough", "?")):
        end_score += 10
        wins.append("Ending plants a clear deadline, bet, or open question pulling into the next scene.")
    else:
        issues.append("Ending feels flat. Close on a deadline, unanswered question, or reversal.")
    end_score = max(0, min(15, end_score))

    total = hook_score + pacing_score + friction_score + clarity_score + end_score
    est_seconds = round(total_words / 2.2, 1)  # ~132 wpm calm dramatic delivery

    grade = "VIRAL-READY" if total >= 82 else "STRONG" if total >= 68 else "NEEDS WORK"
    return {
        "score": total,
        "grade": grade,
        "estimated_runtime_sec": est_seconds,
        "turns": len(turns),
        "speakers": len(speakers),
        "total_words": total_words,
        "breakdown": {
            "hook": f"{hook_score}/25",
            "pacing": f"{pacing_score}/20",
            "conflict": f"{friction_score}/25",
            "clarity": f"{clarity_score}/15",
            "ending_pull": f"{end_score}/15",
        },
        "wins": wins,
        "fixes": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Score a script for hook strength, pacing, friction, and retention.")
    parser.add_argument("input", type=Path, help="Plain text script file (one line per turn, e.g. 'NAME: line').")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args()

    result = score_script(args.input.read_text(encoding="utf-8-sig"))
    if args.json:
        print(json.dumps(result, indent=2))
        return 0

    print(f"velmo Virality & Retention Score: {result['score']}/100  [{result['grade']}]")
    print(f"Runtime estimate: ~{result['estimated_runtime_sec']}s ({result['turns']} turns, {result['speakers']} speakers, {result['total_words']} words)")
    print("\nBreakdown:")
    for k, v in result["breakdown"].items():
        print(f"  - {k:<12} {v}")
    if result["wins"]:
        print("\nStrengths:")
        for w in result["wins"]:
            print(f"  + {w}")
    if result["fixes"]:
        print("\nRecommended Fixes:")
        for fx in result["fixes"]:
            print(f"  ! {fx}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
