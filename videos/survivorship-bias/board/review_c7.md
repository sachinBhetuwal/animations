# Review C7: survivorship-bias hook motion preview (B01.1 to B02.1)

Frames judged: `board/motion_strip_1.png` (16 frames, 0.5 s apart, 0.0 to 7.5 s) and
`board/motion_strip_keys.png` (10 key frames at 0.0, 1.43, 2.3, 3.27, 4.87, 5.27, 6.5, 7.57, 7.67,
8.1 s). For close inspection I also pulled full-size frames at 0.2, 3.0, 4.9, 6.3, 6.6 and 7.7 s from
`build/motion_preview_captioned.mp4` (ffmpeg only, nothing rendered).
Bar: `library/bar/` (16 pass stills, 4 pass strips, 4 fail stills, 2 fail strips) and the memory file
`visual-quality-bar.md`. `library/bar/motion.md` does not exist.

## 1. Verdict

**VERDICT: FAIL.** The cloud world, the bomber and the armour-sleeve choreography reach the bar, and
the motion is dense. But the key line "Where the holes are" is carried by thin glowing gold outline
rings drawn over the fuselage, which is the newton-moon t4.9 / ocean-waves fail pattern. The holes
are one identical stamp repeated in an even polka-dot spread. And the plane and sleeves sit on the
photoreal clouds with no cast or contact shadows. Surfaces, light and explanatory objects all score
below 4.

## 2. Yardstick (shared by the pass frames, absent from the fail frames)

1. The hero is a solid, finished, lit object with real form at every scale (voxel blocks, textured
   globe). It never reads as a placeholder primitive (newton-moon's sphere canopy or box house).
2. Surfaces carry real texture variation: dirt and grass voxels, a wooden desk, map print. Nothing is a
   single repeated stamp or flat fill.
3. Light shapes the object: a lit face against a shaded face, soft contact and occlusion where objects
   meet (globe on the desk, cylinder over the globe). Props sit in the world and do not float over it.
4. A designed world fits the topic and stays behind the hero (dusk sky, chart-room desk). There is no
   empty background.
5. Ideas are carried by solid props that do the verb (the map wraps into a cylinder, Greenlands tile
   over Africa, gold bars grow). Thin glow lines, circles and arrows over a scene are a fail marker
   (newton t4.9, ocean-waves t052).
6. Something new happens every 0.5 to 1.5 s, and the subject itself changes, not only the camera.
7. The hero fills the stage at phone size, above the caption band and clear of the right-hand rail.

## 3. Scores (1 to 5; motion is scored for the strip as a whole)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| K 0.0 flak burst, clean plane | 4 | 4 | 3 | 5 | 3 | 4 | perlin_t000 (hero over sky) | newton t4.9 (flak drawn as a flat starburst with thin radial rays) |
| K 1.43 holes punching in | 4 | 3 | 3 | 5 | 4 | 4 | perlin_t000.0_strip (the object changes on the word) | none |
| K 2.3 holed plane | 4 | 3 | 3 | 5 | 4 | 4 | honestmap_t015 (solid hero in a world) | none (hole pattern reads as a repeat) |
| K 3.27 sleeve drops in | 4 | 4 | 3 | 5 | 5 | 4 | honestmap_t060 (a big prop doing the verb) | none |
| K 4.87 sleeves clamped | 4 | 4 | 3 | 5 | 5 | 4 | perlin_t115 (the idea as a physical object) | none |
| K 5.27 sleeves shed | 4 | 4 | 3 | 5 | 5 | 4 | honestmap_t010.0_strip (counting with objects) | none |
| K 6.5 holes flare | 4 | 3 | 3 | 5 | **2** | 4 | none | **newton t4.9, oceanwaves_t052** (thin gold glow circles over the scene) |
| K 7.57 plate lines up | 4 | 4 | 3 | 5 | 4 | 4 | honestmap_t060 | none |
| K 7.67 contact | 4 | 4 | 3 | 5 | 3 | 4 | honestmap_t065 (lettering on the scene) | newton t4.9 (impact carried by thin glow streaks) |
| K 8.1 plate kicks off, WRONG | 4 | 4 | 3 | 5 | 4 | 4 | honestmap_t065 | none |
| Strip 0.0 to 7.5 s (motion) | | | | | | | perlin_t000.0_strip, honestmap_t060.0_strip | not like the ocean-waves strips |

Motion: **4**. A new event lands in nearly every 0.5 s cell: flak, the hole wave, the sleeve drop, the
hunt, the clamp, the shed, the flare, the line-up, the dive, the strike. The only soft stretch is 0.0 to
1.2 s: the plane glides in and the smoke drifts, with nothing happening to the hero.

## 4. Defects, worst first

1. **"Where the holes are" carried by thin glow rings** (K 6.5; full frames 6.3 and 6.6 s; centre
   of the frame along the fuselage). Seven or eight thin, unlit gold outline circles float over the
   fuselage holes. This is the newton-moon t4.9 / oceanwaves_t052 fail pattern, used on the setup line
   of the punchline. At phone size the circles are about 30 px squiggles.
   Fix: make the holes themselves do the verb with solid lit objects. Each fuselage hole could push up
   a standing brass round (the plan's own "counted hit" motif), or flare a thick bevelled gold
   torn-metal collar that catches the key light. The camera could also dolly in so the fuselage
   cluster fills half the frame, as in honestmap_t075/t080, where the measurement is solid bars on the
   globe.
2. **Holes read as a repeated stamp, not battle damage** (K 1.43 onward, every frame; wings,
   fuselage and tailplane). About 85 punctures share one size, shape and orientation, spread at even
   density, so at strip size the plane reads as polka-dotted. There is no soot, no streaking, no
   size range and no torn flak gashes.
   Fix: use 3 or 4 hole sizes with random rotation, plus clusters and bursts in place of an even
   spread. Add aft soot and oil streaks behind the bigger hits, a few long flak tears with bent-back
   petals, and exposed bare metal around the rims. Pass frames never repeat one texture tile this
   visibly (perlin_t005 grass and dirt voxels vary block to block).
3. **No cast or contact shadows; the plane looks pasted on the cloud plate** (K 3.27 to 5.27,
   centre). The clouds are lit by a strong, directional sun. On the plane, the sleeve hovering over
   the left wing at 3.0 s throws no visible shadow. The clamped sleeves at 4.9 s have no contact
   darkening where they meet the skin, and the nacelles cast nothing on the wings. The "shadow slides
   over the skin" action cannot be seen in any frame, and the clamped steel reads as floating covers
   rather than a load.
   Fix: aim the key so the sleeve's shadow actually falls on the airframe (or make the decal shadow
   dark and sharp enough to read at phone size). Add an AO or contact band under every seated sleeve,
   and turn on self-shadowing from the nacelles onto the wing roots. honestmap_t060 is the standard:
   the cylinder and globe clearly sit on the desk.
4. **The strike clips through the fuselage, and the impact is drawn with thin streaks** (K 7.67;
   full frame 7.7 s, centre). The plate's lower edge sinks into the fuselage and canopy instead of
   meeting the skin. The impact is sold only by thin orange glow strips.
   Fix: stop the plate on the skin surface at contact, leave a lit dent or scrape on the fuselage,
   and throw a few solid lit metal chips and rivets along with the sparks.
5. **Frame-0 flak is a flat sprite, away from the hero** (K 0.0 and strip 0.0 to 1.0 s, top left).
   It is an orange starburst with thin radial rays, then black smoke blobs, sitting in the empty sky
   about 40 % of the frame away from the plane. It looks pasted next to the volumetric clouds. The
   hero itself does nothing for the first 1.2 s.
   Fix: render the flak as a volumetric dark burst with a lit core, close behind and beside the left
   wing so it shares the hero zone. Make the plane jolt or bank from the blast at about 0.4 s, so the
   subject changes inside the first second (as perlin_t000.0_strip does from frame 0).
6. **Right wingtip near the button rail** (K 7.67 and strip 6.5 to 7.5 s). The right wingtip
   reaches about 84 % of the frame width. Pull the pin about 30 px left for B02.1, or roll the bank a
   few degrees.

## 5. The single weakest thing

The gold outline rings at "Where the holes are" (6.3 to 6.6 s). It is the one place where the hook
explains with thin glowing lines drawn over the scene instead of a solid prop. That is the exact
pattern the user rejected in newton-moon and ocean-waves, and it lands on the line that sets up
"Wrong".
