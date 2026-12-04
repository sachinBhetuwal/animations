# Review C4 · braess-paradox · Gate C stills, round 2 (fix check of review_c3's ten bugs)

VERDICT: FAIL. Five of the ten bugs are fixed: the bridge, the sky, the bridge framing, the office
blocks and the empty town roads. The rest are only partly fixed or still open. One fix also caused a
new break: the lower count board now stands over the shortcut in every map view that shows it.

Scope: this is a fix check only, under the "one full review, then check fixes only" rule. I did
not repeat the full bar study. I re-opened pass/survivorship_t002, fail/newtonmoon_s01_t0.0 and
fail/airlift_wavy_air, the frames that C3's bugs were measured against. Step 0 was skipped
(stills). There is no `accepted.md`. Taste points from C1 to C3 are not re-opened here.

## Yardstick (unchanged from C3)

1. The hero is big and readable at phone size.
2. Nothing near the lens is a plain box or rod, and hero surfaces hold up close.
3. A directional key light with cast shadows, plus haze and a horizon.
4. A believable sky, never streaks or a void.
5. Props do the verbs, and abstract marks stay thin.
6. All lettering is carried by objects in the world.
7. The frame is clean: nothing intersects, nothing important sits under the captions or the
   rail, and objects stand on the ground they belong on.

## Scores (1–5): only frames in this round

M models, S surfaces, L light/depth, E environment, X explanatory objects, P phone composition.

| Frame | M | S | L | E | X | P | Note |
|---|---|---|---|---|---|---|---|
| hero_s01 / B01.1_a | 4 | 4 | 4 | 4 | 4 | 4 | Cumulus sky. Pole is on the sidewalk, but its base still sits inside the left barrier's A-frame |
| hero_s02 | 4 | 4 | 4 | 4 | 4 | 4 | Lower "4" now clear of the lower bridge |
| hero_s03 | 4 | 4 | 4 | 4 | 4 | 4 | Junctions are continuous asphalt |
| hero_s04 | 4 | 4 | 4 | 4 | 4 | 4 | New bridge holds up. Water under the deck is still a flat pale silver pool |
| hero_s05 / B05.1_b | 4 | 4 | 4 | 4 | 3 | 3 | **New:** the lower "4" board covers the middle of the shortcut |
| B01.1_b | 4 | 4 | 4 | 4 | 4 | 4 | Pole on the kerb, plate clear of the cab |
| B01.2_a | 4 | 4 | 4 | 4 | 4 | 4 | Sky fixed |
| B01.3_b | 4 | 4 | 4 | 4 | 4 | 4 | Loop traffic present |
| B02.1_a | 4 | 4 | 4 | 4 | 4 | 3 | Van and red car sit on the caption line. HOME plate edges into the rail. Blurred lawn below |
| B02.2_a | 4 | 4 | 4 | 4 | 4 | 4 | Real pylons, braces, arch, clamp bands |
| B02.3_a | 4 | 4 | 4 | 4 | 4 | 4 | Bridge fills the stage above the captions |
| B02.3_b | 4 | 4 | 4 | 4 | 4 | 4 | |
| B03.2_a | 4 | 4 | 4 | 4 | 4 | 4 | Blob and step gone. Dark grade remains (C3 taste 2) |
| B03.3_a | 4 | 4 | 4 | 4 | 4 | 3 | Windmill fragment still cut at the bottom-left corner |
| B03.3_b | 4 | 4 | 4 | 4 | 4 | 4 | Textured office facades |
| B04.1_a | 4 | 4 | 4 | 4 | 4 | 4 | Packed bridge centred, both towers in frame |
| B04.1_b | 4 | 4 | 4 | 4 | 4 | 4 | Office block has a stone facade now |
| B04.2_a | 4 | 4 | 4 | 4 | 4 | 4 | "1" clear of the exit tower. Pale streak on the inner lane before the bridge (check) |
| B04.2_b | 4 | 4 | 4 | 4 | 3 | 3 | **New:** lower "1" covers the shortcut and the teal route of "your car" |
| B04.3_a | 4 | 4 | 4 | 4 | 4 | 4 | "4" board on the bank with a base. No junction disc |
| B04.3_b | 4 | 4 | 4 | 4 | 4 | 3 | **New:** lower "8" covers the shortcut |
| B04.5_a | 4 | 4 | 4 | 4 | 4 | 4 | Deck runs straight into the road |
| B04.6_a | 4 | 4 | 4 | 4 | 4 | 3 | **New:** car wheels and rings now sit under the caption ("That's even slower.") |
| B05.1_a | 3 | 4 | 4 | 4 | 4 | 4 | Barriers still giant. Red jam tint spills off the deck onto the junction |
| B05.2_a | 3 | 4 | 4 | 4 | 4 | 3 | Barriers still about 2× car height. Windmill, barriers and a bridge sliver cut at the edges |
| B05.2_b | 4 | 4 | 4 | 4 | 4 | 4 | Pole base behind the barrier, clear |
| B05.3_a | 4 | 4 | 4 | 4 | 4 | 4 | Pole base clear of the barrier legs |
| B05.3_b | 4 | 4 | 4 | 4 | 4 | 4 | Lift frame. Barrier passes in front of the pole (see bug 2) |
| safe_heroes | — | — | — | — | — | 3 | B04.6_a and B02.1_a subjects on the caption line |

## Status of the ten C3 bugs

| # | Bug | Status |
|---|---|---|
| 1 | Hero bridge primitive in close-up | **Fixed.** Bevelled pylons with finials, X-braces, portal arches, clamp-banded cables and a deck fascia, in satin gold. It no longer reads as newtonmoon_s01_t0.0. The rivet/panel normal map and edge wear were not added; the surfaces are still smooth up close (B02.3_b, B04.1_b), which is acceptable for the model-town style |
| 2 | Sign pole in the lane / colliding | **Partly fixed.** It is on the sidewalk in every city view, clear of cabs (B01.1_b) and of barriers in B05.2_b and B05.3_a. Still open: in hero_s01 and B01.1_a, the pole's base disc sits between the left barrier's front and back legs, touching the rear foot. So in the B05.3 lift, that barrier rises around the pole |
| 3 | Streaked sky | **Fixed.** Soft cumulus that flattens toward the horizon (hero_s04, B05.2_a, B01.2_a) |
| 4 | Blob junctions | **Mostly fixed.** No discs, no steps, no abutment blocks (B03.2_a, B04.5_a, B04.3_a, B04.1_a). Still open in B05.1_a: the red jam tint runs off the deck onto the junction asphalt as a translucent red wedge with a hard diagonal edge. The junction patch shows a visible seam, and lane dashes break into stubs at odd angles (also B04.1_a, B04.3_a) |
| 5 | Count board in the river / on the bridge | **Fixed as asked, but it caused a new break (bug A below).** The B04.3_a board stands on the bank, the hero_s02 lower "4" is clear of the tower, and the B04.2_a "1" is clear of the exit tower |
| 6 | B04.1_a does not frame the bridge | **Fixed.** Whole packed bridge centred in the upper two-thirds |
| 7 | Empty lower frame | **B02.3_a fixed.** **B04.6_a over-corrected (bug B below).** **B02.1_a still open:** the blurred lawn is mostly under the captions now, but the red car and the van sit on the caption line, and the HOME plate's right end enters the rail zone |
| 8 | Box office blocks | **Fixed.** Textured brick, stone and glass facades in several variants (B04.1_b, B03.3_b, map views) |
| 9 | Shortcut barriers out of scale | **Still open.** In B05.1_a the nearest barrier's legs are as long as the shortcut is wide, about 3× the height of the cars on the bridge behind it. In B05.2_a they are about 2× the height of the pink car beside them. The city barriers are about 1× cab height |
| 10 | Minor items | **B01.3_b cars: fixed. B05.1_a beige mass: gone.** Its place is now an intentional foreground car and deck, mostly under the captions. **Still open:** the windmill fragment at the bottom-left of B03.3_a, and in B05.2_a the windmill (bottom left), the barriers (both edges) and a bridge sliver (bottom right) cut by the frame. **hero_s04 water under the deck: partly fixed.** It is no longer a white slab, but it is still a flat, untextured pale silver pool next to rippled water |

## Bugs (worst first)

A. **New, caused by the bug 5 fix: the lower count board stands over the shortcut** (hero_s05 /
   B05.1_b "4", B04.2_b "1", B04.3_b "8"). Its post is on the lawn just south of the shortcut, but
   from the map camera the board's face hides the middle of the shortcut. In B04.2_b it also hides
   the teal route of "your car", the very thing that beat explains. **Fix:** slide the lower board
   about 130 px down-right, onto the lawn between the windmill and the lower bridge, so its top
   clears the shortcut's lower kerb in every map view. Then re-check hero_s02 (no shortcut) and
   B04.3_a.
B. **New, caused by the bug 7 fix: in B04.6_a the car sits under the caption.** Its wheels and both
   rings cross the caption line, and "That's even slower." is printed across the ring. **Fix:** move
   the camera so the car rises about 100–120 px and its wheels clear the safe line. The lower ring
   may run under the caption; the car must not.
C. **Shortcut barriers still out of scale** (bug 9: B05.1_a, B05.2_a). **Fix:** size them like the
   city barriers, about 1–1.2× car height, with lamps no bigger than a car's headlight cluster.
   Push the camera in if they must read bigger.
D. **B02.1_a subjects on the caption line** (bug 7 remainder). The van and red car straddle the
   safe line, and the HOME plate's right end enters the rail. **Fix:** move the camera so the cars
   rise about 150 px, letting road and bank fill the space under them. Move the HOME sign about
   60 px left.
E. **Red jam tint and junction seams** (bug 4 remainder, B05.1_a; dash stubs also in B04.1_a and
   B04.3_a). **Fix:** clip the red tint to the deck's end line. Give the junction patch the same
   UVs and tone as the road, or blend it, so no seam shows. Stop the lane dashes at a stop line
   instead of leaving angled fragments.
F. **Pole base inside the left barrier** (bug 2 remainder, hero_s01 / B01.1_a, and so the B05.3
   lift). **Fix:** move the left barrier about 0.5 m toward the lane centre, or the pole about
   0.5 m back along the sidewalk, so the base disc is clear of all four barrier feet.
G. **Edge fragments** (bug 10 remainder: B03.3_a windmill, B05.2_a windmill, barriers and bridge
   sliver). **Fix:** yaw slightly, or hide those props for that camera, so nothing is sliced at a
   frame edge.
H. **Water under the deck in hero_s04 and B04.4** (bug 10 remainder). **Fix:** use the same rippled
   water material there, or darken it under the deck shadow, so it does not read as a flat silver
   sheet.
I. **Check only:** B04.2_a has a pale white streak along the loop's inner lane just before the upper
   bridge. It is probably a specular glint from the new junction asphalt. Dull it if it shows in
   motion.

## Taste points

None re-opened; C3's six taste points stay with the user.

## Accepted by the user / earlier bugs still open

- No `accepted.md`.
- Still open from C3: bugs 2, 4, 7, 9 and 10, as partial remainders (D–H above).
- New: A and B.

## Single weakest thing

Bug A: in the three map frames that carry the argument (B04.2_b "now every driver crosses both",
B04.3_b, hero_s05), the board meant to count the cars covers the shortcut those cars are
choosing.
