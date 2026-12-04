# Brief: If the apple falls, does the Moon fall too?

## 1. Audience
Curious general public, high-school physics at most. Target 60–80 s, 9:16.

## 2. What they already know
- Things fall; gravity "pulls things down".
- The Moon goes round the Earth, and Newton plus an apple has something to do with gravity.
- (Usually) the apple hit him on the head.
- Gravity is weaker farther away (vaguely).

**What they can explain afterwards:** "The Moon is falling, just like an apple. It's moving
sideways so fast that it keeps missing the Earth. And Newton checked it: in one minute the Moon
falls exactly as far as an apple falls in one second."

## 3. Core intuition
The Moon is a falling object that keeps missing the ground, and the same pull, weakened by
distance, explains both falls.

## 4. The aha (9:16)
A tall frame, Earth's curve at the bottom, an apple tree on it, the Moon high above. Two drops
play side by side: the apple drops 4.9 m in **1 second**; the Moon peels off its straight-line
path and drops the same 4.9 m in **1 minute**. Same distance, clocks 60× apart, because the Moon
is 60× farther away (60² = 3600). (Draft 4: the VO explains the minute as the cost of a 3,600× weaker pull, and
concludes "same law", not "the numbers match".) Top-to-bottom motion everywhere: it fits the vertical frame.

## 5. Misconceptions
| misconception | how the video handles it |
|---|---|
| The apple hit him on the head | One light line: "No, it didn't hit him. That was added much later." (H4) |
| He worked it all out under the tree in 1666 | "It took him twenty years"; the clean check is the Principia, 1687 (H5, M4) |
| The Moon floats / there's no gravity up there | The whole video: it IS falling, 1.4 mm every second (M3) |
| Orbiting means escaping gravity | Stone thrown harder and harder: falling and missing (M5, M6) |
| "Newton's cannonball" | Newton wrote of a stone from a mountain; draw a stone (M6) |
| The story is documented at the time | "Newton later said": told 60 years after, in 1726 (H2) |

## 6. Angle options

**Angle 1: "One second, one minute" (recommended), ~75 s**
Hook: *"Newton asked the question of the century. If the apple falls, does the Moon fall too?"*
1. Hook over apple dropping, camera rises to the Moon (6 s).
2. Context: plague 1665, Woolsthorpe, apple; "and no, it didn't hit his head" (10 s).
3. If the Moon falls, why doesn't it land? It moves sideways: stone from a mountain, harder,
   harder, until it falls all the way around. The Moon is that stone (18 s).
4. How far does it fall? 60 Earth radii away → 3,600× weaker → 1.4 mm a second (15 s).
5. Payoff: split screen, apple 4.9 m in 1 s, Moon 4.9 m in 1 min. Same pull (14 s).
6. Sting: "Twenty years later it became the Principia. One law, from apples to moons." (8 s)
Strength: ends on a checkable number match, which is a real "click".

**Angle 2: Story-first, ~60 s**
Plague, the farm, the apple, Newton's own words to Stukeley, Conduitt's "why not as high as the
Moon?", the head myth, Hooke and Halley, Principia. One quick image of the Moon falling.
Cheaper and warmer, but no "aha" you can verify; it's history, not a mechanism.

**Angle 3: Throw-it-harder, ~65 s**
Opens on the hook, then entirely the mountain experiment: throw, land; throw harder, land farther;
harder still, never lands: orbit. Reveal: that's the Moon. Ends without the 1 s / 1 min check.
Strongest single visual, but the "same force" claim is asserted, not shown.

**Recommendation: Angle 1.** It answers the hook twice: *why* the Moon doesn't land (falling and
missing) and *proof* it's the same pull (1 second vs 1 minute). The story beats stay short.

## 7. Fact status
All 11 claims in `facts.yaml` are `verified: true` from sources opened this session (two
fact-check subagents plus checks.py). Corrections already applied: Stukeley *wrote* (not
published) his memoir in 1752; Newton threw a *stone*, not a cannonball; use "4.9 metres", not
"16 feet"; Newton's 1666 "answer pretty nearly" is his recollection 50+ years later and disputed,
so the video never says the early test "worked". `checks.py`: 10/10 PASS (Moon's orbit gives
2.72 mm/s² vs 2.69 predicted by inverse square, ~1% apart).
