# Why Airplane Wings Really Lift — script (draft 1)

Angle 1: The Myth-Busting Wind Tunnel.
`/` = phrase break (0.12 s), `/0.25` = exact pause.
Facts: research/facts.yaml (F1–F6). Every `[span]` is one animation in the scene.

## S01 · Hook                                  {scene: s01_hook}

### B01.1
VO:   The [reason you were taught] airplanes fly /0.15 is [completely wrong].
DIR:  rate +4, pitch +2 | rate -8, pitch -3
SHOT: frame 0: 3D aircraft wing slicing through glowing wind-tunnel streamlines; dashed "longer path" arc snaps and fades red
KEEP: wing, airstream
CHECK: F1

### B02.1
VO:   [In school], you probably heard the race story—/0.2 air splits at the front of a wing, /0.15 and the top air has to [race to meet the bottom air] at the back.
DIR:  rate -8 | rate -12 | rate -12
SHOT: wing cross-section; two paired air pulses (gold top, cyan bottom) split at the leading edge, with a dashed finish line at the tail
KEEP: wing, pulses
CHECK: F1

### B02.2
VO:   [Sounds neat]. /0.25 [Except it doesn't happen.]
DIR:  rate +2, pitch +2 | rate -10, pitch -3
SHOT: equal-transit ghost pulses freeze and shatter as a bold red cross marks the finish-line myth
KEEP: wing
CHECK: F1

### B01.2
VO:   If that were true, /0.25 [how do flat paper planes fly]? / How do [jets fly upside down]?
DIR:  rate +2 | rate -2, pitch +2 | rate -6, pitch +3
SHOT: quick split-flash: a flat paper plane glides past, then a stunt jet rolls 180 degrees inverted and holds level flight
KEEP: stunt_plane
CHECK: F2, F5

## S02 · Bust the Race                         {scene: s02_myth}

### B02.3
VO:   Watch what [actually happens] in a wind tunnel.
DIR:  rate -16, pitch +1
SHOT: wind-tunnel smoke rakes turn on cleanly in 3D, feeding crisp glowing streamlines onto the leading edge
KEEP: wing, streamlines

### B02.4
VO:   [Air over the top doesn't wait to catch up.] /0.25 It [rockets past the tail] long before the bottom air gets there.
DIR:  rate -6 | rate -8, pitch -2
SHOT: gold top pulse accelerates sharply over the upper curve and clears the trailing edge well ahead of the cyan bottom pulse
KEEP: wing, streamlines, pulses
CHECK: F1

## S03 · Deflecting the Air                    {scene: s03_deflect}

### B03.1
VO:   [So what actually holds a plane up]? /0.35 [Look at the tilt of the wing.]
DIR:  rate -14, pitch +3 | rate -16, pitch -1
SHOT: camera pulls back slightly; wing pitches up to a clear positive angle of attack against the oncoming flow
KEEP: wing, streamlines
CHECK: F2, F3

### B03.2
VO:   As the wing slices forward, / [both its curved top] and its [angled bottom] / [bend a giant river of air downward].
DIR:  rate +2 | rate +0 | rate -4, pitch -2
SHOT: upper and lower streamlines hug the wing and curve smoothly downward behind the trailing edge as a broad downwash sheet
KEEP: wing, streamlines, downwash
CHECK: F3

### B03.3
VO:   Think of [paddling a boat]—/ [push water backward], / and the [water pushes you forward].
DIR:  rate -2 | rate -2 | rate -4, pitch +1
SHOT: brief inset/morph of a boat paddle sweeping water backward as a reaction arrow pushes the boat forward
KEEP: downwash
CHECK: F3

### B03.4
VO:   [Same physics here.] /0.2 [Push air down], / and the [air pushes the wing up].
DIR:  rate -4, pitch -1 | rate -4, pitch -2 | rate -6, pitch +2
SHOT: snaps back to the wing; downward momentum arrows pulse in the wake and a bold upward gold Lift arrow rises out of the wing
KEEP: wing, downwash, lift_arrow
CHECK: F3

### B03.5
VO:   [Curving that flow] also speeds up the air on top—/ [dropping the pressure above] while [higher pressure pushes from below].
DIR:  rate +2 | rate -2, pitch +1 | rate -4, pitch -2
SHOT: cool low-pressure glow forms above the wing while warm high-pressure glow pushes upward beneath it
KEEP: wing, pressure_glow, lift_arrow
CHECK: F4

### B03.6
VO:   Even a [tiny single-engine plane] / has to throw [over three tons of air] at the ground / [every single second].
DIR:  rate +2 | rate -4, pitch -2 | rate -8, pitch -2
SHOT: camera widens to a small Cessna flying over clouds with a massive downward plume of deflected air streaming behind its wings
KEEP: cessna, downwash
CHECK: F6

## S04 · Upside Down & Sting                   {scene: s04_inverted}

### B04.1
VO:   And [that's why a flat paper airplane] flies—/ [no curved top needed].
DIR:  rate +2 | rate -4, pitch -2
SHOT: flat folded paper airplane glides through the stream, tilted up slightly, bending air downward
KEEP: paper_plane, streamlines
CHECK: F2

### B04.2
VO:   [Flip a stunt plane upside down]? /0.2 The pilot just [tilts the nose up] into the wind.
DIR:  rate +0, pitch +3 | rate -4, pitch -1
SHOT: cambered wing flips 180 degrees upside down, then pitches its leading edge upward into the oncoming airflow
KEEP: wing, streamlines
CHECK: F5

### B04.3
VO:   The [inverted wing still bends air downward], /0.2 so [lift still points up].
DIR:  rate -2 | rate -6, pitch +2
SHOT: inverted wing deflects the glowing airstream downward and the gold upward Lift arrow locks back on
KEEP: wing, streamlines, downwash, lift_arrow
CHECK: F5

### B04.4
VO:   [Not a race across the top]—/0.25 just a [tilted wing] throwing air at the ground.
DIR:  rate -4 | rate -8, pitch -2
SHOT: wing rolls upright back into the hook's wind-tunnel pose, smoothly looping to frame 0
KEEP: wing, airstream
CHECK: F1, F3
