# Review C1 · phantom-jam hero stills (hero_s01–s08, safe_heroes)

VERDICT: **FAIL**. The stadium looks unfinished: an untextured grey floor, no contact shadows under
any stadium car, white boxes for floodlights, a yellow cube for a lamp, and huge empty bands of floor
and seats. It sits nearer newton-moon's placeholder world than perlin or survivorship. Two frames
also have content glitches: s05's ghost car melts into the orange car, and s02's slowdown line
fades to black.

## Yardstick (from the pass vs fail library)

1. Every surface carries material: voxel texture, wood grain, rivets, map paper, cloud volume. Fail
   frames have flat untextured colour and a flat ground disc.
2. Objects sit in light. Pass frames have shading, shadows or volumetric depth, and objects never
   float.
3. The hero fills the stage: the globe, plane, canoe or mountain takes 50–90 % of the width. Fail
   frames have small heroes and large empty sky or ground.
4. The environment is designed and specific (desk, cloud sea, lake with mountains), never a big
   empty plane.
5. The idea is a solid object doing the verb: plates clamp on, a glass cylinder, a noise slab.
   Thin marks stay thin and are only accents.
6. Lettering belongs to the world (map lettering, sky lettering) and reads at phone size.
7. Props are finished. Nothing reads as a stand-in primitive: sphere-blob trees, box houses,
   cube lamps.

## Scores

| Frame | Beat | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| hero_s01 | B01.1 stopped | 3 | 2 | 2 | 3 | 4 | 2 | perlin_t100 (inside the world) | newtonmoon_s01_t0.0 (untextured ground, toy-level props) |
| hero_s02 | B02.3 faded out | 3 | 2 | 2 | 3 | 3 | 3 | perlin_t100 | newtonmoon_s01_t0.0 |
| hero_s03 | B03.1 you | 3 | 2 | 2 | 3 | 4 | 3 | survivorship_t002 (hero big and close) | newtonmoon_s01_t0.0 (flat surfaces) |
| hero_s04 | B04.1 jam knot | 3 | 2 | 3 | 3 | 4 | 3 | perlin_t100 | newtonmoon_s01_t2.4 (props in an empty flat floor) |
| hero_s05 | B05.1 two metres | 3 | 2 | 2 | 3 | 2 | 2 | honestmap_t080 (measurement as objects) | newtonmoon_s01_t4.9 (idea unclear over a plain scene) |
| hero_s06 | B06.1 LED replay | 2 | 2 | 2 | 3 | 4 | 2 | honestmap_t105 (in-world lettering) | newtonmoon_s01_t5.9 (one object in a big empty frame) |
| hero_s07 | B07.1 7:50 | 3 | 2 | 3 | 2 | 4 | 3 | perlin_t000 (stylised but rich) | newtonmoon_s01_t0.0 (flat ground plane, toy houses) |
| hero_s08 | B08.1 five away | 2 | 2 | 2 | 2 | 3 | 2 | honestmap_t015 | newtonmoon_s01_t0.0 (box building, flat ground) |

Motion: not applicable (single stills). Lettering: the LED board (s06) and the gantry (s07) are
in-world dot-matrix. There are no boxes or floating words, so lettering caps nothing.

## Bugs (worst first)

1. **No contact shadows on any stadium car (s01–s06, s08).** The cars have floor reflections but no
   darkening where the tyres meet the floor, so they look pasted on or hovering. The s03 orange car
   and the s08 gate queue show it most. The plan's "two soft shadows per car" from the floodlights
   is not in the pixels. The highway cars in s07 do have shadows, so this is a stadium rig problem.
   Falls short of survivorship_t002 and airlift_lake, where objects sit in their light.
   **Fix:** turn on shadow-casting for the two floodlight keys and check that the 200 m floor disc
   or the dome does not blow up the shadow map (the braess lesson). Add an AO or contact darkening
   under each car. Pull fill down so shadows read, as in the user's "low key, crisp shadows, weak
   fill" note.
2. **Floor and stadium surfaces are flat colour (every stadium frame).** The concrete is near-uniform
   grey with a few seams. The "CC0 concrete scan, tyre scuffs, old base-path stains" are not
   visible. The wall is a plain navy band, the dome is dark flat panels, and the seats are one
   capsule stamped in identical rows. Surfaces score 2 everywhere. Compare perlin's textured blocks
   and the canoe's wood. **Fix:** a real concrete albedo and roughness map with scuffs and stains at
   floor scale, varied by distance. Add padding and advertising texture to the wall band, plus
   per-seat colour jitter, aisles and railings.
3. **Primitive stadium props.**
   - Floodlights (s01–s04, s06) are bare white emissive boxes.
   - The s08 gate is grey box beams with a yellow cube for its "amber rotating lamp", and there is
     no roll-up door.
   - The s06 scoreboard is a cube with a large unlit black underside slab.

   These read like newtonmoon_s01_t0.0's box farmhouse. **Fix:** model floodlight banks as frames of
   lamp heads with housings and a visible beam haze. Give the gate a door frame, a roll-up door,
   real beacon lamps (domed amber lens on a base) and stencilled lettering. Give the board a trussed
   housing with lit edges, and light or texture its underside.
4. **s05: the ghost car overlaps the orange car.** Translucent orange wheel discs sit across the
   orange car's rear wheel (bottom left, about px 0–200, 1080–1300) and read as a render glitch. The
   counting is also unclear. There are two gold strips (a big pale one and a small saturated one,
   offset to the side of the car's nose). The plan's "two tick-spaces wide" cannot be counted, and
   the frame is an oblique with the orange car cut by the left edge, not the planned GAP_SIDE
   profile. Falls short of honestmap_t080. **Fix:** use the GAP_SIDE camera as planned, with both
   cars whole and filling about 90 % of the stage width and the ticks running along the floor
   between them. Make one gold strip, exactly between the old and new bumper positions and lined
   up on two ticks. Slide the ghost hatch into the gap, not into the orange car.
5. **s02: the slowdown line fades to black, not to nothing.** It runs red, then dark brown and black
   for its last third (about px 650–770, 1090–1250), so it reads as a skid mark or a black paint
   stripe. **Fix:** fade its opacity or emission to zero. It is unlit, so it must never darken
   below the floor.
6. **s01: the caption covers the hook's hero.** In safe_heroes the caption sits on the rear lamps
   and red pool of the braking car (about px 60–500, 1130–1420). The nearest car is also cut off at
   the left edge, against the plan's "halts at px ~(720, 1150)". The top ~45 % of frame 0 is empty
   seats, and the gate with the five cars and the LED board corner (CARS 30) are both out of frame.
   At the "stopped" moment nothing on screen says "five more". **Fix:** use the planned HOOK_LOW
   framing: the gate mouth upper left, the halted car centre right above px 1300, the LED corner in
   TOP. Lower the camera's look-up so the stands take at most about 25 % of the frame.
7. **s08: four cars at the gate, not five, and no count.** The undo beat shows four queued cars, and
   the LED board with "CARS 25" is not in frame. A half car is clipped at the right edge under the
   button rail and caption band (about px 920–1080, 1350–1700), and about 50 % of the frame is
   empty grey floor. **Fix:** show five cars in the tunnel mouth and put the LED count in TOP. Frame
   the gate larger so the floor is no more than about 30 %, and keep the passing ring car out of
   the rail zone or let it pass fully.
8. **s06: the board face is too small, with a big dead black slab.** The display covers about 40 %
   of the width (planned about 85 % of STAGE_CORE). The dot rings are about 330 px wide, and px
   940–1200 is solid black underside. The text reads "RUN 1 25", which can be read as one number
   (the plan had "RUN 1 · 25"), and a grey stray block sits between the rows. **Fix:** move the
   camera closer, or widen the face to the planned board, until it fills about 85 % of the width.
   Add the "·" separator or set the count on its own line in larger digits. Remove the stray block.
9. **s07: the bottom ~40 % is a flat green plane.** The ground is untextured grass with no detail,
   like newtonmoon_s01_t0.0's flat ground disc. **Fix:** tilt the camera up, or add embankment
   slope, fences, verge texture, the on-ramp (planned on screen left, not in frame) and field
   texture. Let the jam fill more of the frame.
10. **s03: the caption sits on the orange car's lamps and plate,** and the side mirrors are orange
    balls on stalks at roof height, which look toy-like close up. **Fix:** raise the car about
    150 px in frame (move the camera, don't rescale). Model proper mirror housings on the hatch.
    This matters for every close shot.

## Taste points

1. **The car asset level (all frames).** These are the braess low-poly hatches, as chosen in
   decisions.md: recognisable, but flat satin with rectangle lamps and plates. A stylised series
   look is legitimate (perlin passes stylised), but close up in s03 and s05 they read as game
   placeholders.
   - (a) Keep them as they are and fix the light and shadows only. Low effort; series match.
   - (b) Detail the hatch: bevelled lamp lenses with emissive inner shapes, panel gaps, tyre
     sidewall texture, chrome trim. Medium effort; holds up at 1.6 m.
   - (c) Use a CC0 car model for the close-up hero (the orange car) only. Needs a download OK;
     mixed fidelity risk.
2. **The stands' share of the frame (s01–s04).** The empty seat bowl takes 35–45 % of many frames.
   - (a) Keep it: it sells "a real stadium".
   - (b) Lower the camera tilt so floor reflections and cars dominate and the stands become a band
     of about 25 %.
   - (c) Add atmosphere (floodlight haze, a darker upper tier) so the stands recede and the cars
     pop.
3. **Overall palette (stadium).** It is grey on grey with teal seats; red and orange do pop, which
   is good.
   - (a) Keep it.
   - (b) Warm the key slightly and let the floor go darker and glossier, so brake light streaks
     carry more of the frame (the plan's "mirrors brake lights" idea).

## Accepted by the user / earlier bugs

- `accepted.md`: none exists, so nothing is waived.
- Earlier verdicts: none (this is the first C review). Nothing to check.
- Library note: no references in `board/references/` for this topic.

## Single weakest thing

The stadium floor and lighting together: an untextured grey plane under shadowless cars. It is in
every stadium frame, and it is what makes the world read as unfinished.

## Opening check

Not run: stage C hero stills, no motion preview video.
