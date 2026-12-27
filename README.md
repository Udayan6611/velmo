# velmo

**Turn any script, chapter, or dense PDF into a continuous, drama-grade multi-shot AI video scene — not a slideshow.**

Most AI video workflows generate disconnected montage clips, teleporting characters, random smiling, cut-off dialogue, and robotic voiceovers. **velmo** is a battle-tested **agent skill + lightweight Python toolkit** that enforces real filmmaking continuity across **any** skill-compatible coding agent (**Antigravity, Claude Code, Codex, Cursor, Windsurf, Gemini CLI**) and **any** AI video generator.

![velmo 7-panel continuity storyboard](examples/thoughtx_ep01_s1/storyboard.png)

| Opening Establishing (`S1`) | Close-Up Continuity (`S5`) | Title Card Overlay (`S7`) |
|---|---|---|
| ![Opening](examples/thoughtx_ep01_s1/frame_s1_opening.png) | ![Close-Up](examples/thoughtx_ep01_s1/frame_s5_closeup.png) | ![Title](examples/thoughtx_ep01_s1/frame_title_card.png) |

*Real verified demo inside [`examples/thoughtx_ep01_s1/`](examples/thoughtx_ep01_s1/): 12 continuous shots, 100% locked room/logo/wardrobe/faces, zero cut-off dialogue, smooth `0.30s` dissolves, and `-16 LUFS` broadcast loudness — **[watch `scene1_master.mp4`](examples/thoughtx_ep01_s1/scene1_master.mp4)**.*

---

## Why velmo Works (The 6 Rules Learned the Hard Way)

1. **Drama Over Slideshows** — Write natural human dialogue with mixed sentence lengths and real stakes. Never lecture or stack textbook bullets on screen.
2. **Location & Character Anchor Bible** — Lock room layout, lighting, wall logo, outfits, and the **180° camera axis** before shooting a single frame (`templates/location_bible.md`).
3. **Visual Storyboard Sheet First** — Generate one multi-panel storyboard image anchored to your room + character stills and approve it *before* spending video credits.
4. **3-Ref Chained Shot Continuity** — Every next shot attaches `(prev_last_frame.png, storyboard.png, speaker_only.png)` — preventing teleporting rooms, wardrobe drift, and wrong-speaker voice crossovers.
5. **Auto-Split Dialogue + Anti-Smile Lock** — Automatically splits lines longer than ~16 words into `<= 8s` shots (`scripts/split_dialogue.py`) so nothing gets cut off mid-sentence, and locks explicit mood (`NO smiling`) with exact quoted speech.
6. **Smooth Broadcast Assembly + Visual QC** — Crops rounded AI borders automatically, stitches clips with `0.30s` `xfade=fade` + `acrossfade`, adds a Skia title overlay, normalizes to `-16 LUFS` (`scripts/assemble_scene.py`), and extracts mandatory QC frames before you claim done (`scripts/extract_handoff.py`).

---

## Prerequisites

### 1. Required (Core — Works With Any Generator)
- **Python 3.10+**
- **`ffmpeg`** installed and on `PATH`
- **Python deps:** `pip install -r requirements.txt` (`skia-python`, `numpy`, `pillow`)
- **Any skill-compatible AI agent:** Antigravity, Claude Code, Codex, Cursor, Windsurf, or Gemini CLI

### 2. Video Generation Backend (Pick One)
- **Option A — Automated Zero-API-Cost (Default Guide):** **Google Flow** + [`flow-connector-cli`](https://www.npmjs.com/package/flow-connector-cli) + its browser extension *(requires an open, logged-in, visible `flow.google.com` tab in Chrome/Brave; keep the side panel open on the free plan)*.
- **Option B — Bring Your Own Generator:** Works identically with **Veo, Kling, Runway, Sora, or Muse Video 2**. Generate shots following `SKILL.md`, save them as `s1.mp4`, `s2.mp4`, … and run `scripts/assemble_scene.py`.

### 3. Optional External Voice / Audio
- **Native lip-synced dialogue** inside the video model is the default (recommended for drama scenes).
- You can optionally mute/blend clips with local TTS (**VoiceStudio**, **Kokoro**) or cloud TTS (**ElevenLabs**, **OpenAI**).

---

## Quick Start

```bash
# 1. Clone into your agent skills folder (or anywhere)
git clone https://github.com/Udayan6611/velmo.git
cd velmo

# 2. Install tiny core dependencies
pip install -r requirements.txt

# 3. Verify your machine (checks Python, ffmpeg, deps, and optional flow-auto)
python scripts/check_setup.py
```

### Core CLI Helpers

```bash
# Score your script for hook strength, pacing, tension & retention BEFORE spending credits
python scripts/virality_finder.py dialogue.txt

# Split long dialogue lines into <= 8s shot-safe chunks
python scripts/split_dialogue.py dialogue.txt --max-words 16

# Extract the exact last frame for chaining + 3 QC frames from a generated clip
python scripts/extract_handoff.py shots/s1.mp4 --out qc/s1

# Assemble clips with border-crop, 0.30s xfade + acrossfade, optional title card & -16 LUFS
python scripts/assemble_scene.py shots/ -o master.mp4 --kicker "STUDIO · EPISODE 1" --title "THE BROKEN RULEBOOK"
```

---

## Repository Layout

```text
velmo/
├── SKILL.md                     # Universal agent instructions (copy to .agents/skills/velmo/)
├── requirements.txt             # Minimal Python dependencies
├── scripts/
│   ├── check_setup.py           # Preflight check (Python, ffmpeg, Skia, optional flow-auto)
│   ├── virality_finder.py       # Hook, pacing, conflict, clarity & ending-pull scorer (0-100)
│   ├── split_dialogue.py        # Shot-safe dialogue splitter (prevents cut-off speech)
│   ├── extract_handoff.py       # Extracts last frame + multi-point QC PNGs
│   └── assemble_scene.py        # Smooth xfade/acrossfade + border crop + title card + loudnorm
├── templates/
│   ├── location_bible.md        # 180-degree axis, lighting, props & wardrobe lock template
│   └── shot_prompt_rules.md     # Exact quoted dialogue, speaker-only lock & anti-smile rules
└── examples/
    └── thoughtx_ep01_s1/        # Real verified 12-shot demo storyboard & frames
```

## License

MIT — use it freely, build something unforgettable.
