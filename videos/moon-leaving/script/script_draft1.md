# The Moon is leaving us (script, draft 1)

Click sentence: the spinning Earth drags the sea's bulge ahead of the Moon, and the bulge pulls
the Moon along.
SHOT lines say what has to be seen; the world, look and layouts are decided at Gate C.
Facts: research/facts.yaml. `/` = phrase break, `/0.7` = exact pause. `[span]` = one animation.

## S01 · Hook                                    {scene: s01_hook}

### B01.1
VO:   The Moon is leaving us. /0.5 [So what's driving it away?]
DIR:  rate -12 | rate -12, pitch +2
SHOT: frame 0: a huge Moon over the sea, already drawing back; it keeps shrinking as the question lands
KEEP: Moon, sea

## S02 · The proof                               {scene: s02_proof}

### B02.1
VO:   How do we know? /0.3 Astronauts [left mirrors up there].
DIR:  rate -6, pitch +2 | rate -8
SHOT: on the Moon's surface: a boot print and the reflector left standing
KEEP: reflector, Moon
CHECK: F2

### B02.2
VO:   Bounce a laser off one, / [time the round trip], / and you get the distance, [almost to the millimetre].
DIR:  rate -6 | rate -6 | rate -8
SHOT: a thin beam leaves Earth, hits the reflector and returns while a timer runs and stops
KEEP: Earth, Moon, beam
CHECK: F2

### B02.3
VO:   Every year, [it's nearly four centimetres more]. /0.5 About as fast as [your fingernails grow].
DIR:  rate -8 | rate -10
SHOT: the measured gap grows by a small step; beside it a fingernail grows by the same step
KEEP: gap, fingernail
CHECK: F3, F4

### B02.4
VO:   Since the first footsteps up there, /0.5 the Moon has moved [about two metres away].
DIR:  rate -8 | rate -14, pitch -2
SHOT: the boot print stays; a two-metre gap opens next to a standing person, for scale
KEEP: boot print, person, gap
CHECK: F5

## S03 · The tide                                {scene: s03_tide}

### B03.1
VO:   You might look for something [out in space]. /0.5 But the answer starts [down here].
DIR:  rate -6 | rate -12, pitch -2
SHOT: the camera searches the empty space round the Moon, then turns and drops back to Earth's sea
KEEP: Moon, Earth

### B03.2
VO:   Picture the Earth [with no land in the way]. /0.4 The Moon's gravity [pulls the sea up into a bulge], / facing the Moon.
DIR:  rate -8 | rate -10 | rate -10
SHOT: the continents sink away leaving an all-sea Earth; its water swells toward the Moon (size exaggerated)
KEEP: Earth, Moon, bulge
CHECK: F6, F10

### B03.3
VO:   There's another one [on the far side]. /0.4 Those two bulges [are the tide].
DIR:  rate -8 | rate -10
SHOT: the second bulge swells on the far side; a point on Earth rises and falls as it passes through both
KEEP: Earth, Moon, bulges
CHECK: F6

## S04 · Dragged ahead                           {scene: s04_lead}

### B04.1
VO:   But the Earth is spinning. /0.3 [It turns once a day], / while the Moon takes [about a month] to go round.
DIR:  rate -6, pitch +2 | rate -8 | rate -8
SHOT: seen from above: the Earth spins quickly while the Moon barely creeps along its path
KEEP: Earth, Moon, bulges
CHECK: F7, F16

### B04.2
VO:   So the Earth [drags the bulges along], /0.5 and the near one ends up [a little ahead of the Moon].
DIR:  rate -8 | rate -14, pitch -2
SHOT: the bulges are carried round and settle tilted; a thin line shows where straight at the Moon would be, with the near bulge ahead of it
KEEP: Earth, Moon, bulges, line
CHECK: F7

### B04.3
VO:   All that water has [a pull of its own]. /0.4 And because it's out in front, /0.3 it tugs the Moon [forward].
DIR:  rate -8 | rate -8 | rate -14, pitch -2
SHOT: a thin line of pull runs from the near bulge to the Moon, leaning forward along its path
KEEP: Moon, near bulge, pull line
CHECK: F8

### B04.4
VO:   The far bulge tugs the other way. /0.3 But it's farther off, / so [the near one wins].
DIR:  rate -6 | rate -8 | rate -10
SHOT: a weaker line from the far bulge leans backward; the near line is clearly the stronger
KEEP: Moon, bulges, two pull lines
CHECK: F8

## S05 · Why forward means away                   {scene: s05_out}

### B05.1
VO:   But why would a pull forward [send it farther away]?
DIR:  rate -10, pitch +3
SHOT: hold on the Moon with the forward pull; its path ahead is not yet drawn
KEEP: Moon, pull line

### B05.2
VO:   Picture a cannon [on a very tall mountain]. /0.4 Fire at just the right speed, / and the ball [circles the whole Earth].
DIR:  rate -8 | rate -8 | rate -8
SHOT: a cannon on a mountain on a small Earth; the ball flies all the way round in a circle
KEEP: Earth, cannon, ball path
CHECK: F15

### B05.3
VO:   Fire it a little faster, /0.6 and it [swings out higher].
DIR:  rate -8 | rate -14, pitch -2
SHOT: a second shot goes round on a longer loop that reaches clearly higher on the far side
KEEP: Earth, both paths
CHECK: F15

### B05.4
VO:   That bulge keeps giving the Moon [a tiny nudge forward], / day after day. /0.6 So the Moon [creeps outward].
DIR:  rate -8 | rate -8 | rate -16, pitch -2
SHOT: back to the Moon: small nudges along its path, each lap a touch wider, an outward spiral (exaggerated); the Moon never visibly speeds up
KEEP: Earth, Moon, bulges, spiral
CHECK: F8

## S06 · Back to the beach                        {scene: s06_end}

### B06.1
VO:   So will we lose it? /0.6 No. /0.4 The drifting would stop [while the Moon is still ours], / and the Sun is expected to [swell up long before that].
DIR:  rate -8, pitch +2 | rate -14 | rate -8 | rate -10
SHOT: the spiral slows and closes into a circle; then the Sun grows huge behind the scene
KEEP: Earth, Moon, Sun
CHECK: F13

### B06.2
VO:   So next time you watch [the tide come in], /0.6 remember: /0.3 that water is [slowly sending the Moon away].
DIR:  rate -8 | rate -10 | rate -16, pitch -2
SHOT: a beach at night, the tide running up the sand; the camera lifts to frame 0's Moon over the sea
KEEP: beach, sea, Moon
CHECK: F6, F8
