# Gate C review 4: plane-boarding hook motion preview (FIX CHECK, round 2)

VERDICT: FAIL. Four of the five review_c3 bugs are fixed: the black void, the slow aisle, the sign ghosting and the late empty aisle. But the beat's verb, "random order", still cannot be seen at phone size. The queues are unchanged slivers behind the sign posts, so the race view shows nothing new for about 1.4 s (6.5-7.9 s).

Scope: fix check only, against review_c3 bugs 1-5. I studied:
- motion_strip_1.png (19 frames, 0.5 s apart, 0-9.6 s);
- build/motion_preview_captioned.mp4 at 6 fps (4.0-6.4 s) and 4 fps (6.2-9.6 s);
- 30 fps runs at 4.6-5.1 s (crown lift), 6.0-6.6 s (crane over the wall), 7.55-8.25 s (sign switch-on);
- crops of the queues (6.5-7.75 s) and the seat rows (5.9 s, 6.25 s);
- full frames at 0.0, 7.0 and 9.3 s.

`library/bar/motion.md` does not exist.

## Yardstick (pass vs fail)

1. Frame 0 shows a big, bright, centred hero and the topic at once (perlin_t000, survivorship_t002).
2. Something physically new at phone size every 0.5-1.5 s, done by the props (survivorship_t004 plates, honestmap_t010/t060 strips). Fail strips (ocean-waves) keep the same picture for 4 s.
3. The VO's verb happens on screen, big enough to read at strip scale.
4. A designed world behind the subject, with no voids (fail: newtonmoon_t5.9).
5. Real, detailed models with materials, no primitive stand-ins.
6. Warm directional light, shadows, near/far depth.
7. Lettering on in-world carriers, never boxed or floated.
8. Clean frames: no clipping, ghosting or pops.

## Scores (1-5)

Segments: A = aisle (0-4.6 s), B = crown lift + crane (4.6-6.4 s), C = race view (6.4-9.6 s).
\* = the score does not count points the user accepted: plain backdrops and the grey band, untextured seats and bags, soft shadows and no sun patches, faceted people, the wide race camera.

| Segment | Models | Surfaces | Light | Env | Explan. | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| A aisle | 4* | 4* | 4* | 4 | 4 | 4 | 4 | survivorship_t004 strip (the hero does the verb up close, a new action every ~1 s) / none |
| B crane | 4* | 4* | 4* | 4 | 3 | 4 | 3 | honestmap_t060 strip (camera and subject both change) / none; the c3 void is gone |
| C race | 4* | 4* | 4* | 4* | 2 | 3 | 3 | perlin_t130 (props + in-world lettering) / oceanwaves_t052 strip (6.5-7.9 s: no visible event) |

Lettering: the BACK TO FRONT and RANDOM gate signs with amber clocks are in-world wayfinding and read at strip scale. No cap.

Changes since c3:
- A: the chase camera keeps the walker big. Her bag goes up under the bin at 1.5-3.0 s, a second passenger stows at 3.5-4.0 s, and the aisle is empty at 4.5 s.
- B: the crown flies clear in about 0.3 s (4.83-5.13 s) onto a sunset sky wall, with no black pixel. But the crane passes edge-on over the cabin wall at 6.1-6.4 s.
- C: the clocks switch on cleanly at about 7.9 s, and passengers step into the doorways from 8.2 s.

## Status of review_c3 bugs

| c3 bug | Status | Evidence |
|---|---|---|
| 1 Black void in the crane | **FIXED** | 30 fps run from 4.6 to 5.1 s: the crown's lit underside lifts up and away. Sunset sky shows from 4.83 s, the crown is out of frame by 5.13 s, and the camera rises from about 5.4 s. No black anywhere. |
| 2 "Random order" shuffle can't be seen | **OPEN** | It now starts after the camera lands. But in the 6.5-7.75 s crops, the RANDOM queue is still a 6-10 px sliver at x ≈ 330-350 (of 540), behind the right sign post and the jet-bridge roof. Its 0.7 m sway shows only as a colour flicker when zoomed in, and is invisible in the strip. The queue size is unchanged (the author has sent c3 taste point 1c to the user). |
| 3 Nothing new for long stretches | **FIXED** | Aisle: chase camera, a new event every 0.5-1 s, empty by 4.5 s (the "anybody" caption runs until 4.86 s). Race end: after the clocks light, both doorways fill and step forward (8.2-9.6 s), small but readable. The gap left is 6.5-7.9 s, part of bug 2. |
| 4 Sign power-on ghosting | **FIXED** | From 7.55 to 8.25 s at 30 fps: same layout with an empty dark panel, then "0:00" in one frame. No stacked titles, no cross-fade. |
| 5 Pale diagonal strokes over the seats | **PARTLY OPEN** | The bin dividers are gone. But at 6.1-6.4 s (full frame at 6.25 s), 6-8 thin white diagonal strokes still cross the seat rows of the near cabin, plus 2-3 on the wall top. Faint at phone size and on screen only ~0.3 s, but they read as scratches. |

## Bugs (worst first)

1. **The "random order" shuffle is still invisible (B01.2, 6.5-7.9 s).**
   - This is the hook's second option made physical, and it is not on screen. The viewer gets the word RANDOM on a sign but never sees a line in random order.
   - For 1.4 s the race view has no visible event: the camera has landed and the clocks are still dark. This resembles oceanwaves_t052 and falls short of honestmap_t010 (counting done big, centre frame).
   - Fix (pick one):
     - Bring the two queues forward into the bare centre gap between the cabins (c3 taste point 1c). Run them toward the camera across the lower-middle apron, each about 1/4 of the frame wide, sorted by shirt colour on the left and mixed on the right. Shuffle them on "random order".
     - Keep the queues where they are, but make each one 2-3x longer and wider on screen, e.g. move them out from behind the posts to the outer side of each sign, and shuffle by whole people swapping places (not a 0.7 m sway).
   - If the user decides the sign alone carries "random" for the hook, record it in accepted.md. Until then it counts.
2. **Thin pale strokes over the seats (6.1-6.4 s), the remainder of c3 bug 5.**
   - Find the mesh drawing them (likely bin hinge rods or seat-belt lines catching the light) and darken or remove it in the cutaway.
3. **Frame 0 stacked heads (0.0-0.5 s), minor, new to this check.**
   - The passenger ahead in the aisle sits exactly above the pink walker's head. At strip and phone size the two read as one figure with two hairstyles. The accepted overlap point covers B03.1_b and B03.2_b, not frame 0.
   - Fix: shift the passenger ahead half a seat sideways (a step into a row) or 1-2 m further down the aisle, so frame 0 shows two separate people.

## Taste points

1. **The crane passes edge-on over the cabin wall (about 6.1-6.4 s).**
   - The camera skims the wall top and swings about 30°. For ~0.3 s the frame is a diagonal white slab with tilted seats on one side and tarmac on the other, with no readable subject. It is continuous, not a cut, and fast enough to read as a swoop.
   - Options:
     - (a) Keep as is: an energetic swoop into the race. Effort: none.
     - (b) Raise the crane path 1-2 m so it clears the wall with the whole near cabin in view, and drop the roll. Calmer, always readable. Effort: small.
     - (c) Hard cut on "random" from the high cabin view (5.9 s) to the race view. Saves 0.4 s for the queue shuffle. Effort: small.
2. c3 taste points 1 (the race view's empty centre) and 2 (cabin tail caps under the captions) are unchanged and still open. Bug 1's first fix also answers taste point 1.

## Accepted by the user (seen, not counted)

- The flat grey band (top ~17 %) and the plain beige apron behind the race view; the plain beige apron in the 5.5-6.0 s high view.
- Untextured seats, plain bags, soft shadows, no window sun patches.
- Faceted low-poly people.
- The wide race camera.

Earlier bugs still open: c3 #2 (shuffle), and part of c3 #5 (strokes).

## Single weakest thing

The race view from 6.5 to 7.9 s: the shot that should show "random order" shows two static gate signs, bare tarmac in the centre, and queues too small to see.

## Opening check (advisory)

Answers as first written, from the 6-second sheet only (before any other file was read):

1. What question is this video asking? Something about boarding a plane, maybe "why does boarding take so long?" People walk down the aisle and stop to lift bags into the bins. I can't see a specific question.
2. The subject is a woman in a pink dress walking down an airliner aisle with a bag. Yes, it is obvious at once: centred, bright, and it reads as a plane cabin instantly.
3. Nothing visibly new at 0.5 and 1.0 s (she only walks on). At 5.0 s the ceiling is suddenly gone and a sunset sky sits over the cabin's back wall. That is a new event, but it reads as a cutaway more than as a story beat.

Script VO, first section: "Boarding a plane back to front sounds smart. The back rows go first, so nobody has to squeeze past anybody. But what if you just let everyone on in random order? Which way fills the plane faster?"
My answer to question 1 is **partial**. The topic (boarding, bags slowing the aisle) comes through, but nothing in the first 6 s shows a boarding order or a comparison. The two-cabin race only appears at 6.5 s.
