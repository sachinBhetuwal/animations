# Review C3 · newton-moon hero stills (hero2_*)

VERDICT: FAIL. The orchard and space worlds are now real assets and clear the fail frames easily, but the cannonball and the falling Moon are still thin cyan tubes and ghost beads. The s02 apple and branch are still stand-ins. s05 has a blurry ground, a stray line artifact and a house that changed since s01.

## Yardstick (from library\bar)

1. One hero object, solid and lit, fills most of the stage width (perlin terrain block, honest-map globe and cylinder). It is never a few pixels.
2. The idea is a physical prop that does the verb: noise slab, wrapped cylinder, measuring bars as solid blocks. It is never a thin line or glow drawn over the scene (fail: newtonmoon_t4.9, oceanwaves strips).
3. Every surface carries a material (voxel grass/dirt/stone, wood desk, globe paper, glass). Nothing is flat colour or a smeared texture.
4. Shading is crisp and consistent, with one light logic per shot and clear near/far separation.
5. A designed environment fits the topic and is never empty. A stylised look is fine if it is finished and consistent.
6. Lettering is set in the scene with no boxes, and it sits above the caption band.
7. Nothing important sits under the bottom ~30 % caption band or on the right-hand rail.

No `motion.md`. No `board\references\`: judged against the bar and the decisions.md look ("moonlit orchard" plus lit textured Earth, cratered Moon).

## Scores (1–5)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|
| hero2_s01 | 4 | 4 | 3 | 5 | 3 | 3 | pass perlin_t100 (world depth) / fail newtonmoon_t0.0 (hero apple and Moon still small in a wide shot) |
| hero2_s02 | 3 | 3 | 3 | 3 | 4 | 4 | pass honestmap_t015 (single hero on a backdrop) / none direct; apple and branch read as procedural |
| hero2_s03_fire | 3 | 3 | 4 | 4 | 3 | 3 | pass perlin_t115 (idea as a prop in a landscape) / fail oceanwaves_t052 (glow beads on a line) |
| hero2_s03 | 4 | 4 | 4 | 4 | 2 | 3 | pass honestmap_t075 (big lit globe) / fail newtonmoon_t4.9 (the idea is a thin cyan line over the scene) |
| hero2_s04 | 4 | 4 | 4 | 4 | 3 | 4 | pass honestmap_t080 (measurement as solid bars) / fail newtonmoon_t4.9 (Moon side: glowing line) |
| hero2_s05 | 3 | 3 | 3 | 4 | 3 | 3 | pass perlin_t100 / fail newtonmoon_t2.4 (dim, murky ground, hero not lit) |

Motion is not applicable: these are stills.

## Defects, worst first

1. **Cannonball and paths (s03, s03_fire).** In the orbit shot, the one object that "falls all the way around" is a set of dim grey translucent ghosts on the ring, nearly invisible. The idea is carried by thin translucent cyan tubes, which is the newtonmoon_t4.9 / oceanwaves_t052 failure. In s03_fire the ball is five semi-transparent peach beads skewered on a cyan tube, so it reads as glass beads, not iron shot.
   **Fix:** one solid dark-iron PBR ball (metallic, with a specular highlight) that does the flying. Scale it up about 3× in the orbit shot so it reads at phone size. Give it a short solid smoke/heat ribbon behind it. Draw the landed arcs as solid tapered ribbons that fade toward the cannon, not uniform glowing tubes. Drop the onion-skin beads (or keep at most one faint previous position).
2. **s02 apple and branch.** The apple is a dark maroon ellipsoid with no stem dimple and no calyx, plus glitter-noise speckle, so it reads as a cherry or plum. The branch is a constant-diameter tube with speckle noise. The leaves are one cloned card. The lighting is a studio key from the front-left, while the Moon behind should backlight everything: no rim light on apple or leaves.
   **Fix:** use the s05 apple asset (it has the dimple and stem) with a striped red/yellow skin texture. Use a tapering, forking branch with a bark texture, like the s01 tree. Add leaf-card variation (size, tilt, colour). Make the key light come from the Moon side with a strong rim, the way the honestmap_t015 globe catches its light.
3. **s05 ground, artifact and continuity.**
   - The bottom ~40 % is a smeared, low-resolution ground texture.
   - A thin dark-blue line crosses the ground at y≈1540–1610 px, a stray object or leftover pull line.
   - The apple floats unlit with no contact shadow, so it looks pasted on.
   - The house is grey stone in s01 and dark brick in s05.

   **Fix:** use a high-resolution grass/soil texture or keep the s01 grass blades down to the camera. Remove the stray line. Light the apple from the Moon (rim) plus window spill, and give it a soft contact shadow, or make the hover obvious. Use one house material in both shots.
4. **s01 hero scale and light.**
   - The apple (~90 px) and the Moon (~75 px) are the two heroes of "does the Moon fall too?", yet both are tiny. The apple sits at x≈940, against the right rail.
   - The bottom 45 % is a featureless grass wall.
   - Stars render as short diagonal dashes that read as rain.
   - There are no Moon shadows from the tree, and no window spill on the grass.

   **Fix:** move the camera or angle so the apple's fall runs through the centre third and the Moon is at least 2–3× bigger, which can be done with a longer lens without rescaling geometry. Raise the horizon so the grass foreground is ≤30 %. Use round point stars. Cast tree shadows on the grass and add warm window spill.
5. **s03_fire mountain and cannon.**
   - The cannon, the hero of the beat, is ~25 % of the frame width up in the top-left corner. The mountain takes ~60 % of the frame.
   - The snow cap is a fluffy cotton pad.
   - The mountain base ends in a hard white rim on a flat, blurry Earth-texture plane.
   - The carriage trail is a single flat plank.

   **Fix:** frame tighter on the cannon and the first arc, so the cannon and ball span at least half the width. Blend the base into the Earth with a displaced, textured skirt. Give the snow cap a real snow material with slope falloff, and give the trail a bracketed timber build.
6. **s04 Moon side.** The Moon's minute-drop is a glowing cyan line, and the Moon is shown only at the start. The left half proves its fall with solid strobe apples.
   **Fix:** mirror the left: solid Moon strobes along the path (3–4 lit Moon copies fading in), with the cyan kept as a thin trace only. Move "5 m" on the right so it does not sit on the path.

## Single weakest thing

hero2_s03: the payoff idea, the cannonball falling all the way round, is carried by thin translucent cyan rings with near-invisible ghost balls. A big solid ball does none of the verb.
