# Gate C review 5: airplane-lift hook motion preview (B01.1–B01.2)

VERDICT: FAIL. The look holds up in motion and the pacing reaches the bar. But two airflows
still break the user's flow rule. A wavy, hair-like wake squiggle trails off the hook wing, and the
paper dart and jet trail bundles of crisp, ruled white lines. The tunnel-to-sky "whip" is also a
slow slide plus a hard cut.

Frames judged: `board/motion_strip_1.png` (20 frames, 0.5 s apart, 0–9.5 s). Studied at full size
from `build/motion_preview_captioned.mp4` (the source of the strip): every 0.25 s, plus 10–30 fps
around the snap (2.8–4.4 s) and the cut (4.1–4.3 s).

## Yardstick (in the pass frames, missing from the fail frames)

1. One solid, lit hero fills the stage and reads at phone size: the voxel mountain, the globe, the
   bomber, the canoe.
2. Real modelled, textured props, never primitive stand-ins (newtonmoon's sphere canopy and box
   house fail here).
3. Light separates the hero from its ground. The world is designed for the topic, with near and far
   planes: a desk, a cloud sea, a lake with mountains.
4. The prop or the medium does the verb. Plates clamp on and fly off, the sheet wraps, columns
   rise. Abstract marks stay thin and support the idea.
5. Air and water read as soft, smooth, fibrous flow (airlift_air_cubes). Never curly or wavy
   (airlift_wavy_air), never ruled streamlines.
6. Something new every 0.5–1.5 s, and the picture itself changes: survivorship strip, honestmap
   strips. The ocean-waves strips fail this, with 4 s of the same picture.
7. Lettering sits in the scene with no boxes. Nothing important goes under the caption band or the
   button rail.

## Scores

| Frames | Models | Surfaces | Light/depth | Environment | Explanatory | Motion | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|---|
| B01.1 tunnel, 0–4.2 s | 4 | 4 | 4 | 4 | **3** | 4 | 4 | honestmap_t050 (lit prop in a designed room) | airlift_wavy_air (the wake squiggle) |
| B01.2 dart, 4.3–7.7 s | 4 | 4 | 4 | 5 | **3** | 4 | 4 | survivorship_t002 (aircraft over a cloud sea) | none in the library; the decisions.md rejection of drawn streamlines |
| B01.2 jet, 7.8–10.1 s | 4 | 4 | 4 | 5 | **3** | 4 | 4 | survivorship_t002 | same |

Notes on the scores:
- **Motion (4).** New events at 0.4 (path draws), 1.1 (dot runs), 2.6 (red), 3.0 (snap), 3.4 (X),
  3.9 (shatter), 4.3 (sky), 4.6 (dart in), 6.4 (climb), 7.1 (bank), 7.6 (exit), 7.9 (jet in),
  8.4–8.9 (roll). The longest same-picture stretches are 5.1–6.1 s (the dart only bobs) and
  8.9–10.1 s (the jet holds inverted). Both are about 1–1.2 s, which is inside the bar. The clouds
  do scroll (measured frame difference about 20 over 2.5 s).
- **Explanatory (3).** In the tunnel the smoke is now smooth, which fixes the stills note. The wake
  behind the trailing edge is the exception (bug 1). In the sky the flow is shown only as ruled
  line bundles (bug 2).

## Bugs (worst first)

1. **The wake behind the hook wing is a regular sine squiggle, the "wavy hair" the user rejected.**
   A dark strand leaves the trailing edge and wiggles in an even wave of about 4–5 periods. It is
   at about x 950–1080, y 470–520 in the 1080×1920 frames from 0 s. It grows as the camera
   slides left (4.0–4.2 s, x 600–1000, y 640–700), where it reads clearly at phone size. It falls
   short of the smooth strands in the rest of the same frame and matches fail/airlift_wavy_air.
   The memory rule allows turbulence in thin wakes, but this one is drawn as an even sine on a
   single strand, not as vortices.
   **Fix:** remove the vortex street in the hook. Or make it a few soft, shed, fading curls that
   travel downstream and spread out: no single wavy strand and no fixed wavelength. Let the
   wake strands stay as smooth and pale as their neighbours.

2. **The vapour on the dart and the jet is drawn as bundles of crisp, parallel, ruled white
   lines.** This breaks the decision "REJECTED drawn smoke lines / streamlines … applies to every
   flow in this video" and the fibrous-flow rule.
   - Dart: 4–6 hard lines off the trailing edge at 5.1–7.4 s.
   - Dart exit: at 7.6 s a long bundle sweeps diagonally from the departing dart down to the cloud
     deck, about 400×300 px. This is the most "drawn line" moment in the clip.
   - Jet: two straight, evenly spaced 5-line bundles run from the tip tanks to the top-right
     corner at 8.4–10.1 s. At 10.1 s they hang alone in the sky after the jet has gone.

   Compare pass/airlift_air_cubes: soft, translucent, fibrous wisps with gaps that fade within a
   short distance.
   **Fix:** draw the vapour with the same fiber look as the tunnel and B03.6.
   - Fewer and fainter fibres, uneven spacing, soft alpha.
   - Fade them out within about one body length.
   - On the jet, let the tip vortices spiral slightly and spread; they should not be straight
     ruled lines.
   - For the dart, cut the vapour to a faint wisp or drop it: a paper dart makes no visible trail.
   - Never let a trail outlive its aircraft as a free-floating bundle.

   Note: key_B01.2_a/b already had these bundles when the user approved the stills. The user
   asked for "less curly" air and did not accept them in accepted.md, so they count as a bug here.
   The user may waive it.

3. **The tunnel-to-sky "whip" is a slow slide followed by a hard cut.** The plan says "whip along
   +x into the sky". From 3.95 to 4.23 s the tunnel pans about 300 px with no motion blur. A
   vertical glass rod and a dark gradient (the edge of the set) slide in at the right (x 1400–1800
   of the 30-fps tile, about x 900–1080 in frame). Then the sky appears in one frame, sharp and
   still. It reads as a pop and shows the edge of the set.
   **Fix:** make it a real whip.
   - Accelerate the pan to about 1 frame width in 0.15–0.2 s.
   - Add directional blur on both sides of the cut, and match the cut on the blur peak.
   - Start the sky already moving (clouds and sky rushing in +x), then ease out.
   - Keep the tunnel's set edge out of frame.

## Taste points (worst first)

1. **The snap on "completely wrong" is a small event.** At 3.0 s the red path opens a gap. The
   front half barely moves and the rear half lifts about 20–40 px. The X does almost all the work.
   The planned key-light flash is not visible at 10 fps. Compare survivorship_t008, where the
   plate is struck off in sparks.
   - **Keep as is:** it reads, and the X lands on the word. No effort.
   - **Bigger break:** the halves spin and fly apart (the rear half carried downstream on the
     smoke), with a visible flash and a 2–3 frame shake. Small effort, a clearly stronger hook
     climax.
   - **Break plus a physical tell:** at the snap, a short gold/cyan smoke pulse on top and bottom
     shows the top parcel arriving early (the payoff of B02, teased). Medium effort. It risks
     taking from B02.4.
2. **The longer path seems to land on the wing skin.** At 1.1–2.2 s the gold dot runs to the
   arc's end at about 70 % chord. It sits on the top surface in the 3/4 view (crop at 2.1 s,
   about x 700, y 840), not at the trailing edge. "Nose to tail" reads as "nose to mid-wing".
   - **Keep as is:** in 3D it is above the trailing edge, and the user approved key_B01.1_a.
   - **End the arc in clear air just behind the trailing edge** (the dot finishes past the tail).
     Small effort, a truer picture of the "longer path" claim.
3. **The dart cruise at 5.1–6.1 s is the quietest second.** It is inside the bar.
   - **Keep.**
   - Start the bank or nose-up about 0.4 s earlier, on "flat". Trivial effort.

## Accepted by the user (seen, not counted)

- The procedural aerobatic jet (key_B01.2_b): seen as finished and lit.
- The see-through turntable under the smoke and the faint wing shadow.
- The red chord stripe, although red also marks "wrong" (the path and X are red here too).
- The white outline round the wing's cut face and the warm matte skin with the turntable at a
  similar value.
- The weight of the marks and lettering.

## Earlier bugs

- review_c4 bug 1 (wing shadow under smoke): now covered by acceptance ("faint wing shadow
  there"). Not counted.
- review_c4 taste 4 (hard corner at the start of the path): in motion, the arc starts cleanly
  (0.6–0.9 s).
- review_c3 bug 3 (dropped half lost in the wing paint): fixed. The red halves float clear of the
  skin at 3.0–3.9 s.
- User note at stills approval ("make the air less curly"): fixed in the main tunnel smoke, which
  now runs in smooth, fine strands. **Still open in the wake** (bug 1).

## Single weakest thing

The ruled white line bundles off the dart and the jet, worst at the dart's exit at 7.6 s, where a
long bundle sweeps down to the cloud deck. They are the one element in the clip that looks drawn
over the scene instead of belonging to it.
