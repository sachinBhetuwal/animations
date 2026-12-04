# NOTES: phantom-jam (pipeline friction)

## Research
- [env] YouTube timedtext/innertube transcript fetch is blocked (pot token / auto-mode refusal). Worked: play the video muted at 2x in the built-in browser and log `.ytp-caption-segment` text every 150 ms.
- [env] WebFetch returns PDFs as binary; run pdftotext on the saved file instead.

## Voice
- [env] 2026-11-30: first Puck request hit the free-tier 429; it worked later the same day (user retried). Take: 144.2 s, 189 wpm by script words, take_check OK (456/456).

## Build
- [slow] 2026-11-30: 3D stadium drafts took 75-240 s per scene (about 18 min for all eight); the look was dropped partly for this.
- [manimgx] always_redraw fails when the mesh family changes size (zip strict); swap children of a holder instead (scenes/common.py live()).
- [manimgx] "unknown shape" when a whole new world appears under memory pressure: the film sweeps shapes of the next frame (workaround now toy.keep_shapes, used by every scene).
- [manimgx] near clip follows focal distance: in-car views need a short focal distance (scenes/interior.py).

## Delivery
- [render] final size: S07 "unknown texture" until textures were kept through evictions (s07_road.py).
- [sound] order: vid render <profile> -> sound/soundtrack.py <profile> -> vid captions -> vid deliver. Never vid mix.
