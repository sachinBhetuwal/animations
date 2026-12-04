# Why closing a road can speed up traffic (Braess's Paradox) — script (draft 4)

Angle 2 (42nd Street mystery first). Draft 3 rewritten 2026-11-28 on the user's feedback that the
viewer cannot tell where 65 comes from: each road and bridge now has its time (long road 45;
bridge 20 with half the cars, 40 with all of them; shortcut about none), and each trip is one
addition. Draft 3: script_draft3.md.
`/` = phrase break (0.12 s), `/0.3` = exact pause.
Facts: research/facts.yaml (F1–F7). Every `[span]` is one animation in the scene.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   New York [closed 42nd Street], /0.35 and traffic [got better].
DIR:  rate +4, pitch +2 | rate -2
SHOT: frame 0: packed crosstown street already moving, a ROAD CLOSED board and barriers (objects) slamming across it; on 'better' the whole jam flushes away, large and at once
KEEP: street, cars, barriers
CHECK: F6

### B01.2
VO:   [Less road, and less traffic?]
DIR:  rate -16, pitch +4
SHOT: camera holds on the closed, empty street with moving traffic around it
KEEP: street, cars, barriers

### B01.3
VO:   You'd expect those cars to [jam every other street]. /0.5 But in [this little town], / one new shortcut [makes everyone late].
DIR:  rate +0 | rate -4 | rate -8, pitch -2
SHOT: cars squeeze onto the neighbouring streets as the viewer expects; the city folds away into the small town; the shortcut drops onto it and cars bunch up (a tease: no numbers, no red jam yet), then it lifts away
KEEP: town, cars
CHECK: F3

## S02 · Two ways to work                      {scene: s02_network}

### B02.1
VO:   Before it opens, / [everyone drives] from home to work, / and there are [two ways] to go.
DIR:  rate -2 | rate +0 | rate -4
SHOT: cars stream out of home at the top toward work at the bottom; the left way lights up, then the right
KEEP: town, home, work, cars
CHECK: F2

### B02.2
VO:   Each way has one [narrow bridge], / and one [long, wide road].
DIR:  rate -4 | rate -4
SHOT: both narrow bridges pop up gold (left way: bridge first; right way: bridge last); both long roads sweep in blue
KEEP: town, bridges, long_roads, cars
CHECK: F2

### B02.3
VO:   The long road [always takes 45 minutes], /0.2 however many cars use it. /0.5 A bridge is different: / the [more cars], /0.15 the [longer it takes].
DIR:  rate -4 | rate +0 | rate -2 | rate -4 | rate -6, pitch -2
SHOT: a fixed 45 is lettered on each long road while cars glide at one steady speed; then cars pile onto a bridge and its time sign climbs with them
KEEP: town, bridges, long_roads, cars
CHECK: F2

### B02.4
VO:   So drivers [split up]. /0.5 With half the cars on it, / a bridge takes [20 minutes]. /0.6 20 on the bridge, plus 45 on the road: /0.25 your trip takes [65 minutes].
DIR:  rate +0 | rate -2 | rate -6 | rate -6 | rate -10, pitch -2
SHOT: the stream divides evenly; each bridge sign settles on 20; one car's trip adds up along its way: 20, then 45, and the trip sign shows 65
KEEP: town, bridges, long_roads, cars, clock
CHECK: F2

## S03 · The shortcut                          {scene: s03_shortcut}

### B03.1
VO:   Then the city builds [the shortcut], / linking [one bridge to the other]. /0.5 It takes [almost no time] to cross.
HOLD: 1.0
DIR:  rate +2, pitch +2 | rate -4 | rate -4
SHOT: a new road drops from the sky and joins the far end of the left bridge to the near end of the right bridge; a car flicks across it and its sign shows 0
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F3

### B03.2
VO:   Now you can cross [one bridge], /0.15 [cut over], /0.15 cross [the other], /0.25 and [skip the long roads].
DIR:  rate +0 | rate +0 | rate -2 | rate -6, pitch -2
SHOT: one car traces the new path, bridge, shortcut, bridge; both long roads dim
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

### B03.3
VO:   Even with [every car in town] on it, / a bridge takes just [40 minutes]. /0.5 Still quicker than the 45 minute road. /0.5 So which way [would you go?]
DIR:  rate -4 | rate -8 | rate -8 | rate -14, pitch +3
SHOT: a crowded bridge reading 40 beside a long road reading 45, the bridge's car finishing just ahead; your car waits at the fork
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

### B03.4
VO:   You'd take [the shortcut]. /0.6 And so would [everyone else].
DIR:  rate +0 | rate -8, pitch -2
SHOT: your car turns onto the new path; then the whole stream swings after it
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

## S04 · The trap                              {scene: s04_trap}

### B04.1
VO:   But [look at the bridges].
DIR:  rate -22, pitch -2
SHOT: camera dives to the two bridges as the cars arrive
KEEP: town, bridges, long_roads, shortcut, cars

### B04.2
VO:   Before, each driver crossed [just one]. /0.45 Now every driver crosses [both].
DIR:  rate -2 | rate -8, pitch -2
SHOT: ghost of the old split (a car crossing one bridge) beside one car crossing both
KEEP: town, bridges, shortcut, cars
CHECK: F7

### B04.3
VO:   So each bridge gets [twice the cars], /0.45 and 20 minutes [becomes 40].
DIR:  rate -2 | rate -10, pitch -3
SHOT: car counts on each bridge double; both turn red and the queues back up; both bridge signs roll from 20 to 40
KEEP: town, bridges, shortcut, cars
CHECK: F3, F7

### B04.4
VO:   Two bridges, 40 minutes each. /0.7 That 65 minute trip /1.0 now takes [80].
DIR:  rate -6 | rate -2 | rate -12, pitch -3
SHOT: the two 40s add up along one car's way; the trip sign sits at 65, holds through the pause, then rolls to 80
KEEP: town, bridges, shortcut, cars, clock
CHECK: F3

### B04.5
VO:   So why not [go back] to your old way? /0.5 You'd still sit 40 minutes on [a packed bridge], / then drive [the 45 minute road].
DIR:  rate -10, pitch +2 | rate -10 | rate -14
SHOT: one test car leaves the shortcut: it queues on a red bridge reading 40, then trails round a long road reading 45
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F4

### B04.6
VO:   That's [85 minutes], even slower. /0.5 So everyone picks what's [quickest for them], /0.3 and [everyone loses].
DIR:  rate -6, pitch -2 | rate -2 | rate -10, pitch -3
SHOT: the test car arrives last, its sign reading 85, and snaps back to the shortcut; the whole jam holds, seen from above
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F4

## S05 · One road less                         {scene: s05_sting}

### B05.1
VO:   Now [close the shortcut]. /0.8 Drivers [split up] again, /0.3 the bridges drop to 20 minutes, /0.25 and your trip is [back to 65].
DIR:  rate -6, pitch -2 | rate +0 | rate -4 | rate -10, pitch +2
SHOT: barriers slam across the shortcut (as in frame 0); the stream divides, bridges clear to green and read 20, the trip sign rolls down to 65
KEEP: town, bridges, long_roads, shortcut, barriers, cars, clock
CHECK: F7

### B05.2
VO:   It's called [Braess's Paradox], /0.25 and it helps explain [42nd Street], / when it closed for Earth Day.
DIR:  rate -4 | rate -2 | rate -2
SHOT: the name lettered in the sky over the town (no box); the town unfolds back into the city and the closed street
KEEP: street, cars, barriers
CHECK: F1, F6

### B05.3
VO:   Sometimes, the cure for traffic /0.45 is [one road less].
DIR:  rate -4 | rate -12, pitch -3
SHOT: the closed street with traffic flowing, framed exactly as frame 0
KEEP: street, cars, barriers
CHECK: F1
