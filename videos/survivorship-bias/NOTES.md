# Notes: survivorship-bias

## Research
- [env] ams.org and DTIC refuse automated fetches; the cna.org reprint PDF opens.
- [missing] Wallis 1980 (JASA) and Casselman 2016 never opened; nothing rests on them.

## Voice
- [missing] `cli.cmd_readthrough` gap is not reachable from `vid`; called in Python with 0.1 s. Scenes need hold = 0.1.
- [env] Gemini whole-script request: digits ("1943", "359") made `inserted_words` reject 4 good takes (4 requests). Fix: spell numbers in lexicon.yaml. A rejected take was reused by copying it to the new prompt's cache key.
- [plan] Kept take: library/cache/gemini/c578cdc53cf84171b5616c31.rejected (60.0 s raw). Others: 470dff5b6d699b1578fc4359 (61.9 s), 2a2626639511bbe448c769fa (58.1 s), c4cc214fea11a3d08d8e27b9 (66.5 s).

## Design
- [manimgx] MeshMobject has no `.vertices` attribute; keep geometry as (V, F) arrays and build the mobject last (world.py).
- [manimgx] MeshMobject(uvs=, texture=) with a material gives lit painted models; a hero still renders in about 4 s.
- [missing] No Blender and no licensed bomber mesh: the aircraft is procedural.
- [plan] A desk page rotated 6 deg made table rows read one line off; keep tables nearly level.
- [plan] A lit relief mesh as a cloud sea looked like foam and its shadow-map fit smeared the plane's lighting; replaced.
- [missing] No smooth human mesh: the speaker is lofted from profiles.
- [env] sky/clouds.py compiles sky/clouds.c with gcc (-fopenmp) into build/clouds.so; Linux only so far. A 1080x1920 backdrop takes a few seconds, 720x1280 1.3-2.1 s.
- [manimgx] An unlit textured card behind the subject shows its colours unchanged under AgX (only lit materials are tone mapped), so a pre-rendered sky drops straight in.
- [manimgx] EnvironmentLight accepts a hand-written flat RGBE .hdr, so the aircraft is lit by its own section's sky.
- [missing] The card is rebuilt once per still; scenes need it re-rendered per frame (heading and drift) before the motion preview.
- [manimgx] SpotLight intensity falls off from one unit away: a key 9 units off needs about 200-300.
- [plan] People as blended distance fields meshed by surface nets (figures.py) give smooth joint-free silhouettes; light baked into vertex colours. The speaker is one mesh: split it before animating the head.
- [missing] world.py still holds the replaced airfield, hangar and silhouette functions (flight_line, hangar_interior, host, crowd, microphone, ...); remove them in Build.

## Motion preview handover (2026-11-25)
- Stills code: board/lookdev.py (HeroS01, HeroS02 are the two poses the hook passes through). One still: `PYTHONPATH=<workspace> ~/.local/share/uv/tools/manimgx/bin/python -m kit.stills videos/survivorship-bias/board/lookdev.py HeroS01 end out.png` from the workspace root.
- world.backdrop renders one frame for one camera. Motion needs it redrawn per frame: follow camera pose and pin, sky heading from theta, drift along the flight, crossfade home > high at the start of B02.1.
- world.flight_lights is set once from theta; check the light while the camera orbits.
- Still-only effects in HeroS02 (spot, streak, sprite, spark, streak_texture) place things from the current camera; in motion they need per-frame placement.


## Motion preview (2026-11-25)
- board/motion.py: one non-dt updater on an empty mobject places everything from the scene time, so the stills are exact poses at 2.30 s and 7.67 s. Build can lift the Stage class into scenes/common.py.
- [manimgx] Rigid motion per frame is cheap: keep each leaf's `_geometry` and assign `rest.transformed(3x4)` (private API, 0.1.1). The whole 8 s draft renders in under a minute.
- [manimgx] Lights update per frame (SunLight.move_to, .intensity); a changing environment is done by swapping prebuilt EnvironmentLight objects.
- [manimgx] A `self.beat(id)` with no animations still renders every frame when a mobject has an updater.
- [plan] Drift 1.2 u/s emptied the cloud sea under the plane within 3 s; 0.6 reads as motion and keeps the sky full.
- [slow] Cloud frames are cached in build/motion_sky/ (keyed by sky, view, drift, size): only camera changes re-render them. MOTION_DRAFT=1 uses 270x480 clouds.
- [env] motion.py blocks gemini_voice._request, so a cache miss fails instead of spending a request.
- [plan] video-review round 8 leftovers, mostly the approved look (for Build): paint reads light khaki; no self-shadows on nacelles/fins; one hole shape, some on glass; plain engine fronts, props may strobe; cloud double image ~0.2 s in the sky crossfade; thin gold rings; right wingtip near the button rail in B02.1.

## Build

### s01_hook (2026-11-25)
- For s02_catch: `st = self.load_state("S01Hook")`, `clock = C.drive(self, C.Stage(self), st["t_end"], st["carry"])`, then beat B02.1 (its cues are already in Stage, up to the held frame). For B02.2, `clock.clear_updaters()` (or subclass Stage) and take over from `stage.at(...)`'s last state.
- Import `common` before anything that imports manimgx: it imports board/lookdev.py (which sets 1080x1920) and then sets the profile. It also keeps the gemini_voice._request block.
- Handover checked with a scratch scene, not with an s02: its first frame matches preview frame 179, and by frame 15 it is on the beat timeline.
- [manimgx] Frames sit on a k/fps grid and a clip runs past its last beat (S01: beats end 5.91 s, 179 frames = 5.967 s), so each later scene starts a little after its read-through time.
- [manimgx] `inspect -o` does not create the output folder: it renders everything, then fails with FileNotFoundError.
- [missing] kit.build's cache hash leaves out board/lookdev.py, world.py and sky/: after editing them use `vid render <slug> draft --force`.
- [slow] First draft of S01 took 266 s (cloud sea per frame); 11 s once cached. build/motion_sky is about 490 MB; the preview's 720x1280 frames should serve the final render of 0-5.91 s.
- [plan] Still open from Design: world.py keeps the replaced airfield, hangar and silhouette functions (not touched here).

### s02_catch (2026-11-25)
- For s03_example: S02's last frame is the S03 still's camera (F.PHI, F.THETA, F.ZOOM, F.FD, target F.TARGET, pinned at screen centre) at video time 10.15 (state: t_end, carry 0.06). `s02_catch.fleet()` gives (static set, rows of (planes, marks)); the hero is separate, at `HOME` (place (0,0)), yawed F.YAW, wheels down, holed, props turning. B03.3's cyan paint is `F.empty_bays(places)[0]` and `[2]`. kit.build does not hash s02_catch.py for later scenes: move shared parts to common.py or render with --force.
- [manimgx] A pinned (fixed-in-frame) full-screen ImageMobject over a 3D scene let the 3D show through it; a textured 3D card facing the camera draws correctly.
- [plan] Cut-out clouds from sky/clouds.c: render one view over a black sea and one over a white sea; the difference gives alpha. Crisp billows need a high viewpoint (z 5.5-8) and little zoom; views at z about 3, or zoomed past 1.5, look soft.
- [plan] The cast shadow (every triangle of the airframe drawn into a mask, `CastShadow`) grounds a moving aircraft on a 700-unit set where the fitted shadow map can't.
- [plan] video-review gave different transition advice on each round (cloud dissolve, then "stay above the sea", then "break out under the base at altitude"): agree the transition with the user before another rework.
- [plan] `world.fbm` does not tile; wrapping its sheets leaves seams.
- [missing] s02 uses airfield.py's private `_quads` and world.py: after editing airfield.py, world.py or sky/, `vid render ... --force`.
- [plan] Hero holes: scenes use `lookdev.hook_holes()` (body cluster, user 2026-11-25). S06 and the loop should use it too (HeroS06 still has `some_holes`); S04's counting shots keep Wald's spread. board/motion.py still has the old set.
- [slow] S02 draft renders in about 25-40 s with cached skies (about 70 s for the first inspect); the final profile still needs its field skies, and renders its cloud banks at each start.

### s03_example (2026-11-25)
- For s04_gap: S03 ends at video time 19.73 (state t_end, carry) on the airfield camera (F.PHI, F.THETA, F.ZOOM, F.FD) with the eye PUSH = 2 u further along +y and still creeping at about 0.47 u/s; field: static set, `Example.back` rows at rest, `Example.bay` painted, hero at S2.HOME, yaw F.YAW. s03 imports s02_catch: after editing it (or airfield.py, lookdev.py, world.py) render with --force.
- [manimgx] A subclass of common.Stage shares its attribute names: `word`, `edge`, `hero_pose` are taken (each collision fails at run time).
- [manimgx] Pitching a one-row merged mesh about an x axis through the row's y tips every aircraft in it: no per-plane rigs needed.
- [manimgx] Light colour is `light.light_color`; `intensity` can be set per frame.
- [manimgx] `inspect -t` with 7 times writes a second sheet, <name>-2.png.
- [plan] Something sliding under a moving camera: steer its edge by a screen position (ray to its height), not world y, or it crosses the visible area in a frame or two; whatever rides on it must use the same offset, with no jump at either end.
- [plan] An aircraft hanging at 20 u casts its shadow into frames where it is no longer seen; fade shadows out with height.
- [slow] S03 draft renders in 20 s with cached skies, about 60-85 s after camera changes.

### Longer pause before "Wrong" (2026-11-26)
- common.T_HIT is the word's start; T_REF (7.67) keeps the props, bob and high sky as approved, so moving the strike leaves S01 identical. After any B02.1 voice change: readthrough, T_HIT, s02_catch.B22.
- s02_catch's B02.2 and s03 timings are relative to their scene starts; the times in the older notes above (8.13, 10.15) are 0.29 s earlier than now.
- A scripted pause over 0.8 s is trimmed back to 0.8 s by kit/gemini_voice.py (GEMINI_CHAIN.max_gap).
- board/motion.py (the Gate C preview) still has the short pause.
- 2026-11-26 airfield rework: S03's last frame is pixel-identical to the earlier one, so the S04 handover above stands. `Flight.place` now takes one value or one per aircraft (lift, away, pitch, side) and returns what to draw; this replaces the one-row pitch note.
- [manimgx] Setting `mesh.points` each frame on merged meshes moves every aircraft on its own (400 of them) at little cost: the S03 draft still renders in about 30-50 s.
- [plan] From the 13 u camera, aircraft below 13 u never rise above the horizon: to set a take-off against the sky, climb past eye level and tip the camera a few degrees; mind the counts in TOP.
- [plan] To compare an old scene version's frame losslessly, copy it into a temporary folder under the video's build/ (it needs project.toml above it) and use `inspect -t end`; encoded drafts differ by noise even when frames match.

### s04_gap (2026-11-26)
- For s05_lost: S04 ends at video time 32.02 (state t_end, carry; clip 12.29 s) on `Gap.hangar_camera` past B4: phi 69, theta -90, zoom 1.08, fd 24, pin (0,-0.9,0.2)+OFF at spot(-0.16,-0.75). Set: hangar round `s04_gap.OFF` (the hero's parking place), hero at OFF with yaw 0 (it parked at YAW0 = 152 on the apron), rack at `RACK` with 39 rounds and 15 ringed empty places (`SLOTS[39:]`), 163 holes (engines clean), halo rings round both cowls, hangar lights at 0.6 plus a lamp over each engine; HUD "expected 54 / 27% of 202 / seen 39 / example numbers" (note at y 622). Everything is stable after s = 12.29, so S05 can subclass `Gap(scene, S03 t_end, S02 t_end)` and call `at(t)` past the end, with a later `t4`-relative clock of its own.
- For s05_lost, going back to the field: S04 lowers the apron (`gap_ground`, -0.04), fades the empty boxes of rows 0-1 and sinks their chocks. `Gap.field(s3, turn)` resets the boxes and chocks; move `gap_ground` back to 0. S05 B05.1 pulls out of the hangar: that is a transition, agree it with the user before building it.
- The scene imports s03_example (and through it s02_catch): after editing those, airfield.py, hangar.py, lookdev.py or world.py render with --force. s04 indexes `hangar.room()`'s 138 parts by position (asserted).
- [manimgx] A scene subclass of s03_example.Example must also avoid `holes`, `sparks`, `rounds`, `sheets`, `words` (taken by the parents); s04 prefixes its own with `gap_`.
- [manimgx] A spot light that is meant to be shaded (the door light behind the pendant lamps) blows the floor out as a white haze when it comes on before its occluders are in place.
- [manimgx] Eight lights at most: crossfading from the field's suns to the hangar's lamps needs one sun dropped for the overlap.
- [manimgx] `Mobject.set_fill(opacity=)` works per frame on vertex-coloured meshes; an unlit mesh still casts shadows on lit ones, even when nearly transparent (floating marks leave dark dots).
- [manimgx] `inspect` of a scene rewrites its build/state JSON (same values here).
- [plan] Geometry rising from under an opaque floor needs the floor reaching past it, and the old ground a few cm lower, so nothing z-fights or floats.
- [plan] video-review S04: FAIL both rounds (build/review/s04_1.md, s04_2.md). Open after round 2: test hits as stickers, white tally cylinders, counter appearing at about 104, no engine tally, props arriving fast and no side wall, smeared wall edge, gold specks, fiery impact glows. "27% of 202" is 54.5 by hand (the exact 35/130 gives 54.4).
- [slow] S04 draft renders in about 30 s (S01-S03 cached).

### s05_lost (2026-11-26)
- For s06_armour: S05 ends at video time 42.49 (state t_end, carry; clip 10.53 s) over the storm on `s05_lost.storm_camera(s)` past PULL: phi 56, theta -70 + 0.8 deg/s from s = 8.90, zoom 0.46, fd 22, pin STORM_PIN; sky `Lost.storm_sky`, lights `Lost.storm_lights`. Nineteen aircraft (the three `five[0..2]` at GRID places KEPT, the rest `twenty`) and one falling (`falling()` runs on and leaves the frame; its fire light is fires[0]); HUD "1 in 20 / one fuselage hit · example estimate". Everything is a function of s, so S06 can subclass `Lost(scene, S04 t_end, S03 t_end, S02 t_end)` and call `at(t)` past s = 10.47. B06.1's whip round into a clear sky is a transition: agree it with the user before building it.
- s05_lost imports s04_gap (and through it s03, s02): after editing those, or airfield.py, hangar.py, lookdev.py or world.py, render with --force. It takes the doorway's painted view out of s04's first riser group by position (asserted).
- [manimgx] The one shadow map cannot hold a spread formation: smoke billboards (unlit) black out whole neighbouring aircraft. S05 turns the key sun's shadows off over the storm (`self.key.shadows = False`).
- [manimgx] A ghost reads as an aircraft only with per-face colour from its normal (`ghost_mesh`); a flat translucent unlit fill is a cut-out.
- [manimgx] A camera that flies through a doorway: take the painted view card away before starting, and the spot light it shaded (the door lamp) with it, or the floor blows out.
- [plan] A sky card that tracks the camera cannot be flown through: a cloud transition built from full-frame pictures reads as compositing (video-review, two rounds). It needs several cloud layers at different depths in the 3D scene.
- [plan] video-review S05: FAIL in rounds 1-3, PASS (narrow) in round 4 (build/review/s05_1.md to s05_4.md). Small flaws left are listed in s05_4.md; apron dim and soft far ghosts from round 2 also unchanged. Check the clip's last frame when judging where a fall ends.
- Aircraft that join a formation while the camera is still close must be pushed farther off (by the zoom ratio), not spread wider: spread targets sit off-frame and the arrival reads as a pop. A flash meant to read on a far aircraft needs a solid white middle and a lumpy outline; a radial glow reads as a ball, even rays as a sticker star.
- The climb (Lost.cloud_now): puff sprites cut from S2.Cloud's sheets, projected from 3D places as we climb, composited with PIL into one card behind the aircraft (depth 70) and one in front (depth 3), with a streaming noise haze. Soften every sprite's border or its rectangle shows against a dark sky. S05 now renders in about 65-90 s.
- [slow] S05 draft renders in about 70 s (S01-S04 cached).

### s06_armour (2026-11-26)
- For s07_feed: S06 ends at video time 46.45 (state t_end, carry; clip 4.0 s), on `Armour.camera6` backing off from the near engine: phi about 66, theta about 69, zoom 2.48, focal 10.4 (build/state/S06Armour.json). The aircraft is the twenty's slot 19 at `s05_lost.SCALE` (0.52) in S05's world place (`Armour.survivor`), not at scale 1 at the origin: shots.yaml B07.1's z 1.14 is for the full-size still, so move the camera to the aircraft. Sky `Armour.clearing_sky` (clear weather, still drifting), lights `Armour.clearing_light`, armour seated. S07 can subclass `Armour(scene, S05 t_end, S04 t_end, S03 t_end, S02 t_end)` and call `at(t)` past s = 4. B07.1's clock-and-studio change is a transition: agree it with the user before building it.
- s06_armour imports s05_lost (and through it s04, s03, s02): after editing those, render with --force.
- A turn from behind to in front in one move: place the others in the screen space of the old camera and slide them out, or the orbit drives the lens through them.
- A sky can run from one section's to another's without a crossfade: interpolate the `Sky` fields and colours per frame, and scale the camera's position with `shape` so the billows do not boil.
- Reflected light from one sky to another: mixed Radiance panoramas in steps (`Armour.build_light`). Suns swinging past the front need dimming mid-turn or the wings glare white.
- A soft radial glow is invisible against white cloud: a flash there needs a solid white core with thin spikes. Warm glows round a part read as fire.
- video-review S06: FAIL in rounds 1-3, PASS (narrow) in round 4 (build/review/s06_1.md to s06_4.md). Small flaws left are listed in s06_4.md.
- `W.sleeve` closes its ends with a fan from the middle, so a plate off the skin looks like a can: cap the thickness only (`Armour.wear`).
- Hot torn metal: a thin gold ring on the petals' roots fading into the hole and out onto the paint (`Armour.hot_rim`). Lit petals filled yellow read as flowers; flat bands read as stickers.
- A plate waiting or creeping just above its seat reads as hovering (three failed rounds). It passed once each piece was either far off the aircraft or diving onto it in under 0.2 s. A ring slid on from ahead would also cut the propeller.
- [slow] S06 draft renders in about 60-95 s (S01-S05 cached).

### s07_feed (2026-11-26)
- [slow] Frame-check scripts too: holding whole clips as float arrays reached 9 GB and was OOM-killed the same day. Stream frames one at a time and cap them (`MemoryMax=2G`).
- [slow] Memory: a first test reached 9 GB and the OOM killer took the desktop app with it. Run inspect and `vid render` under `systemd-run --user --scope -q -p MemoryMax=9G -p MemorySwapMax=4G --` (S05 alone needs more than 8 GB).
- [manimgx] Per-frame vertex or colour arrays on big meshes pile up in memory: move with a transform, make each bent shape and shade once and reuse it (`Figure` in s07_feed.py).
- [slow] S07 skips S02-S06's unseen sets (`Feed.build_example` etc. stubbed; S03's 400 aircraft take 3.4 GB). It now peaks near 5 GB and renders in 45-135 s.
- A swap hidden behind a prop needs 100 % cover on the frame before and the frame after (rasterise the mesh and count), and the same light on it in both sets (two lamps placed by the prop, the sets' own lights faded off).
- A lens a hand's breadth from the aircraft shows the planar paint's chips and square panels: `add_belly` gives the underside its own clean paint, `soft_paint` the top for the close pass. `Craft.show` returns `craft.mob`, so new meshes go there, not in `craft.body.mob`.
- A move cut off while speeding up cannot be stopped smoothly by the next scene alone (round 1-3 seam): make it one curve over both scenes, already slowing at the cut (`S06.OFF`/`REST`; S07 reads the same `LOOK_AT`). Keep the resting framing so the next scene's composition holds, and check the new path for one-frame sun mirrors on flat glass (compute the angle between each facet's normal and the half vector; under 0.5 deg blooms).
- `vid render` does not notice edits to an imported earlier scene: drop that scene's entry from build/draft/manifest.json (or --force, about 11 min).
- video-review S07: FAIL in rounds 1 and 2, PASS (narrow) in round 3 (build/review/s07_1.md to s07_3.md). Rounds 4-5 (the S06>S07 cut eased, a glass flash removed) PASS, narrow (s07_4.md, s07_5.md). Small flaws left: near clouds slip sideways and soften at the S06>S07 cut; warm-lit crowd looks flat; head drops invisible; flat blades and pale engine front f293-296; flat cyan ghosts. No captions in drafts is expected (captions style glass).
- A dark crowd on a dark wall does not read on a phone: warm fill, a gold edge (a slightly swollen copy drawn just behind, `behind`), hard on/off steps and a lit wall behind did.
- An overlay mesh that is posed only above a threshold must be shown on the same rounded value, or it flashes for one frame at its rest pose and full colour.
- A loop's last frames need the first frame's camera run backward at its opening speed (`C.CAM` extended to t = -1).

## Finish
- [missing] Sound is made by sound/make_beat.py <profile> (output in sound/preview/), not by `vid mix`; project.toml has no [mix], so `vid deliver` would not pick it up. Wire it in (opt-in) before the final delivery.
- [missing] Wired 2026-11-26: `vid render final`, then `sound/make_beat.py final` (writes build/final/mixed.mp4 and build/mix/*_final), then `vid deliver`. Never `vid mix` here.
- [slow] Final render about 32 min under MemoryMax=9G; S05 700 s, with the cgroup's 4G swap full and the machine near its limit.
- [missing] `vid qa` loop check (mean < 6) fails a seam that is mid-motion; compare with neighbouring frame steps. `kit.deliver.metadata` always prints the CC BY credit line.
