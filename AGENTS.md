# Animations Workspace (`AGENTS.md`)

9:16 and 16:9 math- and science-explainer pipeline built on **ManimGX 0.1.1**, `kit/`, and `./vid`.
Read [llms.txt](file:///home/sachin/Projects/animations/llms.txt) for the ManimGX 0.1.1 engine guide, API cheat sheet, and docs index (`llms-full.txt` has every docs page).

**Working style, gates, voice, sound, and topic defaults** live in [how-to-work-with-me.md](file:///home/sachin/Projects/animations/.agents/rules/how-to-work-with-me.md) and [visual-taste-bar.md](file:///home/sachin/Projects/animations/.agents/rules/visual-taste-bar.md) (both `always_on`); **never break strategy §0**: wrong belief first, then the guess, never give the answer away early (`references/narrative-audit.md`).

## Environment & Commands (Fedora Linux)

- **ManimGX Python**: `~/.local/share/uv/tools/manimgx/bin/python` (uv tool on Python 3.14 with `kit/` deps installed via `--with`: `numpy scipy vosk pyyaml pyloudnorm soundfile edge-tts imageio-ffmpeg pillow sympy manifold3d`). Never reinstall `manimgx` without `--with` all of those packages, or they will be dropped.
- **Pipeline CLI** (from workspace root): `./vid <command>` (runs on the ManimGX uv tool Python, falling back to `.venv/bin/python`).
  - `./vid audition [rates]` — 8 Edge voices × rates → `library/audition/index.html`
  - `./vid voice <slug> [S01 …]` — Gemini TTS: voices each section in 1 request (run *before* `readthrough`)
  - `./vid readthrough <slug>` — voices every beat → `build/readthrough.wav` + `.json`, prints duration & WPM
  - `./vid render <slug> draft|final [--only s05] [--background] [--force]` — renders `scenes/sNN_*.py` in order, hash-cached, stitches (not with `--only`)
  - `./vid mix <slug> <profile>` — music bed + ducking + −14 LUFS master → `build/<profile>/mixed.mp4`
  - `./vid captions <slug> [profile]` — draws `[captions] style = "glass"` onto `mixed.mp4` → `captioned.mp4`
  - `./vid qa <slug> <profile> [video.mp4]` — `qa/report.md` / `.json`, `qa/frames/safe_<profile>.png`
  - `./vid deliver <slug>` — encodes `deliver/youtube.mp4`, `instagram.mp4`, `cover.png`, `captions.srt`, `metadata.md`, then runs QA
- **Inspect & Render (Memory-Capped, One at a Time)**:
  `./vid render` applies the memory cap (`VID_MEM`, default `9G`) and one-render lock itself; set `VID_MEM=7G VID_SWAP=3G` when other apps are open (`9G` still OOM'd an open app on 2026-11-28). `manimgx inspect`, direct `manimgx render`, `kit.stills`, and heavy check scripts are **not** capped or locked — always wrap them manually (`MemoryMax=7G -p MemorySwapMax=3G` with other apps open; `9G`/`4G` when dedicated):
  ```bash
  VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
    ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/s01_hook.py S01Hook -o videos/<slug>/build/inspect/s01.png

  VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
    ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/s01_hook.py S01Hook -t 1.0,2.5,end -o videos/<slug>/build/inspect/s01_t.png

  PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
    ~/.local/share/uv/tools/manimgx/bin/python -m kit.stills <scene.py> <Class> <time> <out.png>
  PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m kit.seams <slug> draft
  ```
- **Viewing outputs**: Give the user the file path (or `xdg-open <path>` if requested).
- **Gemini API key**: `~/.config/gemini/api_key` (`chmod 600`), read by `kit/gemini_voice.py`. **Never copy API keys or secrets into any workspace file.**
- **Voice swap without re-rendering**: `videos/honest-map/sound/refit_voice.py` lays the new voice on the old word timeline, then `./vid mix <slug> final` and remux into `deliver/`.
- **TTS notes**: Gemini free tier is 10 requests/day per model (`./vid voice <slug>` or 1 whole-script request); word timings come from Vosk (`library/models/vosk-model-small-en-us-0.15`, no PyTorch needed); `FAL_KEY` is not set up; `edge-tts` is the free draft voice.

## ManimGX notes from source (0.1.1)

- Frame 14.2 × 8 units. `inspect` writes a storyboard PNG and flags layout problems: look at it.
- `m.ImageMobject(np_array)` shows a numpy RGBA image; swap frames per tick with `img.paint = img.paint.but(texture=read_only_uint8_array)` (good for numpy simulations).
- Sound mixes at 48 kHz, AAC-LC 224 kbps/channel. `self.add_sound(path, time_offset=, gain=)`, `Sound.duck(db)` dips music under any Speech (fixed 0.15 s / 0.5 s ramps).
- `self.say(script, *anims)`: `[brackets]` mark animation spans, so audio tags cannot go in the script; wrap the voice to add them. Any callable `text -> m.Speech` (frozen dataclass = cache key) works as `voice`; cached in `voice/`.
- `self.add_subcaption(text, duration, offset)`; render writes `.srt` beside the MP4.

## Pipeline & Workspace Hygiene (Non-Negotiable)

- **AGY Lean Pipeline (3 gates; backup in `.agents/backup-claude-max/`)**: stop at every gate, never self-approve.
  - **Gate 1 (Audio)**: quick fact check + `script.md` + `edge-tts` draft WAV → after wording approval by ear, 1 Gemini `Puck` request → final WAV. (No mandatory `narrative_audit.md` or isolated cold-read subagent.)
  - **Gate 2 (S01 Hook)**: skip `shots.yaml`, `lookdev.py` stills, and `motion.py`; build `look.py` + `scenes/common.py` + `s01_hook.py` directly, inspect, render S01 draft. After S01 approval, build remaining scenes in 1–2 batches (inspecting each).
  - **Gate 3 (Final)**: adapt 150 BPM event-timed `soundtrack.py` → `./vid render final` → `./vid mix final` → `./vid deliver` → `./vid qa`. Skip `video-review` subagent and parallel QA subagents unless explicitly asked.
- **Session ritual**: start by reading `videos/<slug>/project.toml` and checking files on disk (`decisions.md` and `NOTES.md` are optional); end by updating `[gates]` in `project.toml`.
- **Protected paths**: never edit or delete `CLAUDE.md`, `.claude/`, `videos/`, `kit/`, or `archive/` unless explicitly instructed for a specific video task.
- **Save finished videos**: "Save it as usual" means copying `videos/<slug>/deliver/*` into `~/Videos/<slug>/` (does not mark Gate 3 / Gate E or post).

## Workspace Index

- **Rules**: [how-to-work-with-me.md](file:///home/sachin/Projects/animations/.agents/rules/how-to-work-with-me.md), [visual-taste-bar.md](file:///home/sachin/Projects/animations/.agents/rules/visual-taste-bar.md)
- **Reference index**: [references/README.md](file:///home/sachin/Projects/animations/references/README.md)
- **Script craft & narration**: [references/script-craft.md](file:///home/sachin/Projects/animations/references/script-craft.md), [references/longform-narration.md](file:///home/sachin/Projects/animations/references/longform-narration.md), [references/narrative-audit.md](file:///home/sachin/Projects/animations/references/narrative-audit.md)
- **Channel strategy & taste**: [references/channel-strategy.md](file:///home/sachin/Projects/animations/references/channel-strategy.md), [references/why-braess-worked.md](file:///home/sachin/Projects/animations/references/why-braess-worked.md), [references/taste.md](file:///home/sachin/Projects/animations/references/taste.md), [references/taste-log.md](file:///home/sachin/Projects/animations/references/taste-log.md), [references/media-mix.md](file:///home/sachin/Projects/animations/references/media-mix.md)
- **Idea bank** (searched, made, dropped ideas): [videos/ideas/README.md](file:///home/sachin/Projects/animations/videos/ideas/README.md)
- **Audience playbook** (topics, hooks, platforms, evidence): [references/shorts-playbook.md](file:///home/sachin/Projects/animations/references/shorts-playbook.md)
- **Engine guide**: [llms.txt](file:///home/sachin/Projects/animations/llms.txt), [references/manifold3d.md](file:///home/sachin/Projects/animations/references/manifold3d.md)
- **Pipeline toolkit**: `kit/` (`short.py`, `three.py`, `meshes.py`, `layout.py`, `look.py`, `script.py`, `narrate.py`, `gemini_voice.py`, `build.py`, `mix.py`, `caption_layer.py`, `captions.py`, `audiogram.py`, `qa.py`, `deliver.py`, `stills.py`, `seams.py`, `sfx.py`, `cli.py`)
- **Project templates**: `templates/project/` (`project.toml`, `decisions.md`, `shots.yaml`)
- **Visual quality bar**: [library/bar/BAR.md](file:///home/sachin/Projects/animations/library/bar/BAR.md) (`pass/`, `fail/` keyframes & filmstrips)
- **Skills** (`.agents/skills/`):
  - `find-video-idea` — Bucket-3 STEM discovery, anti-canon filter, 2 active lanes, Shorts Lab → 16:9 flagship
  - `short-pipeline` — Session-start ritual, 3-gate AGY Lean enforcement, stage routing
  - `short-research` — Quick fact check / `brief.md` (minimal `checks.py`, `facts.yaml`, `sources.md` for `vid qa`/`deliver`) → Gate 1
  - `short-script` — `script.md`, `lexicon.yaml`, `134–140 wpm` pacing (optional `narrative-audit.md` / cold read) → Gate 1
  - `short-narration` — Edge drafting & Gemini `Puck` final voicing, `./vid readthrough` → Gate 1
  - `short-storyboard` — 9:16 safe zones (`kit/layout.py`), motion-first bar, continuity (optional `shots.yaml`) → Gate 2 / 3
  - `short-lookdev` — `look.py`, on-screen lettering, mixed media (optional Gate C stills/preview) → Gate 2
  - `manimgx-scene` — `scenes/common.py`, `s01_hook.py` first → Gate 2, then remaining scenes in 1–2 batches
  - `manimgx-3d` — 3D/PBR camera, `kit.three`, materials, `manifold3d`, 3D QA
  - `short-sound` — 150 BPM event-timed beat & SFX, audiograms/spectrograms, `./vid mix` → Gate 3
  - `short-qa` — `./vid qa`, seams, `issues.md`, phone checklist → Gate 3
  - `short-deliver` — Poster cover (`board/thumb.py`), `./vid deliver` (1080×1920 CFR, cover, SRT, metadata) → Gate 3
  - `video-review` — Optional independent art-director review against `library/bar/` (only when explicitly asked)
