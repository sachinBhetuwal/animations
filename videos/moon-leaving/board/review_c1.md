# Review C1: moon-leaving hero stills + keyframes (independent)

**VERDICT: FAIL.** The photo Moon and the Moon-surface regolith look good, but the beach is a flat
grey plane under a smeared sea, the laser reflector is grey boxes, the Earth texture has visible
artifacts, the Moon is tiny or untextured in every space frame, and all five space frames use the
same camera.

Step 0 skipped: stage C stills, no motion strip.

## Yardstick (pass frames have these, fail frames don't)

1. The hero fills the stage: half the frame width or more (perlin mountain, honest-map globe,
   bomber, canoe), never a few pixels (newton-moon apple).
2. Surfaces you can name at phone size: wood grain, riveted aluminium, varnished planks, cloud
   sea. No matte single-colour planes (newton-moon "flat dark disc" ground).
3. A key light with clear shading and contact shadows, plus near/mid/far depth (lake: hull,
   treeline, snow peaks).
4. A designed topic world that runs edge to edge, with detail in the foreground as well.
5. The idea is a solid lit prop doing the verb (plates clamp on, map wraps, air cubes). Thin
   lines and arrows are accents only, never the only carrier (newton-moon cyan line + tiny arrow).
6. Hero geometry is modelled detail, not primitives (fail: sphere canopy, box house).
7. Any lettering is part of the world, never boxed.
8. Camera and subject both change between beats (honest-map strip); the same framing repeated
   reads as static.

## Scores (1–5; Motion only for the a/b pairs; "–" = does not apply)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 3 | 2 | 3 | 3 | – | – | 3 | airlift_lake / newtonmoon_s01_t5.9 |
| hero_s02 | 2 | 3 | 3 | 3 | 3 | – | 2 | perlin_t100 / newtonmoon_s01_t0.0 |
| hero_s03 | 2 | 2 | 2 | 2 | 2 | – | 2 | – / newtonmoon_s01_t0.0 |
| hero_s04 | 3 | 3 | 3 | 3 | 3 | – | 2 | honestmap_t050 / newtonmoon_s01_t4.9 |
| hero_s05 | 2 | 3 | 3 | 3 | 2 | – | 2 | honestmap_t050 / newtonmoon_s01_t4.9 |
| hero_s06 | 3 | 2 | 3 | 3 | 2 | – | 3 | airlift_lake / newtonmoon_s01_t5.9 |
| key_B01.2_a | 3 | 2 | 3 | 3 | – | 3 | 3 | = hero_s01 |
| key_B01.2_b | 3 | 2 | 2 | 3 | 3 | 3 | 3 | airlift_lake / newtonmoon_s01_t5.9 |
| key_B03.2_a | 3 | 3 | 3 | 3 | 2 | 4 | 2 | honestmap_t015 / newtonmoon_s01_t5.9 |
| key_B03.2_b | 3 | 3 | 3 | 3 | 3 | 4 | 2 | honestmap_t050 / newtonmoon_s01_t4.9 |
| key_B04.1_a | 3 | 3 | 3 | 3 | 3 | 4 | 2 | honestmap_t050 / newtonmoon_s01_t4.9 |
| key_B04.1_b | 3 | 3 | 3 | 3 | 3 | 4 | 2 | honestmap_t050 / newtonmoon_s01_t4.9 |

No frame reaches 4 on every axis. Lettering: none in these frames, so no lettering defect.
Motion is judged from a/b pairs only, so the 0.5 s cadence can't be checked yet.

## Bugs (worst first)

1. **Beach sand is a flat grey plane** (hero_s01, s03, s06, key_B01.2_a/b: the bottom 35–45 % of
   every beach frame). At phone size it reads as snow or concrete: no grain, no wet band, no
   foam line, no shells or pebbles. This is the newton-moon fail ("ground = one flat dark disc").
   *Fix:* lower the camera so the sea and wet sand fill more of the frame. Add a mirror-wet sand
   band that reflects the Moon, a lacy swash/foam edge, sand ripples raked by grazing light, and
   a few pebbles, shells or driftwood with contact shadows near the lens. Push the
   damp_beach_sand normal/roughness contrast until the grain shows at 1080 wide. Compare the
   foreground water in pass/airlift_lake.
2. **The sea reveal frame doesn't show the sea** (hero_s03, "It's the sea."). The sea is a thin,
   dark, rubbery band (about 7 % of the frame height) with no surface detail, sitting under a hard
   white glare spot on the horizon. The Moon is the hero and 40 % of the frame is blank sand.
   This is the line that answers the video's question.
   *Fix:* make the sea the subject. Go low at the waterline with a wave rolling toward the lens
   (foam, translucency, a moonlit glitter path) so the water fills the middle third, and keep the
   Moon smaller above it.
3. **Foreground sea is smeared and has a seam** (hero_s01 / key_B01.2_a). There is a dashed white
   seam line across the whole water at y≈1188, and the foreground water is low-resolution
   blurred blobs rather than wavelets. hero_s06 has a stray bright slash in the reflection at
   (530, 1270).
   *Fix:* close the mesh/tile seam. Use a finer normal-mapped wave surface near the camera, with
   glints broken into many small highlights, as in pass/airlift_lake.
4. **Laser reflector is primitive boxes** (hero_s02): a flat grey slab with a hole pattern, two
   square posts and a plain base plate, with no material. It is box-house level (fail
   newtonmoon_s01_t0.0).
   *Fix:* model the real Apollo array: a machined aluminium frame with 10×10 recessed corner-cube
   cells that each catch a glint, a hinged tilt bracket and side struts, anodised/brushed-metal
   roughness, and dust settled on the base. Bring the camera low and closer so it fills about 60 %
   of the width, with the Earth above it. Optionally add a lander leg or a deep crater rim behind
   for depth.
5. **Earth texture artifacts** (hero_s04, key_B03.2_a/b, key_B04.1_a/b): a triangular pole-pinch
   wedge in the clouds/ice near (400,1150), a black dot on the clouds at (200,1080), a horizontal
   hairline seam at the left limb, and a cloud layer smeared into streaks on the left half.
   *Fix:* use a cube-map or properly polar-corrected cloud texture (or turn the Earth so the pole
   faces away), remove the dot and seam, and sharpen the clouds.
6. **The Moon is tiny or primitive in every space frame.** hero_s04 and B03.2/B04.1: about 75–80 px
   (7 % of the width), even though it is the object being "pulled forward". hero_s05: the spiral's
   payoff Moon is an untextured grey ball about 30 px wide with a blue specular dot (fail: "hero apple a
   few pixels").
   *Fix:* move the camera, don't rescale: a low angle from just behind the Earth's bulge looking
   out at the Moon, or a chase view beside the Moon looking back at the Earth, so the receiving
   object is big. Give the hero_s05 Moon the same photo texture as the beach Moon.
7. **Captions and the button rail hide the payoff** (safe_heroes.png). hero_s05: the end of the
   spiral and the Moon sit at y≈1450, inside the caption band right of "and it swings out higher
   on the other side", and the outer spiral runs through the right-hand rail. key_B03.2_b: the
   far-bulge arrow sits under the top edge of "So the Earth gets pulled away from that far water".
   That arrow is the subject of the line. hero_s04 and B03.2/B04.1: the bottom of the Earth and
   bulge touches the caption band.
   *Fix:* frame the Earth–Moon pair in the top 65 % and keep the spiral's end left of x≈900 and
   above y≈1300.
8. **The tide bulge doesn't read as water** (hero_s04, s05, B03.2_b, B04.1). It reads as a pale blue
   plastic egg shell offset behind the Earth: the left crescent is flat colour with no sea
   surface. In hero_s05 its edge cuts a hard vertical band down the middle of the Earth (x≈550),
   which looks like a render glitch.
   *Fix:* give the bulge the ocean's own material (deep blue, moonlit/sunlit specular glints,
   faint wave normal map), let it fade into the real oceans at its edge, and remove the hard
   boundary in hero_s05. The honest-map glass cylinder (pass/honestmap_t050) is the bar for a
   translucent prop that still reads as its material.
9. **Same camera for five frames in a row** (hero_s04, key_B03.2_a/b, key_B04.1_a/b): Earth lower
   left, Moon upper right, identical framing. This breaks the user's camera-variety rule:
   neighbouring beats must differ in angle, not just zoom.
   *Fix:* give each beat its own camera. B03.2: close on the Earth with the near bulge rising
   toward the lens. B04.1: a view from above the north pole so the spin and the forward-carried
   bulge are obvious. hero_s04: low beside the bulge looking up at the Moon.
10. **Wrong content in B03.2** (key_B03.2_a/b): the caption says "Picture the Earth with no land in
    the way", but both frames show the continents at full strength.
    *Fix:* drain the land to a pale water-world (or sink it under the ocean material) during
    B03.2_a.
11. **False light source on the beach horizon** (hero_s01, s03, s06, B01.2_b). A bright blue glow dome
    on the horizon directly under the Moon, which collapses into a hard white spotlight in hero_s03
    and B01.2_b, reads as a sunrise or a lamp. The Moon is 30° up, so nothing should glow there.
    *Fix:* remove the horizon glow and let the Moon's glitter path carry the light down the water.
12. **Empty upper-half sky with a small hero** (hero_s02, B03.2_a). The Earth in s02 is about 170 px, and
    in B03.2_a half the frame is black stars. The pass frames have a hero that fills the stage
    (perlin_t000, honestmap_t015).
    *Fix:* covered by bugs 4 and 6 (camera closer and lower).

## Taste points (worst first)

1. **Explanatory marks in space** (hero_s04: thin orange tug lines, grey line, small green arrow;
   B03.2_b: flat orange arrows). Per the user's abstract-lines rule these may stay thin. Right
   now, though, they carry "pulls the Moon forward" almost alone, with the Moon tiny.
   - (a) Keep as is and fix only bugs 6 and 9 (bigger Moon, new angle). Low effort. The lines
     are probably enough once the Moon is big.
   - (b) Keep them thin, but make the motion carry the verb: the Moon visibly creeps ahead along
     the orbit as the bulge leans toward it, and the tug line tightens and brightens. Medium effort.
   - (c) Drop the side lines and keep only one tug line plus the orbit. Low effort, cleaner, and
     less diagram-like.
2. **hero_s05 newton-moon callback**: the mountain is a cone poking out of the bulge shell, and the
   cannon is a few brown pixels that don't read at phone size.
   - (a) Keep it: returning viewers may spot it. No effort, but it reads as a stray spike to
     everyone else.
   - (b) Open close on the cannon and mountain, then pull back to the spiral. Medium effort.
     The callback reads.
   - (c) Drop the mountain and cannon from this frame. Low effort, cleaner Earth silhouette.
3. **Spiral drawn as cyan dots** (hero_s05). It is a thin abstract guide, which the rules allow.
   - (a) Keep the dots. No effort.
   - (b) Replace them with fading ghost Moons, one per "lap", so the widening is counted in Moons
     rather than dots (motion-first: numbers built from countable things). Medium effort.
   - (c) Use a thinner continuous trail that fades with age. Low effort.
4. **Plain starfield behind every space frame.** It is acceptable for space but bare next to the
   pass frames' designed worlds.
   - (a) Keep it. No effort.
   - (b) Add a faint Milky Way band and a lit Sun direction (rim light on the Earth's limb) for
     depth. Low–medium effort.
5. **B01.2 a→b**: the Moon shrinks (good, it is the verb), but the sea changes abruptly as well:
   the glitter path vanishes while the Moon is still overhead.
   - (a) Keep it, if the motion preview shows it as a smooth change. No effort.
   - (b) Keep the glitter path present and shrinking with the Moon, for continuity. Low effort.

## Accepted by the user / earlier bugs

- No `accepted.md` and no earlier verdict for this stage, so there is nothing to discount and
  nothing to re-check.
- decisions.md: lettering is limited to the LED timer and the '2 m' tape (none appear in these
  frames). No hand and no person in B02.2 (not in this set).

## Single weakest thing

**hero_s03, "It's the sea."** This is the answer to the video's whole question. The sea is the
dullest object in the frame: a thin dark rubber band under a glare spot, above 40 % blank grey
sand.
