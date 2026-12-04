# Review C3 · braess-paradox · Gate C stills, full review after the camera and model rebuild

VERDICT: FAIL. The rebuild works: the new cameras give real variety, and the Kenney houses
and cars make the town richer. But the hero bridge falls apart in close-up: matte tan box beams
under a streaked sky. Street-sign posts now stand in traffic lanes and pass through a cab and a
barrier. Junctions are dark blobs, and one count board stands in the river.

Scope: 5 hero stills, 40 keyframes (B01.1 to B05.3, a and b), and safe_heroes.png. Step 0 was
skipped (stills, no opening video). No `board/references/` folder and no `accepted.md`.
`visual-quality-bar.md` is present and was read. The look in decisions.md is "model town
morning": a deliberate stylised miniature, so I do not mark it down for not being photoreal. It
still has to look finished and solid.

## Yardstick (pass vs fail traits)

1. The hero is big and readable at phone size (perlin_t000 mountain, survivorship_t002 bomber,
   honestmap_t075 globe limb).
2. Every hero surface has a material that holds up close (voxel textures, riveted plane, the
   wood-grain canoe in airlift_lake). Nothing near the lens is a plain box or rod.
3. A directional key light with crisp cast shadows, and depth from haze and a horizon.
4. A designed, topic-fitting environment with a believable sky (volumetric clouds in
   survivorship and airlift, dusk gradient in perlin), never a void.
5. The idea is carried by props doing the verb (plates clamp, the map wraps, glass cubes).
   Abstract marks stay thin.
6. Lettering has a physical carrier in the world, with no boxes and nothing floated
   (no-pill-labels, widened 2026-11-28).
7. It is clean: nothing intersects, nothing important is under the captions or the rail, and
   objects sit on the ground they belong on.
8. Fail traits: primitive stand-ins near the lens (newtonmoon_s01_t0.0), a tiny hero, thin
   overlays doing the explaining (newtonmoon_s01_t4.9), wavy or streaky fake air or sky
   (airlift_wavy_air).

## Scores (1–5)

M = models, S = surfaces, L = light and depth, E = environment, X = explanatory objects,
P = phone composition. Motion: not scored (stills). Every beat's a→b pair shows a new state.
Lettering is all in-world (dot-matrix signs, green street signs, road paint), so no cap applies.

| Frame | M | S | L | E | X | P | Closest pass / fail | Note |
|---|---|---|---|---|---|---|---|---|
| hero_s01 | 3 | 4 | 4 | 3 | 4 | 4 | perlin_t100 (world depth) / none | Sign pole in the left lane. Streaked sky. Cardboard skyline boxes at the vanishing point |
| hero_s02 | 4 | 4 | 4 | 4 | 4 | 3 | perlin_t000, honestmap_t015 / none | Lower "4" board covers the lower bridge's top tower and cables |
| hero_s03 | 4 | 4 | 4 | 4 | 4 | 3 | honestmap_t060 / none | Work blocks cut by the right edge in the caption band. Cars cut at the left. Dark smudge on the upper bridge deck |
| hero_s04 | 2 | 3 | 4 | 3 | 4 | 4 | survivorship_t002 (hero vehicle) / newtonmoon_s01_t0.0 for the beams | Bridge = matte tan box beams and round rods filling half the frame. Streaked sky. White glare slab under the deck |
| hero_s05 | 4 | 4 | 4 | 4 | 4 | 3 | perlin_t000 / none | Same "4" board on the bridge |
| B01.1_a | 3 | 4 | 4 | 3 | 4 | 4 | perlin_t100 / none | = hero_s01 |
| B01.1_b | 4 | 4 | 4 | 4 | 4 | 3 | honestmap_t015 / none | **Sign pole goes into a taxi roof** |
| B01.2_a | 4 | 4 | 4 | 3 | 4 | 4 | honestmap_t105 / none | Good barrier close-up. Streaked sky |
| B01.2_b | 4 | 4 | 4 | 4 | 5 | 4 | honestmap_t105 (lettering in the world) / none | The painted "?" is excellent |
| B01.3_a | 3 | 4 | 4 | 3 | 4 | 4 | survivorship_t004 strip (packed objects) / none | Skyline boxes. Red kerb strip OK as an abstract mark |
| B01.3_b | 4 | 4 | 4 | 4 | 3 | 4 | perlin_t000 / none | No cars at all on the town roads |
| B02.1_a | 4 | 4 | 4 | 4 | 4 | 3 | airlift_lake (close hero) / none | Bottom 40 % is out-of-focus lawn. HOME sign base sits on the road in front of the van |
| B02.1_b | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t000 / none | WORK sign clear of the rail now |
| B02.2_a | 3 | 3 | 4 | 4 | 4 | 4 | airlift_lake falls short / newtonmoon_s01_t0.0 (beams) | Bridge towers = plain tan square beams near the lens |
| B02.2_b | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 / none | Good |
| B02.3_a | 3 | 3 | 4 | 4 | 4 | 3 | perlin_t115 / none | Bridge in the top half, bottom 40 % empty lawn. Grey box piers |
| B02.3_b | 3 | 3 | 4 | 4 | 4 | 4 | survivorship_t005 / none | Packed red deck reads well. Beams up close |
| B02.4_a | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t015 / none | Good |
| B02.4_b | 4 | 4 | 4 | 4 | 4 | 3 | perlin_t000 / none | "4" board on the bridge (as hero_s02) |
| B03.1_a | 3 | 4 | 3 | 4 | 4 | 3 | perlin_t115 / none | Shortcut reads as a thick raised runway with a long dark shadow band. Messy blurred junction at the bottom left |
| B03.1_b | 4 | 4 | 4 | 4 | 4 | 3 | = hero_s03 | |
| B03.2_a | 3 | 3 | 3 | 3 | 4 | 4 | none / none | Dark navy grade. **Ragged dark blob and a step in the road** just past the bridge, right ahead of "your car" |
| B03.2_b | 4 | 4 | 4 | 3 | 4 | 4 | airlift_air_cubes (sky) falls short | Good shortcut view. Streaked sky |
| B03.3_a | 4 | 4 | 4 | 4 | 4 | 3 | perlin_t000 / none | Windmill fragment cut at the bottom-left corner |
| B03.3_b | 4 | 4 | 4 | 4 | 4 | 4 | airlift_lake / none | Good. Painted teal arrow on the asphalt |
| B03.4_a | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t060 / none | Good |
| B03.4_b | 4 | 4 | 4 | 4 | 5 | 4 | honestmap_t010 strip (counting with objects) | The queue on the shortcut is the best "everyone" frame |
| B04.1_a | 3 | 4 | 4 | 4 | 3 | 2 | none / none | "Look at the bridges": the bridge is squashed against the left edge and cut. Dark junction disc |
| B04.1_b | 3 | 3 | 4 | 3 | 4 | 4 | survivorship_t002 / newtonmoon_s01_t0.0 (box building) | Office block = white box with blue squares near the lens. Beams |
| B04.2_a | 4 | 4 | 4 | 4 | 4 | 3 | honestmap_t015 / none | Upper "1" board still touches the upper bridge's exit tower |
| B04.2_b | 4 | 4 | 4 | 4 | 4 | 3 | honestmap_t060 / none | "Your car" ring sits behind the pylon and cables |
| B04.3_a | 3 | 3 | 4 | 4 | 4 | 3 | none / none | **"4" board on a plinth in the river**. Navy junction disc at the bridge foot |
| B04.3_b | 4 | 4 | 4 | 4 | 5 | 4 | honestmap_t085 / none | Red 8s and red decks: strong |
| B04.4_a | 2 | 3 | 4 | 3 | 5 | 4 | honestmap_t105 (sign) / newtonmoon_s01_t0.0 (beams) | Sign reads perfectly. Bridge beams, streaked sky |
| B04.4_b | 2 | 3 | 4 | 3 | 5 | 4 | same | = hero_s04 |
| B04.5_a | 3 | 3 | 3 | 3 | 4 | 4 | none / none | Same dark muddy deck-cam as B03.2_a. Thick white ring |
| B04.5_b | 4 | 4 | 4 | 4 | 4 | 4 | airlift_lake / none | Good |
| B04.6_a | 4 | 4 | 4 | 4 | 4 | 3 | none / none | Bottom 40 % empty lawn. Thick red+white double ring |
| B04.6_b | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t000 / none | Good |
| B05.1_a | 3 | 4 | 4 | 4 | 4 | 4 | survivorship_t005 / none | Barriers about 3× car height. Brown junction disc with a red deck strip poking over it |
| B05.1_b | 4 | 4 | 4 | 4 | 4 | 3 | = hero_s05 | |
| B05.2_a | 4 | 4 | 4 | 3 | 4 | 3 | honestmap_t105 (title lettering) / none | Name sign reads. Streaked sky. Windmill and barriers sliced at both edges |
| B05.2_b | 4 | 4 | 4 | 3 | 4 | 4 | perlin_t100 / none | Pole in the lane. Skyline boxes |
| B05.3_a | 4 | 4 | 4 | 3 | 4 | 3 | none / none | **Pole base passes through the barrier legs** |
| B05.3_b | 3 | 4 | 4 | 3 | 4 | 4 | perlin_t100 / none | Pole stands in the lane next to the cabs. Streaked sky |
| safe_heroes | — | — | — | — | — | 4 | — | Captions and lettering clear of the rail. Only the hero_s03 work blocks and stray edge fragments sit in the caption band |

## Bugs (worst first)

1. **The hero bridge falls apart in close-up** (hero_s04, B04.4_a/_b, B02.2_a, B02.3_a/_b,
   B04.1_b, B03.2_a, B04.5_a, B04.3_a). The towers are plain square tan beams with flat ends.
   The cables are smooth round rods, the piers are grey boxes, and everything has one matte
   colour. The plan's "gold satin steel" does not show. In hero_s04, the "now takes 80" payoff,
   these beams fill half the frame. Next to survivorship_t002's riveted plane or airlift_lake's
   wood-grain canoe, it reads as the newtonmoon_s01_t0.0 failure: primitive geometry near the
   lens. **Fix:** stay in the model-town style, but build the towers as tapered pylons with
   bevels, two cross-braces and a portal arch. Paint them satin metallic (gold paint, metallic
   about 0.8, roughness about 0.35), with a panel/rivet normal map and edge wear. Give the
   cables strands and clamp bands, and give the deck a girder fascia. Or replace the bridge
   with a downloaded CC0 suspension bridge, repainted. Keep its size.
2. **The street-sign pole stands in the traffic lane and collides with objects** (B01.1_b: the
   pole goes into a taxi roof; B05.3_a: the pole base passes through the barrier legs;
   hero_s01, B01.1_a, B05.2_b, B05.3_b: the pole is planted in the left lane among the cabs).
   C2 had it on the sidewalk, so this is a regression. **Fix:** plant the pole on the kerb
   corner (sidewalk), with the plate cantilevered over the lane. Then check every city camera
   so that no cab or barrier overlaps the pole or its base.
3. **The sky reads as vertical falling streaks, not clouds** (hero_s04, B04.4_a/_b, B05.2_a,
   hero_s01, B01.1_a, B01.2_a, B03.2_b, B04.1_b, B05.3_b). Parallel wisps run straight up the
   frame, like rain or a stretched texture. They look most like the rejected
   airlift_wavy_air, and they are far from the real clouds in survivorship_t002 or
   airlift_air_cubes. **Fix:** remap the sky so clouds flatten and converge toward the horizon
   (a correct equirect dome, or a cloud plane in perspective). Or use soft cumulus with lower
   contrast. As a fallback, a clean warm-to-blue gradient with a few low clouds near the
   horizon.
4. **Junctions are dark blob discs** (B03.2_a: a ragged dark patch and a step in the asphalt
   right ahead of "your car"; B04.5_a; B04.3_a: a navy disc at the bridge foot; B05.1_a: a brown
   disc with the red deck strip poking out over it; B04.1_a; B03.1_a). The asphalt texture,
   lane lines and kerbs stop at the disc, and grey abutment blocks stick up past the deck.
   These are the same "blob junctions" behind the first town rejection. **Fix:** model each
   junction as continuous road: the same asphalt material, kerbs that fillet round the merge,
   lane paint continued or stopped at a stop line. Ramp each bridge deck down to road height,
   with no step and no abutment block above the surface. Clip the red jam tint to the deck.
5. **A count board stands in the river and still sits on the lower bridge** (B04.3_a: the "4"
   board on a plinth in the water; hero_s02, B02.4_b, hero_s05, B05.1_b: in the map view its
   lower-right corner still covers the lower bridge's top tower and cables; B04.2_a: the upper
   "1" touches the upper bridge's exit tower). **Fix:** seat each board on dry land with a post
   that you can see in the close cameras. Lower "4": on the lawn inside the loop, about 60 px
   further left and up, clear of the tower. Then re-check B04.3_a, where it must stand on the
   bank.
6. **"But look at the bridges" does not frame the bridge** (B04.1_a). The packed bridge is
   squeezed against the left edge and cut, while the empty shortcut and lawn fill the frame.
   **Fix:** yaw or pan the camera so the whole packed bridge, both towers, sits centred in the
   upper two-thirds. Move the camera; do not rescale.
7. **Empty lower frame in close shots** (B02.3_a, B04.6_a, B02.1_a: the bottom 40 % is
   featureless or out-of-focus lawn). The C2 framing bug is unchanged in B02.3_a. **Fix:** pitch
   down and drop the subject about 150–200 px, so the bridge or car sits mid-frame and the
   river bank or road fills the space above the caption band.
8. **The work office blocks are plain boxes** (B04.1_b near the lens, B03.3_b, every map view).
   Each is a white or brick box with a painted window grid, all with the same roof drum.
   **Fix:** use the textured facades from the city set, or a CC0 commercial-building kit
   (repainted to match the Kenney houses), with 2–3 variants.
9. **The shortcut barriers are out of scale** (B05.1_a, about 3× car height, with lamps as big
   as a car cabin). Next to the town cars they look like giant props. **Fix:** size them like
   the city barriers, about 1.2× car height, and push the camera in to keep them readable.
10. **Minor:** B01.3_b has no cars on the town roads (cars are meant to move in every beat).
    Partial objects are cut at frame corners in B03.3_a (windmill), B05.2_a (windmill and both
    barrier pairs) and B05.1_a (a blurred beige mass, bottom left). A white glare slab sits
    under the deck at the waterline in hero_s04 and B04.4 and reads as a hole. Hide or reframe
    the fragments. Darken or ripple the water under the deck.

## Taste points (the user decides)

1. **Low-poly toy cars in tight close-ups** (B03.2_a, B04.5_a, B03.4_a, B04.6_a). Seen this
   close, the Kenney bodies are flat-colour blocks with gradient windows.
   - (a) Keep. It is a coherent model-town style the user asked for. No effort.
   - (b) Keep the meshes, but add bevels, a satin clearcoat and an environment reflection on
     the glass. Low to moderate effort; they read as painted die-cast toys.
   - (c) Pull these cameras back about 20 % so a car fills at most a third of the width.
     Low effort; this does not undo C1 bug 1 as long as the car stays over about 110 px.
2. **The deck-cam shots are dark and blue** (B03.2_a, B04.5_a). The trap's cool grade (C1 taste
   point 3) plus the tower shadow make them the murkiest frames.
   - (a) Keep. It feels claustrophobic, which suits the jam.
   - (b) Let the low sun hit the deck through the towers, or add a warm bounce, so the car and
     deck stay readable. Low effort.
3. **The map camera repeats** (hero_s02 = B02.4_b, hero_s05 = B05.1_b, B01.3_b, B02.1_b,
   hero_s03 = B03.1_b, B04.6_b: about 8 of 45 keys are the same top-down view). The user
   objected to "the same drone shot" before.
   - (a) Keep. The map is the scoreboard, a recurring anchor.
   - (b) Change the height and angle per use (a 3/4 tilt for B04.6_b, closer for B05.1_b).
     Low effort.
   - (c) Use the map only three times: setup, trap and payoff. Moderate effort.
4. **Cardboard skyline at the vanishing point** (hero_s01, B01.1_a, B01.3_a, B05.2_b, B05.3).
   Untextured beige boxes sit in the brightest part of the frame.
   - (a) Keep. They are distant and hazed. No effort.
   - (b) Give them a faint window texture and stronger haze, so they read as far buildings.
     Low effort.
5. **Thick rings near the lens** (B03.2_a, B04.5_a; the red+white double ring in B04.6_a).
   abstract-explanatory-lines says these marks stay thin.
   - (a) Keep. They read instantly on a phone.
   - (b) Halve the band width and add a soft glow. Low effort.
6. **The teal route ribbon starts at the car's rear bumper** (B03.2_a/_b), so it reads like
   something trailing from the car.
   - (a) Keep.
   - (b) Run the ribbon ahead of the car to show the route to come. Low effort.

## Accepted by the user / earlier bugs still open

- No `accepted.md`: nothing is waived.
- Checked against C2's open items:
  - **The "4" board on the lower bridge: partly fixed.** It moved inside the loop but still
    covers the bridge's top tower (bug 5).
  - **B04.2 "your car": partly fixed.** The ring is fully in frame in _a, but the NOW car is
    still behind the pylon and cables in _b.
  - **W 42 St plate: partly fixed.** It is foreshortened in B01.1_b and B05.3_b but still
    square to the lens in hero_s01 and B01.2_a. The pole moved into the lane (bug 2).
  - **B02.3 framing: still open** (bug 7).
  - **WORK sign in the rail: fixed.**
  - **B01.1 barriers over cabs: still to check in motion.** In hero_s01/B01.1_a a cab still
    stands between the middle barrier's legs.
- C1 taste points 2 (the huge billboard), 3 (the S04 cool shift), 4 (the BEFORE car looks
  like "your car") and 5 are still open for the user. C1 taste point 1 (stamped houses and
  cars) is resolved by the Kenney models, except the identical work blocks (bug 8).

## Single weakest thing

hero_s04, the "now takes 80" payoff. The bridge fills half the frame and shows matte tan box
beams and round rods under a sky of vertical streaks. It is the one frame where the hero object
has to look its best, and it looks the most primitive.
