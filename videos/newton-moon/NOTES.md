# Notes: newton-moon

## Research
- [missing] feynmanlectures.caltech.edu blocks automated fetches; the fact-check subagent had to read it in the browser pane.


## Script
- [plan] readthrough wpm counts written words, so number-heavy beats (B04.3 '60 × 60, 3,600') look slow (117 wpm) while actually spoken at normal speed.
- [slow] short questions race even at rate -14 (B03.1 237 wpm); a /0.4 pause before the question fixed it better than more rate.

## Voice
- [missing] edge-tts judged "not expressive" by the user; new backend kit\gemini_voice.py (GeminiVoice, `[voice] backend = "gemini"`) + `vid voice <slug>`.
- [env] Gemini free tier: 10 TTS requests/day per model (gemini-3.8-flash-tts), reset at midnight Pacific. Hence `vid voice` voices one whole section per request and cuts it into beats.
- [env] gemini-3.8-flash-tts reads loose direction aloud and rejects systemInstruction ("Developer instruction is not enabled"); the AUDIO PROFILE / DIRECTOR'S NOTES / TRANSCRIPT layout works. Per-line hints inside the notes ('"…": slowly') still get spoken, so DIR rate/pitch are unused by the Gemini backend (pauses still enforced).
- [env] Gemini returns no word timings: Vosk (offline, library\models\vosk-model-small-en-us-0.15) aligns them; matched 86–100% on test beats.
- [env] PyTorch 2.15 won't load here: system VC++ runtime is 14.28 (2021), shm.dll/torch_cpu.dll fail (WinError 126). Chatterbox dropped for that and by the user.


## Design
- [manimgx] 2D boards: kit captions are added before the board mobs, so boards drew over the burned-in caption in the animatic; animatic.board() now re-adds self._caption last.
- [manimgx] Star quads on a dome close to a long-focal camera (focal 200) render as big grey squares; the S04 diagram half uses no star dome.
- [missing] No font for lettering beyond Windows defaults (Nunito/Noto not installed for Text); used Bahnschrift.
- [plan] Animatic voice: project.toml now says gemini, so animatic.py has VOICE=edge (default) to use the cached Edge read-through.

- [manimgx] A double-sided disc sharing one vertex set (fan + reversed fan) gets zero vertex normals -> NaN shading -> a frame-filling white bloom. Build both sides from separate vertices (cannon wheels now short cylinders).
- [manimgx] SunLight with shadows inside a star/sky dome: the dome shadows the whole scene (space looked dim). Space key now shadows=False; exposure 1.6 -> 1.25.
- [slow] Debugging the bloom took ~20 min: PowerShell .Replace() edits fail silently when the old text doesn't match; check with Select-String after each.


## Voice + animatic
- [plan] Session-only cron (CronCreate) to voice after the Gemini reset died when the session restarted; voicing ran by hand at 15:07.
- [manimgx] PS 5 Get-Content shows UTF-8 files as mojibake without -Encoding utf8 (files were fine).
- [plan] Gemini ignores DIR rate: short lines between holds can race (B03.4 295 wpm); only fix is a re-voice of the whole section (1 request).


## Build (scenes)
- [plan] Gate C approved stills on look/composition, not model quality; the user rejected the procedural world.py models only at the S01 draft. Gate C should show final-res close-ups of every hero prop.
- [manimgx] Camera eye = look-at + focal_distance · view dir: tilting phi above 90° with a low pin put the camera under the ground (black frame). Zoom is a lens, not a dolly.
- [manimgx] Interpolating pin-mode keys between a near point (apple) and a far one (Moon, 150 m) flies the camera; common.EyeCam lerps the eye, slerps the aim and Newton-solves phi/theta.
- [missing] kit.build hashes the scene file + common.py only, not world.py or other helpers: use `--force` after editing them.
- [missing] `manimgx inspect -o build\inspect\x.png` fails with FileNotFoundError if build\inspect doesn't exist; `-t` times are scene-relative.
- [manimgx] ImageMobject: set height only (width + height distorts).
- [manimgx] Textured MeshMobjects ARE lit when built with shade_in_3d=True (the earlier "textured mesh is unlit" was only the default). Photo-style numpy textures + lit PBR work: board\assetbench.py.
- [manimgx] three.material("matte") keeps reflectance 0.5: at grazing angles ground/bark wash out grey-beige (Fresnel of the env light). Use reflectance 0–0.05 for soil/bark.
- [manimgx] Instanced geometry is cheap: 45k grass blades (225k tris) + 360×240 bark lathe + leaves = 1080×1920 still in ~8 s on the iGPU.
- [manimgx] Textures CLAMP (no repeat): UVs > 1 smear the edge pixel. Tile by giving each tile its own vertices with UV 0..1 in one mesh (props.ground, tube blocks).
- [manimgx] A SunLight's shadow map takes in every mesh (lit or not): a sky dome or a Moon in the light's direction shadows the whole scene, and far meshes blur the map. Key = SpotLight ~60 m out toward the Moon (intensity × d²): crisp shadows, dome and Moon outside its frustum. Orchard Moon = unlit NASA-textured globe.
- [manimgx] EnvironmentLight takes only a Radiance .hdr: props.write_hdr turns the sky JPG into one (flat RGBE).
- [manimgx] Portrait frame is 8 wide x 14.2 tall units at zoom 1 (not 14.2 x 8): visible height at the look point = 14.2/zoom. aim()/pin screen coords are x in +-4, y in +-7.1.
- [manimgx] Bloom fireflies (a white blob with a halo) came from far leaves whose front/back skins sit 0.8 mm apart: they z-fight at 30 m and SSAO turns it into inf. Far leaves are one skin (the engine draws back faces anyway). Found by bisecting leaves in board\heroes.py FireflyHunt (~10 s per test vs 45 s full scene).
- [manimgx] A metallic "gold" material reflects black space/night and reads brown: use a satin with a gold albedo.
- [manimgx] Dome stars blur at telephoto (texels magnified): blurred star-free dome + an alpha star card (props.star_card) behind the subject.
- [slow] Hero-still loop ~40 s per orchard still (220k grass blades, ~40 trees, house); generated textures are disk-cached in build\props.
- [plan] Gemini guard: common.py replaces GeminiVoice._pcm with a raise, so a changed VO word fails instead of spending a daily request.

- [manimgx] 3D meshes draw OVER pinned (fixed-in-frame) ImageMobjects: a 2D panel over a 3D scene does not hide the 3D behind it. S04 hides the space set (set_opacity 0) while its orchard panel covers the frame.
- [manimgx] Prop.alpha() only works on vertex-coloured meshes (paint.fill); textured meshes (props apples, portrait, clouds) fade with mob.set_opacity (common.fade).
- [manimgx] AppleTree leaves_per_spur > ~12 left half the hero canopy bare (leaf mesh cut short); use bigger leaf_L for a fuller canopy instead.
- [plan] A side fork edited board\heroes.py while this session also worked on it (Gate C round 4 -> 5): two sessions on one file. Hand-overs should say which files a fork may touch.
- [plan] A dotted line seen end-on (camera on the line) collapses into overlapping blobs; long lines toward the camera need dot size/spacing growing with distance (common.far_line_dots) and must fade when the camera reaches them.
- [slow] S04's left panel = 56 pre-rendered 1080x1920 frames (kit.stills, ~3 min); re-run `python -m kit.stills videos/newton-moon/board/heroes.py S04LeftAnim <t0..t55 step 1/30> videos/newton-moon/build/s04_panel` after changing the orchard.

- [env] 2026-11-23 Gemini re-voice of B01.1+B02.1: the first take was rejected by `inserted_words` although it was correct ('three hundred AND sixty' for '360' counts as an added word), so `_pcm` spent a second request. Numerals in VO cost an extra request; spell numbers in the script/lexicon the way the model says them.
- [plan] 2026-11-23 `vid render` hash ignores the voice cache: after a re-voice, render with --force.
- [env] 2026-11-23 Every Gemini batch ends with a ~0.17 s loud noise burst (about -5 dB with exact-zero holes) after the last line, so the LAST beat of each section carries it in the raw take (B01.2, B02.1-new, B02.3, B03.12, B04.7, B05.1). The cleanup usually trims it after the last word, but when Vosk stretches the last word over it (B05.1 'lands', 7.49 s) it plays: the user heard a 'zitter' at the end of the VO. Fixed by trimming the raw beat npz at the quiet gap before the burst (originals kept as .npz.bak in library\cache\gemini\beats) and moving the processed scenes\voice caches aside. kit\gemini_voice.voice_batch should trim it itself.
- [manimgx] 2026-11-23 Another far-leaf bloom firefly (green) in S02's gag shot from the first-row far tree at ~(7, 12); found by projecting every mesh's vertices through EyeCam at the speck pixel, fixed by re-seeding that tree (common.Orchard, seed+1).

- [kit] 2026-11-23 kit.mix takes ONE `[mix] sfx_cues` TOML; a second cue layer (story SFX) has to be merged by the video's own script (make_beat.py writes sound/sfx_cues.toml). An opt-in list of cue files in kit.mix would be cleaner.
- [kit] 2026-11-23 The stitched AUDIO stream is 117.74 s, the VIDEO 117.63 s: the beat stem is built to the video length (circular), and mixed.mp4 is cut with -shortest. The loop duck wraps on the audio length (0.11 s off): harmless here, but loop stems must always use the video length.
- [env] 2026-11-23 Mixkit category pages are scriptable (`mixkit.co/free-sound-effects/<tag>/`; id, title and duration parse from the item grid). Mixkit has NO real cannon (its "cannon" tag is a laser); OpenGameArt "Cannon fire" (Thimras, CC0) is one. Commons cannon audio is mostly CC BY-SA, except a public-domain US Military Academy salute + reveille.
- [plan] 2026-11-23 Cannonball landing times are not logged by s03_throw.py; they were recomputed from props.throw_path (flight = (len(path) - 1) x 7.5 / 1400 s: ~0.95 s and ~1.26 s). The scene could log its event times (flashes, landings, crash) to build\beats for sound to read.
- [qa] 2026-11-23 vid qa: all audio checks PASS; video FAILs are pre-existing (black frames at 65.43, 77.23 and 83.43; last frame != first frame, mean diff 7.05) and the draft is VFR (29.24 fps average). Whisper round trip crashed (exit 3221225477).
- [manimgx] 2026-11-23 Bloom fireflies in the far tree rows were caused by SSAO itself, not only by double-skinned leaves: lossless stills showed 713/389 green px at ambient_occlusion 0.8, 775/283 at 0.4, 0-3 at 0. The orchard now renders with SSAO off (hero frame changes by 0.6/255). Find them with a full-clip green-pixel scan (G - max(R,B) > 40), not spot stills: they last 1-2 frames.
- [manimgx] 2026-11-23 Loop seam: props.grass draws its per-blade randoms AFTER the keep mask, so any change to the near-camera cut reshuffles every blade. All scenes must build the grass with identical arguments for S05's end to match S01's frame 0.
- [kit] 2026-11-23 vid qa 'no black frames' flags dark space shots (black sky, small Earth, mean ~5/255) as black: a false positive for night/space videos.

- [manimgx] Final renders (1080 and 720) crashed in S01 B01.2: 'Buffer with nv12 readback label has been destroyed' (film.py:497). Cause: Live rebuilt and dropped dotted meshes almost every frame; freed GPU meshes raced the frame readback (draft's ultrafast encoder hid it). Fix: Live keeps every built mesh by key and reuses it. Final 720p30 then rendered clean in ~18 min.

## Linux session 2026-11-25
- [env] Draft 4 was rendered on Fedora with .venv-gx (Python 3.14 from dnf, ManimGX 0.1.1), AMD Radeon 660M via Vulkan: S04 35 s, S05 3 min at 720×1280, no GPU crashes. Another session installed ManimGX as a uv tool the same day (CLAUDE.md), which makes .venv-gx redundant. `vid render` would re-render every scene (hash covers script.md), so only S04 and S05 were rendered directly and re-stitched; S01–S03 are the Windows renders. Bahnschrift is in ~/.local/share/fonts/.
- [kit] kit/deliver.py cover() called .venv\Scripts\python.exe; now sys.executable.
- [kit] kit.stills (the cover) rewrites build/beats/S01Hook.json and build/state/S01Hook.json (same content here).
