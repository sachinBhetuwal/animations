# Perlin noise: how Minecraft makes mountains (script, draft 1)

Angle 2 (Gate A): build a mountain in four layers. No hard length cap (≤ 180 s); aim ~2 min.
Written forms (1.18, Y 256) are what captions show; `lexicon.yaml` says how to speak them.
`/` = phrase break, `/0.3` = exact pause. Facts: research/facts.yaml. Every `[span]` is one
animation. Scope: Java Edition; our own blocky look, no game textures or UI.

## S01 · Hook                                   {scene: s01_hook}

### B01.1
VO:   [This mountain] is one simple idea, / [stacked four times].
DIR:  rate +4 | rate -4, pitch -2
SHOT: frame 0: a flat blocky plain already rising; four quick pulses, each adds a layer of detail until a craggy blocky peak stands centre frame
KEEP: terrain
CHECK: P6

### B01.2
VO:   It's the same trick / that gives Minecraft its mountains. /0.2 [So what is it?]
DIR:  rate +2 | rate +0 | rate -10, pitch +3
SHOT: camera eases around the peak; on the question the terrain freezes and a side-on profile line traces its skyline
KEEP: terrain, skyline

## S02 · Random isn't enough                    {scene: s02_random}

### B02.1
VO:   Let's build one. /0.2 Give [every column a random height].
DIR:  rate +0 | rate -2
SHOT: flatten to a 2D side view: a row of block columns; each column jumps to a random height
KEEP: columns

### B02.2
VO:   You get [spiky static], / not hills.
DIR:  rate +0 | rate -6, pitch -2
SHOT: the columns jitter into a jagged comb; a red "✗" briefly
KEEP: columns

### B02.3
VO:   Real ground is smoother. /0.15 [Neighbours have similar heights.]
DIR:  rate +2 | rate -2
SHOT: two neighbouring columns highlight; the comb relaxes toward a gentle line (preview)
KEEP: columns

## S03 · Gradient noise                         {scene: s03_gradient}

### B03.1
VO:   In 1983, / after working on the movie Tron, / [Ken Perlin] found a better recipe.
DIR:  rate +2 | rate +2 | rate -2
MEDIA: photo of Ken Perlin (assets\media\perlin_portrait.png, Official GDC, CC BY 2.0)
SHOT: columns fade; name card "Ken Perlin · 1983" slides in small at the top (text only, no likeness)
KEEP: name card
CHECK: P1

### B03.2
VO:   Put [a grid] along the ground. /0.15 At every grid point, / pick [a random slope].
DIR:  rate +0 | rate +0 | rate -4
SHOT: horizontal axis with evenly spaced grid ticks; at each tick an arrow appears, tilted up or down at random
KEEP: axis, grid, arrows
CHECK: P3

### B03.3
VO:   Each slope is [a little ramp] / that passes through zero at its point.
DIR:  rate +0 | rate -2
SHOT: each arrow extends into a short straight ramp through its tick, at height zero
KEEP: axis, grid, arrows, ramps
CHECK: P3

### B03.4
VO:   Between two points, / [blend the two ramps] / with a smooth S-curve.
DIR:  rate +2 | rate +0 | rate -4
SHOT: one cell zooms (camera, not scale): the left ramp fades out as the right ramp fades in; the blended curve draws between them; a small S-curve inset
KEEP: axis, grid, ramps, curve
CHECK: P3, P4

### B03.5
VO:   Do that everywhere, / and you get [a smooth, wandering line].
DIR:  rate +2 | rate -4
SHOT: camera pulls back; the curve completes across all cells, ramps fade
KEEP: axis, grid, curve
CHECK: P3

### B03.6
VO:   It's zero at every grid point, / so [the hills rise between them], / and the grid hides.
DIR:  rate +0 | rate +0 | rate -4
SHOT: dots on each grid crossing; the hills' tops highlight between ticks; grid ticks fade out
KEEP: curve
CHECK: P3, P5

### B03.7
VO:   That's [Perlin noise]. /0.2 It even won him [a technical Academy Award].
DIR:  rate -6, pitch -2 | rate +2
SHOT: title "Perlin noise" under the curve; a small award-plaque icon (generic, no statuette)
KEEP: curve, title
CHECK: P2

## S04 · Four layers                            {scene: s04_octaves}

### B04.1
VO:   Now, the mountain. /0.2 [Layer one]: wide, gentle hills.
DIR:  rate +0 | rate -2
SHOT: the curve becomes layer 1 (one colour), wide and gentle; blocky columns fill under it
KEEP: layer1, blocks

### B04.2
VO:   [Layer two]: the same noise, / twice as detailed, / [half as tall]. /0.2 [Add it on.]
DIR:  rate +0 | rate +0 | rate -4 | rate -14, pitch -2
SHOT: layer 2 appears above as its own thin strip (second colour): double the wiggles, half the height; a "×2 detail, ½ height" tag; on "Add it on" layer 2 drops onto layer 1, the sum line gets bumpier, columns re-fill
KEEP: sum, blocks
CHECK: P6

### B04.3
VO:   [Layer three]: twice as detailed again, / half as tall again. /0.15 [Add it.]
DIR:  rate +2 | rate +2 | rate -4
SHOT: layer 3 strip, then drops on
KEEP: sum, blocks
CHECK: P6

### B04.4
VO:   [Layer four]: tiny bumps. /0.15 [Rocks.]
DIR:  rate +0 | rate -8, pitch -2
SHOT: layer 4 strip, then drops on; the skyline now matches the hook's mountain profile
KEEP: sum, blocks
CHECK: P6

### B04.5
VO:   These layers are called [octaves], / like in music, / where each octave doubles the frequency.
DIR:  rate +0 | rate +2 | rate +0
SHOT: the four strips stack at the side like a staff; a "×2" between each
KEEP: sum, blocks, strips
CHECK: P6

### B04.6
VO:   Big octaves make [the mountains]. / Small ones add [the rocks].
DIR:  rate +0 | rate +0
SHOT: layer 1 lights up under the big shape; then layer 4 lights up on the small bumps
KEEP: sum, blocks, strips
CHECK: P6

### B04.7
VO:   And since each layer is half the last, / the total [never even reaches twice] the first.
DIR:  rate +2 | rate -2
SHOT: bars 1, ½, ¼, ⅛ stack up toward a dashed line at 2 and stop short
KEEP: sum, blocks, bars
CHECK: P6

## S05 · A height map                           {scene: s05_heightmap}

### B05.1
VO:   Now do it [on a 2D grid]. /0.2 Every column gets [a height].
DIR:  rate -10 | rate -10
SHOT: tilt from side view up to a 3D view: a top-down noise map (grey shades) becomes columns of blocks rising to those heights
KEEP: terrain
CHECK: P6

### B05.2
VO:   That's [a height map]. /0.2 Notch's very first Minecraft terrain / worked roughly like this.
DIR:  rate -4 | rate +2 | rate +0
MEDIA: photo of Notch / Markus Persson (assets\media\notch_portrait.png, Official GDC, CC BY 2.0)
SHOT: label "height map"; a rolling blocky landscape fills the frame
KEEP: terrain
CHECK: H1

## S06 · Modern Minecraft                       {scene: s06_modern}

### B06.1
VO:   But a height map has a flaw. /0.25 [It can't make an overhang.]
DIR:  rate -10 | rate -22, pitch -3
SHOT: a blocky cliff with an overhang leans out; a height-map column can only have one top, so an "✗" over a single column's top
KEEP: overhang

### B06.2
VO:   So Minecraft uses noise [in 3D]. /0.15 Every block gets a number, / [its density].
DIR:  rate +0 | rate +2 | rate -6
SHOT: vertical slice through the world (tall in 9:16), Y −64 at bottom to 320 at top; a 3D noise field shades the slice
KEEP: slice
CHECK: M1, H1

### B06.3
VO:   Above zero, [stone]. / Zero or below, [air], / or water.
DIR:  rate +0 | rate +0 | rate -2
SHOT: positive cells fill with stone blocks; the rest clear to air (a little water pools in a low pocket)
KEEP: slice
CHECK: M1

### B06.4
VO:   A tilt makes [low blocks solid] / and [high blocks air], / so there's a ground.
DIR:  rate -6 | rate -6 | rate -8
SHOT: a vertical gradient adds into the slice: bottom solid, top empty; the zero line becomes the ground
KEEP: slice, ground line
CHECK: M1

### B06.5
VO:   Then the 3D noise [bends that ground] / into cliffs and [overhangs].
DIR:  rate +0 | rate -4
SHOT: noise added back; the zero line folds over itself into an overhang (same one as B06.1)
KEEP: slice, ground line
CHECK: M1, H1

### B06.6
VO:   Since update 1.18, / [three giant noise maps] steer the shape.
DIR:  rate +2 | rate -2
SHOT: three wide, slow maps appear stacked on the top half: continentalness, erosion, peaks and valleys (grey until named)
KEEP: maps
CHECK: M3, H4

### B06.7
VO:   [Continentalness]: how far inland. / [Erosion]: how flat. / [Peaks and valleys]: ridges or rivers.
DIR:  rate +0 | rate +0 | rate +0
SHOT: each map lights up with its own colour as it is named; tiny icon beside each (coast→inland, flat→rugged, river→ridge)
KEEP: maps
CHECK: M3

### B06.8
VO:   Smooth curves called splines / turn them into [height], / [steepness], / and [jaggedness].
DIR:  rate +2 | rate +0 | rate +0 | rate -4
SHOT: three spline curves; the maps' values flow through them into three dials
KEEP: maps, dials
CHECK: M3

### B06.9
VO:   Far inland, / where erosion is low and ridges run high, / you get [jagged mountains], / up to about [Y 256].
DIR:  rate +2 | rate +2 | rate -4 | rate -2
SHOT: dials turn to high/steep/jagged; the slice terrain rises into a sharp blocky peak; a Y 256 tick on the slice's axis
KEEP: slice, dials
CHECK: M4, H6

### B06.10
VO:   And every one of those maps / is [octaves of Perlin noise].
DIR:  rate +0 | rate -8, pitch -2
SHOT: one map peels apart into its octave layers (like S04's strips), then folds back
KEEP: maps, strips
CHECK: M2

## S07 · Sting                                  {scene: s07_sting}

### B07.1
VO:   It looks random, / but it isn't. /0.25 [Same seed], / [same mountain].
DIR:  rate +2 | rate -4 | rate -6 | rate -10, pitch -3
SHOT: pull back to the hook's mountain; a seed number types at the top; the plain flattens and regrows the identical peak: the last frame matches frame 0 (loop)
KEEP: terrain
CHECK: P8, M6
