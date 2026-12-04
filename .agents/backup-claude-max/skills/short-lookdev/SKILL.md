---
name: short-lookdev
description: >-
  Per-video visual scenario for the Shorts pipeline: write videos/<slug>/look.py (kit.look.Look:
  palette roles, quantity colours, type scale, caption style, 3D rig/materials in extra),
  validate it, render the final-renderer hero stills, then the hook motion preview, for
  Gate C. Use for "look", "palette", "colours", "lighting", "materials for this video",
  "caption style", "motion preview", or editing look.py / board/lookdev.py / board/motion.py.
---

# Short look-dev (→ Gate C, with `short-storyboard`)

No house style: every video gets its own `look.py`. Example: `videos/sphere-area/look.py`
("gold-and-glass"); hero stills: `videos/perlin-minecraft/board/lookdev3d.py`.

## `look.py`

```python
from kit.look import CaptionStyle, Look
LOOK = Look(
    name="…", background="#0D1014",
    primary=…, secondary=…, accent=…, highlight=…, muted=…, text="#F2F2F2",
    quantities={"ball_area": "#F2C14E", "can_area": "#2EC4B6", …},  # a quantity keeps its colour
    font="Noto Sans",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44},  # default
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={…},  # 3D: R, camera(phi, theta, focal_distance), exposure, bloom, ssao, key, env, materials
)
```

- **Captions: "F glass pop"** (user's standard from 2026-11-25): Noto Sans semi-bold 54 px at
  1080 wide, see-through black box, keywords in gold, the whole box pops in. Turn it on in
  `project.toml` and pick the keywords by hand:

  ```toml
  [captions]
  style = "glass"
  keywords = ["moon", "sixty"]
  ```

  `kit/caption_layer.py` fixes its appearance and draws it after the render. Keep the boxed
  `CaptionStyle` above in `look.py`: its `box`, `max_words` and `max_chars` still set the line
  breaks. Render glass-caption hero stills **without** a caption: `phone_sheet.py` (below)
  draws the real one. The first big word-pop style (`CaptionStyle()` defaults) was rejected; use
  it only if the user asks.
- `font_size` is not pixels (42 gave ~35 px characters); judge size on the rendered frame.
- Write a docstring with the idea behind the palette (what each colour *means*).

## Validate

```bash
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -c "import sys; sys.path.insert(0, 'videos/<slug>'); from look import LOOK; from kit.look import validate; print(validate(LOOK) or 'ok')"
```

Checks text contrast ≥ 4.5, roles ≥ 3 on the background, quantity colours apart in OKLab
(also simulated deuteranopia), caption size. Known false positive: the boxed style above
(size 32) reports "caption size too small for a phone", because the check compares
`font_size` with a pixel threshold (36) and `font_size` is not pixels. Judge caption size on
the rendered hero stills instead.

## Colour hazards learned in the pilot

- **Translucent layers mix**: teal glass over a gold ball reads green. Rule: teal over gold
  ≤ 0.08 opacity; carry identity with bright rims/edge rings, not fills.
- "Emissive" = unlit fill (no material) + a little bloom; "glass" = low opacity + rim circles.
- Dark backgrounds make metal and bloom read on a phone.

## 3D in the look (details: `manimgx-3d`)

`kit.three.MATERIALS` (matte, satin, gold, brushed, glass, chalk), `three.rig(scene, "studio"|"key_rim",
key=…, env=…)`, camera `tone_mapping="agx"`, `exposure`, `bloom`, `ambient_occlusion`. Pilot
values: exposure 1.45, bloom 0.05, ssao 0.5, key (4, -5, 7), env 1.1, phi 74° theta −62° fd 26.

## Hardest assets first (before the other stills)

Name the 1–3 assets most likely to fail (people, skies, water, anything seen close up) and
render each alone, **at the closest camera distance it will have** and against its real
environment, in 2 variants. Pick one and settle it before building the rest (ask the user only
if it is a matter of taste). Write each asset's closest distance into `shots.yaml`.

## On-screen lettering (user rule, 2026-11-28)

Never float generic text over the picture (big bold outlined words and numbers, in boxes or not):
the user calls it the new em-dash of AI videos. Every word and number outside the captions is
designed from the video's own world, as an object or surface in the scene: it takes the light,
perspective and shadows, and sits where such a thing would stand.

- Before the hero stills, choose the video's lettering system: list each word and number the
  script needs and what in this world would carry it. Write the system in `look.py`'s docstring
  and each use in `shots.yaml` `overlays`.
- Choose by context, one kind of carrier per kind of information, kept all video. Worked example
  (`videos/braess-paradox/signs.py`, a road video): changing numbers = amber dot-matrix road
  signs, names = green street signs on posts, the question = paint on the asphalt. Another topic
  needs its own carriers (honest-map: old-map lettering); don't reuse road signs by habit.
- Check readability on the phone sheet. If an object can't carry it, pin type in a style drawn
  from that world and tell the user why.

## Hero stills (required for Gate C)

In `board/lookdev.py` write one `Hero<Section>` class per section (its `hero_moment` beat from
`shots.yaml`) in the **final renderer**: real geometry and materials, the environment (sky /
backdrop / ground, never a plain single-colour background), the lighting rig, glowing lines.
Plan **mixed media** from the first stills (`reference/media-mix.md` — 3D, designed 2D, and
licensed photos/footage, keeping one palette; 2D = accurate Veritasium-style diagrams, never
cartoon faces or gag art). Between them they show every colour role and the formula and label
typography. Render each with `kit.stills` at 1080×1920 to `board/hero_<section>.png` (one at a
time on Linux under `MemoryMax=7G -p MemorySwapMax=3G` when other apps are open, or `9G`/`4G`
when dedicated). Worked example: `videos/perlin-minecraft/board/lookdev3d.py` (sharp PBR cubes
via `blocks.py`, sky dome + moon key + hazed far mountains, emissive tubes). Iterate until they
look like a finished video before showing them: this is where the user judges quality.

Hero stills only, one per section (user, 2026-11-30, to save time): no before/after key pairs
unless the user asks. Motion is judged in the preview and in each built scene.

### Phone sheet

List each still's caption line in `board/phone_captions.txt`, then (from the workspace root):

```bash
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python .agents/skills/short-lookdev/references/phone_sheet.py <slug>
```

It writes `board/hero_sheet.png` (phone size, real captions) and `board/safe_heroes.png` (the
same with platform safe zones). Open both (`read_file`) and check, per frame:

- readable and clear at this size; the subject is not tiny;
- nothing important under the caption band, the right-hand button rail or other red zones;
- materials are not flat or pale; things that touch or hover cast a visible shadow;
- no shape stamped identically many times, no moiré on far repeated objects;
- nothing near the lens looks smooth or primitive; no unwanted colour mixing.

Hero objects and the environment are real modelled/textured assets (downloaded CC0/CC-BY with
`CREDITS.md` or properly generated), never primitive stand-ins: `newton-moon`'s
sphere-cluster tree, box farmhouse and flat grass disc passed Gate C and were rejected in Build.

## Gate C, step 1: stills

No AI review (`short-pipeline`, "Minimum AI review"). Look at `hero_sheet.png` and
`safe_heroes.png` once, fix plain bugs, then show them with the shot plan (`short-storyboard`).
Log palette choices and rejections in `decisions.md`. Ask for approval and end the turn; on
approval write the user's words into `videos/<slug>/accepted.md`, record
`C_storyboard = "stills approved <date>, motion pending"`, then do step 2.

## Gate C, step 2: hook motion preview (user rule, 2026-11-25)

Only after the stills are approved. The user wants to see them move before Gate C closes.

- **Hook only, about 5–10 s.** If the hook section is longer, animate its opening beats and cut at
  a beat boundary; if it is shorter, animate just the hook.
- Final look, not a sketch: the approved geometry, materials, environment, lighting and camera
  move, the motion from `shots.yaml` on its words, the voice from the read-through, real captions.
- Copy [references/motion_preview.py](references/motion_preview.py) to `board/motion.py`. Its
  docstring has the two commands: render (on Linux under the memory cap), then captions +
  filmstrip. Outputs: `build/motion_preview.mp4` (`motion_preview_captioned.mp4` when
  `[captions] style = "glass"`: show that one) and `board/motion_strip_*.png`.
- No AI review: look at the filmstrip once (`read_file`) for plain bugs, then show the clip
  (give the path, or `xdg-open` if requested), ask for approval, end the turn.
- Rejected: Gate C stays open; fix the clip and show it again. If the problem is the look itself,
  go back to step 1.
- Approved: record `C_storyboard = "approved <date>"`, log the feedback in `decisions.md`, stop.
  Build starts the hook scene from `board/motion.py`.
