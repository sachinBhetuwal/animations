# Review C1 · beaker-scale · hero stills + key frames

VERDICT: FAIL. The kitchen set, warm light and brass plaques reach the bar, but the hero hand, the
close-up scale, the shoelace legs and the arrow-heavy force frames do not. Several frames also break
the user's rules or contradict their own caption.

Not run: Step 0 cold-viewer check. No motion preview was given.
No `accepted.md`, no earlier stage C verdicts, and the decisions.md Design section is empty.
No `board/references/`.

## Yardstick (pass vs fail traits)

1. One solid, lit hero object fills most of the width, above the caption band (perlin_t000, honestmap_t015, survivorship_t002).
2. A designed world fitting the topic, with real depth: sky and clouds, a wooden desk, a lake. Never a flat colour or a primitive disc of ground (fail newtonmoon_s01_t0.0).
3. Materials you can name at phone size: riveted steel, varnished wood, glass with bands. Not smooth vertex colour.
4. The idea is carried by a prop doing the verb (plates clamp on, a map wraps, glass air cubes). Lines stay thin guides, never the carrier (fail newtonmoon_s01_t4.9, oceanwaves strips).
5. Lettering is designed and set in the world: period serif, "WRONG" in the sky, terrain labels. No boxes.
6. No primitive stand-ins near the lens: no sphere-blob trees, no box houses, no featureless slabs.
7. Each frame reads at a glance, with nothing confusing or contradictory on screen.

## Scores

Axes: Mod = models, Surf = surfaces, Light = light and depth, Env = environment,
Expl = explanatory objects, Ph = phone composition. Motion is n/a: these are keyframes, not 0.5 s strips.

| Frame | Mod | Surf | Light | Env | Expl | Ph | Closest pass / fail |
|---|---|---|---|---|---|---|---|
| hero_s01 / key_B01_1_a | 3 | 3 | 4 | 4 | 4 | 4 | honestmap_t015 / – |
| hero_s02 / key_B02_1_a | 3 | 3 | 4 | 4 | 4 | 4 | honestmap_t015 / – |
| hero_s03 | 2 | 3 | 3 | 3 | 2 | 4 | – / newtonmoon_s01_t4.9 (diagram over scene) |
| hero_s04 | 4 | 3 | 4 | 4 | 4 | 4 | perlin_t130, honestmap_t050 / – |
| hero_s05 | 4 | 3 | 4 | 4 | 3 | 3 | honestmap_t065 / – |
| hero_s06 / key_B06_1_b | 3 | 3 | 4 | 4 | 3 | 4 | honestmap_t050 / – |
| key_B01_1_b | 3 | 3 | 4 | 4 | 4 | 4 | honestmap_t015 / – |
| key_B01_2_a | 2 | 2 | 3 | 3 | 4 | 4 | – / newtonmoon_s01_t0.0 (smooth slab near lens) |
| key_B02_1_b | 3 | 3 | 4 | 3 | 2 | 4 | – / – |
| key_B03_1_a | 3 | 3 | 4 | 4 | 4 | 4 | honestmap_t015 / – |
| key_B03_1_b | 3 | 3 | 4 | 4 | 3 | 4 | – / – |
| key_B03_2_a | 2 | 3 | 3 | 3 | 4 | 4 | – / newtonmoon_s01_t0.0 |
| key_B03_2_b | 2 | 3 | 3 | 3 | 2 | 4 | – / newtonmoon_s01_t4.9 |
| key_B03_3_a | 2 | 3 | 3 | 3 | 2 | 4 | – / newtonmoon_s01_t4.9 |
| key_B03_3_b | 3 | 2 | 4 | 4 | 3 | 2 | – / – |
| key_B03_4_a | 3 | 3 | 4 | 4 | 4 | 4 | honestmap_t015 / – |
| key_B03_4_b | 3 | 3 | 4 | 4 | 3 | 4 | honestmap_t065 / – |
| key_B04_1_a | 3 | 3 | 4 | 4 | 4 | 4 | perlin_t115 / – |
| key_B04_1_b | 4 | 3 | 4 | 4 | 4 | 4 | perlin_t115 / – |
| key_B04_2_a | 2 | 3 | 4 | 4 | 4 | 4 | perlin_t130 / newtonmoon_s01_t0.0 (clay hand) |
| key_B04_2_b | 2 | 3 | 4 | 4 | 2 | 4 | – / oceanwaves_t052 (line clutter) |
| key_B05_1_a | 3 | 3 | 4 | 4 | 4 | 4 | perlin_t130 / – |
| key_B05_1_b | 4 | 3 | 4 | 4 | 4 | 4 | perlin_t130 / – |
| key_B05_2_a | 3 | 3 | 4 | 3 | 2 | 4 | – / newtonmoon_s01_t4.9 |
| key_B05_2_b | 2 | 2 | 3 | 2 | 4 | 4 | – / newtonmoon_s01_t0.0 (primitive legs, wrong place) |
| key_B05_2c_a | 4 | 3 | 4 | 4 | 3 | 4 | survivorship_t005 / – |
| key_B06_1_a | 3 | 3 | 4 | 4 | 3 | 4 | honestmap_t015 / – |

safe_heroes.png was used to check the caption band and button rail. Only B03_3_b and hero_s05 break them (see bugs 7 and 9).

## Bugs, worst first

1. **Pointing hand: black "strap" bands and an orange halo** (hero_s01, s02, B02_1_a, B03_1_b, B03_3_b, B03_4_a/b, B06_1_a, and frame 0).
   - The window-mullion shadow falls on the back of the hand as crisp, near-black L-shaped bands. They read as a brace or tape strapped to the hand.
   - The left edge of the hand also glows orange like an emissive outline.
   - This falls short of the clean hero models in survivorship_t002 and airlift_lake.
   - Fix: keep the window gobo off the hand, or give its shadow a wide penumbra so it is a soft gradient. Remove the orange rim/SSS glow.
2. **B02_1_b contradicts its caption.** The fingertip sits on the glass rim while the caption says "never touches the glass".
   - Fix: hold the fingertip clearly above the rim with a visible gap. Lower the camera a little so the air gap shows against the background.
3. **A phantom dark slab inside the water** (s01, B01_1_b, B01_2_a large, B03_1_b, B03_4_a/b, B06_1_a). The window shadow lands on the glass's back wall or floor and shows through the water as a slanted dark object.
   - Fix: exclude the glass and water from receiving that shadow, or let it fall only on the table behind.
4. **"+4" in a dark rounded pill on the LCD** (B03_1_b, B03_4_b with an orange leader, B06_1_a). This is a pill badge and breaks no-pill-labels.
   - Fix: show the +4 in the LCD's own seven-segment style, as a small second field or a "Δ +4" segment line. No rounded box. The thin leader in B03_4_b can stay.
5. **"Let go" hand is a waxy clay hand rising from the tabletop** (B04_2_a, B04_2_b, B05_1_a clipped at the left edge).
   - It has no nails, no skin detail and no arm, and it is a different model from the pointing hand. It falls to newtonmoon placeholder level.
   - Fix: reuse the skinned pointing-hand model, with a forearm entering from the frame edge, and show the fingers actually releasing the beam or pan.
6. **Shoelace frame B05_2_b is a primitive stand-in.**
   - The jeans are untextured tapered tubes that fade to transparent.
   - A stray grey ring circles each ankle.
   - The arms enter horizontally at knee height and belong to no one.
   - The bathroom scale stands on the kitchen tabletop (same wood, same window gobo, table edge at y≈760), so the person reads as standing on the table.
   - Fix: give it its own floor (floorboards or tile, a baseboard behind, a lower camera), denim with folds and weave, and no ankle rings. Show the person bent over with their own arms coming from above.
7. **B03_3_b pool card is flat clip-art and breaks the safe zones.**
   - The stick figure and flat arrows sit far below the rest of the frame's quality.
   - The card's right third (arm, right arrow) sits under the button rail and runs off the frame edge.
   - The scale's "5" is clipped at the left edge.
   - Fix: bring the card fully inside x<900 and the LCD fully into frame. Replace the art with a painted or photo-style swimmer, or with a small 3D swimmer in a water tank.
8. **The ping-pong ball's tether reads as a rigid red rod, not a thread** (s04, s06, B04_1_a, B04_2_a/b, B05_*, B06_1_b). The ball looks like a lollipop on a stick, which undercuts "held under by a thread" and "cut the thread".
   - Fix: a thin cream cotton string about 1/3 of the current width, with a twist texture and a knot at the anchor.
9. **hero_s05: the LEFT plaque is clipped at the frame edge** and reads "EFT".
   - Fix: reframe to include it, or crop the whole plaque out.
10. **The steel ball stops reading as steel.**
    - In hero_s05 and B05_2c_a it turns teal with a white outline, which looks like a blue plastic ball.
    - In B04_1_b it is dark matte, closer to black plastic.
    - Fix: polished chrome with environment reflections in every frame. Show emphasis with light or a thin rim, not a recolour.
11. **B04_2_b ghost glasses are unreadable and show the wrong motion.** Four wireframe glasses spin about their own centres in an X, crossing the hand and the table. The pans actually rise and fall with the beam; the glasses don't fan out.
    - Fix: two faint ghosts of the whole beam, pans and glasses tilted ±8° about the pivot, or a short wobble of the real balance.
12. **Force-arrow clutter** (hero_s03, B03_2_b, B03_3_a, B05_2_a, hero_s05).
    - There are 7–9 thick filled arrows in up to four colours.
    - The big up/down pair floats beside the blob or finger instead of acting on it.
    - B05_2_a has four unexplained arrows. At phone size it reads as a textbook diagram (newtonmoon_s01_t4.9).
    - Fix, within the abstract-lines rule (thinner, not props): at most 3 thin arrows, each anchored on the object it acts on. Let the props do the verb: the finger visibly bobs up, the water level rises, the LCD ticks.
13. **Featureless scale slab near the lens** (hero_s03, B01_2_a, B03_2_a/b, B03_3_a). In close-ups the scale front is a smooth white tube filling the bottom third, with no buttons, seam, logo or feet.
    - Fix: add a tare/on button pair, a parting seam, a printed brand or unit mark, and slight plastic micro-texture.
14. **Minor glitches.**
    - B03_1_b: the ripple ring pokes outside the left glass wall.
    - A blue emissive glow leaks at the left pan rim (s04, s06, B04_1_a, B05_*).
    - Fix: clip the ripple to the inner wall radius, and remove the blue rim light or its bloom.

## Taste points

1. **Glass and water realism.** The glass is clean CG with no refraction, no meniscus and no base thickness, and the water reads grey. The submerged finger looks the same as in air.
   - (a) Keep as is: stylised and readable.
   - (b) Add refraction offset at the surface, a meniscus and a thick glass base. Medium effort, and the biggest gain in "this is water".
   - (c) A faint blue tint plus caustics on the table. Low effort, moderate gain.
2. **Camera axis in the kitchen-scale section.** About 10 of the 30 frames share one straight-on front axis (B01_1, B01_2, B02_1_b, B03_1, B03_4, B06_1_a), and the B03 close-ups share another. Neighbouring beats mostly differ only by zoom (camera-variety rule).
   - (a) Keep: there is some variety (B02_1_a, B03_3_b).
   - (b) Move 2–3 beats to a low side or over-the-shoulder angle (e.g. B01_2, B03_1, B03_4). Low to medium effort.
3. **The balance wides leave the bottom ~35% as empty table.**
   - (a) Keep: room for captions.
   - (b) Push in 10–15% so the balance fills the width, with the plaques still above the caption.
4. **Scissors floating in the water with no hand** (hero_s06, B06_1_b).
   - (a) Keep as a symbol.
   - (b) Scissors above the glass, held by the same hand, with the blades reaching down.
   - (c) No scissors: a thin dashed snip mark across the thread.

## Accepted by the user / earlier bugs still open

None: no `accepted.md` and no earlier stage C verdicts.

## Weakest single thing

The pointing hand: strap-like black shadow bands and an orange halo, in about a third of the frames, including frame 0.

## Opening check (advisory)

Not run: no motion preview was given.
