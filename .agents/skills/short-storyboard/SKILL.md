---
name: short-storyboard
description: >-
  9:16 layout grid, motion-first bar, continuity, and mixed-media planning for Shorts scenes.
  In AGY Lean, board/shots.yaml is skipped by default; use this as the layout/motion reference
  for s01_hook.py and scene batches (or to write shots.yaml when explicitly requested). Use for
  "storyboard", "shot list", "shot plan", "safe zones", "how should B03.1 look", or editing
  board/shots.yaml.
---

# Short layout & motion plan (→ Gate 2 / Build reference)

> **AGY Lean default:** skip `board/shots.yaml`, hero stills, and `board/motion.py`. Go straight from
> Gate 1 to `look.py` + `scenes/common.py` + `s01_hook.py` (`manimgx-scene`), applying the 9:16 grid,
> motion-first bar, and continuity rules below directly in code. Write `board/shots.yaml` only when
> explicitly requested (worked example: `videos/perlin-minecraft/board/shots.yaml`).

## The 9:16 grid (`kit/layout.py`, reference px of 1080×1920; frame = 8 × 14.22 units)

| Region | px (l, t, r, b) | Use |
|---|---|---|
| `TOP` | 60, 250, 1020, 460 | formula / title, inside both safe tiers |
| `STAGE` | 60, 470, 880, 1330 | main subject, clear of the right button rail |
| `STAGE_CORE` | 60, 470, 880, 1240 | STAGE inside the strict (ad) tier: centre the hero here |
| `CAPTION` | 60, 1340, 880, 1490 | burned-in captions (kit draws them) |

Safe zones are estimates (no official spec): HARD = organic Shorts/Reels UI, STRICT = ad
margins. `layout.place(mob, "TOP")`; `./vid qa` draws them (red/orange) on `qa/frames/safe_<profile>.png`.
The stage centre sits left of the frame centre; things enter from the left, away from the rail.

## Motion-first bar (every scene must meet this; `.agents/rules/visual-taste-bar.md`)

Worked example: `videos/honest-map/board/shots.yaml` v2 (`global.motion_rules`).

- **Do the verb.** Every bracketed word AND every verb in the VO (vote, sail, press, stretch,
  walk, slice, pick…) is an action by an object or prop on screen, never a label on a still.
- **Density.** Something new happens every **1–1.5 s**; no hold > 2 s where only the camera drifts.
- **Show, then measure.** Every number is built from countable things (studs, copies, coins,
  tiles, bars), never only written.
- **Fill the frame.** Hero ≥ 60 % of `STAGE_CORE` width; the camera travels to the region the VO
  names. Lines ≥ 5 px and labels ≥ 52 px at 1080 wide.
- **Threads & props.** Carry 2–3 physical, topic-fitting props across sections (`honest-map`: gold
  coins, true-size Greenland, slice stripes; reuse `videos/honest-map/scenes/common.py` pieces when
  they fit).
- **Mixed media & no spoilers.** Plan mixed media (`references/media-mix.md` — 3D, Veritasium-style
  2D, licensed media in `assets/media/CREDITS.md`) and ensure no visual gives away a reveal before
  the turn (`references/narrative-audit.md`).

## Continuity & camera rules

- **Persist and morph, don't cut.** An object is born once, then moves/recolours/morphs. Each
  scene's last frame = the next scene's first.
- **One focus at a time**: others dim to `LOOK.dim` (0.35). ≤ ~5 elements on screen.
- **Lettering belongs to the world**: no floating generic text or pill labels (`short-lookdev`).
- **One visual metaphor per concept** for the whole video; a quantity keeps its colour.
- **Hook**: frame 0 already moving (not a textbook diagram).
- **Loop**: plan the last shot to match frame 0 where it fits.
- **True proportions**: pull the camera back (`zoom` / `focal_distance`), never shrink geometry.
- Mind the caption band: nothing important below y 1330 px.

## Optional: `board/shots.yaml` (only if full planning is requested)

Copy `templates/project/shots.yaml`. Write a `global:` header (environment, lighting rig,
materials, motifs, transition/camera grammar) and one `beats:` entry per beat (`t`, `vo`,
`intent`, `composition`, `set`, `camera`, `motion`, `light`, `media`, `overlays`, `enter`/`exit`,
`transition_in`/`out`, `sfx`, `hero_moment`, `risks`, `why`, `built:`). One subagent may draft long
plans for main-session review before scene coding.
