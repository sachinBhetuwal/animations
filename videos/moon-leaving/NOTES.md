
## Script + voice
- 2026-11-29 [env] Gemini 3.8 TTS (one whole-script request) twice hung past 10 min, once skipped two sentences (take 3, kept as sound/audition/Puck_v3_dropped) and once invented a sentence about a coffee shop (take 4, raw in Puck_v4_raw; cut at 97.8-104.3 s). Always run sound/take_check.py (Vosk vs script, MISSING/EXTRA) before sending a take.

## Shot plan + look
- 2026-11-29 [manimgx] kit.stills camera: pin_to_screen with a screen offset moves the eye too (eye went under the sand: black frame); aim with screen (0,0). `zoom` sets frame width 8/zoom units AT the target distance, so a close camera needs zoom 4-8 for a normal lens.
- 2026-11-29 [manimgx] NP.mesh drops faces whose shared-vertex normals disagree: boxes need their own 4 vertices per face (world._box).
- 2026-11-29 [plan] Swash sheet (thin translucent layer on sand) rendered as a glowing slab: off. Sea mesh now runs under the sloped sand so the shoreline is the real intersection.
- 2026-11-29 [slow] Hand: modelled finger and Artec scan both rejected by the user; no person on screen.
- 2026-11-29 [manimgx] Every mesh casts a full shadow from a shadowing light, even see-through and unlit ones: the water envelope darkened the whole Earth. Space key light now has shadows=False.
- 2026-11-29 [plan] Generated 3D-noise clouds read as grey marble; newton-moon's cloud_alpha kept (pole now on the globe's limb, pole_y=False).
- 2026-11-29 [manimgx] focal_distance sets the lens: a camera target 30 units away narrowed the FOV and the Moon filled the frame. Keep targets at a fixed distance from the eye (~9 m beach, fd of the shot) when moving the camera.
- 2026-11-29 [plan] Camera moves that overlap in say() fight each other: each move starts from where the camera really is (Cam.cur), and a world swap is split around the word (tilt up ends span 1, tilt down starts span 2).

## Scenes
- 2026-11-29 [manimgx] three.pin_to_screen moves the look-at in the camera frame's own updater, which can run before a cue's updater: a camera *jump* (world swap) showed one frame aimed at the old target (black frame / inside Earth). Cam.apply now also moves cam.frame at once (scenes/common.py).
- 2026-11-29 [plan] Cues only on [span] words were too coarse (one animation per span, nothing before the first span). scenes/common.Timeline runs cue functions at any word's real time in the cached take (speech.words), via one updater; scenes pass no span animations.
- 2026-11-29 [manimgx] `manimgx inspect -t ...` does not write build/state/<Class>.json; the next scene needs a real `vid render` (or a plain inspect) of the previous one first.
- 2026-11-29 [env] `vid render --only` takes `s01,s02` (comma) or repeated --only, not two words.
- 2026-11-29 [plan] Zooming a Cam pose: stills use aim(eye, target, zoom) with the target at its real distance; Cam keeps targets ~9 units out, so the same lens is zoom * dist / 9 (aim9 in s04-s06). Getting it backwards gave a fish-eye.
- 2026-11-29 [manimgx] Geometric zoom interpolation (z0 * (z1/z0)**k) is needed for push-ins/pull-backs over 10-100x; linear zoom holds the close-up until the last frames.
- 2026-11-29 [plan] A world swap hidden inside a full-frame close-up (beach Moon -> space Moon; Moon -> its ground; Earth -> beach) reads as one move. Keep the close-up eye off any line through another body (the first try put the eye inside Earth).
- 2026-11-29 [manimgx] Seven-segment LED quads z-fight with the window box under them at 2-3 mm: lift them 7-10 mm.
- [manimgx] A key saved with `save_state(phi=...)` is overwritten by the camera's own `phi`: name scene values apart (`moon_phi`). S05/S06 started with the Moon in the wrong place.
- [manimgx] A Timeline cue that outlasts a world swap re-adds the old world's objects (S06 tide and spiral over the beach): guard it. A removed helper's updater can still run once that frame (S06 atmosphere).
- [manimgx] A cue with negative dt at the first word starts mid-move: the seam jumps (S04).
- [manimgx] Long per-frame sea redraw passes the feeder's 768 MB budget: "unknown texture"; S06 sets feed.KEEP = SWEEP = 30.
- [env] The app was closed for lack of memory while rendering: run `vid render` in its own unit (`systemd-run --user --unit=...`, VID_MEM=5G) so it outlives the session.

## Finish
- [missing] vid qa crashes without script/lexicon.yaml (vid deliver stops after encoding): added an empty one.
- [plan] Custom soundtrack: vid mix is not used; mux sound/feels.py master onto build/final/stitched.mp4 as mixed.mp4, then vid deliver. deliver rewrites metadata.md (the CC BY checklist line was edited by hand).
