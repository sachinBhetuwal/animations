# Brief: The planes that didn't come back

**Audience.** Curious general public, high-school math. Short vertical video, about 60-70 s.

## What they already know
- A plane can be hit and still fly home.
- You can add protection only in a few places, because armour is heavy.
- Many have seen the plane with red dots, without knowing what the argument is.

## What they can explain afterwards
"You only get to inspect the planes that came back. Where they have fewer holes than they should,
the hits were landing on planes that didn't come back. So armour that spot."

## Core intuition (one sentence)
A gap in the damage on survivors is evidence about the ones that were lost.

## The aha (one image, fits 9:16)
A twin-engine plane seen from above, nose up, peppered with holes except for a thin patch on the
engines. Below it, a fleet of 400 small planes with 41 empty places. The "missing" engine holes
fade in on those empty places.

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "Armour where the holes are." | It is the viewer's first guess; the video then asks who is missing. |
| "Armour where there are **no** holes." | Compare holes with size. The engines have holes, just fewer than expected (F10). |
| "Engines were hit less often." | Hits are assumed to fall by area; engine hits are under-seen because those planes were lost. |
| "These are real wartime numbers." | "In one of his examples", plus an "example numbers" label on screen (F4). |
| "The red-dot picture is Wald's." | Our own plane and dots; no claim about that picture unless the angle is 3 (F11). |
| "Wald told the generals they were wrong." | No officers, no dialogue: no source opened records such a scene. |
| "The military moved the armour and saved lives." | Not claimed. Unverified (F13). |
| "Wald discovered survivorship bias." | "Today we call this survivorship bias" (F12). |

## Angle options
Lengths are estimates at about 150 words a minute, pauses included.

### 1. Where would you put the armour? (recommended, about 65-75 s)
Hook: "This plane made it home full of holes. Where would you add armour?"
1. The obvious answer: where the holes are.
2. The catch: these are only the planes that came back.
3. Wald's example (made-up numbers): 400 fly, 359 return.
4. Bigger parts should catch more hits. Engines: expected about 54, seen 39.
5. Where the gap went: the planes that didn't return. One engine hit downs a plane about
   2 times in 5; a fuselage hit about 1 in 20.
6. So armour the engines. Today we call the trap survivorship bias.

### 2. Forty-one empty places (about 60-70 s)
Hook: "400 planes took off. The answer is in the 41 that never came back."
1. The fleet leaves; 41 places stay empty.
2. You can only inspect the 359 that returned.
3. Their engines have fewer holes than their size predicts.
4. Rebuild the lost planes: by these figures, about 7 in 10 fell to an engine hit (F9).
5. Armour the engines, and look for what's missing.

Stronger mystery and a bigger final image, but it rests on F9, which is our own calculation and
is not printed in Wald's memo.

### 3. That famous picture isn't from the war (about 60-70 s)
Hook: "You've seen this plane. It's not a wartime record."
1. The red-dot picture is a modern illustration with made-up data.
2. The idea behind it is real: Wald, 1943.
3. His method on his own example.
4. What the popular story adds and the sources don't show.

Fresh for viewers who know the meme, but it spends time on the picture, and the main surprise
arrives late.

**Recommendation: angle 1.** The viewer makes the wrong choice themselves in the first seconds,
every step adds one idea, and its numbers are Wald's own apart from two simple sums on them (41
lost, about 54 expected).

## Fact status
All 13 claims in `facts.yaml` have a source opened today; the numbers are recomputed in
`checks.py`. Two are our own arithmetic on Wald's figures (F7, F9). His part probabilities depend
on his rounding (fuselage .05 becomes .06 unrounded; same ranking). Left out as unproven: the
scene with military officers, any armour change in WWII, and who first used the name
"survivorship bias". Wallis's 1980 account and Casselman's 2016 column were not opened.
