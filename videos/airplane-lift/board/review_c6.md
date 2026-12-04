# Gate C review 6: airplane-lift hook motion preview, new order (B01.1 + B02.1)

VERDICT: PASS. Every score is 4 or higher. The smoke now runs smooth with no wavy or curly
strands anywhere, including the wake. The hook has a new event every 0.4–1.2 s. One small bug is
left for Build: the shattered red dashes fall through the solid wing at 4.2–4.6 s.

Frames judged: `board/motion_strip_1.png` (24 frames, 0.5 s apart, 0–11.5 s, 3 rows of 8). I
studied them at full size from its source, `build/motion_preview_captioned.mp4` (1080×1920,
11.93 s): full frames at 0.0, 1.0, 3.0, 3.6, 6.0 and 9.5 s, 10 fps around the snap (2.8–4.2 s),
the shatter (4.2–4.8 s) and the swing (4.0–6.0 s), 5 fps through the lull (5.6–7.4 s), and crops
of the trailing edge.

## Yardstick (in the pass frames, missing from the fail frames)

1. One solid, lit hero fills the stage and reads at phone size: the voxel mountain, the globe,
   the bomber, the canoe.
2. Real modelled, detailed props with surface detail (rivets, seams, wood grain, textures), never
   primitive stand-ins (newtonmoon's sphere canopy and box house fail here).
3. Light separates the hero from a designed, topic-fitting world with near and far planes.
4. The prop or the medium does the verb (plates clamp and fly off, the sheet wraps, columns rise).
   Abstract marks stay thin and only support it.
5. Air reads as soft, smooth, fibrous flow (airlift_air_cubes). It is never curly or wavy
   (airlift_wavy_air) and never ruled streamlines.
6. The picture itself changes every 0.5–1.5 s (survivorship and honestmap strips). The
   ocean-waves strips fail this, with 4 s of the same picture.
7. Lettering sits in the scene with no boxes. Nothing important goes under the caption band or
   the button rail.

## Scores

| Frames | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| B01.1 hook, 3/4 view, 0–4.2 s | 4 | 4 | 4 | 4 | 4 | 5 | 4 | survivorship_t008 (claim struck down in a lit scene) · honestmap_t050 | airlift_wavy_air (same room; the strands are now smooth) |
| Swing to side view, 4.2–7.1 s | 4 | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t060.0_strip (camera and subject both change) | oceanwaves_t022 strip (only for 5.9–7.1 s) |
| B02.1 race diagram, 7.1–11.9 s | 4 | 4 | 4 | 4 | 4 | 4 | 5 | honestmap_t010.0_strip (counting/racing with moving objects) · perlin_t140 | newtonmoon_t4.9 (thin marks over a scene), avoided here: the scene is rich and the marks are the stated claim |

Notes:
- **Motion.** Events at 0.4 (arc draws), 1.1 (gold dot runs), 2.6 (path turns red), 3.0 (snap),
  3.4 (X slams in), 4.0 (shatter), 4.3–5.9 (camera swings to side view), 6.2 (smoke dims), 7.1
  (dots at the nose), 7.7 (dots part), 7.7–10.9 (dots race with their routes drawing), 9.7
  (finish line drops), 11.0 (arrival glow). The longest stretch with no new event on the hero is
  5.9–7.1 s, where only the smoke dims. At about 1.2 s it is inside the bar (see Taste 1).
- **Explanatory.** The hook attacks a claim, and the plan's motif makes the claim a dashed
  diagram. Under the user's abstract-lines rule the path, dots, X and finish line rightly stay
  thin. The real air is the medium in every frame and moves with the flow solution.
- **Smoke.** Strands are long and smooth and bend with the upwash and the wing. There is no
  noise, no rippled strand, and no sine squiggle in the wake (trailing-edge crops at 1.0 and
  9.5 s).

## Bugs (worst first)

1. **The shattered red dashes fall through the solid wing (4.2–4.6 s).** The front half of the
   broken path is blown to bits that cross the leading edge, the top skin and the cut profile
   face. At 4.3–4.5 s some sit over the red chord stripe, and one lands on the trailing edge
   (about x 600–960, y 600–850 in the 1080×1920 frame). They read as 2D marks drawn over the
   wing rather than bits in the air in front of it, and red-on-red they get lost in the paint.
   This is the same failure as review_c3 bug 3 (the dropped half lost in the wing paint). The
   plan also says the pieces stay off the skin.
   **Fix:** send every shard up and downstream in clear air, as the rear half's already do. Start
   the front shards with a velocity of about +z 1.0 and +x 2.0 u/s, or clip any shard whose path
   meets the wing's screen silhouette, and fade them out before 4.6 s.

## Taste points (worst first)

1. **The 5.9–7.1 s stretch is the quietest in the clip.** After the swing lands, the side view
   holds while the smoke dims. The planned 2° orbit does not show, and the brown banded turntable
   becomes the brightest shape as the smoke dims.
   - **Keep as is:** it is inside the 1.5 s bar, and the dim is a cue ("story"). No effort.
   - **Bring the dots in earlier:** fade the two dots onto the nose on "race story" (about 6.4 s)
     and let them sit and pulse until "splits". Trivial effort; something is on the hero the whole
     time.
   - **Make the dim a visible event:** the smoke draws back from the wing in a wave running from
     nose to tail, instead of a global fade. Small effort.
2. **Smoke density in the side view before the dim (5.5–6.2 s).** The sheet is bright and close
   to opaque across about 80 % of the frame. The coarse bright and dark bands read more like a
   brushed long exposure than "cloud, but not thick". After the dim (from 6.3 s) it sits right.
   - **Keep as is:** brief, and the user approved this density in the stills. No effort.
   - **Start B02.1 already at the dimmed level,** or start the dim during the swing. Trivial.
   - **Thin the sheet everywhere by about 25 % and open more dark gaps** between strand groups.
     Small effort; it moves closer to pass/airlift_air_cubes, but affects every tunnel shot.
3. **The steel wall ribs draw crisp on top of the smoke.** The smoke sheet is between the camera
   and the far wall, so the ribs should be veiled. Instead they cross it sharp, with their rivets
   showing (for example x 400 and x 860, y 1230–1600 at 6.0 and 9.5 s), while the turntable on
   the same wall is veiled. It flattens the depth a little, but it can also read as window
   mullions. It is in every approved still and no earlier review raised it.
   - **Keep as is:** reads as a viewing-window frame. No effort.
   - **Veil the ribs** by the local smoke density, like the turntable (about 50 % where the smoke
     is dense). Small effort, consistent depth.
4. **The snap on "completely wrong" is still a small event** (review_c5 taste 1, not decided). At
   3.0–3.3 s the gap opens and the halves barely move. The X does the work.
   - **Keep as is.**
   - **Bigger break:** the halves spin apart with a visible flash and a 2–3 frame shake. Small
     effort.
5. **The longer path still ends over mid-wing** (review_c5 taste 2, not decided). At 1.0 s the arc
   ends at about x 705, y 780, above the skin at about 75 % chord, not past the trailing edge.
   - **Keep as is.**
   - **End the arc in clear air just behind the trailing edge.** Small effort.

## Accepted by the user (seen, not counted)

- The turntable reading as see-through under the smoke, and the faint wing shadow there.
- The warm matte wing skin, with the turntable at a similar value.
- The white outline round the wing's cut face.
- The red chord stripe, although red also marks "wrong".
- The present weight of the arrows, marks and lettering.

## Earlier bugs

- review_c5 bug 1 (wavy sine squiggle in the wake): **fixed.** The trailing-edge strands are as
  smooth as their neighbours.
- review_c5 bugs 2 and 3 (ruled vapour lines on the dart and jet; the tunnel-to-sky whip): not in
  this preview. B01.2 now comes later, so these are **still to check** when B01.2 is built.
- review_c3 bug 3 (red pieces lost in the wing paint): **back in a new form** at the shatter (bug
  1).
- User note at stills approval ("air less curly, fluid-simulation look"): **met** in every tunnel
  frame of this clip.

## Single weakest thing

The red shards that slide across the solid wing at 4.2–4.6 s. They are the one moment where a
mark visibly ignores the 3D world it is in.
