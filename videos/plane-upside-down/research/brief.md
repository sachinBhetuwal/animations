# Brief: How can a plane fly upside down? (remake of airplane-lift)

## Audience
Mostly 25+, general audience, a 30-something on a lunch break. They have flown as passengers and
seen stunt planes. No maths, no terms ("angle of attack", "camber", "Bernoulli" stay out of the voice).
Explanation must feel intuitive (`reference/script-craft.md`).

## What they already know
- Wings are curved on top and flatter underneath.
- The school story: air over the curved top goes the longer way, so it has to hurry to meet the
  air underneath at the back; faster air means less pressure, and the wing is sucked up.
- Stunt planes fly upside down at air shows. Few have ever asked how that fits the school story.

## What they can explain afterwards
"A wing doesn't hold a plane up because of its curve. It's tilted, so it throws air down, and the
air pushes it up. That's how a pilot flies upside down: she points the nose up and the flipped
wing throws air down again. Going faster wouldn't save her: it would pull her down harder."

## Core intuition
A plane stays up by throwing air at the ground; the tilt of the wing does that, so a wing works
either way up.

## The aha (one image, 9:16)
The upside-down biplane in a tall frame, seen from the side: its curved wing is level and the air
behind it bends **up** (she starts to sink). The nose lifts a little above the horizon, and the
same air stream swings to bend **down** behind the wing, in a tall column of fibre smoke under
the plane. Top-to-bottom motion; reuses airplane-lift's fibre smoke.

## Misconceptions
| Misconception | How the video handles it |
|---|---|
| The curve on top is what holds a plane up (catch-up story) | It is the belief we state and let look right; broken by the flipped plane that still flies, then by the smoke puffs (top puff arrives first, F7) |
| Upside down, she just goes faster | It is the viewer's "smart" choice; shown making it worse: the flipped level wing pulls her down harder (F3) |
| Bernoulli is wrong | Never said. Faster air on top is real; it is part of the same air-turning picture (F8) |
| Air just bounces off the flat bottom | Show the smoke over the top bending down too (F8 note) |
| The tilt that matters is to the horizon | Show it against the oncoming air (lines of smoke), not the horizon (F4 note) |
| All stunt planes need a tilt to fly inverted | Optional: stunt planes like the Extra 300 have wings curved the same both sides (F5) |

## Angle options

### 1. The four-and-a-half-hour flight (recommended), est. ~95 s at 150 wpm
Braess recipe: a real event where the rule fails as line 1, the belief out loud, the viewer makes
the "smart" choice, the escape is closed, loop.
- **Hook (frame 0):** a small biplane flying upside down low over a river valley at golden hour,
  the pilot hanging in her straps. Line 1: *"A pilot once flew upside down for four and a half hours."* (F1)
- **Steps**
  1. Hook + "How?" (0–5 s).
  2. **Belief, made to look right:** the wing's curved top; air over the top hurries to meet the air
     underneath, so the wing is sucked up. "Makes sense." (F6) By ~10 s: "So flip the plane over,
     and that curve should pull her into the ground."
  3. **The guess (viewer is the pilot):** "You're upside down, and the wing is pulling you down.
     What do you do: fly faster, or point the nose up?" ~1 s hold.
  4. **Trap:** most say faster. Faster with the wing flipped and level pulls her down *harder* (F2, F3).
     Escape closed.
  5. **The break ("...not"):** she pushes the stick, the nose rises, and the smoke behind the wing
     swings from up to down. The wing never needed its curve. A flat paper plane flies the same way (F4, F9).
  6. **The why (one picture):** wind tunnel, two smoke puffs start together; the top puff reaches the
     back first, nothing waits to catch up (F7). What really happens: both sides of the tilted wing
     bend the air down; push air down, the air pushes you up (F8). Optional scale line (F10).
  7. **Payoff + send line, loop:** "A plane doesn't float on its curve. It throws air at the ground,
     either way up." Back to her, upside down over the river (frame 0).
- **Demand:** "how do airplanes fly" Shorts 7M ("No one knows how planes can fly"), 5.1M ("How
  Airplanes Fly, Explained in 30 Seconds"), 3.6M ("What Makes an Airplane Fly | 3D Animation");
  long form 6.8M. Upside-down phrasing alone: 34k. Our way in is new; the question is proven.
- **Score (taste §3):** Seems 2 · Unknown answer 2 (the nose-up answer and "faster makes it worse"
  are not common knowledge) · Personal 1 (flying, not the viewer's daily life) · Play 2 · Retell 2 ·
  Frame 0 2 = **11/12**.
- **Braess recipe:** misses item 1 (not a weekly system); all others present.
- **Seems / not:** seems the curve on top holds a plane up / it's the tilt, so a wing works upside down.
- **Send sentence:** "Planes don't fly on their curved wings; they fly by throwing air at the
  ground, which is how you can fly upside down for four hours."
- **Friend test:** "wait, really? going faster makes it worse?" → yes, the "wait, really?" reaction.

### 2. The paper plane, est. ~80 s
- **Hook (frame 0):** a hand throwing a folded paper plane across an office.
  Line 1: *"This wing is completely flat. So why does it fly?"*
- **Steps:** belief (curved top makes air hurry) → guess "flat wing, level: does it fly?" → break:
  level it drops, tilted it glides (F9) → smoke puffs (F7) → air thrown down (F8) → upside-down
  stunt plane as the payoff (F4) → loop to the paper plane.
- **Demand:** same question as angle 1.
- **Score:** Seems 2 · Unknown 1 (many sense paper planes are "different") · Personal 2 (everyone
  folded one) · Play 1 · Retell 1 · Frame 0 2 = **9/12**.
- **Friend test:** "huh, neat" more than "wait, really?". No story, no trap.

### 3. The race-car wing, est. ~90 s
- **Hook:** a race car with a wing on the back. Line 1: *"That's an airplane wing. Upside down."*
- **Steps:** belief → it presses the car down (F2) → guess "flip a stunt plane over: does it fall?"
  → break as angle 1 → why → loop.
- **Score:** Seems 2 · Unknown 1 (race-car downforce is fairly well known) · Personal 1 · Play 1 ·
  Retell 2 · Frame 0 2 = **9/12**.
- **Risk:** F2 wording: race wings are not literally plane wings flipped; line 1 would be a loose claim.

**Recommendation: Angle 1.** It is the only one with a real story, a trap the viewer walks into
(faster makes it worse) and a loop. That is the Braess shape, and the old video had none of these.

## Reuse
From `videos/airplane-lift`: aircraft.py (needs a biplane, or repaint the jet), fiber.py and flow.py
(fibre smoke), tunnel.py (wind tunnel + smoke puffs), lake.py and skies.py (river at golden hour),
sound bible. New: inverted pilot close-up, the nose-up flip shot.

## Fact status
F1–F9 and F11 are `verified: true` from sources opened on 2026-11-30 (Guinness, Reed, NASA Glenn
×5, Cambridge, Wikipedia, an aerobatic training text, Lycoming). F10 (three tonnes of air a second)
is arithmetic-checked, but its 3 m/s downwash input was not re-sourced: verify before voicing or
cut it. `checks.py`: 8/8 PASS. Checked and dropped: Tex Johnston's 1955 707 barrel roll (a 1-g roll,
so the wings never flew upside down; using it would mislead).
