# Review C5 · braess-paradox · Gate C step 2, hook motion preview (B01.1 + B01.2, 6.9 s)

VERDICT: FAIL. The city is rich and well lit, and the painted "?" is strong. But the hook's two
events don't play as events. The barriers hang in mid-air from frame 0 instead of slamming in, and
"traffic got better" never shows: the block beyond the cross avenue stays bumper to bumper. Cars
also pass through each other at the cross avenue, and B01.2 clips the street sign and puts the
"?" dot under the captions.

Sources: `board/motion_strip_1.png` (14 frames, 0.5 s apart), plus frames I pulled from
`build/motion_preview_captioned.mp4` and `build/motion_preview.mp4` (single frames between
0.0 and 6.9 s, frame by frame around 0.8–1.2 s and 4.6–5.1 s).

## Yardstick (pass vs fail traits)

1. **Frame 0 is a poster of the payoff object.** It is big, lit and already doing something
   (perlin_t000, survivorship_t002). The ocean-waves and newton-moon openings are not.
2. **A new physical event every 0.5–1.5 s, done by solid props.** Plates clamp on and fly off,
   tiles count up, a map wraps around a globe. The fail strips show 4 s of the same picture with
   wobble only.
3. **The verb is done by the object itself.** The idea is not a thin line or glow laid over the
   scene (pass: honestmap_t060 strip; fail: oceanwaves_t052, newtonmoon_t4.9).
4. **A designed, topic-fitting world** with textured, finished materials (desk wood, riveted
   paint, varnished planks), never primitives or flat discs.
5. **Low key light with real contact shadows**, and depth from haze or far layers.
6. **Words carried by the world** (map lettering, lettering set in the sky or scene), never
   boxed or floating outlined text.
7. **Phone framing.** The hero fills the stage, nothing is cut at the edges, and the key object
   sits above the caption band.

## Scores

Strip panels P1–P14 = 0.0, 0.5 … 6.5 s. Scores are after `accepted.md` (toy-like cars and beige
skyline boxes are not counted against Models or Surfaces).

| Panels (time) | Models | Surfaces | Light/depth | Env. | Expl. objects | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| P1–P3 (0.0–1.0 s), jam with barriers hanging | 4 | 4 | **3** | 4 | **3** | **2** | 4 | perlin_t000 (poster frame 0) / oceanwaves_t022 strip (same picture for 1+ s) |
| P4–P7 (1.5–3.0 s), barriers land, cars leave | 4 | 4 | 4 | 4 | 4 | **3** | 4 | survivorship_t004 strip (objects do the verb) / none |
| P8–P10 (3.5–4.5 s), "and traffic got better" | 4 | 4 | 4 | 4 | **2** | **2** | 4 | perlin_t100 (world depth) / oceanwaves_t052 strip (no new event; the idea is a thin glow) |
| P11 (5.0 s), swoop down to the barriers | **3** | **3** | 4 | 4 | **3** | 4 | **2** | honestmap_t060 strip (the camera moves with the subject) / none |
| P12–P14 (5.5–6.5 s), painted "?" | 4 | 4 | 4 | 4 | 4 | 4 | **2** | honestmap_t105 (lettering as part of the world) / none |

Lettering: the W 42 St street sign and the road-paint "?" are in-world carriers. No cap applies.
PASS needs every applicable score at 4 or more, so this is a FAIL.

## Bugs (worst first)

1. **The "got better" payoff is missing, and the screen shows the opposite (P8–P14, 3.5–6.9 s).**
   On "and traffic **got better**", the visible result is one emptied block. Beyond the cross
   avenue, 42nd Street stays packed bumper to bumper with cabs, and it is still packed at the
   vanishing point in B01.2 (5.0–5.5 s). The planned speed-up on the parallel streets (with its
   green strip) is hidden behind the buildings. Around 4.3–4.6 s it appears only as stray green
   slivers between rooftops. A stranger reads it as "the jam moved one block". It falls short of
   the honestmap_t010 strip, where the claim is acted out by countable objects. This is
   oceanwaves_t052 again: the idea is a thin glow, not a prop doing the verb.
   **Fix:** empty 42nd Street over its whole visible length, not just one block. During the
   3.5–4.7 s rise, yaw or crane so that at least one parallel avenue is in frame, with its cars
   visibly speeding up from crawl to free flow (spacing opening up, cars streaming past). The
   cars themselves then carry "better", and the green strip becomes an extra, not the payoff.
2. **The barriers hang in mid-air from frame 0 (P1–P3, 0.0–1.1 s).** Both striped rows float
   above the road from the very first frame, with their shadow loose on the asphalt below. They
   sink over about a second instead of dropping in on "closed". At phone size, frame 0 already
   shows a fence across the street, so the closure never reads as something that happens. The
   0.0–1.0 s stretch is close to frozen: only a slow sink and a faint creep. Compare the
   survivorship_t004 strip, where each plate strikes in one beat.
   **Fix:** keep the barriers above the top of the frame (or out of shot) until 0.99 s. Then
   drop them in about 0.35 s with the planned bounce and dust puff, so frame 0 is an open,
   packed street. To give 0.0–0.99 s its own new event, make the near cabs creep visibly and
   blink the signal heads, as planned.
3. **Cars pass through each other at the cross avenue (P6–P8, 2.5–3.5 s).** As the freed cars
   turn out, a cab overlaps the purple car and the grey SUV, and the orange truck noses
   sideways into a cab. It reads as a pile-up or a glitch.
   **Fix:** stagger the departures and keep a minimum gap along each turn path, so cars queue
   and turn one after another.
4. **The street sign is cut off at the frame edge in B01.2 (P11–P14, 4.9–6.9 s).** It reads
   "42 St", then "2 St", then "St" at the top-left edge. From 6.0 s a green slab with "St" pokes
   into the bottom-left corner. At 5.0–5.2 s the barrier stripes also fill the caption band
   behind "How can that work?".
   **Fix:** route the swoop and crane so the sign is either whole in frame or fully out of it.
   For example, let the pole leave the frame within 0.2 s, or hide the plate after B01.1. End
   the swoop with the barrier tops above the caption band (about 65 % of the height).
5. **The "?" dot sits under the captions (P13–P14, 6.0–6.9 s).** The dot sits right behind
   "How can that work?" and drops further into the bottom 30 % as the crane rises. The one
   readable question on mute loses its full stop.
   **Fix:** end the crane with the whole "?" between about 20 % and 65 % of the frame height.
   Either paint it further up the street or aim the camera lower.
6. **The "?" arrives late.** The line "How can that work?" runs from 4.97 to 5.94 s. The "?" is
   out of frame until about 5.4 s (during the swoop it isn't visible) and is only fully painted
   at about 6.0 s, after the words end.
   **Fix:** start the wipe at about 5.0 s in a part of the road the camera already sees as the
   swoop lands. Or shorten the swoop so the paint is in view by about 5.1 s.

## Taste points (worst first)

1. **The swoop from the high view to street level (4.75–5.0 s, about 8 frames).** It is very
   fast, close to a whip.
   - Keep as is: an energetic punch on "How". Effort: none.
   - Ease it over about 0.5 s: smoother, and it gives the "?" time to land in view (helps bug 6).
     Effort: small.
   - Use a hard cut to the barrier close-up: cleaner, but it breaks "no cuts inside a place".
     Effort: small.
2. **The barrier close-up in B01.2 (5.0–5.5 s).** Plain boards with a stripe texture, round
   posts and cylinder lamps fill the lower half near the lens. Review C3 called this close-up
   good.
   - Keep as is. Effort: none.
   - Add close-range detail: bolts, worn reflective sheeting, sandbag feet, a lamp lens with a
     glow on the flash. Effort: medium.
   - Keep the camera higher so the barriers sit smaller and the detail matters less. Effort:
     small. Overlaps with bug 4.
3. **The look of the "?" paint.** It has heavy dark, camouflage-like flecks, in pale peach
   rather than road-marking yellow. Review C3 called the painted "?" excellent.
   - Keep as is. Effort: none.
   - Lighter wear: fewer and smaller flecks, brighter yellow. Reads more as fresh paint at
     phone size. Effort: small.
   - Crisp paint with worn edges only. Effort: small.
4. **Manhole covers.** Many dark octagons spread across every lane read as potholes at phone
   size (P12–P14 most).
   - Keep as is. Effort: none.
   - Halve the count and make them lighter metal. Effort: small.
   - About one per lane per block. Effort: small.

## Accepted by the user (seen, not counted)

- Toy-like Kenney cars, including the near cabs, the purple car and the white van in the
  caption band. They look no worse than described.
- Plain beige skyline boxes at the vanishing point.
- The model-town look and the in-scene signs.
- Barrier size. On the accepted.md point "whether the falling barriers clear the cabs": once
  landed, the barriers stand clear in front of the first stopped car (1.15 s on). The fall
  itself is bug 2.

**Earlier bugs:** review C4's F (the sign pole's base inside the left barrier) looks **fixed**
in motion. The pole stands on the sidewalk behind the barrier row at 1.35–3.0 s. No other
C3/C4 bug applies to B01.1 or B01.2.

## Single weakest thing

The hook never shows "traffic got better". After the closure, the jam is still visible one block
further up 42nd Street, and the improvement on the other streets is off screen.

## Opening check (advisory)

Cold answers, written before reading anything else:

1. *Question:* "A jammed New York street (W 42 St) gets fenced off and then empties. Does
   closing a street clear its traffic?"
2. *Subject:* a packed avenue of yellow cabs under a green W 42 St sign, with a striped barrier
   across it. It is big, bright and clear in frame 1. But the barrier is already there in
   frame 1, so the closing isn't seen happening.
3. *Nothing new at this size:* 0.0 → 2.0 s (frames 1–5 look almost the same, a slight
   push-in), and 3.5 → 4.5 s (the same empty street while the camera rises). Frame 12 shows
   an unreadable orange smear on the road (the start of the "?").

Script, first section: "New York once closed 42nd Street, and traffic got better." / "How can
that work?" → **partial**. The closure and the clearing came through. The paradox did not:
traffic got better *elsewhere*, which makes "How can that work?" a real question. With the sound
off, it reads as "close a street and its own jam clears", which isn't surprising.
