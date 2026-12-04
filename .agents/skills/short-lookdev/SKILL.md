---
name: short-lookdev
description: >-
  Visual look, palette, captions, and in-world lettering for a video: write and validate
  videos/<slug>/look.py (kit.look.Look) and design the palette, 3D rig/materials, and lettering
  system before building s01_hook.py. (Optional hero stills & hook motion preview when full Gate C
  is requested.) Use for "look", "palette", "colours", "lighting", "materials for this video",
  "caption style", or editing look.py.
---

# Short look-dev (`look.py` → Gate 2 S01 Hook)

No house style: every video gets its own `look.py` (example: `videos/sphere-area/look.py`).
**Always read `library/bar/BAR.md` (`pass/` vs `fail/`) first** alongside the `always_on`
`.agents/rules/visual-taste-bar.md`.
In **AGY Lean (default)**, write and validate `look.py` and go straight to `scenes/common.py` +
`s01_hook.py` (`manimgx-scene`); hero stills (`board/lookdev.py`) and hook motion previews
(`board/motion.py`) are skipped unless requested, so all visual-bar checks happen directly on
`s01_hook.py` before Gate 2.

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

- **Captions: "F glass pop"** (`[captions] style = "glass"` + hand-picked gold `keywords` in
  `project.toml`, rendered by `kit/caption_layer.py`). Keep `CaptionStyle` above in `look.py` so
  `max_words`/`max_chars` set line breaks. Never use em-dashes in captions.
- Write a docstring with what each colour *means* and the video's lettering system.

## Validate

```bash
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -c "import sys; sys.path.insert(0, 'videos/<slug>'); from look import LOOK; from kit.look import validate; print(validate(LOOK) or 'ok')"
```

Checks contrast ≥ 4.5, roles ≥ 3, quantity colours apart in OKLab (plus deuteranopia). Ignore
the known false positive `"caption size too small for a phone"` for `size=32` (`font_size` is not
pixels); judge captions on rendered frames.

## Colour, lighting & mixed media

- **Translucent layers mix**: teal glass over a gold ball reads green. Keep teal over gold ≤ 0.08
  opacity; carry identity with bright rims/edge rings (`three.ring`).
- `"Emissive"` = unlit fill (no material) + a little bloom; `"glass"` = low opacity + rim circles.
- **3D rig** (`manimgx-3d`): `kit.three.MATERIALS`, `three.rig(scene, "studio"|"key_rim", key=…, env=…)`,
  `tone_mapping="agx"`. Pilot values: `exposure 1.45, bloom 0.05, ssao 0.5, key (4, -5, 7), env 1.1`.
- **Mixed media**: plan 3D, Veritasium-style 2D (no cartoon faces/gags), and licensed photos/footage
  across lines (`references/media-mix.md`), keeping one cohesive palette.

## Hardest assets & anti-slop visual checks (enforce on `s01_hook.py` before Gate 2)

- **Real modelled/textured assets only**: hero props and environment (sky/backdrop/ground — never a
  single-colour void) must use detailed procedural meshes (`manifold3d` / `Surface`) or licensed
  CC0/CC-BY packs (`CREDITS.md`), **never primitive stand-ins** (sphere-blob trees, box buildings,
  flat ground discs — rejected in `newton-moon`).
- **Test close-up assets first**: settle the 1–3 hardest assets (people, water, skies, close-ups)
  at their **closest camera distance** against the real lighting rig before building the rest.
- **Phone-size & surface check**: inspect frames (`read_file`) for readability at arm's-length phone
  scale (~180×320), visible contact/hover shadows, rich non-pale materials, no identical stamped
  clones, no moiré on far repeats, and nothing important under the caption band or right-hand rail.

## On-screen lettering

Never float generic bold/outlined text or pill boxes (`visual-taste-bar.md`). Every word and number
outside captions belongs to the video's world (e.g. `videos/braess-paradox/signs.py`: dot-matrix
signs, street signs, asphalt paint; `honest-map`: old-map lettering) — document the carriers in
`look.py`'s docstring.

## Optional: hero stills & hook motion preview (skipped in AGY Lean)

Only when full Gate C stills/previews are explicitly requested:
- Render `Hero<Section>` stills (`board/lookdev.py`, e.g. `videos/perlin-minecraft/board/lookdev3d.py`)
  at 1080×1920 with `kit.stills` (under `systemd-run` memory cap), then build the phone sheet:
  ```bash
  PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python .agents/skills/short-lookdev/references/phone_sheet.py <slug>
  ```
- For a separate hook preview, copy [references/motion_preview.py](references/motion_preview.py) to
  `board/motion.py` and render `build/motion_preview*.mp4` + `board/motion_strip_*.png`.
