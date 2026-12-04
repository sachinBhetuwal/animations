# Designed beat recipe (from honest-map "The clock and the boom")

Template code: `videos\honest-map\sound\make_beat.py`. Copy it into the new video's `sound\`,
then change the kit paths, the tempo, the blocks and the beat map.

## 1. Concept first
One sentence tied to the topic (honest-map: "a ticking investigation pulse": the clock keeps
measuring and the boom lands the verdict). Pick **two signature sounds**:
- a texture that runs through the groove and is the only thing left in held questions (the TICK)
- a hit used only on reveal words (the BOOM, peak-aligned)

Give each new video its own concept and signatures; don't reuse honest-map's by default.

## 2. Tempo and grid
- Choose a BPM where frame 0 → the first reveal word is a whole number of bars (honest-map:
  117 BPM, one bar to "164").
- One tempo for the whole video. After every stop the grid **re-anchors** so the next downbeat
  lands exactly on the reveal word. Where there's no stop, the grid runs on.
- A build that ends on a word can be anchored backwards from that word.
- The last bar may be shortened (3 beats) and stretched by about 1 % so the seam is sample-exact.

## 3. Kit (sampled one-shots)
| voice | role | note |
|---|---|---|
| kick | heartbeat lub-dub, groove | acoustic kick + sub layer; it MUST have 80–250 Hz for phones |
| tick/hat | 8ths, accented quarters | above the voice band (centroid ~5 kHz) |
| snare | beat 3 (half) or 2+4 (full) | round-robin hands and velocities, a short room tail |
| rim | warm, calm sections | |
| hand drums | build layers only | alternate two samples |
| roll | the 1–2 biggest builds | a performed buzz roll, trimmed to end at the stop |
| drone | the floor | gated by every stop |
| reverse swell, riser | into drops | riser low-passed ≤ 1.4 kHz |
| signature hit | reveal words only | `align = "peak"` cue |

## 4. Patterns (16 steps a bar)
- intro: lub-dub plus 8th ticks, and a pickup on beats 3, 4 and 4-and
- heart: lub-dub, quarter ticks
- heart8: lub-dub on 1 and 3, 8th ticks
- half: kick on 1, 2-a, 3-and; snare on 3
- full: snare on 2 and 4
- light: rim on 4
- ticks: the clock alone
- build layers: hand-drum quarters, then 8ths, then a snare-8ths crescendo

## 5. Pause grammar (keep it consistent across the video)
| situation | treatment |
|---|---|
| a real pause before a reveal | dead stop, then the drop |
| a reveal with no pause | 0.12–0.2 s breath plus a reverse swell |
| the long held question | the clock counts in (4 quarter ticks) |
| "wait, no" twists | tape-stop (varispeed 1 → 0 over ~0.4 s), then dead silence |
| "the price" / doubt turns | filter-down to ~320 Hz, the grid continues |
| stated laws or the title line | breakdown to the clock alone |
| small or quiet words | drop the kick and backbeat for that word |

## 6. Levels and EQ (inside the stem)
- Carve 1.5–4.5 kHz by −4 dB.
- Low end: −6 dB below 70 Hz, +3 dB at 90–220 Hz.
- Builds also rise +2…+3 dB.
- Mix: `bed_db` 13, `duck_db` 4, attack 0.15, release 0.4.
- Target −16.5…−17 dB under speech. Hits at −6 dB vs the voice, the last one −4.

## 7. Loop
- Render the stem on a circular buffer the length of the **video stream**, not the clip total
  (a 30 ms gap otherwise), so tails wrap onto frame 0.
- Set `fade_in`/`fade_out` = 0 and `loop = true`.
- The seam is the 4th beat of the last bar = frame 0's intro downbeat.

## 8. Check
- Card the stem's sections and the seam.
- Run the audiogram checklist in SKILL.md.
- Measure: downbeat offsets vs the words, stop RMS (dead), the 1.5–4.5 kHz band level, the
  80–250 Hz vs sub balance.
