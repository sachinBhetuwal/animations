# How GPS finds you with four satellites (script, draft 2)

Angle 1 (Gate A): "The fourth satellite is a clock". Target ~120 s (cap 170 s).
`/` = phrase break, `/0.3` = exact pause. Facts: research/facts.yaml. Every `[span]` is one
animation. Never say "triangulation" or "quartz". Earth, orbits and spheres at true proportions
(world.py); satellites drawn at icon size; the camera moves, geometry never rescales.

## S01 · Hook                                   {scene: s01_hook}

### B01.1
VO:   [Three satellites] should be enough / to find you anywhere on Earth. /0.35 [Your phone uses four.]
DIR:  rate +2 | rate +0 | rate -8, pitch -2
SHOT: frame 0 already moving: camera falling from orbit toward a blue dot on Earth's evening side (city lights, sunset terminator); three satellites glint above, three signal wavefronts race down; on "four" a fourth, gold satellite flares into view
KEEP: earth, sats, you
CHECK: C2

### B01.2
VO:   And the fourth one / isn't there for [where] you are. /0.5 It's there for [when].
DIR:  rate -6 | rate -10 | rate -18, pitch -3
SHOT: "WHERE?" in TOP over the pulsing dot; dead pause; "WHERE?" slides aside and "WHEN?" lands in gold with a clock tick as the gold satellite's wavefront hits the dot
KEEP: earth, sats, you
CHECK: C2, C4

## S02 · Flying clocks                          {scene: s02_clocks}

### B02.1
VO:   Up there, / about thirty GPS satellites / circle the Earth, / [twenty thousand kilometres up].
DIR:  rate +0 | rate +0 | rate +0 | rate -6
SHOT: camera pulls far back: Earth at true size, six orbital rings at true radius (4.2 Earth radii), satellites gliding; an altitude bar "20,200 km" from the surface to one satellite
KEEP: earth, orbits, sats
CHECK: G1

### B02.2
VO:   Each one carries [atomic clocks], / and broadcasts two things, / over and over: / [what time it is], / and [where it is].
DIR:  rate +0 | rate +0 | rate +4 | rate -4 | rate -6
SHOT: push in on one satellite (our 3D model: gold-foil body, blue wings, antenna cluster facing Earth); a steady clock dial blooms beside it; a wavefront leaves it carrying two tags: a timestamp and its orbit arc
KEEP: earth, sats, hero sat, clock, pulse
CHECK: G2

### B02.3
VO:   Your phone never talks back. /0.25 [It only listens.]
DIR:  rate +0 | rate -10, pitch -2
SHOT: wavefronts wash over the blue dot; nothing goes back up
KEEP: earth, hero sat, pulse, you
CHECK: G4

## S03 · Time is distance                       {scene: s03_sphere}

### B03.1
VO:   The signal moves at [the speed of light], / but twenty thousand kilometres / still takes [about 70 milliseconds].
DIR:  rate +0 | rate +0 | rate -6
SHOT: one wavefront leaves the hero satellite as a growing sphere; a stopwatch in TOP counts 0 → 69 ms as it travels; it touches the dot
KEEP: earth, hero sat, you, wavefront, stopwatch
CHECK: G3

### B03.2
VO:   Your phone compares [when the signal left] / with [when it arrived]. /0.25 That delay, / times the speed of light, / is [your distance].
DIR:  rate +0 | rate +0 | rate +0 | rate +0 | rate -10
SHOT: two timestamps (sent / arrived) stack in TOP and subtract; "× speed of light"; the result "20,765 km" lands on a glowing line from satellite to dot
KEEP: earth, hero sat, you, signal line, distance
CHECK: C1

### B03.3
VO:   But a distance / doesn't tell you which way. /0.35 You could be [anywhere on this sphere].
DIR:  rate -6 | rate -6 | rate -14
SHOT: the line sweeps around the satellite; the wavefront freezes as a translucent sphere at that radius, bigger than Earth, slicing through it; the camera pulls back to fit it
KEEP: earth, hero sat, sphere 1
CHECK: C3

## S04 · Where spheres meet                     {scene: s04_meet}

### B04.1
VO:   Add a [second satellite]. /0.2 Two spheres meet / in [a circle].
DIR:  rate +0 | rate +0 | rate -6
SHOT: second satellite and its sphere (its own colour); where the shells cross, a glowing ring traces around
KEEP: earth, sats 1-2, spheres 1-2, circle
CHECK: C3

### B04.2
VO:   A [third sphere] / cuts that circle / at just [two points].
DIR:  rate +0 | rate +0 | rate -8
SHOT: third satellite and sphere; the ring is cut, two bright points flare: one on Earth's surface, one far out in space
KEEP: earth, sats 1-3, spheres 1-3, two points
CHECK: C3

### B04.3
VO:   One is out in space. /0.45 [The other one is you.]
DIR:  rate -10 | rate -20, pitch -2
SHOT: the space point dims; camera dives to the surface point; the blue dot lands on it
KEEP: earth, sats 1-3, spheres 1-3, you
CHECK: C3

### B04.4
VO:   Three satellites, / done. /0.6 [Except for one tiny problem.]
DIR:  rate +0 | rate -6 | rate -10, pitch -3
SHOT: everything holds still (music cuts); on "problem" the dot flickers and the three rims shiver
KEEP: earth, sats 1-3, spheres 1-3, you

## S05 · The cheap clock                        {scene: s05_clock}

### B05.1
VO:   All of this runs on timing. /0.2 The satellites have [atomic clocks]. /0.3 [Your phone doesn't.]
DIR:  rate +0 | rate +0 | rate -10, pitch -2
SHOT: two dials in TOP: the satellite's steady atomic dial (gold) and, on "doesn't", the phone's cheap dial beside it, its hand wobbling and drifting
KEEP: earth, spheres 1-3, you, sat clock, phone clock
CHECK: C2

### B05.2
VO:   Light covers [three hundred metres] / in a millionth of a second. /0.3 So if your clock is off by just that much, / [every sphere is the wrong size].
DIR:  rate +0 | rate +0 | rate +0 | rate -8
SHOT: a 300 m scale bar on the ground by the dot, "1 µs"; then the phone dial jumps and all three spheres swell by the same amount at once
KEEP: earth, spheres 1-3, you, phone clock
CHECK: C1

### B05.3
VO:   Three wrong spheres still meet somewhere. /0.3 [Just not where you are.] /0.35 And with only three, / your phone [can't even tell].
DIR:  rate +0 | rate -8 | rate +0 | rate -10, pitch -2
SHOT: the three swollen shells cross at a new point away from the true dot (a ghost ring stays on the true spot); the false point glows and gets a confident check mark: the error is invisible
KEEP: earth, spheres 1-3, you (ghost), false point
CHECK: C4

## S06 · The fourth satellite                   {scene: s06_fourth}

### B06.1
VO:   That's what [the fourth satellite] is for.
DIR:  rate -14
SHOT: the gold satellite rises over the limb; its sphere swells in
KEEP: earth, sats 1-4, spheres 1-4
CHECK: C2

### B06.2
VO:   Now the four spheres [don't quite meet]. /0.3 That little gap / is your clock error, / [made visible].
DIR:  rate +0 | rate +0 | rate +0 | rate -10
SHOT: close on the false point: the gold shell passes beside it; the gap between them glows red; the check mark flips to a red question mark
KEEP: earth, spheres 1-4, gap, phone clock
CHECK: C4

### B06.3
VO:   So your phone [nudges its clock], / and every sphere [shrinks together], / until all four meet / [in one point].
DIR:  rate +0 | rate -4 | rate -8 | rate -14, pitch -3
SHOT: the phone dial turns back; all four shells shrink by the same amount in lockstep, the gap closes; silence; on "one point" they lock: the true point flares, the blue dot drops into it
KEEP: earth, spheres 1-4, you, phone clock
CHECK: C4

### B06.4
VO:   Four unknowns: / [three for where you are], / [one for the time]. /0.3 Four satellites.
DIR:  rate +0 | rate +0 | rate -6 | rate -10, pitch -2
SHOT: TOP: "x y z" light up as three axes flick through the dot, then "t" joins in gold on the clock; four satellite chips line up under them
KEEP: earth, spheres 1-4, you, formula x y z t
CHECK: C2

### B06.5
VO:   And the bonus? /0.25 Your cheap clock now keeps [atomic time], / borrowed from space. /0.2 Cell networks, / power grids and banks / [run on exactly this].
DIR:  rate +4, pitch +2 | rate +0 | rate -6 | rate +0 | rate +0 | rate -4
SHOT: the phone's wobbly dial locks onto the gold atomic dial; both tick together; pull back: lines of light link cities on the night side (cell towers, grids) to the sky
KEEP: earth, you, phone clock, sat clock
CHECK: C2

## S07 · Einstein's correction                  {scene: s07_einstein}

### B07.1
VO:   One last twist. /0.3 Up there, / [weaker gravity] makes the satellite clocks run fast, / and [their speed] makes them run slow.
DIR:  rate +0 | rate +0 | rate +0 | rate +0
SHOT: pull back to orbit; beside the hero satellite: "+45 µs / day" rises (gravity), then "−7 µs / day" (speed)
KEEP: earth, hero sat, sat clock, two readouts
CHECK: C5

### B07.2
VO:   Together, / about [thirty-eight millionths of a second] a day. /0.3 Left alone, / that's [over ten kilometres of error], / piling up every single day.
DIR:  rate +0 | rate -4 | rate +0 | rate +0 | rate -8
SHOT: the readouts merge into "+38 µs / day"; the hero satellite's sphere creeps outward day by day while a counter climbs "11 km"
KEEP: earth, hero sat, sat clock, net readout
CHECK: C5, C6

### B07.3
VO:   So before launch, / engineers set those clocks [slightly slow]. /0.35 [Einstein, in your pocket.]
DIR:  rate +0 | rate +0 | rate -12, pitch -3
MEDIA: photo of Albert Einstein (Wikimedia Commons, public domain)
SHOT: "10.23 MHz" ticks down to "10.22999999543 MHz" by the satellite; on "Einstein" a photo card of Einstein slides into TOP while the camera falls back toward the blue dot
KEEP: earth, sats, you
CHECK: C5

## S08 · Sting                                  {scene: s08_sting}

### B08.1
VO:   Three satellites for where. /0.3 [One for when.]
DIR:  rate -4 | rate -14, pitch -3
SHOT: three wavefronts strike the dot, then the gold one with a clock tick; the camera rises back to the opening framing (frame 0)
KEEP: earth, sats, you
CHECK: C2
