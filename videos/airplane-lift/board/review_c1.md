# Gate C review 1: airplane-lift hero stills + key frames

VERDICT: FAIL. The sky and lake frames reach the bar, but the tunnel frames (about 70 % of the
runtime) are flat and low in contrast with no shadows. Several of them also crop the wing's nose
or float the props, and the hook's key evidence image (B02.4) has puffs too small to read.

Frames judged: hero_s01–s04, hero_sheet, safe_heroes, key_B01.1_a … key_B04.4_b (40 key frames).
These are stills, so Motion was not scored. The Gate C motion preview has to prove it.
Library: library/bar/pass (19 stills + 5 strips), library/bar/fail (4 stills + 2 strips).
No references folder for this video. No accepted.md. No earlier verdicts.

## Yardstick (pass frames have these traits; fail frames lack them)

1. **One big, finished hero object in full view.** It fills the stage, nothing important is cropped,
   and it reads at phone size (perlin terrain block, honest-map globe/cylinder, survivorship bomber).
2. **Real lit modelled props.** They have shading, speculars and textures, with no primitive
   stand-ins (newtonmoon sphere canopy / box house fail).
3. **Light carries depth.** There is a warm/cool split, a gradient sky or a pool of light, and the
   hero separates from the background by value and colour, not only by an outline (perlin dusk,
   honest-map desk, survivorship cloud sea).
4. **A designed environment for the topic** with near/far planes (desk, cloud sea, night landscape).
5. **The idea is done by solid props.** Columns rise, the sheet wraps, plates clamp on. Thin marks
   only support. Ocean-waves failed because thin unlit lines and specks over a lit scene carried
   the idea.
6. **Lettering is set in the scene with no boxes** and is scaled to be read.
7. **Each frame has a clear single focal point**, and that point is the thing the narration names.
8. **(Motion) Something new happens every 0.5–1.5 s.** This can't be judged from stills.

## Scores

M = Models, S = Surfaces, L = Light and depth, E = Environment, X = Explanatory objects,
C = Phone composition. Motion: n/a (stills). Every frame scores at least one axis below 4 except
B01.2_a/b and B02.3_a/b.

| Frame | M | S | L | E | X | C | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01, key_B01.1_a/b | 4 | 3 | 3 | 4 | 3 | 4 | honestmap_t050 (prop in a designed room) | oceanwaves strips (lit set, thin unlit marks) |
| key_B01.2_a (paper dart) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B01.2_b (inverted jet) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B02.1_a/b, B02.2_a (race diagram) | 4 | 3 | 2 | 3 | 3 | 3 | honestmap_t010 strip (diagram on a set) | oceanwaves_t052 (dots and dashes over a static picture) |
| key_B02.2_b (shatter) | 4 | 3 | 2 | 3 | 3 | 3 | survivorship_t008 ("WRONG") | oceanwaves_t052 |
| key_B02.3_a (rake, smoke off) | 4 | 3 | 3 | 4 | n/a | 4 | honestmap_t015 | none |
| key_B02.3_b (smoke floods) | 4 | 3 | 3 | 4 | 4 | 4 | perlin_t093 strip (field fills the set) | none |
| hero_s02, key_B02.4_a/b (puff race) | 4 | 3 | 2 | 3 | 2 | 3 | honestmap_t080 (measure on the object) | oceanwaves_t052 (small specks carry the idea) |
| key_B03.1_a/b (tilt) | 4 | 3 | 2 | 3 | 3 | 4 | perlin_t140 (curve on the prop) | oceanwaves_t022 |
| key_B03.2_a/b (dyed river) | 3 | 3 | 3 | 3 | 4 | 3 | honestmap_t060 (the verb done by the medium) | none |
| key_B03.3_a/b (canoe) | 4 | 5 | 4 | 5 | 4 | 3 | survivorship_t005, honestmap_t015 | none |
| hero_s03, key_B03.4_a/b, key_B04.4_a (push down / lift) | 4 | 3 | 2 | 3 | 3 | 2 | perlin_t130 | oceanwaves_t052 (arrows over a static field) |
| key_B03.5_a/b (pressure) | 4 | 3 | 2 | 3 | 3 | 4 | honestmap_t085 | oceanwaves_t052 (glow haze, overlays) |
| key_B03.6_a/b (tons of air) | 3 | 3 | 4 | 5 | 3 | 2 | honestmap_t010 strip (counting with objects) | newtonmoon_t5.9 (small hero in a big sky) |
| key_B04.1_a/b (paper dart in tunnel) | 4 | 4 | 2 | 3 | 3 | 3 | perlin_t115 (prop standing in the set) | none |
| key_B04.2_a/b (inverted, nose up) | 4 | 3 | 2 | 3 | 3 | 4 | perlin_t130 | oceanwaves_t022 |
| hero_s04, key_B04.3_a/b (inverted lift) | 4 | 3 | 2 | 3 | 3 | 2 | perlin_t130 | oceanwaves_t052 |
| key_B04.4_b (= frame 0 view) | 4 | 3 | 3 | 4 | n/a | 4 | honestmap_t050 | none |

## Bugs (worst first)

1. **The wing's nose is cut off by the left frame edge** in hero_s03, hero_s04, key_B03.4_a/b,
   key_B04.3_a/b and key_B04.4_a. In key_B02.1–B02.4 the nose also touches the edge (x ≈ 30 px).
   This matters most in B04.2–B04.3, where the beat is "tilts the nose up" and the nose is the
   thing to look at. Every pass hero sits fully in frame (perlin_t000, honestmap_t050).
   **Fix:** move the camera pin right (e.g. pin x 1.35 → ~0.9) or pull back a little (z 1.08 → ~1.0).
   Keep the whole profile inside 40 px margins with the wake still visible to the right. Move the
   camera, not the geometry.

2. **The B02.4 / hero_s02 puff race can't be read.** This is the beat shots.yaml calls "the single
   most convincing image". The gold and cyan puffs are about 100 × 120 px smudges. The gold one
   floats about 0.3 chord above the skin, not on it. The cyan one hangs off the nose like a drip.
   Neither reads as "a parcel of air" at phone size. Compare honestmap_t010 (the counted objects
   fill the map).
   **Fix:** make the pulse a tall smoke time-line (the Babinsky look). Use a vertical band about
   1.5 chords tall, gold above the stagnation line and cyan below, 2–3× brighter than the smoke,
   and starting on the strands right against the skin. Then the split at the nose and the gold
   band running past the tail are big shapes. Push the camera in on the split (the plan already
   pushes to 1.28; go further).

3. **Props hover with no contact or shadow.**
   (a) The wing has no visible mount and casts no shadow on the floor or the far wall in any
   tunnel frame. Most visible in key_B02.3_a, where the floor is in view.
   (b) The paper dart in key_B04.1_a/b floats about 25 px above the top of its sting. The rod
   doesn't touch the dart.
   (c) A faint thin ring sits over or behind the wing in most tunnel frames (hero_s01 at about
   x 540–650, y 660–700; key_B02.3_a at about x 610–710, y 750; key_B04.2_a at about
   x 440–570, y 690). It reads as a stray ghost circle.
   **Fix:** give the wing a real mount. Run the span into a lit steel turntable disc on the far wall,
   or add a sting like the dart's, and turn the faint ring into that solid disc or remove it. Add a
   soft contact shadow from the key light onto the floor and wall. Raise the sting top to meet the
   dart's keel.

4. **The B03.6 tons-of-air frames don't do the idea.**
   (a) The cubes stand to the left while the downwash pours to the right (x 600–1080), so the
   air is not shown turning into blocks.
   (b) Each cube's front face (about 510 px) is about 1.45× the Cessna's span (about 350 px).
   The plan is true scale (9.35 m cube vs 11 m span), so either the cubes are much nearer the
   camera or they are scaled up. Proportion is the point of the beat.
   (c) In key_B03.6_b the bottom cube reaches y ≈ 1420, under the caption box (about y 1380–1450).
   The right cube (x 490–970) runs into the button rail.
   (d) The "1 ton" lettering crosses the cube edges, and in key_B03.6_b it is tangled with the
   neighbouring cube's top face.
   **Fix:** have the cubes form inside the fibre sheet, under and behind the wings, at the
   plane's depth so the eye compares cube to span at true size. Bring the Cessna closer (about
   50–60 % of width), stack the cubes downward inside x 100–880 and above y 1340, and set each
   "1 ton" on a single face, clear of the edges.

5. **The B03.3 paddle has no paddler.** The camera sees into the empty canoe, seats and all, while a
   paddle strokes by itself. It reads as a magic paddle, not as "you paddling". The canoe's stern
   is also cut by the right edge and sits in the button rail.
   **Fix:** add a paddler: a seated figure, at least torso, arms and hands on the shaft, from a
   CC0/CC-BY asset. Or reframe low and tight on blade and hull so the empty interior isn't seen.
   Pull the camera so the canoe ends inside x 900, or accept the stern crop only below the rail.

6. **The wing disappears under the dye in B03.2_b.** The gold dye is painted over the whole span,
   and the trailing edge dissolves into it. The wing is left as a 2D outline, losing the lit
   aluminium that makes it a prop. key_B02.3_b shows the same thing more mildly: smoke strands
   show through the "solid" top surface.
   **Fix:** fade smoke and dye where they overlap the wing's projected surface (depth-fade or a
   wing matte at about 30 % smoke opacity) so the metal and the trailing edge stay solid.

7. **The B03.1_b angle marker reads as a post.** The short vertical gold tick between the chord and
   the level reference looks like a strut holding the wing up, not an angle.
   **Fix:** use a thin arc at the trailing-edge vertex, where the two lines meet. Keep it a thin
   line (user rule: abstract lines stay thin).

8. **Smaller button-rail and edge contacts.** hero_s01 / key_B01.1: the wing's far tip
   (x ≈ 1000, y 830–940) sits in the rail. key_B02.2_b: the cross and shards reach x 860.
   **Fix:** keep hero geometry and the cross inside x ≤ 880 (the plan's own rule).

## Taste points (worst first)

1. **The tunnel's lighting and palette** (all side-view frames). Wall, smoke and end cap are one
   mid-dark blue-grey, with no pool of light, no falloff and no warm/cool split. The hero is
   separated only by its white outline. Pass frames separate hero from ground by light and colour
   (perlin dusk gradient, honest-map warm desk).
   - Keep as is: cool, clinical lab look. No effort. The light axis stays below the bar.
   - Light it as a set: darken the far wall, put a warm key pool on the wing and the area just
     behind it, add a vignette and light falloff toward the corners, and give the wing a slight
     warm specular. Look-dev only, low to medium effort.
   - Real smoke-tunnel look: near-black wall, smoke lit from the side by a slit light so it glows
     and the wake reads in bright relief. This is how real smoke photos look. Medium effort in
     the fibre shading. It also strengthens bug 2.

2. **The wing is a thin sliver in the side views.** The chord meets the 60 % width rule, but the
   wing fills about 8 % of the frame height. That is a thin object compared with the pass heroes.
   - Keep the near side view: the cross-section stays a true diagram.
   - Turn the camera further to 3/4 (theta about -75, phi about 80) through the explaining beats
     so more lit span shows and the wing reads as a solid object. The smoke sheet still reads.
   - Push in (z up, camera only) so the profile fills about 85 % of width, and pan to follow the
     wake when it matters.

3. **Weight of the lift and down arrows** (B03.4, B03.5, B04.1, B04.3, B04.4). They are fat
   glowing 2D arrows. The user's rule is that arrows stay abstract and thinner rather than
   thicker, and these are flat. That is right in kind but heavy in weight.
   - Keep as is: bold and readable at phone size.
   - Thinner (about 60 % width) with a crisper glow, closer to the thin lines the user accepted.
     Low effort.

4. **The B03.5 pressure clouds.** The violet "low pressure" haze is faint and muddy behind the
   lift arrow, and the orange haze below is carried mainly by its arrows.
   - Keep as is: subtle.
   - Make both glows denser and larger, clearly violet above and orange below. Low effort.
   - Also letter "low" / "high" in the scene with no boxes, in the look's type. Low effort.

5. **The jet in B01.2_b** is a stylised, invented jet (yellow and red, with the canopy shown as a
   bubble underneath). It reads as a toy or kit plane more than as "jets".
   - Keep as is: it is finished and lit, and its stripes echo the wing.
   - Swap in a recognisable aerobatic jet model (CC0/CC-BY) so "jets fly upside down" refers to
     something seen at air shows. Medium effort.

## Accepted by the user / earlier bugs still open

- No `accepted.md` and no earlier verdicts for this video.
- decisions.md (user, 2026-11-26) chose thin fibre-like smoke over drawn lines for all flow. The
  smoke is judged as that choice and is not marked down for being smoke. Its flatness
  (taste point 1) and its covering the wing (bug 6) are separate issues.

## Single weakest thing

Light and depth in the side-view tunnel frames. About 70 % of the runtime is one flat blue-grey
plane: wall, smoke and wing cap at the same value, with no shadow, no pool of light and the hero
held only by a white outline. That puts these frames nearer the ocean-waves fail (a set with thin
unlit marks) than the honest-map pass.
