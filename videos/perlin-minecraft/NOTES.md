# Pipeline friction: perlin-minecraft

Tags: [plan] [missing] [slow] [env] [manimgx]

## Research
- [plan] A fact-check subagent stated a derived fact wrong (PV valleys at |W|=1). checks.py caught it because the formula was recomputed, not copied. Keep recomputing derived claims from agent reports, not only the headline numbers.
- [env] notch.tumblr.com, archive.org and minecraft.net were blocked or timed out for WebFetch; Notch's post was read through a verbatim forum quote. YouTube gives title/author only (no date, no transcript).
- [missing] `vid new` still doesn't exist: the folder, project.toml and decisions.md were made by hand.
- [plan] Script: a 3-word beat ("Add it on.") reads 262–312 wpm whatever the rate (rate -18 only took it 0.58 → 0.69 s). Fold very short lines into the neighbouring beat as a final phrase instead of giving them their own beat.
- [plan] Edge at rate +0 rushed two short-sentence pairs (B05.1 236, B06.1 223 wpm); -10 per phrase brought them to ~200. Lists with colons ("Erosion: how flat.") come out slow (102 wpm): colons act as long pauses.
- [plan] Topic is time-sensitive (Minecraft 26.3 renamed the worldgen data fields in Sep 2026). Research should note the game version a claim holds for.

## Stage 3: storyboard + look-dev
- [manimgx] `ImageMobject` has no `set_height`; use `im.scale(h / im.height)`. Numpy images (maps, density slices) are crisp when upscaled with `np.repeat` first.
- [manimgx] `inspect` exits 1 whenever it lists layout problems, even if the only ones are small board-tag annotations; background runs then report "failed". Read the problem list, not the exit code.
- [plan] shots.yaml as flow maps breaks on prose with ": " or a quoted word followed by text; `motion`/`camera` are now folded scalars (`>-`). A template with that shape would save a round.
- [plan] Gradient noise is 0 on lattice points, so a hero peak can't sit on a lattice column: the hero window had to be offset half a cell. Automatic window/slice searches (`world._hero`, `world.slice_search`) found good seeds in seconds; worth a kit helper for "find a nice noise window".
- [plan] Overhangs: at true world height (Y -64…320 in 32 cells of 12 blocks) the slice only shows 1-cell lips. Build needs finer cells and a camera push-in on the ground band for B06.5.
- [manimgx] Animatic: `Indicate` over a board needs `m.Group`, not `m.VGroup`, when the board holds ImageMobjects (maps, density slices). Draft render of 156.8 s took 65 s from the voice cache (no TTS requests).
- [plan] A one-line change at Gate D (B06.1) went 202 → 212 wpm with one more word; slowing the punch phrase from -14 to -22 brought it to 196. `vid readthrough` only re-voiced the changed beat (seconds), then shots.yaml `t` values were refreshed from readthrough.json by a small script: worth folding into `vid readthrough`.
- [missing] No `kit` helper for voxel/heightfield meshes; `world.voxel_mesh` builds unwelded quads with vertex colours (≈ 20 k quads, renders fine in the look-dev still).

## Stage 5: Build (scenes)
- [plan] A world-model bug survived Gates C and D: columns sampled at whole blocks made octave 4 exactly 0 everywhere (its lattice is 1 block). Boards never showed it because B04.4's change is small. Worth a check in world.py-style models: "does every octave change something at the sample points?"
- [missing] kit.short's `beat` has one animation per [span]; shots.yaml routinely has 2–4 moves per beat. Added `common.beat(..., at=[(word, anim)])` (word cues from the speech's word times). Belongs in kit.short.
- [manimgx] `.animate` targets are evaluated when the animation's window opens (lazy), and AnimationGroup parts `begin` when their window opens, so several Succession(Wait, anim) cues on the same tracker work. A `Lerp(UpdateFromAlphaFunc)` over ValueTrackers (+ log-space zoom, + per-tracker stagger) was the workhorse; worth moving into kit.
- [manimgx] `.animate` on a mobject not yet in the scene doesn't add it (the cut plane never showed): use FadeIn(shift=…). `AddTextLetterByLetter` adds its text at the beat's frame 0 (like Indicate): use Write.
- [manimgx] Animations suspend their own mobject's updaters, so redraw-on-change holders are driven by trackers that the animations move, never by animating the holder.
- [manimgx] An ImageMobject rotated into the plane y = 0 renders fine in 3D; texture swaps (`paint.but(texture=…)`, read-only uint8) per frame are fast at 720 × 960.
- [manimgx] Fixed-in-frame mobjects use the same screen coordinates in every scene, so pinned 2D (S02 columns, S04 strips) and the world-plane drawings line up exactly at SIDE zoom 1 (screen = pin + zoom·world offset for points in the pin's view plane).
- [plan] Camera pin as five trackers (world px,py,pz → screen sx,sy) saved in each scene's state made all seams exact; generalises kit.three.pin_to_screen (fixed screen point) and belongs in kit.three.
- [missing] kit.build's hash doesn't include world.py (or any video-level module besides common.py/look.py): a world.py change won't re-render cached scenes. Used `--force`.
- [manimgx] An ImageMobject has no alpha fade here: "faded" to the background colour it is still an opaque quad, and the S06 slice in y = 0 hid every terrain row behind the cut in S07 (the field looked half as deep; loop seam 6.5/255). FadeOut (remove) it once faded. `Write` also showed text at the beat's frame 0 in S07: start text at opacity 0 and tween it.
- [plan] Loop seam: kit holds a caption 0.6 s past the last word, so a last beat with hold=0 ends on a caption that frame 0 doesn't have. The sting's last animation runs 0.65 s past the speech.
- [plan] Draft render of all 7 scenes: 131 s wall (s06 34 s); seams all < 3/255 (loop 0.64). Stitched 161.0 s.
- [slow] Voxel meshes rebuild in Python on every integer height change (≈ 40 ms for 32 × 32, ≈ 150 ms for the 64 × 64 ring); fine for draft, adds minutes at 60 fps final.

## Stage 5b: 3D PBR rework (look-dev)
- [missing] kit.three had no voxel mesher: `blocks.voxels` (numpy, bevelled, face-culled, grouped by material) renders a 32×32 field in ~6 s per still at 1080×1920; candidate for kit.
- [manimgx] A MeshMobject with vertex colours and no material reads as emissive and blooms: good enough for glowing tubes (no emission channel in 0.1.1).
- [plan] S06 3D cutaway: 44×10×70 cells of 4-block "blocks" is fine for a still; framing still crowds the caption band in hero_s06 (fix in the rebuild).
- [plan] shots3d.yaml claims a few engine features 0.1.1 may not expose (shadow map size/cascades, a baked equirect sky env for EnvironmentLight picture, SpotLight hero light): verify each at build; YAML not parse-checked (no PyYAML in the venv).
- [manimgx] Far scenery behind a near-orthographic side view (S04, fd 30, zoom 1) looms huge; cull the far ring behind side views or keep it only where the camera looks low.

## Stage 5b
- [3d][s01] Sky dome/moon never visible in the hook at phi 61-64 (camera looks down); the hook still reads as a dark plain. Tilt needed if the horizon should show.
- [3d][s02] Row3D rebuilds a 32x1 voxel mesh per integer height change; its block jitter differs from Terrain's cut-row mesh, so the swap is hidden at the end of the swing.
- [engine][s01,s02] Create can't draw MeshMobject tubes: common.Skyline/partial_tube rebuild a partial tube from a tracker.

## Stage 5b (S03/S04 3D rebuild)
- [engine] Light intensity is a plain attribute: animate via a tracker + light updater (common.light_levels); exposure the same via cam.exposure.
- [engine] UpdateFromAlphaFunc callbacks get (mob, alpha): one-arg callbacks crash.
- [3d] theta -66 at zoom ~1 shows a far-mountain chunk as a big block in the upper left (S04 tower view): stay at theta <= -72 near the cut.
- [seam] S03 frame 0 (from S02Random.json) framed the row smaller than the old r3d_s02_end.png: check after S02's next refresh.

## Stage 5b (S05/S06 3D rebuild)
- [3d][s05] The moon (az 35, el 24, r 150) can only enter frame with a wide lens: moon screen offset = zoom*fd*tan(angle), so B05.2 lands phi 82, theta -130, zoom 0.42, fd 12 (k ~5); the plan's theta -58 -> -30 looks away from the moon.
- [3d][s06] Far-mountain ring (r 70-120) and ground disc (z -0.32) fight side views: fd 100 put the camera inside the ring (giant blocks in front); S06 uses fd <= 55. The opaque ground disc hid the slice below Y 63, so S06 removes scenery()[1] at B06.2 (S07 must re-add it).
- [perf][s06] Slice3D (72 x 4 x 96 cells, sharp cubes) meshes in ~20 ms; rebuilds only on 0.05-quantised tracker changes. Ground line = one small tube per edge segment.
- [tool] PowerShell Get-Content -Raw | Set-Content garbled UTF-8 again (s06); fixed via cp1252 round-trip in Python. common.py's own comments/MAP_HINTS are already mojibake from an earlier pass (S06 uses its own HINTS).

- [S07][loop] Loop match is by construction (S01 velocities computed from B01.1 timing); not pixel-diffed. Ground disc re-added at 1.15 s once the slice has sunk (no fade possible: unlit mesh).
- [plan] 3D rework draft: all 7 scenes rendered in 114 s wall (s06 29 s); seams 0.72-1.89/255, S06->S07 3.0, loop 0.93. Scenes were rebuilt by 4 sequential subagents (one GPU), sharing a brief in the session notes folder; worked well, each matched the previous state file.
- [env] upload.wikimedia.org returned 429 to Invoke-WebRequest; curl.exe with a descriptive User-Agent via commons.wikimedia.org/wiki/Special:FilePath/<name> worked.

- [tooling][encoding] PowerShell 5.1 `gc | Set-Content` on BOM-less UTF-8 .py double-encodes non-ASCII (hit s01_hook.py, repaired). Use the Edit tool or [IO.File] with UTF8.

- [stage5b][image] ImageMobject in a Group with VMobjects: an opaque-filled RoundedRectangle drew OVER the image even when listed first -> keep fills only behind text, not behind photos. Cards slide off-screen (no alpha fade) and were verified gone. Label 56 px names >~11 chars overflow beside a 330 px photo: wrap or use 46 px.

- [stage5b][inspect] the 'end' sample of inspect is drawn ~3 % lower than the true last frame (S02 10.4 s matches S03 t=0, the 'end' panel doesn't): compare seams on the last real frame, not 'end'.
- [missing] kit.mix now supports [mix] sfx_cues (TOML cue sheet: beat/word/offset/file/gain/rate) and writes audio_<profile>.m4a; [mix] procedural_sfx=false mutes kit.sfx and common's Sound.of cues via VID_PROCEDURAL_SFX. Cue sheets in post beat re-rendering scenes for every SFX tweak.
- [env] kenney.nl downloads are script-driven (curl gets no zip link); OpenGameArt mirrors several Kenney CC0 packs with direct zips.
- [missing] kit.mix music automation: [[seg]] music edits, [[auto]] gain keys (curve on the arriving key), [[lp]] time-varying low-pass (scipy lfilter per 10 ms block, ~0.1 s), [[stinger]], [[silence]] gates music+stingers+SFX. Spec files may carry a BOM: read TOML as utf-8-sig.
- [plan] Final render 1080x1920@60: 337 s wall for 162 s (s06 107 s); mix -14.0 LUFS / -1.5 dBTP; seams 0.33-1.61/255, loop 0.41.

### QA layout fixes (2026-11-21)
- [layout][3d] Safe-zone fixes by camera/pin only: S03 CELL (zoom 2.4->2.0, sy -0.5->0.9), title+badge pad; S04 strips dropped 60 px (Strips/strip_y `drop`), B04.6 push-in zoom 1.6->1.25 + pin left/up, TOWER sx/sy (S05 copy kept in sync); S05 REVEAL sx -0.6; S06 BAND3D pin left/up, TILES zoom 1.1->1.0, dials at TILE_R+1.75, hints 25 px, Dial(label_dx).
- [friction] inspect prints "layout: not checked (a 3D scene)": zone checks for 3D need manual px reading off the PNG.
- [missing] kit.deliver.cover draws the title at a fixed size, 40 px left of centre: '4 layers of noise' (17 chars) ran off the left edge; titles need ≤ ~10 characters or an auto-fit. Used 'Noise × 4'.
