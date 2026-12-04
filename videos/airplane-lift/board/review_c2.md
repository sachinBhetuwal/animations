# Gate C review 2: airplane-lift hero stills + key frames

VERDICT: FAIL. The second pass fixes most of review 1 (nose crops, puff race, mount, paddler
framing, pressure lettering). But in every "push air down" frame the plain smoke still runs almost
straight past the trailing edge. The idea the video stands on, the wing bending air down, is
carried by three white arrows over a nearly straight flow instead of by the flow itself. Light is
also still below the bar: there is not a single shadow in the tunnel.

Frames judged: hero_s01–s04, hero_sheet, safe_heroes, key_B01.1_a … key_B04.4_b (38 key frames).
These are stills, so Motion is not scored.
Library: library/bar/pass (19 stills + 5 strips), library/bar/fail (4 stills + 2 strips); no
motion.md. No references folder for this video.

## Yardstick (in the pass frames, missing from the fail frames)

1. **One big, finished hero, fully in frame**, readable at phone size (perlin terrain block,
   honest-map globe/cylinder, survivorship bomber).
2. **Real modelled, textured props**, with no primitive stand-ins (newtonmoon's sphere canopy, box
   house and flat disc fail).
3. **Light carries depth**: a gradient sky, a light pool, shading and shadow. The hero separates
   from the ground by value and colour.
4. **A designed environment for the topic** with near and far planes.
5. **The idea is done by the prop or medium itself.** Columns rise, the sheet wraps, plates clamp
   on. Thin marks only support. Ocean-waves failed because thin marks over a lit scene carried
   the idea.
6. **Lettering set in the scene with no boxes**, sized to read.
7. **A single focal point that is the thing the narration names.**
8. (Motion) Something new every 0.5–1.5 s. Not judgeable from stills.

## Scores

M = Models, S = Surfaces, L = Light and depth, E = Environment, X = Explanatory objects,
C = Phone composition. Motion: n/a (stills).

| Frame | M | S | L | E | X | C | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01, key_B01.1_a/b, key_B04.4_b (hook 3/4) | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t050 (prop in a designed room) | none |
| key_B01.2_a (paper dart, sky) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B01.2_b (inverted jet) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B02.1_a/b, B02.2_a (myth diagram) | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t010 strip (diagram on the set) | oceanwaves_t052 (dots over a static scene) |
| key_B02.2_b (shatter) | 4 | 4 | 3 | 4 | 4 | 3 | survivorship_t008 ("WRONG") | none |
| key_B02.3_a/b (rake, smoke floods) | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t015, perlin_t093 strip | none |
| hero_s02, key_B02.4_a/b (puff race) | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t080 (measure on the object) | none |
| key_B03.1_a/b (tilt) | 4 | 4 | 3 | 4 | 3 | 4 | perlin_t140 (curve on the prop) | oceanwaves_t022 |
| key_B03.2_a/b (dyed river) | 4 | 4 | 3 | 4 | 4 | 4 | honestmap_t060 (the medium does the verb) | none |
| key_B03.3_a/b (canoe) | 5 | 5 | 4 | 5 | 4 | 3 | survivorship_t005, honestmap_t015 | none |
| hero_s03, key_B03.4_a/b, key_B04.4_a (push down / lift) | 4 | 4 | 3 | 4 | **2** | 4 | perlin_t130 | **oceanwaves_t052** (arrows over a flow that doesn't change) |
| key_B03.5_a/b (pressure) | 4 | 4 | 3 | 4 | 3 | 3 | honestmap_t065 (lettering in the scene) | oceanwaves_t052 (glow haze + arrows) |
| key_B03.6_a/b (tons of air) | 4 | 3 | 4 | 5 | 3 | **2** | honestmap_t085 (glass prop) | newtonmoon_t5.9 (small hero in a big sky) |
| key_B04.1_a/b (dart in tunnel) | 4 | 4 | 3 | 4 | 3 | 3 | perlin_t115 (prop standing in the set) | none |
| key_B04.2_a/b (inverted, nose up) | 4 | 4 | 3 | 4 | 3 | 4 | perlin_t130 | oceanwaves_t022 |
| hero_s04, key_B04.3_a/b (inverted lift) | 4 | 4 | 3 | 4 | **2** | 4 | perlin_t130 | **oceanwaves_t052** |

## Bugs (worst first)

1. **The smoke doesn't show the downwash. The arrows do all the work.** This affects hero_s03,
   hero_s04, key_B03.4_a/b, key_B04.3_a/b, key_B04.4_a and B04.1_b ("smoke behind bends down").
   Behind the trailing edge the white strands drop about 2° (hero_s03, x 700–1080, y 950–1100).
   To the eye they are straight. The three white arrows point down into a flow that visibly goes
   on level. key_B04.3_a is captioned "still bends air downward", and nothing in it bends. That
   is the ocean-waves fail (oceanwaves_t052: the idea as marks over a picture that doesn't
   change), on the beats the whole video exists for. key_B03.2_b shows it can be done: there the
   dyed river clearly leaves the wing angled down.
   **Fix:** make the plain smoke wake follow a real downwash angle. It should be clearly visible
   (about 8–12° behind the trailing edge at the shown angle of attack, and wider than the
   chord), and flat far from the wing, so the bend reads against the straight strands above and
   below. Thin the strand density away from the wing so the uniform field doesn't swamp the bend.
   Simplest route: keep the B03.2 gold/cyan dye running through B03.4 and B04.3, so the river you
   just saw bending is what the arrows point at. The arrows stay thin abstract marks (user rule);
   don't remodel them.

2. **There are still no shadows or contact anywhere in the tunnel.** This is open from review 1,
   bug 3a. The wing throws no shadow on the turntable or the wall behind it, though a warm key
   pool now lights it from the front. The rake rod (key_B02.3_a, x 100–125, y 1380–1580) and the
   dart's sting (key_B04.1_a/b, x 400–430, y 1600–1880) go into the floor with no contact shadow
   and no base. Every pass hero sits on its ground (honestmap_t015 globe on the desk,
   perlin_t115 slab in the landscape).
   **Fix:** let the key light cast a soft shadow of the wing onto the turntable and wall (it
   also separates the hero from the warm pool). Add a darkened contact blob and a small base
   plate where the rake and the sting meet the floor.

3. **The B03.6 tons-of-air frames still don't land.** This is partly open from review 1, bug 4.
   - The Cessna spans only about 39 % of the width (x 265–685, y 385–490) at the top of a big sky.
     The hero is a small object in an empty frame, like newtonmoon_t5.9.
   - In key_B03.6_a the one cube stands to the left of the downwash, not in it. The air isn't
     seen turning into a block.
   - In key_B03.6_b the three wireframe cubes overlap one another. Cube 2's back edge runs
     through its own "1 ton" (x ≈ 795, y 810–880), and cube 3's top face cuts across the bottoms
     of cubes 1 and 2. That makes "three" hard to count.
   - The cubes are white edge lines with almost no face, so they read as diagram boxes rather
     than the "glassy cubes" the plan names (compare the tinted glass cylinder in
     honestmap_t085).

   **Fix:** bring the Cessna to about 55–60 % of the width (camera, not scale). Let each cube
   condense inside the falling sheet under the wings. Stack the three so they don't overlap
   (side by side or in a clean column, all inside x 100–880 and above y 1340). Give the faces a
   light glass tint and a specular edge so they read as solid blocks of air. Put each "1 ton"
   on one face, clear of every edge.

4. **The "boat forward" arrow floats in the sky** (key_B03.3_b, gold arrow x 470–750,
   y 385–430, above the mountains). It isn't attached to the canoe, which sits about 100 px lower
   (gunwale y ≈ 510). The near pointed end of the canoe (x ≈ 650–790) also reads to a viewer as
   the bow, and the arrow points away from it. The motion (the canoe surging left) explains it,
   but the still doesn't.
   **Fix:** anchor the gold arrow on the hull at the gunwale, starting from the canoe and
   pointing left along its length, so it moves with the boat.

5. **Left-edge crops in B04.1.** In key_B04.1_a/b the dart's nose sits at x ≈ 30. In B04.1_b
   the red dashed "longer path" hump starts off-frame (x 0, y 840), and the ruler digits are
   half cut (x 0–15). This beat is about the dart's flat top, so the whole dart and the whole
   crossed-out hump should be in view, as every pass hero is (perlin_t000, honestmap_t050).
   **Fix:** move the camera pin left (or pull back slightly) so the dart sits inside about
   80–880 px, with the hump fully in frame. Move the camera, not the geometry.

6. **The B03.1_b angle marker still reads as a post.** This is open from review 1, bug 7. It is
   now a filled gold wedge with a thick vertical gold bar at the nose (x 55–68, y 825–930) that
   looks like a strut under the leading edge, pressed against the frame edge.
   **Fix:** draw a thin arc at the trailing-edge vertex, where the chord and the level line
   meet. Drop the vertical bar. Keep it a thin line (user rule).

7. **Small safe-zone contacts.**
   - key_B03.5_b: "high" (x 625–855, y 1195–1290) touches the top of the caption zone in
     safe_heroes. Lift it about 60 px or set it left of the arrows.
   - key_B02.2_b: red shards reach x 845–890 at y 1100–1330, inside the button rail. Keep debris
     inside x ≤ 880, or let it leave the frame fast.
   - key_B01.2_b: the jet's nose sits at x ≈ 55 with its pitot boom running off the left edge.
     Give it about 60 px of air.

## Taste points (worst first)

1. **The dyed river in B03.2 is heavy** (key_B03.2_b). The gold and cyan bands are dense,
   saturated bundles, much brighter and thicker than the white fibres. The user asked for flow
   "not thick ... kinda like fiber".
   - Keep as is: it reads instantly at phone size, and it's the frame that best shows the
     downwash. No effort.
   - Thin the dye: lower its density and opacity by about 40 % so it looks like tinted strands of
     the same smoke, not ribbons. Low effort, slightly less punch.
   - Keep the full strength only on "downward" and fade it to the thinner version after. Low
     effort.

2. **The B03.6 downwash reads like a waterfall.** A straight vertical curtain of bright white
   streaks hangs from the wings, closer to a water-bomber dump than to air.
   - Keep as is: from behind, a falling sheet is honest, and it makes "throw air down" literal.
   - Make it air: lower the opacity, add a slight backward rake and a wingtip-vortex curl at each
     end, and fade it into haze lower down. Medium effort.
   - Tint it very faintly cool (not white) so it separates from the white clouds below. Low
     effort.

3. **The white outline round the wing profile** (every tunnel frame). A thick white stroke
   still holds the near cross-section. The warm pool now separates the wing anyway.
   - Keep it: it is the diagram's anchor and it reads at phone size.
   - Thin it to about half, so the lit rib face and the skin carry the shape. Low effort.

4. **The 0–8 ruler** (most tunnel frames). In the side views its spine sits off the left edge, so
   there's a column of bare digits that the narration never uses.
   - Keep as is: lab dressing that sells "wind tunnel".
   - Bring the whole ruler in frame on the far wall as a printed scale (part of the set). Low
     effort.
   - Remove it from the side views. Low effort, less clutter near the nose.

## Accepted by the user (seen, not counted)

- The near side-on view of the wing for the explaining shots, with a thin profile in the frame
  ("Keep side view"). The thinness of the profile is not marked down.
- The procedural aerobatic jet in key_B01.2_b ("Keep it"). It is scored as finished and lit.
- From decisions.md (Design), choices the user made after review 1, so the related taste points
  are closed: the warm pool on the wing against a darker wall, fibre-like smoke (not lines), and
  the stronger pressure clouds with "low"/"high" lettered in the scene.

## Earlier bugs (review_c1)

- Fixed: 1 (nose crops in the side views; only B04.1 still crops, see bug 5). 2 (the puff race
  is now two tall, readable time-lines). 3b (the sting now meets the dart). 3c (the stray ring is
  now the turntable mount, solid in key_B02.3_a). 5 (reframed low and tight, the empty canoe
  isn't seen, the stern sits inside x 800). 6 (the wing stays visible under the dye in B03.2_b).
- Still open: 3a (no shadow or contact, bug 2 here). 4 (B03.6: small Cessna, cubes off the
  sheet, tangled cubes, bug 3 here). 7 (the angle marker reads as a post, bug 6 here). 8 (rail
  contacts, now smaller, bug 7 here).

## Single weakest thing

The downwash isn't visible in the plain smoke. "Push air down" and "still bends air downward" are
shown by three white arrows on a flow that goes past the wing almost level. The one claim the
viewer must see with their own eyes is drawn on, not shown.
