# Pipeline friction log: honest-map

Newest at the bottom. Tags: [plan] [missing] [slow] [env] [manimgx].

## Stage 1: research (2026-11-21)
- [plan] Started as "sphere-area-v2" (a polished pilot); at Gate A the user chose the maps angle and dropped 4πr², so the folder was renamed to honest-map. `vid new` would have helped; done by hand.
- Fact checks: two parallel-ish subagents (F7–F9, then F10–F15), ~2–3 min each. USGS Snyder PDF and Britannica return 403 to automated fetches; cite Snyder via Wikipedia.

## Stage 2: script
- [plan] kit's 165 wpm estimate said 119 s; the real read-through is 129.7 s (inter-beat gaps + slowed payoff lines).
- [plan] Edge still races a 10-word two-sentence beat: B05.2 at DIR rate -2/-8 read 244 wpm; -10/-12 → 233; it took -22/-24 to reach ~200 wpm.
- [env] theguardian.com refuses automated fetches (permanent); press.un.org shows a bot challenge. news.un.org works.
- Draft 2 at base +6: 114.8 s, ~175 wpm average. Even at DIR -26/-28, B05.2 reads 231 wpm: edge barely slows short two-sentence beats at a fast base rate.

## Stage 3: boards + look (2026-11-21)
- [manimgx] MeshMobject takes `uvs=` + `texture=` (uv (0,0) = top-left): real texture mapping on any mesh, lit with `shade_in_3d=True` + set_material. This is how the world mesh works.
- [plan] A bug of mine cost ~1 h: wrapping longitudes to [-180, 180) sent the grid's last column (+180°) back to -180°, drawing map-wide triangles over everything. It looked like an engine bug (lit/unlit, index limits, z-fighting were all suspected first). world.lam now keeps both ends.
- [manimgx] The sun's shadow map is fitted to the whole scene; with a 150-unit room dome it is far too coarse. Only the SpotLight (tight cone) casts shadows.
- [manimgx] Camera focal_distance must stay inside the room dome (F 90 > r 60 showed the dome's outside: black frame). Dome radius is now 150.
- [manimgx] SpotLight exists (location, toward, angle, softness, radius, shadows): good for lamp pools.
- [env] upload.wikimedia.org answers HTTP 429 to scripted downloads from this IP (even with a descriptive UA and pauses); the Commons API works. The NASA eoimages mirror timed out. Portraits: the user saves them from a browser.
- [missing] No projected-bbox safe-zone check for 3D yet; heroes were checked by eye and with LookDevSafe.
- Stills: ~10–20 s each at 1080×1920 (world mesh 1°, highlights 0.5°, chunked ≤ 60 k vertices).

## Stage 4: voice + animatic (2026-11-21)
- [manimgx] The pilot's animatic pulses the whole board with Indicate(color=highlight), which floods filled maps to solid cream mid-beat. honest-map pulses a small gold cue dot per [span] instead.
- [env] ffmpeg/ffprobe are not on PATH; use imageio_ffmpeg.get_ffmpeg_exe() from the venv for contact sheets and durations.
- [plan] The render prints inspect flags for the low-fi notes (small text, cards over shapes); they are by design on boards.

## Stage 5: scenes (2026-11-21)
- [plan] scenes\common.py: `Director` (tweens on the scene clock, its updater mobject added first so trackers/morph/camera are set before anything reads them), `Beat` (word times of the cached speech before `self.beat()` plays it), `Stage` (camera pin + screen trackers, lamp/fill trackers, room, desk), `Morph` + `Earth` (textured lon/lat layers sharing one morph state, `route` flat → wall → tube → sphere). Scenes call `self.beat(id)` with no animations. Worth lifting into kit if the next video is 3D.
- [manimgx] `always_redraw` can't SHRINK a group ("Can't stretch array to a shorter length"): a redraw that returns an empty Group (or fewer meshes) after a fuller one crashes. Keep the same parts and set opacity 0 instead.
- [manimgx] `set_opacity` also fills unfilled lines and sets the background stroke (label halos go solid). common.set_op scales each part's own fill/stroke/background opacities instead; record the design opacity first (a helper that pre-set opacity 0 made the equator ring permanently invisible).
- [manimgx] A pinned (fixed-in-frame) mobject outside the frame draws a dot at the frame edge. Never park cards/strips off-screen: slide a short way and fade.
- [manimgx] `inspect -t a,b` stops at the last time: no tear_down, so no build\state\<Class>.json. Add `end` to the times when the next scene needs the state.
- [manimgx] MeshMobject vertices update by assigning `mob.points` (uvs/texture kept): the whole Earth morph is numpy per frame (~65 k vertices, fine at draft).
- [plan] kit.build's cache hash covers common.py, look.py and the kit, NOT world.py: after editing world.py render with `--force`.
- [plan] shots.yaml had a wrong camera theta for B05.1 (-56° faces the Atlantic, Greenland is at azimuth -146.5°); fixed in build, noted in `built:`.
- [missing] The three portraits are still not in assets\media (placeholder cards in B03.1 and B07.1).
- Draft render: 7 scenes in 119 s total, stitched 1:57.9. kit.seams 2.45–3.91 mean |Δ|; every pair matches in content, and the residue is the last caption (on the outgoing clip's last frame, gone on the next clip's first). [plan] kit.seams could compare with VID_NOCAPTIONS, or mask the caption band.
- [plan] Gate C judged hero STILLS, so a static plan passed: draft 1 looked right frame by frame and was dull in motion. A 1-frame-per-second contact sheet of the draft (qa/draft_v1_contact_1s.png) shows it at a glance (runs of identical tiles). [missing] Gate C should show a motion check (animatic with the planned motion, or a per-beat "what moves every 1.5 s" list), and short-storyboard's template needs motion_rules (do the verb, density, countable numbers, fill the frame).
- [manimgx] A MeshMobject's vertex colours can change per frame: `mob.paint = mob.paint.but(fill=(n,4) array)` (the 165 vote studs).
- [manimgx] Back-to-back duplicate triangles (same vertices, both windings) shade to NaN and bloom into a huge white blob. Give two-sided thin parts two slightly offset layers.
- [plan] common v2 kit worth lifting: `Disc` (a true circle as a lon/lat fan riding any Morph), `Copies` (rotate_to copies with a 'looks as big' blend), `Ticker` (rolling lettered numbers without per-frame Text), `africa_pack` (greedy raster packing), `true_shapes` (orthographic, area-matched, lerpable to any projection), latitude-band layers for "printing" and ripples.
- [plan] A variable named `base` in a closure got rebound by a later loop (`for … base in cands`) and broke the plate updater: name closure state uniquely.

## Stage 6: sound (2026-11-21)
- [plan] make_sfx.py pointed at `RPGsounds_Kenney/`, but the files are in `RPGsounds_Kenney/OGG/`. kit.mix crashed in decode_stereo with only the path to go on. [missing] mix could check that every cue file exists before decoding.
- [plan] duck_db is not the same as "dB under speech". The lifts and stingers add to the measured figure: duck 10 gave −14.4, 12 gave −15.6, and 13.5 gave −16.3.
- [plan] The music is shorter than the video. make_score.py's section cuts hidden in silences worked without needing a second track.

## Stage 8: deliver (2026-11-22)
- [manimgx] A pinned ImageMobject behind or among vector fills: in 0.1.1 the picture (a mesh) draws BEFORE vector fills, so a filled mount or shadow rectangle behind it covers it completely (portraits came out as blank cream cards). common.portrait_card now builds the mount and shadow as strips around the picture. Also, common.set_op faded images through set_fill, which pictures ignore; images now use set_opacity.
- [plan] kit.build's cache hash doesn't cover assets\media: saving the portraits changed nothing until common.py changed. Draft videos made before the fix still show blank cards; the user watched one and reported the portraits missing.
- [plan] kit.deliver.cover drew the title at a fixed 132 px, and "Africa = 14 Greenlands" overflowed both edges. Each line now shrinks to fit inside the side margins (kit fix).
- [plan] The cover time must be past any ticking counter: 12.4 s showed "11", so it moved to 12.7 s, which shows "14".
- [plan] Sound for the final profile: re-run `make_beat.py final` before `vid mix final`; the stem is built on that profile's own timings (117.66 s vs 117.83 s in the draft).
- [env] The final render was stopped by a session restart after S06. Re-running `vid render final` re-rendered only what had changed (S01, S02, S07).

## Stage 7: QA (2026-11-21)
- [manimgx] Draft clips come out VFR: ManimGX writes identical frames as one longer frame (2958 frames over 117.9 s, "25.1 fps"; QA warns). kit.deliver re-encodes at a fixed fps and tags bt709, so this is draft-only. The timestamp gaps are a free stillness map: 20.7 s held in all, longest 1.33 s, mostly on the silences before reveals.
- [missing] No safe-zone check for pinned labels placed at 3D-projected points. The safe sheet found five crossing the button rail or the frame edge. common.keep_safe now clamps them; kit.layout could provide it.
- [env] The whisper round trip crashed (exit 3221225477): the narration check was SKIPPED.

## Sound round 5: beat stem (2026-11-22)
- [env] `Invoke-WebRequest` GET returned 404 for the Renoise files although HEAD returned 200; `curl.exe` fetched them fine.
- [plan] The loop length is the stitched VIDEO stream (117.86 s), not `mix.timeline`'s total (117.83 s, the scene-clip sum) or the audio stream (~118.04 s). A stem cut to the timeline total left a 30 ms hole at the seam. make_beat.py probes the video stream.
- [plan] kit.mix crashed when `[mix] fade_out = 0` (`music[-0:]` is the whole array). It is now guarded (`fo > 0`); old configs behave the same.
- [missing] kit.mix's ducking assumed the video ends. It now has opt-in `[mix] loop = true`, which wraps the duck envelope across the seam. Other looping videos should turn it on.
- [plan] The `kit.audiogram card` "sub %" figure hides phone translation. Measure the bands (<80 / 80–250 Hz) directly. The first stem looked fine and was sub-dominated, as the PoC had been.
- [env] Editing a .py via PowerShell `[IO.File]::ReadAllText/WriteAllText` without an explicit UTF-8 encoding garbled the box-drawing characters in comments. Use the Edit tool, or pass `UTF8Encoding($false)`.

## Voice v2 + re-render (2026-11-26, Linux)
- [manimgx] Stream-copy concat of the scene clips (VFR, long B-frame delay) moved S06/S07 0.7-0.8 s early against the audio; the beats, captions and voice looked right per clip. kit.build.stitch now decodes and re-encodes (concat filter, CFR). Check: compare stitched frames with each clip's frames, per scene.
- [plan] The same concat kept each AAC clip's priming samples: voice +21 ms later per join (fixed by the same change).
- [plan] kit.mix muxed with -shortest, which dropped the last 4 frames once audio and video were equal length (broke the loop). Removed.
- [env] Georgia is not on Fedora: copied georgia*.ttf from the Windows drive to ~/.local/share/fonts.
- [plan] Gemini 3.8 TTS replies are WAV with a trailing C2PA chunk; read as raw PCM it is the end-of-take noise burst. kit.gemini_voice.wav_data parses it.
- [plan] script.md has HOLD: (silence after a beat); [voice] lufs sets the per-beat voice level.
