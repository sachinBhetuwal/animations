# Review C4 · newton-moon · hero2 stills (S01–S05)

VERDICT: FAIL. A big step up from the rejected S01 draft (real leaf-card trees, a stone farmhouse, photo-textured Earth and Moon, a modelled cannon), but S02's apple is still a plain sphere on a cylinder twig, S01's hero apple floats unattached in the sky, S03's orbit runs under the button rail and through the caption band, and four of six frames score 2–3 on at least one axis.

Reviewed against `library\bar\` (16 pass stills, 4 pass strips, 4 fail stills, 2 fail strips). No `board\references\` folder exists for this video, so the ceiling is the pass library plus the memory bar. The frames are single stills, so Motion was not scored.

## Yardstick (shared by the pass frames, missing from the fail frames)

1. **One solid hero fills the stage.** perlin_t000/t005 terrain and honestmap_t050/t065 cylinder + globe span 60–90 % of the width. In the fail frames the apple is a few pixels and the tree fills under half the width.
2. **Every surface carries a material.** Voxel dirt/grass/stone textures, desk wood grain and the globe's map print. Nothing is a flat vertex colour or a smooth untextured primitive.
3. **Directional key light with a clear shadow side and speculars.** The perlin blocks have bright tops and dark sides, and the globe has a hot specular and terminator. Cast or contact shadows ground objects so nothing floats.
4. **A designed backdrop with depth.** A dusk gradient horizon, a moonlit far terrain wall (perlin_t100), a wooden desk running to dark. Never an empty field.
5. **Ideas are lit solid props doing the verb.** The glass cylinder, the wrapped map sheet, gold bars, stacked terrain slabs. They are not thin glowing lines over a scene (fail 4.9 s, ocean-waves strips).
6. **Lettering is set in the scene without boxes** and clear of the hero: "3× wider", "height map", "Continentalness".
7. **Phone-safe composition.** The hero sits in the upper ~65 %, and nothing important is under the caption band or the right-hand rail.
8. **Physically coherent.** Objects rest on something, scale reads, and there are no geometry artefacts (no white backfaces, no hovering parts).

## Scores (1–5; PASS needs ≥ 4 on every applicable axis)

| Frame | Models | Surfaces | Light & depth | Environment | Explanatory | Composition | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero2_s01 | 3 | 4 | 3 | 4 | 2 | 3 | perlin_t100 (night world with depth) | newtonmoon_s01_t0.0 (same set-up; the hero apple is again not readable as the subject) |
| hero2_s02 | 2 | 3 | 2 | 2 | 3 | 4 | honestmap_t015 (single hero sphere) | newtonmoon_s01_t5.9 (Moon disc on empty sky + primitive foliage) |
| hero2_s03_fire | 3 | 4 | 4 | 4 | 4 | 3 | perlin_t115 (idea as an object in a landscape) | none |
| hero2_s03 | 4 | 4 | 3 | 4 | 3 | 2 | honestmap_t050 (globe + prop around it) | newtonmoon_s01_t4.9 (path as a glowing line over the scene) |
| hero2_s04 | 3 | 3 | 3 | 3 | 3 | 3 | honestmap_t080 (measurement bars beside the hero) | newtonmoon_s01_t4.9 (thin glowing fall line, tiny apple) |
| hero2_s05 | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t015 (lit hero on a textured ground) | none |

Every frame has at least one score below 4.

## Defects, worst first

1. **S02: the apple is a sphere primitive and the twig is a cylinder.** This is the centre of frame, the one hero object in the shot.
   - The apple at (550–700, 1050–1195) is a perfect dark-maroon sphere on a straight black stem, so it reads as a cherry. It has no dimple, no skin streaking and no colour variation. This is the exact "vertex-coloured spheres" trait the user rejected in newtonmoon_s01_t0.0.
   - The branches are straight untextured cylinders.
   - The leaves are glossy plastic cards, lit from the front, and several show white edges: (0–40, 230), (280, 480), (760, 770).
   - The Moon sits directly behind them, yet nothing is backlit or rim-lit. In the real shot the branch and apple would be silhouettes with a bright rim.
   - The environment is an empty star field from y 1200 down.
   - **Fix:** use the textured apple model already shown in hero2_s05 (skin speckle, stem, dimple) and hang it from a real bark branch mesh. Light the shot as a silhouette with a strong Moon rim light, so the apple keeps a red rim and the leaves read as dark shapes with lit edges. Add a faint orchard treeline or hill silhouette along the bottom so the sky is not a void (honestmap_t015 has a real surface under its hero).
2. **S01: the hero apple floats in mid-air, squashed, with no stem or branch.** Crop (890–990, 830–905): a wide red ellipsoid with a hard white rim highlight sits beyond the end of the branch, attached to nothing. It is about 5× the size of the tree's other apples, so the scale breaks, and it sits at the right edge beside the rail zone.
   - Also white or blank leaf cards at the top right: (960, 340) and a white crescent at (935, 490).
   - **Fix:** hang the hero2_s05 apple model on a visible stem from a branch tip, at fruit scale relative to the others, and frame it centre-left (x 400–700, y 600–1000). Fix leaf backface or alpha shading so no card renders white.
3. **S03: the orbit tube runs under the right-hand button rail and through the caption band, and the cannon is unreadable.**
   - The outer cyan tube runs along x 1000–1065 from y 800 to 1300 (the rail zone) and sweeps through y 1380–1510 under the caption.
   - The cannon at the summit is about 60 px, a brown speck.
   - The atmosphere is a flat blue outline ring standing off the limb, which reads as a 2D stroke.
   - The cyan paths are thick lines, not props (fail trait 4.9). Compare honestmap_t050, where the idea is a lit glass object.
   - **Fix:** move the camera (do not rescale geometry) so Earth and the full orbit sit inside x 80–930 and above y 1330. Make the falling paths a chain of lit cannonball copies or a solid ribbon with shading. Replace the outline ring with a soft limb-scattering shell that hugs the planet.
4. **S01 / S05: flat light, so nothing is grounded.**
   - Both frames are evenly lit with moonlight fill. No object casts a shadow (the tree, the house, the S05 apple in the grass), and there is no warm spill from the lit windows onto the grass.
   - There is no aerial perspective: the far orchard rows in S01 are as crisp and dark as the mid-ground.
   - The sky is a flat navy with sparse stars and no horizon glow (compare perlin_t100's horizon band and haze, and honestmap_t015's specular).
   - **Fix:** use a Moon key light with shadows (the S04 left panel already gets tree shadows: reuse that rig), warm window light pooling on the grass, a contact shadow under the apple, a pale horizon glow behind the orchard and distance fog on the back rows.
5. **S01 foreground grass renders as black blades.** Crop (0–540, 1500–1920): about a third of the blades are pure black (unlit backfaces or alpha fringe), and they fill the bottom 20 % of the frame. **Fix:** two-sided lighting or normals flipped toward the camera on the grass cards, and blades darkened by shading, never black.
6. **S04: the apple's fall is a thin red glowing streak, and the panels' materials don't match.**
   - Left panel: the fall is a hairline red line (x 215–240, y 290–1265), the fail-4.9 trait. The apple itself is about 40 px at the foot of the ruler.
   - Right panel: the ruler is a flat emissive orange bar, while the left one is wood.
   - The right "5 m" collides with its ruler: the "m" overprints the post at x 820–840.
   - The Moon sits on the bottom end of the ruler as if it were skewered.
   - **Fix:** show the fall as 5–6 solid lit apple copies spaced down the wooden ruler (a strobe), with the apple at least 120 px. Give both rulers the same wood material. Put the right "5 m" to the left of the ribbon. End the ruler at the Moon's limb, not through it.
7. **S03_fire: the cannon is not seated, and the mountain is a smooth cone.**
   - The wheel bottoms float a few px above the summit.
   - The trail beam juts off the summit into empty space (50–230, 790–890).
   - The snow cap is a smooth white blob.
   - Where the cone meets the Earth there is a straight white fog seam (y ~1500–1540).
   - The cannon, the actual actor, spans only about a third of the width, high in the frame, above about 600 px of empty black sky.
   - **Fix:** set the wheels and trail on a flattened rock ledge, sculpt ridges, gullies and snow in the creases into the mountain, and blend the base into the terrain. Move the camera closer and lower so the cannon and flash fill about 60 % of the width in the upper half (perlin_t005: the hero fills the stage).

## Single weakest thing

The **S02 apple**: a smooth dark sphere on a stick, front-lit against a full Moon, in the poster shot of the video's question. It is the same placeholder-primitive look that got the first draft called "total bullshit", and the good apple model already exists in hero2_s05.
