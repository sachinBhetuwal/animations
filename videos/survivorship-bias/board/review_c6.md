# video-review · survivorship-bias · stage C · round 6

Frames: `board/hero_s01.png`, `hero_s02.png`, `hero_s03.png`, `hero_s03_wald.png`, `hero_s04.png`,
`hero_s05.png`, `hero_s06.png`, `hero_s07.png` (stills, so Motion is not scored).

## VERDICT: FAIL

Six of eight stills reach the bar, but the S04 hangar and the S07 podcast set are still built from
stand-in props (cloth-like "corrugated" walls, plain drums and boxes, a flat unlit exterior, a
featureless mannequin speaker and a flat cut-out crowd), and both score 3 on Models and Environment.

## Yardstick (from library/bar, before looking at the new frames)

1. **The hero is a solid, lit 3D object that fills the stage.** Examples: perlin's voxel mountain, the honest-map globe and cylinder. Frame 0 already shows the payoff object.
2. **Faces show light and shadow.** Each block or face has a lit side and a shadow side. Speculars show on the glass and the globe. No flat fill.
3. **Every surface has a material:** dirt, grass, stone or water texture on the voxels, wood grain on the desk, printed map paper. The newton-moon fail frames have none (flat green spheres, a grey box).
4. **The environment is designed for the topic:** dusk sky over endless terrain, a moonlit world, a chart-room desk. Never an empty field or a flat disc of ground.
5. **The idea is a physical prop doing the verb:** a noise slab, a cylinder wrapping the globe, measuring bars. It is never a thin glow line or a tiny arrow over the scene (newton-moon t4.9, ocean-waves).
6. **Lettering sits on the scene with no boxes.** It is set in the period style (honest-map) or coloured by role (perlin t130–140).
7. **No primitive stand-ins anywhere visible.** Background props count too. One placeholder object (a box house, a sphere canopy) is enough to make the user reject the whole frame.

## Scores

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail | Result |
|---|---|---|---|---|---|---|---|---|---|
| s01 bomber with holes | 4 | 4 | 4 | 5 | 4 | 4 | perlin_t000 (hero object on a rich sky) | none | pass |
| s02 armour + WRONG | 4 | 4 | 4 | 5 | 4 | 4 | honestmap_t050 (prop placed on the hero) | none | pass |
| s03 flight line 359/41 | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t010 strip (counting with objects) | none | pass (narrow) |
| s03 Wald memo desk | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 (object on a wooden desk) | none | pass |
| s04 hangar 54/39 | 4 (plane) / **3** (set) | **3** | 4 | **3** | 4 | 4 | honestmap_t015 | newtonmoon_s01_t0.0 (box house, flat backdrop) | **FAIL** |
| s05 2 in 5 burning | 4 | 4 | 4 | 5 | 4 | 4 | perlin_t115 (the idea shown as an event in the world) | none | pass |
| s06 armoured engines | 4 | 4 | 4 | 5 | 4 | 4 | perlin_t005 | none | pass |
| s07 podcast speaker | **3** | **3** | 4 | **3** | **3** | 4 | honestmap_t015 (desk props) | newtonmoon_s01_t0.0 (smooth placeholder forms) | **FAIL** |

## Defects, worst first

1. **S07 speaker and crowd (centre to top of frame): stand-ins carry the idea.**
   - The speaker is a smooth, featureless mannequin. There are no clothes, no fabric folds and no hair, the collar is a sculpted ring, and both forearms merge into one lump on the table.
   - The "unheard crowd" behind him is a wall of flat, soft-edged dark cut-outs. They have no volume and no rim light, and they read as 2D cards.
   - The back wall is a repeating blue diamond texture rather than real acoustic panels.
   - The desk props (clock, mug, mic, paper and pencil) are at honest-map desk level, which makes the figure look worse beside them.

   Fix:
   - Make the speaker a modelled figure: knit sweater with ribbing and sleeve folds, a hair mass, separate hands with fingers resting on the paper or holding the mug. Keep him dark and rim-lit if a silhouette is the intent, but give the silhouette real shape.
   - Rebuild the crowd as 3D busts with varied heights, a cool rim light on their shoulders and depth fall-off into haze, so you can tell it is a room of people.
   - Model the wall as acoustic foam or wedge panels with real relief, lit by the warm key.
2. **S04 hangar set (top 35 % of frame): placeholder geometry around a good hero.**
   - The "corrugated" walls hang in soft vertical waves with a hem at the floor, so they read as curtains, not sheet metal. The left panel looks like a green drape.
   - The drums are plain cylinders.
   - The workbench holds two untextured cubes (red and grey), and the tool rack is a row of grey sticks.
   - Through the door, the outside is a flat beige plane with a grey dome. It is unlit and has no shadows or sky, which is exactly the newton-moon flat-backdrop failure.
   - The lamp cones are flat translucent wedges.

   Fix:
   - Give the walls rigid ribbed corrugation with roof trusses and girders.
   - Give the drums rolled rims, bung caps, stencils and dents.
   - Put real crates (planked, stencilled) and real tools on a pegboard.
   - Show the airfield through the door, lit like hero_s03 (concrete, a Quonset, sky with clouds).
   - Replace the wedges with volumetric light shafts or just the lit pools on the floor.
   - Bring the camera lower and closer so the bomber and the round tray fill more of the stage (move the camera, never rescale).
3. **S03 flight line (middle band): the field reads as an endless CG tile.**
   - Identical bombers at identical angles and spacing run to the horizon with no edge to the field, so it reads as far more than 400.
   - The horizon has only three striped half-cylinder huts and a stacked-cylinder tower.
   - The empty bays are flat cyan tinted squares (decal-like) around two tiny chocks.

   It passes narrowly. To harden it:
   - End the rows at a visible taxiway or grass edge.
   - Vary heading and nose-art slightly, and add ground crew, fuel bowsers or carts between rows.
   - Give the huts ribs and doors.
   - Make the empty bays read through objects (oil stain, chocks, a parked tow bar, a crew member waiting) rather than a cyan glow rectangle.

Minor:
- S02's armour slab is oversized: it covers the whole cockpit and mid-fuselage like a tank hull. A plate shaped to the fuselage, with the canopy still visible, would read more as aircraft armour.
- S01 and S06 share the same cloud sea, plane and high three-quarter framing. They are fine as stills, but in sequence the sky beats risk the "nothing new happens" ocean-waves failure unless camera and light change clearly between sections (S05's darker overcast does this well).

## Single weakest thing in the set

The S07 speaker: a smooth clay mannequin with fused arms. It is the only human in the video and it
sits beside well-made desk props, so it reads as a placeholder at a glance.
