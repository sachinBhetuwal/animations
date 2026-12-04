# Sound design: How GPS finds you with four satellites

The music narrates (user standing preference): silences before reveals, hits on words, risers into
payoffs; sampled SFX only (Kenney CC0 + in-house risers/impacts), no rapid clicks.

Track: "Floating Cities" (Kevin MacLeod, CC BY 4.0), 184 s, steady pulse that builds from ~64 s and
peaks ~148–170 s (measured RMS envelope; I can't listen). Score generated from the real word timings
by `sound/make_score.py` → `music_automation.toml`.

| moment | music | SFX |
|---|---|---|
| frame 0 | intro section, -1 dB | three soft drops as wavefronts touch the dot (rising pitch) |
| "Your phone uses four." | — | gold chime (confirmation_001 @0.8) = the fourth satellite's sound for the whole video |
| pause before "when" | **dead silence** | — |
| "when" | re-enters one section higher (src 64 s) +1.5 dB, low impact | gold glass tick |
| S02–S03 | bed | whoosh on the pull-back, plucks for time/where, ticks for sent/arrived, chime on "your distance", airy swell on "sphere" |
| "The other one is you." | +3 dB lift, soft impact | down-whoosh into the dive |
| pause before "Except" | **dead silence** | — |
| "Except…" → "the fourth satellite" | mystery section (src 100 s), low-passed to 600 Hz ("something's wrong") | error/question blips, a slightly detuned fake-success chime on "can't even tell" |
| "the fourth satellite" | low-pass opens | gold chime (callback to the hook) |
| riser → "until all four meet" | 1.5 s riser, then **dead silence** through the convergence | — |
| "one point" | peak section (src 148 s) +3 dB, low impact | — |
| Einstein coda | -3 dB, then +1 dB on "Einstein, in your pocket" with a soft impact | gravity up / speed down tones, glass on "Einstein" |
| "One for when." | peak continues | gold chime |
| loop seam | last 0.35 s **silence** | — |
