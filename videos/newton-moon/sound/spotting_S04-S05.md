# Spotting: S04 "Same pull" + S05 "Sting" + the loop seam (78.4–117.6 s)

Spotted by eye from `qa\audio\S04/S05/S01_audiogram.png`, `build\mix\timeline_draft.json`, and the
event times in `scenes\s04_check.py` / `s05_sting.py` (which differ from the script's SHOT lines in
places; times below are stitched-video seconds). Current mix = voice only (music lane is a −40 dB
placeholder, no SFX), so every "current" cell is the voice over dead air.

## Verdict (5 lines)

1. My half is the payoff. The music should explain under B04.1–B04.2, then go thin and literal for the experiment (a real clock ticking seconds), then build as the Moon's minute runs, and fall **dead silent over "The numbers match."** so that **"Same" (103.84) is the biggest drop in the video**.
2. Two signatures only, both already in the house style. **TICK**: one sampled clock tick. It is the hat in every groove and the measuring clock in S04. **BOOM**: one sampled deep drum impact, same gain every time. It lands only on "Same" and "gravity" in this half.
3. The apple's landing is the groove's **kick**, not foley. The Moon's "never lands" gets **no hit at all**. The drop is withheld until frame 0 of the loop. The sound tells the punchline.
4. The seam is a bar line. "lands" (115.30) to the seam (≈117.56) is exactly one bar at **106.2 BPM** (beat 0.565 s). Four ticks count it in, and the S01 intro downbeat lands on frame 0, when the hook apple lets go. No fade.
5. Masking risk is low because the voice is slow and low (energy 150 Hz–4 kHz). The danger is a snare, a hand-drum slap, a crash or a clock click under **"five metres"** (×2), **"thousands"** and **"Same pull"**. Keep those words over kick, drone and HP'd ticks only, and carve −4 dB at 1.5–4.5 kHz.

## Signatures and kit (this half)

| role | sound | treatment |
|---|---|---|
| ★ TICK | one real clock tick (e.g. on-disk `clock_tick_close`, as in honest-map) | HP 3.5 kHz so its click sits above the voice's presence; L/R round-robin, two velocities; never faster than 8ths |
| ★ BOOM | one deep drum impact (e.g. `impact_drum_deep`, as in ocean-waves) | peak-aligned on the word, −6 dB vs voice, **identical** both times |
| Kick | acoustic kick + short sub layer | apple landings ride on it (93.84, 111.04) |
| Snare / rim | sampled acoustic | only in the payoff groove (104–107) and S05 home groove, carved |
| Hand drums / taiko | sampled, alternating | builds only, LP 1.5 kHz when under words |
| Drone | low rumble, looped | gated by every stop, so the silences are dead |
| Riser | sampled, LP 1.4 kHz | once: the Moon's minute, ending dead at "too." |
| Crash | sampled, LP 6–7 kHz, −14 dB | once: on "Same" |

## Per beat

Level column: dB relative to the voice. Music bus targets −16 to −17 dB under speech and about −15.5 dB in the gaps.

### B04.1 (78.80–83.83): "But is it the same pull as the apple's? / Newton checked." + HOLD 1.0
| time / word | seen | emotion | current | wanted (category · length · character · level) | music action |
|---|---|---|---|---|---|
| 78.80 "But" | space: Earth and Moon at the top of its orbit, camera eases in | new question | voice only | none | inherit S03's groove; gear down to **heart** (lub-dub kick, TICK quarters, drone) on "But" |
| 79.58 "same pull" | gold dotted line grows Earth to Moon (0.8 s) | curiosity | voice only | no hit; the line is carried by the groove | heart continues |
| 81.01 "apple's" | apple marker pops on top of the Earth | small surprise | voice only | taiko tap (beat event) · 0.3 s · dry, LP 1.5 kHz · −20 | one accent on the grid |
| 82.37 "checked" | gold line pulses | decision | voice only | kick accent on the word · −14 | groove cuts to **TICK alone** after "checked." |
| 82.79–83.83 HOLD | static line, slow push | anticipation ("pulls back") | 1.0 s dead air | TICK quarters ×2 · −15 | the measuring clock is born here; drone gated |

### B04.2 (83.87–88.70): "The Moon is so far away, / Earth's pull up there is thousands of times weaker."
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 83.87 "The Moon" | — | explaining | voice only | soft drop: kick + drone back, no BOOM | **half-time** (kick 1, 2-a, 3-and; snare 3; TICK 8ths), −17 |
| 84.83 "far" | line retracts; pull arrows appear at apple (long) and Moon | distance | voice only | none | half-time |
| 87.20–88.70 "thousands of times weaker" | Moon's arrow shrinks to a stub | the pull is tiny | voice only | none, no "shrink" SFX | **filter-down**: LP 8 kHz → 500 Hz over 1.5 s. The music gets weaker with the pull, and the grid runs on. Snare out from 87.2 (keeps "thousands" clear) |

### B04.3 (89.03–90.68): "So in one second," + HOLD 1.5
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 88.6–89.1 | orchard panel wipes across the full frame | change of world | voice only | **no whoosh**: the wipe is carried by the stop below | filtered groove runs under "So in one" |
| 90.68 end of "second," | split: "1 second" / "1 minute", apple hanging | the experiment starts | — | — | **dead stop** (groove and drone) on the end of "second," |
| 90.84, 91.84 HOLD | static split (nothing moves) | held breath | 1.54 s dead air | TICK in **real seconds** (1.000 s apart, off the grid) · 94 ms each · −12 | the clock is literal now. These two ticks are what make the static hold feel deliberate |

### B04.4 (92.26–94.96): "the apple falls about five metres."
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 92.84 (under "falls") | apple lets go (panel frame 0.2 s) | — | voice only | TICK (3rd second) · −14 | — |
| 93.84 (under "metres") | apple lands in the grass, 1.00 s later | proof, part 1 | voice only | TICK + **kick** (the thud is the kick; body under 250 Hz, nothing in 1–4 kHz) · −14 | no groove: "five metres" stays clean |
| 94.39 | gold "5 m" lettering fades in | — | voice only | none | silence until 95.21 |

### B04.5 (95.21–96.80): "And in one whole minute," + HOLD 2.0
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 95.83 "whole" | mint "would-go" dotted line draws right | set-up | voice only | none | — |
| 96.26 "minute" | the Moon starts its minute (moves 96.16 → 100.85; the drop grows like t²) | time racing | voice only | soft re-entry on "minute": kick + drone, LP 700 Hz | **heart8** (lub-dub on 1 and 3, TICK 8ths on the 106.2 BPM grid). The 8ths after the 1-second ticks are the clock "racing" |
| 96.80–98.84 HOLD | the Moon peels off the line and drops (cyan dots) | suspense | 2.04 s dead air | build layer: + taiko quarters at 97.4 · LP opening 700 Hz → 3 kHz | +1.5 dB rise; one layer per bar |

### B04.6 (98.88–102.09): "the Moon falls about five metres too."
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 98.88–100.2 | the Moon keeps falling | build | voice only | + taiko 8ths (LP 1.5 kHz) + riser (LP 1.4 kHz) | still rising, under −16 |
| 100.23–101.61 "five metres" | gold drop line grows (100.55–101.05) | proof, part 2 | voice only | none | **no snare or taiko slaps on "five"**: kick, drone and riser only |
| 101.41 "too" | gold "5 m" lettering (right) | match pending | voice only | — | riser **ends dead** at 102.09 (end of "too.") |

### B04.7 (102.34–107.25): "The numbers match. / Same pull. / From the apple, all the way to the Moon." + HOLD 1.5, the biggest reveal
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| 102.09–103.84 | the two "5 m" labels pulse on "numbers" (102.61) and "match" (102.97) | realisation | voice only | **two TICKs** on the two pulses · −13 (the only sounds) | **dead** for 1.75 s: groove and drone gated, voice nearly alone |
| **103.84 "Same"** | panel widens to the full frame (103.74), cuts to space (104.24), wipes off left (104.29–104.74) | **payoff** | voice only | **BOOM** (−6, peak on "Same") + crash (LP 7 kHz, −14) | **DROP**: downbeat + **full** groove (backbeat 2 and 4, TICK 8ths, drone) + taiko quarters, −15.5 |
| 105.12–106.95 "From the apple, all the way to the Moon" | gold dots run apple → Moon | triumph, travelling | voice only | + taiko 8ths riding the dots | full groove, +1.5 dB, presence carved |
| 106.95 / 107.15 "Moon" | dots arrive; the line pulses | arrival | voice only | kick + one open-hat wash (HP, −16) on 107.15. **Not** the BOOM | last hit of the groove |
| 107.25–108.83 HOLD | static space, slow zoom; S05 crossfades into the orchard (≈108.4–109.0) | held breath | 1.6 s dead air | ring-out only (wash and kick tail), then **dead** from ≈107.8 | full stop; "That's" (108.83) is dry |

### B05.1 (108.83–115.94): "That's gravity. / The apple falls. / The Moon falls too. / It just never lands." + HOLD 1.6
| time / word | seen | emotion | current | wanted | music action |
|---|---|---|---|---|---|
| **109.28 "gravity"** | orchard at night, slow drift | naming it | voice only | **BOOM** (identical, −6) | **DROP** into the **home groove** = S01's intro groove (heart8 + drone), −16. Smaller than "Same" (no crash, no backbeat) |
| 110.69–111.04 "The apple falls" | apple drops from the limb tip and lands on "falls" | recognition | voice only | the **kick** on beat 4 (109.28 + 3 beats = 110.98 ≈ landing 111.04) | grid at 106.2 from "gravity" |
| 112.08–113.33 "The Moon falls too" | tilt up to the Moon; cyan dotted arc across the sky | wonder | voice only | + taiko quarters, LP opening (the lift with the tilt) | home groove + 1 layer |
| 113.81 | camera settles on the Moon | — | — | — | **dead stop on the bar line** (113.81, mid-"too." tail) |
| 114.37–115.30 "It just never" | camera starts back down to the landed apple | set-up of the punchline | voice only | none (dry voice) | dead |
| **115.30 "lands"** | HeroS05: the landed apple, Moon above; arc fades | punchline, unresolved | voice only | **no BOOM, no kick**: one TICK only, on the word · −13 | the expected drop is **withheld**. The Moon never lands, so neither does the beat |
| 115.87, 116.43, 117.00 HOLD | camera settles exactly on S01 frame 0; the hook apple is about to let go | anticipation into the loop | 1.6 s dead air (the audiogram stops at 116.56: check that the hold is in the stitched audio) | TICK quarters (counting in) + taiko pickup on 116.43 / 117.00 / 117.28 (−18) | count-in bar; drone stays gated |

### Seam (117.56 = 0.00)
| time | seen | wanted | music action |
|---|---|---|---|
| 0.00 | S01 frame 0: the hook apple has just let go | **downbeat** at full level, no fade: kick + drone + TICK 8ths (the S01 intro groove) | the drop that "lands" withheld is paid off by the loop. Wrap the tails (tick reverb, taiko) onto 0.00–0.4 so first play and loop are identical; make the duck envelope circular across 117.5 → 0.04 |

## Top 8 recommendations

1. **"Same" (103.84) is the biggest moment in the video.** Dead silence from the end of "too." (102.09) to "Same", with only two TICKs on the two "5 m" pulses. Then BOOM + crash + full groove + taiko together, peak-aligned on "Same". Nothing else in the video gets the crash.
2. **TICK is the measuring clock.** In the B04.3 hold and through the apple's fall it ticks in real seconds (90.84, 91.84, 92.84 release, 93.84 landing). On "minute" (96.26) it becomes 8ths on the grid, so the clock "races". The static 1.5 s hold needs these ticks, because nothing moves on screen there.
3. **BOOM exactly twice in this half** ("Same", "gravity"), at the same gain. Size comes from the groove behind it (full + crash vs the home groove), not from louder hits.
4. **Apple landings are the kick** (93.84 under "metres", 111.04 = beat 4 after "gravity"). No foley thud. The kick is under 250 Hz, so the numbers stay clear.
5. **"It just never lands" gets no hit.** Stop dead on the bar line at 113.81, keep "It just never" dry, and play one TICK on "lands". Count four beats into frame 0, where the S01 downbeat lands. Alternative if the user wants a hit: BOOM on "lands" and a full bar into the seam. It is weaker, because it resolves the joke.
6. **Tempo 106.2 BPM** (bar 2.26 s = "lands" → seam), with the grid re-anchored on "minute", "Same" and "gravity". It also puts S01's "too?" (3.93) on beat 4. Agree one tempo with the S01–S03 supervisor. If theirs differs, keep the last bar as whole beats ending on the seam, stretching it by 3% at most.
7. **Masking.** Carve −4 dB at 1.5–4.5 kHz. Use no snare or hand-drum slaps under "five metres" (93.5–94.96, 100.23–101.61) or "thousands" (87.2–87.7). LP the taiko to 1.5 kHz and the riser to 1.4 kHz. Put the crash on "Same" so most of its 2–8 kHz energy has decayed by the end of "pull" (≈105.1). Keep the duck light (4 dB): the arrangement does the clearing.
8. **No move SFX** (panel wipes 88.6 / 104.3, tilt 112.1, shrinking arrow). Mark them with beat events instead: the filter-down on "weaker", the stop on "second,", the drop on "Same", and the LP opening on the tilt. Also check that the stitched audio includes the 1.6 s S05 hold (the S05 audiogram stops at 116.56). Take the seam time from the video frame count, not the timeline.
