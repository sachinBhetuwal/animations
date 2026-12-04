# Video review: survivorship-bias, stage C, round 5 (hero stills)

VERDICT: FAIL. Three of eight frames fall back to fail-library traits: the s03 flight line is
specks, glow decals and primitive huts; the s07 host is a jointed mannequin with a crowd of flat
cardboard cutouts; the s04 hangar is lit flat and untextured. The armour in s02 and s06 also reads as toy chrome.

Bar used: `library/bar/BAR.md`, 16 pass stills, 4 pass strips, 4 fail stills and 2 fail strips,
plus `visual-quality-bar.md` in memory. There is no `library/bar/motion.md` and no
`board/references/`, so the ceiling comes from the pass frames only. Design section: look "blue
patrol", all models generated in world.py.

## Yardstick (pass frames have these; fail frames lack them)

1. The hero is one big solid lit model that spans most of the frame width and reads at phone
   size: the perlin mountain and the honest-map globe and cylinder. The newton-moon apple is a few
   pixels, so it fails.
2. Every surface has a material: block textures, wood grain, a printed globe, glass. Nothing is
   an untextured flat tone like the newton-moon ground disc.
3. A designed environment with depth: a dusk horizon, a moonlit far range, a chart-room desk.
   It is never an empty plane or a set of primitive buildings (the newton-moon box house).
4. The idea is a physical prop doing the verb: a noise slab, a cylinder wrapping the globe,
   Greenland tiles. It is never a thin glow line or overlay drawn on top (the ocean-waves circles
   and gold line, the newton-moon cyan line).
5. Light has a direction: a key with soft shading, contact shadows, near/far separation.
6. Numbers are built from countable objects big enough to count.
7. Lettering is set into the scene without boxes. The hero sits above the caption band.

## Scores

| Frame | Models | Surfaces | Light & depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail | Result |
|---|---|---|---|---|---|---|---|---|---|
| hero_s01 (holed bomber over clouds) | 4 | 4 | 4 | 5 | 4 | 4 | perlin_t000 (hero in front of a horizon) | none | ok |
| hero_s02 (armour slam + WRONG) | 3 | 3 | 4 | 5 | 4 | 4 | honestmap_t065 (lettering above the prop) | none (the plate is toy-like) | **fail** |
| hero_s03 (400-plane flight line) | 2 | 2 | 2 | 2 | 2 | 2 | none | newtonmoon_s01_t0.0 (primitive huts, flat ground), oceanwaves_t052 strip (glow overlays) | **fail** |
| hero_s03_wald (memo on desk) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 / t105 (wooden desk, object lit on it) | none | ok |
| hero_s04 (hangar, 54 vs 39 bullets) | 3 | 3 | 3 | 3 | 4 | 4 | honestmap_t080 (measuring with objects) | newtonmoon_s01_t0.0 (flat untextured ground) | **fail** |
| hero_s05 (2 of 5 burning) | 4 | 4 | 4 | 4 | 5 | 4 | honestmap_t010 strip (counting with objects) | none | ok |
| hero_s06 (armoured engines) | 4 | 3 | 4 | 5 | 4 | 4 | perlin_t005 | none (the cowls are toy chrome) | **fail** |
| hero_s07 (podcast silhouette + crowd) | 2 | 3 | 3 | 4 | 3 | 4 | none | newtonmoon_s01_t0.0 (stand-in figures) | **fail** |

Motion: not applicable (single stills).

## Defects, worst first

1. **s03 flight line is unreadable specks with 2D glow decals (whole middle of the frame).**
   Each plane is about 40 px wide on a 1080 px frame, so the 400 read as texture, not planes. The
   41 missing ones are cyan glowing outline icons on dark-blue squares. That is the
   thin-glow-overlay trait of the ocean-waves fail strips. The hangars at the top are smooth
   half-cylinders with flat amber rectangles for doors, the same primitives as the newton-moon
   box house. The floor is an untextured grey tile grid with no sky, horizon or haze, and the
   bottom 35 % is empty floor.
   Fix: lower the camera to flight-line height looking down the rows, so the front planes are
   at least a quarter of the frame wide and the rows recede into haze under a sky (like
   perlin_t100's camera inside the world). Make the 41 gaps empty hardstands with wheel chocks,
   oil stains and tyre marks: solid objects, no glow. Texture the concrete with expansion joints
   and weathering. Model Quonset huts with corrugated ribs, end walls and real doors. If all 400
   can't be read, show a countable block (e.g. 40 planes with 4 gaps) as the hero and the rest
   receding.
2. **s07 host is a jointed artist's mannequin and the crowd is flat cut-outs (centre of the
   frame).** The silhouette shows segmented shoulder and elbow joints, a boxy torso and a stub
   fist. It rises out of the desk like a bust, with no chair and no seated posture, and has no
   rim light, so it reads as a black hole. The crowd behind is flat black and brown card shapes
   on an orange glow, with no depth and no volume. Both are stand-ins like the newton-moon
   placeholders.
   Fix: a sculpted human silhouette mesh with smooth natural proportions, seated in a chair,
   hands on the desk or mic, and a cool rim light off the foam wall to separate the outline.
   Make the crowd solid figures in rows receding into dark fog, rim-lit edges only, with
   visible depth between rows.
3. **s04 hangar is flat-lit and bare (whole frame).** The floor is a uniform grey tile with no
   concrete texture. The lamp pools are barely visible, the plane's shadow is faint, and the
   back wall is one dark panel under corrugated sheet with no hangar depth. Light, surfaces and
   environment fall below honestmap_t015's lit wood desk.
   Fix: give the two pendants a strong warm key, with visible light cones, pools on the floor
   and a crisp cast shadow under the plane. Use stained, worn concrete. Add depth behind the
   wall (roof trusses, a far door with daylight, tool carts). Keep the bullets tray: it is the
   good part.
4. **Armour in s02 (plate) and s06 (engine cowls) reads as toy chrome.** It is mirror-blue
   chrome with pearl-bead rivets, so it reads as a pencil tin or hubcap next to the olive
   paint. In s06 the silver nacelles with visible fan blades read as jet intakes, not piston
   engines. In s02 the plate floats huge over the fuselage and wing roots.
   Fix: dull matte steel plates, scuffed and brushed, with primer-olive edges and flush rivets,
   bolted along the panel lines and sized to the part they cover. In s06, put a cowl ring in
   front of visible radial cylinders.
5. **The bullet holes in s01, s02 and s06 are uniform stickers.** They are the same size, spread
   evenly over wings, fuselage and tail at sticker density, with no clustering or scorch, so the
   damage reads as decoration, not a pattern. s01 and s06 also leave the top 35 % as an empty
   gradient sky.
   Fix: cluster the holes by the story's pattern (dense on fuselage and wings, sparse on the
   engines), vary their sizes and add scorch and peeled-metal edges. Frame the plane higher and
   closer, or give the sky high cirrus or sun haze.
6. **s03_wald, minor.** The model plane's tail sits on the memo title and covers part of
   "ESTIMATING". The wood grain is a large, over-saturated swirl with a hard dark seam down the
   middle.
   Fix: slide the plane off the title block and tone down and tighten the grain, like honestmap_t015.

## Single weakest thing in the set

hero_s03: 400 sub-readable specks with cyan glow stickers on a bare tile floor under primitive
half-cylinder huts. It is the one frame that would sit next to the fail library unnoticed.
