# Review C1: newton-moon hero stills (Gate C)

VERDICT: FAIL. The orchard frames (S01, S02, S04 left, S05) show the same placeholder models as the
rejected `fail/newtonmoon_s01_*` frames: the same sphere-blob canopy, the same box farmhouse, the
same flat ground disc. And in every frame the explanations are carried by thin glowing lines over
the scene, not by solid props.

Reviewed against: `library\bar\BAR.md`, all 16 pass stills, 4 pass strips, 2 fail strips, 4 fail
stills, `visual-quality-bar.md`, and the decisions.md Design section ("moonlit orchard", and since
2026-11-22 "realistic (photoreal, cinematic) look; no Blender; build everything in ManimGX itself").
There is no `board\references\` folder, so there is no topic ceiling to judge against; I used the
pass frames and the decisions.md look.

## Yardstick (what the pass frames have and the fail frames lack)

1. **Every hero object is built from many real pieces.** Voxel terrain has hundreds of blocks with
   grass, dirt and stone faces; the globe has a mapped texture with borders. No single primitive
   stands in for a complex object.
2. **Surfaces carry texture.** Dirt-pixel sides, a wood-grain desk, a map texture, glass. No large
   area is flat colour.
3. **The environment is a designed place with depth.** Dusk horizon, a voxel landscape behind,
   moonlit stars, a desk receding into dark. The ground and backdrop read as material, not as a
   gradient on a disc.
4. **The idea is a big solid lit prop that does the verb.** A noise slab, a glass cylinder, the
   map sheet wrapping round the globe, voxel stacks, gold bars. Where the pass frames use lines,
   they ride on a solid object (perlin_t140's curves next to the stacks; honestmap_t075's bars on
   the limb). The fail frames use a thin cyan line and a tiny arrow as the explanation.
5. **The hero fills the stage.** It spans most of the width and is readable at phone size. The
   fail frames' apple is a few pixels and the tree fills under half the width.
6. **Lettering is set in the scene without boxes.** Serif or Noto lettering lit on the scene.
7. **Motion is new every 0.5 to 1.5 s, made by the prop.** This does not apply here: all the frames
   are single stills.

## Scores

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory objects | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 1 | 1 | 2 | 2 | 1 | 2 | none | newtonmoon_s01_t4.9 (practically identical: same tree, house, cyan line plus gold arrow) |
| hero_s02 | 1 | 1 | 2 | 2 | 1 | 1 | honestmap_t075 only in intent (a measure from the hero) | newtonmoon_s01_t5.9 (sky, smooth Moon disc, blob canopy at the bottom) |
| hero_s03_fire | 2 | 3 | 3 | 2 | 2 | 3 | honestmap_t015 (textured lit globe as hero) | none for the Earth; the cannon and mountain are primitive like the fail set |
| hero_s03 | 2 | 3 | 3 | 2 | 2 | 3 | honestmap_t050 in idea (rings round a globe), not in execution | oceanwaves_t052 (thin glow lines drawn over a lit object) |
| hero_s04 | 1 | 1 | 2 | 1 | 1 | 3 | perlin_t130 in layout only (side-by-side comparison) | newtonmoon_s01_t4.9 (left panel); right panel is a flat 2D diagram on plain navy |
| hero_s05 | 1 | 1 | 2 | 2 | 1 | 2 | none | newtonmoon_s01_t2.4 / t4.9 (the same frame as hero_s01) |

Motion does not apply (stills only). No frame scores 4 or more on every axis.

## Defects, worst first

1. **Orchard models are unchanged from the rejected draft** (hero_s01, s02, s04 left, s05). The
   canopy is about 12 smooth dark-green spheres. The farmhouse is a grey box with a wedge roof and
   two flat orange squares for windows. The trunk is a smooth brown tube. The ground is one flat
   gradient disc and the hills are a flat blue band. Pixel for pixel this is
   `fail/newtonmoon_s01_t0.0` and `t4.9`, which the user called "total bullshit". **Fix:**
   - Tree: build the canopy from thousands of instanced leaf cards with an alpha leaf texture,
     around a branching bark-textured trunk with real limbs.
   - Farmhouse: stone or timber walls with textures, a thatched or tiled roof with thickness,
     recessed window frames lit from inside.
   - Ground: a displaced grass field with grass cards or a grass texture, fallen leaves and a
     fence line, and hills with tree silhouettes on the ridge.
   - Bar: aim for the block count and per-face texture of pass/perlin_t005 and perlin_t100.
2. **Orchard Moon is a smooth cream disc with no craters** (hero_s01, s02, s04 left, s05). It is
   worse than the fail frame's Moon, which at least had maria. It is also not the textured space
   Moon from hero_s03. **Fix:** use the same textured, cratered Moon globe in both worlds (as
   decisions.md planned), lit with a terminator, and make it larger in S02, where it is the hero.
3. **Every explanation is a thin line over the scene.**
   - S01/S05: a 1 px cyan line and a tiny gold arrow to a few-pixel apple (identical to
     fail/newtonmoon_s01_t4.9).
   - S02: a dashed gold line from the apple to the Moon.
   - S03: hairline cyan orbits and two tiny arrows on a stone a few pixels wide.
   - S04: cyan and gold hairlines, a green dashed line, and flat 2D "5 m" lettering.

   This is the ocean-waves failure ("thin gold line on the water") and the newton-moon failure
   together. **Fix:**
   - Make the apple a hero-sized textured fruit (skin speckle, stem, leaf) and give it a solid lit
     motion trail (a stretched glassy ribbon, or ghost apples every 0.1 s).
   - S03: make the cannonball paths solid lit tubes (`open_tube`) of visible thickness, with ghost
     cannonballs along them. Make the stone a cannonball 3 to 4× bigger.
   - S04: make the 5 m measure a solid gold ruler or post standing in the scene, like the gold bars
     in pass/honestmap_t080. Do not use a hairline bracket.
4. **The hero apple is a few pixels in every orchard frame** (S01: about 20 px at the foot of the
   line; S04: about 15 px). The video's first object cannot be read on a phone. **Fix:** push in so
   the apple and its branch fill a third of the frame on the drop, as perlin_t000 fills the stage
   from frame 0. The tree should fill at least 80% of the width.
5. **The S04 right panel is a flat 2D diagram on plain navy.** It has no environment, no
   ground, no lighting and no Earth. "Never a plain single-colour background" is a stated user
   rule. **Fix:** put the Moon's drop in the lit space world: the textured Earth limb below, the
   Moon above, and a solid gold ruler between its start and end positions, like
   pass/honestmap_t075.
6. **The S03 cannon and mountain are primitives.**
   - The cannon is two smooth cylinders with no carriage, wheels or metal material.
   - The mountain is a cream draped cone with no rock texture, perched on the North Pole at a
     scale that reads as a toy.
   - The smoke is grey spheres and the muzzle flash is flat orange 2D shards.

   **Fix:**
   - Cannon: a cast-iron barrel with reinforcing rings and a muzzle swell, on a wooden carriage
     with spoked wheels, PBR metal plus wood grain.
   - Mountain: a rock- or snow-textured peak with displaced ridges.
   - Smoke and flash: volumetric or billboard smoke puffs with soft alpha, and a lit flash that
     lights the barrel.
7. **Phone composition.**
   - S02: the canopy and the apple sit inside the caption band (y ≈ 1340 to 1640 of 1920). The
     caption "The Moon?" overlaps the canopy.
   - S03: the bottom of the orbit and the stone (y ≈ 1320 to 1370) touch the caption band.
   - S01/S05: the lower 40% of the frame is an empty dark-green gradient.

   **Fix:** keep the hero above y ≈ 1340, and fill the lower field with designed foreground
   (grass, fence, fallen apples) rather than empty gradient.
8. **Captions are boxed** (dark rounded rectangle) in all frames. The pass frames use the same
   CC-style box, so this matches the user's caption preference. It is not a defect, only noted.

## Single weakest thing in the set

The orchard tree: a cluster of smooth green spheres on a tube, reused unchanged in four of the six
frames. It is the exact model the user already rejected, and the hook rests on it.
