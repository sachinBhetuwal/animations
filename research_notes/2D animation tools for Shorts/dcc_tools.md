# Desktop/DCC tools for scripted, polished 2D-looking explainer animation (Blender, Godot, Synfig, OpenToonz, Cavalry, AE+Lottie)

Context: solo creator, AI agent writes all code, Fedora Linux, headless, 70 s 9:16 Shorts at 720x1280@30 (2100 frames), Kurzgesagt-level target. Research done 2026-11-29 with web search only (about 10 searches); several claims rest on older forum threads and are flagged.

## Visual ceiling: what Kurzgesagt uses and which tool can reach that look

### Takeaway
Kurzgesagt's videos are made in Adobe Illustrator (art) plus After Effects (animation), with Cinema 4D experiments more recently. Of the free Linux tools, Blender (EEVEE with flat/toon shading, plus Grease Pencil) has the highest ceiling for a lit flat look. Godot can reach a clean flat vector look with 2D lights and glow. Synfig and OpenToonz have a lower ceiling and are harder to script.

### Cited Findings
- The team's own "How to make a Kurzgesagt video in 1200 hours" (transcript) says animation happens in After Effects, with Cinema 4D experiments more recent. Illustrated scenes are taken apart and the hundreds or thousands of parts are imported into After Effects — [Rosetta transcript](https://rosetta.to/u/kurzgesagt/how-to-make-a-kurzgesagt-video-in-1200-hours); [Gigazine](https://gigazine.net/gsc_news/en/20200217-science-animation-making); [Kurzgesagt process page](https://kurzgesagt.org/youtube/)
- Illustrator for the art, After Effects for the animation (secondhand, citing an Adobe article) — [Toolfarm](https://www.toolfarm.com/?p=77543). A 2014 thread lists Illustrator CS6 + AE CS6 — [Adobe Community](https://community.adobe.com/questions-652/how-to-animate-like-kurzgesagt-on-youtube-using-illustrator-flash-776370)
- Kurzgesagt used Blender for its video game. 80.lv only guesses that the videos still use AE — [80.lv](https://80.lv/articles/kurzgesagt-revealed-how-it-uses-blender-for-new-video-game)
- Blender Studio's film *Wing It* got flat colour patches by limiting shading normals to a few average directions, which removes gradients on round shapes. This is the core trick for a flat illustrated look in 3D — [Blender Studio blog](https://studio.blender.org/blog/shading-and-rendering-of-wing-it)
- Toon/NPR setups use EEVEE's Shader-to-RGB node, which does not work in Cycles. So the flat-lit look is tied to EEVEE — [NPR Shader Kit docs](https://superhivemarket.com/products/npr-shader-kit--stylized-rendering/docs); [BlenderKit toon shader](https://blenderkit.com/asset-gallery-detail/7bf2cbdb-8dca-4d0a-a418-0cb0d9752547); [TehMerow EEVEE toon wiki](https://github.com/TehMerow/Tutorials/wiki/Toon-Shading-with-Eevee)

### Inferences
- The Kurzgesagt look is mostly *design*: palette, shapes, gradients, glow, rim light and soft shadows. Tools matter less. Blender EEVEE (flat-shaded 3D with orthographic or long-lens camera, bloom, gradients, soft shadows, DOF, motion blur) can give "flat but lit" with real parallax and camera moves. That fits the user's saved preferences (lit 3D, camera moves, never rescale geometry).
- Grease Pencil v3 suits hand-drawn line or fill elements and line-art outlines layered over 3D.

### Gaps
- No primary Kurzgesagt interview from 2024–2026 was found to confirm their current toolset.
- I did not verify standout Godot-made, Synfig-made or OpenToonz-made explainer channels. OpenToonz descends from Toonz (Studio Ghibli's pipeline, per general knowledge; not sourced here).

## Scriptability and headless rendering on Linux

### Takeaway
Blender (`bpy`, `blender -b --python`) is fully scriptable. Its catch is that EEVEE needs a GPU OpenGL/EGL context even in `-b` mode. Godot is fully scriptable (GDScript) and renders deterministic frames with `--write-movie --fixed-fps`. Synfig is scriptable only by generating `.sif` XML and rendering with the `synfig` CLI. OpenToonz has ToonzScript (JS) and `tcomposer`, which is fragile. Cavalry and After Effects have no Linux builds. Lottie JSON can be rendered on Linux (rlottie, Skia), but you have to author it somewhere.

### Cited Findings
- **Blender GPv3 API (4.3+):** the GP Python API was rewritten, and pre-4.3 add-ons break. The object type is now GREASEPENCIL, operators are `bpy.ops.grease_pencil.*`, GP modifiers are regular `object.modifiers`, stroke data is stored as attributes on `frame.drawing`, and frames are moved with `frames.move()` — [4.3 GP migration](https://developer.blender.org/docs/release_notes/4.3/grease_pencil_migration/); [4.3 Python API notes](https://developer.blender.org/docs/release_notes/4.3/python_api/); [GPv3 Python API issue](https://projects.blender.org/blender/blender/issues/116043). Early on, docs for the stroke and point classes were thin — [devtalk feedback](https://devtalk.blender.org/t/blender-4-3-grease-pencil-v3-feedback/32115). Geometry Nodes now work on GP — [CG Channel](https://www.cgchannel.com/?p=161657)
- **EEVEE headless:** a developer answer says EEVEE always needs OpenGL whether or not `-b` is used. Cycles does not — [devtalk](https://devtalk.blender.org/t/blender-2-8-unable-to-open-a-display-by-the-rendering-on-the-background-eevee/1436/19). `xvfb-run blender -b ...` works but was reported very slow (software GL) — [same thread](https://devtalk.blender.org/t/blender-2-8-unable-to-open-a-display-by-the-rendering-on-the-background-eevee/1436). EGL is the route to accelerated rendering without X — [devtalk](https://devtalk.blender.org/t/blender-2-8-unable-to-open-a-display-by-the-rendering-on-the-background-cycles/8607/12); [issue #54638](https://projects.blender.org/blender/blender/issues/54638). A mirrored 4.1-branch GHOST commit shows a fallback to an EGL surfaceless Mesa headless context (third-party mirror, unverified) — [gitea mirror](https://demo.gitea.com/bartvdbraak/blender/commit/ca8a7c7054ce10040ac18594d880e78411605a7d). A render-farm blog says EEVEE Next fails on display-less cloud instances (vendor marketing, contradicts other reports) — [iRender](https://irendering.net/eevee-next-headless-dilemma-cloud-render-farm-guide/). Grease Pencil objects once broke command-line renders (2.8x/2.9x) — [#75952](https://projects.blender.org/blender/blender/issues/75952)
- **Godot Movie Maker:** `--write-movie <file>` records, `--fixed-fps` sets the rate, `--resolution` sets the size. A relative output path is relative to the project. Both flags work in exported builds. Ctrl+C does not finalize the file, so the scene should quit itself. Writers (AVI MJPEG, PNG sequence, custom `MovieWriter`) are pluggable — [Godot docs: Creating movies](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html); [announcement](https://godotengine.org/article/movie-maker-mode-arrives-in-godot-4). Movie Maker runs non-realtime, so every frame is rendered regardless of speed (deterministic) — [docs](https://docs.godotengine.org/en/stable/tutorials/animation/creating_movies.html). The docs do not say that `--headless` works with `--write-movie`, and it presumably needs a real rendering driver (same docs; unconfirmed).
- **Synfig:** the CLI renderer `synfig` is separate from Studio — [Synfig wiki](https://wiki.synfig.org/Doc:Synfig_Studio_vs_Synfig). Plugins are Python 3 scripts that edit the `.sif` XML — [Synfig plugin docs](https://synfig.readthedocs.io/en/latest/plugins.html); [forum](https://forums.synfig.org/t/getting-started-with-scripting-synfig/4071). A 2025 "new scripting capabilities" thread exists (contents not verified) — [forum](https://forums.synfig.org/t/new-scripting-capabilities/10928)
- **OpenToonz:** scripting is ToonzScript (.js) plus CLI tools tcomposer, tconverter, tfarm* — [ToonzScript docs](https://opentoonz.readthedocs.io/ja/latest/toonzscript.html); [Morevna CLI guide](https://morevnaproject.org/2016/11/27/use-opentoonz-cli). On Linux, tcomposer outside the GUI needed preloaded shared libraries and frame-by-frame loops — [Google Groups](https://groups.google.com/g/opentoonz_en/c/Gp0Hu5cQB3k)
- **Cavalry:** the free licence never expires but is for learning only: no H.264/H.265 export and no scene import/export — [Cavalry licensing docs](https://scenegroup.gitbook.io/cavalry/tech-info/licencing). Pro is around $16/mo billed annually (aggregator) — [Toolradar](https://toolradar.com/tools/cavalry/pricing). No Linux build appeared in any result.
- **Lottie on Linux:** rlottie-python (bundled wheel, renders to Pillow frames) — [libraries.io](https://libraries.io/pypi/rlottie-python). python-lottie can build Lottie in Python and export video via cairosvg/OpenCV — [PyPI lottie](https://pypi.org/project/lottie/0.6.6); [glaxnimate python-lottie README](https://lxr.kde.org/source/graphics/glaxnimate/data/lib/python-lottie/README.md). Skia-based lotio with video encoding (Docker, amd64) — [socket.dev lotio](https://socket.dev/npm/package/lotio). Puppeteer and headless-browser renderers also exist — [golottie](https://github.com/icyrogue/golottie); [lottie-node](https://github.com/friday/lottie-node)

### Inferences
- With a desktop session (the user has one on Fedora), `blender -b` EEVEE should use the real GPU. On a truly display-less box it would need EGL, or fall back to slow Xvfb. Test once early.
- AE + bodymovin is not a Linux path: authoring needs AE (Windows/Mac). Lottie also lacks blur, glow and most effects, so it cannot carry a Kurzgesagt look. Generating Lottie from python-lottie is possible but has a low ceiling.

### Gaps
- No official Blender 4.x/5.x statement on EGL headless EEVEE Next support was found.
- Godot `--headless` combined with `--write-movie` is unconfirmed.

## Data-driven crowds (~80 characters), rigs and assets

### Takeaway
Blender is strongest here. Python can create and keyframe 80 instanced rigs, or drive a Geometry Nodes point cloud from simulation data (CSV/NumPy), and Mixamo/CC0 rigs with walk cycles retarget onto them. Godot can also drive 80 Sprite2D/Skeleton2D or AnimatedSprite nodes from data easily in GDScript. Synfig and OpenToonz are poor fits for procedural crowds.

### Cited Findings
- Geometry Nodes now operate on Grease Pencil in 4.3, which allows procedural instancing of 2D drawn elements — [CG Channel](https://www.cgchannel.com/?p=161657)
- I found no sourced data on CC0 rig libraries in this pass.

### Inferences
- A practical approach is to bake per-agent positions and states from the simulation to JSON, then in bpy (or Godot) create one action per state (walk, lift, idle), use NLA strips or offsets per agent, and set keyframes per frame.

### Gaps
- No sources were gathered for CC0 character/rig packs (Quaternius, Kenney and Mixamo are known options but not verified here).

## Effects and render speed on an integrated GPU

### Takeaway
EEVEE has every listed effect (bloom/glow via compositor in 4.2+, soft shadows, DOF, motion blur, gradients, textures). Godot 2D has glow (WorldEnvironment), 2D lights and shadows, and shaders, but no built-in DOF or motion blur in 2D. Low-end Intel iGPUs have documented EEVEE Next problems.

### Cited Findings
- EEVEE Next was "not tuned for low-end GPUs such as UHD 620", and lamps other than Sun turned models dark there — [Blender issue #120273](https://projects.blender.org/blender/blender/issues/120273)
- EEVEE crashes on Linux Intel GPUs have been reported, and `--debug-gpu-force-workarounds` is suggested — [#116158](https://projects.blender.org/blender/blender/issues/116158); [Blender manual: Linux Intel troubleshooting](https://docs.blender.org/manual/en/4.4/troubleshooting/gpu/linux/intel.html); Fedora EEVEE report [#114825](https://projects.blender.org/blender/blender/issues/114825)
- EEVEE 4.2 release notes (rewrite, new shadows, motion blur, etc.) — [4.2 EEVEE notes](https://developer.blender.org/docs/release_notes/4.2/eevee)

### Inferences
- Order of magnitude (unsourced estimate): flat-shaded EEVEE at 720x1280 with low samples (8–16) should take about 0.3–2 s per frame on a modern iGPU, so roughly 10–70 min for 2100 frames. Godot Movie Maker should be near real time or faster. Benchmark before committing.

### Gaps
- No measured benchmarks of EEVEE or Godot render times on Intel/AMD iGPUs at this resolution were found. Memory use is also unmeasured.

## Licence, cost, Linux support, learning curve

### Takeaway
Blender (GPL), Godot (MIT), Synfig (GPL) and OpenToonz (BSD) are free and run on Linux. Cavalry (free tier limited; Pro is paid) and After Effects (subscription) are Windows/macOS only, so they drop out for a headless Fedora agent pipeline.

### Cited Findings
- Cavalry free tier limits — [Cavalry licensing](https://scenegroup.gitbook.io/cavalry/tech-info/licencing)
- OpenToonz/Toonz background — [Wikipedia: Toonz](https://en.wikipedia.org/wiki/Toonz)

### Inferences
- Ranking for this user: (1) Blender 4.3+/5.x EEVEE with flat/toon shading plus GPv3 lines, scripted in bpy. This has the highest ceiling and an AI-friendly, huge-corpus API, but you must check GPU headless rendering and iGPU stability. (2) Godot 4 for fast, deterministic 2D vector/sprite scenes with glow, if render time matters. (3) Synfig/OpenToonz are not recommended (weak scripting, fragile CLI). (4) Cavalry and AE are out (no Linux). Lottie is only for small UI-style elements.

### Gaps
- Licence names (GPL/MIT/BSD) are from general knowledge, not re-sourced this pass.
- Blender 5.x NPR or Grease Pencil changes after 4.3 were not researched; the 5.0 API change log exists — [Blender 5.0 API change log](https://docs.blender.org/api/5.0/change_log.html)
