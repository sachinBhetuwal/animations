# Gate C review 3: plane-boarding hook motion preview (motion_strip_1.png, build/motion_preview.mp4)

VERDICT: FAIL. The first frame is a strong, clear plane-cabin hook. But the crane from the aisle up through the roof shows a black void over the top fifth of the frame for about 0.7 s. The "random order" line shuffle, the visual answer to the line it plays under, cannot be seen at phone size. And for most of the aisle shot and the last 1.5 s, the only change is one walker getting smaller.

Scope: one strip (19 frames, 0.5 s apart, 0-9.6 s = B01.1 + B01.2). I also pulled full-size frames at 0, 1.5, 3, 4.5, 5, 5.5, 6, 6.5, 7, 8 and 9 s, plus crops of the queue (6-9 s) and of the sign power-on (7.6-8.3 s at 10 fps). `library/bar/motion.md` does not exist.

## Yardstick (pass vs fail)

1. Frame 0 shows a big, bright, centred hero and the topic at once (perlin_t000, survivorship_t002).
2. Something physically new at phone size every 0.5-1.5 s, done by the props (plates clamp and tumble, Greenlands tile and count, the map wraps). Fail strips (ocean-waves) keep the same picture for 4 s.
3. The verb in the VO happens on screen, big enough to read at strip scale.
4. A designed world behind the subject. No voids or plain bands (fail: newtonmoon flat disc + sky).
5. Real, detailed models with materials. No primitive stand-ins.
6. Warm directional light, shadows, near/far depth.
7. Lettering on in-world carriers (signs, map type), never boxed or floated.
8. Clean frames: no clipping, ghosting or pop.

## Scores (1-5)

Segments: A = aisle (0-4.6 s, strip row 1 + row 2 frames 1-2), B = crane (4.9-6.3 s, row 2 frames 3-5), C = race view (6.3-9.6 s, row 2 frames 6-8 + row 3).

| Segment | Models | Surfaces | Light | Env | Explan. | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| A aisle | 3 | 2* | 3 | 4 | 3 | 3 | 4 | honestmap_t015 (one hero in a designed room) / oceanwaves_t022 strip (same view, the subject only drifts) |
| B crane | 2 | 2* | 2 | 1 | 3 | 4 | 2 | honestmap_t060 strip (the camera and the subject both change) / newtonmoon_t5.9 (a void fills the frame) |
| C race | 3 | 2* | 3 | 2* | 2 | 2 | 3 | perlin_t130 (props + in-world lettering) / oceanwaves_t052 strip (no new event for ~1.5 s) |

\* = this score is driven by points the user accepted (see "Accepted by the user").

Lettering: the BACK TO FRONT and RANDOM gate signs with amber clocks are in-world wayfinding, readable at strip scale. No cap.

No segment has every score at 4 or above.

## Bugs (worst first)

1. **Black void during the crane (B01.2, about 4.9-5.6 s; strip row 2, frames 3-4).**
   - At 5.0 s a black band opens between the ceiling and the bins. At 5.5 s the top 21 % of the frame is solid black, above a dim beige slab (the underside of the lifted crown).
   - It reads as a render hole. This is new in motion: the accepted "roof-lift reveal without people or sign" point covered an empty reveal, not a black frame.
   - Falls short of honestmap_t060 strip, where the camera move always shows the world. Echoes the empty frame in newtonmoon_t5.9.
   - Fix (pick one):
     - Lift the crown up and out of frame in about 0.5 s before the camera reaches ceiling height, so the camera always looks at sky or apron.
     - Swing the crown sideways off the cabin (hinged or slid) instead of straight up the camera's path.
     - Give the crown's inside a lit, finished surface (it is the cabin ceiling seen from below) and keep the sky wall behind it, so no pixel is black.
2. **The "random order" shuffle can't be seen (B01.2, 6.27 s 'in random order').**
   - This is the beat's verb: the sorted line turns to confetti. In the strip and the 6-9 s crops, the two queues are slivers about 6-10 px wide at the very top. They stand behind the sign posts and jet-bridge roofs while the camera is still landing.
   - At phone size, nothing shows a line changing order. The colour difference between the lines is only visible zoomed in at 7.0 s.
   - Falls short of honestmap_t010 strip (the counting happens big, centre frame).
   - Fix (pick one):
     - End the crane on a view where the two lines run toward the camera across the lower-middle apron, about 1/3 of the frame wide, so the shuffle ripple reads. Then settle to RACE by 'Which way'.
     - Keep RACE, but start the shuffle once the camera has landed (about 6.6 s) and make each line 2-3x longer in screen size: bring the lanes forward beside the cabins instead of behind the signs.
3. **Long stretches with nothing new at phone size.**
   - Aisle, 0-2.5 s: one pink walker walks away and shrinks. The planned bin-door swing (0.54 s) and the row-12 lift (1.2 s) happen 10 m away, at about 20-30 px. Cold viewer check: 0.5, 1.0, 2.5, 3.5 and 4.0 s show nothing new. At 4.5 s the walker is still in the aisle, so the "aisle empty and clean" payoff on 'anybody' never lands.
   - Race view, 8.0-9.6 s: after the clocks light, nothing visible changes. The first passengers stepping onto the bridges are a few pixels inside the doorways.
   - Falls short of perlin_t000 and survivorship_t004 strips (a new event every 0.5-1 s). Resembles oceanwaves_t022 (motion without a new event).
   - Fix:
     - Aisle: make it a chase move. The camera follows the near walker at her pace down the aisle (camera-variety allows chase views), so the bin door, her bag going up under the gold light and her sitting all happen big. Or bring the first lift and sit into the near half of the shot.
     - Make sure the aisle is empty by 'anybody' (4.2 s).
     - Race view: show the first passengers stepping in at 8.5 s at a readable size (see bug 2's framing), or start a visible first walk down each aisle before 9.5 s.
4. **Sign power-on ghosting (about 7.9-8.1 s).**
   - For 2-3 frames, both sign states blend: "BACK TO FRONT / BACK TO FRONT" and "RANDOM / RANDOM" stack about 25 px apart, with a faded "0:00" underneath. At 30 fps it reads as a double-exposure flicker, not a panel switching on.
   - Fix: keep one title mesh fixed. Switch on only the clock panel below it, either a hard on in a single frame with a bloom flash, or the panel sliding down from behind the title. No cross-fade between two signs.
5. **Thin pale diagonal strokes across the seats (c2 minor item, still open).**
   - At 5.5-6.0 s the bin-door struts cross the seat rows as thin white scratches (left side, under the open bins).
   - Fix: make them shorter and darker, or remove them in the cutaway.

## Taste points

1. **The race view's empty centre.** From 6.5 s, the middle third of the frame is bare tarmac between the cabins, people are tiny, and the RANDOM sign sits on the right edge (x ≈ 715 of 720 at 9.0 s; clipped while the camera lands at 6.5 s). The wide race camera is an accepted taste point, so this is not a bug.
   - Options:
     - (a) Keep as is: both cabins whole, which the race needs later. Effort: none.
     - (b) Move the two cabins closer together (x = ±2.8) or narrow the FOV to about 56, so the cabins and signs fill the width and the RANDOM sign clears the edge by about 30 px. The race reads bigger, with slightly less apron. Effort: small (camera/layout only).
     - (c) Put the queues in the centre gap (see bug 2), so the empty strip becomes the place where the guess happens. Most motion gained. Effort: medium.
2. **The near cabin ends under the caption band.** The rounded white tail caps fill the bottom 20 % of the race view like tubs. They sit under the captions, so nothing is lost.
   - Options:
     - (a) Keep. Effort: none.
     - (b) Tilt down 3-4 degrees so the caps leave the frame and the rows fill more of the stage. Effort: small.

## Accepted by the user (seen, not counted)

- Plain backgrounds with little sky: the race view's top 17-20 % is a flat grey band over a beige apron edge, no worse than c2 described for B01.2_b/B02.1.
- Untextured seat fabric and plain carpet, plain cabin bags.
- No window sun patches. The race-view shadows are soft.
- B01.2 roof-lift reveal without people or sign (but see bug 1: the black void is new).
- Faceted low-poly people (the frame-0 walker's faceted hair and face are no worse than in the stills).

Earlier bugs still open: the c2 minor diagonal strokes (bug 5). The c2 clipping cases (B03.x) and B06 items are outside this strip.

## Single weakest thing

The black void at 5.0-5.6 s. It is the only full-frame break in an otherwise continuous move, and it lands right on "But what if…", the turn of the hook.

## Opening check (advisory)

Answers as first written, from the 6-second sheet only:

1. What question is this video asking? I can't tell. At best: "how do people board a plane?" A woman walks down an empty cabin aisle, then the view rises above the cabin.
2. The subject is a woman in a pink shirt with a bag, walking away down an airliner aisle. Yes, it is obvious at once: big, centred, bright, and it reads as a plane interior immediately.
3. Nothing visibly new at 0.5, 1.0, 2.5, 3.5 and 4.0 s (only the walker getting smaller). At 5.0 s the ceiling tears open on black, which reads as a glitch, not a new event.

The VO asks "back to front sounds smart … what if random order? Which way fills the plane faster?" My answer to question 1 is **partial**: the topic (boarding) comes through, but nothing in the first 6 s shows a boarding order or a comparison. The two-cabin race only appears after 6 s.
