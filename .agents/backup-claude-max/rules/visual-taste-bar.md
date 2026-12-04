---
trigger: model_decision
description: Detailed visual quality bar, 2D/3D style, on-screen lettering, camera, fluid, caption, and poster cover rules for SeemsNot videos and independent video-review.
---

# Visual quality bar & taste rules (SeemsNot)

Distilled from user visual-taste memories (up to 2026-12-01).

## Core quality bar

- **Full quality from the first version**: cinematic lit 3D (PBR), topic-fitting environment (sky/backdrop/ground — never a plain single-colour background), real modelled/textured assets (never primitive stand-ins like sphere-cluster trees or box buildings), low warm key light, long shadows, and weak fill.
- **Motion-first**: something new happens every 1–1.5 s; solid explanatory props do the verbs rather than thin lines and labels drawn over an empty scene.
- **Act the narration & mix media from first stills (2026-11-30)**: every spoken line gets its own visible event. Mix media (`reference/media-mix.md`) — ManimGX 3D, designed 2D (Remotion/PixiJS), and real licensed photos/footage — planned per line from Gate C's first stills, keeping one cohesive palette.

## 2D, text & explanatory marks

- **Veritasium 2D, not cartoon (2026-11-30)**: 2D and sketch-style videos mean accurate explanatory diagrams (fields, arrows to scale, graphs, before/after on one stage, restrained palette). **No cartoon faces on objects, no mascots, no gag art** ("slop"). Casual humour belongs in the voice, not cartoon gags.
- **No pill labels and no slapped-on outlined text (2026-11-28)**: "the new em-dash of AI videos". Never float generic bold outlined text or rounded-rectangle pills/boxes. Words and numbers are in-world objects designed per video (signs, paint, physical lettering).
- **Abstract explanatory lines**: orbit circles, arrows, and guide curves stay thin abstract lines; do not turn them into matte 3D props unless they are replacing a physical prop that should carry the idea.

## Geometry, camera & fluids

- **True geometry & camera**: never rescale geometry to fit the frame; pull the camera back (`zoom` / `focal_distance`). Keep proportions true whenever proportion is the point.
- **Camera variety + calm camera (2026-11-28 / 11-30)**: vary camera angles across beats from the first stills (close-ups, low angles, chase angles — never one static top-down view), while keeping moves within beats few, slow, and purposeful (one move per idea, ~1.5–3 s eases, holds while actions play out, no extra turns to "land on words"). Use fast fly-throughs sparingly (1–2 earned moments, spaced well apart); dissolve cleanly between 2D and 3D.
- **Fluid motion (2026-11-27)**: render flow as dense, visibly travelling fibre smoke, never drawn streamlines or thin streaks.
- **Sketch layouts first (2026-11-28)**: on layout changes, sketch 2–3 flat shape options before building 3D; avoid diagram-like geometry.
- **CC0 model packs**: welcome early when they match the scene's style (compare side by side first; resize/repaint freely; ask before downloading).

## Captions, poster covers & render specs

- **Captions**: **"F glass pop"** (`[captions] style = "glass"` + hand-picked gold `keywords` in `project.toml`, rendered by `kit/caption_layer.py`).
- **Poster covers (2026-11-27)**: custom-rendered 1080×1920 poster (`board/thumb.py` + `board/thumb_letter.py` → `board/poster.png`). One huge subject, one visual puzzle readable without words, dramatic lighting, one main colour, at most 3–4 big words inside y 240–1680, readable at 180×320. Video frames with titles are rejected.
- **Final renders**: **720×1280 @ 30 fps** (`[profiles.final]`), upscaled to 1080×1920 CFR by `./vid deliver`. Never propose 1080p60 finals.
