# Why Adding a Road Makes Traffic Worse (Braess's Paradox) — script (draft 2)

Angle 2 (punchy, ear-first revision): Real-World Mystery First (42nd Street, 1990).
`/` = phrase break (0.12 s), `/0.3` = exact pause.
Facts: research/facts.yaml (F1–F6). Every `[span]` is one animation in the scene.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   [In 1990, New York shut down] / one of its [worst traffic streets].
DIR:  rate +8, pitch +2 | rate +4, pitch -2
SHOT: frame 0: 3D Manhattan street grid already moving with cars; camera dives toward 42nd Street as barriers slam down
KEEP: city_grid, cars, barriers

### B01.2
VO:   Everyone braced for gridlock. /0.25 Instead, [traffic actually sped up].
DIR:  rate +6 | rate -4, pitch +2
SHOT: red congestion snaps into fast green flow along surrounding avenues
KEEP: city_grid, cars
CHECK: F6

### B01.3
VO:   Wait—[how can closing a road] / make traffic [faster]?
DIR:  rate -6, pitch +4 | rate -8, pitch +3
SHOT: city grid pulls up and morphs into the clean diamond highway network
KEEP: network
CHECK: F1

## S02 · The Network                           {scene: s02_network}

### B02.1
VO:   [Picture two routes to work].
DIR:  rate +4
SHOT: Start node lights up at top, End node at bottom; left and right routes glow
KEEP: network, start_end
CHECK: F2

### B02.2
VO:   Each one has a [highway that jams when crowded], / and a [slow backroad] that always takes [forty-five minutes].
DIR:  rate +4 | rate +2 | rate -4, pitch -2
SHOT: T/100 bottleneck legs glow amber; 45-min steady backroads glow cool blue
KEEP: network, leg_labels
CHECK: F2

### B02.3
VO:   [Half the cars go left], / [half go right]. /0.2 Everyone gets there in [sixty-five minutes].
DIR:  rate +4 | rate +4 | rate -6, pitch -2
SHOT: 4,000 cars split 50/50 left and right; counters tick to 65 min on both sides
KEEP: network, counters
CHECK: F2

## S03 · The Shortcut                          {scene: s03_shortcut}

### B03.1
VO:   Now the city builds a [free shortcut] / right across the middle—/ [zero minutes] to cross.
DIR:  rate +4, pitch +2 | rate +4 | rate -6, pitch -2
SHOT: glowing teal bridge drops in between A and B; "0 min" label appears
KEEP: network, bridge
CHECK: F3

### B03.2
VO:   [Problem solved], right? /0.3 [Nope.]
DIR:  rate +2, pitch +3 | rate -10, pitch -3
SHOT: camera punches in on Start junction as drivers evaluate the new bridge
KEEP: network, bridge

### B03.3
VO:   Every driver does the math: / [even if everyone crowds onto that first highway], / it's [forty minutes]—/ faster than the [forty-five-minute] backroad.
DIR:  rate +6 | rate +4 | rate -4 | rate -4
SHOT: Start->A highlights; counter shows 40 min max < 45 min on Start->B
KEEP: network, bridge, counters
CHECK: F3

### B03.4
VO:   So [everyone takes it], / zips across [the shortcut], / and hits the [exact same choice]—/ [forty] beats [forty-five] again.
DIR:  rate +4 | rate +4 | rate +2 | rate -6, pitch -2
SHOT: all 4,000 cars funnel Start->A, zip across A->B bridge, and pour onto B->End
KEEP: network, bridge, counters
CHECK: F3

## S04 · The Trap                              {scene: s04_trap}

### B04.1
VO:   [Forty, plus forty]... /0.35 [eighty minutes] for every single driver.
DIR:  rate -6 | rate -10, pitch -3
SHOT: both bottleneck legs pulse bright red; commute clock ticks up from 65 to 80 min
KEEP: network, bridge, clock
CHECK: F3

### B04.2
VO:   [Adding a road] / made everyone [fifteen minutes late].
DIR:  rate -2 | rate -8, pitch -2
SHOT: "65 min -> 80 min (+15)" delta highlights next to the jammed S-curve route
KEEP: network, bridge, clock
CHECK: F3

### B04.3
VO:   And [nobody can switch back]—/ taking a backroad now jumps your trip to [eighty-five].
DIR:  rate -4 | rate -8, pitch -2
SHOT: one test car tries Start->B->End, flashes 85 min, and snaps back to the 80-min path
KEEP: network, bridge, clock
CHECK: F4

## S05 · Braess & Real World                   {scene: s05_sting}

### B05.1
VO:   That's [Braess's Paradox], / proved in [1968].
DIR:  rate +0 | rate -6, pitch -2
SHOT: bridge dims slightly as "Braess's Paradox · 1968" appears cleanly above the network
KEEP: network, bridge
CHECK: F5

### B05.2
VO:   When everyone chases their [own fastest route], / the whole city can [lock into a slower trap].
DIR:  rate +2 | rate -6, pitch -2
SHOT: bridge lifts away and the two side routes balance back to smooth green 65-min flow
KEEP: network
CHECK: F1

### B05.3
VO:   And [tearing down that shortcut]—/ like [42nd Street], or an expressway in [Seoul]—/ is how you [break the jam].
DIR:  rate +2 | rate +2 | rate -8, pitch -3
SHOT: diamond morphs back into the 3D Manhattan grid with 42nd Street closed and traffic flowing smoothly, matching frame 0
KEEP: city_grid, cars, barriers
CHECK: F6
