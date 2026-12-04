# Gate C review 4: airplane-lift hero stills + key frames

VERDICT: PASS. Every axis now scores 4 or more. The hook wing reads as solid metal, the soot
streak is gone, and the sky and lake frames are at the survivorship and honest-map level. Three
smaller bugs remain for the author:
- The wing has no shadow or contact once the smoke is on.
- The B04.1_b hump lies on the dart's skin.
- The canoe's "forward" arrow cuts across the paddle shaft.

Frames judged: hero_s01–s04, key_B01.1_a … key_B04.4_b (28 key frames), safe_heroes.png.
These are a/b stills, so Motion is not scored. Four heroes are byte-identical to key frames:
- hero_s01 = key_B01.1_b
- hero_s02 = key_B02.4_b
- hero_s03 = key_B03.4_b
- hero_s04 = key_B04.3_b

key_B04.4_a differs from key_B03.4_b in only 0.6 % of its pixels.

Library: library/bar/pass (19 stills + 5 strips), library/bar/fail (4 stills + 2 strips). There
is no motion.md and no references folder for this video. visual-quality-bar.md was read.

## Yardstick (in the pass frames, missing from the fail frames)

1. **One solid, finished hero that fills the stage and reads at phone size.** The perlin voxel
   block, the honest-map globe and the survivorship bomber are each over 50 % of the width and
   never ghosted.
2. **Real modelled, textured props**, with no primitive stand-ins. newtonmoon fails here: sphere
   canopy, box house, a flat disc for the ground.
3. **Light separates the hero from its ground**: the dusk gradient, the globe's specular on the
   dark desk, the bomber's shading against the cloud sea.
4. **A designed environment for the topic**, with near and far planes: a desk, a cloud sea, a
   moonlit landscape.
5. **The prop or the medium does the verb.** The sheet wraps, plates clamp on, columns rise. Thin
   marks only support. ocean-waves failed when thin lines over a static scene carried the idea.
6. **Lettering is set in the scene, with no boxes**, clear of marks and props.
7. **One focal point per frame, and it is what the narration names.**
8. (Motion) Something new every 0.5–1.5 s. This can't be judged from stills.

## Scores

Column key:
- M = Models
- S = Surfaces
- L = Light and depth
- E = Environment
- X = Explanatory objects
- C = Phone composition

Motion: n/a (stills).

| Frame | M | S | L | E | X | C | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero_s01, key_B01.1_a/b, key_B04.4_b (hook, 3/4) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t050 (lit prop in a designed room, glass beside it) | none |
| key_B01.2_a (paper dart, sky) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B01.2_b (inverted jet, sky) | 4 | 4 | 4 | 5 | n/a | 4 | survivorship_t002 | none |
| key_B02.1_a/b, key_B02.2_a/b (myth diagram, shatter) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t010 strip, survivorship_t008 | none |
| key_B02.3_a (rake, smoke off) | 4 | 4 | 5 | 4 | n/a | 4 | honestmap_t015 | none |
| key_B02.3_b (smoke floods) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t093 strip | none |
| hero_s02, key_B02.4_a/b (puff race) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t080 (measuring on the object) | none |
| key_B03.1_a/b (tilt) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t140 (line on the prop) | none |
| key_B03.2_a/b (dyed river) | 4 | 4 | 4 | 4 | 5 | 4 | honestmap_t060 (the medium does the verb) | none |
| key_B03.3_a/b (canoe) | 5 | 5 | 5 | 5 | 4 | 4 | survivorship_t005 | none |
| hero_s03, key_B03.4_a/b, key_B04.4_a (push down, lift) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t130, honestmap_t060 | none |
| key_B03.5_a/b (pressure) | 4 | 4 | 4 | 4 | 4 | 4 | honestmap_t065 (lettering in the scene) | none |
| key_B03.6_a/b (tons of air) | 4 | 4 | 4 | 5 | 4 | 4 | honestmap_t085 (glass prop), honestmap_t010 strip (counting) | none |
| key_B04.1_a (dart on sting) | 4 | 4 | 4 | 4 | n/a | 4 | perlin_t115 (prop standing in the set) | none |
| key_B04.1_b (hump crossed, lift) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t115 | none |
| key_B04.2_a/b (inverted, nose up) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t130 | none |
| hero_s04, key_B04.3_a/b (inverted lift) | 4 | 4 | 4 | 4 | 4 | 4 | perlin_t130 | none |

Why the tunnel Light score is 4 and not 3:
- Every frame now has a warm pool, a dark wall, ceiling strips and a floor plane.
- The wing's skin is clean of strands in the 3/4 views.
- The missing shadow (bug 1) is real, but the pass library tolerates it: the honestmap_t015 globe
  and the perlin_t000 block also show no cast shadow. So it is a bug to fix, not a score below
  the floor.

## Bugs (worst first)

1. **The wing loses its shadow and contact as soon as the smoke is on.** This is open since
   review_c2, bug 2.
   - Smoke off (key_B02.3_a): the shadow on the turntable reads perfectly. A soft dark wedge falls
     under the wing from x 560 to 1000, y 900 to 1050.
   - Smoke on, one second later (key_B02.3_b): the wedge is gone entirely. The turntable turns
     into a see-through disc with strands running across its face.
   - The same holds in every smoke frame, including the frame-0 hook (hero_s01). The wing root
     meets the disc with no darkening along x 430–930, y 700–830, so the hero looks set in front
     of the disc rather than bolted into it.
   - The pass heroes sit on their ground: the honestmap_t050 cylinder sits on the desk, the
     survivorship plates clamp to the hull.
   - **Fix:**
     - Keep the shadow and a dark contact band along the root on the turntable face, at about
       50 % strength under the smoke, as shots.yaml's environment line already plans.
     - Apply it to the disc and wall only. The strands stay unshadowed, or at most about 20 %, so
       review_c3's soot streak does not come back.

2. **The B04.1_b "longer path" hump lies on the dart's skin** (key_B04.1_b).
   - The hump starts in the air below and ahead of the nose (x 75, y 880).
   - Its rear half comes down across the paper's top surface (x 600–760, y 860–990). On the paper
     the dashes read as a fold line, not as a crossed-out claim.
   - This is the same fault review_c3 bug 3 fixed in the hook.
   - **Fix:** run the hump from the nose tip in one arch clear of the paper, about 0.15 chord
     above the skin. End it in the air at the trailing edge, as the snapped hook path in
     key_B01.1_b does. Leave the X at the crest.

3. **The canoe's gold "forward" arrow crosses in front of the paddle shaft** (key_B03.3_b,
   x 140–585, y 490–595).
   - The paddle is the object nearest the camera, yet the arrow is drawn over it.
   - The arrow also lies on the busiest band of the frame: the far shore, the tree line and the
     haze. That is gold on pale gold.
   - Its upward bow reads like a "swoosh" more than straight forward thrust.
   - **Fix:** drop it about 60 px, onto the dark planking just under the gunwale cap, where gold
     on mahogany reads cleanly. Make it straight, and either pass it behind the shaft or end its
     tail before the shaft. Keep it thin.

4. **The gold puff touches the button rail at its payoff moment** (hero_s02 and key_B02.4_b). The
   puff runs from x 795 to 915. The safe grid's rail starts at about x 888.
   - **Fix:** pin the B02.4 camera about 0.15 u further right, so the finish line sits near
     x 720. Or start the pull-back at 'before' a few frames earlier. Keep the gold puff inside
     x < 880, the same limit shots.yaml sets for B03.4.

## Taste points (worst first)

1. **Under the smoke the turntable reads as a see-through, wood-grained porthole** (every tunnel
   smoke frame; the clearest is key_B03.1_a).
   - Warm-lit strands across the tan disc look like tree rings and grain. The steel face and bolt
     circle almost vanish (compare key_B02.3_a with key_B02.3_b).
   - The user accepted the disc's similar value to the wing, so value is not in question here.
     Only its solidity is.
   - Options:
     - **Keep as is:** physically true, since the smoke sheet is in front of the disc. No effort.
     - **Thin the smoke over the disc face** to about 50 %, as the wing veil already does. The
       bolted steel face and its shadow (bug 1) then read through, while the smoke still crosses
       it. Low effort, in the existing fibre veil.

2. **key_B04.4_a is the B03.4 payoff frame again**, pixel for pixel (0.6 % of pixels differ).
   - Options:
     - **Keep as a deliberate callback**, so the viewer recognises the rule as the video closes.
       No effort.
     - **Make the recap a new picture of the same idea.** By 2.35 s the camera is already
       swinging toward the hook view. The arrows punch in larger as the wake surges, and the last
       fragments of the swept-away race path are still in the air. The beat then reads as a
       closing, not a replay. Low to medium effort.

3. **The weight of the overlays and lettering** (B03.4, B03.5, B03.6, B04.1, B04.3, B04.4).
   - The lift and down arrows are fat 2D arrows with a dark outline and glow. "low", "high" and
     "1 ton" are heavy sans with a hard dark stroke.
   - None of them is boxed, so the no-pill rule holds. This was review_c1 taste 3 and has no user
     answer in accepted.md.
   - Options:
     - **Keep as is:** bold, and readable small on a phone. No effort.
     - **About 60 % stroke weight, no dark outline, a soft halo instead.** The marks get closer to
       the thin abstract lines the user prefers, and the lettering feels set in the scene. Low
       effort, look.py only.

4. **The hook's dashed "longer path" has a hard corner** (key_B01.1_a, x 115, y 600).
   - It rises almost vertically out of the air before the nose, turns sharply, then runs straight
     down toward the root. That reads as a hook or a question mark more than a smooth longer path
     over the top.
   - Options:
     - **Keep as is:** it draws on the line, and the snap and X read fine in key_B01.1_b. No
       effort.
     - **One smooth spline arch from the nose tip to the trailing edge, high and clear of the
       skin.** It then matches the curve the viewer remembers from school. Low effort.

## Accepted by the user (seen, not counted)

- The near side-on view for the explaining shots, with a thin profile.
- The procedural aerobatic jet in key_B01.2_b.
- The full-strength gold and cyan dye bands in key_B03.2_b.
- The white outline round the wing's cut face.
- The warm matte wing skin, and the turntable at a similar value.
- The soft, bold dye puffs in hero_s02 and key_B02.4_a/b.
- The red chord stripe and the red-and-white underside bands.
- The Cessna at about 37 % of the width in key_B03.6_b.

## Earlier bugs (review_c3)

- **Fixed:**
  - Bug 1: the hook wing is no longer see-through. The 3/4 skin is clean of strands, and its
    seams and stripe read as solid metal.
  - Bug 2 (the soot streak): no black band trails the wing in hero_s02 or the other side views.
  - Bug 3: the snapped hook path now floats clear above the wing (key_B01.1_b, y 640–665), away
    from the red stripe.
  - Bug 4: the B04.1_b lift arrow grows from the dart's skin near the nose (x 300).
  - Bug 5: there is a 75 px gap between the third pressure arrow and "high".
- **Still open:**
  - Shadow and contact under the smoke (bug 1 above). The soot was removed by dropping the shadow
    altogether, not by unshadowing only the strands as review_c3 asked.
  - The same "path lies on the skin" fault has turned up in B04.1_b (bug 2 above).

## Single weakest thing

The wing's mount once the smoke runs. In frame 0 and every explaining shot, the hero wing has no
shadow and no contact. It hangs in front of a turntable that the smoke turns into a see-through,
wood-grained disc. With the smoke off (key_B02.3_a) the same set looks fully solid, and that is
the look to carry through.
