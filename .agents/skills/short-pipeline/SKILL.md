---
name: short-pipeline
description: >-
  Orchestrator for the 9:16 SeemsNot explainer Shorts pipeline (ManimGX 0.1.1 + kit + ./vid),
  streamlined for the 3-step / 3-gate AGY Lean workflow. Use when the user says "make a short
  about…", "new video", "where are we on <video>", "continue the <slug> video", "next step", or
  opens a fresh session on a video in videos/<slug>.
---

# Short pipeline: AGY Lean orchestrator

> **No topic yet, or a topic without a vetted angle?** Run `find-video-idea` first (idea bank: `videos/ideas/README.md`; strategy: `references/channel-strategy.md`).
> **Backup:** The original 7-stage Claude Max pipeline is backed up in `.agents/backup-claude-max/` if ever needed.

## Session start (lightweight)

1. Read `videos/<slug>/project.toml` (`[gates]`, `[voice]`, `[mix]`).
2. Check what files exist on disk (`script/`, `scenes/`, `build/`, `deliver/`). Only read `decisions.md` / `NOTES.md` if present.
3. Tell the user in 2–3 lines: last approved gate, what is on disk, and the next step.

## The 3-Step / 3-Gate AGY Lean Pipeline

| Step | What happens | Skills / Tools | Gate: what you SHOW the user |
|---|---|---|---|
| **1. Story & Voice** | Open-source fact check + real `sympy` `research/checks.py` for any numbers/physics (plus real URLs in `research/sources.md` and claims in `research/facts.yaml` for `./vid deliver`) + `script/script.md` + `lexicon.yaml` → `./vid readthrough <slug>` (`edge-tts` WAV). Run spoiler + causal-precision check (`references/narrative-audit.md` §1–4). (For 16:9 flagships, also read `references/longform-narration.md`.) | `short-research`, `short-script`, `short-narration` | **Gate 1 (Audio)**: (a) draft WAV for wording by ear → (b) 1 whole-script Gemini `Puck` request + `./vid readthrough <slug>` → final WAV for delivery |
| **2. Build (Hook first, then rest)** | Read `.agents/rules/visual-taste-bar.md` + `library/bar/BAR.md`; write & validate `look.py` + `scenes/common.py` + `scenes/s01_hook.py` (real modelled/textured assets, never primitive stand-ins), run memory-capped `manimgx inspect`, check frames at phone size, render S01 draft (`./vid render <slug> draft --only s01`). Once S01 is approved, build remaining scenes in 1–2 batches (inspecting each) and stitch full draft (`./vid render <slug> draft`). | `short-lookdev`, `short-storyboard`, `manimgx-scene`, `manimgx-3d` | **Gate 2 (S01 Hook)**: S01 hook draft MP4 + inspect PNG (look + motion together) |
| **3. Sound & Deliver** | Adapt 150 BPM event-timed `sound/soundtrack.py` (or per-part `FEEL` bed for 16:9) + SFX → test in `build/sound_test/` → `./vid render <slug> final` → `./vid mix <slug> final` → poster cover (`board/thumb.py`) → `./vid deliver <slug>` → `./vid qa <slug> final` + inspect safe/seam sheets (`read_file`). | `short-sound`, `short-deliver`, `short-qa` | **Gate 3 (Final)**: final `deliver/youtube.mp4` + `deliver/cover.png` + `./vid qa` summary |

### What is intentionally skipped in AGY Lean (process overhead, NEVER quality)
- Skip separate Gate A pause, subagent fact-check fan-out, written `build/review/narrative_audit.md`, and isolated cold-read subagent — **keep** real primary-source verification, real `sympy` `checks.py` for all numbers/math, and author spoiler/precision checks.
- Skip `board/shots.yaml`, `board/lookdev.py` hero stills, and `board/motion.py` hook preview (stops building the hook twice) — **keep** full cinematic 3D/2D visual bar (`visual-taste-bar.md` + `library/bar/BAR.md`) enforced directly on `s01_hook.py` at Gate 2.
- Skip one-scene-per-turn waiting after S01 is approved, and skip `video-review` / parallel QA subagents unless explicitly requested — **keep** manual `read_file` inspection of every scene's storyboard, safe-zone sheet, and seam sheet.
- `decisions.md` and `NOTES.md` are optional — update them when there is a meaningful creative call or a real bug/trap.

## Gate rules (non-negotiable)

- **Never skip a gate, never self-approve.** At Gate 1, Gate 2, and Gate 3 stop, show the WAV/MP4 path, ask for approval, and end the turn.
- **Wrong belief first, never spoil early:** before spending a Gemini voice request, self-check that the opening states the belief/mystery (~3–9 s) and doesn't give away the answer before the turn.
- **Voice:** `edge-tts` while drafting; Gemini `Puck` (1 whole-script request) once wording is approved.
- **No `scenes/` before Gate 1 closes** (the wording/final voice drives the timing).
- **One render at a time, memory-capped:** never run parallel renders.

## Commands (from the workspace root: `./vid …`)

| Command | Does |
|---|---|
| `./vid audition [rates]` | 8 voices × rates → `library/audition/index.html` |
| `./vid voice <slug> [S01 …]` | Gemini only: voices each section in one request (before readthrough) |
| `./vid readthrough <slug>` | voices every beat → `build/readthrough.wav/.json`, prints s + wpm |
| `./vid render <slug> draft\|final [--only s05] [--background] [--force]` | renders `scenes/sNN_*.py` in order, hash-cached, memory-capped, one render at a time; stitches (not with `--only`) |
| `./vid mix <slug> <profile>` | music bed + ducking + −14 LUFS master → `build/<profile>/mixed.mp4` |
| `./vid captions <slug> [profile]` | with `[captions] style = "glass"` in `project.toml`: draws captions on `mixed.mp4` → `captioned.mp4` (`deliver` does this itself) |
| `./vid qa <slug> <profile> [video.mp4]` | `qa/report.md/.json`, `qa/frames/safe_<profile>.png` |
| `./vid deliver <slug>` | encode + cover + srt + metadata, then QA (1080×1920 @ 30 fps) |

Python tools (`~/.local/share/uv/tools/manimgx/bin/python`):
- `./vid render` applies the memory cap (`VID_MEM`, default `9G`; use `VID_MEM=7G VID_SWAP=3G` when other apps are open) and one-render lock itself.
- Always wrap direct `-m manimgx inspect|render` or `kit.stills` one at a time under the memory cap:
  `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect|render …`

## New video (minimal setup)

1. `mkdir -p videos/<slug>/{research,script,scenes,assets/music,sound,build,qa,deliver}`
2. Copy `templates/project/project.toml` and fill `[video]` (pick caption `keywords` once the script is written; `[mix]`, `[cover]`, and `[metadata]` in Step 3).

## Standing user preferences

- Captions: "F glass pop", `[captions] style = "glass"` + gold `keywords` in `project.toml`.
- Final renders: 720×1280 @ 30 fps, upscaled to 1080×1920 by `./vid deliver`. Don't propose 1080p60 finals.
- Never rescale geometry to fit; move the camera.
- Tool env & deps: see `AGENTS.md`.
