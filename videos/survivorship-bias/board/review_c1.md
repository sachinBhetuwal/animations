# Review C1: survivorship-bias hero stills (Gate C)

Reviewer: independent `video-review` (stage C). Frames: hero_s01, s02, s03, s03_wald, s04, s05,
s06, s07 (1080×1920 stills). No `board/references/`, no `library/bar/motion.md`, and the Design
section of `decisions.md` is empty, so the only yardstick is the bar library and the user's words.

## VERDICT: FAIL

Every frame has at least one axis at 2 or below. The recurring bomber is a toy built from
primitives (cone nacelles, slab wings) and covered in flat yellow "sunflower" hole decals. Four
frames (s02, s04, s06, plus the ring marks in s05) carry the idea with thin 2D outlines and
labels drawn over the scene, which is the newton-moon / ocean-waves fail pattern. The hangar
(s03, s04) and the s07 "podcast" world are flat tiles or a void, where the pass frames have a
designed environment.

## Yardstick (shared by pass frames, absent from fail frames)

1. **The hero object fills the stage at frame 0, and it is the payoff object** (perlin_t000:
   the mountain spans about 80 % of the width; honestmap_t015: the globe is the subject).
2. **Hero geometry reads as a finished, believable object in its own style.** Voxel terrain with
   snow, water and dirt strata; a globe with real coastlines. Nothing reads as a stand-in.
   Newton-moon failed exactly here: sphere-blob canopy, box house, flat disc ground.
3. **Surfaces carry material**: block textures, wood grain, translucent gold glass, printed map
   paper. No flat vertex colour.
4. **Light gives depth**: soft shadow, rim light, sky gradient or night sky behind solid forms,
   near/far separation (perlin_t100, honestmap_t060).
5. **The environment belongs to the topic**: dusk/moonlit world for terrain, a chart-room desk
   for maps. Never an empty void or a generic tiled floor.
6. **The idea is a solid prop doing the verb**: noise slab, glass cylinder, wrapped map sheet,
   tiled Greenlands counting 1 → 14. Thin lines and labels are secondary at most. In the fail
   frames, a thin cyan line and a small arrow (newtonmoon_t4.9) or circles and dots
   (oceanwaves_t052) do the explaining.
7. **Lettering is set on the scene, not boxed**, and adds information. It does not repeat the
   caption.
8. **The phone safe zones are clear**: nothing important in the bottom ~30 % or under the right
   button rail.

## Scores

Axes: Mo = Models, Su = Surfaces, Li = Light & depth, En = Environment, Ex = Explanatory objects,
Ph = Phone composition. Motion does not apply (single stills). PASS needs every score ≥ 4.

| Frame | Mo | Su | Li | En | Ex | Ph | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 (hook, "holes in its body") | 3 | 3 | 3 | 3 | 3 | 4 | perlin_t000 (hero fills the stage at frame 0) | newtonmoon_t0.0 (primitive-assembled hero) |
| hero_s02 ("Wrong", X and plate) | 3 | 3 | 3 | 3 | **2** | 4 | honestmap_t065 (lettering on the scene) | newtonmoon_t4.9 (2D marks drawn over the scene) |
| hero_s03 (400-plane grid, hangar) | **2** | **2** | **2** | **2** | 4 | 3 | honestmap_t010 strip (counting with objects) | newtonmoon_t5.9 (empty primitive world) |
| hero_s03_wald (desk, paper, model) | 3 | 3 | 4 | 4 | 3 | 3 | honestmap_t015 / t105 (object on wooden desk) | (none close) |
| hero_s04 (top-down, 54 vs 39) | 3 | 3 | **2** | **2** | **2** | 3 | perlin_t130 (labelled prop) | oceanwaves_t052 (thin outlines over the subject) |
| hero_s05 (formation, 2 falling) | 3 | 3 | 3 | 3 | 3 | 3 | honestmap_t060 strip (the prop does the verb) | newtonmoon_t2.4 (small heroes, primitive FX) |
| hero_s06 (armour on engines) | **2** | 3 | 3 | 3 | **2** | 3 | honestmap_t050 (prop added to the hero) | newtonmoon_t4.9 (2D strokes do the explaining) |
| hero_s07 (4:00 cards, mic) | **2** | **2** | **2** | **1** | 3 | 3 | perlin_t130 (row of props) | newtonmoon_t5.9 (void with primitives) |

## Defects, worst first

1. **The bomber model is a primitive assembly, and it is the hero of 6 of 8 frames**
   (s01, s02, s04, s05, s06, s03_wald).
   - The engine nacelles are long smooth cones that run far past the wing trailing edge. They
     read as rocket boosters or ice-cream cones, not as engine cowlings.
   - The wings are flat constant-chord slabs with square tips. The tail fins are half-discs.
     The fuselage is a plain tube. The props are flat discs with two sticks.
   - The panel lines and rivets add surface detail, but the silhouette still reads as a toy
     kit, the same failure class as newtonmoon_t0.0 ("the quality of those 3D models").
   - Fix: use a real modelled twin-engine WWII bomber (a CC0 or CC-BY B-25/B-26-class mesh, or
     a Blender build) with cowled radial engines and nacelles that end at the wing trailing
     edge, tapered wings with an airfoil thickness and dihedral, proper fins and rudders, a
     glazed nose, and PBR olive-drab paint with chipping and exhaust staining. It must hold up
     full-frame the way the voxel mountain does in perlin_t000.

2. **The bullet holes are flat yellow-ringed decals that read as sunflowers or leopard spots**
   (s01 across the whole airframe, s02, s06; in s04 the off-engine holes turn into
   camouflage-like blotches).
   - Each hole is about 1/30 of the wingspan, so they read as cannon craters rather than bullet
     holes.
   - They have no depth: no torn metal and no dark interior, just a sticker with a glow ring.
   - Fix: make the holes physical. Use a punched dark hole with outward-curled bare-metal petals
     and a soot halo, at about 1/3 of the current size. If the yellow quantity colour must stay
     for "hit", keep it as a thin paint ring around a real hole, not the hole itself. Keep
     the s04 off-engine holes the same visual species as the on-engine ones, not camo blotches.

3. **The ideas are carried by thin 2D marks drawn over the scene in s02, s04 and s06**
   (and the red rings in s05).
   - s02: the red circle-and-X is a flat stroke over the fuselage. The armour plate floats off
     the wing, attached by a thin line.
   - s04: the two cyan outline cages around the nacelles and the cyan hollow-ring "missing
     holes", plus "expected 54 / seen 39" as bare numerals. That is a highlight plus a label,
     the exact downgrade the user's bar forbids.
   - s06: red polygon outlines around the plates, plates on thin vertical stalks, and the
     lettering "armour the engines" repeats the caption word for word.
   - Fix, s04: build the count out of objects, like honestmap_t010 (Greenlands tiled into
     Africa, counter climbing). For example, 54 solid bullet tokens drop onto the engines,
     15 of them fall through or turn into dark empty sockets, and the 39 that stay light up.
     Remove the outline cages.
   - Fix, s02 and s06: make the armour a curved riveted steel sleeve that wraps and seats onto
     the nacelle (or the fuselage in s02) with a clunk. Do it with a lit prop, not a red X or an
     outline. Replace the duplicated lettering with something the caption does not say, or drop
     it.

4. **The hangar environment in s03 and s04 is a generic tiled floor with cloudy noise and three
   flat blue arcs at the top.** It reads as a bathroom floor, not an airfield or a hangar.
   - s04 is a straight top-down orthographic view with no cast shadow under the plane, so the
     plane looks pasted on.
   - The s03 grid planes are about 40 px tan glyphs with no shadow and flat cyan highlight
     squares. They are icons, not objects.
   - Fix: build a real hangar or airfield apron. Use concrete with expansion joints, oil stains
     and tyre marks; truss roof beams, hangar door light shafts and a haze falloff. Tilt the
     camera off-vertical (about 30–45°) so the planes cast shadows and the far rows recede.
   - Fix, s03: the planes should be lit mini-models with contact shadows. Mark the 41 lost ones
     by absence (empty marked parking spots, or planes fading to outlined ghosts that lift
     away), not by cyan squares.

5. **s07 has no designed world.** The cards float in a dark void over the reused purple cloud
   floor.
   - The cards are thin slabs printed with flat clip-art (alarm-clock circle, stick figure).
   - The microphone is a sphere on a cylinder on a bent tube, the newton-moon primitive level.
   - The chosen card is singled out by a flat 2D yellow rectangle.
   - Fix: give the beat a place, for example a dim auditorium of many alarm clocks (real
     modelled twin-bell clocks set to 4:00), with one lit on a podcast set: a real dynamic
     mic on a boom arm, foam panels and an "ON AIR" light. Mark the chosen one with light
     (spotlight, warm key), not a rectangle.

6. **The sky in s01, s02, s05 and s06 is a single blurry noise texture in mauve and tan.** It has
   no light direction, no horizon, no layered depth and no sun.
   - It looks like a Perlin-noise backdrop, and the plane's lighting does not match it.
   - Compared with perlin_t000's clean dusk gradient, it is busier and muddier, and it fights
     the olive plane for contrast.
   - Fix: use an HDRI or a layered volumetric cloud sky with a visible sun position that matches
     the key light, a horizon or a glimpse of ground (the Channel coast, fields) for scale, and
     atmospheric haze on the far clouds.

7. **The s05 smoke trails are stacks of translucent dark circles**, with the disc edges visible.
   The red hit markers are flat 2D rings. The five planes are small, so no single hero fills
   the stage.
   - Fix: use proper smoke (billboard smoke sprites or a ribbon with noise and dissipation),
     visible fire in the hit engine, and a burning engine shown by flame and damage rather
     than a ring.
   - Fix: push the camera in so the two falling planes are big and the three survivors carry
     on behind.

8. **s03_wald: the props are small for the stage.** The paper and plane fill about half the
   width, and the lower 40 % is empty wood.
   - The "coffee ring" is a thin dark circle that reads as a stray drawn guide.
   - The text on the paper is placeholder dashes.
   - The wood grain is a procedural noise that stretches oddly.
   - Fix: push in so the paper and plane fill the stage. Add real typeset lines or a period
     table and figure on the paper. Add a period photo of Wald if licensable (the user's bar
     invites real photos of people). Use a photographic wood texture like honestmap_t015.

9. **Phone safe zones** (checked against `safe_heroes.png`): the right wingtip sits under the
   button rail in s01, s04 and s06, and in s06 the left wing is cut by the frame edge. In s03,
   cyan "lost" planes at the right edge (x ≈ 780–880, y ≈ 1050–1100) fall under the rail.
   - Fix: pull the camera back slightly or move the hero 40–60 px left.
   - Fix, s03: keep the meaningful cyan planes out of the rail region.

## Single weakest thing in the set

The bomber. It threads through almost every beat, and its cone-nacelle, slab-wing toy silhouette
and its sticker holes put a ceiling on every frame it appears in. Until it is a real modelled,
damaged aircraft, no other fix can lift this set to the bar.
