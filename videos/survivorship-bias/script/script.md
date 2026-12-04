# The planes that didn't come back — script (draft 4)

Angle 1, "Where would you put the armour?". Short-form pace (user, 2026-11-25): beat gap 0.1 s,
so scenes use hold = 0.1.
Facts: research/facts.yaml. `/` = phrase break, `/0.3` = exact pause.
Every `[span]` is one animation in the scene. The example plane has two engines.
The opening (S01, B02.1) follows the user's own wording, with the question moved up.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   This warplane made it home [with holes in its body.]
DIR:  rate -4
SHOT: frame 0: a twin-engine plane seen from above, nose up, already flying in; gold hit marks light up across it
KEEP: plane, holes

### B01.2
VO:   [Where would you add armour?]
DIR:  rate -30, pitch +2
SHOT: a single armour plate appears over the plane, looking for a place to land
KEEP: plane, holes, armour plate

### B01.3
VO:   It's heavy, / so you [can't put it everywhere.]
DIR:  rate -14 | rate -14
SHOT: copies of the plate try to cover the whole plane; the plane sags and all but one plate fall away
KEEP: plane, holes, armour plate

## S02 · The catch                             {scene: s02_catch}

### B02.1
VO:   [Where the holes are,] right? /0.8 [Wrong.]
DIR:  rate -2, pitch +3 | rate -10, pitch -5
SHOT: the plate drops toward the densest cluster of holes; on "Wrong" it stops dead and is knocked away; hold
KEEP: plane, holes, armour plate

### B02.2
VO:   You're only seeing the planes /0.1 [that came back.]
DIR:  rate +0 | rate -4, pitch -2
SHOT: the camera pulls back to a runway of returned planes with empty places among them
KEEP: returned planes, empty places

## S03 · Wald's example                        {scene: s03_example}

### B03.1
VO:   In 1943, the mathematician [Abraham Wald] worked on this puzzle.
DIR:  rate +0
SHOT: Wald's photo and name arrive beside one returned plane
KEEP: Wald, plane
CHECK: F1, F2, F3
MEDIA: photo of Abraham Wald (Wikimedia Commons; licence to be confirmed before Gate C)

### B03.2
VO:   In one of his examples, / [400 planes] fly a mission.
DIR:  rate +0 | rate +0
SHOT: 400 small planes fill a grid and take off together; a small "example numbers" label stays on screen
KEEP: fleet grid, example label
CHECK: F4

### B03.3
VO:   [359 come back.] /0.2 [41 don't.]
DIR:  rate -2 | rate -8, pitch -3
SHOT: 359 return to the grid; 41 places stay empty and are outlined
KEEP: fleet grid, example label
CHECK: F4

## S04 · The gap                               {scene: s04_gap}

### B04.1
VO:   The survivors carry [202 hits].
DIR:  rate -2
SHOT: all hits from the returned planes gather onto one large plane; counter reads 202
KEEP: big plane, hits, counter, example label
CHECK: F5

### B04.2
VO:   If hits land at random, / [bigger parts] should catch more of them.
DIR:  rate -20 | rate -20
SHOT: evenly scattered marks rain on the outline; the larger parts visibly collect more
KEEP: big plane, hits, example label
CHECK: F6

### B04.3
VO:   The engines are [over a quarter] of the target. /0.1 So expect [about 54] hits there.
DIR:  rate +0 | rate -2
SHOT: the two engines light up with their share of the area; 54 ghost marks appear on them
KEEP: big plane, engines, expected count, example label
CHECK: F6, F7

### B04.4
VO:   The survivors show /0.25 [only 39.]
DIR:  rate +0 | rate -10, pitch -4
SHOT: ghost marks fall away until 39 remain; counter 54 → 39; hold
KEEP: big plane, engines, counts, example label
CHECK: F6

## S05 · Where they went                       {scene: s05_lost}

### B05.1
VO:   Why so few? /0.2 Many planes hit in the engine [never made it back.]
DIR:  rate +0, pitch +3 | rate +0
SHOT: the view returns to the fleet; ghost planes fade into the empty places, many with a lit engine (no hit count shown)
KEEP: ghost planes, engine marks, example label
CHECK: F8

### B05.2
VO:   By Wald's estimate here, / one engine hit downs a plane [about 2 times in 5.]
DIR:  rate +0 | rate -4
SHOT: five planes take one engine hit each; two drop away
KEEP: five planes, ratio, example label
CHECK: F8

### B05.3
VO:   A hit to the fuselage? /0.2 [About 1 in 20.]
DIR:  rate -2, pitch +2 | rate -8
SHOT: twenty planes take one fuselage hit each; one drops away
KEEP: twenty planes, ratio, example label
CHECK: F8

## S06 · Armour the gap                        {scene: s06_armour}

### B06.1
VO:   So armour /0.15 [the engines], /0.15 right where the survivors show [too few holes.]
DIR:  rate -4 | rate -6, pitch -3 | rate +0
SHOT: the armour plate splits in two and lands on the engines, on the word "engines"
KEEP: big plane, armour on engines
CHECK: F10, F13

## S07 · Your feed                             {scene: s07_feed}

### B07.1
VO:   It's called [survivorship bias], / and it's all over your feed.
DIR:  rate +0 | rate -6
SHOT: the term writes in the top region; the armoured plane shrinks into a phone screen
KEEP: term, phone
CHECK: F12

### B07.2
VO:   A millionaire swears by [waking up at 4 AM.]
DIR:  rate -10
SHOT: on the phone, one bright success video: a gold figure beside an alarm clock reading 4:00 (our own drawing, no real person)
KEEP: phone, success card

### B07.3
VO:   But how many people did the same / [and went broke?]
DIR:  rate -10 | rate -14, pitch +2
SHOT: the camera pulls back to a wall of identical 4:00 alarm cards, one lit and the rest going dark
KEEP: card wall

### B07.4
VO:   [Nobody] invites them on a podcast.
DIR:  rate -18, pitch -3
SHOT: a microphone lowers to the one lit card only; the dark cards become empty plane places; the camera closes on one returning plane until the frame matches frame 0 (loop)
KEEP: plane, holes
