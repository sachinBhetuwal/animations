# Review C1 · braess-paradox · Gate C stills (5 heroes + 42 keyframes + safe sheet)

VERDICT: FAIL. The model town is a finished, well-lit world that holds its own next to the pass
frames. It fails on phone framing: the viewer's car is a speck in four key beats, the work end
sits under the captions, and the "close the shortcut" payoff barriers are too small and dark to
read. The city also has flat grey roofs and a street sign that is mounted wrong.

No step 0 (stage C stills, no opening video). No `accepted.md`, no earlier verdicts, no
`board/references/`. `library/bar/motion.md` does not exist. The bar memory file was read.

## Yardstick (pass vs fail traits)

1. The hero is big and readable at phone size from frame 0 (perlin_t000 mountain, survivorship
   bomber, airlift canoe). In the fail frames it is a few pixels (newtonmoon apple).
2. Every large surface has a material (voxel textures, wood desk, riveted plane, varnished
   planks). Fail frames have flat discs and plain colour.
3. A directional key light with real cast shadows and near/far separation.
4. A designed, topic-fitting environment, never a void.
5. The idea is carried by props doing the verb (plates clamp, the map wraps, columns rise).
   Thin abstract marks only support it.
6. Lettering lives in the scene with no boxes. Since 2026-11-28 it also needs a physical carrier
   with perspective and shadow.
7. Something new every 1–1.5 s (fail strips: the same picture for 4 s).
8. Fail traits: primitive stand-ins, a tiny hero, thin overlays doing the explaining, a static
   picture.

## Scores (1–5)

M = models, S = surfaces, L = light/depth, E = environment, X = explanatory objects,
Mo = motion (a→b pairs only, so partial), P = phone composition. Lettering does not cap any
frame (the signs are carriers, not floated text), but see BUG 4.

| Frame(s) | M | S | L | E | X | Mo | P | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 = key_B01.1_a | 4 | 3 | 4 | 4 | 4 | – | 4 | perlin_t000 (frame-0 poster) / – |
| key_B01.1_b | 4 | 3 | 4 | 4 | 4 | 4 | 4 | survivorship_t005 (props do the verb) / – |
| key_B01.2_a, _b | 4 | 3 | 4 | 4 | 5 | 4 | 4 | honestmap_t105 (lettering in the world) / – |
| key_B01.3_a | 4 | 3 | 4 | 4 | 4 | 4 | 4 | perlin_t100 / – |
| key_B01.3_b | 4 | 4 | 5 | 5 | – | 4 | 3 | perlin_t000 / – |
| key_B02.1_a, _b | 4 | 4 | 5 | 5 | 4 | 4 | 3 | honestmap_t015 / – |
| key_B02.2_a, _b | 4 | 4 | 5 | 5 | 4 | 3 | 3 | perlin_t130 / oceanwaves_t022 strip (only thin strips change) |
| key_B02.3_a, _b | 4 | 3 | 5 | 4 | 4 | 4 | 3 | airlift_lake (close prop) / – |
| hero_s02 = key_B02.4_b, key_B02.4_a | 4 | 4 | 5 | 5 | 4 | 4 | 3 | perlin_t130 / – |
| key_B03.1_a, hero_s03 = key_B03.1_b | 4 | 4 | 5 | 5 | 4 | 4 | 3 | honestmap_t060 / – |
| key_B03.2_a, _b | 4 | 4 | 5 | 5 | 4 | 4 | 2 | – / newtonmoon_s01_t0.0 (hero is a few pixels) |
| key_B03.3_a | 4 | 4 | 5 | 5 | 4 | 4 | 3 | perlin_t140 / – |
| key_B03.3_b, key_B03.4_a | 4 | 4 | 5 | 5 | 4 | 4 | 5 | airlift_air_cubes / – |
| key_B03.4_b | 4 | 4 | 5 | 5 | 4 | 4 | 3 | – / – |
| key_B04.1_a, _b | 4 | 4 | 4 | 5 | 4 | 4 | 4 | perlin_t005 / – |
| key_B04.2_a, _b | 4 | 4 | 4 | 5 | 4 | 4 | 2 | – / newtonmoon_s01_t0.0 (tiny hero) |
| key_B04.3_a, _b | 4 | 4 | 4 | 5 | 5 | 4 | 3 | honestmap_t010 strip (counting with objects) / – |
| key_B04.4_a, hero_s04 = key_B04.4_b | 4 | 4 | 4 | 5 | 5 | 4 | 3 | survivorship_t008 (payoff) / – |
| key_B04.5_a, _b, key_B04.6_a | 4 | 4 | 4 | 5 | 4 | 4 | 2 | – / newtonmoon_s01_t0.0 (tiny hero) |
| key_B04.6_b | 4 | 4 | 4 | 5 | 4 | 4 | 3 | – / – |
| key_B05.1_a, hero_s05 = key_B05.1_b | 4 | 4 | 5 | 5 | 3 | 4 | 3 | – / newtonmoon_s01_t4.9 (key verb drawn too small) |
| key_B05.2_a | 4 | 4 | 5 | 5 | 4 | 4 | 3 | honestmap_t105 / – |
| key_B05.2_b, key_B05.3_a, _b | 4 | 3 | 4 | 4 | 4 | 4 | 4 | perlin_t000 / – |

Frames that would pass outright: key_B03.3_b and key_B03.4_a. key_B04.1_b comes close.

## Bugs (worst first)

1. **"Your car" is a speck in the beats that hinge on it** (key_B03.2_a/_b, B04.2_a/_b,
   B04.5_a/_b, B04.6_a). At TOWN_WIDE the white car is about 35 px wide, about 12 px on a
   phone. The white ring is the only thing that reads. B04.2 is the hero "click" beat. The
   frames fall short of every pass hero and match newtonmoon_s01_t0.0's tiny apple. The plan
   already asks for a follow camera (B03.2: zoom 1.35, pin eases after the car). **Fix:**
   frame these beats like key_B03.3_b/B03.4_a, which work: zoom 1.35–1.7 with the pin on the
   car. In B04.2, cut the BEFORE and NOW runs into two pushes, or use a zoom of about 1.3 that
   still shows both bridges. Do not scale the car up; move the camera.
2. **TOWN_WIDE puts the work end under the caption band** (every wide town frame; see
   safe_heroes.png). The caption box covers the work towers (y about 1340–1560), and the
   bottom junction where both ways reach work sits at the band's top edge. Arrivals at work
   (B03.2 "the other", B04.6 "pull into work") will happen under the captions. The bottom 18 %
   is empty fields. In B04.3 the right count sign also edges into the button-rail outline
   (x about 810–940). **Fix:** fit the network plus work above y ≈ 1300. The cleanest way is
   to move the work towers beside the end road (left and right of the junction) instead of
   below it, then pin the camera about 100 px higher. Keep the trip-time sign clear of the top
   band by seating it lower beside the village. Move the right count sign about 60 px left.
3. **The "close the shortcut" barriers do not read at phone size** (key_B05.1_a, hero_s05,
   B05.2_a). Each barrier pair is about 90 px wide. The striped faces turn away from the low
   key and read as dark brown fences, not the bright orange-and-white barriers of frame 0, so
   the "same prop as the opening" rhyme is lost on the payoff verb. Compare
   survivorship_t005/t008, where the verb prop is big and bright. **Fix:** do the planned push
   on the shortcut at 0.4 s (zoom about 1.5 and hold through the slam). Turn the barriers so
   the striped faces catch the key light. Keep the amber lamps lit.
4. **The W 42 St sign is a camera-facing card on a rooftop** (hero_s01, B01.1–B01.3, B05.2_b,
   B05.3). Its post stands on a roof between water tanks. The sign faces the lens squarely, has
   no foreshortening and casts no shadow, so it reads close to the floated label the user
   rejected ("the new emdash for ai videos"). The town's HOME/WORK and BRAESS'S PARADOX signs
   do this right: posts in the ground, shadows. **Fix:** plant it on a sidewalk corner pole at
   the avenue (or hang it from a signal mast arm), true vertical, so it foreshortens about
   0.8× at phi 52 and casts a shadow on the asphalt. Keep the same size and colour.
5. **Flat grey city roofs** (all city frames). From this top-down camera the roofs are the
   biggest surfaces after the asphalt: flat light grey planes with one white cube each. This
   is the "flat or pale material" check. The asphalt, facades and water tanks are finished;
   the roofs are not. **Fix:** a tar or gravel roof texture with seams, plus 1–3 bulkheads,
   AC units, skylights and a darker parapet coping, varied per building. Keep the water tanks.
6. **Large flat grass in the close shots** (key_B02.3_a/_b). The lower half of the frame is
   untextured green. The windmill is cut at the left edge and the second bridge at the bottom
   right, inside the caption band, so the frame feels unplanned next to airlift_lake. **Fix:**
   give the grass mown stripes or a clover/noise texture like the fields. Frame the bridge
   lower and more central, or let the camera tilt so the far bank fills the bottom.
7. **Speed trails read as white blobs stuck to the cars** (key_B02.3_a, the red and pink
   cars). **Fix:** thin streaks that taper and fade behind the car, or none, so they stay an
   abstract line.
8. **Falling props have no shadow cue** (hero_s01/B01.1_a barriers over moving cabs,
   key_B03.1_a shortcut slab over the left bridge). In a still, the barrier rails cross three
   cabs and the slab covers a car with no shadow under either, so both read as clipping.
   **Fix:** give each falling prop a ground shadow that sharpens as it lands. Make the cabs
   stop short of the landing line, so the barriers in B01.1 land on empty asphalt (check this
   in motion).

## Taste points (the user decides)

1. **Stamped repetition.** The 16 village houses use one mesh in a grid (only roof and wall
   colour vary). All town cars share one body. The work blocks are identical boxes with the
   same roof drum.
   - (a) Keep as is. It reads as a tidy model-railway town, and it is small on screen.
     No effort.
   - (b) Add 2–3 house variants (two-storey, L-shape, porch) and jitter rotation by ±8°, plus
     2 more car bodies (hatchback, van). Moderate effort; richer in the close shots
     (B02.3, B03.3_b).
   - (c) Only vary the cars. Low effort; the cars are what the eye follows.
2. **The trip-time billboard is huge** (wider than the village). It reads perfectly, but it is
   the one object out of scale with the model.
   - (a) Keep. Readability is worth more here.
   - (b) Make it a roadside gantry over the home road (truss, catwalk, two legs) at the same
     on-screen size. Moderate effort; it then belongs to the road system.
   - (c) Shrink it about 20 % and rely on the BUG 2 reframe. Low effort; slight readability
     loss.
3. **S04 cool shift** (B04.1–B04.6). The shadows survive, but the grade turns grey-blue and
   loses the warm-key richness the user asked for.
   - (a) Keep. It marks the trap clearly.
   - (b) Cool only the sky fill and dim the key 15 % without desaturating, so the shadows stay
     crisp and warm-edged. Low effort.
4. **The BEFORE car looks exactly like "your car"** (key_B04.2_a: white car, white ring). The
   plan asked for a pale ghost.
   - (a) Keep. "You, before" works as a reading.
   - (b) Make it a 40 % translucent car with a dashed ring, per plan. Low effort; separates
     BEFORE from NOW at a glance.
5. **"TRIP TIME" row in the top caution band** (y about 220–270). This is a nit.
   - (a) Keep.
   - (b) Lower the sign about 60 px as part of the BUG 2 reframe.

## Accepted by the user / earlier bugs still open

- There is no `accepted.md` and there are no earlier verdicts, so nothing was waived and
  nothing is carried over.
- The user's 2026-11-28 lighting fix (low warm key, long crisp shadows) is visibly in place
  in the town and city frames.

## Single weakest thing

The viewer's own car, the avatar the whole argument follows, is about 12 px on a phone in
B03.2, B04.2 (the click), B04.5 and B04.6.
