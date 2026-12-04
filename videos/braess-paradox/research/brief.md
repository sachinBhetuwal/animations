# Brief: Why Adding a Road Makes Traffic Worse (Braess's Paradox)

> **Partly superseded (2026-11-28): read the Revision at the bottom first.** The text below is the Gate A
> brief. In script draft 3 the **bridges are the two congested roads** and the **shortcut is the new
> link** (below, "bridge" means the shortcut). Audience, length, Seoul, 1968 and the NYT article have
> changed since.

**Audience.** Curious general public, high-school math. ~70–85 s vertical Short.

## What they already know
- More lanes or new shortcuts usually sound like they should ease traffic.
- Some roads slow down as more cars pile onto them; others have a steady travel time.
- Drivers pick whichever route looks fastest for their own commute.

## What they can explain afterwards
"If you add a shortcut between two highways, every driver tries to use it to dodge the slow parts. That pushes *everyone* onto the same two congestion bottlenecks, making the whole commute slower—from 65 minutes up to 80—and no single driver can switch back without making their own trip even worse."

## Core intuition (one sentence)
Because every driver picks the fastest route for themselves rather than coordinating, a new shortcut can lure everyone onto the same two bottlenecks and trap the whole network in a slower equilibrium.

## The aha (one image, fits 9:16)
A tall vertical 3D highway network: **Start** at the top, **End** at the bottom, with two symmetric routes (left via **A**, right via **B**) split 50/50 at **65 min** each. A glowing **0-minute bridge** drops in between **A** and **B**. Cars pour across the bridge, lighting both congestion roads bright red, and the commute clocks tick up from **65 min** to **80 min**. (Top-to-bottom flow: natural for 9:16.)

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "A new road adds capacity, so traffic must get faster." | Show that the shortcut connects the two *congestion* roads together, letting drivers combine both bottlenecks instead of spreading out. |
| "Traffic gets worse only because drivers are irrational." | Emphasize that every driver is making the *strictly best* choice for themselves (Nash equilibrium): from 80 min, switching back to a side road takes 85 min. |
| "This is just a theoretical math puzzle." | Briefly mention Dietrich Braess (1968) and real-world road closures (e.g., 42nd Street in NYC, 1990; Seoul's Cheonggyecheon) where removing a road improved flow—without overclaiming that real cities are pure 4-node graphs. |
| "Closing any road fixes traffic." | Make clear the paradox only happens when selfish routing creates a worse equilibrium; it's about *which* link creates the trap, not "all roads are bad." |

## Angle options

1. **The Diamond Highway (recommended).**
   - **Hook:** "Building a brand-new shortcut can actually make *everyone's* commute slower."
   - **Steps (one idea per section):**
     1. *Hook + question (~5 s):* Cities build roads to cure traffic—so how can adding a road make everyone slower?
     2. *The network (~12 s):* 4,000 cars heading from Start (top) to End (bottom) on two symmetric routes: each has one road that slows down with traffic (`T/100` min) and one steady 45-minute road.
     3. *Balanced before (~12 s):* Drivers split evenly, 2,000 each way: `20 + 45 = 65` minutes for everyone.
     4. *The shortcut (~15 s):* Planners open a 0-minute bridge from A to B. Every driver sees `T/100` is at most 40 minutes—faster than the 45-minute road—so everyone takes it.
     5. *The 80-minute trap (~15 s):* All 4,000 cars hit both bottlenecks: `40 + 40 = 80` minutes, 15 minutes *worse* for everyone, and nobody can switch (85 min) on their own.
     6. *Real-world sting + loop (~12 s):* Dietrich Braess proved this in 1968—and when cities like New York (42nd Street, 1990) and Seoul closed major roads, traffic actually sped up.
   - **Estimated length:** ~70–75 s (at ~150 wpm with pauses).

2. **Real-World Mystery First ("42nd Street").**
   - **Hook:** "In 1990, New York closed one of its busiest streets—and traffic got *faster*."
   - **Steps:**
     1. *Hook + question (~10 s):* Earth Day 1990, 42nd Street closed, expected gridlock didn't happen. Why?
     2. *The diamond network (~15 s):* 4,000 cars, two routes, 65 minutes.
     3. *The shortcut trap (~25 s):* Add the 0-minute bridge → 80-minute Nash equilibrium.
     4. *Payoff (~15 s):* Connect back to 42nd Street and Seoul's Cheonggyecheon highway removal.
   - **Estimated length:** ~80–85 s.
   - *Trade-off:* Strong news-style hook, but delays the 3D network visual by ~15 s and risks implying 42nd Street was literally a 4-node Braess graph (real urban closures also involve reduced/shifted demand).

3. **Spring-and-String + Traffic.**
   - **Hook:** "Cut this string, and the heavy weight actually *rises*."
   - **Steps:**
     1. *Physical demo (~20 s):* Springs and strings in equilibrium; cutting the middle taut string lifts the weight.
     2. *Bridge to traffic (~15 s):* Dietrich Braess's 1968 traffic paradox follows the exact same math.
     3. *Diamond network (~35 s):* 4,000 cars, 65 min → 80 min.
   - **Estimated length:** ~90 s.
   - *Trade-off:* Great physical metaphor, but splits a short vertical video across two completely different 3D worlds (springs/weights vs. highways/cars).

**Recommendation: Angle 1 (The Diamond Highway).** One persistent, tall 9:16 3D highway network from second 1, crystal-clear numbers (65 → 80), and a tight real-world sting at the end.

## Fact status
All claims in `facts.yaml` are verified against the sources in `sources.md`; every equilibrium and travel-time number is recomputed in `checks.py` (6/6 PASS). Real-world examples (Stuttgart 1969, NYC 42nd Street 1990, Seoul Cheonggyecheon) are framed carefully as real-world parallels/illustrations without overclaiming exact 4-node equivalence.

## Revision 2026-11-28 (user: closing-road idea, intuitive for a general 25+ audience)

- **Audience.** Mostly 25+, general. No heavy thinking; a longer video is fine if it stays intuitive.
- **One picture.** A town, two ways to work, a narrow bridge on each, one shortcut. The whole idea is
  "the shortcut sends every car over both bridges". Only two trip times are compared (65, 80).
- **Topic score (advisory).** Familiar 2, guessable 2, surprising 2, visible 2, sendable 2 = 10/10
  (Claude's judgement, untested).
- **Send sentence.** "New York closed 42nd Street and traffic got better." (F6)
