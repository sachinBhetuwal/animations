# ManimGX 0.1.1 pitfalls (learned on the sphere-area pilot)

Each one cost at least one render iteration. Source: `videos/sphere-area/NOTES.md`.

## Timing and beats

- **`TransformFromCopy` and `Indicate` add their mobject when the *beat* starts**, not when their
  delayed span does: `say()` wraps spans in `Succession(Wait, anim)`. An object that should not
  be visible yet shows from the beat's first frame. Only animations that start invisible
  (`Create`, `Write`, `FadeIn`, `GrowFromCenter`, `GrowArrow`, …) are safe on objects not yet on
  screen. Workaround for "fly a copy": make `c = label.copy()` sitting exactly on the label
  (invisible until it moves) and `Transform(c, target)` (s04_payoff.py).
- `say()` stretches a span to the animation's own `run_time` when that is longer (Indicate = 1 s),
  so short beats grow. Give quick spans explicit short run_times.
- Brackets don't change the voice cache key (it is the bracket-free text): adding spans after
  Gate B costs no re-voice.

## Objects and text

- `Scene.frame` is taken (an int). Never name a scene method or attribute `frame`.
- `m.Word` is not exported at top level: `from manimgx.audio.sound import Speech, Word`.
- `MathTex("a", "×", "b")` split into args mis-set "2r" (rode high). Build separate `MathTex`
  parts and `VGroup(...).arrange(m.RIGHT)`.
- Per-word `Text`s aligned with `aligned_edge=DOWN` don't share a baseline ("up", "why" ride
  high). Use one `Text`; it has one glyph per non-space character, so word k is a glyph slice
  (`kit.captions.word_slices`).
- `font_size` is not pixels (42 ≈ 35 px characters). Measure with a probe glyph if size matters.
- `DecimalNumber` counting up grows from its left edge into its neighbour: re-arrange the row
  in an updater every frame (`common.counters`).
- Updaters only run on mobjects that are in the scene: `scene.add(tracker)` for a ValueTracker
  with an updater (orbit), `scene.add(cam.frame)` for the camera frame.
- `remove_fixed_in_frame_mobjects` is documented online but not in 0.1.1.

## Files and environment

- Scene files insert the workspace root with `sys.path[:0] = [str(Path(__file__).resolve().parents[3])]`.
- `Scene.speech` would cache voice beside the scene file; `kit.short` overrides it to one cache
  per video (`scenes/voice`). Scenes outside `scenes/` (e.g. `board/motion.py`) share it.
- `kit.stills.load_scene` needs the scene's folder on sys.path (it adds it).
- Exact stills: use `manimgx inspect -t <times>` or `python -m kit.stills`; ffmpeg `select` on
  short ManimGX MP4s comes back empty (VFR, held frames written once).
- Always edit files with `edit_file`/`write_file` to preserve UTF-8 symbols (e.g., `"4πr²"`).

## 3D (more in manimgx-3d)

- The camera frame must be in the scene or `pin_to_screen` silently stops following.
- Pin 2D overlays **before** an animation adds them: `scene.camera.add_fixed_in_frame_mobjects(*mobs)`
  without adding (`common.pin_only`); else they lie flat in 3D.
- Translucent colours mix (teal over gold = green): teal over gold ≤ 0.08 opacity.
- 3D scenes get no inspect layout checks.
