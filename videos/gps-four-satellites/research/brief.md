# Brief: How GPS finds you with four satellites

**Audience.** Curious general public; high-school math (distance = speed × time, spheres, "solve
for an unknown"). Vertical Short, target ~120 s (cap 170 s). Scope: GPS (the US system); other
systems (Galileo, GLONASS, BeiDou) work the same way and get at most a passing mention.

## What they already know
- Their phone shows a blue dot, even in airplane mode, with no signal bars.
- "Satellites" are involved, and probably "triangulation" (a word they've heard, often wrongly).
- Light/radio is fast; distance = speed × time.
- Many assume the phone talks *to* the satellites, or that three satellites would be enough.

## What they can explain afterwards
"Every GPS satellite is a flying atomic clock that keeps shouting 'it's this time, I'm here'. My
phone hears when each shout arrives; the delay times the speed of light is how far away that
satellite is. One distance puts me on a giant sphere, two on a circle, three on two points. But my
phone's clock is cheap, and one millionth of a second off is 300 metres. So it uses a fourth
satellite: it nudges its clock until all four spheres meet in one point. That point is me, and
the nudge tells my phone the exact time."

## Core intuition (one sentence)
Four unknowns (where you are in 3D, plus how wrong your clock is) need four measurements; the
fourth satellite is there to fix *time*, and fixing time is what fixes *place*.

## The aha (one image, fits 9:16)
Earth's curve at the bottom of the frame, four satellites high in the black sky above. Around each
one a translucent sphere at true scale (each bigger than Earth). With the phone's clock slightly
off the four shells *almost* meet: a small gap triangle on the ground. A clock dial on screen
turns, all four shells swell together by the same amount, and the gap shrinks to a single
point: a pin drops on the ground, the clock reads the right time. Top-to-bottom: signals fall from
the satellites at the top to you at the bottom.

## Misconceptions
| Misconception | How the video handles it |
|---|---|
| "My phone sends a signal to the satellites." | GPS is one-way, receive-only; the phone only listens (that's why it works in airplane mode and for unlimited users). Stated in S1/S2 (G4). |
| "GPS uses triangulation (angles)." | It measures distances, not angles: trilateration, spheres. Never say "triangulation". |
| "Three satellites are enough; four is just redundancy." | Three would be enough with a perfect clock; the fourth solves the receiver clock offset (C2, C4). The video's spine. |
| "The satellites know where you are / track you." | They don't know you exist; your phone does all the maths (G4). |
| "Your phone has an accurate clock." | Its quartz clock drifts; after the fix it gets atomic-grade time as a by-product (C2). |
| "The fourth satellite is the Earth's surface." | Some receivers can use known altitude for a 2D fix, but the honest answer is the clock (C3 note). Not shown. |
| "Without relativity GPS would be 10 km off per day." | Only as the careful version: clocks drift 38 µs/day, i.e. ~11 km of light-travel each day (C5, C6). |
| "Two points from three spheres: one is in space, ignore it." | True picture, but we say the second point is far off (out in space), not that receivers literally do this step by step (C3). |

## Angle options

1. **"The fourth satellite is a clock" (recommended).** Hook (≈6 s): blue dot on a dark planet;
   "Three satellites should be enough to find you. Your phone uses four. The fourth one isn't
   looking for *where* you are. It's fixing *when*." Steps: satellites = atomic clocks shouting
   time + position, phone only listens (12 s) → delay × light speed = distance; one distance = a
   sphere (18 s) → two spheres = circle, three = two points, one is out in space (18 s) → the
   catch: the phone's quartz clock, 1 µs = 300 m, the three spheres meet in the wrong place and
   you can't even tell (18 s) → the payoff: the fourth sphere misses; slide the clock, all four
   swell together until they meet in one point; four unknowns, four satellites; you get atomic
   time for free (28 s) → coda: even the satellites' clocks need fixing, Einstein, 38 µs a day (14
   s) → sting/loop (4 s). **≈ 118 s.** Answers the title's "why four" truthfully, has a hook
   question and a real reveal, a strong how (spheres) and why (clock) section, and a 9:16 aha.
   Risk: the 3D sphere geometry must stay readable on a phone; keep true scale and move the camera.
2. **"You live on a sphere's edge."** Pure trilateration: one, two, three spheres, Earth as the
   tie-breaker, ≈ 60 s. Simple and visual, but it answers "why four" with a hand-wave ("for
   accuracy") or a half-truth (Earth as the fourth sphere), so the title would oversell it.
3. **"GPS is a relativity experiment in your pocket."** Hook on Einstein: satellite clocks gain
   38 µs a day; then work back to how the clocks give position. ≈ 100 s. Catchy, but the title asks
   about four satellites, and the relativity numbers carry more caveats (C6) than the geometry;
   the four-satellite logic gets squeezed. Better as a follow-up Short.

**Recommendation: angle 1.** It is the only angle whose payoff *is* the title: three spheres for
place, a fourth for time. Relativity stays as a short, accurate coda that rewards viewers who
stayed.

## Fact status
All 13 claims in `facts.yaml` are verified against sources opened this session (`sources.md`, 24
rows); every number and the sphere geometry are recomputed in `checks.py` (17/17 PASS, including a
numeric 4-satellite solve on the video's own world model). Corrections from checking: say "about
thirty" satellites (31 is a 2023 count); say "cheap clock", not "quartz" (unsourced); relativity as
"about 45 / 7 / 38 µs a day"; never "your blue dot would drift 10 km a day" (a common offset is
absorbed by the receiver clock; Ashby's "over 11 km of error per day" framing only); three spheres
are the ideal-clock picture, then the clock breaks it (Wikipedia calls the bare three-sphere story
"sometimes incorrectly said").
