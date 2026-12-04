# Review · phantom-jam hook motion preview, toy stadium look (Gate C, strip 1)

VERDICT: **FAIL**. The motion is mostly at the bar: five countable cars leave the gate while the board ticks 25 → 30, then the red runs back along the queue. But the stop itself is never done by the cars, the light is flat midday fill again, the halted car ends under the button rail, and the last 1.75 s holds one picture.

Frames judged: `board/toy/motion_strip_1.png` (22 frames, 0.25 s apart, 0–5.25 s, captioned), plus full-res frames from `build/motion_toy.mp4` / `motion_toy_captioned.mp4` at 0.0, 0.5, 1.0, 2.0, 2.4, 3.6, 4.8 and 5.4 s. That includes a crop of the tail lamps, moving (2.4 s) and stopped (4.8 s). The plan was checked against shots.yaml B01.1 (`intent`, `motion`) only. This is the first review of the **toy/stadium_set look**. The stills for that look (board/stadium_sheet.png) are not approved yet, per decisions.md.

## Yardstick (from library/bar)

1. Frame 0 already shows the payoff object, big and lit (perlin_t000, survivorship_t002).
2. A new physical event every 0.5–1 s, done by the props (survivorship_t004, honestmap_t010 and
   honestmap_t060 strips). The fail strips hold one picture for 4 s (oceanwaves_t022/t052).
3. Counting is done with countable objects plus an in-world number (honestmap_t010: tiles + "8", "14").
4. Hero objects are finished models with material character. A stylised look is fine if it is
   textured and solid (perlin voxels). Primitive stand-ins fail (newtonmoon_s01_*).
5. Directional light with depth: a key, lit and shaded sides, cast shadows that sit things on the
   ground, near/far fall-off (airlift_lake, perlin_t100, survivorship_t002).
6. The idea is carried by the solid props themselves. Abstract marks stay secondary. Lettering
   lives in the world with no boxes (honestmap_t105, survivorship_t008).
7. The hero is whole and big on a phone, clear of the caption line and the button rail.

## Scores

| Frames | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| 0–1.5 s (gate column, count 25→29) | 3 | 3 | 3 | 4 | 4 | 5 | 2 | honestmap_t010 strip (count with objects) | none |
| 1.5–2.75 s (count 30, merge, push-in) | 3 | 3 | 3 | 4 | 4 | 4 | 3 | perlin_t000 strip (one object, camera + change) | none |
| 2.75–3.75 s (red runs back) | 3 | 3 | 3 | 4 | 3 | 5 | 2 | survivorship_t004 strip | none |
| 3.75–5.5 s (halt, hold) | 3 | 3 | 3 | 4 | 3 | 2 | 3 | survivorship_t008 (the stop lands) | oceanwaves_t022 strip (same picture held) |

Models 3: clean low-poly sedans, LED board, "GATE 3" plate and gate housing are finished. The stands are plain stepped boxes with flat concrete and no people, masts, roof or lights. A toy look, but thin next to perlin's textured voxels.

Surfaces 3: matte cars with flat grey glass, flat-colour concrete stands, faintly textured asphalt, striped grass.

accepted.md does not cover this look (it waives the old braess hatches and dome stands), so no waiver is applied.

## Bugs (worst first)

1. **The stop is not done by the cars: tail lamps never change** (2.75–5.5 s). In the crop the
   cruising cars at 2.4 s already show the same lit red tail lamps as the stopped cars at 4.8 s.
   No lamp brightens, nothing glows, no nose dips. The cars ease to a halt, and "stopped" is
   carried only by the red lane paint growing under them. The plan's own beats are missing:
   "a ring car taps its brakes (red lamps flick)" and "the car nearest the lens brakes hard,
   nose dips, and halts". This falls short of survivorship_t004/t008, where the event is done by
   the object. In the cold check, the red band read as "a red stretch appears on the track", not
   as braking.
   **Fix:** cruising lamps dark (unlit maroon). On braking, lamps flick to bright red with a small
   glow card behind each, firing front car → back in step with the red band. Give the nearest car
   a 2–3° nose dip and rebound on 'stopped' (4.11 s). It is a material swap plus a pitch keyframe
   per car.
2. **Flat light again: soft overhead fill, no key, almost no cast shadows** (all frames). The cars
   have only faint darkening under them. The nearest car at 4.8 s barely sits on the asphalt.
   Stands, wall, grass and cars are all at one value, with no fall-off toward the far stands.
   The user's written rule (visual-quality-bar, "Lighting", 2026-11-28): "flat high fill was the
   fault; a low warm key with long, crisp shadows and weak fill fixed it". The approved v2 preview
   in decisions.md had exactly that warm raking key and per-car cast decals. This look dropped
   them. Falls short of airlift_lake and perlin_t100.
   **Fix:** bring back the look.py stadium light: a low warm key from behind-left, fill about 0.5,
   env about 0.2. Add a long cast-shadow decal per car (`world.cast`), and let the stands' shadow
   fall across part of the field and warning track. One pass in stadium_set.py and motion.py.
3. **The halted car ends under the button rail, and passing cars are clipped at the edge**
   (3.25–5.5 s). At 5.4 s the nearest stopped car spans about x 0.53–0.93 W. Its right third,
   including the right tail lamp where the brake event should land, is right of the rail line
   (0.815 W). At 3.6 s the closest car is cut by the right edge at y 0.62–0.82 H. At frame 0 a
   car is cut in the bottom-right corner under the rail. Same fault as review_motion1 #1, which
   was fixed in the old look and is back here.
   **Fix:** shift the final camera target about 0.1 W to the right (or halt the nearest car about
   one car length earlier) so its right edge ends at or left of 0.8 W, lamps above 0.68 H. Keep
   pass-by cars either fully in frame or fully out by the time the caption is up.
4. **A frozen end: about 1.75 s of the same picture** (3.75–5.5 s; strip panels 16–22 nearly
   identical). Once the red band is complete, only a slow camera drift remains. The bar is
   something new every 1–1.5 s, and a camera drift does not count. The cold check flagged
   4.5–5.5 s as nothing new.
   **Fix:** this closes mostly with bug 1. The nose dip at 4.11 s and lamps still lighting at the
   back add events. Then trim the preview's tail to about 0.6 s after 'stopped', or start B01.2's
   first event (the front car creeps on at +0.3 s) inside the clip.
5. **Frame 0: small subject, empty lower half** (0–1.0 s). The biggest, brightest thing is the
   LED board. The cars are about 50–80 px of a 720-wide frame, in a band at 0.4–0.6 H. The lower
   half is a bare curved lane and grass, with only one clipped car in the corner. The cold check
   could not name the subject at once. Falls short of perlin_t000 (payoff object big at frame 0).
   The five gate cars are now countable at 0.5 s (fixed from the old look), so this is about scale
   and framing, not content.
   **Fix:** start lower and closer, as in shots.yaml HOOK_LOW. Put a ring car whole and large in
   the lower-middle third at frame 0 (left of 0.8 W), with the gate column behind it, so cars fill
   the stage and the board sits above them, smaller.

## Taste points

1. **The red lane band.** By 3.75 s the lane under the queue is a solid flat red with a hard
   straight back edge across the lane. It reads as a painted red section, like a bus lane or a
   traffic-map colour, more than as brake light. It is the braess "red road" convention the
   stills use.
   - a) Keep as is: very legible "jammed here", consistent with the braess look, no effort.
   - b) Keep the band but feather the back edge and make it creep backwards visibly in step with
     the lamps (bug 1). It then reads as the wave travelling. Small to medium effort.
   - c) Drop the band in the hook and use only lamp glow plus a short red pool per car, saving the
     red lane for the top-down/map shots. More real-world, less diagrammatic, small effort.
2. **The LED board takes over the end frame.** From about 2.5 s the board grows to fill the top
   30 % and is the highest-contrast object, showing a static "30" for 4 s while the jam happens
   below it.
   - a) Keep: "30" next to the stop is the whole point of the hook.
   - b) Let the push-in tilt down so the board exits through the top (or ends half cropped) by
     about 3.5 s, and the queue fills the stage. Small camera change.
   - c) Dim the board one step once it reaches 30, so the red brake event is the brightest thing.
     Trivial.
3. **Stands detail** (only if the toy look is approved as is). The stands are bare stepped boxes:
   no crowd, masts, roof edge or floodlights.
   - a) Keep: a clean toy stadium, fast to render.
   - b) Add floodlight masts and a roof lip from world.py (they also justify the raking key in
     bug 2). Medium effort.
   - c) Add a sparse crowd as instanced low-poly figures in a few sections. More life, higher
     render cost.

Identical cars are not counted as a defect: the script says "25 identical cars".

## Accepted by the user (seen, not counted) and earlier bugs

- accepted.md covers the old dome look only (braess hatches, stand share, grey palette). None of
  it applies to this toy stadium with sedans. This look's stills are not yet approved.
- Earlier motion bugs (review_motion1/2), checked against this new render:
  - Five gate cars countable: **fixed**. At 0.5 s all five are in one column from the mouth.
  - Ring traffic passing the lens at frame 0: **present**, but clipped and under the rail
    (bug 3/5).
  - Halted car whole and left of the rail: **regressed** (bug 3).
  - Flat light: **regressed**. The warm key the user approved in v2 is gone (bug 2).

## Single weakest thing

"Stopped" is carried by red paint, not by the cars. The lamps look the same moving and stopped, so the punch of the hook lands on a colour change of the road.

## Opening check (advisory)

Answers as first written, from the 6 s phone sheet of `build/motion_toy.mp4` (the toy preview
these strips come from; the older `motion_preview.mp4` is the previous look), caption band cropped,
before reading anything else:

1. Question: "I can't really tell. Cars drive into a stadium track while a sign counts up to 30,
   then a red stretch appears on the track. Maybe 'what happens when 30 cars are on the loop?'"
2. Subject: white cars on a stadium oval, plus a "CARS nn" LED sign. In frame 0 the sign is the
   clearest thing. The cars are small, sit at the bottom left, and are not obvious at once.
3. Nothing new at 2.0, 2.5 and 3.0 s (count stuck at 30, the camera only pushing in on the sign).
   Nothing new at 4.5, 5.0 and 5.5 s (red band already there, frames nearly identical).

Script, first section VO: "Scientists in Japan added five cars to a circle, and the traffic
stopped." My question 1 is a **partial match**. "Cars added" reads through the 25 → 30 count.
"Stopped" did not read (the red band looked like paint), and "a circle" did not read in the
first seconds.
