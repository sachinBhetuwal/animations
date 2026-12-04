# Review C4: moon-leaving hook motion preview, round 2 (fix check only)

Checked against the 8 bugs in `review_c3.md`, using `board/motion_strip_1.png` and `motion_strip_2.png`
plus denser frames pulled from `build/motion_preview_captioned.mp4` and `motion_preview.mp4`
(0.2 s steps for 0–8 s, every frame at 8.6–9.6 s, full-res stills at 13.3 s). Word times come from
`build/beats/MotionPreview.json`.

**VERDICT: FAIL.** The guess (bug 4) and Earth (bug 7) are fixed. The beach-to-space pop, the late
Sun, the static arrow and the glitter path are unchanged.

| # | Bug (c3) | Status | Evidence |
|---|---|---|---|
| 1 | Frozen opening 0–8.9 s | **PARTLY** | New: a slow push-in from 0–2 s (Moon about +5 %), a crest rolling along the horizon at about 1.4 s, a swash sheet up the sand on "always" (2.2–2.8 s), and a forward move over the water at 6.0–7.2 s. Still missing: no foam break at 0.2 s (0–1.2 s is near-identical). The camera holds from 3.2 to 5.4 s, with only the arc on screen. The crane starts at about 5.8 s, not at "But" (4.07 s). |
| 2 | Beach→space pop | **NOT FIXED** | It's the same glitch, now at 8.77–9.1 s. There's a one-frame cut to a low sea close-up and the Moon streaks down in about 6 frames. Then about 4 frames of empty blue and black, and space cuts in with Earth swinging up from the bottom right through the caption band. It lands after 8.9 s, not before. |
| 3 | "The Sun" on an empty frame | **NOT FIXED** | "Sun" is spoken at 8.89–9.49 s. The frames at 8.9–9.1 s are the glitch and black. The flare only enters from the left at about 9.37 s and is full at 9.5 s: about 0.5 s late (it was 0.7 s). The flare itself matches the decided taste point. |
| 4 | The guess has no Moon | **FIXED** | The Moon is pinned top right from 9.1 to 13.6 s, and the 12.0 s flash is gone. Thin gold lines from the Sun, Jupiter, Mars and Earth point at the Moon and stop short. Each line appears on its own word. The end shows the planned layout: Sun glow left, planets at the top, Earth at the bottom, Moon top right. |
| 5 | Jupiter unreadable, half off-frame | **PARTLY** | It's whole now, top left, well left of x 900, with orange swirls and a red spot. But it's about 26 % of the width (target ≥ 30 %). The bands are marbled swirls rather than clear belts and zones, so it reads as "a gas giant" more than Jupiter. |
| 6 | Mint "pushing" arrow does nothing | **NOT FIXED** | The arrow fades in full-length at 7.8–7.9 s and then sits still until the cut at 8.77 s. Frame by frame, the Moon doesn't move along with it (its x stays the same within 1 px). |
| 7 | Earth small and low | **FIXED** | At 13.3 s Earth is about 61 % of the width (662 px), centred at about 50 % of the height, with its lower limb at y≈1289 (above 1300). The only pass through the caption band is the 0.2 s swing-in at 9.1 s, which belongs to bug 2. |
| 8 | Glitter path doesn't follow the drift | **NOT FIXED** | It goes the wrong way. While the Moon shrinks (5.4–6.4 s), the horizon halo dims a little, but the glitter path grows into a wider, brighter sparkle field (6.0–7.0 s) as the camera moves over the water. |

Decided taste points as built: Moon size kept as in the stills ✓. The cyan arc draws on "distance"
(3.0 s) and fades during the drift (5.6–6.4 s) ✓. The Sun is a flare entering from the left edge ✓
(but late, bug 3).

Still to fix, worst first: 2 (one continuous 1–1.5 s tilt-up with the Moon pinned and the sky
dissolving to stars, done by 8.85 s), 3 (flare on screen by 8.9 s), 6 (the arrow grows from the
left and nudges while the Moon creeps along the arc), 8 (shrink and dim the glitter path as the
Moon recedes, and keep it from growing during the move over the water), 1 (foam break at 0.2 s;
start the move at "But" so 3.2–5.4 s isn't a hold), 5 (Jupiter ≥ 30 % width with clear belt/zone
banding).
