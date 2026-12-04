# Review C2 · beaker-scale · new media frames + fix check

VERDICT: FAIL. The night-lamp balance close-up and the real pool photo reach the floor. The
shoelace vignette's shoes are smooth clay lumps right at the lens, and the notebook pages are a
bare graph-paper texture. Neither is at the bar's level yet.

Not run: Step 0 cold-viewer check (no motion preview given).
No `accepted.md` and no `board/references/`. The decisions.md Design section was read: the mixed
media (notebook pages for the why, a real pool photo, a 3D bathroom vignette) and the golden
window / night lamp lighting are the chosen look. Stylised notebook drawing is not marked down
for not being photoreal, but it must look finished and rich.

## Yardstick (pass vs fail traits)

1. One solid, lit hero fills most of the width, above the caption band (perlin_t000, honestmap_t015, survivorship_t002, airlift_lake).
2. A designed world with depth that fits the topic: a dusk sky, a wooden desk, a cloud sea, a lake, a wind tunnel. Never a flat or empty backdrop.
3. Nameable materials at phone size: voxel textures, wood grain, riveted steel, varnished planks, glass with bands.
4. The idea is carried by a prop doing the verb (map wraps the globe, plates clamp on, glass blocks of air). Thin lines stay guides (fail: newtonmoon_s01_t4.9, oceanwaves strips).
5. Lettering belongs to the world (period serif, "WRONG" in the sky). No boxes.
6. No smooth primitive stand-ins near the lens (fail: newtonmoon_s01_t0.0 sphere canopy, box house, disc ground).
7. Directional light with real shadows and warm/cool contrast; nothing reads ambiguously.

## Scores

Axes: Mod = models (for drawn pages: drawing finish), Surf = surfaces, Light = light and depth,
Env = environment, Expl = explanatory objects, Ph = phone composition. Motion n/a (stills).

| Frame | Mod | Surf | Light | Env | Expl | Ph | Closest pass / fail |
|---|---|---|---|---|---|---|---|
| hero_s03 = key_B03_2_b (identical files) | 3 | 3 | 3 | 3 | 4 | 4 | no 2D page in the bar / – |
| key_B03_2_a | 3 | 3 | 3 | 3 | 4 | 4 | honestmap_t015 / – |
| key_B03_3_a | 4 | 3 | 3 | 3 | 4 | 4 | – / – |
| key_B03_3_b (photo) | 5 | 5 | 4 | 4 | 3 | 4 | airlift_lake (real-world richness) / – |
| key_B05_2_a | 3 | 3 | 3 | 3 | 3 | 3 | – / – |
| key_B05_2_b | 2 | 3 | 4 | 4 | 4 | 4 | survivorship_t005 (prop doing the verb) / newtonmoon_s01_t0.0 (smooth shoes near lens) |
| hero_s06 = key_B06_1_b (identical files) | 3 | 4 | 4 | 3 | 3 | 4 | honestmap_t050 (glass prop on wood) / – |

safe_heroes.png was used for the caption band and button rail. Nothing important sits under the
rail. B05_2_a's purple loop touches the caption box (bug 3).

## Bugs, worst first

1. **B05_2_b: the shoes are primitive clay lumps at the lens.**
   - Each shoe is a closed teal blob on a white sole: no collar opening for the ankle, no tongue, no eyelets.
   - The laces are flat zigzag strips lying on the surface. The pulled ends rise from the toe area, not from the top eyelets.
   - A pale ring still circles each jeans hem (C1 bug 6, "ankle ring"), so the legs read as standing behind the shoes, not inside them.
   - Both arms enter from the upper right, so the shoulders sit about 180 px right of the legs.
   - This falls to newtonmoon_s01_t0.0 (smooth primitive geometry near the lens) and is far below the bomber detail in survivorship_t002.
   - Fix: use a real sneaker model (CC0 download, ask first) or build one with a collar opening and the ankle inside, a tongue, 5 eyelet pairs, laces threaded through the eyelets and rising from the top pair into the fingers, a canvas texture and a sole edge with tread. Make the hem ring a clearly coloured sock, or remove it. Centre the shoulders over the legs.
2. **hero_s06 / B06_1_b: the thread is still a coral bead chain** (C1 bug 8, partly fixed).
   - At phone size it now reads as a thin red line, which is better.
   - At full size it is a fat string of pink beads with no knot.
   - Fix: off-white cotton about half the current width, a finer twist, and a small knot at the anchor cone and at the ball.
3. **B05_2_a: the purple loop runs into the caption box.** Its bottom (y≈1375) touches the caption top (y≈1370).
   - Fix: move the drawing (or the page camera) up about 60 px, or make the loop an ellipse hugging the glass. Don't shrink the glass.
4. **B03_2_a: the scale buttons are faceted rings.**
   - The ON/TARE rings show about 12 flat facets.
   - The parting seam cuts straight through both buttons.
   - They are mostly under the caption, so this is minor.
   - Fix: smooth bevelled buttons (64+ segments) set just above the seam line.
5. **B05_2c_a (seen on the safe sheet): the lifted steel ball is still a teal ball with a white outline** (C1 bug 10, still open in this frame). It reads as blue plastic next to the white ping-pong ball.
   - Fix: the same chrome as on the pan. Show emphasis with light or a thin rim, as in hero_s05, which is now fixed.

## Taste points, worst first

1. **The notebook pages are a bare graph-paper texture filling the frame** (hero_s03, B03_3_a, B05_2_a). There is no notebook, no page edge, no desk and no shadow, and the ink is clean vector with flat fills. At phone size it reads closer to a digital whiteboard than to a page from this kitchen.
   - (a) Keep as is: clean and readable, and the drawn hand in B03_3_a already adds warmth.
   - (b) Lay the page as a real notebook on the same oak table: page edge, spiral or binding, soft shadow, a pencil, the window light across it, camera slightly tilted. Medium effort. It ties the why section to the 3D world, and the environment would likely score 4.
   - (c) Add only marker or ink texture to the strokes and visible paper grain. Low effort, small gain.
2. **The pool photo (B03_3_b) clashes with the rest.** It is a saturated cyan, styled fashion portrait (eyeliner, posed). Everything else is warm amber, and nothing in the frame shows "lighter".
   - (a) Keep as is: a real person makes the line instantly relatable.
   - (b) Grade it warmer and less saturated, with a slow push-in to where the waterline crosses the body. Low effort.
   - (c) A different photo where the waterline visibly holds the body up (half in, half out). This needs a new download, so ask first. Bigger gain on the idea.
3. **The hero_s06 background is near-black and empty.**
   - (a) Keep: the night-lamp mood was the user's pick, and the warm key with long shadows reads well.
   - (b) Add faint blurred kitchen shapes (as in the night balance wides) so it still feels like the same room. Low effort.

## Accepted by the user / earlier bugs

Accepted by the user: none (no `accepted.md`).

C1 bugs, checked on the frames given:
- 1 Hand strap shadows: fixed (hero_s01, sheet).
- 2 B02_1_b gap: fixed.
- 3 Phantom slab: not visible in these frames.
- 4 +4 pill: fixed (segment style).
- 5 Clay hand: fixed (skinned hand with forearm).
- 6 Shoelace frame: own floor and arms from above fixed. The ankle ring and primitive shoes are still open (bug 1).
- 7 Pool card: fixed (replaced by a photo, inside the safe zones).
- 8 Thread: partly fixed (bug 2).
- 9 LEFT plaque: fixed.
- 10 Steel colour: fixed in hero_s05, still open in B05_2c_a (bug 5).
- 11 Ghost glasses: now whole-beam ghosts, fixed.
- 12 Arrows: hero_s03 has 4 arrows in 2 colours, each anchored on the blob or finger; B05_2_a has 2 crossed-out arrows. Within intent.
- 13 Scale slab: buttons and seam added, but faceted (bug 4).
- 14 Blue pan-rim glow: fixed.

Closed taste points from C1, not raised again: glass and water realism, camera axis, empty table
in the wides, and the scissors floating with no hand (still floating in hero_s06, with no contact
shadow).

## Single weakest thing

The B05_2_b sneakers: lace-less clay lumps with no opening, filling the middle of the frame right
at the lens.
