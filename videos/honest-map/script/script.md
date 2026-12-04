# Every map lies — script (draft 2: news hook, news pace)

Voice v2 (2026-11-26): delivery (style, emphasis, tags) lives in sound/voice_design.py; `/0.3` here is the
shortest pause allowed at that point and HOLD the silence after the beat.
Story rule: each beat answers the question the previous one raised (decisions.md). `/` = phrase
break, `/0.3` = exact pause. Facts: research/facts.yaml. Every `[span]` is one animation.

## S01 · Hook                                     {scene: s01_hook}

### B01.1
VO:   This September, /0.3 [the UN voted, 164 to 1], /0.2 to stop making [Africa] look small.
HOLD: 0.3
SHOT: frame 0: our own news-style headline strip (no outlet branding) "UN General Assembly · 4 Sept 2026"; a 164–1 vote counter slams in; the Mercator world map behind, Africa lights
KEEP: mercator map, headline strip
CHECK: F16

### B01.2
VO:   On the Mercator map, [Greenland] looks about as big as [Africa]. /0.65 Africa is /0.2 [fourteen times bigger].
HOLD: 0.65
SHOT: Greenland lights, then Africa (same-looking size); a copy of Greenland slides south onto Africa, shrinking to true size
KEEP: mercator map, greenland copy
CHECK: F9

### B01.3
VO:   So why is the world's most famous map /0.25 [this wrong]?
HOLD: 0.5
SHOT: the big Mercator Greenland pulses once next to the tiny true-size copy
KEEP: mercator map, greenland copy

## S02 · A ball won't lie flat                      {scene: s02_flat}

### B02.1
VO:   The Earth is [a ball], /0.15 and a ball won't lie flat. /0.45 [Press an orange peel flat], /0.15 and it tears.
HOLD: 0.3
SHOT: the map curls into a globe; then an orange-skin cap pressed onto a table splits into petals
KEEP: globe, peel
CHECK: F7

### B02.2
VO:   So every flat map [stretches something]. /0.45 The question is: /0.5 [what]?
HOLD: 0.55
SHOT: the petals' gaps stretch closed (grid on the peel distorts); hold on "what?"
KEEP: peel
CHECK: F7

## S03 · Mercator's choice                          {scene: s03_mercator}

### B03.1
VO:   In 1569, [Mercator] drew a map for sailors: /0.35 [a straight line] on it is a steady compass heading.
HOLD: 0.3
SHOT: portrait of Mercator in, then out; a ship's straight course across the map with a compass rose holding one heading
KEEP: mercator map, course line
CHECK: F10
MEDIA: portrait of Gerardus Mercator (Hogenberg engraving, 1574; public domain, Wikimedia Commons)

### B03.2
VO:   The price: /0.4 [the land stretches] more and more toward the poles, /0.3 [four times too big] by sixty degrees north.
HOLD: 0.35
SHOT: equal circles on the globe at 0°, 30°, 60° grow toward the top of the map; "4×" at the 60° N circle
KEEP: mercator map, circles
CHECK: F10, F11

### B03.3
VO:   [Greenland swells]. /0.4 [Africa], on the equator, /0.35 doesn't.
HOLD: 0.45
SHOT: Greenland's true shape inflates into its Mercator shape; Africa's barely moves
KEEP: mercator map
CHECK: F11

### B03.4
VO:   So, /0.5 can a map keep sizes /0.4 [honest]?
HOLD: 0.6
SHOT: the map fades back; the globe returns, centred
KEEP: globe

## S04 · The honest map                             {scene: s04_wrap}

### B04.1
VO:   Here's the simplest way. /0.4 [Wrap paper around the globe] at the equator, /0.25 [project every point straight out sideways], /0.35 and [unroll it].
HOLD: 0.65
SHOT: translucent paper curls into a tube touching the equator; horizontal arrows carry the continents onto it; the tube unrolls into a flat map (camera pulls back, no rescaling)
KEEP: globe, paper tube, lambert map
CHECK: F8

### B04.2
VO:   Now [Greenland] is small, /0.2 and [Africa] is huge. /0.55 But is this map honest, or lying... /0.35 just differently?
HOLD: 0.5
SHOT: Greenland lights on the Lambert map (small, flat), then Africa
KEEP: lambert map
CHECK: F8, F9

## S05 · Why it works                               {scene: s05_why}

### B05.1
VO:   Follow Greenland. /0.35 Up here the globe is narrow, so the projection [stretches it], /0.2 about [three times wider].
HOLD: 0.3
SHOT: globe in its tube; Greenland patch near the top widens east–west as it is pushed out; "3× wider" with a horizontal arrow
KEEP: globe, paper tube, greenland patch
CHECK: F13

### B05.2
VO:   That should make it bigger. /0.75 But [look from the side].
HOLD: 0.35
SHOT: one camera move to exactly side-on; the globe becomes a circle, the tube two vertical lines
KEEP: side view
CHECK: F13

### B05.3
VO:   Up here, [the surface tilts]. /0.45 [A long walk north] climbs only /0.2 [a little height].
HOLD: 0.3
SHOT: tangent line near the top shows the tilt; a long arc along the surface lights gold; its height is a short bar
KEEP: side view, arc, height bar
CHECK: F13

### B05.4
VO:   The projection keeps only the height, /0.25 so Greenland gets [about three times flatter].
HOLD: 0.35
SHOT: push arrows carry the short height bar onto the tube line; "3× flatter" with a vertical arrow
KEEP: side view, height bar
CHECK: F13

### B05.5
VO:   [Three times wider], /0.2 [three times flatter]: /0.45 [same area]. /0.6 And at every latitude, /0.15 the two [match exactly].
HOLD: 0.5
SHOT: the two arrows meet; the patch's area counters on globe and map read the same; then patches at 0°, 30°, 60°, 75° all push out, every counter equal
KEEP: globe, paper tube, patches, counters
CHECK: F13

## S06 · The price                                  {scene: s06_price}

### B06.1
VO:   So every country keeps [its true size]. /0.55 The price? /0.45 [Shapes] are squashed flat near the poles.
HOLD: 0.35
SHOT: the Lambert map; Africa beside 14 true-size Greenland silhouettes (count ticks); then a zoom on the far north: Greenland, Alaska, Scandinavia wide and flat
KEEP: lambert map
CHECK: F8, F9, F13

### B06.2
VO:   No flat map can keep both sizes and shapes.
HOLD: 0.55
SHOT: Mercator and Lambert side by side, small
KEEP: mercator map, lambert map
CHECK: F7, F13

## S07 · Back to the news                           {scene: s07_sting}

### B07.1
VO:   The trick goes back to [Archimedes]: /0.35 a ball and the can around it have the same surface, /0.3 slice for slice. /0.45 [Lambert] made it a map in 1772.
HOLD: 0.4
SHOT: the map rolls back into the tube; tube becomes a can, globe a ball, two cuts light matching bands; then the can unrolls into the Lambert map
KEEP: ball, can, lambert map
CHECK: F1, F14, F8
MEDIA: painting "Archimedes Thoughtful", Domenico Fetti, 1620 (public domain); portrait of J. H. Lambert (engraving, public domain)

### B07.2
VO:   [Equal Earth], the map the UN named, /0.15 is a curvier cousin: /0.25 [same deal], /0.2 every size true.
HOLD: 0.4
SHOT: the Lambert map's edges bend into the Equal Earth outline; Africa and Greenland at true relative size
KEEP: equal earth map
CHECK: F16, F17

### B07.3
VO:   Every map picks its lie. /0.6 The UN just asked the world to pick [the one that's honest about size].
HOLD: 0.25
SHOT: the headline strip from frame 0 returns over the Equal Earth map; the map morphs back toward Mercator for the loop
KEEP: equal earth map, headline strip
CHECK: F16
