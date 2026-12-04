# Gate C review 1: plane-boarding (hero stills + key frames)

VERDICT: FAIL. The aisle interior (hero_s01) and the sunset queue (B06.1_a) come close, but most frames sit in an empty beige/grey void or in front of a box hangar. The cutaway cabins have no bins for the bags to go into, the gold stow light can't be seen at phone size, and there are pose and clipping bugs throughout.

Frames judged: hero_s01..s06, key_B01.1..B06.2 (a/b), safe_heroes.png. No `accepted.md`, no earlier verdicts. `library/bar/motion.md` doesn't exist. These are stills, so motion is not scored.

## Yardstick (pass frames vs fail frames)

1. The hero object is big and obvious: it fills most of the width, and frame 0 already shows the payoff (perlin_t000, survivorship_t002).
2. Every surface has a material: voxel textures, desk wood grain, riveted tunnel panels, volumetric clouds, canoe planks. No flat untextured planes.
3. A designed world behind the subject: dusk sky, chart-room desk, cloud sea, mountain lake. Never an empty backdrop (the fail newtonmoon frames are flat disc + sky).
4. Directional light with shading, contact shadows and atmospheric depth that separates near from far.
5. The idea is carried by solid props doing the verb (plates clamp on, the map wraps, glass air cubes). Abstract marks stay thin and secondary.
6. Lettering belongs to the world (map type, sky lettering, signs), never in boxes.
7. Hero models are detailed (bomber rivets and holes, canoe strakes), not primitive stand-ins (fail: sphere-blob canopy, box farmhouse).

## Scores (1-5: Models / Surfaces / Light / Environment / Explanatory / Phone composition)

| Frame | Mo | Su | Li | En | Ex | Co | Closest pass / fail |
|---|---|---|---|---|---|---|---|
| hero_s01 = B01.1_a = B06.2_b | 3 | 2 | 3 | 4 | 4 | 4 | honestmap_t015 (one hero, designed room) / none |
| B01.1_b | 3 | 2 | 3 | 4 | 4 | 4 | same; bins and seated heads read well |
| B01.2_a | 2 | 2 | 2 | 1 | 3 | 2 | / newtonmoon_s01_t0.0 (plain primitive shell on a bare ground plane, cold flat light) |
| B01.2_b | 3 | 2 | 3 | 2 | 4 | 3 | perlin_t130 (props + in-world signs) / newtonmoon_t5.9 (top third empty) |
| B02.1_a, B02.1_b = hero_s02 | 3 | 2 | 3 | 2 | 4 | 3 | perlin_t130 / top 35 % is a featureless beige-grey void |
| B03.1_a | 3 | 2 | 3 | 3 | 3 | 3 | / ocean thin overlays (bin rails as long lines across the seats) |
| B03.1_b | 2 | 2 | 3 | 2 | 3 | 3 | survivorship_t005 (close on the prop) / newtonmoon_t0.0 (box hangar, pill bag) |
| B03.2_a | 3 | 2 | 3 | 2 | 4 | 4 | honestmap_t085 (the idea painted onto the object: pink seats) / flat wall backdrop |
| B03.2_b = hero_s03 | 3 | 2 | 3 | 2 | 3 | 3 | / clipping bodies, flat wall |
| B03.3_a | 2 | 2 | 3 | 1 | 3 | 2 | / grey void fills 40 %, faces clip, near-lens bag and arm |
| B03.3_b | 2 | 2 | 3 | 1 | 3 | 2 | / grey void fills 50 %, near-lens faceted head |
| B04.1_a | 3 | 2 | 3 | 3 | 2 | 3 | / seated people with raised hands, gold lights a few pixels |
| B04.1_b | 2 | 2 | 3 | 1 | 3 | 3 | / grey box hangar fills the top third |
| B04.2_a, B04.2_b = hero_s04 | 3 | 2 | 3 | 1 | 2 | 3 | / a huge untextured wall and ceiling fill the top third; stow lights invisible |
| B05.1_a, B05.1_b | 3 | 2 | 3 | 2 | 4 | 3 | honestmap_t085 (gold seats carry the idea) |
| B05.2_a = hero_s05 | 2 | 2 | 3 | 2 | 3 | 3 | survivorship_t005 / pill-blob bags near the lens, grey slab horizon |
| B05.2_b | 3 | 2 | 3 | 2 | 3 | 3 | / seated people cheering with both hands up |
| B05.3_a, B05.3_b | 3 | 2 | 2 | 1 | 4 | 4 | honestmap_t105 (lettered object) / empty slab and grey band behind |
| B06.1_a | 3 | 2 | 3 | 3 | 3 | 4 | survivorship_t002 (real sky) — best outdoor frame |
| B06.1_b = hero_s06 | 3 | 2 | 3 | 3 | 3 | 3 | / bag lane with no owners, wrong-way walker |
| B06.2_a | 2 | 2 | 3 | 3 | 3 | 3 | / faceted head and ponytail fill the frame |

No frame has every applicable score at 4 or above. Surfaces (2) and Environment (1-2) fail across the set.
Lettering: the gate signs, PRIORITY sign and BOARDING TIME board are in-world wayfinding, not floating text. No cap.

## Bugs (worst first)

1. **Empty or placeholder environment.** Affects B01.2_a/b, B02.1_a/b, hero_s02, B03.1_b, B03.2_a/b, hero_s03, B03.3_a/b, B04.1_b, B04.2_a/b, hero_s04, B05.2_a, hero_s05, B05.3_a/b.
   - The top third to half of these frames is a featureless beige/grey void, a giant untextured wall and ceiling (hero_s04, B04.2), a flat grey slab horizon (hero_s05), or a grey box hangar with a dark rectangle door (B03.1_b, B04.1_b).
   - The planned hangar (corrugated walls, open doorway), terminal, control tower and curved sunset sky wall are missing or primitive. Falls short of survivorship_t002's cloud sea and airlift_lake's lake and mountains. It echoes newtonmoon_t0.0's box house on a flat ground.
   - Fix: place the sunset sky wall behind every outdoor camera, including the high race view, so sky fills the upper frame instead of the void. Build a real hangar (corrugated panels, lit open doorway, roof trusses) and terminal and tower silhouettes. Texture the apron: concrete slabs with joints, stains, tyre marks, painted stand numbers. In S03/S04, swing or lower the cameras so the sky or hangar doorway fills the back of the frame, not a blank wall.
2. **Overhead bins missing in every cutaway (crown off).**
   - Bags are lifted toward a thin pale plank, so the key action ("put their bag up") has no target. The planks also slice diagonally across seats and people near the lens (B03.1_b, B04.1_b, B05.2_a, hero_s05, B03.1_a, B05.1).
   - These are scene objects, not abstract marks, so the thin-lines rule does not protect them.
   - Fix: keep the bins on the cutaway as open bin boxes with doors swung up, at real height, so bags visibly slide in and the doors close. If the camera needs the view, cut the bins lengthwise but keep their shelf and back wall.
3. **Gold stow light is invisible at phone size** (B04.1_a, B04.2_a/b, hero_s04, B05.2_a).
   - It shows as a few-pixel yellow dash on the rail, so the "one at a time vs many at once" thread doesn't read.
   - Fix: light the inside of each open bin, or a glowing strip under the bin lip about one row wide, with bloom. It should read as a lit row at 1/4 scale, the way the pink seats do in B03.2_a.
4. **Seated passengers raise both hands** like riders on a rollercoaster (B05.2_b: the whole rear block; B04.1_a: most seated people; probably the same in B02.1).
   - Fix: the seated pose puts the forearms on the armrests or lap. Check the blend from the stow pose into the sit pose.
5. **Bodies pass through each other and through props.**
   - B03.3_a: the man behind's hair covers the face of the woman in front like a mask.
   - B03.3_b: heads stack like a totem.
   - hero_s03 / B03.2_b: a dark-haired man sits in mid-air in the aisle, overlapping the woman walking. A limb sticks out under a seat at the lower right.
   - B03.1_b: the suitcase's telescopic handle touches the suited man's head.
   - B04.1_b: people pile up in the doorway.
   - Fix: keep at least about 0.5 m between queued people in the race-to-world mapping. Use the sit pose only at a seat position. Run a simple clearance check between bag and handle and nearby heads.
6. **Flat lighting.** The planned low warm sun with long crisp shadows is not there.
   - B01.2_a is cold, flat grey-blue with no sun at all.
   - In B01.2_b and B02.1, the shadows across the apron are smeared blurs. This matches the memory note about a huge far mesh softening the sun's shadow map.
   - The cutaways have no window sun patches, and seats cast no readable shadows.
   - Fix: low warm key, weak fill, a tight shadow frustum (exclude the far ground and sky meshes from shadow bounds), and sun pools through the window holes on seats and aisle.
7. **Flat, stamped surfaces.**
   - Every seat is one identical untextured navy shape; the carpet is plain; the fuselage is plain white with no panel lines; the concrete is a flat tint.
   - The bags are rounded pill blobs with a strap (B05.2_a, B03.1_b, B04.1_a), the primitive stand-in look of newtonmoon_t0.0.
   - Fix: fabric texture and normal map on the seats, small per-seat variation (wear, headrest cover crease), a patterned aisle carpet, fuselage panel seams and rivets, textured concrete. Replace the bags with real CC0 hard-shell cases (ribbed shell, corner guards, wheel housings). Ask before downloading.
8. **Faceted low-poly people too close to the lens**, breaking the plan's own 1.6 m minimum.
   - B06.2_a: the head and ponytail fill a third of the frame. B03.3_b: a head at the bottom edge. B03.3_a: a huge bag and arm at the bottom right. B05.2_a: the bottom figures and the silver bag.
   - Fix: pull the cameras back, or frame past shoulders that are out of focus or at least 1.6 m away.
9. **B06.1_b / hero_s06 / B06.1_a: the queue logic reads wrong.**
   - Suitcases stand in their own rope lane, apart from their owners on the other side of the rope.
   - A woman walks toward the camera against the line, inside that bag lane.
   - Fix: each bag stands beside its owner on the same side of the rope. If the beat means "people don't line up in order", show shirts out of order in the line, not unattended bags.
10. **Long captions shrink far below the standard size** (safe_heroes: hero_s03, hero_s05, hero_s06, B01.2_a, B03.2_a, B03.2_b, B04.1_b, B05.2_a, B05.3_b, B06.1_a, B06.1_b, B06.2_a). They are unreadable at phone size.
    - Fix: break into two boxed lines at the standard glass-pop size (one clause per line) instead of scaling down.
11. **Stray clipped object in the top-right corner**: a navy block in B03.3_a/b and B05.3_a/b. Fix: remove it or frame it in fully.
12. **B01.2_a reveal shot has no clear subject**: a plain lid, a few tiny people, a grey sky.
    - Fix: frame the crown lifting against the sunset with the second cabin and the gate sign coming into view, so the frame shows "two cabins, a race".

## Taste points

1. **People style** (faceted Quaternius low-poly). It works with "miniature-model world", but it is the least finished-looking element next to the pass frames.
   - (a) Keep as is: no effort; the look stays toy-like.
   - (b) Smooth normals and soft skin/cloth shading on the same meshes: low-medium effort; reads less like a game prototype.
   - (c) Swap to more detailed CC0 rigged characters: high effort plus a download (ask first); closest to the bar.
2. **Both clocks read 4:44 in hero_s02 / B02.1_b.** The colour difference (amber running vs pale stopped) is subtle at phone size, so viewers may think it's a tie.
   - (a) Keep as is.
   - (b) Hold the hero a second later so BTF shows 4:5x while RANDOM stays 4:44: low effort.
   - (c) Make the stopped clock clearly change state (green, or blinking then steady): low effort.
3. **Race view composition.** The two cabins each take half the width, the people are about 40 px, and the top third is spare.
   - (a) Keep as is.
   - (b) Tighter, lower camera so the cabins fill about 90 % of the width with the sky above: medium effort.
   - (c) Alternate close chase views between cabins inside the race: medium-high effort, more camera variety.
4. **B05.3 BOARDING TIME board** is dead front-on, so it reads somewhat like a graphic.
   - (a) Keep as is: very readable.
   - (b) 3/4 angle with its shadow on the apron and the three cabins behind: medium effort.
   - (c) Keep front-on but put people finishing in the background: low-medium effort.

## Accepted by the user / earlier bugs

- `accepted.md` does not exist; nothing waived.
- First Gate C review for this video; no earlier bugs to track.

## Single weakest thing

The environment. Outside the cabin interior, most frames sit in a flat void or in front of a grey box, with no sky, hangar or textured apron. Next to the bar's cloud seas, desks and lakes, it reads as a prototype.
