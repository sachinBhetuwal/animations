# Review C7 · braess-paradox · Gate C step 2, hook motion preview after the user's changes

VERDICT: FAIL. The user's three changes all landed cleanly: generated cars, no manholes, one
crane from the high view to the "?". The barrier slam and the emptying street play as real
events. But "and traffic got better" is still carried by thin green lines at the frame edges,
not by cars (C6 bug 1, still open). The new close-up car has a roof slab that visibly overhangs
its cabin.

Sources: `board/motion_strip_1.png` (13 frames, 0.5 s apart), plus frames I pulled from
`build/motion_preview_captioned.mp4` (6.93 s, 1080×1920): single frames at 0.0–6.8 s, 10 fps
at 1.0–1.7 s (barrier landing), 5 fps at 1.4–3.2 s (departure) and 3.3–4.9 s ("better"), and
native-resolution crops of the near cars. Stills: hero_s01, key_B02.3_b, key_B03.2_a,
key_B03.4_b, key_B04.5_a, key_B04.6_a.

## Yardstick (pass vs fail traits)

1. **Frame 0 is a poster.** The payoff object is big, lit and already moving (perlin_t000,
   survivorship_t002). The newton-moon and ocean-waves openings are not.
2. **A new physical event every 0.5–1.5 s, done by solid props.** Plates clamp on and fly off,
   Greenlands tile into Africa, a map wraps around a globe. In the fail strips the same picture
   wobbles for 4 s.
3. **The verb is done by the object itself, not by a thin line or glow over the scene.** Pass:
   honestmap_t010 and t060 strips. Fail: oceanwaves_t052, newtonmoon_t4.9.
4. **Finished models with real parts at the size they are seen.** Riveted bomber, planked canoe,
   voxel terrain. No primitive stand-ins near the lens (newtonmoon_t0.0).
5. **A low key light with contact shadows**, and depth from haze and far layers.
6. **Words carried by the world** (map lettering, sky lettering, signs), never boxed text.
7. **Phone framing.** The hero fills the stage, nothing is cut at the edges, and the key object
   sits above the caption band.

## Scores

Strip panels P1–P13 = 0.0, 0.5 … 6.0 s. Scores take `accepted.md` into account: toy-like
close-up cars, beige skyline boxes and the model-town look are not counted against Models or
Surfaces.

| Frame / panels | Models | Surfaces | Light/depth | Env. | Expl. objects | Motion | Phone comp. | Closest pass / fail |
|---|---|---|---|---|---|---|---|---|
| P1–P2 (0.0–0.5 s), packed street | 4 | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t000 (poster frame 0) / none |
| P3–P7 (1.0–3.0 s), barriers slam, street empties | 4 | 4 | 4 | 4 | 4 | 4 | 4 | survivorship_t004 strip (a prop strikes in one beat) / none |
| P8–P10 (3.5–4.5 s), "and traffic got better" | 4 | 4 | 4 | 4 | **3** | 4 | **3** | perlin_t100 (world depth) / oceanwaves_t052 strip (the idea as a thin glow) |
| P11–P13 (5.0–6.0 s), crane to the painted "?" | 4 | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t105 (lettering as part of the world) / none |
| hero_s01 | 4 | 4 | 4 | 4 | 4 | — | 4 | perlin_t000 / none |
| key_B02.3_b, queue on the bridge | 4 | 4 | 4 | 4 | 4 | — | 4 | airlift_lake (hero close, world behind) / none |
| key_B03.2_a, behind your car on the bridge | **3** | 4 | 4 | 4 | 4 | — | 4 | airlift_lake / newtonmoon_t0.0 (simple geometry near the lens) |
| key_B03.4_b, the stream follows | 4 | 4 | 4 | 4 | 4 | — | 4 | perlin_t100 / none |
| key_B04.5_a, your car in the red queue | **3** | 4 | 4 | 4 | 4 | — | 4 | airlift_lake / newtonmoon_t0.0 (simple geometry near the lens) |
| key_B04.6_a, your car on the long road | 4 | 4 | 4 | 4 | 4 | — | 4 | honestmap_t015 (one solid hero in a designed setting) / none |

Lettering: the W 42 St street sign and the road-paint "?" are in-world carriers, so no cap
applies. PASS needs every applicable score at 4 or more, so this is a FAIL.

**The three changes the user asked for:**
- **Cars.** At hook distance the generated cars read at once: cabs with roof signs, tail lights
  and plates, purple and white sedans, box trucks. They fit the city better than the Kenney
  set. In motion they creep, stop behind the barriers and leave without overlapping.
- **Manholes.** Gone. The lanes are clean asphalt in every frame, including the "?" close-up.
- **Camera.** It rises from street level to the drone view (3.4–4.6 s), then moves straight down
  to the "?" in one continuous crane (4.6–5.5 s). There is no dip to the barriers; the barrier
  row only passes through the bottom of the frame on the way down.

## Bugs (worst first)

1. **"Better" is still not done by the cars (3.9–4.7 s; C6 bug 1, still open).** On "got
   better", the two parallel avenues are in frame only at the edges (about 0–18 % and 80–100 %
   of the width), half under the rooftop rows. Their cars are spaced out now, but no
   crawl-to-free-flow change happens on screen. The green edge lines are the only thing that
   changes on the word. The biggest car mass in frame is the stopped queue in front of the
   barriers (bottom third). It falls short of the honestmap_t010 strip, where countable objects
   act out the claim, and it repeats oceanwaves_t052's pattern of a glowing line in place of an
   event. The green lines may stay thin (abstract-lines rule), but they must not be the event.
   **Fix** (any one is enough):
   - Start the parallel avenues as a visible crawl at about 3.4 s, bumper to bumper. On
     "better" (3.87 s), open the gaps and stream the cars past at 3–4× speed, so the change
     itself happens on the word.
   - Yaw or crane during the rise so one parallel avenue sits 20–40 % in from an edge, clear
     of the rooftops, for at least 0.6 s.
2. **Close-up car: the roof slab overhangs the cabin (key_B03.2_a, key_B04.5_a; your white
   car).** Seen from behind and above, where the car fills half the frame, the roof is a flat
   plate wider than the glasshouse. Its pale underside shows as two triangular flaps at the rear
   pillars, like a visor over the rear window. The mirrors are bare grey cubes. This is a
   construction flaw, not the accepted toy look: the bodies, wheels and lights are otherwise
   clean. It falls short of airlift_lake, whose near-lens hero is built of fitted parts.
   **Fix:** inset the roof to the cabin's top edge, or bevel it down into the pillars, so no
   underside shows. Give the mirrors a small wedge head on a stalk. Effort: small, in cars.py.
   It fixes every shot of your car.
3. **The barrier "dust puff" reads as flat grey discs (1.05–1.45 s).** When the boards land,
   pale translucent ellipses spread flat on the asphalt at each foot, then fade. At phone size
   they look like plates or shadows, not dust.
   **Fix:** use a few soft dust sprites that rise and drift about 0.3 m and fade in 0.3 s, or
   drop the puff. The slam and bounce already sell the impact.

## Taste points (worst first)

1. **The taxi's side stripe is a column of black dots (hero_s01 and the near cabs, 0–3.4 s).**
   On the near left cab the checker band reads as a row of holes.
   - Keep as is. Effort: none.
   - Make it a real two-row checker band of small squares along the door line. Effort: small.
   - Drop the stripe. The roof sign and the yellow already say taxi. Effort: trivial.
2. **The jam leaves as one rigid block (1.5–3.0 s).** The freed cars stay bumper to bumper while
   the whole pack slides away, like a conveyor.
   - Keep as is: at phone size the event is "the street empties", and that reads. Effort: none.
   - Stagger the starts front to back, so gaps open from the far end first. Effort: small.
3. **The final hold on the "?" (about 5.5–6.9 s).** A plain asphalt close-up with a slow drift.
   The planned lamp flash and side-street flow aren't in view. In the edit, B01.3 follows
   about 0.5 s after the paint finishes, so it is not a frozen stretch.
   - Keep as is (this framing is the user's request). Effort: none.
   - Let a cab or two cross the junction at the top of the frame during the hold. Effort: small.

## Accepted by the user (seen, not counted)

- Toy-like cars in tight close-ups (the toy look itself; bug 2 is a construction flaw on top of
  it). Beige skyline boxes at the vanishing point (hero_s01, P1–P7). The model-town look, the
  in-scene signs, a camera per still and the barrier size. All no worse than described.
- The user's three changes (generated cars, no manholes, a straight crane to the "?") are not
  re-opened.

**Earlier bugs:** C6 bug 1 ("better" not done by cars) is **still open** (bug 1 above), though
the avenues are now thinned. C4 bug B (B04.6_a car under the caption) is **fixed**: the car sits
at about 48–60 % of the height and only the lower ring reaches the band. C6's minor note on the
W 42 St plate fading mid-frame (about 4.6 s) is unchanged. It still reads as motion blur.

## Single weakest thing

On "and traffic got better", the screen shows an empty street, a stopped queue and two thin
green lines at the edges. Viewers have to take "better" from the lines; they never see the
traffic improve.

## Opening check (advisory)

Cold answers, written before reading anything else (sheet of 0–5.5 s):

1. *Question:* "A jammed 42nd Street in New York gets barricaded and empties, then a giant
   painted '?' asks what happens when you close a busy street."
2. *Subject:* a packed avenue of yellow cabs under a green W 42 St sign. It is big, bright and
   obvious from frame 1.
3. *Nothing new at this size:* 0.0 → 0.5 s (a slight drift, cars creep); 2.5 → 3.5 s (the same
   emptied street behind the barriers); 4.0 → 4.5 s (only thin green lines appear).

Script, first section: "New York once closed 42nd Street, and traffic got better." / "How can
that work?" → **partial**. The closure, the emptying and the puzzle come through. The
surprising part, that traffic got better *around* the closed street, does not. With the sound
off, the "?" reads as "why did closing it empty it?", not as a paradox.
