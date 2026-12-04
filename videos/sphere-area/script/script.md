# Why a sphere's area is 4πr² — script (draft 1)

Target ~60 s at 165 wpm, payoff slower. Written forms (4πr², 2πr) are what the captions show;
`lexicon.yaml` says how to speak them. `/` = phrase break (own prosody), `/0.3` = exact pause.
Facts: research/facts.yaml (F1–F5). Every `[span]` is one animation in the scene.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   [This ball] needs exactly as much paint / as [the side of this can].
DIR:  rate +6 | rate +2, pitch -2
SHOT: frame 0: gold ball already falling into the glass can; lands on "ball"; can's side tints teal on "side of this can"
KEEP: ball, can
CHECK: F3

### B01.2
VO:   Not roughly. /0.15 [Exactly.] /0.3 It's why a sphere's area is [4πr²].
DIR:  rate +4 | rate -6, pitch -3 | rate +0
SHOT: "=" pulses between ball and can; 4πr² writes in the top region
KEEP: ball, can, formula
CHECK: F3

### B01.3
VO:   But why would a [ball] match a [can]?
DIR:  rate -12, pitch +3
SHOT: ball glows, then can glows (one focus at a time)
KEEP: ball, can, formula

## S02 · Slice it                               {scene: s02_slices}

### B02.1
VO:   Slice both [with two parallel cuts].
DIR:  rate +4
SHOT: two thin translucent slabs slide in from the right and cut ball and can at the same heights
KEEP: ball, can, slabs

### B02.2
VO:   The [band on the ball] / and the [band on the can] / have [the same area].
DIR:  rate -6 | rate -6 | rate -10, pitch -2
SHOT: sphere band (gold, glowing) and can band (teal) light up; two equal area counters tick up together
KEEP: ball, can, slabs, counters
CHECK: F1

### B02.3
VO:   Move the cuts [anywhere]. /0.15 [Still equal.]
DIR:  rate +6 | rate -2
SHOT: slabs glide down; counters change together and stay equal
KEEP: ball, can, slabs, counters
CHECK: F1

### B02.4
VO:   Even [up near the top], / where the ball's band looks so much smaller.
DIR:  rate +4 | rate +0, pitch +2
SHOT: slabs rise to the pole; ball band is a small cap-ring next to a full-width can band; counters still equal
KEEP: ball, can, slabs, counters
CHECK: F1

## S03 · Why they match                          {scene: s03_why}

### B03.1
VO:   [Look from the side.] /0.2 Up here, the band's circle is [shorter], / but the band is [tilted], / so it's [wider].
DIR:  rate +2 | rate +2 | rate +2 | rate -2
SHOT: one camera move to side-on, then flat 2D cross-section; band radius shrinks (arrow), band slant shown, slant width grows (arrow)
KEEP: ball outline, can outline, band
CHECK: F2

### B03.2
VO:   [Shorter] by some factor, / [wider] by the very same factor. /0.2 [They cancel.]
DIR:  rate +2 | rate +2 | rate -8, pitch -3
SHOT: "× cos θ" and "÷ cos θ" labels; they slide together and vanish
KEEP: ball outline, can outline, band
CHECK: F2

## S04 · Add it up                               {scene: s04_payoff}

### B04.1
VO:   [So every slice of the ball] / matches a slice of the can. /0.2 [Add them all up], / and the ball's skin equals [the can's side].
DIR:  rate -4 | rate -4 | rate -4 | rate -8
SHOT: back to 3D; bands stack up the can bottom to top (ticks); the can's side fills teal
KEEP: ball, can
CHECK: F3

### B04.2
VO:   [Unroll it]: / a rectangle, / [2πr] around / and [2r] tall.
DIR:  rate +0 | rate -2 | rate -6 | rate -6
SHOT: the can's side peels off and unrolls into a flat rectangle; braces 2πr (width) and 2r (height)
KEEP: rectangle, braces
CHECK: F3

### B04.3
VO:   [2πr × 2r] /0.3 is [4πr²].
DIR:  rate -10, pitch -2 | rate -14, pitch -4
SHOT: braces' labels fly into the equation 2πr · 2r → 4πr²; formula joins the one at the top; music lift
KEEP: rectangle, formula
CHECK: F3

## S05 · Sting                                   {scene: s05_sting}

### B05.1
VO:   [Archimedes reportedly asked for a ball in a can] on his tomb. /0.25 [This one.]
DIR:  rate +2 | rate -6, pitch -3
SHOT: rectangle rolls back into the can; ball drops in and settles: the last frame matches frame 0 (loop)
KEEP: ball, can
CHECK: F5
