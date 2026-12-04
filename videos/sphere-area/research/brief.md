# Brief: Why a sphere's area is 4πr²

**Audience.** Curious general public, high-school math. ~60 s vertical Short.

## What they already know
- A circle's area is πr² and its circumference is 2πr.
- A rectangle's area is width × height. A can's label unrolls into a rectangle.
- Many remember "4πr²" as a formula to memorise, with no reason attached.

## What they can explain afterwards
"Wrap a ball in the can that just fits it. Every slice of the ball has the same area as the
matching slice of the can. So the ball's skin equals the can's label: 2πr by 2r, which is 4πr²."

## Core intuition (one sentence)
A thin band on the ball is shorter around than the can's band, but tilted and so wider by
exactly the same factor, so every slice of the ball has the same area as the slice of the can.

## The aha (one image, fits 9:16)
A tall glass can with a gold ball inside. One horizontal slab cuts both: the ball's band and the
can's band light up in the same colour, with two equal numbers beside them. Then the slab slides
to the pole and the numbers stay equal. (Tall subject, top-to-bottom motion: right for 9:16.)

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "Bands near the pole must be smaller." They are shorter around, so people expect less area. | This is the tension of the build-up: show the shorter circle *and* the tilt, then the cancel. |
| The orange-peel demo ("a peel fills 4 circles") is a proof. | Not used. It's approximate; we stay exact. |
| "So the ball's area is the can's whole surface." | Say "the can's **side**" / "the label" every time. Lids excluded (with lids it's 3:2, the tomb ratio). |
| "Archimedes used this cos θ argument." | The cancel is a modern way to see it. Archimedes' own proof used exhaustion. The script credits him with the *result*, not the argument. |
| The band areas are only "approximately" equal. | They are exactly equal for any two cuts (F1), not just thin ones. The thin-band picture is only to *see why*. |

## Angle options
1. **Sphere in a can (recommended, the plan's angle).** "Painting this ball takes exactly as much
   paint as the label of this can." Slice → equal bands → the cancel → stack → unroll the label
   into 2πr × 2r → 4πr². Strong concrete hook, one persistent object pair, tall frame, loops back
   to the ball in the can. Tomb sting at the end.
2. **"Four shadows."** "A ball's skin is exactly four of its own shadows." Ends at 4 × πr² via the
   can's label rearranged into 4 discs. Catchier claim but the last step (label → 4 discs) is a
   second rearrangement that costs ~10 s and the pacing gets tight at 60 s.
3. **Calculus: area is the volume's derivative.** d/dr (4/3 πr³) = 4πr² via a thin shell. Elegant
   but needs the volume formula first and loses the general audience.

**Recommendation: angle 1**, possibly ending on "…which is exactly four of its own shadows"
as a one-line bonus (F4) if the timing allows.

## Fact status
All six claims in `facts.yaml` are verified against the sources in `sources.md`; every equation is
recomputed in `checks.py` (7/7 PASS). The tomb story is worded "reportedly" (Plutarch) and
"according to Cicero"; the tomb's location is not known today.
