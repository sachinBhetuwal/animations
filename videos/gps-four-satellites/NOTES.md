# Pipeline friction: gps-four-satellites

Tags: [plan] [missing] [slow] [env] [manimgx]

## Research
- [env] Fact-check subagents twice ended "without delivering a report" (no SubagentHandback); a SendMessage asking for the report recovered both. Brief subagents to call the hand-back explicitly.
- [env] Wikimedia `Special:FilePath` returned an HTML error page for some names (Earthlights_dmsp.jpg, Cloud_combined_2048.jpg); the API `imageinfo&iiurlwidth=` thumb URL always worked. Check downloads with PIL before using them.
- [env] incompetech "Cipher.mp3" returned an HTML page (3 KB); check file sizes after music downloads.

## Stage 3: look-dev / boards
- [manimgx] Textured spheres work: `Surface.uvs = (n,2)` + `paint.but(texture=uint8 RGBA, colormap=False)`; the texture's alpha is respected (night-lights shell). `Surface.uvs` is read-only after assignment: build the array first.
- [manimgx] `set_material(m.Material(...))` gives PBR; a Surface without it uses "Manim shading". Unlit = `set_shade_in_3d(False)` or MeshMobject vertex colours.
- [manimgx] Camera maths (from rendering/feed.py): eye = frame_center + focal_distance · rotation(phi, theta, gamma)[2]; screen = zoom·(r0·d, r1·d)/(1 − r2·d/fd). Used for camera-facing sphere rims (silhouette circle) and pinned marks.
- [plan] A stills file that doesn't set `m.config.pixel_width/height` renders 16:9 math into a 9:16 PNG: every pinned overlay lands in the wrong place. boards.py must set 9:16 like kit.short.configure.
- [plan] At 30 km scale the Earth's city-lights shell (1.0015 R = 9.6 km up) floats above everything and magnifies into blobs: hide it in close-ups.
- [plan] Translucent sphere fills add up fast: 4 overlapping shells at 0.05 tinted the whole frame; ≤ 0.022 + glowing rims read better.
- [missing] Boards as tracker states of the real world (board/boards.py + render_boards.py + sheet.py) replaced low-fi boards; the animatic tweens the same states. Worth a kit pattern.

## Stage 5: Build
- [slow] Holders that rebuild every frame (rims, shells) make long camera moves slow: S07 230 s for 27 s at draft. Fine for draft; final ≈ 2.5× longer.
- [plan] PowerShell `.Replace()` with "`n" inside a single-quoted string inserts a literal `n: use the Edit tool for multi-line edits.
- [plan] Editing common.py while `vid render` is running: later scenes import the new code, earlier ones don't. Re-render all after.
