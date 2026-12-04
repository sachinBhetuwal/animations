# Review C3: survivorship-bias hero stills (independent)

VERDICT: FAIL. Only hero_s03_wald reaches the floor. hero_s03 is still a top-down carpet of
thumbnail planes with cyan icon stickers on a flat tiled floor. Each of the four sky frames sits on
the same blurred, unlit cloud deck under a plain gradient, and nothing lights the plane in it, so
light and environment stay at 3.

Bar used: `library/bar/` (16 pass stills, 4 pass strips, 4 fail stills, 2 fail strips), `BAR.md`,
and memory `visual-quality-bar.md`. There is no `library/bar/motion.md` and no
`board/references/`. Design note in `decisions.md`: look "dusk patrol", all models generated in
world.py, and the user rejected the pink/purple dusk sky. Motion is not scored because these are
single stills.

## Yardstick (shared by the pass frames, absent from the fail frames)

1. **One big solid hero** at 60–90 % of frame width in the middle of the stage (perlin mountain,
   honest-map globe and cylinder). In the fail frames the hero is small or lost.
2. **Finished surfaces everywhere**, the ground included: block textures, globe map, wood grain.
   The fail frames show smooth vertex colour, a grey box house and a flat ground disc.
3. **Directional light that shapes the form**: a lit side and a dark side, a specular hotspot, and
   the hero clearly separated from what is behind it.
4. **A designed, topic-fitting world seen in depth**: a dusk horizon over a dark plain, a desk
   receding from a low camera. Never one flat plane filling the frame.
5. **The idea as a solid prop doing the verb**: a glass cylinder, terrain slabs, tiled Greenlands.
   Never glow outlines, rings or specks drawn over the scene.
6. **Counting with big countable objects**: 14 Greenlands, three stacked slabs. Never hundreds of
   specks.
7. **Lettering set in the scene**: no boxes, readable at phone size, clear of the caption band
   and the right-hand rail.

## Scores (1–5; PASS needs ≥ 4 on every axis; motion n/a)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 4 | 4 | **3** | **3** | 4 | 4 | perlin_t000 (one hero centred over a horizon) | none on the hero; the deck is as flat as the newtonmoon_s01_t0.0 ground disc |
| hero_s02 | 4 | 4 | **3** | **3** | **3** | 4 | honestmap_t050 (a prop added to the hero) | newtonmoon_s01_t4.9 (an effect laid over the hero, not acting on it) |
| hero_s03 | **2** | **2** | **2** | **2** | **2** | **3** | honestmap_t010 strip (counting), far below it | newtonmoon_s01_t0.0 (primitive buildings, tiny repeated objects, flat ground) |
| hero_s03_wald | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 / t105 (a prop on a wooden desk) | none |
| hero_s04 | **3** | **3** | **3** | **3** | **3** | 4 | honestmap_t085 (hero + lettered numbers) | newtonmoon_s01_t0.0 (featureless ground fills the lower half) |
| hero_s05 | **3** | **3** | **3** | **3** | 4 | **3** | perlin_t130 (several props counted) | newtonmoon_s01_t0.0 (soft primitive blobs: the fire sphere) |
| hero_s06 | 4 | 4 | **3** | **3** | 4 | 4 | honestmap_t050 (a solid prop fitted to the hero) | none on the hero |
| hero_s07 | **3** | **3** | 4 | 4 | 4 | 4 | honestmap_t015 (a designed room around one object) | newtonmoon_s01_t0.0 (flat stand-in figures) |

Since round 2, three frames have moved up. hero_s03_wald is fixed: its table now reads 0→240,
1→68, 2→29, 3→12, 4→10. The s06 cowls now wrap their nacelles. The s07 frame has a person,
foam that casts shadows and a lit ON AIR box. hero_s03 has not moved.

## Defects, worst first

1. **hero_s03: 400 planes are still a woven carpet seen almost straight down.**
   - The camera looks down at about 70°. Each plane is about 45 px wide, so the field reads as a
     pattern, not as aircraft.
   - The 41 missing planes are flat cyan outline icons on dark-blue square tiles: 2D stickers, the
     thin-glow trait of newtonmoon_s01_t4.9 and oceanwaves_t052.
   - The three Quonset doors at the top are ribbed half-cylinders with flat orange rectangles, the
     box-and-wedge stand-ins of the newton farmhouse.
   - The flat grey tiled floor fills about 75 % of the frame, and its soft dark streaks have
     nothing casting them.

   **Fix:**
   - Drop the camera to a low three-quarter view (15–25° above the ground) over a flight line, so
     the rows recede: near planes about 250–400 px wide, far rows giving the scale. Treat the field
     the way perlin_t100 treats its terrain wall.
   - Show each of the 41 losses as a solid empty hardstand: a painted parking outline, wheel
     chocks, an oil stain, no plane. Replace every cyan sticker with one.
   - Replace the floor with textured concrete or a tarmac apron, with expansion joints and wear.
     Put a dusk or overcast horizon behind the far rows.
   - If 400 cannot be shown at that scale, show a large readable block (for example 40 planes, 4
     of them empty stands) and let the lettering carry 359/41, as honestmap_t010 counts 14 tiles,
     not 400.
2. **The sky frames (s01, s02, s05, s06): an unlit plane pasted over a blurred cloud floor.**
   - The plane has no key direction: wings and fuselage are lit evenly, with no warm rim, no cool
     underside, no haze between plane and deck, and no shadow on the deck.
   - The deck is low-frequency foam, like whipped cream, with no cumulus tops, no gaps and no
     shadowed valleys. Its lower third (about y 1450–1920) smears into blurry blue streaks.
   - It meets the plain blue-to-cream gradient sky along a hard horizontal seam: y≈600 in s01,
     y≈550 in s02, y≈520 in s06.
   - The same backdrop repeats unchanged in four of eight frames.

   **Fix:**
   - Put a visible sun or a bright sky patch in frame, with a matching warm key on the plane. Add
     a cool bounce from the clouds underneath and a soft shadow, or a darker patch, on the deck
     below the plane.
   - Replace the deck with lit cumulus: billboard or displaced cloud tops with shadowed valleys,
     sharper near and hazier far. Blend the horizon into a haze band instead of a hard edge.
   - Vary the backdrop per section (time of day, cloud height, camera angle) so s01, s05 and s06
     are not the same picture.
   - Bar: perlin_t000/t100, where the sky and horizon give the hero its light and depth.
3. **hero_s04: the hangar is still a stage set, and the engine cartridges read as a pincushion.**
   - The back "wall" is a blue draped curtain with a wavy hem under a strip of corrugation, not a
     hangar door.
   - The two pendant lamps are dark cones that throw no pool of light, so the floor gets the same
     even wash.
   - The floor is a flat grey grid with a ghost X-shaped shadow under the tail.
   - About 20 upright cartridges stand on each nacelle like pins, next to glowing cyan rings,
     which reads as "bullets growing out of the engines" rather than "expected hits".

   **Fix:**
   - Build the wall as ribbed corrugated steel doors with a lit door frame. Give each lamp an
     emissive bulb, a cone of light and a bright pool on textured concrete, and give the plane a
     crisp contact shadow.
   - Take the cartridges and rings off the nacelles. The tray of 39 gold rounds and 15 empty
     sockets already carries the count, so keep it as the hero prop.
   - Mark the engine deficit on the plane with its clean cowls alone (bare metal, no holes), or
     with 15 dark empty dents that catch light, never with glow rings.
4. **hero_s05: the fire is a glowing orange sphere, and the near falling plane looks broken.** On
   both burning engines the flame is a soft orange ball with a white core, the same primitive-blob
   trait as the newton canopy. The near plane's right wing is a thin blade spearing into the smoke,
   and its oversized tail fins make it read as a different model. The healthy three are small
   (about 25–30 % width each) and bunched in the centre. The subtitle "one engine hit · example
   estimate" has a heavy grey outline that looks smudged on the pale sky.

   **Fix:**
   - Replace each fire sphere with stretched flame sprites trailing back from the cowl into the
     smoke stream, and add scorch on the nacelle.
   - Re-pose the near falling plane in a readable three-quarter roll (no edge-on wing).
   - Stagger the formation in depth so one healthy plane is big in the foreground.
   - Set the subtitle with a thin dark shadow, not a thick outline.
5. **hero_s02: the armour plate floats, and the impact is a glow blob.** The curved riveted plate
   stands upright beside the canopy, occluding the right nacelle without touching the fuselage.
   The hits are a yellow bloom over the fuselage, flat grey triangle shards, and whole cartridges
   (brass case and all) flying off, which reads as ammunition, not deflected rounds.

   **Fix:**
   - Seat the plate flush on the cockpit side, wrapping the fuselage, with a contact edge.
   - Deflect bare bullet slugs with short motion trails, and spark particles with lit geometry,
     off its face.
   - Make the debris 3D shards and remove the bloom from the fuselage.
6. **hero_s07: the people are stand-ins.**
   - The host is a black wooden-mannequin body: visible segment joints at the shoulder and elbow,
     a stump forearm raised, a blocky torso.
   - The figures behind are flat 2D black cut-outs, shaded only by the warm glow.
   - The microphone grille renders as a wireframe mesh.
   - The lower 35 % of the frame is low-contrast, near-empty table.

   **Fix:**
   - Use a sculpted head-and-shoulders human silhouette mesh (smooth anatomy, collar, hair
     outline) with a strong warm rim and cool fill, so it reads as a person in shadow, not a
     mannequin.
   - Make the background figures 3D busts with rim light falling off into darkness.
   - Give the grille a perforated-metal texture.
   - Drop the camera so the table edge and the clock sit lower and the frame fills.
7. **hero_s03_wald (minor):**
   - The model plane's tail covers the "G" of "ESTIMATING".
   - Its shadow falls about 100 px away while the cartridges' shadows are short, so the plane
     seems to hover.
   - The paper's top edge still has a faint bloom.

   **Fix:**
   - Slide the plane up and right off the title.
   - Seat it on its gear or belly with a matching short contact shadow.
   - Lower the paper's emissive or bloom.

## Single weakest thing in the set

**hero_s03**: 400 thumbnail glyphs with cyan icon stickers, seen almost from above on a flat
grey tile floor with half-cylinder doors. It is unchanged in kind from round 2 and still the frame
most likely to draw the user's newton-moon verdict again.
