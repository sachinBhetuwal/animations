---
name: manimgx-3d
description: >-
  3D/PBR scenes in ManimGX 0.1.1 for the 9:16 Shorts pipeline: Short3D camera set-up, kit.three
  (rigs, materials, open_tube, sphere_zone, ring, pin_to_screen, camera_basis), camera
  choreography in a vertical frame, 2D overlays pinned over 3D, translucency and colour mixing,
  procedural geometry (analytic Surfaces, manifold3d), engine limits, and 3D QA. Use for 3D
  shots, materials, lights, meshes, camera moves, or a 3D scene that looks wrong. Load manimgx-
  scene too.
---

# ManimGX 3D (with `manimgx-scene`)

Worked example: `videos/sphere-area/scenes/common.py` (`setup_camera`, `Hero`, `Slices`, `Sheet`,
`camera_to`, `nearest`, `pin_only`) and `s01`–`s05`. Look values come from `LOOK.extra`.

## Camera set-up (every Short3D scene, from the saved state)

```python
cam = scene.camera
cam.tone_mapping = "agx"; cam.exposure = X["exposure"]; cam.bloom = X["bloom"]; cam.ambient_occlusion = X["ssao"]
scene.set_camera_orientation(phi=st["phi"], theta=st["theta"], zoom=st["zoom"], focal_distance=st["focal_distance"])
three.rig(scene, "studio", key=X["key"], env=X["env"])          # env light + one key sun with shadows
three.pin_to_screen(scene, point_or_callable, layout.STAGE_CORE.center)
```

- `pin_to_screen` keeps a world point drawn at a 2D layout spot however the camera orbits, by
  moving the look-at point each tick. It does `scene.add(cam.frame)`: **the camera frame's
  updaters only run if the frame is in the scene** (without it the pin silently stopped, and
  a 2D overlay ended 0.5 units off the ball after a 114° swing).
- `save_state()` stores `phi`/`theta`/`zoom`/`focal_distance` automatically; the next scene restores
  them so the cut is invisible. Store your trackers too (`pin_x`, `pin_z`, `z0`, …).

## Camera choreography (9:16)

- Animate camera trackers **inside a beat span**: `camera_to(scene, phi=…, theta=…, zoom=…,
  focal_distance=…)` (an `AnimationGroup` of `tracker.animate.set_value`), not `move_camera`.
- `nearest(angle, current)` adds whole turns so the camera takes the short way after an orbit.
- Slow orbit: updater on `theta_tracker` (0.06 rad/s), and `scene.add(tracker)`; stop it before
  a precise move.
- `focal_distance` 60–120 ≈ orthographic (analytic views, side-on cross-sections), 14–30 for
  drama. No real orthographic camera in 0.1.1.
- **Never rescale geometry to fit the frame; pull the camera back** (zoom tracker). The pilot's
  unrolled can stays 2πr × 2r at true size and the camera zooms 1 → 0.40, so "2r tall = the
  ball's diameter" stays visible. Compute what fits with the perspective scale
  `F / (F + depth)` (see `SHEET_MAG`, `sheet_screen_box` in `common.py`).
- Vertical frame: tall subjects, top-to-bottom motion; hero in `STAGE_CORE`, left of centre.

## 2D over 3D

- Captions are pinned by kit. Your labels/formulas: `self.add_fixed_in_frame_mobjects(m)` when
  shown at once; when an animation (`Write`, `Create`, `FadeIn`) will add it later, **pin first
  without adding**: `scene.camera.add_fixed_in_frame_mobjects(*mobs)`. Unpinned, it lies flat in 3D.
- Overlay geometry that must match the 3D view (a cross-section) is computed in screen space
  from the camera maths (`P(x, z)` in `common.py`), seen near-orthographic.

## Materials, translucency, colour

- `three.material("gold"|"glass"|"matte"|"satin"|"brushed"|"chalk", **over)`; only `metallic`,
  `roughness`, `reflectance` exist (no emission, clearcoat, real glass).
- Glass = low opacity + `three.ring` rims. "Emissive" = a fill with no material + bloom.
- **Translucent colours mix**: teal over gold reads green. Keep teal over gold ≤ 0.08 opacity,
  carry identity with edge rings, fade a teal sheet while it passes in front of the gold ball.
- A translucent `Cylinder` showed a stray flat panel: use `three.open_tube` (capless Surface)
  plus `three.ring` rims.

## Geometry

- Analytic first: `m.Surface`, `three.sphere_zone` (band/cap between heights), `three.open_tube`,
  morphs by redrawing from trackers with `m.always_redraw` (`Slices`, `Sheet` in `common.py`).
- Booleans/procedural solids: `kit.meshes` (manifold3d 3.5.5 → `MeshMobject`): `steinmetz`,
  `cut`/`slab` (caps unwelded, as groups), `mobject(mesh, color, material, group_colors)`,
  `live_cut` (rebuild per frame, ~2 ms), `morph_pair` (same triangles), `cached(..., at=__file__)`.
  Read `references/manifold3d.md` first: shading is topology (no custom normals), never
  `Transform` across a boolean, pass `circular_segments` (default is 8 at r = 1).
- Limits (0.1.1): no depth of field, fog, motion blur, area lights; ≤ 8 lights; one fitted
  shadow map; no billboards (labels = pinned 2D at projected points); curves have no thickness.

## 3D QA

`inspect` does no layout checks on 3D. Look at every storyboard frame yourself (`read_file`), check the hero
against the safe zones with `./vid qa`'s `qa/frames/safe_<profile>.png`, and grab exact frames:

```bash
# Linux (Fedora — one at a time under a memory cap; use 7G/3G when other apps are open, 9G/4G when dedicated):
VID_PROFILE=draft systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
  ~/.local/share/uv/tools/manimgx/bin/python -m manimgx inspect videos/<slug>/scenes/s03_why.py S03Why -t 1.0,2.5,end -o videos/<slug>/build/inspect/s03_t.png
```

A projected-bbox safe-zone check for 3D subjects is still missing (`NOTES.md`). Render cost: PBR at
1080×1920@60 was ≈ 4 min per 60 s on the integrated Radeon (finals are now 720×1280@30; 1080p
finals crashed that GPU on `newton-moon`); one render at a time.
