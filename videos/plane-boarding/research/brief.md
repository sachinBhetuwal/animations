# Brief: Back-to-front boarding is one of the slowest ways to fill a plane

## 1. Audience
Mostly 25+, general audience, nearly all have flown. No maths on screen: one race, one jam,
one fix. Intuitive over clever (`reference/script-craft.md`).

## 2. What they already know
- Airlines call zones, and the back of the plane often goes first.
- The worst part of boarding is standing in the jet bridge or aisle, not moving.
- Someone lifting a bag into the bin blocks everyone behind them.
- Back-to-front *sounds* logical: early people never have to walk past anyone.

**What they can say afterwards:** "Back-to-front is one of the slowest ways to board. Everyone
in your zone wants the same few rows, so one person puts a bag up and everyone else waits.
Random order is faster, because people stow bags all along the plane at once. The fastest way
is windows first, every second row, and it's almost twice as fast."

## 3. Core intuition
The aisle is the only door to every seat, so speed comes from how many people can put a bag
away **at the same time**, and back-to-front makes them do it one by one.

## 4. The aha (9:16)
The cabin seen from above runs top-to-bottom: one long aisle down the frame, seats on both
sides. Back-to-front: a tight knot of people jammed in the last few rows, one bag going up,
the rest of the aisle a frozen queue back to the door. Random: the same aisle with bags going
up in many rows at once, like lights coming on all along it. Then Steffen: bags going up at
exactly every second row, all at once, in rhythm.

## 5. Belief and guess (strategy §0)
- **Belief (viewer holds it now):** "Fill a plane from the back, and nobody's ever in anyone's way."
- **Let it look right:** zone 1 walks to the back on an empty aisle. Clean. No one to squeeze past.
- **Guess:** "Back-to-front, or everyone in random order: which plane fills first?"
- **Break:** two identical planes race; the random one finishes first, by minutes.
- **Why:** the zone jam (only one or two stow at once) vs bags going up everywhere.

## 6. Misconceptions
| misconception | how the video handles it |
|---|---|
| Back-to-front avoids people getting in each other's way | It avoids people *passing* each other, but makes the whole zone wait on one bag. Show the jam. |
| "Random" means a free-for-all, no seats | Random order **with assigned seats**; say "in random order, same seats". |
| Walking is the slow part | Walking matters (the 2012 paper says so), but the stops are what freeze the line; say "the big delay is someone stopped with a bag", not "walking is nothing". |
| Airlines board by zone because it's fastest | Mostly they board by status and fare; early boarding = bin space, and that sells (no revenue figure: don't quote one). |
| The Steffen method is what airlines use | No airline uses it; it needs people to line up in an exact order, and real passengers don't follow orders well. United's window-middle-aisle (since Oct 2023) is the closest. |
| One test proves it | Three sources agree: the 2008 simulation, the 2012 real 72-person test, MythBusters (2014). The video leans on the real test. |

## 7. Angle options

### Angle 1: The race (recommended)
- **Hook:** "Two planes. One boards back to front. One boards in random order. Which fills first?"
- **Steps (one idea per section):**
  1. *Belief + guess (~10 s):* zone 1 walks to the back on an empty aisle; it looks perfect. Ask the guess, hold a beat.
  2. *The break (~12 s):* the two cabins race side by side; random finishes first. Real test: 72 people with carry-ons, blocks 6:54, random 4:44, over two minutes faster.
  3. *Why it jams (~20 s):* everyone in a zone wants the same few rows. One bag goes up, everyone waits; the rest of the plane sits empty.
  4. *Why random wins (~12 s):* people going to different rows stow bags at the same moment, all along the aisle.
  5. *The fastest way (~18 s):* windows first, every second row, one side at a time: bags going up in rhythm. 3:36, almost twice as fast as blocks.
  6. *Sting (~10 s):* so why don't airlines? Boarding early means bin space, and that sells. Send line.
- **Estimated length:** ~80–90 s at 150 wpm with pauses.
- **Demand:** 9.1M (biggest Short on the question, idea bank 2026-11-28).
- **Score:** Seems 2 · Unknown answer 2 · Personal 2 · Play 2 · Retell 2 · Frame 0 2 (a cabin with zone 1 walking in, the two-plane race set up) = **12/12**.
- **Picture that makes it click:** the back-to-front knot vs bags going up all along the random aisle.
- **Seems / not:** Seems like back-to-front is fastest. It's one of the slowest (F1, F3, F8).
- **Send sentence:** "Boarding in random order is faster than back-to-front, by over two minutes." (F2)
- **Friend test:** "wait, really? why?" Yes: it contradicts what they did last time they flew.

### Angle 2: Your boarding pass (POV)
- **Hook:** "Zone 1. Back row. You board first, so you're never in anyone's way. Right?"
- **Steps:**
  1. *You (~10 s):* the viewer's pass, the walk down an empty aisle. Guess: "is this the fast way?"
  2. *Zone 2 arrives (~15 s):* they all want rows 25–30; you watch the jam from your seat, the jet bridge full.
  3. *Same people, random order (~15 s):* bags going up everywhere; the plane fills faster. Real numbers.
  4. *The fastest order (~15 s):* windows, every second row.
  5. *Sting (~10 s):* why airlines don't: bins and fares.
- **Estimated length:** ~75–85 s.
- **Score:** Seems 2 · Unknown 2 · Personal 2 · Play 1 (a yes/no, less of a guess) · Retell 2 · Frame 0 2 = 11/12.
- **Trade-off:** more personal opening, but the race (the most sendable picture) comes later.

### Angle 3: Chaos wins (short)
- **Hook:** "Want to board a plane faster? Stop organising it."
- **Steps:**
  1. *Claim + guess (~8 s):* order vs chaos.
  2. *Race (~12 s):* random beats back-to-front.
  3. *Why (~20 s):* the zone jam vs parallel bags.
  4. *Payoff (~8 s):* one line: there's an even faster order, and airlines skip it.
- **Estimated length:** ~50–55 s.
- **Score:** Seems 1 (states the answer before the guess; breaks strategy §0) · Unknown 2 · Personal 2 · Play 1 · Retell 2 · Frame 0 1 = 9/12.
- **Trade-off:** shortest, but gives away the break in the first line. Listed for contrast.

**Recommendation: Angle 1.** It follows the core rule exactly (belief looks right → guess →
break on screen → why), the race is a picture people can retell, and it differs from the big
existing Shorts, which mostly talk over a diagram of seat letters.

## 8. Fact status
All 13 claims in `facts.yaml` are verified against sources opened this session (Steffen 2008
and 2012 papers read in full; MythBusters results; Bachmat; America West; AFAR/AP/Skift for
airline practice). `checks.py` recomputes every number and runs our own boarding model
(`research/sim.py`), which gives the same ranking as the literature: 11/11 PASS. Watch-outs:
in the real test **blocks** were slowest and strict back-to-front second slowest; "random"
always means assigned seats in random order; cost and 25-minute figures date from 2008–2013;
no priority-boarding revenue figure exists in our sources.
