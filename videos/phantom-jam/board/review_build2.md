# Review · phantom-jam Build draft (round 2 of 2: fixes only)

VERDICT: **FAIL**. Four of the eight round-1 bugs are fixed: the blank transitions, the camera
passing through the board, the cut-off boards, and most of the s02 hold. Three are only partly
fixed: B05.4, the frozen stretches and the top-down jam. The cockpit is unchanged and still reads
as a placeholder slab, and the count board still stands in two different places.

Frames judged: `build/sheets/s01_hook.png` … `s08_end.png` (17:34–17:35), which match
`build/draft/*.mp4` (17:17–17:34), plus `s05_end.png` (s05 29–37 s at 2 fps). At each round-1
problem point I also pulled frames straight from `build/draft/*.mp4` at 0.25–0.5 s steps, a full
540×960 frame of the cockpit and of B05.4, and the measured picture change over 1 s windows per
scene. Not judged: the older `s0*_1.png` / `s0*_2.png` (14:57–15:05). Step 0 skipped: this is the
build stage.

## Yardstick (from library/bar, unchanged from round 1)

1. Frame 0 shows the payoff object, big and lit (perlin_t000, survivorship_t002).
2. A new physical event every 0.5–1.5 s, done by the props (survivorship_t004, honestmap_t010,
   honestmap_t060 strips). The fail strips hold one picture for 4 s (oceanwaves_t022/t052).
3. Counting uses countable objects plus an in-world number (honestmap_t010).
4. Finished models in a designed world. Flat slabs standing in for objects fail (newtonmoon_s01_*).
5. Readable light with grounding shadows (airlift_lake, perlin_t100).
6. Props carry the idea. Lettering lives in the world, with no boxes (honestmap_t105, survivorship_t008).
7. The hero is whole and big on a phone, and the beat's one subject is never a few pixels or
   under the caption box.

## Scores (round-1 score in brackets where it changed)

Light is the user's waiver (accepted.md, "Stadium look"): it is shown, not counted.

| Scene | Models | Surfaces | Light (waived) | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| S01 hook | 4 | 4 | (3) | 4 | 4 | 4 | 4 | survivorship_t004 strip | none |
| S02 circle | 4 | 4 | (3) | 4 | 4 [3] | 4 [2] | 4 [3] | honestmap_t010 strip (board 5→20→25) | none |
| S03 more | 3 | 4 | (3) | 4 | 4 | 3 | 4 [3] | honestmap_t010 (board 25→28→30) | newtonmoon_s01_t0.0 (cockpit slab) |
| S04 jam | 4 | 4 | (3) | 4 | 4 [3] | 4 [3] | 3 [2] | survivorship_t005 (queue close-up) | none |
| S05 why | 4 | 4 | (3) | 4 | 3 [4] | 3 [2] | 3 [2] | honestmap_t080 (gold strip grows) | oceanwaves_t022 strip (30–32.5 s) |
| S06 drivers | 3 | 3 | (3) | 4 | 4 | 3 [2] | 4 [3] | honestmap_t105 (LED replay) | newtonmoon_s01_t0.0 (cockpit slab) |
| S07 road | 3 | 3 | (3) | 3 | 4 | 3 | 4 [3] | honestmap_t015 (designed world) | oceanwaves_t022 strip (6.5–10.5 s) |
| S08 end | 4 | 4 | (3) | 4 | 4 | 4 | 4 [3] | perlin_t000 strip | none |

S05 Explanatory drops to 3 because B05.4 can now be read, but it shows the 25-car tap as a faint
smudge (bug 1).

## Round-1 bugs: status

| # | Round-1 bug | Status |
|---|---|---|
| 1 | B05.4 tipping point can't be seen | **Partly fixed**, still a bug (below) |
| 2 | Frozen stretches | **Partly fixed**: s02 and s05 3–6.75 fixed. s03, s06 and s07 still hold (below) |
| 3 | Top-down jam unreadable | **Mostly fixed**: a push-in at s04 10.5–11 s ends on a readable knot of lamp-lit cars at mid-frame (11–13 s), and the arrows stay thin. The full-bowl top view (8.5–10.5 s) still shows a tiny knot. That is acceptable as a 2 s set-up |
| 4 | Blank frames in transitions | **Fixed**: s07 cuts from the board to the highway at 2.0 s, and s03 and s06 open on the subject with no grass-only frames |
| 5 | Camera passes through the LED board | **Fixed**: the push stops in front of the board (s06 9.25–14 s), and s07 0–1.75 s holds it whole |
| 6 | Boards cut by the frame, rule unreadable | **Fixed**: CARS 5/20/25 is whole (s02 10–12 s), "DRIVE SAFELY · 30" is whole and readable for about 1.3 s (s02 12.5–13.75 s, again at s03 1.0 s), and the counts are whole in s03 1–3 s and s08 |
| 7 | The cockpit is a flat slab | **Not fixed** (below) |
| 8 | The board moves, and its shadow reads as a hole | **Half fixed**: the board is gone from the top-down view, so there is no pit. It still stands in two places (below) |

## Bugs still open (worst first)

1. **The cockpit is still a flat slab** (s03 8–14 s, s04 0–1.5 s, s06 0.5–2.9 s and 6.5–9 s:
   about 12 s on screen in all). In the full 540×960 frame (s06 6.5 s), the lower 35 % is still
   one flat brown plane with a lighter flat plank across it. The steering wheel is a plain dark
   arc with no rim detail or spokes. The new "binnacle" is four flat boards framing the
   speedometer like a picture frame. There are no A-pillars, no bonnet edge, no grain and no
   shading. Next to the modelled cars outside, this is the newtonmoon_s01 failure (flat stand-in
   geometry). Fix (as in round 1): model the car's front. That means the bonnet line through the
   windscreen, A-pillars rising out of the frame edges, a curved, shaded dash top with grain, a
   wheel rim with spokes and a hub, and a rounded hood over the dial. The dash card can stay
   clipped to the dash.
2. **B05.4 is readable now, but the "dies out" half is still missing** (s05 29–37 s). This is
   better: one third of the ring in a 3/4 view with the board whole, the cars about 100 px long,
   and the count running 20 → 25 → 26 → 30. What remains:
   - "Below a certain number of cars, a tap on the brakes dies out" (30.4–33.2 s). The only sign
     of the tap is a faint pink patch under one car at 32.5–33.0 s, at the very end of the
     phrase. It has no visible lamp glow and no car closing up behind it. From 30.0 to 32.5 s
     nothing new happens: the measured 1 s change stays at about 2 (the oceanwaves_t022 level).
   - "Past it, the same tap grows into a jam" (33.7–36.3 s). The red floods the visible lane in
     about 0.5 s (34.5 → 35.0 s), and the cars keep the same even gaps inside it. It reads as
     "the lane turned red", not as cars closing up and stopping, one after another.
   - Composition: the lane and cars sit at 60–72 % of the frame height. That puts the wheels and
     the lane's lower edge under the caption box (70–78 %). The middle 40 % of the frame is
     empty grass.

   Fix: tilt or lower the camera so the lane sits at 45–60 % height with the board still in
   frame. At 25: on "a tap on the brakes" (about 30.5 s), one car's lamps glow and its pool lights
   up. The car behind closes up visibly and then the gap reopens, all within about 1.5 s. At 30:
   the same tap, then the red spreads backward car by car over about 1.5–2 s, with the cars
   bunching as it reaches them.
3. **Frozen stretches still open.** Cuts now break up the long holds, but several shots still
   run 2.5–4 s with no new event, and their lines aren't acted:
   - s06 0.5–9 s: three shots of 2.4–3.5 s each (cockpit / the blue car from outside / cockpit).
     "Someone always taps the brakes a little" (6.3–8.6 s) plays over a still cockpit. The only
     lamp flick is one car of a few pixels at the far left at about 9.0 s, after the line.
     Fix: on that line, the car ahead's lamps flick and the needle dips, as in s03 13 s, which
     works.
   - s07 6.5–10.5 s: "7:50" with only a camera push-in. "Just a few more cars pushed it over the
     edge" shows nothing being pushed. The clock ticking 7:40 → 7:43 → 7:47 → 7:50 (5–6.5 s) is a
     good new event, but it ends before this line. Fix: on "few more cars", a handful of cars
     merge in from the ramp or the edge and the red spreads back across the lanes.
   - s03 5.0–7.5 s: the blue car from the side, tracked, for 2.5 s. "Just a little less space in
     front of everyone" is not shown. Fix: show the gap ahead shrinking (the metre ticks are
     already painted on the lane).
   - Not listed in round 1, same defect: s05 8.5–11.0 s (the blue car's rear for 2.5 s, "When
     the car ahead slows down …": the slowing car is a red speck at the left edge) and s05
     14.0–16.5 s (the gold strip from behind, about 2.5 s unchanged, "You ease off gently, and the
     slowdown fades out": nothing eases off or fades).
4. **The count board stands in two places** (round-1 bug 8). In the low shots it is on the
   warning track beside GATE 3, outside the ring (s02 10–13 s, s03 1–3 s, s08). In the high
   shots it stands on the infield grass inside the ring, with the far lane's cars passing behind
   its legs (s01 8–8.5 s, very clear; s01 9–12 s; s05 29–37 s; s06 0 s). Fix: place the board
   once, on the warning track, and frame the high shots so it shows there. Or put a second board
   on the infield that clearly belongs there (its own base or plinth), not the same board moving.

### Small things the fixes brought in

5. s04 7.5–8.0 s: during the move into the top view, the red knot sits at the right edge
   (x ≈ 85–100 %), under the button rail. Fix: start the move with the knot left of x ≈ 80 %.
6. s05 36.5–37.4 s: a dark, blurred blob drifts in at the bottom left, with two white guide
   lines. It reads as dirt on the lens. Fix: remove that shadow decal or keep it out of the frame
   on the last move.
7. s08 0.0–0.25 s: during the dissolve, a jagged red splat shape lies on the highway lane at the
   left (the brake pools). For a quarter second it reads as spilled paint. Fix: fade the pools
   out before the dissolve, or match the knot's shape.

## Taste points

1. **New: the blue-grey vignette in the cockpit** (s03 9.5–11.5 s and 13–13.5 s). A cold haze
   closes in from the edges and lifts again. It works as a "thinking" cue, but it can also read
   as lens fog or a render fault.
   - a) Keep as is. No effort.
   - b) Make it a neutral dark vignette, timed to the question ("Does it get a little slower …").
     Small effort.
   - c) Drop it and let the needle and the brake lamps carry the beat. No effort.
2. **The red lane band** (carried over, still the user's call). In B05.4 it now floods the whole
   visible lane at once (see bug 2).
   - a) Keep: very legible and consistent with the approved hook.
   - b) Feather the back edge and lower the saturation. Small effort.
   - c) In close shots, use only lamp glow and a pool per braking car. Keep the band for the high
     shots, and grow it car by car there. Small effort.
3. **The highway world (S07) and the stands** (carried over, unchanged). Same options as round 1:
   keep / add the braess fields, trees and verge / frame tighter (S07); keep / masts or a roof lip
   / lower the pitch (stands).

## Accepted by the user (seen, not counted) and earlier bugs still open

- Accepted: the bright, light look with no darker key (accepted.md); stands at 35–45 % of the
  frame; the braess hatches; the grey-on-grey palette; the plain S07 field corner. All seen and
  none counted.
- Still open from round 1: bug 7 (cockpit), partly bugs 1, 2 and 8, and the review_toy_motion2
  leftover (the nose dip on braking is still not visible at phone size, s04 ≈ 2–3 s).
- This was the second and last round (two-round cap). What remains goes to the user.

## Single weakest thing

The cockpit. It is on screen for about 12 s across S03, S04 and S06 and was not changed in
substance. Flat brown planes with a picture-frame dial housing sit next to modelled cars, which is
exactly the placeholder look the user rejected in newton-moon.

## Opening check (advisory)

Not run: the skill only runs it for stage C (motion preview) and stage E (final).
