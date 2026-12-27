---
name: velmo
description: Produces continuous, drama-grade multi-shot AI video scenes with locked characters, locations, 180-degree screen axis, visual storyboards, 3-ref shot chaining, zero cut-off dialogue, smooth xfade/acrossfade assembly, and mandatory frame QC. Works with Google Flow (via flow-connector-cli) or any AI video generator.
---

# velmo: Continuous Multi-Shot AI Drama Workflow

Use this skill whenever the user wants a **real, continuous narrative video scene or series episode**: never a slideshow, never disconnected montage clips, never robotic TTS lectures.

## Core Rules (Never Break These)

1. **No Blank Establishing Rooms:** Never generate an empty room and pop characters in later. The lead character is already present inside frame 1.
2. **Lock the 180° Axis & Location Bible First:** Before generating anything, fill out `templates/location_bible.md` (door side, window side, lighting key, props, exact wall logo spelling, character wardrobe).
3. **One Visual Storyboard Before Spending Video Credits:**
   - Generate 3 anchor stills (`room.png`, `char_a.png`, `char_b.png`).
   - Generate **one multi-panel storyboard sheet** anchored to those 3 stills.
   - **Stop for user approval** before generating video clips.
4. **3-Ref Chained Video Continuity:**
   - For every sequential shot, attach exactly 3 image refs (safe across older Flow Connector builds):
     `[prev_last_frame.png, storyboard.png, speaker_only.png]`
   - **Speaker-Only Lock:** When a character speaks alone, pass **only that speaker's close-up frame** (never the other character's close-up!) and explicitly state: `ONLY <NAME> is visible on screen from frame one to the end.` This prevents wrong-speaker voice crossovers.
5. **Score Retention & Prevent Cut-Off Dialogue (`<= 8s` Shot Rule):**
   - Run `python scripts/virality_finder.py` on the approved script to check hook strength, pacing, friction, clarity, and ending pull (fix any weak beats before spending video credits).
   - Run `python scripts/split_dialogue.py --json scene.json` on the approved script. Any line longer than ~16 words MUST be split across two consecutive clips before generation.
   - Put **exact word-for-word dialogue inside quotes** in the prompt for native lip-sync.
   - Always specify mood explicitly (`serious, tired, worried expression, NO smiling`) so models do not drift into polite smiles.
   - Always end prompts with: `no background music, no subtitles`.
6. **Mandatory Visual QC Before Claiming Done:**
   - After every clip, run `python scripts/extract_handoff.py <clip.mp4> --out qc/<shot> --sheet` and **inspect the extracted `contact_sheet.png`** (plus `end.png`) for: logo spelling, face/wardrobe match, speaker identity, unwanted borders, and expression.
7. **Smooth Broadcast Assembly:**
   - Run `python scripts/assemble_scene.py shots/ --auto-crop-border` (or `--manifest scene.json`) to auto-probe mixed clip durations without `ffprobe`, normalize to `1280x720@24fps`, trim detected thin dark/rounded borders, join shots with `0.30s` `xfade=fade` + `acrossfade`, fade in an understated Skia title card on the final shot, and normalize audio to **`-16 LUFS`**.
   - Visually inspect at least 2 final frames from the assembled master before handing it over.

## Prerequisites & Backend Selection

Run `python scripts/check_setup.py` first.
- **If `flow-auto` is installed and connected:** Use `flow-ingredients-to-video` with the 3-image chaining rule (`--model omni-flash --duration 8 --resolution 720p --aspect-ratio 16:9`). Avoid passing `--video` alongside `--image` on Flow Connector `v1.0.11`. Always remind the user to keep the Flow tab visible and side panel open on the free plan.
- **If using another generator (Veo, Kling, Runway, Sora, Muse Video 2):** Emit ready-to-paste prompts following `templates/shot_prompt_rules.md`, let the user drop clips in `shots/`, and run `scripts/assemble_scene.py`.
