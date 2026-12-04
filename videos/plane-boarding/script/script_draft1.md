# Back-to-front boarding is one of the slowest: script (draft 1)

Angle 1 (the race), approved at Gate A 2026-11-29. Facts: research/facts.yaml.
`/` = phrase break (0.12 s), `/0.3` = exact pause. Every `[span]` is one animation in the scene.

Click sentence (no numbers): back to front makes everyone wait on one bag at a time; random
order lets lots of bags go up at once.

Stage: one cabin seen from above, aisle running top (door) to bottom (back), people with
roller bags, overhead bins. Two identical cabins side by side for the race.
Numbers the viewer holds: "over two minutes faster" and "almost twice as fast". The race clocks
show the real test's times (6:54, 4:44, 3:36).

Hook variants (taste §6.3; pick one at Gate B):
- H1, choose one (used below): "Two planes. One fills from the back, so nobody's in your way.
  The other boards in random order. Which fills up first?"
- H2, your life: "Your zone is called: back rows first, so nobody's ever in your way. Is that
  really the fast way?"
- H3, broken expectation: "Board a plane in random order, and it fills two minutes faster."
  (States the answer before the guess: breaks strategy §0, shown for contrast only.)

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   [Two planes]. /0.3 [One fills from the back], / so nobody's [ever in your way].
DIR:  rate +6, pitch +2 | rate +0 | rate -4
SHOT: frame 0: two cabins side by side seen from above, doors open, a line of passengers with roller bags at each door; in the left cabin the first group strolls down an empty aisle to the last rows and sits, smooth and clean
KEEP: cabins, passengers, bags

### B01.2
VO:   [The other boards in random order]. /0.5 [Which fills up first?]
HOLD: 1.0
DIR:  rate +0 | rate -16, pitch +3
SHOT: in the right cabin the seat numbers on the waiting passengers shuffle; both cabins freeze at the doors with a ready light over each
KEEP: cabins, passengers, bags

## S02 · The race                              {scene: s02_race}

### B02.1
VO:   [Same people], /0.15 [same bags]. /0.4 [Go].
DIR:  rate -6 | rate -6 | rate -14
SHOT: matching passengers light up across the two lines, then the bags; the ready lights go green and both lines start moving
KEEP: cabins, passengers, bags, clocks
CHECK: F1

### B02.2
VO:   Back to front [starts strong]. /0.4 Then [it stalls]. /0.5 And random [pulls ahead].
DIR:  rate +0 | rate -8 | rate -6, pitch -2
SHOT: the left cabin's first zone streams to the back; then its aisle locks into a frozen queue to the door while the right cabin's seats keep filling all over; the right cabin finishes first and its clock stops
KEEP: cabins, passengers, bags, clocks

### B02.3
VO:   In a real test, / 72 people with their carry-ons, / back-to-front zones [took nearly seven minutes]. /0.5 Random order [took under five].
DIR:  rate -2 | rate -4 | rate -4 | rate -8
SHOT: the clocks settle on the real times: left 6:54, right 4:44, each lettered on its cabin
KEEP: cabins, clocks
CHECK: F1

### B02.4
VO:   [Over two minutes faster], /0.3 with the same seats, / [just shuffled].
DIR:  rate -10, pitch -2 | rate -4 | rate -8
SHOT: the gap between the two clocks fills as a bar of extra time; the right line's boarding passes shuffle once more
KEEP: cabins, clocks
CHECK: F2

## S03 · The jam                               {scene: s03_jam}

### B03.1
VO:   But back to front [looked perfect]. /0.3 Nobody had to [squeeze past anyone]. /0.5 So [what went wrong]?
DIR:  rate -2 | rate -4 | rate -12, pitch +2
SHOT: replay of the left cabin's clean opening; then camera drops low along its aisle toward the back
KEEP: cabin, passengers, bags

### B03.2
VO:   Everyone in this zone / wants [the same few rows]. /0.4 [The first person stops] / to lift a bag.
DIR:  rate +0 | rate -4 | rate -2 | rate -4
SHOT: the last few rows glow; the whole zone's passengers aim at them; the lead passenger stops in the aisle and heaves a roller bag up into the bin
KEEP: cabin, passengers, bags, bins
CHECK: F4, F5

### B03.3
VO:   And everyone behind them [waits]. /0.5 [All the way back to the door].
DIR:  rate -4 | rate -10, pitch -2
SHOT: the line behind freezes; camera chases back up the stalled aisle, out the door, into the packed jet bridge
KEEP: cabin, passengers, bags, jet_bridge
CHECK: F5

### B03.4
VO:   [Next bag]. /0.2 [Wait]. /0.2 [Next bag]. /0.2 [Wait]. /0.5 One bag at a time, / while [the front of the plane sits empty].
DIR:  rate -10 | rate -10 | rate -10 | rate -10 | rate -4 | rate -8, pitch -2
SHOT: one bag goes up, the queue shuffles one step, stops; again; then wide: a knot at the back and rows of empty seats all the way to the door
KEEP: cabin, passengers, bags, bins
CHECK: F4

## S04 · Why random wins                       {scene: s04_random}

### B04.1
VO:   Now [the random plane]. /0.4 Someone stops for a bag [in row 28]. /0.4 But the next person [is going to row 9], /0.3 and [puts their bag up at the same time].
DIR:  rate -4 | rate -8 | rate -8 | rate -10
SHOT: the right cabin from low in the aisle: a passenger stops near the back with a bag; the next one turns into row 9 well ahead of the jam and lifts a bag in the same moment
KEEP: cabin, passengers, bags, bins
CHECK: F4

### B04.2
VO:   [Bags go up all along the plane], / [all at once]. /0.6 Same bags as before. /0.3 [Just not one at a time].
DIR:  rate -2 | rate -8 | rate -4 | rate -10, pitch -2
SHOT: wide: bags rise into bins in many rows at once like lights coming on down the aisle; then the left cabin beside it, one light at the back
KEEP: cabins, passengers, bags, bins
CHECK: F4

## S05 · The fastest way                       {scene: s05_steffen}

### B05.1
VO:   So [what if you planned that on purpose]?
DIR:  rate -22, pitch +2
SHOT: the cabin empties; one new line forms at the door
KEEP: cabin

### B05.2
VO:   [Window seats first]. /0.2 [One side]. /0.2 And only [every second row].
DIR:  rate -6 | rate -8 | rate -8
SHOT: window seats on one side light up; then every second one of them stays lit; the line's passes match them
KEEP: cabin, passengers, bags
CHECK: F6

### B05.3
VO:   Now [every bag goes up at once], / [each person with room to work]. /0.4 Then [the next wave].
DIR:  rate -6 | rate -4 | rate -6
SHOT: a whole wave of passengers reaches their rows together and lifts every bag in one motion, a free row between each pair; they sit, and the next wave flows in behind
KEEP: cabin, passengers, bags, bins
CHECK: F6

### B05.4
VO:   In that same test, / this took [three and a half minutes]. /0.6 [Almost twice as fast] as back-to-front zones.
DIR:  rate -4 | rate -6 | rate -12, pitch -2
SHOT: the three clocks side by side: 6:54, 4:44, and the new one stopping at 3:36
KEEP: cabin, clocks
CHECK: F1, F2

## S06 · The catch                             {scene: s06_catch}

### B06.1
VO:   So [why don't airlines do it]?
DIR:  rate -24, pitch +2
SHOT: back at the gate: a boarding queue, a zone sign over the door
KEEP: gate, passengers

### B06.2
VO:   It needs everyone [in exactly the right order]. /0.4 And boarding early is [something they sell]. /0.3 [First on means bin space].
DIR:  rate -2 | rate -4 | rate -6
SHOT: a perfect line scrambles as real passengers drift out of order; a priority lane opens at the side; an early passenger's bag takes the last bin space with a clunk
KEEP: gate, passengers, bags, bins
CHECK: F6, F10

### B06.3
VO:   So next time you're [stuck in the jet bridge], /0.5 it's not the crowd. /0.4 [It's the order].
DIR:  rate -4 | rate -6 | rate -14, pitch -3
SHOT: a queue frozen in a jet bridge; pull back to the two cabins of frame 0, doors open, ready to race again
KEEP: jet_bridge, cabins, passengers
