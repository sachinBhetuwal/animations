# Gate C review 3: airplane-lift hero stills + key frames

VERDICT: FAIL. Review 2's two biggest problems are fixed: the downwash now shows in the smoke, and
the B03.6 cubes now land. But the hook frame (frame 0 and the loop frame) still shows a wing that
reads as see-through, because the smoke is painted across its whole skin and it sits on a
turntable of the same tan. And the wing's new shadow, seen through the smoke, reads as a black
soot streak trailing from the wing in the side views, including in the puff-race payoff frame.

Frames judged: hero_s01–s04, key_B01.1_a … key_B04.4_b (32 key frames), safe_heroes.png.
These are stills (a/b pairs only), so Motion is not scored.
Library: library/bar/pass (19 stills + 5 strips), library/bar/fail (4 stills + 2 strips). There
is no motion.md and no references folder for this video.

## Yardstick (in the pass frames, missing from the fail frames)

1. **One solid, finished hero, fully in frame, that reads as an object at phone size**: the perlin
   voxel block, the honest-map globe, the survivorship bomber. It is never ghosted or see-through.
2. **Real modelled, textured props**, with no primitive stand-ins (newtonmoon's sphere canopy,
   box house and flat ground disc fail).
3. **Light separates the hero from its ground by value and colour**: dusk gradient behind the
   voxel block, globe specular on the dark desk. Shadows read as shadows.
4. **A designed environment for the topic**, with near and far planes.
5. **The idea is done by the prop or the medium.** Thin marks only support it: ocean-waves failed
   when thin lines over a static scene carried the idea.
6. **Lettering is set in the scene, with no boxes**, and never collides with marks or props.
7. **A single focal point, and it is the thing the narration names.**
8. (Motion) Something new every 0.5–1.5 s. Not judgeable from stills.

## Scores

M = Models, S = Surfaces, L = Light and depth, E = Environment, X = Explanatory objects,
C = Phone composition. Motion: n/a (stills).

| Frame | M | S | L | E | X | C | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01, key_B01.1_a/b, key_B04.4_b (hook 3/4) | 4 | **3** | **3** | 4 | 4 | 4 | honestmap_t050 (prop in a designed room) | none (but the hero is less solid than any pass hero) |
| key_B01.2_a (paper dart, sky) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B01.2_b (inverted jet) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B02.1_a/b, key_B02.2_a/b (myth diagram, shatter) | 4 | 4 | **3** | 4 | 4 | 4 | honestmap_t010 strip, survivorship_t008 | none |
| key_B02.3_a (rake, smoke off) | 4 | 4 | 4 | 4 | n/a | 4 | honestmap_t015 (solid prop, real shadow) | none |
| key_B02.3_b (smoke floods) | 4 | **3** | **3** | 4 | 4 | 4 | perlin_t093 strip | none |
| hero_s02, key_B02.4_a/b (puff race) | 4 | 4 | **3** | 4 | 4 | 4 | honestmap_t080 (measure on the object) | none |
| key_B03.1_a/b (tilt) | 4 | 4 | **3** | 4 | 4 | 4 | perlin_t140 (line on the prop) | none |
| key_B03.2_a/b (dyed river) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t060 (the medium does the verb) | none |
| key_B03.3_a/b (canoe) | 5 | 5 | 4 | 5 | 4 | 4 | survivorship_t005, honestmap_t015 | none |
| hero_s03, key_B03.4_a/b, key_B04.4_a (push down / lift) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t060, perlin_t130 | none (the smoke now bends) |
| key_B03.5_a/b (pressure) | 4 | 4 | **3** | 4 | 4 | 4 | honestmap_t065 (lettering in the scene) | none |
| key_B03.6_a/b (tons of air) | 4 | 4 | 4 | 5 | 4 | 4 | honestmap_t085 (glass prop), honestmap_t010 strip (counting) | none |
| key_B04.1_a (dart on sting) | 4 | 4 | 4 | 4 | n/a | 4 | perlin_t115 (prop standing in the set) | none |
| key_B04.1_b (hump crossed, lift) | 4 | 4 | 4 | 4 | **3** | 4 | perlin_t115 | none |
| key_B04.2_a/b (inverted, nose up) | 4 | 4 | **3** | 4 | 4 | 4 | perlin_t130 | none |
| hero_s04, key_B04.3_a/b (inverted lift) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t130 | none |

## Bugs (worst first)

1. **In the hook views the wing reads as see-through.** This affects hero_s01, key_B01.1_a/b and
   key_B04.4_b (frame 0 and the loop frame), and also key_B02.3_b.
   - In hero_s01 the white smoke strands run unbroken across the wing's whole top skin, from the
     leading edge to the root (x 300–900, y 700–960), and on across the turntable.
   - The skin, the turntable face and the smoke are all the same warm tan. The wing reads as a
     hologram pressed onto a glass disc, not as a metal part.
   - Every pass hero is opaque and solid in its first frame (perlin_t000, honestmap_t050,
     survivorship_t002).
   - In the side views the fibre veil already thins the smoke over the wing. In the 3/4 views it
     does not.

   **Fix:** apply the same veil in the 3/4 views. Drop the smoke to about 20–30 % inside the
   wing's projected silhouette. Alternatively, depth-test the smoke sheet against the wing so
   strands behind the skin are hidden. Either way the skin, seams and stripe read as solid metal
   from frame 0.

2. **The wing's shadow, seen through the smoke, reads as a black soot streak.** This affects
   hero_s02, key_B02.1_a/b, key_B02.2_a/b, key_B02.4_a/b, key_B03.1_a, key_B03.2_a,
   key_B03.5_a/b and key_B04.2_a.
   - With the smoke off (key_B02.3_a) the shadow on the turntable and wall is good. It reads
     exactly as a shadow.
   - With the dimmed smoke on, the strands inside the shadow turn black. A dark band trails from
     under the wing past the trailing edge and off the disc (hero_s02 x 430–1080, y 900–1060).
     It looks like dirty smoke coming off the wing.
   - In hero_s02 the band sits between the cyan and gold puffs, the payoff of the video's key
     evidence beat, and pulls the eye off them.

   **Fix:** keep the shadow on the wall and turntable, but don't darken the smoke with it (leave
   the strands unshadowed, or shadowed at most about 20 %). Soften the wall shadow to about 50 %
   so it matches key_B02.3_a.

3. **In the hook, the dropped half of the "longer path" disappears into the wing's paint**
   (hero_s01 x 415–715, y 825–890; key_B01.1_b).
   - The red dashes land on the skin, right on the red chord stripe and next to the black dashed
     seam. Red on red, they read as part of the livery, not as a broken claim.
   - In key_B01.1_a the cream path also runs flat on the tan skin, with little contrast.
   - The B02.1 routes show the right way: they sit clear of the profile.

   **Fix:** draw the hook path with a clear gap above the profile (about 0.12 chord), like the
   B02.1 routes. On the snap, let the rear half fall off the trailing edge into the air below,
   not onto the skin.

4. **The B04.1_b lift arrow floats free of the dart.** Its base (x 675, y 820) sits about 110 px
   above the dart's skin (y ≈ 930 there), on a smoke strand, toward the tail. In B03.4 and B04.3
   the lift arrow grows out of the wing.
   **Fix:** root the arrow on the dart's top surface, about a quarter of the way back from the
   nose (x ≈ 330–400). Keep it thin.

5. **The third pressure arrow runs into "high"** (key_B03.5_b). The arrow at x ≈ 625,
   y 990–1100 ends on the ascender of the "h" (x 625–855, y 1110–1200), so the arrow seems to grow
   out of the letter.
   **Fix:** move "high" about 70 px right and down, or shorten that arrow, so a clear gap stays
   (no box, user rule).

## Taste points (worst first)

1. **The wing doesn't read as brushed aluminium, and it shares its value with the turntable**
   (every tunnel frame). Under the warm pool the skin is a matte tan with no specular, the same
   colour as the turntable face behind it. Only the white outline (accepted) separates them.
   Compare the globe's specular against the desk in honestmap_t015.
   - Keep as is: a warm, unified look, and the outline carries the shape. No effort.
   - Give the skin a cool metallic sheen: lower its roughness to about 0.2, add a cool rim or
     back light along the upper skin and the leading edge. It then reads as metal against the
     warm disc. Low to medium effort, look-dev only.
   - Make the turntable face darker gunmetal and leave the warm pool on the wall around it. The
     wing then pops by value. Low effort.

2. **The dye puffs are soft, out-of-focus daubs** (hero_s02, key_B02.4_a/b). They are blurred
   next to the crisp white fibres. The gold one is a short smear beside the finish line rather
   than a continuous time-line rising from the skin.
   - Keep as is: they read instantly at phone size, and the user kept full-strength dye in B03.2.
     No effort.
   - Render the puffs as dyed fibre strands, as sharp as the smoke, and run the gold line from
     the skin upward. Low to medium effort.

3. **The hero wing uses red** (the chord stripe, and the red-and-white bands seen inverted), while
   the video's motif is "red = wrong" (the cross, the broken path, the finish line). Bug 3 is one
   result of this.
   - Keep as is: the bands make the flip obvious in B04.2–B04.3. No effort.
   - Recolour the stripe and the bands to a colour outside the motifs (for example navy-and-white
     bands, a black stripe). The flip still reads, and red is kept for "wrong". Low effort.

4. **The Cessna ends small in key_B03.6_b** (span about 37 % of the width) after the true-scale
   pull-back.
   - Keep as is: true scale is the point, the cubes are the hero of the moment, and the camera
     moves, not the geometry. No effort.
   - End the pull-back a little tighter (Cessna about 45 %), with the three cubes packed closer
     (2 + 1) inside x 100–880. Low effort.

## Accepted by the user (seen, not counted)

- The near side-on view for the explaining shots, with a thin profile ("Keep side view").
- The procedural aerobatic jet in key_B01.2_b ("Keep it"). It is scored as finished and lit.
- The full-strength gold and cyan dye bands in key_B03.2_b ("Keep as is").
- The white outline round the wing's cut face at its present weight ("Keep as is").

## Earlier bugs (review_c2)

- **Fixed:**
  - Bug 1: the downwash now shows in the plain smoke (hero_s03, B03.4, B04.3). It is a bright
    band bent clearly down behind the trailing edge.
  - Bug 3: B03.6 now lands. The Cessna is about 54 % of the width in a, the cube condenses under
    it in the sheet, and there are three separate tinted glass cubes with "1 ton" on one face
    each.
  - Bug 4: the gold arrow now runs along the canoe's gunwale.
  - Bug 5: B04.1 is fully in frame and the ruler is gone.
  - Bug 6: the angle marker is now two thin lines meeting at the trailing edge.
  - Bug 7: "high" is clear of the caption zone, the shards are inside the rail, and the jet's
    nose has margin.
- **Partly open: bug 2 (shadows).**
  - Done: the wall and turntable shadow (key_B02.3_a), and the base plates under the rake and the
    sting.
  - Still open: the shadow turns into a black streak in the smoke frames (bug 2 here). The 3/4
    hook frames show no shadow and no contact darkening where the wing meets the turntable.
- **Review_c2 taste points:**
  - The downwash in B03.6 is now airy (user's choice).
  - The ruler has been removed.
  - The dye bands and the outline are accepted.

## Single weakest thing

The hook frame. Frame 0 and the loop frame show the hero wing ghosted under a full sheet of smoke
strands, on a turntable of the same tan. The first thing a viewer sees is the least solid object
in the video.
