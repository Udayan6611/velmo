<p align="center">
  <h1>velmo</h1>
  <p><strong>Continuous, drama-grade multi-shot AI video scenes. Built as a single agent skill.</strong></p>
  <p>Turn any script, chapter, or PDF into locked-continuity scenes with visual storyboards, 3-ref shot chaining, shot-safe dialogue, smooth dissolves, and frame-level QC.</p>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/ffmpeg-required-007808?style=flat-square&logo=ffmpeg&logoColor=white" alt="FFmpeg">
  <img src="https://img.shields.io/badge/agents-Claude%20%7C%20Codex%20%7C%20Cursor%20%7C%20Antigravity-111111?style=flat-square" alt="Compatible Agents">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4"><img src="https://img.shields.io/badge/demo-watch%2092s%20master-E50914?style=flat-square" alt="Watch Demo"></a>
</p>

<p align="center">
  <a href="#demo">Demo</a> ·
  <a href="#why-velmo">Why velmo</a> ·
  <a href="#quick-start">Quick Start</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#prerequisites">Prerequisites</a> ·
  <a href="#workflow">Workflow</a>
</p>

---

## Demo

**Real 12-shot continuous scene built with velmo:** `92.7s` · `1280x720` · `24fps` · `-16 LUFS` · Zero slideshows.

<p align="center">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4">
    <img src="examples/thoughtx_ep01_s1/storyboard.png" alt="velmo 7-panel continuity storyboard" width="100%">
  </a>
</p>

<table>
  <tr>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_s1_opening.png" alt="S1 opening shot"><br>
      <sub><strong>S1: Opening Establishing</strong><br>Locked logo, character already inside</sub>
    </td>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_s5_closeup.png" alt="S5 close-up"><br>
      <sub><strong>S5: Chained Close-Up</strong><br>Matched face, wardrobe, lamp, bokeh</sub>
    </td>
    <td align="center" width="33%">
      <img src="examples/thoughtx_ep01_s1/frame_title_card.png" alt="S7 title card"><br>
      <sub><strong>S7: Title Overlay</strong><br>Skia card faded over live closing shot</sub>
    </td>
  </tr>
</table>

<p align="center">
  <a href="examples/thoughtx_ep01_s1/scene1_master.mp4"><strong>Watch the full 12-shot master video (scene1_master.mp4)</strong></a>
</p>

---

## Why velmo

Most AI video workflows give you disconnected montage clips, teleporting rooms, cut-off sentences, and flat narration over stock B-roll. **velmo** enforces real film-set continuity rules that work with any AI coding agent and any video generator.

| Common AI Video Failure | How velmo Fixes It |
| :--- | :--- |
| Disconnected rooms & shifting logos | `templates/location_bible.md` locks the 180° axis, props, lighting, and exact signage spelling |
| Wasted video credits on bad framing | Generates **one visual storyboard sheet** from 3 anchor stills and pauses for approval first |
| Characters morphing between cuts | **3-ref chaining**: `[prev_last_frame.png, storyboard.png, speaker_only.png]` |
| Wrong speaker saying another line | **Speaker-only lock** ensures only the active speaker appears from frame 1 to end |
| Speech cut off mid-sentence | `split_dialogue.py` splits turns over 16 words into shot-safe `<= 8s` clips |
| Creepy default AI smiles | Explicit mood lock (`NO smiling`) + exact quoted dialogue for native lip-sync |
| Hard audio pops & rounded borders | `assemble_scene.py` crops thin borders, adds `0.30s` dissolves, and normalizes to `-16 LUFS` |

---

## Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/Udayan6611/velmo.git
cd velmo

# 2. Install minimal core dependencies (skia-python, numpy, pillow)
pip install -r requirements.txt

# 3. Run preflight check
python scripts/check_setup.py
```

### Use as an Agent Skill

Copy `SKILL.md` (plus `scripts/` and `templates/`) into your agent's skills directory:

| Agent | Skill Directory |
| :--- | :--- |
| Antigravity | `.agents/skills/velmo/` |
| Claude Code | `.claude/skills/velmo/` |
| Codex / Cursor / Windsurf | Your workspace skills folder |

---

## Commands

| Task | Command |
| :--- | :--- |
| Check machine setup | `python scripts/check_setup.py` |
| Score hook, pacing, conflict & retention (0-100) | `python scripts/virality_finder.py dialogue.txt` |
| Split long lines into `<= 8s` shot-safe chunks | `python scripts/split_dialogue.py dialogue.txt --max-words 16` |
| Extract `start` / `mid` / `end` QC & handoff frames | `python scripts/extract_handoff.py shots/s1.mp4 --out qc/s1` |
| Assemble smooth master MP4 (`-16 LUFS`) | `python scripts/assemble_scene.py shots/ -o master.mp4 --kicker "STUDIO · EP 1" --title "SCENE ONE"` |

Pass `--crop-border s5b.mp4 s5c.mp4` to `assemble_scene.py` to strip thin rounded borders automatically.

---

## Prerequisites

### Core (Required)
- **Python 3.10+**
- **FFmpeg** on `PATH`
- **Packages:** `skia-python`, `numpy`, `pillow` (installed via `requirements.txt`)
- **Any skill-compatible agent:** Claude Code, Codex, Cursor, Windsurf, Gemini CLI, or Antigravity

### Video Generator (Choose One)

| Backend | Setup | Cost |
| :--- | :--- | :--- |
| **Google Flow (Automated)** | Install `flow-connector-cli` + browser extension; keep a logged-in, visible `flow.google.com` tab open (side panel open on free plan) | Zero API cost |
| **Bring Your Own Generator** | Generate clips manually in **Veo, Kling, Runway, Sora, or Muse Video 2**, save to `shots/`, and run `assemble_scene.py` | Provider pricing |

### Optional Audio / TTS
- **Default:** Native lip-synced dialogue inside the video model (best acting and timing).
- **Optional:** Pair or replace tracks with local TTS (`VoiceStudio`, `Kokoro`) or cloud TTS (`ElevenLabs`, `OpenAI`).

---

## Workflow

```text
Script ──▶ virality_finder.py ──▶ split_dialogue.py (<= 16 words/shot)
                                          │
                                          ▼
        Location Bible + 3 Anchor Stills (room, char A, char B)
                                          │
                                          ▼
                Visual Storyboard Sheet (Approve before video!)
                                          │
                                          ▼
     Sequential Shot Generation: [prev_end.png, storyboard.png, speaker.png]
                                          │
                                          ▼
           extract_handoff.py (Mandatory visual QC on every shot)
                                          │
                                          ▼
      assemble_scene.py (Border crop + 0.30s xfade + title card + -16 LUFS)
```

---

## Project Structure

```text
velmo/
├── SKILL.md                     # Universal cross-agent workflow rules
├── requirements.txt             # Minimal Python dependencies
├── scripts/
│   ├── check_setup.py           # Preflight setup validator
│   ├── virality_finder.py       # Hook, pacing, friction & retention scorer (0-100)
│   ├── split_dialogue.py        # Shot-safe dialogue splitter
│   ├── extract_handoff.py       # QC frame & handoff extractor
│   └── assemble_scene.py        # Smooth xfade/acrossfade + title card + loudnorm
├── templates/
│   ├── location_bible.md        # 180° axis, props, signage & lighting lock
│   └── shot_prompt_rules.md     # Speaker-only lock, quoted speech & mood rules
└── examples/
    └── thoughtx_ep01_s1/        # Verified 12-shot demo, storyboard & sample frames
```

---

## Roadmap

- [ ] Optional MCP wrapper for one-click IDE integration
- [ ] Auto-detect rounded frame borders without passing filenames manually
- [ ] JSON shot-manifest runner for batch scene assembly
- [ ] Built-in subtitle styling aligned to exact shot boundaries

## License

[MIT](LICENSE)
