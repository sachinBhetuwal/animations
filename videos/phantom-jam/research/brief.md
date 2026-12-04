# Brief: the phantom traffic jam (slug `phantom-jam`)

Competition studied first: `competition.md`. Facts: `facts.yaml` (F1–F14, all verified),
`checks.py` (16/16 PASS).

## 1. Audience
Mostly 25+, general (US men 25–44 first, the Braess audience). They drive to work. No maths since
school. Intuitive over clever; longer is fine if every beat leaves a question open.

## 2. What they already know
- Sometimes a highway stops and then clears, with no crash at the front.
- Tailgating is bad; "keep a gap" is advice they have heard (and the top videos all say it).
- More cars on a road means more traffic.
- The on-ramp sometimes has a traffic light that holds them back, which feels pointless.

**What they can explain afterwards** (angle A): "A road doesn't get slower bit by bit. In Japan
25 cars drove round a circle and flowed fine; with 30 it went stop-and-go. Each driver lost just
two metres of room. That's why your road is fine at 7:40 and jammed at 7:50, and why the on-ramp
light makes you wait."

## 3. Core intuition
With room between cars, a small brake tap fades out; take away a little room and the same tap
grows from car to car until someone stops, so traffic doesn't slow gradually, it tips.

## 4. The aha (9:16)
One ring of identical cars, seen from low and close. 25 cars glide. Five more slip in: the gap
between two bumpers shrinks from 8.7 m to 6.6 m (painted on the track), and the same tiny brake
tap that faded a moment ago now ripples back through the ring until a car stops. Vertical frame:
the ring as a tall oval seen at an angle, or a close-up of the bumper gap above the ring.

## 5. Misconceptions
| Misconception | How the video handles it |
|---|---|
| A jam needs a cause at the front (crash, roadworks) | Background only: the ring has no obstacle (F1, F8). Every competitor leads with this, so we don't |
| More cars make traffic a little slower, smoothly | The break: 25 flows, 30 stops (F2). It is a tipping point |
| Jams come from bad drivers | These drivers were told to drive safely at a steady 30 km/h and still jammed (F2) |
| The jam sits at one place on the road | Shown, not lectured: it crawls backwards at ~20 km/h while every car moves forwards (F4, F5) |
| Self-driving / cruise control already fixes it | Only angle B: tested adaptive cruise let slowdowns grow (F11). Never say "worse than humans" |
| "Exactly 26 cars" / "always at 28" | Say 25 flowed, 30 jammed; 28–30 sometimes flowed, sometimes jammed (F2 wording) |

## 6. Angle options

What every big competitor does (28M, 14M, 4.3M, 4.2M, CGP Grey 44.6M): open on "you expect a
crash ahead, there's nothing", show the over-braking chain, say the jam travels backwards and
the cause is long gone, end on "keep a gap" or "self-driving cars". The obvious angle and both
"travels backwards" and "no cause at the front" seeds are already taken almost word for word
(the 14M Short says "that's why there's no cause left to find").

### A. Five more cars (recommended)
**Question asked:** not "why is there a jam with no cause?" but **"how many cars does it take?"**
Nobody in the competition uses the 2013 count experiment, the tipping point, or ramp meters.

- **Line 1 (real event):** "Scientists in Japan added five cars to a circle, and traffic stopped."
- **Belief by ~9 s:** "Five more cars should make it a little slower. Not stop."
- **Guess:** "25 cars, perfectly smooth. Add five. Does it get a bit slower, stay the same, or
  stop?" (hold a beat)
- **Steps**
  1. Hook: the event, "how?", the belief said out loud. (~10 s)
  2. The circle: 25 identical cars, 30 km/h, 12.6 m of road each, painted on the track. Smooth;
     a driver taps the brake and it fades. (~12 s)
  3. You're car 26. There's room, you slip in; four more follow. The guess. (~12 s)
  4. The break: stop-and-go. A knot of stopped cars crawls backwards while every car drives
     forwards. (~12 s)
  5. Why: each gap lost about 2 m (8.7 → 6.6). With room, a tap fades; without it, each driver
     brakes a little more than the one ahead, until someone stops. (~20 s)
  6. Escape closed: "So drive more carefully?" They were told to: steady 30, drive safely. It
     wasn't the drivers. It was the number of cars. (~10 s)
  7. Your road: fine at 7:40, stop-and-go at 7:50, a few more cars tipped it. That light on the
     on-ramp holds you back to keep the road under its tipping point. (~15 s)
  8. Undo: take five out, it flows again. "A road doesn't fill up slowly. It tips." Closing
     question (user, Gate A): "So who caused the jam: the driver who braked, or the five who
     joined?" Loop to frame 0. (~10 s)
- **Length:** ~100 s at ~150 wpm with pauses.
- **Differs from the competition:** opening (an added-cars event, not "no crash ahead"), picture
  (cars counted in, the bumper gap shrinking; a tipping point instead of a braking chain), question
  (how many?), ending (on-ramp lights, not "keep a gap" or "robots").
- **Braess recipe (§5):** weekly system ✓, common-sense rule ✓ (more cars, a bit slower), real
  event line 1 ✓, belief by 9 s ✓, toy model with numbers in the world ✓ (25, 30, 12.6 m,
  8.7 → 6.6 m), viewer's "smart" choice ✓ (there's room, slip in), escape closed ✓ (drive
  carefully), undo + loop ✓, demand ✓. 9/9.
- **Demand:** biggest Short on the question 28.6M (Zack D. Films, "What Is A Phantom Traffic
  Jam?", youtube.com/shorts/I32w7-6lznQ); long form 44.6M (CGP Grey, iHzzSao6ypE).
- **Taste score:** Seems 2, Unknown 2, Personal 2, Play 2, Retell 2, Frame 0 2 (a lit ring of
  cars, one more about to slip in) = 12/12 (my judgement).
- **Seems / not:** five more cars make traffic a bit slower / they make it stop (F2).
- **Send sentence:** "In Japan, 25 cars in a circle flowed fine. Add five, and it went
  stop-and-go." **Friend test:** "wait, really? why?"
- **Risk:** the ring is a known picture (the 14M Short uses the 22-car ring). We use a different
  run of it (cars added), lit, close, and not as "no cause" proof. Reuses braess cars.

### B. Even robots jam
**Question asked:** "will self-driving cars end phantom jams?" CGP Grey (44.6M) and Hannah Fry
(4.3M) both end on "yes". Data says: not the ones on sale.

- **Line 1:** "Researchers lined up eight cars on cruise control. The jam got bigger."
- **Belief by ~9 s:** "Computers don't over-react. Let the car drive, and the jams go away."
- **Guess:** "The first car slows by 6 mph. How much does the last one slow: less, the same,
  or more?"
- **Steps**
  1. Hook: the test, the belief (it's what the big videos promise). (~10 s)
  2. Eight cars, all on adaptive cruise, a 6 mph dip at the front. The guess. (~12 s)
  3. The break: by the back it's 25 mph, four times bigger (F11). (~10 s)
  4. Why: each car copies the one ahead a little too strongly and too late, so the dip grows; humans
     do it too (the over-braking chain, briefly). (~20 s)
  5. Escape closed: "newer cars?" All seven models tested did it (F11, 2018 models; say so). (~8 s)
  6. The fix that worked: in Arizona one car that let its gap breathe calmed a whole ring (F12);
     in 2022, 100 retuned cars joined Nashville traffic (F13, "the team reports"). (~20 s)
  7. Send line: "Your car's cruise control might be making the jam it's stuck in." Loop. (~6 s)
- **Length:** ~90 s.
- **Differs:** contradicts the two biggest videos' endings; viewer's own car; a guess with numbers.
- **Recipe:** 8/9 (the viewer's "smart" choice = switching on cruise; the undo is weak).
- **Demand:** same question pool (28.6M / 44.6M); "cruise control" angle itself untested.
- **Taste:** Seems 1–2 (do viewers believe it? the big videos told them to), Unknown 2,
  Personal 2, Play 2, Retell 2, Frame 0 1 (a line of cars on a road) = 10–11/12.
- **Friend test:** "wait, really?" yes, but people will argue "humans are worse": the paper
  doesn't compare, so we can't answer it. **Fact risk:** medium.

### C. Whodunit
**Question asked:** "who caused your jam?", played as a detective story with suspects.

- **Line 1:** "Somebody caused this jam. Guess who."
- **Belief:** "There must be a crash at the front."
- **Guess:** three suspects on screen: a crash, roadworks, a merge.
- **Steps:** suspects (~12 s) → rewind the clock: the jam crawls back towards us at 15 km/h, so
  30 minutes ago it was born 7.5 km ahead (~20 s) → the culprit: one brake tap by a driver now
  50 km away, already home (~15 s) → why it grows (~20 s) → escape closed: "drive to the front
  and look": the front keeps moving back to meet you (~10 s) → loop.
- **Length:** ~85 s.
- **Differs:** the guess (pick a suspect) and the rewind picture are new; but the payoff ("the
  cause is long gone, kilometres up the road") is the 14M Short's line and CGP Grey's chicken.
- **Recipe:** 7/9 (no real event as line 1; the viewer makes no choice). **Taste:** Seems 2,
  Unknown 1, Personal 2, Play 2, Retell 1, Frame 0 2 = 10/12.
- **Friend test:** "oh, okay" for anyone who has seen the 14M Short.

**Recommendation: A.** It is the only angle whose question, picture and ending are all absent
from the top videos, it fits the Braess recipe on all nine points, and it hands the viewer a
thing they see every week (the on-ramp light) with a new meaning. B is a strong sequel in the
same town (same cars), once A is out.

## 7. Fact status
All 14 claims verified this session against opened sources: both Japanese ring papers read in
full (2008: 22 cars, 230 m, jam in ~3 min, moving back at ~20 km/h; 2013: 314 m, 25 cars smooth,
30 stop-and-go, critical density between 25 and 28 cars), highway wave-speed measurements,
Kerner's 50-minute jam, FHWA's ramp-meter purpose, Gunter's adaptive-cruise test, Stern's Tucson
ring, the 2022 Nashville test. `checks.py`: 16/16 PASS. Caveats carried as `wording:` in
facts.yaml: 28–30 cars were in-between (sometimes smooth); no "worse than humans" for cruise
control; Nashville results are the team's own report.
