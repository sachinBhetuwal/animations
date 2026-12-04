---
name: manimgx-scene
description: >-
  Writing and fixing ManimGX 0.1.1 scene code for the Shorts pipeline
  (videos/<slug>/scenes/common.py and sNN_*.py on kit.short Short2D/Short3D with self.beat()),
  plus the write → render → inspect → fix loop and its subagents. Use for "animate beat…",
  "build the scenes", "fix s03", editing any scenes/*.py, or any ManimGX question in this
  workspace. For 3D/PBR specifics also load manimgx-3d.
---

# ManimGX scenes (Gate 2 S01 Hook + remaining scenes)

> **AGY Lean default:** **read `library/bar/BAR.md` (`pass/` vs `fail/`) first** alongside the
> `always_on` `.agents/rules/visual-taste-bar.md`. After Gate 1, write `look.py` (`short-lookdev`) +
> `scenes/common.py` + `scenes/s01_hook.py` directly (skip `board/shots.yaml`, `board/lookdev.py`,
> and `board/motion.py`). Inspect and render S01 draft for **Gate 2**, then build remaining scenes
> in **1–2 batches** (inspecting each).

Inputs: `script/script.md` (beats), `look.py`, optional `board/shots.yaml` / `decisions.md` /
`NOTES.md`. Worked example: `videos/sphere-area/scenes/`.
ManimGX docs online are newer than 0.1.1: when in doubt read the installed source
(`~/.local/share/uv/tools/manimgx/lib/python3.14/site-packages/manimgx/`).
Gotchas: [references/pitfalls.md](references/pitfalls.md).

## File contract (`kit/build.py` depends on it)

- One file per script section, `scenes/sNN_<name>.py` = the `{scene: …}` stem; rendered in
  filename order.
- Exactly one class, written literally as `class S02Slices(ks.Short3D):` or `(ks.Short2D)`:
  build finds it with the regex `^class (\w+)\(ks\.Short`.
- Every scene ends with `self.save_state(**values)` (even the last; build's cache needs
  `build/state/<Class>.json`). The next scene starts with `st = self.load_state("S01Hook")`.
- Shared objects, camera setup and helpers live in `scenes/common.py`; it imports `LOOK` from
  `look` and `kit.layout`/`three`.
- Copy the skeleton: [references/scene_template.py](references/scene_template.py).

## `kit.short` API

- `ks.configure(__file__)` at import, **before** `import manimgx`: sets 9:16 size/fps from
  `VID_PROFILE` (draft 540×960@30; final 720×1280@30, the default, upscaled by `./vid deliver`;
  older videos pin 1080×1920@60 in `project.toml`),
  puts the video folder on `sys.path`, sets the background.
- `self.beat("B02.2", anim1, anim2, …, hold=0.25)`: voices the beat (cached per video in
  `scenes/voice`), plays one animation per `[span]` timed to its words (count must match, or
  pass none), adds the captions (burned-in boxed; none with `[captions] style = "glass"`, where
  `./vid captions` / `./vid deliver` draw them afterwards), logs times to `build/beats/<Class>.json`.
  `hold=0` when the next play takes over.
- `self.look` (the Look), `self.pin(*mobs)` (fixed in frame in 3D, plain add in 2D).
- `self.save_state(...)`: 3D camera trackers are saved automatically; add your own values.
- `VID_NOCAPTIONS=1` renders clean plates (cover image) through the same code.
- `kit.sfx.tick/pop/thud/whoosh/chime/swell()` go inside an `AnimationGroup` in a span.

## Craft rules

Motion on the word (every change hangs on a bracket); one focus at a time (others to
`LOOK.dim`); persist and morph, don't cut; something changes every **1–1.5 s**; frame 0 moves;
text ≥ ~48 px at 1080 wide; hero in `layout.STAGE_CORE`, formulas in `TOP`, nothing in the
caption band; **never rescale geometry to fit — move the camera** (zoom/focal distance), and
keep proportions true when the proportion is the point.

## Commands (from the workspace root; set the profile in the same call)

```bash
# Linux (Fedora — always run one at a time under a memory cap; use 7G/3G when other apps are open, 9G/4G when dedicated):
VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
  ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/s02_slices.py S02Slices -o videos/<slug>/build/inspect/s02.png
VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
  ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/s02_slices.py S02Slices -t 3.2,end -o videos/<slug>/build/inspect/s02_t.png
VID_MEM=7G VID_SWAP=3G ./vid render <slug> draft
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m kit.seams <slug> draft
```

- `inspect`: timeline with source lines + storyboard PNG (6 per sheet), exit 1 on 2D layout
  problems (cut, overlap, small, crossing, covered). 3D gets pictures only. **Open the PNGs (`read_file`).**
- A scene needs the previous scene's state: render/inspect in order (`./vid render` does).
- **Render caching** (`kit/build.py`): a scene re-renders only when something it imports changed
  (followed through imports, plus `.c`/data files beside imported sub-folder modules, assets/,
  look, script, voice, render settings, previous end state). Keep shared imports lean: every
  scene that imports a module re-renders when it changes. A file only opened by path outside
  `assets/` is not seen: `--force`.
- `./vid render <slug> draft --only s05` renders one scene without stitching (earlier
  scenes need one render first; it warns if they are out of date).
- `./vid render` caps each scene's memory itself (Linux; `VID_MEM`, default `9G` — set
  `VID_MEM=7G VID_SWAP=3G` when other apps are open) and waits for any
  other `./vid render`. `inspect`, `kit.stills` and check scripts are **not** capped or locked:
  run them under `systemd-run` yourself, one at a time.
- **Final-render accepted scenes as you go**: once a scene is accepted by the user,
  `./vid render <slug> final --only s05 --background` (low priority, after other renders). Check
  `build/final/background.log` ends in `done`, not `FAILED`. A later change to anything the scene
  imports renders it again, so queue it when shared code has settled.
- Speed: inspect 10–20 s a scene; draft of 60 s ≈ 60 s; final ≈ 4 min.
- Seams: last frame of each clip vs first of the next, mean |Δ| (pilot < 3/255 joins) →
  `qa/seams_draft.png`.

## Subagents: one per scene (the main session directs)

Writing code may run in parallel; **rendering and inspect run one at a time** (one integrated
GPU, `7G`/`3G` memory cap with other apps open or `9G`/`4G` when dedicated), so queue render subagents. Brief template:
[references/subagent_brief.md](references/subagent_brief.md). The subagent (`invoke_subagent`) returns files (scene
`.py`, inspect PNGs, inspect output, a 5-line summary). The director opens the PNGs (`read_file`), compares
against `shots.yaml` and the hero stills, and does not trust the summary alone.

## Checking a built scene

**Build `s01_hook.py` first, inspect, render draft (`--only s01`), show it, and wait for Gate 2**
before building remaining scenes in 1–2 batches. Before coding each scene:
- List `line → what the viewer sees → medium` (every spoken line gets a visible prop action; mix 3D,
  Veritasium-style 2D without cartoon faces/gags, and licensed media per `references/media-mix.md`).
- Check object positions/bboxes numerically so nothing overlaps, vanishes at a cut, or hides under
  the caption band (`y > 1330 px`) or right-hand rail (`kit/layout.py`).
- Open the `inspect` storyboard PNGs (`read_file`) and check against `library/bar/BAR.md`: real
  textured/modelled geometry (zero primitive sphere-trees/box-buildings), visible shadows, varied
  calm camera angles, in-world lettering (zero pill labels or outlined floating text), and readable
  at phone size. Fix every bug before showing the user.

## Done when

`./vid render <slug> draft` succeeds; every beat used exactly once; inspect clean (or each
flag explained); storyboards and seams looked at; new friction appended to `NOTES.md`.
Then `short-sound` / `short-qa`.
