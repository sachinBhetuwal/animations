# Review C6 · braess-paradox · Gate C step 2, hook motion preview, round 2 (fix check)

VERDICT: FAIL. Five of the six C5 bugs are fixed, and bug 1 is only partly fixed. 42nd Street now
empties along its whole length, but "got better" is still not carried by cars: the parallel
avenues read as dense columns of cars at the frame edges, and no crawl-to-free-flow change shows.

Scope: round 2, so this checks only the six bugs from `review_c5.md` plus any new break a fix
caused. Taste points are not re-opened, and step 0 (cold viewer check) was not re-run. Sources:
`board/motion_strip_1.png`, plus native-resolution frames and crops pulled from
`build/motion_preview_captioned.mp4` and `build/motion_preview.mp4` (0.70–1.47 s frame by frame,
1.5–3.8 s at 10 fps, 3.4–5.0 s at 10 fps, 4.6–5.8 s frame by frame, stills at 5.2, 6.0, 6.9 s).
Captions: "How can that work?" 4.97–5.905 s (srt); the plate stays on screen to about 6.5 s.

## The six C5 bugs

| # | Bug (C5) | Status | What the new render shows |
|---|---|---|---|
| 1 | "Got better" payoff missing | **PARTLY FIXED, still open** | By 3.0 s, 42nd Street beyond the barrier is empty to the vanishing point, and it stays empty through the rise (3.5–4.7 s), so the "jam moved one block" contradiction is gone. From 3.9 to 4.7 s both parallel avenues are in frame, with green strips and cars moving along them. But at phone size they read as solid two- or three-lane columns of cars, about a car length apart, half hidden behind the rooftop rows at the left and right edges (0–15 % and 85–100 % of the width). No visible crawl-to-free-flow change happens in the ~0.8 s they are on screen. On "better", the biggest car mass in frame is still the stopped queue below the barrier. A stranger sees a cleared street and busy side streets, which is B01.3's "the others got more crowded", not "better". |
| 2 | Barriers hang in mid-air from frame 0 | **FIXED** | Frames 0.0–0.80 s show an open, packed street with no barrier, and the near cabs creep. From 0.83 s the five boards drop in from above the frame one after another and are all down by about 1.13 s, as "closed 42nd Street," comes up. It reads as an event. I saw no dust puff at this size (it was a nice-to-have in the C5 fix, not the bug). |
| 3 | Cars pass through each other at the cross avenue | **FIXED** | The freed cars now leave straight up 42nd Street in their lanes, back to front, with gaps opening (1.6–3.2 s). Frame by frame at native resolution, I found no car overlapping another and no sideways nosing. |
| 4 | Street sign cut at the frame edge; stripes in the caption band | **FIXED** | The W 42 St plate stays whole and away from the edges, then fades out mid-frame at about 4.63–4.68 s, early in the swoop. There is no "2 St" or "St" at an edge, and no green slab in B01.2. At the end of the swoop (5.0–5.45 s) the lamp tops sit at about 61–63 % of the height, which meets the stated fix. The lower rail of the barrier (64–76 %) still runs behind the caption plate, but the caption stays readable on its dark plate and the upper board and lamps read above it. |
| 5 | "?" dot under the captions | **FIXED** | While the caption is on screen (5.5–6.5 s), the dot spans about 57–69 % of the height, just clear of the caption plate (about 71–76 %). The whole "?" stays between 23 % and 71 % through 6.9 s. Its bottom edge touches 71 % only after the caption has gone. |
| 6 | "?" arrives late | **FIXED** | The wipe is in view from about 5.17 s (top arc), and the full "?" with its dot is painted by about 5.47 s, about 0.45 s before the words end at 5.905 s. It starts about 0.17 s after the suggested 5.0 s, which doesn't matter: the mark lands during the line. |

## Bugs (still open)

1. **"Better" is not done by the cars (3.9–4.7 s, parallel avenues at the frame edges).** This is
   C5 bug 1, now reduced. It still falls short of the honestmap_t010 strip (the claim acted out
   by countable objects). The green strips carry more of the idea than the cars do.
   **Fix** (any one is enough):
   - During 3.9–4.7 s, thin the parallel avenues to clear gaps of 2–3 car lengths, and speed
     their cars up visibly within that window (spacing opening while you watch).
   - Yaw or crane so one parallel avenue sits inside the frame (about 20–40 % from an edge),
     not under the rooftop rows, for at least 0.6 s.
   - Start the parallel traffic as a visible crawl at 3.5 s and switch it to free flow on
     "better" (about 4.0 s), so the change itself is the event.

## New breaks caused by the fixes

- None that block. One minor note: the W 42 St plate fades out over about 3 frames mid-frame
  (4.63–4.68 s), with no edge or object to hide it. At swoop speed and phone size it reads as
  motion blur, so I am not counting it. If it ever reads as a pop, let it pass behind the
  rooftop row instead of fading.

## Taste points

Not re-opened (round 2). C5's taste points 1–4 (swoop speed, barrier close-up detail, "?" paint
look, manhole covers) stay with the user. For the record, the swoop now eases over about 0.4 s
(4.6–5.0 s) instead of the C5 whip.

## Accepted by the user (seen, not counted)

These are unchanged and no worse than described: the toy-like Kenney cars, the beige skyline
boxes, the model-town look and in-scene signs, and the barrier size.

## Single weakest thing

On "and traffic got better", the screen shows an empty street next to busy-looking side streets.
The "better" still has to be read from green lines, not from cars visibly moving faster.
