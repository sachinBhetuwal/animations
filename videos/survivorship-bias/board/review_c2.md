# Review C2: survivorship-bias hero stills (independent)

VERDICT: FAIL. The two hangar frames (s03, s04) fall back to fail-library traits: a top-down flat
floor, primitive door stand-ins, 400 thumbnail-size planes, and thin cyan outlines in place of
solid props. Every sky frame also scores 3 on light: the plane is never lit by, or grounded in,
the sunset it flies through.

Bar used: `library/bar/` (16 pass stills, 4 pass strips, 4 fail stills, 2 fail strips),
`BAR.md`, and memory `visual-quality-bar.md`. There is no `library/bar/motion.md`, no
`board/references/`, and no Design entries in `decisions.md`, so the only ceiling is the library.
Motion is not scored, since these are single stills.

## Yardstick (pass traits that the fail frames lack)

1. **One big solid hero** at 60–90 % of frame width in the upper two-thirds (perlin mountain,
   honest-map globe and cylinder). Fail frames have a small hero (newton apples, a tree at under half
   the width).
2. **Finished surfaces everywhere**: block textures, globe map, wood grain. Fail frames show
   smooth vertex colours and grey boxes.
3. **Directional light that models form**: a crisp light and dark side on every block, a specular
   hotspot on the globe, and the hero separated from its ground or backdrop.
4. **A designed, topic-fitting environment seen with depth**: a dusk horizon, a desk receding
   under a low camera. Fail frames show one flat disc of ground.
5. **The idea as a solid prop doing the verb**: a glass cylinder, terrain slabs, tiled Greenlands.
   Fail frames use thin glow lines, tiny arrows, and circles drawn over the scene.
6. **Counting with big objects**: honest-map tiles about 14 large Greenlands. No counter ever relies
   on hundreds of specks.
7. **Lettering set in the scene**: no boxes or pills, readable at phone size, clear of the
   caption band.

## Scores (1–5; PASS needs ≥ 4 on every axis; motion n/a)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 4 | 4 | 3 | 3 | 4 | 4 | perlin_t000 (hero over a dusk horizon) | (none on the hero) |
| hero_s02 | 4 | 4 | 3 | 3 | 3 | 4 | honestmap_t050 (prop placed on the hero) | newtonmoon_s01_t4.9 (thin line burst over the hero) |
| hero_s03 | **2** | 3 | **2** | **2** | 3 | 3 | honestmap_t010 strip (counting), far below it | newtonmoon_s01_t0.0 (primitive building, tiny repeated objects) |
| hero_s03_wald | 4 | 4 | 4 | 4 | 3 | 4 | honestmap_t015 / t105 (prop on a wooden desk) | (none) |
| hero_s04 | 3 | 3 | **2** | **2** | 3 | 4 | honestmap_t085 (hero + lettered numbers) | newtonmoon_s01_t0.0 (flat ground fills the frame); oceanwaves_t052 strip (thin circles over the scene) |
| hero_s05 | 3 | 3 | 3 | 3 | 4 | 4 | perlin_t130 (several props) | oceanwaves_t052 strip (thin rings as markers) |
| hero_s06 | 4 | 4 | 3 | 3 | 4 | 4 | honestmap_t050 (solid prop on the hero) | (minor: thin spark strokes) |
| hero_s07 | 4 | 3 | 3 | 4 | 4 | 3 | honestmap_t015 (one object in a designed room) | (none) |

No frame passes on every axis. hero_s03_wald comes closest: it fails only on a data-layout bug.

## Defects, worst first

1. **hero_s03: 400 planes as a carpet of grey crosses, shot straight down.** Each plane is about 40 px
   wide, so it reads as a woven pattern, not aircraft. Wings overlap the tails of the next row, the
   41 missing planes are flat cyan flood-fill silhouettes (2D icons, not objects), and the grid sits
   on a flat translucent dark rectangle. This is the opposite of honestmap_t010's few big countable
   tiles, and as weak as the tiny newton apples.
   **Fix:** use a low three-quarter camera over a real flight line. Planes park in rows receding into
   depth, so the near rows are big and readable and the far rows give scale. Show each of the 41
   losses as a solid empty hardstand: painted parking outline, wheel chocks, a tow bar, no plane. Do
   not use a glowing icon. Drop the dark mat. If all 400 must be visible, show them in depth, as
   perlin_t100 shows its terrain wall, never as a flat grid.
2. **hero_s03 / hero_s04: the hangar environment is primitive and flat.** The doors are flat blue
   half-cylinders with plain orange rectangles: box-and-wedge stand-ins exactly like the newton
   farmhouse in newtonmoon_s01_t0.0. The camera looks straight down, so the floor fills 100 % of the
   frame with no horizon, no walls and no depth. Large soft dark blotches have no visible casters
   and read as dirt, not shadow. The light is an even wash: the plane in s04 barely shadows the floor.
   **Fix:** tilt the camera to 30–45° so the hangar's back wall, a corrugated door with a ribbed
   texture and a lit door frame, and overhead lamps all show. Make pools of light from those lamps
   and give the hero plane a crisp contact shadow. Remove the unexplained shadow blobs or show what
   casts them, such as roof trusses.
3. **The explanatory marks in s02, s04, s05 and s06 are thin lines, which the user has already
   rejected.** The s02 impact is a burst of thin red and yellow strokes covering the fuselage. The
   s04 missing hits are 15 thin cyan outline rings in the tray, with more cyan rings on the engines.
   The s05 engine hits are thin yellow rings. The s06 sparks are thin yellow strokes. These are the
   "circles and dots drawn over" traits of oceanwaves_t052 and the cyan line of newtonmoon_s01_t4.9.
   **Fix:** s02: shower the plate with solid deflected rounds and debris sprites (or a spark particle
   burst with real lit geometry), and keep the plane's centre readable. s04: make the missing 15 dark
   drilled sockets in a solid tray, empty recesses that catch light, with no outline rings. s05: mark
   the engine hit with the existing fire and smoke on the falling planes only, and drop the rings on
   the survivors.
4. **The sky frames (s01, s02, s05, s06): the plane is not lit by the scene, and the cloud floor
   reads as liquid marble.** The sunset key sits behind the plane, yet the plane is lit flat from
   the front: no warm rim, no haze, no shadow or reflection on the cloud deck. It looks pasted over
   the backdrop. The cloud deck fills 55–60 % of the frame with a smeared, low-frequency noise that
   reads as an oily mirror, not cloud tops, and its cream highlights are brighter than the hero,
   which kills separation.
   **Fix:** add a warm back/rim light from the sun's direction plus a cool fill from below. Add
   light atmospheric haze between the plane and the deck. Replace the deck with lit volumetric or
   billboard cloud tops with soft relief and parallax, like the cumulus already on the horizon.
   Darken the deck under the plane so the hero is the brightest, sharpest thing in frame, as
   perlin_t000's lit mountain is against its darker ground.
5. **hero_s05: the falling planes lose their materials, and the fire is a blob.** Both falling
   bombers render as plain tan plastic with no camo or panel texture, so they look like a different,
   cheaper model next to the textured survivors. The fire is a soft orange sphere and the smoke is
   a dark smudge.
   **Fix:** keep the same PBR material on the falling planes (scorched where they burn), and replace
   the sphere with flame sprites or particles trailing from the engine plus a streaming smoke trail
   that follows the dive.
6. **hero_s03_wald: the data table is off by one row.** "240" sits on the header line, the "0" row
   reads 68, and the "4" row is empty. Read literally, the paper says "0 hits: 68 planes", which is
   wrong (the column sums to 359, so the values belong one row down).
   **Fix:** move the planes column down one row so 0→240, 1→68, 2→29, 3→12, 4→10. Two smaller points:
   the paper's top edge glows as if it emits light (tone the bloom down), and the cartridges at the
   top left are cut by the paper edge (move them into clear space). Also, "mathematician · 1943"
   touches the model plane's wingtip, so give it room.
7. **hero_s02 / hero_s06: the armour plates float instead of fitting.** The s02 cockpit plate hangs
   in the air above and to the right of the canopy. The s06 cowls are oversized riveted buckets
   tilted off the nacelles: the left one sits above its engine, not around it. The verb is "put
   armour on", but the props never touch the plane.
   **Fix:** shape each plate to its part (a cowl ring that wraps the nacelle, a plate that sits flush
   on the cockpit sides) and seat it with a contact shadow. If these are mid-flight frames, show the
   seated end pose as the hero still.
8. **hero_s07: the hero is small, and the "ON AIR" sign is a flat badge.** The red clock fills about
   28 % of the width (the pass heroes fill 60–90 %). The lower 45 % of the frame is empty table. The
   ON AIR sign is a flat rectangle with an outline stroke and no depth or emission, so it reads as a
   2D label box, against the no-pill rule. The acoustic-foam wall is perfectly regular and flat-lit.
   **Fix:** push the camera in so the clock and microphone fill about 60 % of the width at
   mid-height, with the crowd of dark clocks behind as a falloff. Build the sign as a lit box (glowing
   red acrylic face, housing depth, light spill on the foam). Add raking light across the foam so
   its pyramids cast shadows.
9. **s01 / s06: the hole pattern does not tell the story.** The holes are spread evenly over the
   wings, fuselage and nacelles, so a viewer cannot see that the engines are the sparse area. The
   video's whole argument rests on that gap.
   **Fix:** cluster the holes on the wings, fuselage and tail, and leave the nacelles and cockpit
   visibly clean, apart from a few hits, matching the 39-versus-54 story.

## Single weakest thing in the set

**hero_s03**: 400 thumbnail-size, overlapping grey plane glyphs on a flat dark mat, shot straight
down onto a featureless floor with box-primitive hangar doors. It is the frame most likely to draw
the user's newton-moon verdict again.
