---
name: short-storyboard
description: >-
  Stage 3 of the Shorts pipeline: turn the approved script into board/shots.yaml, the one
  detailed shot plan (one entry per beat), checked against the real 9:16 safe-zone grid, for
  Gate C (together with short-lookdev's hero stills and motion preview). Use for "storyboard",
  "shot list", "shot plan", "how should B03.1 look", or editing board/shots.yaml.
---

# Short shot plan (→ Gate C, with `short-lookdev`)

No low-fi boards: the plan is `shots.yaml`, and the look is judged on final-renderer hero
stills and the hook motion preview. Example: `videos/perlin-minecraft/board/shots.yaml`.

## The 9:16 grid (`kit/layout.py`, reference px of 1080×1920; frame = 8 × 14.22 units)

| Region | px (l, t, r, b) | Use |
|---|---|---|
| `TOP` | 60, 250, 1020, 460 | formula / title, inside both safe tiers |
| `STAGE` | 60, 470, 880, 1330 | main subject, clear of the right button rail |
| `STAGE_CORE` | 60, 470, 880, 1240 | STAGE inside the strict (ad) tier: centre the hero here |
| `CAPTION` | 60, 1340, 880, 1490 | burned-in captions (kit draws them) |

Safe zones are estimates (no official spec): HARD = organic Shorts/Reels UI, STRICT = ad
margins. `layout.place(mob, "TOP")`; `short-lookdev` draws them (red/orange) over the hero stills.
The stage centre sits left of the frame centre; things enter from the left, away from the rail.

## `shots.yaml`: the ONE shot plan, detailed (template: `templates/project/shots.yaml`)

Copy the template; worked example: `videos/perlin-minecraft/board/shots.yaml`. A `global:`
header (quality bar, environment, lighting rig + per-section changes, materials, motifs,
transition grammar, camera language, render cost) and one `beats:` entry per beat with: `t`, `vo`,
`intent`, `composition`, `set`, `camera` (start → end values, move type, easing, the word it lands on),
`motion` (each `[span]` + word cues), `light`, `media`, `overlays`, `enter`/`exit`, `transition_in`/`out`, `sfx`,
`hero_moment`, `risks`, `why`, and `built:` (left empty; Build writes deviations there).

- **Detail is the deliverable.** A one-line `camera:` or `motion:` is not a plan: Build must be
  able to code each beat from its entry alone. Write it as a cinematographer would, with numbers.
- **Never a second shot file.** Changes after Gate C go into this file (`built:` + `decisions.md`).
- **Quality bar (user standing preference)**: real 3D lit materials, a real environment (never a
  plain single-colour background), glowing lines for the maths, a hero moment per section,
  **mixed media** per line from the first stills (`reference/media-mix.md`: 3D, designed 2D
  Veritasium-style diagrams without cartoon faces/gags, and licensed real photos/footage),
  **camera variety + calm camera** (varied angles across beats, slow purposeful moves, fast
  fly-throughs sparingly; `.agents/rules/visual-taste-bar.md`), and licensed media where
  people/places are introduced (from the script's MEDIA lines; licences in `assets/media/CREDITS.md`).
- **Narrative audit (re-check)**: confirm no `SHOT`, `overlays` text, or section title gives away
  a reveal the script asks the viewer to guess (`reference/narrative-audit.md`).
- Long plans: one subagent (`invoke_subagent`) may draft it (give it the script, facts, `look.py`, the template and
  the engine limits in `manimgx-3d`); the main session reviews it against the script and the motion-first bar before Gate C.

## Motion-first bar (user standing preference, first version — no minimising)

Worked example: `videos/honest-map/board/shots.yaml` v2 (`global.motion_rules`) and its draft-2
contact sheet `qa/draft_v2_contact_1s.png` vs draft 1's `qa/draft_v1_contact_1s.png` (rejected as
"static, the visuals don't do much work"). Every plan must meet it before Gate C:

- **Do the verb.** Every bracketed word AND every verb in the VO (vote, sail, press, stretch,
  walk, slice, pick…) is an action by an object or prop on screen, never a label on a still.
- **Density.** The subject changes every 1–1.5 s; no hold > 2 s where only the camera drifts.
- **Show, then measure.** Every number is built from countable things (studs, copies, coins,
  tiles, bars), never only written.
- **Fill the frame.** Hero ≥ 60 % of STAGE_CORE width; the camera travels to the region the VO
  names. Lines ≥ 5 px and labels ≥ 52 px at 1080 wide.
- **Threads.** 2–3 objects carry across sections (`honest-map`: gold coins, true-size Greenland,
  slice stripes).
- **Props.** Physical, topic-fitting props act out ideas (ship, orange, glass plate, walker,
  level, slicing plane).
- Plan at full ambition. If something can't be done honestly, replace it with an equally rich
  visual and log why in `built:`; never downgrade to a highlight + label.
- Gate C also shows, per beat, the list of what moves when (not only stills).
- Reuse `videos/honest-map/scenes/common.py` pieces (Director/Beat, Morph/Earth, Disc, Copies,
  Ticker, Hemicycle, true_shapes, band layers) when they fit.

## Rules

- **Persist and morph, don't cut.** An object is born once, then moves/recolours/morphs. The
  scene files must join invisibly, so a section's last shot = the next one's first.
- **One focus at a time**: others dim to `LOOK.dim` (0.35). ≤ ~5 elements on screen.
- **Lettering belongs to the world**: no floating generic text; `overlays` names the object or
  surface that carries each word and number (short-lookdev, "On-screen lettering").
- **One visual metaphor per concept** for the whole video; a quantity keeps its colour.
- **Something changes every 1–1.5 s**, on bracketed words and verbs (see the motion-first bar).
- **Hook**: frame 0 already moving (the pilot's ball is mid-fall at frame 0).
- **Loop**: plan the last shot to match frame 0 where it fits.
- **True proportions**: if a shot needs a big object to fit, plan a camera pull-back, never
  a shrink (Gate E lesson: the shrunken unrolled can lost "2r tall = the ball's diameter").
- Mind the caption band: nothing important below y 1330 px.
- 3D shots: note the camera (`phi`/`theta`/`focal_distance`/`zoom`) and whether 2D overlays sit on
  top (they must be pinned; see `manimgx-3d`).

## Review checklist (before Gate C)

- Every beat has one detailed `shots.yaml` entry; KEEP lists match enter/exit.
- Every section has a hero still in the final renderer (`board/hero_<section>.png`, one per section;
  before/after `board/key_<beat>_a/b.png` pairs only if the user asks) and a `hero_moment: true` beat;
  each hard asset's closest camera distance is written down.
- Media beats have the file downloaded (with the user's OK), cropped, and credited.
- Nothing important under red zones (`board/safe_heroes.png`); hero in `STAGE_CORE`; formula in
  `TOP`; caption chunk readable and not over the subject.
- Continuity: each section's last shot = the next section's first.

Show the hero stills (`short-lookdev`) and walk the user through `shots.yaml`'s global header, hero
moments and what moves when in each beat. This is step 1 of Gate C: on approval record
`C_storyboard = "stills approved <date>, motion pending"` in `project.toml` and decisions in
`decisions.md`, then make the hook motion preview (`short-lookdev`, step 2). Gate C closes only when
the user approves that clip.
