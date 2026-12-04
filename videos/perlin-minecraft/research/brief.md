# Brief: Perlin noise: how Minecraft makes mountains

**Audience.** Curious general public, many of them Minecraft players; high-school math (graphs,
"slope", adding waves). ~60 s vertical Short (up to ~75 s if the angle needs it; max 180).
Scope: **Java Edition**, current terrain system (1.18+).

## What they already know
- Minecraft worlds are made of blocks, go on "forever", and a seed number gives the same world.
- A graph can go up and down; "random" numbers look like static, not like hills.
- Many have heard "Minecraft uses Perlin noise" and picture a 2D height map. That's only half true.

## What they can explain afterwards
"Perlin noise gives smooth random hills: random slopes on a grid, blended. Stack it in octaves,
each twice as detailed and half as tall, and you get mountains with rocks on top. But Minecraft
doesn't stop at a height map. Every block gets a 3D density number, solid above zero, and three
giant noise maps decide how high, how flat and how jagged the land is. That's how you get cliffs
that hang over your head."

## Core intuition (one sentence)
Smooth noise in layers makes believable shapes; Minecraft turns it into a 3D "solid or air" field,
tilted so low is solid and high is air, and the surface is just where that field crosses zero.

## The aha (one image, fits 9:16)
A tall vertical slice of the world, Y −64 at the bottom to 320 at the top (a 9:16 column suits it).
The slice is shaded by density: warm (solid) at the bottom fading to cool (air) at the top; the
zero line is drawn as the ground. Add 3D noise and the zero line folds back on itself: an
**overhang**, which no height map can make. Blocks snap in where density > 0.

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "Minecraft uses a 2D Perlin height map." | True of Notch's first try only (H1). Since 2010 the blocks come from 3D density; the overhang shot proves a height map can't be the whole story. |
| "Perlin noise is random." | "It looks random, but it isn't": same seed, same spot, same value (P8, M6). |
| Perlin noise = random heights smoothed out (value noise). | Show arrows (slopes) on the grid and the curve passing through zero at every grid point (P3, P5). |
| "Simplex noise makes Minecraft's mountains." | Not said; Overworld shape is Perlin-based (M7). Not mentioned in VO. |
| "Biomes decide the terrain." | Since 1.18 the land is shaped first, biomes are fitted on afterwards (H4, M3). |
| "Mountains are just one big noise." | Three slow maps (continentalness, erosion, peaks-and-valleys) through splines set height, steepness and jaggedness (M3, M4). |
| "Perlin noise is between −1 and 1." | Avoid numbers on the noise axis; if shown, "roughly" (P7). |
| "World height doubled in 1.18." | Not said; if mentioned, −64 to 320 (H4). |

## Angle options

1. **"A height map can't do this" (recommended).** Hook: fly past a jagged Minecraft-style peak with
   an overhang; "No height map can make this cliff. So how does Minecraft?" Steps: random static
   looks wrong (3 s) → gradient noise: arrows on a grid, blended, zero at every grid point (12 s) →
   octaves: 4 layers, double detail/half height, stack into a mountain profile (12 s) → but the
   overhang needs 3D: density, low solid / high air, surface = zero line, noise bends it into an
   overhang (14 s) → modern Minecraft: three slow maps (continentalness, erosion, peaks-and-valleys)
   through splines set height, steepness, jaggedness; peaks where far inland + low erosion + high PV
   (14 s) → sting: same seed, same mountain; loop back to the cliff (5 s). **≈ 60 s.** Covers all
   three asks (blocky hook, gradient noise + octaves, accurate modern Minecraft) and the hook's
   question is answered by the aha. Risk: dense; the three-maps beat must stay visual (three
   heat-map strips feeding one mountain).
2. **"Build a mountain in four layers."** Hook: a flat block world grows a mountain layer by layer.
   Mostly Perlin: gradient noise (15 s), octaves as the spine (25 s), then "modern Minecraft adds
   3D density and three control maps" as a 12 s coda. **≈ 55 s.** Simplest to follow and best
   octave visual, but the Minecraft accuracy part is compressed to a mention, and overhangs and
   biomes are skipped.
3. **"12.5 million blocks out, the math breaks."** Hook on the Far Lands (H2): the noise overflows
   into glitch walls. Then explain what the noise is and how it is built today. Strong curiosity
   hook, but it spends ~12 s on a bug fixed in 2011 and pushes toward 75 s; modern system gets
   less room. Better kept as a one-line bonus or a separate Short.

**Recommendation: angle 1.** It answers "how does Minecraft make mountains" truthfully (3D density,
not a height map) while keeping gradient noise and octaves as the explained core.

## Fact status
All 22 claims in `facts.yaml` are verified against sources opened this session (`sources.md`,
32 rows); every number and formula is recomputed in `checks.py` (18/18 PASS). Corrections made
during checking: the Far Lands number (say "about 12.5 million"), "floating islands" not in
Notch's post, Kniberg's video date/quotes unverified (no year, no quote), and one agent's claim
that peaks-and-valleys has valleys at |W| = 1 (false: PV = 0 there; checks.py M3b). Minecraft
26.3 (Sep 2026) renamed the data fields, so the video shows the algorithm, never field names.
