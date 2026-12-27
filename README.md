<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/velmo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/velmo-light.svg">
    <img alt="velmo" src="assets/velmo-light.svg" width="290">
  </picture>
</p>

<h3 align="center">Continuous multi-shot AI drama scenes from a single agent skill.</h3>
<p align="center">Free, MIT, no signup. Works with Claude Code, Codex, Cursor, Windsurf, Gemini CLI, and Antigravity.</p>

<p align="center">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4"><strong>Watch Demo</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#install"><strong>Install</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#what-it-fixes"><strong>What It Fixes</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#prerequisites"><strong>Prerequisites</strong></a>
  &nbsp;&bull;&nbsp;
  <a href="#commands"><strong>Commands</strong></a>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/ffmpeg-required-007808?style=flat-square&logo=ffmpeg&logoColor=white" alt="FFmpeg">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4"><img src="https://img.shields.io/badge/demo-92s%20%7C%2012%20shots-E50914?style=flat-square" alt="Watch 92s Demo"></a>
</p>

<p align="center">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4">
    <img src="examples/thoughtx_ep01_s1/storyboard.png" alt="7-panel continuity storyboard generated before spending video credits" width="100%">
  </a>
</p>

<table>
  <tr>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_s1_opening.png" alt="S1 opening"><br>
      <sub><strong>S1: Opening</strong><br>Locked signage, character already inside</sub>
    </td>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_s5_closeup.png" alt="S5 close-up"><br>
      <sub><strong>S5: Close-Up</strong><br>Same face, wardrobe, lamp &amp; bokeh</sub>
    </td>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_title_card.png" alt="S7 title card"><br>
      <sub><strong>S7: Title Card</strong><br>Skia overlay faded over closing shot</sub>
    </td>
  </tr>
</table>

<p align="center">
  <sub>Real verified example in <a href="examples/thoughtx_ep01_s1/">examples/thoughtx_ep01_s1/</a>: 12 continuous shots, 92.7s, 1280x720 at 24fps, -16 LUFS. <a href="examples/thoughtx_ep01_s1/scene1_master.mp4"><strong>Watch scene1_master.mp4</strong></a>.</sub>
</p>

---

## Install

Paste this straight into your AI coding agent:

```text
https://github.com/Udayan6611/velmo

install this skill and run python scripts/check_setup.py
```

Or run in one line:

```bash
git clone https://github.com/Udayan6611/velmo.git && cd velmo && pip install -r requirements.txt && python scripts/check_setup.py
```

Copy `SKILL.md`, `scripts/`, and `templates/` into your agent's skills folder (`.agents/skills/velmo/`, `.claude/skills/velmo/`, etc.).

---

## What It Fixes

Most AI video workflows give you disconnected clips, shifting rooms, cut-off sentences, and flat narration over B-roll. **velmo** turns real film-set rules into an executable workflow before you waste a single generation credit:

| What breaks in AI video | What velmo does instead |
| :--- | :--- |
| Blank room pop-ins & shifting logos | `templates/location_bible.md` locks the 180° axis, signage spelling, props, and lighting |
| Bad framing burning video credits | Generates **one visual storyboard sheet** from 3 anchor stills and stops for approval first |
| Characters morphing across cuts | **3-ref chaining**: `[prev_last_frame.png, storyboard.png, speaker_only.png]` |
| Wrong speaker saying another line | **Speaker-only lock** keeps only the active speaker visible from frame 1 to end |
| Dialogue cut off mid-sentence | `split_dialogue.py` splits turns over 16 words into shot-safe `<= 8s` clips |
| Default polite AI smiles | Explicit mood direction (`NO smiling`) + exact quoted speech for native lip-sync |
| Hard pops & rounded borders | `assemble_scene.py` auto-probes clip durations, detects and crops dark rounded borders, adds `0.30s` dissolves, and normalizes to `-16 LUFS` |

---

## Three steps to your first scene

1. **Score & split your script:** Run `virality_finder.py` to check hook, pacing, tension, clarity, and ending pull. Run `split_dialogue.py` so no line runs past 8 seconds.
2. **Lock anchors & storyboard:** Generate 3 anchor stills (`room.png`, `char_a.png`, `char_b.png`) and one multi-panel storyboard sheet. Approve it before spending video credits.
3. **Chain, QC & assemble:** Generate shots sequentially with `extract_handoff.py` checking every shot's start/mid/end frames, then stitch the final master with `assemble_scene.py`.

---

## Prerequisites

- **Core (required):** Python 3.10+, `ffmpeg` on `PATH`, `pip install -r requirements.txt` (`skia-python`, `numpy`, `pillow`).
- **Automated zero-API-cost video (optional):** **Google Flow** + [`flow-connector-cli`](https://www.npmjs.com/package/flow-connector-cli) + its browser extension (keep a logged-in, visible `flow.google.com` tab open; side panel open on the free plan).
- **Any other generator:** Generate clips manually in **Veo, Kling, Runway, Sora, or Muse Video 2**, save to `shots/`, and run `assemble_scene.py`.
- **Voice (optional):** Native lip-synced dialogue is the default. You can also swap in local TTS (`VoiceStudio`, `Kokoro`) or cloud TTS (`ElevenLabs`, `OpenAI`).

---

## Commands

```bash
# Check Python, deps, ffmpeg, and optional flow-auto
python scripts/check_setup.py

# Score hook, pacing, conflict, clarity & ending pull (0-100)
python scripts/virality_finder.py dialogue.txt

# Split long lines into <= 8s shot-safe chunks (+ optional JSON manifest)
python scripts/split_dialogue.py dialogue.txt --max-words 16 --json scene.json

# Extract start / mid / end QC frames + side-by-side contact_sheet.png
python scripts/extract_handoff.py shots/s1.mp4 --out qc/s1 --sheet

# Assemble master MP4 (auto-probed durations, auto border crop, 0.30s xfade, title card, -16 LUFS)
python scripts/assemble_scene.py shots/ -o master.mp4 --auto-crop-border --kicker "STUDIO · EP 1" --title "SCENE ONE"

# Or assemble directly from a reproducible JSON scene manifest
python scripts/assemble_scene.py shots/ --manifest scene.json -o master.mp4
```

### `scene.json` manifest

Generated by `split_dialogue.py --json scene.json` (edit trims, refs, or title before assembling):

```json
{
  "kicker": "STUDIO · EP 1",
  "title": "SCENE ONE",
  "xfade": 0.3,
  "auto_crop_border": true,
  "shots": [
    {
      "id": "S01",
      "file": "s01.mp4",
      "speaker": "KAMLA",
      "line": "Is that the same bug we stayed up fixing on Tuesday?",
      "words": 11,
      "part": 1,
      "total_parts": 1,
      "trim_start": 0.0,
      "duration": 8.0,
      "crop_border": false,
      "refs": []
    }
  ]
}
```

---

## Layout

```text
velmo/
├── assets/                      # Dark/light SVG wordmarks
├── SKILL.md                     # Universal agent rules
├── requirements.txt             # skia-python, numpy, pillow
├── scripts/
│   ├── check_setup.py           # Preflight validator
│   ├── virality_finder.py       # Script retention scorer (0-100)
│   ├── split_dialogue.py        # <= 8s shot-safe dialogue splitter
│   ├── extract_handoff.py       # QC & handoff frame extractor
│   └── assemble_scene.py        # Smooth xfade + title card + -16 LUFS
├── templates/
│   ├── location_bible.md        # 180° axis, signage & lighting lock
│   └── shot_prompt_rules.md     # Speaker-only lock & quoted dialogue rules
└── examples/
    └── thoughtx_ep01_s1/        # Verified 12-shot demo, storyboard & master MP4
```

## License

[MIT](LICENSE)
