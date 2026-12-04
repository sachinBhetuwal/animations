# Review · phantom-jam hook motion preview (Gate C, motion strip 1)

VERDICT: **FAIL**. The motion itself is close to the bar: the five cars roll out, the LED count
ticks 25 → 30 and a brake wave runs back car to car. Two scores sit below 4. The stopped car, the
punch of the beat, ends cut off by the right edge under the button rail. The light is still one
flat grey fill with no key and no cast shadows.

Frames judged: `board/motion_strip_1.png` (22 frames at 0.25 s, 0–5.25 s) plus full-res frames I
pulled from `build/motion_preview.mp4` and `motion_preview_captioned.mp4` at 0, 1.5, 1.75, 2.5,
3.0, 4.0, 4.5 and 5.0 s, and a 0.1 s strip of 2.9–4.0 s. Planned content checked against
shots.yaml B01.1 (`intent`, `motion`, `camera`) only.

## Yardstick (from library/bar)

1. Frame 0 already shows the payoff object, big and lit (perlin_t000, survivorship_t002), not a
   wide empty set.
2. A new physical event every 0.5–1 s from frame 0 (survivorship_t004 strip, honestmap_t010
   strip); fail strips keep one picture for 4 s (oceanwaves_t022/t052).
3. Counting is done with objects plus an in-world number (honestmap_t010: tiles + "8", "14").
4. Hero objects are real, detailed models with material character (riveted, painted bomber;
   wood-grain desk; glass cylinder). Primitive stand-ins fail (newtonmoon_s01_*).
5. Directional light with depth: a key, shading and shadows that sit things on the ground, and
   near/far separation (airlift_lake, perlin_t100, survivorship_t002).
6. The idea is done by solid props. Lettering lives in the world, with no boxes.
7. The hero is whole and big on a phone, clear of the caption band and the button rail.

## Scores

| Frames | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| 0–1.25 s (gate, empty lane) | 4* | 4* | 3 | 4 | 3 | 3 | 2 | honestmap_t010 strip (counter idea) | oceanwaves_t022 strip (one framing, little new) |
| 1.25–3.0 s (merge, count 26–30) | 4* | 4* | 3 | 4 | 5 | 5 | 4 | honestmap_t010 strip, survivorship_t004 strip | none |
| 3.0–4.0 s (brake wave) | 4* | 4* | 3 | 4 | 5 | 5 | 4 | survivorship_t004 strip | none |
| 4.0–5.25 s (halt, hold) | 4* | 4* | 3 | 4 | 4 | 4 | 2 | survivorship_t008 (the "stop" event) | none |

\* Scored with accepted.md applied: Braess hatch cars, the stands' share and the grey palette are
waived. Without that waiver, the cars' plain matte-white bodies and flat grey glass would score 3
on Models and Surfaces next to the riveted bomber.

What changed since the stills: the floor now carries tyre marks, joints and scuffs. The cars have
visible contact darkening. The gate has a door housing, chevrons and a "GATE 3" dot-matrix plate.
The LED ribbon count reads at phone size and is designed lettering in the world. All of that
reaches the bar.

## Bugs (worst first)

1. **The halted car ends clipped at the right edge, under the button rail** (4.0–5.25 s, about
   px 520–720 of 720 wide, y 820–1000). Its tail lamps and plate, where the brake light lands, are
   cut off by the frame edge. About 40 % of the car sits right of the rail line (x 587 / 720). The
   caption "and the traffic stopped." also sits on its front wheel and red pool. The plan asked for
   the car's right edge left of x 880/1080 at about (720, 1150). The hook's last image is
   therefore its weakest. It falls short of survivorship_t008, where the struck plate is whole and
   centred. This is C1 #6 / C2 #7 again: then it was clipped on the left, now on the right.
   **Fix:** stop the nearest car 2–3 m earlier on the lane, or pan the end of the push-in so that
   car halts whole, centred left of x 587. Its rear lamps should sit above the caption line (y < 0.68 H).
   Check the 5.0 s frame with the captioned render.
2. **Frame 0 to 1.25 s: an empty lane and a small subject.** Frame 0 shows a bare curved lane with
   tyre marks in the whole lower half. Four small cars (each about 15 % of the width) are parked in
   front of the gate. No ring car is in frame until about 1.25 s. The plan's frame 0 has "cars
   already passing the lens", "25 pearl cars flowing at speed". The board says CARS 25, but the
   picture shows 4 cars, so "a circle of cars" does not read. The cold check (below) could not name
   the subject in frame 0, and the 0.5 s and 1.0 s steps show nothing new at phone size. This falls
   short of perlin_t000 (payoff object big at frame 0) and sits close to the oceanwaves strips for
   the first second. **Fix:** offset the ring sim so a ring car is crossing near the lens at t = 0
   (blurred, as planned), with two or three more visible up the arc. Then the first frame shows
   moving traffic on a curve, and the gate is the event, not the only content.
3. **Five gate cars cannot be counted at frame 0.** Only four are visible (px ~230, 345, 425, 490
   at 720 wide); the fifth is hidden behind the jamb or in the light. They sit on the floor in
   front of the gate rather than queued in the tunnel as planned. The word is "five", and the
   count on the board does 25 → 30. **Fix:** show all five in a line inside the lit mouth (or
   four inside and the first nosing out), each separable at phone size.
4. **Flat light: one even grey fill, no key, no cast shadows** (all frames). Stands, floor and
   cars have the same brightness from top to bottom of the frame. Cars sit on soft contact decals
   only: they cast no directional shadow on the floor, their bodies have no lit and shaded sides
   or specular highlight, and there is no fall-off toward the far stands. The user's rule
   (visual-quality-bar, "Lighting", braess 2026-11-28) is "flat high fill was the fault; a low
   warm key with long, crisp shadows and weak fill fixed it". This falls short of airlift_lake
   and perlin_t100. Not in accepted.md. **Fix:** one floodlight bank as a raking key from one side
   (low elevation, warm-white). Drop the fill by about half, and let the upper stands fall a stop
   darker than the floor. Give each car a directional cast shadow on top of the contact decal,
   fakeable as a stretched dark decal along the key direction if the shadow map cannot reach.
   Add a specular streak on the car roofs. Keep the red brake glow as the brightest saturated
   thing in frame.

## Taste points

1. **The red slowdown line on the floor.** By 3.75 s, one continuous bright red stripe runs
   along the inner lane edge under the whole queue, plus pools. At phone size it reads partly as
   a red painted line rather than light spilling from the brakes.
   - a) Keep as is: very legible "the red runs back" signal, no effort.
   - b) Pools only (one per braking car) with the stripe dropped. It reads more as light, the
     wave is carried by the lamps firing in turn, and it is a small change.
   - c) Keep the stripe but let it grow from the front car backwards in step with the lamps and
     fade toward the camera. This keeps the signal and makes it travel visibly, at medium effort.
2. **Brake wave speed.** The lamps fire from the far car to the near one within about 0.6 s
   (3.2–3.8 s at 0.1 s steps). Watched at full speed, "car to car" can blur into "all at once".
   - a) Keep: punchy, matches "stopped".
   - b) Stretch to about 1.0 s, so each car's lamps and nose-dip land one after another. This is
     clearer, costs about 0.4 s of hold, and is a small sim and timing change.
3. **Car paint and glass** (only if the user wants to revisit the accepted hatches). The bodies
   are matte pearl with no highlights and the glass is flat grey.
   - a) Keep (accepted).
   - b) Clear-coat specular plus an environment reflection on the glass. Same models, lower
     effort, and much more "real car" at the 1.5 s close pass.

## Accepted by the user (seen, not counted)

- Braess hatch cars: shown no worse than in the stills (wedge mirrors now present).
- Stands take about 40 % of the height in every frame (accepted range 35–45 %).
- Grey-on-grey palette.
- S01 still: the gate only at the right edge, the five cars carried by the motion preview. In
  motion the gate is properly in frame from 0 to 2.5 s.

## Earlier bugs (review_c1 / review_c2)

- C2 #1 contact shadows: **fixed** (darkening under tyres visible at phone size).
- C2 #2 flat floor: **fixed** for the floor (tyre arcs, joints, scuffs). The wall now has panels
  and a blue stripe.
- C2 #5 gate: **fixed** (housing, chevrons, "GATE 3" plate, warm lit interior).
- C2 #7 hook framing: **still open**, the halted car is still cut by an edge (bug 1 above). The
  gate mouth is now in frame.
- C2 #9 mirrors: **fixed** as far as visible (wedge housings on the close car at 1.5 s).

## Single weakest thing

The last 1.3 s: the hook ends on a car cut in half by the frame edge, under the button rail.

## Opening check (advisory)

Answers as first written, from the 6 s phone sheet with the caption band cropped off, before
reading anything else:

1. Question: "Something about cars entering a stadium track one by one, a counter going 25 to 30,
   and then they all brake? Why does a ring of 30 cars stop?" I could only partly tell.
2. Subject: cars on an indoor stadium track. It is not obvious at once in the first frame: the
   cars are small, near a gate in the middle distance, and the stands and the empty lane dominate.
3. Nothing visibly new at 0.5 s and 1.0 s (cars at the gate barely move, the count stays at 25).
   Nothing new from 4.0 s to 5.5 s (brake lights on, the same picture).

Script, first section VO: "Scientists in Japan added five cars to a circle, and the traffic
stopped." My question 1 is a **partial match**. Cars added (25 → 30) and the stop read. "Five
added to a circle" did not read in the first second, because the circle of cars is not visible
at frame 0.
