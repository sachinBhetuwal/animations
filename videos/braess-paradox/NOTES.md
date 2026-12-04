# Notes: Braess's Paradox

Pipeline friction log. Tags: `[plan] [missing] [slow] [env] [manimgx]`.

- [env] 2026-11-28: nytimes.com cannot be fetched, so the Kolata article behind F6 is unread; script wording rests on Wikipedia. PDFs a web-fetch agent cannot read are saved locally and read with `pdftotext`.
- [plan] 2026-11-28: short lines race in the Edge voice (4-5 words about 210 wpm even at rate -22).
- [manimgx] 2026-11-28: the sun's one shadow map fits the whole scene: a horizon ring 150 units wide made shadows faint and blurry. The ring is now added only when the sky is in view (`town.scenery(horizon=True)`).
- [manimgx] 2026-11-28: a double-sided triangle sharing its corners gives zero normals, and bloom turns that into huge white blobs. Give each face its own corners.
- [manimgx] 2026-11-28: AgX turns warm-lit taxi yellow peach; a greener paint (#E6C700) and lower city exposure keep it yellow.
- [plan] 2026-11-28: follow-camera and push-in shots need signs placed per view (`stage.stand` gives the ground point under a pixel); a sign fixed for the wide view lands on a bridge or leaves the frame.
- [manimgx] 2026-11-28: a sky wall between the sun and the model shadows the whole set. Add it only on the side the camera faces, narrow (spread 40), and keep the camera looking away from the sun (town: not toward azimuth 160-240).
- [env] 2026-11-28: the built-in browser pane saves no downloads; free itch.io files were fetched with a small script that repeats the page's own download requests (after the user's approval).
- [missing] 2026-11-28: ManimGX has no model loader; videos/braess-paradox/models.py reads Kenney OBJ + MTL + colormap into coloured meshes.
- [plan] 2026-11-28: motion preview renders use GEMINI_API_KEY=blocked so a voice-cache miss fails instead of spending a request; the stored final take resolved from cache.
- [manimgx] 2026-11-28: `inspect` keeps every frame's uploads: a scene that rewrites mesh points each frame grows about 1.5 GB per second of video and is OOM-killed. `render` stays near 2.5 GB. Check frames from the draft MP4 instead.
- [plan] 2026-11-28: Build drives all five scenes from one world that is a pure function of the video's time (scenes/common.py Clock, director.py, routes.py), so joins need no state hand-over. Any change to a shared module re-renders all scenes.
- [plan] 2026-11-28: do not import board/lookdev.py or board/motion.py from scene code: both set m.config at import.
- [manimgx] 2026-11-28: render died with "unknown brush" / "unknown shape": past feed.BUDGET the engine evicts what earlier, still queued frames use. scenes/common.py makes every sweep spare the last 20 frames.
- [env] 2026-11-28: a draft render (about 5 GB, under the 9G cap) ran the machine out of memory with other apps open and the Claude app was killed. Used VID_MEM=7G VID_SWAP=3G after that.
- [plan] 2026-11-28: a road-layout change after Build meant new positions in routes.py, cameras.py, town_world.py and the signs; shared views now live in scenes/views.py so cameras and placed boards cannot drift apart.

## Story, round 2
- [env] edge-tts returned "No audio was received" for different short phrases on some runs; rerunning worked (cached beats are kept).
- [missing] `vid readthrough` has no way to record a draft voice beside an approved final one (it uses [voice] and overwrites build/readthrough.*); used a one-off script that writes readthrough_draft4_edge.* instead.
- [manimgx] 2026-11-28: the bundled Noto Sans has no "ExtraBold" named variation in Pillow; use "Bold".
- [plan] 2026-11-28: a billboard placed along the view ray (lookdev.place) stands on long posts over the village; signs_v4.total() solves for a ground position and width from the wanted pixel instead.
- [plan] 2026-11-28: check retimed beats with single frames at video times (a Director at span (T-0.1, T+0.1), kit.stills.grab): seconds per frame, no draft render needed.
- [manimgx] 2026-11-28: scene lengths round up to frames, so a scene's last frame can be up to 0.05 s past the next scene's first: keep the camera still at scene joins.
- [plan] 2026-11-28: painted road text reads upside down from the far side; town_world fades the 45s there and shows a flipped copy of the 0.


## Sound (2026-11-28)
- [missing] No sound font or synth on this machine: the pitched notes and bass are numpy synthesis in sound/sketches.py.
- [plan] build/readthrough.json times lack the scenes' holds (up to 0.9 s late in the video); take sound times from kit.mix.timeline.
- [plan] 2026-11-28: event-timed soundtrack: the master is built outside `kit.mix` and stream-copied onto mixed.mp4, captioned.mp4 and deliver/ (sound/apply_academa.py), so no video re-encode; `vid mix` is not used and its stale report_final.json would feed `vid qa` (moved to build/old/mix_make_beat/).
- [missing] `kit.mix` has no way to take synthesised event sounds timed to scene keys; academa.py imports scenes/common.CLOCK and routes for them.
