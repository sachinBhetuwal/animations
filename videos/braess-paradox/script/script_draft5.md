# Why closing a road can speed up traffic (Braess's Paradox) — script (draft 5, PROPOSAL)

NOT APPROVED. script.md (draft 4, approved) is unchanged. Reworked 2026-11-28 for the channel
strategy and an energetic voice: a shorter setup, shorter spoken lines, the guess sooner.
Same facts (research/facts.yaml F1–F7), same beat IDs, no new claims. The first line keeps its words.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   New York once [closed 42nd Street], /0.15 and traffic [got better].
DIR:  rate +8, pitch +2 | rate +0
SHOT: as draft 4 (second opening to be designed separately)
KEEP: street, cars, barriers
CHECK: F6

### B01.2
VO:   [How?]
DIR:  rate -10, pitch +3
SHOT: camera holds on the closed street with traffic flowing
KEEP: street, cars, barriers

### B01.3
VO:   Fewer roads should mean [more jams]. /0.4 So watch [this little town].
DIR:  rate +0 | rate -4
SHOT: as draft 4: cars squeeze onto neighbouring streets, the city folds into the town
KEEP: town, cars

## S02 · Two ways to work                      {scene: s02_network}

### B02.1
VO:   There are [two ways] to work.
DIR:  rate +0
SHOT: cars stream from home to work; the two ways light up
KEEP: town, home, work, cars
CHECK: F2

### B02.2
VO:   Each has a [narrow bridge] /0.15 and a [long road].
DIR:  rate +0 | rate +0
SHOT: bridges pop up gold; long roads sweep in blue
KEEP: town, bridges, long_roads, cars
CHECK: F2

### B02.3
VO:   The long road? /0.15 [Always 45 minutes.] /0.4 The bridge? /0.15 [More cars,] /0.15 [more minutes.]
DIR:  rate +0 | rate -4 | rate +0 | rate -2 | rate -6
SHOT: 45 painted on each long road; cars pile onto a bridge and its sign climbs
KEEP: town, bridges, long_roads, cars
CHECK: F2

### B02.4
VO:   So drivers [split up]. /0.4 Half on each bridge: /0.15 [20 minutes]. /0.4 20 plus 45: /0.2 your trip takes [65].
DIR:  rate +0 | rate -2 | rate -6 | rate -4 | rate -8
SHOT: the stream divides; bridge signs settle on 20; one trip adds up to 65
KEEP: town, bridges, long_roads, cars, clock
CHECK: F2

## S03 · The shortcut                          {scene: s03_shortcut}

### B03.1
VO:   Then the city builds [a shortcut] /0.15 from [one bridge to the other]. /0.4 It takes [almost no time]!
HOLD: 0.6
DIR:  rate +2, pitch +2 | rate +0 | rate -4
SHOT: the new road drops in; a car flicks across; its sign shows 0
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F3

### B03.2
VO:   Now you can take [both bridges] /0.15 and [skip the long roads].
DIR:  rate +0 | rate -4
SHOT: one car traces bridge, shortcut, bridge; the long roads dim
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

### B03.3
VO:   Even with [the whole town] on it, /0.15 a bridge takes just [40]. /0.4 That still beats 45! /0.5 So which way [do you go?]
DIR:  rate -2 | rate -6 | rate +0 | rate -12, pitch +3
SHOT: a crowded bridge reading 40 beside a road reading 45; your car waits at the fork
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

### B03.4
VO:   You take [the shortcut]. /0.5 And so does [everyone else].
DIR:  rate +0 | rate -6, pitch -2
SHOT: your car turns onto the shortcut; the whole stream follows
KEEP: town, bridges, long_roads, shortcut, cars
CHECK: F3

## S04 · The trap                              {scene: s04_trap}

### B04.1
VO:   But [look at the bridges!]
DIR:  rate -16
SHOT: the signature "not" moment: sound and camera snap to the bridges
KEEP: town, bridges, long_roads, shortcut, cars

### B04.2
VO:   Before, each driver crossed [one]. /0.4 Now everyone crosses [both].
DIR:  rate -2 | rate -8
SHOT: the old split beside one car crossing both
KEEP: town, bridges, shortcut, cars
CHECK: F7

### B04.3
VO:   [Twice the cars!] /0.4 So 20 minutes [becomes 40].
DIR:  rate -4 | rate -10
SHOT: both bridges jam red; signs roll from 20 to 40
KEEP: town, bridges, shortcut, cars
CHECK: F3, F7

### B04.4
VO:   40 plus 40. /0.5 Your 65 minute trip /0.8 now takes [80]!
DIR:  rate -4 | rate +0 | rate -12
SHOT: the two 40s add up; the trip sign holds at 65, then rolls to 80 (best-looking frame)
KEEP: town, bridges, shortcut, cars, clock
CHECK: F3

### B04.5
VO:   So [go back]? /0.4 You'd still sit 40 on [a packed bridge], /0.15 then 45 on [the long road].
DIR:  rate -4, pitch +2 | rate -6 | rate -8
SHOT: one test car leaves the shortcut: red bridge 40, then the long road 45
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F4

### B04.6
VO:   That's [85]. Even worse! /0.4 So everyone picks what's [quickest for them], /0.3 and [everyone loses].
DIR:  rate -4 | rate +0 | rate -10
SHOT: the test car arrives last reading 85 and snaps back; the whole jam holds
KEEP: town, bridges, long_roads, shortcut, cars, clock
CHECK: F4

## S05 · One road less                         {scene: s05_sting}

### B05.1
VO:   Now [close the shortcut]. /0.7 Drivers [split up] again, /0.2 the bridges drop to 20, /0.2 and you're [back to 65]!
DIR:  rate -6 | rate +0 | rate +0 | rate -8
SHOT: barriers slam across the shortcut; bridges clear; the trip sign rolls to 65
KEEP: town, bridges, long_roads, shortcut, barriers, cars, clock
CHECK: F7

### B05.2
VO:   It's called [Braess's Paradox], /0.25 and it helps explain [42nd Street], /0.15 when it closed for Earth Day.
DIR:  rate +0 | rate +0 | rate +0
SHOT: the name over the town; the town unfolds back into the city
KEEP: street, cars, barriers
CHECK: F1, F6

### B05.3
VO:   Sometimes, the cure for traffic /0.4 is [one road less].
DIR:  rate -4 | rate -12, pitch -3
SHOT: the closed street with traffic flowing, framed as frame 0
KEEP: street, cars, barriers
CHECK: F1
