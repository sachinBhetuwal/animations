# Review · phantom-jam Build draft, bright stadium look (round 1 of 2)

VERDICT: **FAIL**. The look is finished and holds together. But the video's payoff beat (B05.4,
the tipping point) can't be seen at phone size. Four stretches of 4–8 s show nothing new, and the
transitions include blank frames and a camera passing through the scoreboard.

Frames judged: the current one-frame-a-second sheets `build/sheets/s01_hook.png` … `s08_end.png`
(16:47, matching `build/draft/stitched.mp4`, 144.6 s, 540×960). I also checked these straight from
`build/draft/*.mp4`: full-size frames at the problem points, 0.25 s strips of the transitions and
holds, and the measured picture change over 1 s windows across `stitched.mp4`.
Not judged: `s0*_1.png` / `s0*_2.png` from the same glob. They are dated 14:57–15:05, before this
draft was rendered (16:39–16:47), and use an older 1512×1152 layout, so they show an earlier render.
Step 0 (cold viewer check) was skipped: this is the build stage.

## Yardstick (from library/bar)

1. Frame 0 shows the payoff object, big and lit (perlin_t000, survivorship_t002).
2. A new physical event every 0.5–1.5 s, done by the props (survivorship_t004, honestmap_t010,
   honestmap_t060 strips). Fail strips hold one picture for 4 s (oceanwaves_t022/t052).
3. Counting uses countable objects plus an in-world number (honestmap_t010: tiles + "8", "14").
4. Finished models in a designed world. A stylised look passes if it is solid and complete
   (perlin voxels). Flat slabs standing in for objects fail (newtonmoon_s01_*).
5. Readable light with shading and grounding shadows (airlift_lake, perlin_t100).
6. The idea is carried by the props. Lettering lives in the world, with no boxes
   (honestmap_t105, survivorship_t008).
7. The hero is whole and big on a phone, and the beat's one subject is never a few pixels.

## Scores

Light is the user's waiver (bright, sun behind the lens): it is shown, not counted.

| Scene | Models | Surfaces | Light (waived) | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| S01 hook (12.5 s) | 4 | 4 | (3) | 4 | 4 | 4 | 4 | survivorship_t004 strip, honestmap_t010 strip | none |
| S02 circle (26.1 s) | 4 | 4 | (3) | 4 | 3 | 2 | 3 | perlin_t093 strip (lane laid) | oceanwaves_t022 strip (17–23.5 s) |
| S03 more (14.0 s) | 3 | 4 | (3) | 4 | 4 | 3 | 3 | honestmap_t010 (board 25→30) | oceanwaves_t022 strip (blue-car hold) |
| S04 jam (13.3 s) | 4 | 4 | (3) | 4 | 3 | 3 | 2 | survivorship_t005 (queue close-up) | oceanwaves_t052 (top-down: thin marks, tiny subject) |
| S05 why (36.6 s) | 4 | 4 | (3) | 4 | 4 | 2 | 2 | honestmap_t080 (gold gap strip) | newtonmoon_s01_t0.0 (hero a few px, 29–36.6 s) |
| S06 drivers (14.4 s) | 3 | 3 | (3) | 4 | 4 | 2 | 3 | honestmap_t105 (LED replay, in-world) | oceanwaves_t022 strip (cockpit 7.75 s) |
| S07 road (17.2 s) | 3 | 3 | (3) | 3 | 4 | 3 | 3 | honestmap_t015 (designed world) | none |
| S08 end (10.4 s) | 4 | 4 | (3) | 4 | 4 | 4 | 3 | perlin_t000 strip | none |

Models 3 in S03/S06: the cockpit (bug 7). Models/Environment 3 in S07: the highway sits on a
flat, untextured green plane, with a single row of houses and a box-and-pole ramp signal.

## Bugs (worst first)

1. **B05.4 tipping point can't be seen** (s05 ≈ 29–36.6 s, stitched ≈ 95–102.6 s). This is one
   high wide shot of the whole bowl. The cars are about 25 px long at 540 px wide. The "dies out" tap
   doesn't show at all. "The same tap grows into a jam" is a red sliver of a few pixels on the
   ring's lower edge in the last 1.5 s. Only the LED count (25 → 30) reads. This is the video's
   answer and it falls short of honestmap_t010 (count shown by big objects). It sits nearer
   newtonmoon_s01_t0.0 (hero a few pixels).
   Fix: frame a third of the ring from a low, high-angle 3/4 view with the board in frame (the
   framing of s01 at 4–6 s). At 25: one car flicks its lamps, the red reaches one or two cars and
   fades. Then five cars join (board 25 → 30), and the same car taps and the red grows back into a
   knot that fills the lane. Or cut between two such close views.
2. **Frozen stretches** (fail strips oceanwaves_t022/t052; bar = something new every 1–1.5 s):
   - s06 1.4–9.2 s (stitched 104–111.75, measured): the cockpit, 7.75 s of the same picture. The
     planned mirror check, the needle and "someone always taps" (far car flicks) don't show at this size.
   - s02 ≈ 17–23.5 s: the rear of one white car for about 6 s ("it worked … faded out"). The planned
     distant flick, the dip of the car ahead and the gap shrinking a tick don't show. The only change
     is a faint red patch at about 22.5 s.
   - s03 ≈ 4–8.5 s: the rear of the blue car for about 4.5 s ("still plenty of room"). The gap
     opening and the even gaps round the curve don't read.
   - s04 8.8–13.3 s (stitched 61.5–66, measured): the top-down view, 4.5 s with only a tiny knot
     sliding (see bug 3).
   - s05 3–6.75 s (stitched 69–72.75, measured): the overhead gold strip, 3.75 s after the strip
     lands. The footprint outline is the only event.
   - s07 ≈ 7–10.5 s: the 7:50 jam, about 3.5 s with no change.
   Fix: shorten each hold to ≤ 1.5 s, or cut to a new angle on each clause. Make the planned events
   big enough to see: lamp flicks on the car ahead rather than at the horizon, gap ticks lit as they
   are swallowed, the needle moving visibly, a mirror view. In s07, let the knot grow back across the
   lanes on "over the edge".
3. **The top-down jam is unreadable** (s04 8.8–13.3 s, B04.2). The bowl fills the frame, but the
   cars are about 15 px and the red knot is a thin arc at the very left edge (x ≈ 0–6 % W). "Cars go
   forward, the jam goes backward" depends on two thin arc arrows. Fix: push in to half the ring,
   centred on the knot (or tilt to a high 3/4 view), so the knot is a solid block of lamp-lit cars in
   mid-frame and is seen crawling against the flow. Keep the arrows thin (abstract-line rule).
4. **Blank frames in transitions.**
   - s07 0.75–2.25 s (stitched ≈ 117.7–119.2): 1.5 s of flat blue sky, then white haze. The "fly
     out" reads as an empty screen.
   - s03 0.75–1.25 s and s06 0.75–1.0 s: the whole frame is grass.
   Fix: keep the subject in frame during the move (pitch less, start the highway's fade-in while
   the stadium is still in view), or use a straight cut or a dissolve (calm-camera rule: one fly
   at most per stretch).
5. **The camera passes through the LED board** (s06 ≈ 9.8–10.1 s). The frame fills with giant
   blurred yellow dots, and a black wedge cuts across the sky in the next frame. Fix: end the move in
   front of the board, or move the path or near plane so the board never crosses the lens.
6. **Boards cut by the frame edge, and the rule never readable.**
   - s02 ≈ 12.2–12.8 s: "DRIVE SAFELY · 30" shows for about 0.5 s, cut at the left and top, then the
     camera swoops over a car. The one rule of the experiment is never readable in S02.
   - s02 10–12 s: the CARS count is cut at the left edge.
   - s03 2–3 s: "CARS 28/30 RUN 2" is cut at the left edge.
   - s08 ≈ 1 s: "CARS 30" is cut at the left edge.
   Fix: frame each board whole when its number or words change, and hold DRIVE SAFELY readable for
   at least 1 s.
7. **The cockpit is a flat slab** (s03 9–14 s, s04 0–2 s, s06 2–9 s). The lower 35–40 % of the
   frame is one flat dark-brown plane with a thin arc for a steering wheel. The speedometer and the
   dash card float in front of it. Next to the modelled sedans outside, it reads as a placeholder
   (newtonmoon_s01: flat stand-in geometry). Fix: model the car front: the bonnet's edge through the
   windscreen, A-pillars, a binnacle round the speedometer, a wheel rim with spokes and a grained
   dash top. The dash card can stay as a card clipped to the dash.
8. **The count board moves, and its shadow reads as a hole.** In the low shots it stands on the
   warning track beside GATE 3 (s01 0 s, s02 10 s, s08). In the high and top shots it stands on the
   infield grass inside the ring (s01 ≈ 8.5 s, s04 top-down, s05 ≈ 29 s). In the top-down, its
   cast-shadow decal is a long dark-green rectangle that reads as a pit in the turf. Fix: one board
   in one place (or a second board that clearly belongs there), and a shorter, softer shadow.

## Taste points

1. **The red lane band.** This is carried over from review_toy_motion1/2, and the user has not
   decided it yet. In Build it is now much larger. It covers the lower half of the frame in the low
   shots (s04 2–7 s, s05 12–27 s, around 22–23 s nearly half the picture), and it is flat,
   saturated red with hard square ends. It reads as the wave, but also as red paint.
   - a) Keep as is: very legible, consistent with the hook the user approved. No effort.
   - b) Feather the back edge and lower the saturation, so it reads as brake light on asphalt.
     Small effort.
   - c) In the low shots, use the lamp glow plus a short pool under each braking car only. Keep the
     band for the high and top-down shots, where it helps bugs 1 and 3. Small effort.
2. **The highway world (S07).** Flat lime ground, one row of houses, sparse props.
   - a) Keep: it is quick to read, and the braess-style world matches the user's earlier pick.
   - b) Add the braess fields, trees and a textured verge along the road. Small to medium effort.
   - c) Frame tighter on the lanes and gantry so the plain ground drops out. Small effort.
3. **The stands** (carried over). The same plain stepped tiers fill the top 35–45 % of most
   stadium shots.
   - a) Keep: a clean toy stadium.
   - b) Add floodlight masts or a roof lip. Medium effort.
   - c) Lower the camera's pitch so more of the ring and less of the stands is in frame. Small effort.

## Accepted by the user (seen, not counted) and earlier bugs still open

- Accepted: the bright, light look with no darker key (accepted.md, "Stadium look"). Seen
  throughout, not counted. The dome-look entries (stands 35–45 %, plain S07 field corner) are
  seen in their new-look form. They are not counted as bugs, and taste points 2–3 only offer options.
- Earlier bugs still open: none from review_toy_motion2.md. Its leftover still applies: the nose
  dip on braking is not visible at phone size (s01 ≈ 5 s, s04 ≈ 1 s).

## Single weakest thing

B05.4 (s05 ≈ 29–36.6 s): the shot that should prove "below a number a tap dies, past it the same
tap grows into a jam" is a whole-stadium wide shot. In it, the tap and the jam are a few red pixels.

## Opening check (advisory)

Not run: the skill only runs it for stage C (motion preview) and stage E (final).
