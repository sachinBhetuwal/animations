# If the apple falls, does the Moon fall too? — script (draft 4)

General audience, ~91 s spoken + ~15 s of silent holds ≈ 105 s. Draft 1 (2:21, radii /
60 × 60 / millimetres / Principia) was rejected as too long and too detailed; draft 2 (72 s)
approved in spirit, then S03 expanded on why the Moon doesn't fall straight down. Draft 4
(2026-11-25) rewrote B04.2 and B04.5-B04.7: the old "numbers match" payoff was an artifact of picking
1 s vs 1 min (60 × 60 = 3,600 cancels the 3,600× weaker pull) and read as a coincidence; now the
VO says why the Moon needs a minute.
`/` = phrase break, `/0.3` = exact pause. Facts: research/facts.yaml.
Every `[span]` is one animation in the scene.

`NOTE: HOLD <s> after — <what plays>` marks a silent hold AFTER the beat's voice: picture and
music only. Rough lengths: the storyboard designs what fills each hold, the animatic (Gate D)
sets the final length, the scene code adds it (no re-voicing). Mid-sentence holds are split
into two beats; the voice still records each section in one take.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   Can you [answer this]?
DIR:  rate +2, pitch -2
SHOT: frame 0: night orchard, full Moon high in the tall frame; an apple is already falling (slow motion) from its branch
KEEP: tree, apple, moon

### B01.2
VO:   If the [apple falls], /0.3 does [the Moon] fall too?
DIR:  rate -6 | rate -14, pitch +3
SHOT: the apple's fall line glows; camera rises up the frame from the apple to the Moon
KEEP: tree, apple, moon
CHECK: H3
NOTE: HOLD 1.5 after — camera finishes its rise and settles on the Moon; silent, music can drop out

## S02 · The apple                             {scene: s02_apple}

### B02.1
VO:   About 360 years ago, [Newton] asked exactly that, / [on his family farm], / watching [a falling apple].
DIR:  rate -4 | rate -6
SHOT: Newton portrait fades in over the farm at dusk; cut to an apple dropping from the tree
KEEP: portrait, tree, apple
CHECK: H1, H2
MEDIA: portrait of Isaac Newton, Godfrey Kneller 1689 (Wikimedia Commons, public domain)

### B02.2
VO:   And no, /0.5 it didn't [hit him on the head].
DIR:  rate -12 | rate -20
SHOT: a cartoon apple bonks a cartoon head; the gag freezes and gets crossed out
KEEP: tree, apple
CHECK: H4

### B02.3
VO:   The Earth pulls the apple down. /0.2 But [how high does that pull reach]? /0.25 [The treetop?] /0.2 [The clouds?] /0.4 [The Moon?]
DIR:  rate -4 | rate -6 | rate -8 | rate -8 | rate -14, pitch +3
SHOT: pull arrow on the apple; camera climbs: treetop, clouds, then the Moon fills the top of the frame
KEEP: tree, apple, moon
CHECK: H3
NOTE: HOLD 1.0 after — the Moon fills the frame, silent

## S03 · Falling and missing                   {scene: s03_throw}

### B03.1
VO:   But if the Moon is falling, /0.4 [why doesn't it ever hit us?]
DIR:  rate -10 | rate -20, pitch +3
SHOT: wide: Earth at the bottom of the frame, Moon above; Moon twitches toward Earth, stops
KEEP: earth, moon
NOTE: HOLD 1.0 after — let the question sit; music drops out

### B03.2
VO:   Put a cannon [on top of a very tall mountain].
DIR:  rate -6
SHOT: a very tall mountain grows up out of the Earth's top; an iron cannon rolls onto the summit, barrel level, aimed along the ground
KEEP: earth, mountain, cannon
CHECK: M6
NOTE: Newton wrote of throwing a stone; the VO never says Newton used a cannon (facts M6).

### B03.3
VO:   [Fire.]
DIR:  rate -10, pitch -2
SHOT: on "Fire": muzzle flash, smoke puff, recoil; the ball leaves the barrel
KEEP: earth, mountain, cannon, ball
CHECK: M6
NOTE: HOLD 1.8 after — no voice: BOOM; the ball arcs down (cyan trail) and lands near the mountain with a thud and a dust puff

### B03.4
VO:   It falls back [to the ground].
DIR:  rate -8
SHOT: the landing mark pulses; the first arc stays, dimmed
KEEP: earth, mountain, cannon, arcs
CHECK: M6

### B03.5
VO:   [Fire it faster.]
DIR:  rate -8
SHOT: on "faster": a bigger flash, more smoke, stronger recoil
KEEP: earth, mountain, cannon, arcs, ball
CHECK: M6
NOTE: HOLD 2.2 after — no voice: louder BOOM; the second ball flies a longer arc and lands much farther round the Earth (thud)

### B03.6
VO:   It lands [farther away].
DIR:  rate -8
SHOT: the second landing mark pulses beyond the first
KEEP: earth, mountain, cannon, arcs
CHECK: M6

### B03.7
VO:   Now fire it [really fast].
DIR:  rate -8, pitch +2
SHOT: camera pulls back to the whole Earth; the biggest flash; the third ball leaves
KEEP: earth, mountain, cannon, arcs, ball
CHECK: M6
NOTE: HOLD 3.0 after — no voice: the ball flies on and on; the ground curves away beneath it; it passes the landing marks, rounds the far side of the Earth and keeps going

### B03.8
VO:   The round Earth [curves away beneath it]. /0.3 [It falls all the way around.]
DIR:  rate -6 | rate -12, pitch -2
SHOT: the ground's curve glows under the path; the path closes into a full circle on "around"; the ball whips past the cannon
KEEP: earth, mountain, cannon, orbit, ball
CHECK: M5, M6

### B03.9
VO:   That's [the Moon]. /0.2 It's always falling toward us. /0.2 But it's also [racing sideways], / about [a kilometre every second].
DIR:  rate -8, pitch -2 | rate -6 | rate -6 | rate -8
SHOT: the circle widens into the Moon's orbit; a falling arrow toward Earth, then a long sideways arrow along the path
KEEP: earth, moon, orbit, arrows
CHECK: M5

### B03.10
VO:   If it ever stopped, / it would [fall straight down] / and [crash into Earth].
DIR:  rate -6 | rate -8 | rate -10, pitch -2
SHOT: ghost demo: the sideways arrow vanishes, a ghost Moon drops straight down toward Earth and flashes at the surface
KEEP: earth, moon, orbit
CHECK: M5
NOTE: HOLD 1.5 after — impact flash, then the ghost rewinds back up to the real Moon

### B03.11
VO:   But it never stops. /0.2 So every moment, it moves [forward], / and falls [a little]. /0.3 [Forward, and down.] /0.2 [Forward, and down.] /0.3 That makes [a circle].
DIR:  rate -6 | rate -6 | rate -8 | rate -10 | rate -10 | rate -12, pitch -2
SHOT: step diagram on the orbit: a straight forward step (dashed) then a small drop back onto the circle; repeat twice
KEEP: earth, moon, orbit
CHECK: M5
NOTE: HOLD 1.5 after — the steps get smaller and faster until they blur into the smooth orbit

### B03.12
VO:   It keeps falling, /0.2 and [it keeps missing].
DIR:  rate -8 | rate -14, pitch -3
SHOT: Moon glides around the full orbit once; arrows fade
KEEP: earth, moon, orbit
CHECK: M5

## S04 · Same pull                             {scene: s04_check}

### B04.1
VO:   But is it [the same pull] as the apple's? /0.3 Newton [checked].
DIR:  rate -6 | rate -10
SHOT: apple (bottom) and Moon (top) both glow; a line of the pull joins them
KEEP: earth, moon, apple
NOTE: HOLD 1.0 after — anticipation before the payoff; music pulls back

### B04.2
VO:   The Moon is sixty times farther away, / so Earth's pull up there is [3,600 times weaker].
DIR:  rate -6 | rate -8
SHOT: a fat pull arrow at the apple; the same arrow at the Moon shrinks to a thread
KEEP: earth, moon, apple, arrows
CHECK: M1, M2

### B04.3
VO:   So in [one second],
DIR:  rate -6
SHOT: split tall frame; left panel: apple with a 1-second clock
KEEP: apple panel, moon panel
CHECK: M3
NOTE: HOLD 0.15 after — mid-sentence: run straight on into B04.4 (the apple falls under the voice)

### B04.4
VO:   the apple falls [about five metres].
DIR:  rate -8
SHOT: a 5 m mark draws beside the landed apple
KEEP: apple panel, moon panel
CHECK: M3

### B04.5
VO:   A pull that weak is slow. /0.2 The Moon needs [sixty times longer]: / [one whole minute],
DIR:  rate -6 | rate -8 | rate -8
SHOT: right panel: Moon with a 1-minute clock beside a straight dashed line
KEEP: apple panel, moon panel
CHECK: M3
NOTE: 3,600 times weaker pull -> 60 times longer (fall grows with time squared, 60 x 60 = 3,600); the VO never says "squared".
NOTE: HOLD 0.15 after — mid-sentence: run straight on into B04.6 (the Moon drops under the voice)

### B04.6
VO:   to fall [the same five metres].
DIR:  rate -12, pitch -2
SHOT: the Moon's drop marks 5 m, level with the apple's mark
KEEP: apple panel, moon panel
CHECK: M3

### B04.7
VO:   [That's what Newton's sum predicted.] /0.3 [Same law.] /0.2 From the apple, [all the way to the Moon].
DIR:  rate -10 | rate -14, pitch -3 | rate -8
SHOT: the two 5 m marks join into one line across both panels; music lift; panels merge back into one tall frame, apple to Moon
KEEP: apple, moon, line
CHECK: M3
NOTE: HOLD 1.5 after — a held breath on the joined line before the ending

## S05 · Sting                                 {scene: s05_sting}

### B05.1
VO:   [That's gravity.] /0.3 The apple falls. /0.25 [The Moon falls too.] /0.4 [It just never lands.]
DIR:  rate -8, pitch -2 | rate -6 | rate -10 | rate -14, pitch -3
SHOT: orchard at night again; apple back on its branch, Moon drifting along its orbit; last frame matches frame 0 (loop)
KEEP: tree, apple, moon
CHECK: M5
