# Brief: Why Airplane Wings Really Lift

**Audience.** Curious general public, high-school physics at most. ~65–75 s vertical Short (9:16).

## What they already know
- Airplane wings are curved on top and flatter on the bottom.
- Many remember the school explanation: "Air going over the longer top has to speed up to meet the bottom air at the back, and faster air means lower pressure."
- Everyone has folded a flat paper airplane and seen stunt planes fly upside down.

## What they can explain afterwards
"Air split at the front of a wing doesn't meet up at the back—the top air arrives way earlier. Planes stay up because a tilted wing bends a huge stream of air downward, using both its top curve and its bottom. Push air down, and the air pushes the wing up—which is why flat paper planes and upside-down jets still fly."

## Core intuition (one sentence)
A wing flies not because air races to meet at the back, but because tilting the wing bends both the upper and lower airflow downward—pushing air down so the air pushes the wing up.

## The aha (one image, fits 9:16)
A tall wind-tunnel frame looking into a glowing horizontal airstream hitting a tilted wing:
1. Two paired air pulses split at the leading edge—the top pulse rockets past the tail long before the bottom pulse arrives (busting the equal-transit race).
2. Zoom out slightly in the 9:16 column to reveal the whole oncoming river of air bending downward behind the wing, paired with a bold upward reaction arrow (push air down → wing goes up).
3. Flip the wing upside down and tilt its nose up: the stream still bends downward and the upward lift arrow returns. (Vertical air deflection + upright/inverted symmetry reads cleanly in 9:16.)

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "Air split at the front must meet at the back at the same time" (Equal Transit Time). | Show two paired air pulses splitting at the leading edge: the top pulse races past the trailing edge first—no physical rule forces them to reunite. |
| "Only a curved top can create lift." | Show flat paper planes / symmetric wings still deflecting air down when tilted. |
| "Lift is just air bouncing off the flat bottom like a skipping stone." | Show *both* the upper curve and lower surface bending the airflow downward together; never treat the top surface as passive. |
| "Bernoulli is false and Newton is right (or vice versa)." | Present flow-turning (Newton action/reaction) as the cleanest visual cause, and keep pressure consistent: faster curved flow over the top lowers pressure above while higher pressure pushes below—two sides of the same physics. |
| "An upside-down plane keeps the wing flat and somehow still lifts." | Show the pilot pitching the nose up (positive angle of attack into the oncoming wind) so the inverted wing still deflects air downward. |

## Angle options

1. **The Myth-Busting Wind Tunnel (recommended), ~65–70 s**
   - **Hook:** *"Airplanes do NOT fly because air takes a longer path over the top of the wing. If that school rule were true, how could a plane fly upside down?"*
   - **Steps:**
     1. Hook + question: challenge the longer-path myth with an upside-down jet (0–5 s).
     2. Bust the race: split two air pulses at the wing's nose—the top air blasts past the tail far ahead of the bottom air; it never waits to meet up (~15 s).
     3. The real mechanism: tilt the wing into the wind (angle of attack). Both the top curve and underside bend the oncoming river of air **downward**. Push tons of air down every second, and the air pushes the wing up (lower pressure above, higher pressure below) (~20 s).
     4. Proof by flipping: flat paper airplanes have identical top and bottom paths, and an upside-down stunt plane simply pitches its nose up—both still bend air down, so both still fly (~15 s).
     5. Sting: *"Not a race across the top—just a tilted wing throwing air at the ground."* (~8 s).
   - **Strength:** Hits every piece in a tight cause-and-effect chain with zero math chains, strong 0–3 s contradiction, and an unforgettable visual callback when the wing flips upside down.

2. **The Paper Airplane Paradox, ~65 s**
   - **Hook:** *"A paper airplane has completely flat wings—zero curve on top. So why did school tell you wings need a curved top to fly?"*
   - **Steps:**
     1. Hook with a folded flat wing vs a curved airliner wing (0–6 s).
     2. Bust the equal-transit myth on the curved wing (~15 s).
     3. Show tilted air deflection (top + bottom turning flow downward) on both flat and curved wings (~25 s).
     4. Upside-down plane payoff: tilt the nose up, still bends air down (~15 s).
   - **Tradeoff:** Very relatable everyday prop, though slightly softer hook contrast than starting straight with the upside-down plane contradiction.

3. **Tons of Air Per Second (Scale First), ~75 s**
   - **Hook:** *"To stay in the sky, even a tiny single-engine plane has to throw three tons of air at the ground every single second."*
   - **Steps:**
     1. Hook + weight puzzle: how does thin air hold up heavy metal? (~7 s).
     2. Bust the longer-path myth quickly (~15 s).
     3. Show the tilted wing deflecting a massive river of air downward (Newton + pressure difference) (~25 s).
     4. Upside-down plane & flat wing payoff (~20 s).
   - **Tradeoff:** Memorable physical intuition ("3 tons of air per second"), but leads with a number instead of immediately busting the famous myth.

**Recommendation: Angle 1 ("The Myth-Busting Wind Tunnel").** It directly addresses all three requested beats—busting the longer-path myth, showing a tilted wing deflecting air downward, and explaining upside-down flight—with the cleanest 0–5 s hook and question.

## Fact status
All six claims in `facts.yaml` are `verified: true` against NASA Glenn Research Center's *Beginner's Guide to Aeronautics*, Holger Babinsky (*Physics Education*, 2003), and Wikipedia (*Lift (force)*). All quantitative checks in `checks.py` pass (6/6 PASS).
