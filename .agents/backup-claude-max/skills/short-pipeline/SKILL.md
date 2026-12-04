---
name: short-pipeline
description: >-
  Orchestrator for the 9:16 SeemsNot explainer Shorts pipeline (ManimGX 0.1.1 + kit + ./vid). Use
  when the user says "make a short about…", "new video", "where are we on <video>", "continue
  the <slug> video", "next step", or opens a fresh session on a video in videos/<slug>. Runs the
  session-start ritual, reports which gate the video is at, routes to the stage skill, and
  enforces the gate rules.
---

# Short pipeline: orchestrator

> **No topic yet, or a topic without a vetted angle?** Run the `find-video-idea` skill first (idea bank: `videos/ideas/README.md`; recipe: `reference/why-braess-worked.md` §5 and `reference/channel-strategy.md`).

This skill and the stage skills are the whole pipeline definition. Worked example:
`videos/sphere-area/` (approved at Gate E on 2026-11-20; made before the 2026-11-25
streamlining, so it still has boards and an animatic). Friction log: its `NOTES.md`.

## Session start ritual (always, before anything else)

1. Read `videos/<slug>/project.toml` → `[gates]` (A_research … E_final), `[voice]`, `[mix]`.
2. Read `videos/<slug>/decisions.md` (creative/user decisions) and `NOTES.md` (pipeline friction).
3. Look at what exists on disk (`research/`, `script/`, `board/`, `scenes/`, `build/`, `qa/`, `deliver/`).
4. Tell the user in 3–5 lines: last approved gate, what is on disk, the next step.
5. Continue from the current gate with the matching stage skill (table below).

Files carry all state. Never rely on chat memory from an earlier session.

## Stages, gates, skills

Who the videos are for and how to explain: `reference/script-craft.md`. What makes strangers
stay: `reference/shorts-playbook.md`.

| Stage | Skill | Outputs | Gate: what you SHOW the user |
|---|---|---|---|
| 1 Research | `short-research` | `research/brief.md`, `facts.yaml`, `sources.md`, `checks.py` | **A**: brief (angle options + recommendation), facts all `verified: true`, `checks.py` PASS lines |
| 2 Script + voice | `short-script`, `short-narration` | `script/script.md`, `lexicon.yaml`, `build/readthrough.wav` | **B**, in two stops: (1) script, read-through table (s + wpm per beat) and the draft-voice WAV, for the wording; (2) the final-voice WAV, for delivery and pacing |
| 3 Shot plan + look | `short-storyboard`, `short-lookdev` | `board/shots.yaml` (detailed, from `templates/project/shots.yaml`), `look.py`, `hero_<section>.png` + `hero_sheet.png` + `safe_heroes.png` (phone size, real captions), `assets/media/` + `CREDITS.md`; then `motion.py`, `build/motion_preview*.mp4` | **C**, in two stops: (1) the final-renderer hero stills and the shot plan (global header, hero moments, what moves when per beat); (2) after the stills are approved, a 5–10 s animation of the hook. **Every visual decision is made here** |
| 4 Scenes | `manimgx-scene`, `manimgx-3d` | `scenes/common.py`, `sNN_*.py`, `build/draft/` | (no gate) every beat used once, inspect storyboards looked at |
| 5 Sound | `short-sound` | `assets/music/`, `assets/LICENSES.md`, `[mix]`, `build/<profile>/mixed.mp4` | (no lettered gate) the user approves the sound design and downloads, then listens to the mix |
| 6 QA | `short-qa` | `qa/report.md`, `qa/frames/safe_*.png`, `qa/seams_*.png`, `qa/issues.md` | **E**: final MP4s + QA report + phone checklist |
| 7 Deliver | `short-deliver` | `deliver/youtube.mp4`, `instagram.mp4`, `cover.png`, `captions.srt`, `metadata.md` | part of **E** |

There is no Gate D: the animatic, the low-fi boards and the separate look-dev frame were removed
on 2026-11-25 (user's choice). The other gates keep their letters. Don't bring them back; older
videos still have those files and a `D_animatic` entry.

## Gate rules (non-negotiable)

- **Never sign off your own story either.** Gate B needs `build/review/narrative_audit.md`
  (`reference/narrative-audit.md`: reveal map, precision pass, promises, cold read by an isolated
  subagent) with no open spoiler or loose claim; Gate C re-checks SHOTs for early reveals, Gate E
  the chapters, title, cover and description.
- **Minimum AI review (user, 2026-11-30: "we'll do minimum ai review, we don't have much time").**
  The user is the reviewer. No `video-review` on stills, the motion preview or Build scenes. The
  author looks at each frame once for plain bugs (clipped, under the captions, wrong contact
  between hands and objects), fixes them and shows the user. `video-review` runs **once per video**,
  on the final render before Gate E (bugs only, no second round; [references/visual_review.md](references/visual_review.md)),
  and otherwise only when the user asks. What the user accepts goes in `videos/<slug>/accepted.md`.
- **Never skip a gate, never self-approve.** At A, B, C and E stop, show the files (give
  the path, or `xdg-open <path>` if requested), ask for approval, and end the turn.
- Gate B closes only when the user approves the **final voice** (judged by ear — send the WAV).
  After step 1 write `B_script = "wording approved <date>, final voice pending"`.
- No scene code (`scenes/`) before Gate C closes. The only animation allowed earlier is the hook
  motion preview `board/motion.py`, written after the user approves the stills (`short-lookdev`).
- During Build: **build one scene, show it, wait** — never build the whole video at once.
- Gate C closes only when the motion preview is approved. After step 1 write
  `C_storyboard = "stills approved <date>, motion pending"`.
- Length follows the ideas (soft range 60–120 s). Never cut words or ideas to fit a time without
  the user's yes (`short-script`, "Length and pacing").
- Voice: edge-tts while the wording is open; Gemini (`Puck`, superseding `Sadaltager`) once the
  user approves it (`short-narration`, "Two stages").
- On approval write it into `project.toml` `[gates]`, e.g. `C_storyboard = "approved 2026-11-20"`.
  Approval with changes: note the round, e.g. `"approved … (round 2: true-size unroll)"`.
- Gate feedback that is a creative choice → `decisions.md`. If it holds for every video
  (e.g. glass captions, true geometry) it also belongs in `AGENTS.md` and `.agents/rules/how-to-work-with-me.md` (or `visual-taste-bar.md`).

## Commands (from the workspace root: `./vid …`)

| Command | Does |
|---|---|
| `./vid audition [rates]` | 8 voices × rates → `library/audition/index.html` |
| `./vid voice <slug> [S01 …]` | Gemini only: voices each section in one request (before readthrough) |
| `./vid readthrough <slug>` | voices every beat → `build/readthrough.wav/.json`, prints s + wpm |
| `./vid render <slug> draft\|final [--only s05] [--background] [--force]` | renders `scenes/sNN_*.py` in order, cached by what each imports, memory-capped, one render at a time; stitches (not with `--only`) |
| `./vid mix <slug> <profile>` | music bed + ducking + −14 LUFS master → `build/<profile>/mixed.mp4` |
| `./vid captions <slug> [profile]` | only with `[captions] style = "glass"` in `project.toml`: draws captions on `mixed.mp4` → `captioned.mp4` (deliver does this itself) |
| `./vid qa <slug> <profile> [video.mp4]` | `qa/report.md/.json`, `qa/frames/safe_<profile>.png` |
| `./vid deliver <slug>` | encode + cover + srt + metadata, then QA (one encode copied to both uploads at 30 fps) |

Python tools:
- `~/.local/share/uv/tools/manimgx/bin/python` (ManimGX 0.1.1, edge-tts, sympy, pyloudnorm…).
  `./vid render` applies the memory cap (`VID_MEM`, default `9G`; use `VID_MEM=7G VID_SWAP=3G` when other apps are open) and one-render lock itself. Always wrap direct `-m manimgx inspect|render` or `kit.stills` one at a time under the memory cap:
  `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect|render …`
- `-m manimgx inspect|render`, `-m kit.stills`, `-m kit.seams`. Long jobs (read-through, final render) go in the background (`WaitMsBeforeAsync: 500` with `NotificationTimeoutSeconds`).

**Not built yet:** `vid new`, `vid status`, `vid inspect`.
Manual equivalents: new video → section below; status → the ritual above; inspect →
`manimgx-scene`.

## New video (by hand until `vid new` exists)

1. `videos/<slug>/` with `research/ script/ board/ scenes/ assets/music/ build/ qa/ deliver/`.
2. Copy `templates/project/decisions.md`; create an empty `NOTES.md` (friction log, tags
   `[plan] [missing] [slow] [env] [manimgx]`).
3. Copy `templates/project/project.toml` and fill `[video]`. It already has the current voice,
   caption and render settings. Pick the caption `keywords` once the script is written;
   `[mix]`, `[cover]` and `[metadata]` are filled in stages 5–7.

## Sessions

| Group | Stages | Ends at |
|---|---|---|
| Story | research, script, voice | Gates A, B |
| Design | shot plan, look-dev, motion preview | Gate C |
| Build | scenes | every beat rendered, storyboards checked |
| Finish | sound, QA, deliver | Gate E |

- Suggest a fresh session at the end of each group; a long Build can split per 1–2 scenes;
  each QA fix (or a batch for one scene) can be its own small session.
- Subagents (`invoke_subagent`) for heavy self-contained work (fact checks, scene loops, QA checks,
  renders); gates and creative judgement stay in the main conversation. **One render at a time**
  (single integrated GPU, `7G`/`3G` memory cap with other apps open or `9G`/`4G` when dedicated).

## Session end (always)

- Append new creative/user decisions to `decisions.md` (`- YYYY-MM-DD: … Why: …`).
- Append pipeline friction to `NOTES.md` under the stage heading.
- Update `[gates]` in `project.toml`.

## Standing user preferences (from the pilot)

- Captions (from 2026-11-25): "F glass pop", `[captions] style = "glass"` + gold `keywords` in
  `project.toml` (`short-lookdev`). Older videos keep their burned-in boxed captions.
- Final renders: 720×1280 @ 30 fps, upscaled to 1080×1920 by `./vid deliver`. Don't propose
  1080p60 finals.
- Never rescale geometry to fit; move the camera.
- Stop at every gate.

## Environment traps

- Always run direct ManimGX `inspect`/`render` one at a time under
  `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G --` when other apps are open
  (`9G`/`4G` only when dedicated). For `./vid render`, pass `VID_MEM=7G VID_SWAP=3G` when other apps
  are open. Never reinstall `manimgx` without `--with` all `kit/` deps (`numpy scipy vosk pyyaml pyloudnorm soundfile edge-tts imageio-ffmpeg pillow sympy manifold3d`).
