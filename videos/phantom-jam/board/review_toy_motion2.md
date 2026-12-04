# Review · phantom-jam hook motion preview, toy stadium look (Gate C, strip 1, round 2 of 2)

VERDICT: **PASS** (with the user's light waiver applied). The four round-1 bugs still in scope are fixed:
the cars now carry "stopped" with their own lamps, the halted car ends whole and left of the rail,
frame 0 has ring cars in the lower half, and the end hold is about 1.3 s. The fixes broke nothing.

Scope: round 2 only checks the fixes for `review_toy_motion1.md` and anything they broke. Round-1
bug 2 (flat light, darker key) is **waived by the user**: "why do you keep going dark, the previous
images were so good and light". That waiver is relayed by the caller and is **not yet in
accepted.md**. Add it there so later reviews do not raise it again.

Frames judged: `board/toy/motion_strip_1.png` (22 frames, 0.25 s apart, 0–5.25 s). Also from
`build/motion_toy_captioned.mp4` / `motion_toy.mp4` (5.53 s): full frames at 0, 1.5, 3.0 and 5.0 s,
a 0.1 s sheet of 1.4–3.0 s, a 0.1 s sheet of the brake wave at 3.0–4.5 s, a crop of the nearest car
at 3.6–5.5 s, a zoom on the LED board, and the measured mean pixel change every 0.1 s.

## Yardstick (from library/bar)

1. Frame 0 shows the payoff object, big and lit (perlin_t000, survivorship_t002).
2. A new physical event every 0.5–1.5 s, done by the props (survivorship_t004, honestmap_t010,
   honestmap_t060 strips). The fail strips hold one picture for 4 s (oceanwaves_t022/t052).
3. Counting uses countable objects plus an in-world number (honestmap_t010: tiles + "8", "14").
4. Finished models with character. A stylised look passes if it is solid and complete (perlin
   voxels). Primitive stand-ins fail (newtonmoon_s01_*).
5. Readable light with shading and grounding shadows (airlift_lake, perlin_t100).
6. The idea is carried by the props. Lettering lives in the world, with no boxes (honestmap_t105,
   survivorship_t008).
7. The hero is whole and big on a phone, clear of the caption line and the button rail.

## Scores

| Stretch | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| 0–1.5 s (gate column, board 25→30) | 4 | 4 | waived (3) | 4 | 4 | 5 | 4 | honestmap_t010 strip | none |
| 1.5–3.3 s (merge, push-in) | 4 | 4 | waived (3) | 4 | 4 | 4 | 4 | perlin_t000 strip | none |
| 3.3–4.2 s (lamps fire front→back, red runs back, halt) | 4 | 4 | waived (3) | 4 | 4 | 5 | 4 | survivorship_t004 strip | none |
| 4.2–5.53 s (stopped, held) | 4 | 4 | waived (3) | 4 | 4 | 4 | 4 | survivorship_t008 | none (hold ≤ 1.5 s) |

- **Models / Surfaces 4.** The look is a deliberate toy look the user asked for ("stylized and
  simplistic"). It is finished: sedans with wheels, glass, lamps and plates; seat rows in two tiers;
  a padded wall with a stripe; a gate housing with its "GATE 3" plate; mow-striped grass, a grained
  warning track and asphalt. No primitive stand-ins. The stands stay plain (round-1 taste point 3).
- **Light/depth.** Soft, bright and only lightly shadowed. Scored 3 against the library, but not
  counted, because of the user's waiver.
- **Motion.** Measured change per 0.1 s stays high until 4.0 s, falls to almost nothing at 4.2 s,
  and is exactly zero from 4.9 s. The final hold is about 1.3 s and lands on "stopped". From 1.5 to
  3.3 s the only events are the five newcomers merging and the cars flowing. That is enough, but
  it is the quietest stretch with a real event.

## Round-1 bugs: status

1. **Stop done by the cars: FIXED.** Lamps are unlit maroon while the cars cruise (3.0 and 3.6 s).
   At 3.5 s they flick to bright red with a glow, front car first, and reach the nearest car by about
   3.8 s. The red band grows back in step with them. The nose dip on 'stopped' cannot be seen at
   phone size (crop 3.9–4.3 s). That is minor and does not block.
2. **Flat light: WAIVED by the user** (see above). Not counted.
3. **Halted car under the button rail: FIXED.** At 5.0 s it spans x ≈ 0.36–0.76 W, with its lamps at
   y ≈ 0.62 H, above the caption box (0.71–0.76 H). Leftover, which does not block: passing cars are
   still cut by the right edge, under the rail. At frame 0 there is one in the bottom-right corner.
   At 3.0 s one sits half behind the caption box; it has driven out by 3.7 s. shots.yaml allows cars
   behind captions as long as they are not the beat's subject, and these are not.
4. **Frozen end: FIXED within the bar.** The picture now moves until 4.2 s, then holds about 1.3 s,
   down from 1.75 s. In the full video, B01.2's "the stopped car rolls on" (+0.3 s at 5.38 s) must
   land in Build, or this hold grows.
5. **Frame 0 small subject: FIXED in substance.** The lower half now has three sedans in a growing
   column along the curve. One is whole at x 0.62–0.78 W, y 0.64–0.71 H, and the gate column with
   the board sits behind them. The LED board is still the brightest thing in frame 0 (taste point 2).

## Bugs

None open.

## Taste points (carried over from round 1, unchanged in this render)

1. **The red lane band.** It is a flat, saturated red with a hard back edge across the lane. It now
   creeps back with the lamps, so it reads as the wave better than in round 1.
   - a) Keep as is: very legible, matches the braess red-road look. No effort.
   - b) Feather the back edge and lower the saturation a little, so it reads as brake light on the
     asphalt. Small effort.
   - c) In the hook, use only the lamp glow plus a short pool per car, and save the red lane for the
     high and top-down shots. Small effort.
2. **The LED board takes over the end frame.** By 5.0 s it fills the top ~27 % and is the highest-
   contrast object. Its "30" digits are drawn with dots about 2× the board's own pitch. Close up
   they turn blobby, and the slashed "0" reads like "Ø". It still reads as 30 at phone size.
   - a) Keep: "30" above the stop is the hook's whole point.
   - b) Tilt the push-in down so the board ends half out through the top and the queue fills the
     stage. Small camera change.
   - c) Draw the digits on the board's own dot pitch with a plain "0", and dim the board one step
     once it reaches 30. Small effort.
3. **Stands detail.** Plain stepped tiers with no crowd, masts or roof lip.
   - a) Keep: a clean toy stadium that renders fast.
   - b) Add floodlight masts and a roof lip from world.py. Medium effort.
   - c) Add a sparse low-poly crowd in a few sections. Higher render cost.

## Accepted by the user (seen, not counted) and earlier bugs still open

- Accepted: bright, light look with no darker key (user, relayed this round; not yet in accepted.md).
- accepted.md's entries are for the old dome look and do not apply here.
- Earlier bugs still open: none. The nose dip (bug 1) and pass-by clipping (bug 3) are leftovers
  that do not block.

## Single weakest thing

1.5–3.3 s. Once the board hits 30, the only event is five identical white cars merging into a
column of identical white cars, while the camera pushes in. A stranger cannot pick out the
newcomers, so "five cars added" rests entirely on the board.

## Opening check (advisory)

Note: the skill's stage-C path `build/motion_preview.mp4` (13:54) is the **old dark dome preview**,
not this toy look (`build/motion_toy_captioned.mp4`, 15:40). The cold answers below were written,
as required, before reading anything else, so they describe the old video. After that I made a
sheet of the current video, but it was no longer a cold read.

Answers as first written (old `motion_preview.mp4`):
1. Question: "Why do cars driving round a stadium track end up braking and stuck once the count
   hits 30?" Close to "I can't tell".
2. Subject: cars coming out of GATE 3 onto a track inside a dark stadium. Not obvious at once: the
   cars are small and grey at the bottom left, and the dark stands dominate.
3. Nothing new at 2.5 s, 3.0 s, 3.5 s, and from 4.5 s to 6 s (count stuck at 30, steady brake lights,
   only drift).

Current toy video (not cold, for the record): bright, and frame 0 reads as "a stadium track with
cars and a CARS 25 sign". The count 25→30 is clear by 1.5 s. Red lamps and a red stretch at 3.5 s
read as braking. The only nothing-new steps are 4.5–5.5 s (the hold).

Script, first section VO: "Scientists in Japan added five cars to a circle, and the traffic
stopped." The cold answer to question 1 is a **partial** match. "More cars → stuck" reads, but
"five added" and "a circle" do not.
