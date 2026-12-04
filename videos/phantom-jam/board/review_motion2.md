# Review · phantom-jam hook motion preview (Gate C, motion strip 1), round 2: fix check

VERDICT: **FAIL**. Two of the three fixed bugs have landed: the halted car is whole and clear of the rail, and ring cars pass the lens from frame 0. Two points are still open. The light is one flat grey fill, which breaks the user's written lighting rule and is not in accepted.md. The five gate cars are never all in frame, so "five" is carried only by the LED count.

This is round 2 of 2 (cap reached). The open points go to the user.

Frames judged: `board/motion_strip_1.png` (22 frames, 0.25 s apart, 0–5.25 s, captioned), and
full-res frames from `build/motion_preview.mp4` at 0.0, 0.7, 1.4, 3.0, 3.6 and 4.2 s. The plan
was checked against shots.yaml B01.1 only (`intent`, `motion`, `camera`).

## Yardstick (from library/bar)

1. Frame 0 already shows the payoff object, big and lit (perlin_t000, survivorship_t002).
2. A new physical event every 0.5–1 s (survivorship_t004 and honestmap_t010 strips). The fail
   strips hold one picture for 4 s (oceanwaves_t022/t052).
3. Counting is done with countable objects plus an in-world number (honestmap_t010: tiles + "8", "14").
4. Hero objects are real, detailed models with material character (riveted bomber, varnished
   canoe). Primitive stand-ins fail (newtonmoon_s01_*).
5. Directional light with depth: a key light, shaded sides and cast shadows that sit things on
   the ground, near/far fall-off (airlift_lake, perlin_t100, survivorship_t002).
6. The idea is done by solid props, and lettering lives in the world with no boxes (honestmap_t105,
   survivorship_t008).
7. The hero is whole and big on a phone, clear of the caption line and the button rail.

## Scores

| Frames | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| 0–1.0 s (gate column, count 25–28, car at the lens) | 4* | 4* | 3 | 4 | 4 | 5 | 3 | honestmap_t010 strip (count with objects) | none (no longer the oceanwaves hold) |
| 1.0–3.0 s (merge, count 29–30, ring flow) | 4* | 4* | 3 | 4 | 5 | 5 | 4 | survivorship_t004 strip | none |
| 3.0–4.0 s (brake wave) | 4* | 4* | 3 | 4 | 5 | 5 | 4 | survivorship_t004 strip | none |
| 4.0–5.25 s (halt, hold) | 4* | 4* | 3 | 4 | 4 | 4 | 4 | survivorship_t008 (the "stop" lands whole) | none |

\* With accepted.md applied: the Braess hatch cars, the stands' share (about 40 %) and the
grey-on-grey palette are waived.

## Bugs (worst first)

1. **Flat light: one even grey fill with no key and no cast shadows** (all frames; round-1 #4,
   not changed). The cars have no lit side and no shaded side. They sit on contact decals only
   and cast no directional shadow. The stands, the floor and the cars are equally bright from
   the top of the frame to the bottom. This falls short of airlift_lake and perlin_t100. It
   breaks the user's written rule (visual-quality-bar, "Lighting", 2026-11-28): "flat high fill
   was the fault; a low warm key with long, crisp shadows and weak fill fixed it".
   The author says this is the approved Gate C look. The frames do match the approved
   `hero_s01.png` exactly: same fill, same lack of shadows. But accepted.md lists the cars, the
   stands' share, the grey palette, the S01 gate and the S07 field. It does not list the light, and
   "grey-on-grey palette" is about colour, not light. Under the review rules this stays open.
   **Fix (author):** use one floodlight bank as a low, warm-white raking key from one side, and
   halve the fill. Let the upper stands fall about a stop darker. Give each car a directional
   cast shadow (a stretched dark decal along the key is fine) and a specular streak on the roof.
   **Or (user):** if approving the stills was meant to cover the light, add one line to
   accepted.md ("flat stadium fill light accepted") and this bug closes.
2. **The five gate cars are never countable** (0–1.5 s; round-1 #3, only partly fixed). The cars
   now move as one column, which is better. But at frame 0 three are already out on the apron:
   in a 720-wide frame they sit at about x 0–120 (cut by the left edge), 190–300 and 340–450.
   The gate mouth is black and empty from the first frame, so no car is ever seen coming *through*
   the gate. No frame shows five cars at once. The word is "five", and the board ticks 25 → 30
   with no five objects to match it. This falls short of honestmap_t010, where the counted things
   are all visible as the number climbs. It also weakens frame 0 (phone comp. 3): the only big
   object is a passing ring car at the right edge, under the button rail and next to the caption
   box (x about 500–720, y 0.70–0.87 H), while the gate cars are small.
   **Fix:** start the column 1–2 car lengths further back. Frame 0 should then show the first car
   just nosing out of the lit mouth with the other four queued behind it, all inside x 0.1–0.8 W.
   Let the count tick as each car crosses the gate line, as the plan says: "one per car through
   the gate". This keeps the 25 → 30 by about 1.5 s timing. It is a small change to the sim's
   start offset.

## Taste points (carried from round 1, still applicable)

1. **The red floor streaks.** In the halt (3.75–5.25 s), each braking car throws a long red
   smear down and to the right toward the lens, plus a thin red line along the inner lane edge.
   At phone size the nearest smear reads partly as paint or a light beam on the floor rather than
   a reflection.
   - a) Keep as is: a strong "red = stopped" signal at no cost.
   - b) Shorten each pool to about one car length and soften its far end. It reads as glow on a
     glossy floor. Small change.
   - c) Make the streak grow car by car with the lamps and fade toward the camera, so the red
     visibly travels back. Medium effort.
2. **Brake wave speed.** The lamps go from the far cars to the nearest within about 0.25–0.5 s
   (strip panels 15 → 16), so "car to car" can blur into "all at once".
   - a) Keep: punchy, and it lands on "stopped".
   - b) Stretch it to about 1.0 s so each car's lamps and nose-dip come one after another. Clearer,
     at a small timing change, and it shortens the end hold (now about 1.3 s inside the beat) to
     about 0.8 s.

## Accepted by the user (seen, not counted)

- Braess hatch cars: shown no worse than in the stills.
- Stands take about 40 % of the height (accepted range 35–45 %).
- Grey-on-grey palette.
- S01 still: gate at the right edge, five cars left to the motion preview. In motion the gate is
  well in frame from 0 to about 2.5 s.

## Earlier bugs (review_motion1)

- #1 Halted car clipped at the right edge, under the rail: **FIXED.** At 4.2–5.25 s the nearest
  car is whole at about x 270–570 / 720, left of the rail line (587). Its lamps sit at about
  0.62 H, above the caption, and the caption no longer covers it.
- #2 Empty lane and small subject at 0–1.25 s: **MOSTLY FIXED.** A ring car crosses near the lens
  from frame 0. The count ticks every 0.25 s, so 0.5 s and 1.0 s now show something new. Still
  left: at frame 0 the lane up the arc is empty, and the passing car sits under the rail. This is
  folded into bug 2.
- #3 Five gate cars not countable: **PARTLY FIXED**, so still open as bug 2.
- #4 Flat light: **OPEN** as bug 1 (not changed on purpose, and not in accepted.md).

## Single weakest thing

The light. Every frame is one even grey with no key and no cast shadows, so the stadium, the
cars and the floor all sit at the same value. The red brake glow is the only thing that separates
anything.

## Opening check (advisory)

Answers as first written, from the 6 s phone sheet with the caption band cropped off, before
reading anything else:

1. Question: "What happens when the count of cars driving round a stadium goes from 25 to 30?
   They all end up braking." Only partly clear.
2. Subject: cars on an indoor stadium track. It is not obvious at once in the first frame. The
   cars are small near a gate in the middle distance, and the stands and the LED ribbon take most
   of the picture.
3. Nothing visibly new from 4.0 s to 6.0 s (brake lights on, the same picture). 2.0–2.5 s is weak
   too: the count holds at 30 and the cars only slide along.

Script, first section VO: "Scientists in Japan added five cars to a circle, and the traffic
stopped." My question 1 is a **partial match**. "Cars added" (25 → 30) and "stopped" both read.
"Five cars" and "a circle" do not read from the pictures in the first second.
