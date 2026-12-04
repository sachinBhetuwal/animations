# Review c8: hook motion preview (B01.1-B02.1), Gate C

VERDICT: PASS. Every 0.5 s strip frame shows a new physical event on a real riveted bomber in a volumetric cloud sea, with no thin-overlay storytelling. It sits with the pass strips (perlin_t000.0, honestmap_t060.0) and resembles neither fail set. It passes narrowly on light and surfaces (4, not 5).

Frames studied: `board/motion_strip_1.png` (16 frames, 0.5 s apart, 0-8 s) and `board/motion_strip_keys.png` (10 key frames). For close checks I also pulled full-resolution frames from `build/motion_preview(_captioned).mp4` (0.3, 2.3, 4.5, 5.0, 6.2 and 7.7 s, plus 10 and 30 fps tiles at the S01/S02 seam). These were only ffmpeg frame grabs, with no ManimGX run.

## Yardstick (from library/bar)

1. The hero is a solid, lit, detailed object that fills the stage from frame 0 (perlin_t000, honestmap_t015). The fail frames have primitive stand-ins and a tiny hero (newtonmoon_s01_t0.0).
2. There is a designed environment with depth (dusk sky and horizon, a wooden desk, a starry night), never a flat backdrop or one ground disc.
3. The idea is carried by a big prop that does the verb: a map wraps into a cylinder, Greenlands tile into Africa, a noise grid rises. It is never a thin glow line over the scene (newtonmoon_s01_t4.9, oceanwaves_t052.0).
4. Something new happens every 0.5-1 s, and the subject changes, not just the camera (pass strips). In the fail strips the same tank and wave hold for 4 s.
5. Shading separates the faces (voxel sides, the globe's specular light). Materials read: dirt, stone, wood grain, glass.
6. Lettering is set in the scene without boxes, big and few words ("3× wider", "EQUAL EARTH · 2018").
7. Nothing important sits under the caption band.

## Scores

| Beat / frames | Models | Surfaces | Light & depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| B01.1 0-2.4 s (strip 1-5, keys 1-3) | 4 | 4 | 4 | 5 | 5 | 5 | 4 | perlin_t000.0_strip (hero lands at frame 0 and changes on the words) | none (newtonmoon only for the pale toy-like paint, see D2) |
| B01.2 2.5-3.9 s (strip 6-8, key 4) | 4 | 4 | 4 | 5 | 5 | 5 | 4 | honestmap_t060.0_strip (a solid prop moves over the subject) | none |
| B01.3 4.0-5.8 s (strip 9-12, keys 5-6) | 4 | 4 | 4 | 5 | 5 | 5 | 4 | perlin_t093.0_strip (the subject is rebuilt in 1 s) | none |
| B02.1 5.9-8.0 s (strip 13-16, keys 7-10) | 4 | 4 | 4 | 5 | 4 | 5 | 4 | honestmap_t065 (lettered word over a solid prop) | oceanwaves_t052.0 only for the thin gold rings (small, brief) |

Motion count (strip_1, 0.5 s per frame):
- 0.0 s: flak burst and smoke.
- 0.33 s: a second burst at the tail.
- 0.5-1.3 s: the plane levels and the smoke drifts. This is the longest stretch with no new event, at about 0.9 s.
- 1.3-2.2 s: holes punch in with sparks.
- 2.54 s: the sleeve drops in.
- 3.2-3.9 s: the sleeve hunts nose to tail.
- 4.2-4.8 s: six sleeves clamp on.
- 5.0-5.6 s: they shake loose and tumble.
- 6.0 s: the plate swings off and the camera pushes in.
- 6.2-7.0 s: the gold rings flare and the plate lines up.
- 7.6 s: the strike, sparks and WRONG.

No gap is over 1 s.

## Defects, worst first

1. **Plane lighting reads CG-flat, and the paint is pale and toy-like.** Seen across all beats and clearest in f_2.3 and f_5.0. The olive paint renders as light khaki (about #B5A867), not the decided dark olive #59612F, so the airframe is low-contrast against white cloud and edges toward the plastic toy of round 1. There are no self-shadows: the nacelles cast nothing on the wings, the fins cast nothing on the tailplane. The six clamped sleeves in B01.3 have no contact shadow, so they look pasted on rather than heavy. The cloud tops are sun-lit with blue undersides, but the plane is lit evenly from the front, so it does not sit in the same light. This falls short of perlin_t005, where every block face separates crisply.
   *Fix:* bring the paint back to the dark olive (or lower its albedo or exposure), use one hard sun key matching the cloud sun direction, and turn on shadow casting (or bake AO) for the nacelles, fins and sleeves on the airframe. A darker, shadowed plane will also make the gold hits and steel sleeves pop.

2. **The bullet holes are one repeated decal.** They are visible from B01.1 on and clearest in f_2.3 and f_6.2. About 85 holes share the same size, the same star outline and the same even spacing across wings, tail and canopy glass. On a phone they read as holes, but up close they are stamps with no torn-metal lip, no scorch and no variation. That is a softer form of round 1's "sticker holes". This falls short of real-material detail like perlin_t095 (water and stone read as materials).
   *Fix:* use 3-4 hole variants at 0.6-1.4× scale with random rotation, a soot or scorch halo and a bright bent-metal rim. Do not put holes on the canopy glass, or give them a crack-star decal there.

3. **The engine nacelles are blank domes and the props read frozen.** Visible in all frames; see the B01.1 crop. The nacelle fronts are smooth spheres with no cowl ring, cooling gap, exhaust stacks or spinner seam. The two-blade props appear as crisp static paddles in every still: at 3.7 rev/s and 30 fps they will strobe rather than spin.
   *Fix:* add a cowl lip, spinner and exhaust stubs, and make the prop a translucent motion-blur disc with faint blade ghosts. This is the one model detail that still says "procedural" at hero size.

4. **The S01→S02 sky crossfade ghosts.** At 6.0-6.2 s two cloud fields are superimposed for about 0.2 s while the camera pushes in: the lower clouds visibly double.
   *Fix:* hide the swap behind the plate's swing (pass the plate across the lens), or move the camera through one continuous cloud field instead of dissolving two.

5. **The "hovering" sleeve already sits on the fuselage.** At the end of B01.3 (5.5-6.0 s) the surviving sleeve rests on the fuselage spine, so the plane looks already armoured where the holes are before "Where the holes are" is said. The beat then pulls the sleeve off and puts it back.
   *Fix:* let the last sleeve hang clearly above and off the plane (one plane-width up-left, gently bobbing), so B02.1's dive is the first time it commits to the holes.

6. **The gold rings in B02.1 are thin and tiny** (f_6.2, 6.0-6.6 s). At phone size there are 4-5 hairline gold circles around the fuselage holes. Thin abstract guides are allowed, but these are so small they barely register as the "holes flare" event.
   *Fix:* flare the holes themselves (an emissive gold rim on the hole decal and a brief light pulse on the skin) and keep at most one ring, at 2× the current size.

7. **Minor composition issue.** In B02.1 the right wingtip reaches x ≈ 975/1080 at y ≈ 950, touching the top of the right-hand button rail. Pull the framing in about 4 %, or bias the plane 30 px left.

## Single weakest thing

The plane's light and paint (defect 1): a pale khaki airframe with no self or contact shadows, lit differently from the clouds it flies over. Everything else in the hook is at bar level. This is what keeps the hero at 4 instead of 5 and the one thing a viewer would read as "CG model".
