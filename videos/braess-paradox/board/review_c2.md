# Review C2 · braess-paradox · Gate C stills, round 2 (fix check only)

VERDICT: FAIL. Five of the eight C1 bugs are fixed. Three are only half fixed: the W 42 St
plate still faces the lens, B04.2 still frames "your car" weakly, and the B02.3 framing is
unchanged. Moving the right count sign left also created a new overlap: the sign now hides
the top end of the lower bridge.

Scope: round 2 (the last round). I checked only the eight bugs in `review_c1.md` on the 19
frames given, plus any new break a fix caused. The C1 taste points go to the user and are not
reopened here. Step 0 skipped (stills, no opening video). There is no `accepted.md`.

## Yardstick

Same as C1 (`review_c1.md`, traits 1–8). The two that matter for this check: the hero is big
and readable at phone size, and lettering sits on a physical carrier with perspective and
shadow.

## Scores (1–5), changed axes only

Only the axes the fixes touch are rescored (S = surfaces, X = explanatory objects,
P = phone composition). Every other axis is as in C1.

| Frame(s) | S | X | P | Note |
|---|---|---|---|---|
| hero_s01 = key_B01.1_a | 4 (was 3) | 4 | 4 | Roofs finished. Barrier shadow present. Sign half fixed |
| key_B02.1_b | 4 | 4 | 4 (was 3) | Work end above the captions. WORK sign edge touches the rail |
| key_B02.3_a, _b | 4 (was 3) | 4 | 3 | Grass striped, trails fixed, framing unchanged |
| hero_s02 = key_B02.4_b | 4 | 4 | 3 | Work end fixed. New: count sign covers the bridge end |
| key_B03.1_a | 4 | 4 | 4 | Slab now casts a clear ground shadow |
| key_B03.2_a, _b | 4 | 4 | 4 (was 2) | Car is about 110 px with a push. Fixed |
| key_B04.2_a, _b | 4 | 4 | 3 (was 2) | Car about 75 px. Ring cut by the left edge (a); car behind the pylon (b) |
| key_B04.3_b | 4 | 5 | 4 (was 3) | Count sign clear of the rail |
| key_B04.5_a, _b, key_B04.6_a | 4 | 4 | 4 (was 2) | Car 110–150 px, centred. Fixed |
| key_B05.1_a | 4 | 4 (was 3) | 4 | Push in. Bright striped barriers, lamps lit. Fixed |
| hero_s05 | 4 | 4 | 3 | Barriers bright. New: count sign collides with the right barrier pair |

## Status of the eight C1 bugs

| # | Bug | Status |
|---|---|---|
| 1 | "Your car" a speck | **Fixed** in B03.2, B04.5, B04.6_a. **Partial** in B04.2 |
| 2 | Work end under the captions / count sign in the rail | **Fixed** (work blocks end at y ≈ 1325, above the caption box at y ≈ 1350; the "4" sign is at x ≤ 838). **New break** below |
| 3 | Shortcut barriers unreadable | **Fixed** |
| 4 | W 42 St sign is a camera-facing card | **Partial**: the pole is now planted on the sidewalk, but the plate is unchanged |
| 5 | Flat grey city roofs | **Fixed** (tar/plank texture, bulkheads, AC units, parapet coping, varied per building) |
| 6 | Flat grass + unplanned framing in B02.3 | **Partial**: the grass now has mown stripes; the framing is unchanged |
| 7 | Speed trails as white blobs | **Fixed** (no blobs left in B02.3_a) |
| 8 | Falling props with no shadow | **Fixed** in the still for both B03.1_a and B01.1_a. In B01.1 the landing on empty asphalt still has to be checked in motion |

## Bugs still open (worst first)

1. **New: the right count sign now stands on the lower bridge** (hero_s02 = key_B02.4_b,
   hero_s05, and the same sign in B04.3/B05.1_b). Moved left out of the button rail, the
   "4" board (x 722–838, y 870–1010) now covers the top end of the lower bridge and hides the
   blue car entering it. In hero_s05 the right shortcut barrier's amber lamp butts into its
   left edge. The board blocks the exact place where the cars it counts go onto the bridge.
   **Fix:** mirror the left "4": seat the board on the grass inside the loop, left of the lower
   bridge (about x 470–590, y 960–1100, clear of the windmill and the shortcut). Or put it on
   the far river bank below-right of the bridge, as long as it stays left of x ≈ 890. Keep it
   clear of the bridge deck and of the barrier pair.
2. **B04.2 still frames "your car" weakly** (key_B04.2_a/_b, the "click" beat). The car grew
   from about 35 px to about 75 px, which is better but still the smallest hero in the set. In
   _a the BEFORE car and its ring are cut by the left frame edge (ring x ≈ 0–140). In _b the
   NOW car sits behind the near bridge pylon and its cables, so the ring holds a grey shape,
   not a car. **Fix:** as C1 offered, split the beat into two pushes (zoom ≈ 1.5 on the BEFORE
   car on the left road, then on the NOW car on the lower bridge). Or keep one shot but pan
   about 120 px right in _a so the ring is fully in frame, and in _b catch the car at mid-deck,
   clear of the pylon. Move the camera; do not scale the car.
3. **The W 42 St plate still reads as a floated card** (hero_s01/B01.1_a, and the B01.x/B05.x
   city frames). The pole is now planted on the sidewalk at the avenue, which is right. The
   plate on top is still a perfect rectangle square to the lens, with no foreshortening and no
   shadow of its own. It also overhangs the next roof and the white cab in the lane. Next to
   the barriers, which foreshorten and cast shadows, it still looks pasted on. **Fix:** orient
   the plate in world space (vertical, facing along the cross street) so it foreshortens with
   the scene, and let it cast its shadow on the asphalt. If it must face the lens, at least
   tilt it with the camera pitch and turn on its shadow. Keep the size and colour.
4. **B02.3 framing unchanged** (key_B02.3_a/_b). The grass fix landed: faint mown stripes now
   break up the green. But the bottom third is still empty lawn, the windmill is still cut at
   the bottom-left corner, and a sliver of the second bridge still pokes in at the bottom
   right. The bridge's left abutment also dips under the caption box (x 0–110, y 1300–1400).
   **Fix:** tilt or raise the camera so the far bank and the village fill the top, and drop
   the bridge about 150 px. Or pan so that neither the windmill nor the second bridge is cut
   at the frame edge (all in or all out).
5. **Minor, new: the WORK sign tip enters the button-rail zone** (key_B02.1_b). Since work moved
   right, the sign spans x ≈ 690–930 at y ≈ 1240–1335, about 35 px past the rail outline
   (x ≈ 894). **Fix:** shift it about 50 px left, or seat it on the left of the work blocks.
6. **Check in motion: the B01.1 barriers.** The still now shows a crisp ground shadow under
   the falling barriers, which fixes the clipping read. But their rails still cross three cabs
   in the frame, and the blue cab sits right between the barrier feet and their shadow, which
   is the landing line. In the motion preview, confirm that the cabs stop short and the
   barriers land on empty asphalt.

## Taste points

Not reopened (round 2). The five C1 taste points stand, for the user.

## Accepted by the user / earlier bugs still open

- No `accepted.md`: nothing waived.
- Still open from C1: BUG 1 (B04.2 only), BUG 4 (the plate), BUG 6 (the framing), and BUG 8
  (to verify in motion in B01.1). New: the right count sign on the bridge and the WORK sign in
  the rail.

## Single weakest thing

The right "4" board now sits on the lower bridge's entry, so in the 65-minute hero (s02) and
the payoff hero (s05) it hides the cars it is counting.

Observation outside the eight bugs, not counted: in B04.2 the two "1" boards also sit on the
bridge ends (upper bridge exit in _a, the shortcut–bridge junction in _b). If you reseat the
right "4" board, check those two as well.
