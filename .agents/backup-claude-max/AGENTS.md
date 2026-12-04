# Animations Workspace (`AGENTS.md`)

9:16 and 16:9 math- and science-explainer pipeline built on **ManimGX 0.1.1**, `kit/`, and `./vid`.
Read [llms.txt](file:///home/sachin/Projects/animations/llms.txt) for the ManimGX 0.1.1 engine guide, API cheat sheet, and docs index (`llms-full.txt` has every docs page).

**Working style, gates, voice, sound, and topic defaults** live in [how-to-work-with-me.md](file:///home/sachin/Projects/animations/.agents/rules/how-to-work-with-me.md) (`always_on`) and [visual-taste-bar.md](file:///home/sachin/Projects/animations/.agents/rules/visual-taste-bar.md); **never break strategy §0**: wrong belief first, then the guess, never give the answer away early (`reference/narrative-audit.md`).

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
- **Voice swap without re-rendering**: `videos/ocean-waves/sound/refit_voice.py` lays the new voice on the old word timeline, then `./vid mix <slug> final` and remux into `deliver/`.
- **TTS notes**: Gemini free tier is 10 requests/day per model (`./vid voice <slug>` or 1 whole-script request); word timings come from Vosk (`library/models/vosk-model-small-en-us-0.15`, no PyTorch needed); `FAL_KEY` is not set up; `edge-tts` is the free draft voice.

## ManimGX notes from source (0.1.1)

- Frame 14.2 × 8 units. `inspect` writes a storyboard PNG and flags layout problems: look at it.
- `m.ImageMobject(np_array)` shows a numpy RGBA image; swap frames per tick with `img.paint = img.paint.but(texture=read_only_uint8_array)` (good for numpy simulations).
- Sound mixes at 48 kHz, AAC-LC 224 kbps/channel. `self.add_sound(path, time_offset=, gain=)`, `Sound.duck(db)` dips music under any Speech (fixed 0.15 s / 0.5 s ramps).
- `self.say(script, *anims)`: `[brackets]` mark animation spans, so audio tags cannot go in the script; wrap the voice to add them. Any callable `text -> m.Speech` (frozen dataclass = cache key) works as `voice`; cached in `voice/`.
- `self.add_subcaption(text, duration, offset)`; render writes `.srt` beside the MP4.

## Pipeline & Workspace Hygiene (Non-Negotiable)

- **Gates (A, B, C, E; no Gate D)**: stop at every gate, never self-approve. Gate B requires `build/review/narrative_audit.md` + isolated cold read before any Gemini request; Gate C re-checks SHOTs; Gate E audits chapters, title, cover, and description. No `scenes/` before Gate C closes (only `board/motion.py` after Gate C step 1 stills). During Build: **build one scene, show it, wait**.
- **Minimum AI Review**: `video-review` runs **once per video** in a fresh isolated subagent (`invoke_subagent`) on the final render before Gate E (pass ONLY `<slug>`, `<stage>`, `<frames>`, `[out]`; fix BUGs and check fixes on single frames with no second round; show TASTE points once). Details: [visual_review.md](file:///home/sachin/Projects/animations/.agents/skills/short-pipeline/references/visual_review.md).
- **Session ritual**: start by reading `videos/<slug>/project.toml`, `decisions.md`, and `NOTES.md`; end by updating `[gates]`, appending creative decisions to `decisions.md`, and logging friction to `NOTES.md`.
- **Protected paths**: never edit or delete `CLAUDE.md`, `.claude/`, `videos/`, `kit/`, or `archive/` unless explicitly instructed for a specific video task.
- **Save finished videos**: "Save it as usual" means copying `videos/<slug>/deliver/*` into `~/Videos/<slug>/` (does not mark Gate E or post).

## Workspace Index

- **Rules**: [how-to-work-with-me.md](file:///home/sachin/Projects/animations/.agents/rules/how-to-work-with-me.md), [visual-taste-bar.md](file:///home/sachin/Projects/animations/.agents/rules/visual-taste-bar.md)
- **Script craft & narration**: [reference/script-craft.md](file:///home/sachin/Projects/animations/reference/script-craft.md), [reference/narration-reference.md](file:///home/sachin/Projects/animations/reference/narration-reference.md), [reference/longform-narration.md](file:///home/sachin/Projects/animations/reference/longform-narration.md), [reference/narrative-audit.md](file:///home/sachin/Projects/animations/reference/narrative-audit.md)
- **Channel strategy & taste**: [reference/channel-strategy.md](file:///home/sachin/Projects/animations/reference/channel-strategy.md), [reference/why-braess-worked.md](file:///home/sachin/Projects/animations/reference/why-braess-worked.md), [reference/taste.md](file:///home/sachin/Projects/animations/reference/taste.md), [reference/taste-log.md](file:///home/sachin/Projects/animations/reference/taste-log.md), [reference/media-mix.md](file:///home/sachin/Projects/animations/reference/media-mix.md)
- **Idea bank** (searched, made, dropped ideas): [videos/ideas/README.md](file:///home/sachin/Projects/animations/videos/ideas/README.md)
- **Audience playbook** (topics, hooks, platforms, evidence): [reference/shorts-playbook.md](file:///home/sachin/Projects/animations/reference/shorts-playbook.md)
- **Engine guide**: [llms.txt](file:///home/sachin/Projects/animations/llms.txt), [reference/manifold3d.md](file:///home/sachin/Projects/animations/reference/manifold3d.md)
- **Pipeline toolkit**: `kit/` (`short.py`, `three.py`, `meshes.py`, `layout.py`, `look.py`, `script.py`, `narrate.py`, `gemini_voice.py`, `build.py`, `mix.py`, `caption_layer.py`, `captions.py`, `audiogram.py`, `qa.py`, `deliver.py`, `stills.py`, `seams.py`, `sfx.py`, `cli.py`)
- **Project templates**: `templates/project/` (`project.toml`, `decisions.md`, `shots.yaml`)
- **Visual quality bar**: [library/bar/BAR.md](file:///home/sachin/Projects/animations/library/bar/BAR.md) (`pass/`, `fail/` keyframes & filmstrips)
- **Skills** (`.agents/skills/`):
  - `find-video-idea` — Stage 0: Braess-shape + comment-argument topic discovery & scoring
  - `short-pipeline` — Session-start ritual, gate enforcement, stage routing
  - `short-research` — Stage 1: `brief.md`, `facts.yaml`, `sources.md`, `checks.py` → Gate A
  - `short-script` — Stage 2: `script.md`, `lexicon.yaml`, narrative audit, pacing → Gate B
  - `short-narration` — Stage 2: Edge drafting & Gemini `Puck` final voicing, read-through
  - `short-storyboard` — Stage 3: `board/shots.yaml`, 9:16 safe zones, motion-first bar → Gate C
  - `short-lookdev` — Stage 3: `look.py`, hero stills, phone sheet, hook motion preview → Gate C
  - `manimgx-scene` — Stage 4: `scenes/common.py`, `sNN_*.py`, one-scene-at-a-time inspect/render loop
  - `manimgx-3d` — Stage 4: 3D/PBR camera, `kit.three`, materials, `manifold3d`, 3D QA
  - `short-sound` — Stage 5: event-timed beat & SFX, audiograms/spectrograms, `vid mix`
  - `short-qa` — Stage 6: `vid qa`, seams, one final visual review, `issues.md`, phone checklist → Gate E
  - `short-deliver` — Stage 7: poster cover, `vid deliver` (1080×1920 CFR, cover, SRT, metadata) → Gate E
  - `video-review` — Isolated independent art-director review against `library/bar/` (once per video on final render)
