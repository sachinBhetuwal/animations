# Review C2 · phantom-jam hero stills, round 2 (fix check against review_c1.md)

VERDICT: **FAIL**. Two of the ten round-1 bugs are fully fixed: the s02 line and the s03 caption
position. Six are part-fixed and two are not fixed. The stadium floor still reads as flat grey with
no visible contact shadows, s05 still cannot count "two metres", and s08 now has a clipped,
unreadable LED count at its top edge.

Scope: round 2 checks only the fixes for review_c1's bugs. Taste points go to the user, so none are
added here. The yardstick is review_c1's seven traits; I re-checked it against perlin_t100 (pass)
and newtonmoon_s01_t0.0 (fail). Motion: not applicable (stills). Opening check: not run (no motion
preview video).

## Scores (re-scored on the new frames)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | vs C1 |
|---|---|---|---|---|---|---|---|
| hero_s01 | 3 | 2 | 3 | 3 | 4 | 3 | light +1, phone +1 |
| hero_s02 | 3 | 2 | 3 | 3 | 4 | 3 | light +1, explanatory +1 |
| hero_s03 | 3 | 2 | 3 | 3 | 4 | 4 | light +1, phone +1 |
| hero_s04 | 3 | 2 | 3 | 3 | 4 | 3 | = |
| hero_s05 | 3 | 2 | 3 | 3 | 3 | 3 | light +1, explanatory +1, phone +1 |
| hero_s06 | 3 | 3 | 2 | 3 | 4 | 3 | models +1, surfaces +1, phone +1 |
| hero_s07 | 3 | 2 | 3 | 3 | 4 | 3 | environment +1 |
| hero_s08 | 2 | 2 | 2 | 3 | 3 | 2 | environment +1 |

No axis reaches 4 on Surfaces in any frame, so this cannot be a PASS.

## Status of review_c1's bugs (worst open first)

1. **Contact shadows (C1 #1): OPEN, faint at most.** At phone size, no car in s01–s05 or s08 shows
   darkening where its tyres or body meet the floor. Each car is grounded only by its mirror
   reflection. Sampling the floor right at the tyre edge gives a 0–20 % dip (s03 orange car: 98 vs
   106 a few px further out). That cannot be seen. The s08 gate queue is the worst: the five cars
   look set onto the slab. **Fix:** make the contact decal darker and tighter (core under the
   wheelbase at 50–60 % darkness, a falloff of about 0.3 m past the body), plus a hard dark patch
   under each tyre. Check it in s03 and s08 at 360 px wide.
2. **Flat stadium surfaces (C1 #2): PART-FIXED.** The seats are now individual seat backs with
   aisles (s05, s08), which is better. The floor now shows faint joint lines (s02, diagonals), but at
   phone size it is still one even grey: no scuffs, stains or tyre marks can be seen in any frame.
   The wall band is still plain navy with a gold trim line and no padding or ads. **Fix:** as in C1:
   a concrete albedo and roughness map with visible stains and tyre scuffs near the lane (the
   strongest within 10 m of the camera), and texture or panels on the wall band.
3. **s05 counting (C1 #4): PART-FIXED.** The ghost no longer crosses the orange car (fixed). Still
   open:
   - There are still two gold areas: a saturated strip (about px 370–650, 1050–1170) and a pale tan
     rectangle under the ghost up to the next car (about px 530–790, 860–1060).
   - The ghost draws all its back edges, so it reads as two stacked translucent cars at slightly
     different angles (about px 290–670, 850–1140).
   - The frame is still an oblique with the orange car cut by the left edge, not the planned GAP_SIDE
     profile. The ticks along the inner line cannot be counted against the strip.

   Falls short of honestmap_t080. **Fix:** GAP_SIDE as planned (profile, both cars whole, about
   90 % of the width). Keep one gold strip spanning exactly two ticks. Render the ghost with
   back-face culling, or as one fresnel shell, so it reads as one car.
4. **s08 gate end (C1 #7): PART-FIXED, with a new clip.** Five cars are now queued (fixed), and the
   gate is framed larger. New: the LED board is cut by the frame's top edge. Only the bottoms of
   some amber digits show (about px 620–1080, 0–20), so the count cannot be read, and a clipped
   object is worse than none. The floor is still about 45 % of the frame (px 1050–1920). A grey
   fragment of a passing car is still clipped in the bottom-right corner (about px 1040–1080,
   1880–1920). **Fix:** tilt or raise the camera until the whole LED line "CARS 25" sits in TOP,
   which also cuts the floor share. Let the ring car either pass fully or stay out of frame.
5. **Primitive props (C1 #3): PART-FIXED.**
   - Floodlights: none are in frame in any hero, so the white boxes are gone from these stills.
   - Gate (s08): the amber cube is now a domed lamp (fixed). The gate is still grey box beams over
     a plain glowing opening, with no door frame, roll-up door or stencilled lettering. It reads as
     a concrete underpass.
   - Board (s06): the black underside slab is still there and is the biggest open part (next item).

   **Fix:** as in C1 for the gate: a door frame, a roll-up door raised in its housing, and
   stencilled lettering ("GATE 3" or similar).
6. **s06 board (C1 #8): PART-FIXED.** The face now fills about 88 % of the width (fixed), and
   "RUN 1 · 25" / "RUN 2 · 30" have the separator (fixed). Still open:
   - The grey stray block between the rows is still there (about px 465–532, 718–742).
   - About 20 % of the frame (px 1290–1650) is still a solid black underside with no light or
     texture.
   - New and minor: bright white diagonal bars in the top-right corner (about px 820–1080, 0–270)
     read as stray white sticks, not as roof truss.

   **Fix:** delete the block. Light or texture the underside (a panel grid, rim-lit edges), or
   frame it out. Dim those roof members to match the rest of the lattice.
7. **s01 hook framing (C1 #6): PART-FIXED.** The LED "CARS 30" ribbon is now in TOP (fixed). The
   caption has moved off the rear lamps, but it now sits on the nearest car's front wheel and sill
   (about px 60–500, 1430–1560). Still open:
   - That car is still cut by the left edge.
   - The gate mouth (planned at px ~250, 760) is not in frame; that spot is seats.
   - The dome and stands still take about 42 % of the height (px 0–800), against the ≤ 25 % asked
     for.

   **Fix:** HOOK_LOW as written: the gate upper left, and the halted car whole at about px
   (720, 1150), above the caption.
8. **s07 ground (C1 #9): PART-FIXED.** The grass now has faint mottling, but the bottom-right wedge
   (about 35 % of the frame) is still a flat green plane, and the top ~38 % is now empty sky. There
   is no on-ramp, fence or verge detail, and the jam is a diagonal band of about 30 % of the frame.
   **Fix:** lower the camera's tilt or move it toward the road so the jam fills more of the frame.
   Add the on-ramp on the left, a fence line and verge texture.
9. **Mirrors (C1 #10, second half): NOT FIXED.** The side mirrors are still balls on stalks: orange
   ones on the s03 hero car (about px 545, 965 and 895, 965), grey ones in s01, s04 and s05. They
   are most visible in s03, the close-up of "you". **Fix:** model mirror housings (a flattened
   wedge with a dark glass face) on short arms at the A-pillar base.

### Fixed

- **C1 #5, s02 slowdown line:** it now fades from red to transparent. There is no black or brown
  tail.
- **C1 #10, s03 caption position:** the orange car was raised. The caption now sits on its
  reflection, not on its lamps or plate.

## Taste points

None added in round 2. C1's three taste points (car asset level, the stands' share of the frame,
palette) go to the user as stated in review_c1.md.

## Accepted by the user / earlier bugs

- `accepted.md`: none exists, so nothing is waived.
- Earlier bugs still open: C1 #1, #2, #3, #4, #6, #7, #8, #9 and the mirror half of #10 (see
  above).

## Single weakest thing

s05, the beat that carries the video's "why": the viewer still cannot count two metres. There are
two gold areas and a doubled ghost, and the frame is oblique, so the explanatory prop does not do
its verb.
