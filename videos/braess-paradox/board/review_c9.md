# Review C9 · braess-paradox · Gate C, time-sign stills for draft 4 (board/signs_v4, 9 frames)

VERDICT: FAIL. The sign system works: painted road times, dot-matrix bridge boards and the
TRIP MINUTES board make every number an object, and each sum is easy to follow by colour. Two
frames break it, though. In 6_race40_45 the road car in the race sits under the captions and the
button rail, and the shortcut's "0 MIN" has vanished. In 9_back65 the closed shortcut cannot be
read at phone size. The close-up's red jam tint is also a flat sheet, wider than the bridge.

Step 0 (cold viewer check) not run: stills only, no opening video. `library/bar/motion.md` and
`board/references/` do not exist.

## Yardstick (pass vs fail traits)

1. One hero, big, solid and lit, fills the stage (perlin_t000, survivorship_t002). Fail: a few-pixel hero (newtonmoon_t0.0).
2. Real surfaces: wood grain, voxel texture, riveted metal, rippled water. Fail: smooth spheres, a flat disc of ground.
3. A low key light with crisp shadows where things touch, and near/far depth.
4. A designed environment that fits the topic (desk, cloud sea, lake with mountains), never empty.
5. The idea is carried by props that do the verb: plates clamp on, Greenlands tile into Africa, a map wraps round a globe. Abstract marks stay thin. Fail: a thin line and dot over a scene (newtonmoon_t4.9, oceanwaves strips).
6. Words and numbers set in the world's own style with no boxes (honestmap "3× wider", "WRONG" in the sky). For this video, the user's rule is a physical carrier: signs, boards, road paint.
7. Phone reading: the hero and its number sit above the caption band (about 70–78 % height) and clear of the right-hand rail.

## Scores (1–5; motion n/a for stills)

| Frame | Models | Surfaces | Light | Env | Explan. | Phone | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| 1_road45 | 4 | 4 | 5 | 4 | 5 | 4 | airlift_lake (a close, lit hero in a designed world), perlin_t100 | none |
| 2_bridge40 | 4 | **3** | 4 | 4 | 5 | 4 | survivorship_t005 (load shown with objects); honestmap_t010 (counted with icons) | none; the red jam sheet is flat colour |
| 3_sum_building | 4 | 4 | 4 | 5 | 4 | 4 | honestmap_t085 (lettered values on the props); perlin_t130 | none |
| 4_sum65 | 4 | 4 | 4 | 5 | 5 | 4 | honestmap_t085, honestmap_t065 | none |
| 5_shortcut0 | 4 | 4 | 4 | 4 | 4 | 4 | airlift_lake | none |
| 6_race40_45 | 4 | 4 | 4 | 4 | **3** | **2** | honestmap_t080 (a comparison) | newtonmoon_t4.9 leaning: the race relies on two thin rings, one under the captions |
| 7_sum80 | 4 | 4 | 4 | 5 | 5 | 4 | honestmap_t085, survivorship_t008 | none |
| 8_sum85 | 4 | 4 | 4 | 5 | 5 | 4 | honestmap_t085 | none |
| 9_back65 | 4 | 4 | 4 | 5 | **3** | 4 | honestmap_t085 | none; the closure is a speck |

Lettering: every number has a carrier in the model (road paint, boards on posts), so there is no
cap. Phone check at 360 px wide: 45 MIN, 0 MIN, the trip board and the 20/40 bridge boards all
read. The six car icons under each bridge board read only as a lit row and a dim row.

## Bugs (worst first)

1. **6_race40_45: the race's road car is under the captions and the button rail.** The purple
   car in its blue ring is at about x 78–97 %, y 68–78 %. That is where the glass caption box
   sits (caption tests put it at about 72–75 % height) and inside the right-hand rail. So the
   "45" side of the 40-vs-45 race is hidden at the moment it matters. Falls short of
   honestmap_t080, where both measured things sit in clear frame.
   **Fix:** aim the camera so both rings sit inside x 10–80 %, above 65 % height: lift the
   framing about 15 % or move the road car earlier on its loop. Keep true sizes (move the
   camera, do not rescale).
2. **6_race40_45: the shortcut's "0 MIN" paint is gone.** The teal deck shows only a centre
   dash (crop at x 230–500, y 1130–1360). The same paint is on the deck in 5 (B03.1), 7 and 8.
   A painted number that disappears and comes back reads as a continuity error. It is also the
   frame that asks "which way would you go?", where the 0 helps the viewer.
   **Fix:** keep the 0 MIN paint on the shortcut in every frame from B03.1 until the closure.
3. **9_back65: "close the shortcut" cannot be read in the summary frame.** The barrier set is
   about 120 px long at 1080 wide, so about 40 px on a phone: a small striped speck. Meanwhile
   the teal edge strips and the deck still look like an open road. review_c1 flagged the same
   problem (closure barriers too small and dark), so it has come back.
   **Fix:** use in-world means only. Make the barriers the size of the frame-0 street barriers,
   spanning the whole deck. Switch off the shortcut's teal strips and its 0 MIN paint (or cross
   the paint out with barrier tape) once it closes. Or land B05.1's first clause on a push-in to
   the closure, then pull back to this view for "back to 65".
4. **2_bridge40: the jam tint is a flat red sheet, wider than the deck.** In the close-up the red
   is an untextured plane that sticks out past the railings over the water, most visibly at the
   near end (x 430–720, y 1300–1400). It looks like a red tray under the bridge, not a jammed
   road. In the wide views (7, 8) the same tint reads well as red edges.
   **Fix:** keep the tint inside the deck's outline. Tint the asphalt and kerbs, or light the
   railings red, and keep the asphalt texture, so close-ups match the surface quality of
   airlift_lake. Leave the wide-view look as it is.

## Taste points (worst first)

1. **The colour of the same number changes between frames.** A packed bridge's 40 is red in 2,
   7 and 8 but orange in 6, though 6 also shows a full bridge with all six icons lit. The 20 is
   orange in 3 and 4 but green in 9, for the same 20 + 45 = 65 state.
   - (a) Keep as is: orange means normal, red means jammed (from B04.3), green means cleared
     again. No effort. Viewers may read 6's orange 40 as "not crowded".
   - (b) One colour per state: any 40 with all cars is red from its first showing, and the 20
     stays orange in 9, with only the 65 turning green. Low effort. Reads as one strict system.
2. **The slashed zero on the dot-matrix boards ("2Ø", "4Ø", "8Ø").**
   - (a) Keep. It looks like a real LED board and reads at phone size. No effort.
   - (b) Use a plain oval 0 in the dot font. Low effort. Friendlier for a general audience, and
     it matches the painted 0 on the shortcut.
3. **40 + 40 = 80 leaves out the shortcut.** The VO says "two bridges, 40 minutes each", and the
   0 MIN is painted on the road between them.
   - (a) Keep. It matches the words. No effort.
   - (b) Show 40 + 0 + 40 = 80, with the 0 in shortcut teal. Low effort. Every leg of the trip is
     on the board, but the row gets wider.
4. **The trip board's scale.** In the wide views it stands behind the village, far bigger than any
   house, and its left post is hidden in 4 (in 8 both posts show). It reads well and is grounded.
   - (a) Keep. No effort.
   - (b) Show both posts in every wide view (nudge the board or the camera). Low effort. Removes
     the hint of a board floating over the fields.

## Accepted by the user (seen, not counted)

- Model-town look, in-scene signs, the dot-matrix count and trip boards, toy-like generated cars,
  thin rings for "your car" (accepted.md, "Approve stills"; redrawn town "they look good").
- Low-poly mountains and trees, including the soft low-poly mountain in the near corner of 5.

## Earlier points still open

- build_2 taste 1, **the shortcut reads as a third bridge**, is still with the user. The teal deck
  with 0 MIN painted on it now makes it read even more like a short bridge. Options are as in
  build_2: keep, earth causeway with culverts, or piers.
- build_2 taste 2 (trip board small in wide views): now settled in practice. The board is large in
  3, 4, 7, 8 and 9.

## Single weakest thing

6_race40_45: B03.3's question depends on 40 against 45, and the 45 side, the road car in its
ring, sits under the caption box and the button rail.
