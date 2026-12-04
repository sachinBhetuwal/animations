# Review C4: survivorship-bias hero stills (independent)

VERDICT: FAIL. Three frames now reach the floor: s01, s03_wald and s05. hero_s03 is still a
carpet of about 400 thumbnail planes with cyan icon stickers on a flat tiled floor. s02, s04, s06
and s07 each still have a stand-in prop or flat light scoring 3.

Bar used: `library/bar/BAR.md`, all 16 pass stills, 4 pass strips, 4 fail stills and 2 fail
strips, and memory `visual-quality-bar.md`. There is no `library/bar/motion.md` and no
`board/references/`. Design note in `decisions.md`: look "blue patrol" (round 3), all models
generated in world.py, and the user rejected the pink/purple dusk sky. Motion is not scored
because these are single stills.

## Yardstick (shared by the pass frames, absent from the fail frames)

1. **One big solid hero** at 60–90 % of frame width in mid-stage (perlin mountain, honest-map globe
   and cylinder). In the fail frames the hero is small or lost.
2. **Finished surfaces everywhere, the ground included**: block textures, map, wood grain. Never
   smooth vertex colour or a flat grey floor.
3. **Directional light that shapes the form**: a lit side and a shadow side, specular, and the hero
   separated from its backdrop.
4. **A designed, topic-fitting world seen in depth**: a horizon or a receding desk, never one flat
   plane filling the frame.
5. **The idea as a solid prop doing the verb** (glass cylinder, slabs, tiled Greenlands), never
   glow outlines, icons or specks drawn over the scene.
6. **Counting with a few big countable objects** (14 Greenlands, 3 slabs), never hundreds of specks.
7. **Lettering set in the scene**, readable at phone size, clear of the caption band and the
   right-hand rail.

## Scores (1–5; PASS needs ≥ 4 on every axis; motion n/a)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t000 (one hero over a horizon) | none |
| hero_s02 | **3** | 4 | 4 | 4 | **3** | 4 | honestmap_t050 (a prop added to the hero) | newtonmoon_s01_t4.9 (an effect laid over the hero, not acting on it) |
| hero_s03 | **2** | **2** | **2** | **2** | **2** | **2** | honestmap_t010 strip (counting), far below it | newtonmoon_s01_t0.0 (primitive huts, tiny repeated objects, flat ground) |
| hero_s03_wald | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 / t105 (a prop on a wooden desk) | none |
| hero_s04 | 4 | **3** | **3** | **3** | 4 | 4 | honestmap_t085 (hero + lettered numbers) | newtonmoon_s01_t0.0 (featureless ground fills the lower third) |
| hero_s05 | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t130 (several props counted) | none |
| hero_s06 | 4 | 4 | **3** | 4 | 4 | 4 | honestmap_t050 (a solid prop fitted to the hero) | none; it repeats s01's picture |
| hero_s07 | **3** | **3** | 4 | 4 | 4 | 4 | honestmap_t015 (a designed room around one object) | newtonmoon_s01_t0.0 (stand-in figures) |

Changes since round 3:
- s01 has a real cumulus deck with shadowed valleys and a hazy horizon, so it now passes.
- s05 passes: the fire spheres are now stretched flames, the near falling plane reads, and one
  healthy plane is big in the foreground.
- s04 lost the pincushion cartridges, and its lamps now throw faint pools.
- s07 has a profile head with headphones.
- s06 now has a sun in the sky.
- hero_s03 has not moved in kind for the third round.

## Defects, worst first

1. **hero_s03 is the same carpet as round 3.**
   - Seen at about 55–60° down, each plane is about 45–50 px wide, so the field reads as a woven
     pattern.
   - The 41 losses are flat cyan outline-plane icons on dark-blue square tiles. This is
     newtonmoon_s01_t4.9's glow-over-scene trait. The chocked empty bays that decisions.md
     describes are not visible.
   - The three huts at the top are ribbed half-cylinders with flat orange rectangles for doors,
     the newton farmhouse stand-in.
   - A flat grey tile floor fills about 75 % of the frame, with blurry dark streaks that nothing
     casts.

   **Fix:**
   - Low three-quarter camera (15–25° above the ground) down a flight line. Near planes should be
     250–400 px wide and the rows should recede to a horizon, like perlin_t100's terrain wall.
   - Show each loss as a solid empty hardstand: painted outline, wheel chocks, oil stain. Delete
     every cyan sticker.
   - Use textured concrete with joints and wear, and a sky behind the far rows.
   - If 400 cannot be shown at that scale, show a readable block (for example 40 planes with 4
     empty stands) and let the lettering carry 359/41, as honestmap_t010 counts 14, not 400.
2. **hero_s07: the people are still stand-ins.**
   - The host's head is a person now, but the torso is a black mannequin. It has a blocky shoulder
     yoke, a visible elbow joint, and a raised mitt-like stump forearm at about x 700, y 900.
   - The crowd is a row of identical flat black cut-outs, lit only by a glow behind them.
   - The mic grille still renders as a wireframe grid.
   - The lower 35 % is low-contrast empty table.

   **Fix:**
   - Model the host as a sculpted head-and-shoulders bust with a natural collar line and the arms
     down or resting on the table. Give him a warm rim on the edge facing the lamp.
   - Make the crowd varied 3D busts (hair, collars, shoulder widths) with rim light falling off
     into dark.
   - Give the grille a perforated-metal texture.
   - Lower the camera so the table edge and the clock sit lower in the frame.
3. **hero_s04: the hangar is still a flat set.**
   - The floor is a smooth grey grid with no concrete texture, and it fills the lower 40 % (y
     1300–1920).
   - There is still a ghost X-shaped shadow under the tail.
   - The lamps are dark green cones with no visible bulb, and their pools are faint.
   - The back wall is a plain blue panel, and the plane is lit as evenly as a diagram.

   **Fix:**
   - Textured, stained concrete with expansion joints.
   - Emissive bulbs with a visible cone and bright pools, with one pool landing on the plane so it
     has a lit side and a crisp contact shadow.
   - Ribbed hangar doors in place of the blue panel.
   - Keep the tray (39 rounds, 15 cyan sockets): it is the right counting prop.
4. **hero_s02: the armour plate floats, and the impact is flat 2D shards.**
   - The plate is a riveted half-cylinder hanging above and right of the cockpit, with
     semi-transparent ghost copies trailing it. In a still, the ghosts read as a rendering glitch.
   - It touches nothing.
   - The hits are flat, unlit orange triangles and pale wedges with a yellow bloom on the
     fuselage, which is the effect-over-hero trait.

   **Fix:**
   - Seat the plate flush on the fuselage over the hole cluster, with a contact edge and a shadow.
   - If it is mid-slam, use one motion-blurred copy, not stacked ghosts.
   - Make the sparks lit 3D slivers or streaks, and remove the bloom.
5. **hero_s06: a sun is painted in, but the plane ignores it, and the frame repeats s01.**
   - The sun glow is at the upper left, but the left wing is no brighter than the right.
   - There is no warm key and no shadow on the deck.
   - The band from y 400 to 580 is washed-out white.
   - The plane's pose, the framing and the cloud deck are almost identical to s01.

   **Fix:**
   - Key the plane from the sun's direction: warm on the sun-side surfaces, a cool bounce
     underneath, and the plane's shadow on the cloud tops.
   - Change the camera angle or the cloud height so the payoff does not look like the opening
     frame with cans added.
   - Bar: perlin_t000 vs t005, where the same hero changes shape and the frame still reads as new.
6. **hero_s03_wald (minor, carried over from round 3):**
   - The model plane's tail fin still covers the "G" of "ESTIMATING".
   - Its shadow falls about 150 px away from it, while the cartridges cast short shadows, so the
     plane hovers.

   **Fix:** slide the plane up and right off the title, and seat it with a short contact shadow.
7. **The sky planes in general (s01, s02, s06):** the off-white speckle along every leading edge
   and wing root reads as snow or noise more than chipped paint. Tighten it to edge wear 5–10 px
   wide.

## Single weakest thing in the set

**hero_s03**: about 400 thumbnail glyphs with cyan icon stickers on a flat grey tile floor under
half-cylinder huts. It is unchanged in kind for three rounds and remains the frame most likely to
draw the user's newton-moon verdict.
