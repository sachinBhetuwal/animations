# Pipeline friction log: phone-charging

Tags: `[plan]` `[missing]` `[slow]` `[env]` `[manimgx]`

## Research

## Design
- [manimgx] 2026-11-29: PBR metallic gold spheres between stacked shelves pick up dark ceiling shadows and turn muddy olive-brown (`#8C6B32`), or pink under a red warning point light. Fix: bake 3D studio lighting (warm amber shadow, `#FFC42E` body, `#FFE47A` rim, `#FFFDF2` specular highlight) directly into the ion sphere vertex colours (`golden_ion_sphere` in `bench.py`).
- [manimgx] 2026-11-29: `rounded_box` quadrant arcs had duplicate vertices at `a = pi/2` boundaries and 4-ring bevel creases on flat top/bottom caps. Fix: 2-ring hard-cap loft in `shapes.py`.
