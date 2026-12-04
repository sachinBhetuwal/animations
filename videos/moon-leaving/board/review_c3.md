# Review C3: moon-leaving hook motion preview (independent)

Video: `build/motion_preview_captioned.mp4` (13.77 s, 1080×1920, 30 fps). Strips:
`board/motion_strip_1.png` (0–11.5 s) and `motion_strip_2.png` (12.0–13.5 s), 0.5 s apart.
I also pulled denser frames from the MP4 (0.1 s steps at 8.3–9.9 s and 10.8–12.8 s, and every
frame at 8.75–9.3 s) to see the transitions.

**VERDICT: FAIL.** The first 8.9 s are one locked beach shot in which only four things happen
(a thin arc, the Moon shrinking, a static arrow). The beach-to-space move is a 0.4 s glitch that
lands on an empty frame under "The Sun". The guess never shows the Moon, so the three options
don't read as candidates pushing it.

## Yardstick (from the pass frames, missing in the fail frames)

1. Something physically new every 0.5–1.5 s from frame 0, done by an object (mountain rises,
   plates clamp, tiles count); the oceanwaves fail strips hold one framing for 4 s.
2. Subject and camera both change between ideas, and each move lands smoothly (honest-map map
   wraps into a cylinder in 2 s).
3. The hero fills the stage (half the width or more) and stays the subject on every line.
4. Ideas are carried by solid lit props doing the verb; thin lines are accents only (fail:
   newtonmoon cyan line + tiny arrow; oceanwaves circles and dots over a static wave).
5. A designed world with near/mid/far depth, edge to edge.
6. Real textured models, never primitives or flat colour.
7. No floating or boxed lettering (the chosen captions excepted).

## Scores (1–5) per stretch of the preview

| Stretch | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| 0.0–3.0 s beach, "stuck up there" | 4 | 3 | 3 | 3 | – | 1 | 3 | airlift_lake / oceanwaves_t022.0_strip |
| 3.0–8.9 s arc, drift, "pushing" | 4 | 3 | 3 | 3 | 2 | 2 | 3 | perlin_t100 / oceanwaves_t052.0_strip |
| 8.9–9.4 s beach → space | – | – | – | 1 | – | 1 | 1 | – / (glitch, no library match) |
| 9.4–10.5 s the Sun | 2 | 2 | 3 | 2 | 2 | 4 | 3 | – / newtonmoon_s01_t5.9 |
| 10.5–12.0 s the planets | 3 | 3 | 3 | 2 | 2 | 3 | 2 | – / newtonmoon_s01_t5.9 |
| 12.0–13.7 s Earth, the guess | 4 | 4 | 3 | 2 | 2 | 3 | 3 | honestmap_t015 / newtonmoon_s01_t5.9 |

Lettering: none apart from the captions. No stretch reaches 4 on every axis.

Change count for 0–8.9 s: 3.0 s the cyan arc draws; 6.0–6.4 s the Moon shrinks; 7.6 s the mint
arrow pops in. Waves and glitter shimmer throughout, but nothing else changes. That leaves gaps of
3.0 s, 3.0 s and 1.2 s, then 1.3 s of a static arrow. From 9.4 s on, the cadence is fine
(something new about every 0.5–1 s).

## Bugs (worst first)

1. **Frozen opening, 0–8.9 s** (strip_1 frames 1–18). The camera is locked: none of the planned
   push-in shows (the Moon has the same size and position from 0 to 5.5 s). Neither planned wave
   event happens: no wave breaking along the shore at 0.2 s and no swash sliding up the sand
   toward the lens at "always". The sea stays a thin band at mid-frame. This is the
   oceanwaves_t022 fail ("too little happens": same framing, things wobble, nothing new).
   *Fix:* build the planned events. Break a foam line left→right at 0.2 s. Run a swash sheet
   2 m up the sand at "always" (1.6 s), then draw it back. Push the camera in slowly through
   B01.1. Start the crane at "But" (≈4.2 s) as shots.yaml says, so 4–8.9 s is a moving shot
   and not a hold.
2. **Beach→space move is a pop** (≈8.93–9.40 s, under "The Sun, the other planets"). In one
   frame the camera jumps from the wide beach to a low close-up on the sea. The Moon streaks top
   to bottom in about 8 frames. Then about 3 frames of empty dark blue are followed by a cut to
   black stars. It reads as a render glitch, and it uses up the moment the first option should
   land. *Fix:* a continuous 1–1.5 s crane/tilt-up with the Moon pinned and the sky dissolving
   into stars over 0.6 s (the plan's grammar), finished before 8.9 s.
3. **"The Sun" lands on an empty frame** (VO "The Sun" at 8.94 s; the frames at 9.2–9.4 s are
   blank blue/black). The Sun only rises in from the bottom edge at ≈9.5 s and settles at 9.7 s,
   about 0.7 s late, while the caption already reads "the other planets". *Fix:* the Sun should
   be on screen and flaring by 8.95 s (the plan's whip-pan left at "Sun").
4. **The guess has no Moon, so it doesn't read as "what is pushing it"** (9.4–13.7 s). The Moon
   is gone from every Sun, planet and Earth frame. It only flashes in for about 0.15 s,
   top-left, at 12.0–12.1 s (a pop). The planned thin gold lines from each candidate toward the
   Moon are missing. The three options are never on screen together, and the 0.8 s guess hold
   shows only Earth. To a viewer it plays as a slideshow of planets. *Fix:* keep the Moon
   pinned small in a corner (top right) through 9–13.7 s. Give the Sun, Mars/Jupiter and Earth
   their planned thin gold lines that reach toward it and stop short (allowed as thin abstract
   lines). End on the planned composition: Sun glow at left, planets at the top, Earth at the
   bottom, Moon top right, all three softly glowing. Remove the 12.0 s Moon flash.
5. **Jupiter is unreadable and half off-frame** (10.5–12.0 s). It is a pale cream ball with
   faint bands that reads as Venus. It sits cut in half at the right edge, in the button rail,
   and then slides out. Mars is about 15 % of the width in the top-left corner. *Fix:* use a
   Jupiter map with strong bands and the Great Red Spot. Keep both planets whole and left of
   x≈900, with Jupiter at 30 % of the width or more, as the pass heroes do.
6. **The mint "pushing" arrow does nothing** (7.6–8.9 s). It pops in fully drawn, stays still,
   and the Moon doesn't move with it. The verb "pushing" is a static diagram mark, like
   newtonmoon_s01_t4.9's "thin line + tiny arrow". *Fix:* the arrow grows in from the left and
   nudges, and the Moon creeps along the arc as it does (this matches the user's decided taste
   point (1): the tug is carried by motion, lines stay thin).
7. **Earth in the guess sits small and low** (12.4–13.7 s). It is about 45 % of the width, with
   its centre at about 57 % of the height and its lower limb at the top edge of the caption band.
   At 12.1–12.3 it swings in through the caption box. The plan has it filling the lower STAGE as
   the answer the video is steering toward. *Fix:* bring the camera closer (don't rescale) so
   Earth is at least 60 % of the width, with its lower limb above y≈1300. Enter from below the
   caption band, not across it.
8. **Glitter path doesn't follow the drift** (6.0–6.4 s). The Moon shrinks, but the glitter path
   on the sea stays the same length and brightness. That breaks the user's decided taste point
   (5) ("glitter path shrinks with the Moon"). *Fix:* scale the glitter path's length and
   intensity with the Moon's distance during the drift.

## Taste points (worst first)

1. **Moon size on the beach** (≈28 % of the width; the plan says ≈45 %). At this size the
   30 % drift reads as a small shrink.
   - (a) Keep as is (the size of the stills the user approved). No effort.
   - (b) Use the planned longer lens so the Moon starts at ≈40–45 % of the width. Then the drift
     to 30 % farther is an obvious event, and the sky is less empty. Low effort.
2. **Cyan arc across the beach sky** (from 3.0 s). It is a thin abstract line, as the rules
   allow, but at phone size it doesn't read as "its path / its distance". The cold viewer saw
   "an arc".
   - (a) Keep it. No effort.
   - (b) Keep it thin, but draw it from the Moon outward at "distance" and fade it once the drift
     starts, so it marks one moment. Low effort.
   - (c) Drop it and let the planned swash and push-in fill 2–3 s. Low effort, but it removes
     one event.
3. **The Sun is a glowing flat disc** (9.4–10.5 s). It reads as "a light" more than as the Sun.
   - (a) Keep it. No effort.
   - (b) Use a granulated photosphere with limb darkening and a soft corona, filling ≈35 % of
     the width. Medium effort.
   - (c) Show the Sun only as a huge flare entering from the left edge (the plan's whip-pan),
     which reads as "the Sun" by its light. Low effort.

## Accepted by the user (seen, not counted) and earlier bugs still open

- Accepted (accepted.md): the beach sand is still flat away from the pebbles, and the small
  horizon glow under the Moon is still visible at 0–8.9 s. Both look no worse than described.
- Plain starfield in space: the user decided this (taste point 4 in decisions.md).
- Still open from review_c2: **bug 3 (soft near water)**. The near water is still a dark band of
  soft bright blobs with no swash or foam at the edge. This is not in accepted.md.
- The space-set bugs from c2 (Moon size in space, bulge, Earth artifacts) don't appear in this
  preview. The Earth here (12–13.7 s) shows no visible seam or dot.

## Single weakest thing

**The 0–8.9 s beach hold.** For the first nine seconds of the video, it is one locked frame with
waves shimmering, a line drawn on, and the Moon getting a bit smaller. It is the oceanwaves
failure, in the stretch that decides whether anyone keeps watching.

## Opening check (advisory)

From the cold sheet (first 6 s, no captions, no sound), written before reading anything:

1. What question is this video asking? "I can't tell: something about the Moon, maybe its path
   across the sky (an arc appears at about 3 s)." **Miss.** The script's first section asks
   "what is pushing the Moon away from us?". Nothing in 0–6 s shows the drift or the question.
2. Subject: the full Moon over a night sea. It is obvious in the first frame (bright, centred)
   but only medium-sized, at about a quarter of the width.
3. Steps with nothing new at phone size: 0.5, 1.0, 1.5, 2.0, 2.5 (only wave shimmer), then 3.5,
   4.0, 4.5, 5.0, 5.5, 6.0 (nothing after the arc appears).
