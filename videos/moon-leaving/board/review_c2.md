# Review C2: moon-leaving hero stills + keyframes, round 2 (fix check only)

**VERDICT: FAIL.** Of review_c1's 12 bugs, none is fully fixed, 7 are partly fixed and 5 are not
fixed.
The space set still has a small Moon, Earth texture artifacts, a plastic-shell bulge and the same
camera in every frame.

Scope: round 2 checks only the 12 bugs in review_c1.md. Scores, yardstick and taste points are
not redone; the user already decided the taste points (decisions.md). The author's notes were
taken into account: the Earth is a water world from B03.2 on, the S05 grey ball is the
cannonball, and the B01.2 glitter path shrinks with the Moon by design. Step 0 was skipped
(stills only, no motion strip). Coordinates are for a 1080×1920 frame.

## Bug status

| # | Bug (c1) | Status | Evidence |
|---|---|---|---|
| 1 | Beach sand is a flat grey plane | **PARTLY** | Pebbles were added, but the sand is still a flat matte grey with no ripples or grain at phone size. It still covers about 37 % of hero_s01/B01.2 and 45 % of hero_s03. The pebbles read as flat dark dots, and the camera wasn't lowered. |
| 2 | The sea reveal (hero_s03) doesn't show the sea | **PARTLY** | The sea now has wave shape and some glints, but it fills only y≈1010–1290 (about 15 %), the Moon is still the hero, and the bottom 45 % is blank sand. The camera isn't at the waterline and no wave rolls toward the lens. |
| 3 | Foreground sea smeared, seam, stray slash | **PARTLY** | The dashed seam at y≈1188 and the s06 slash are gone. The near water (s01 y≈1100–1220, s06 y≈1200–1390) is still soft, low-resolution blobs. The s03 and s06 waterline is a hard cut-out edge with no swash or foam. |
| 4 | Laser reflector made of primitive boxes | **PARTLY** | It now has a grid of recessed cells, a bevelled tilted frame and U brackets. The material is still plain flat grey, with a pure white base plate and box posts. The cells catch no glints, there is no dust, and it fills about 45 % of the width, not 60 %. |
| 5 | Earth texture artifacts | **NOT FIXED** | The black dot is still on the clouds in B03.2_a at (235, 990). There are new pale blocky stripes on the lower-left limb in B03.2_a (≈220–360, 1100–1210) and blocky streaks at the pole under the mountain in hero_s05 (≈450–520, 450–560). B04.1_b has a vertical hairline at x≈230, y≈1150–1250. The clouds are still smeared on every Earth. |
| 6 | The Moon is tiny in the space frames | **NOT FIXED** | hero_s04 ≈ 85 px, B03.2_a/b ≈ 85 px, B04.1_a/b ≈ 105 px (8–10 % of the width). The camera hasn't moved closer to the Moon. The hero_s05 ball is now explained as the cannonball, so that part is dropped. |
| 7 | Payoff hidden by captions or the rail | **PARTLY** | hero_s05 is fixed: the spiral ends at (715, 1165), clear of the caption band and inside x≈880. hero_s04 is fixed: the Earth ends at y≈1300. B03.2_b's far-bulge arrow (y≈1280–1360) and B04.1_a/b's Earth and bulge bottom (y≈1320–1335) still sit inside the caption zone (y > ≈1250), just above the caption pill. |
| 8 | The tide bulge doesn't read as water | **NOT FIXED** | It is still a pale, flat blue shell offset behind the Earth in hero_s04, B03.2_b and B04.1_a/b. The rim is lumpy, but there are no glints or sea surface. hero_s05 still has a hard vertical light/dark edge down the Earth at x≈470, y≈530–850. |
| 9 | Same camera for five frames in a row | **NOT FIXED** | hero_s04, B03.2_a/b and B04.1_a/b are all still framed with the Earth lower-left and the Moon upper-right. Only the tilt and zoom changed slightly. There is no close-on-bulge view for B03.2 and no view from above the pole for B04.1. |
| 10 | Land still visible in B03.2 ("no land in the way") | **PARTLY** | The continents are mostly drained. Coastline traces, the Great Lakes, bright cyan Caribbean islands and the white Greenland ice still read as land in B03.2_a/b, and South America's outline still shows in hero_s05. |
| 11 | False light source on the beach horizon | **PARTLY** | It's gone in hero_s03. The blue glow dome on the horizon under the Moon is still there in hero_s01 and B01.2_a (≈420–660, 920–1000), in B01.2_b, and strongest in hero_s06 (≈330–700, 860–960). |
| 12 | Empty upper-half sky, small hero | **NOT FIXED** | hero_s02: the Earth is still ≈170 px and the top 50 % is black stars. B03.2_a: the top 40 % is empty except for a small Moon. This follows from bugs 4 and 6 still being open. |

Count: **0 FIXED, 7 PARTLY (1, 2, 3, 4, 7, 10, 11), 5 NOT FIXED (5, 6, 8, 9, 12).** The hero_s05
and hero_s04 halves of bug 7 are fixed.

## Fixes still needed (worst first)

1. **Bug 6 + 9 + 12, space cameras:** move the camera, don't rescale. hero_s04: low beside the
   bulge looking up at the Moon, with the Moon at least 25 % of the width. B03.2: close on the
   Earth with the near bulge rising toward the lens. B04.1: above the north pole.
2. **Bug 8, bulge material:** give it the ocean's deep-blue, glinting, wave-normal material and
   fade it into the oceans at its edge. Remove the hard vertical edge in hero_s05.
3. **Bug 5, Earth texture:** remove the dot, the limb stripes and the pole streaks; use a cube-map
   or pole-corrected cloud layer; fix the hairline in B04.1_b.
4. **Bugs 1–3, beach:** lower the camera so the water fills the middle third. Add a mirror-wet
   sand band, a lacy swash edge, raked sand ripples, and pebbles with contact shadows near the
   lens. Use a finer near-water normal map.
5. **Bug 11:** delete the horizon glow card in s01, B01.2 and s06.
6. **Bug 4:** brushed or anodised aluminium on the frame, a glint per cell, dust on the base,
   real struts in place of the box posts, and the camera closer.
7. **Bug 10:** wash out the residual coastlines, islands and Greenland ice from B03.2 on.
8. **Bug 7:** raise B03.2_b's lower arrow and B04.1's Earth above y≈1240.

## Decided taste points: are they visible?

- (3) Fading ghost Moons per lap: **not visible**. hero_s05 still draws the spiral as cyan dots.
- (5) Glitter path shrinks with the Moon: present in B01.2_b. OK.
- (1) Tug carried by motion and (2) S05 opens close on the cannon: can't be judged from stills;
  check them in the motion preview.

## Single weakest thing

**The space cameras (bugs 6/9).** Five frames in a row repeat the same Earth-lower-left,
small-Moon-upper-right layout. The Moon is the subject of every line in them, and it is still
under 10 % of the frame width.
