# Sound bible: newton-moon ("The clock and the fall")

Stage 6, phase 1 (design), 2026-11-23. Nothing downloaded, current mix untouched. A proof of concept
was rendered from sounds already on disk (`build\beat\beat_poc.wav`, cards in `build\beat\poc_cards.png`).
Method: `.claude\skills\short-sound\` and the approved `videos\honest-map\sound\` (loop) and
`videos\ocean-waves\sound\` (sequencer). Spotting: `spotting_S01-S03.md`, `spotting_S04-S05.md`.
Superseded: every `sound:` block in `board\shots.yaml` (piano, strings, chimes, bell, shimmer, whooshes).

## Revision 2 (2026-11-23): faster and lighter

**Why:** the user heard the v1 proof of concept as too slow and heavy, and wanted more energy under the
explaining. Everything else stays as approved: TICK + BOOM, 4 BOOMs, dead stops, the drop-out after
"too?", the cannon as a kit hit, the S04 stopwatch, no hit on "lands", the loop.

**Tempo and feel: a 184 BPM double-time feel on the same 92 BPM grid.** No tempo change.
- Why not 120–128 BPM: the 92 grid is what puts the words on beats without nudging. "this?" and "falls"
  land on frame 0's beats, "Moon" → "About" is exactly one bar, the S04 grid from "circle" catches
  "Newton" and "Moon", and "minute" → "the" is one bar. A new tempo would lose all of that and need
  more re-anchors.
- What changes is the subdivision:
  - kick on 1 and 3 of the 184 feel (every 0.652 s), lighter and shorter;
  - backbeat on 2 and 4 of the 184 feel (small hand drum and rim; snare only in payoffs);
  - the TICK on every 16th of the grid (0.163 s), accented: quarters strong, 8ths medium, in-betweens
    ghosted −6 dB, tick/tock alternating;
  - a soft shaker on the off-16ths.

**Lighter:**
- Kick: 0.45 s → 0.22 s, mostly the stop-kicks; sub layer 0.35 → 0.15; −2 dB.
- Sub hit in the kit impact: 0.9 → 0.5 s.
- Drone: −19 → −27 dB. It lifts +7 dB only in the three holds the music carries (after "The Moon?",
  the shot-3 flight, the "circle" hold).
- Low shelf: −8 dB below 70 Hz (was −6).
- Measured on the stem:
  - 30–80 Hz: 9.8 dB under 80–250 Hz (v1: 3.7 dB), so the kick still reads on phones;
  - sub share of the sections: S01 41 → 29 %, S03 44 → 24 %, S04 38 → 23 %;
  - spectral centroid: 170–180 → 220–240 Hz;
  - 1.5–4.5 kHz still 21.5 dB under the bass band;
  - every dead stop still below −129 dBFS.

**More motion under the explaining:**
- B03.9: drive → drive2 from "racing".
- B03.11: ticks and shaker run under the step hits.
- B04.1: drive.
- B04.2: drive → drive2 under the filter-down.
- The stops stay dead.

**Files:**
- `build\beat\beat_poc.wav` (v2) and `poc_cards.png`;
- v1 kept as `beat_poc_v1.wav` and `poc_cards_v1.png`.

---

## 1. Research notes (brief)

The 20 sourced techniques in `.claude\skills\short-sound\reference\editor_techniques.md` (R1–R20) cover
everything this video needs, so no new research. The ones that decide this design:
- **R3/R4** build, stop dead, land the verdict; **R9** taking away builds tension: the Moon "never lands", so
  the last drop is withheld and paid off by the loop.
- **R10** half-time to explain, double-time feel to pay off, one tempo.
- **R11** tape-stop only for a twist: here "If it ever stopped," (the Moon stops, so does the beat).
- **R14** frame 0 at full level, no fade; **R19** seam = bar line.
- **R16/R17** under dense speech: sparse kit, carve 1.5–4.5 kHz, light duck.

Topic note: the video's proof is a **measurement of time** (one second vs one minute) and its subject is
**falling**. So the texture is a clock and the payoff hit is a fall that lands.

## 2. Concept

**"The clock and the fall."** A light, running 184 BPM double-time feel on a 92 BPM grid (rev 2; v1 was a heavy 92 pulse): things fall in time.
- **The TICK (signature 1)** is one real clock. It is the hat of every groove, the only sound left in held
  questions, the literal stopwatch in S04 (real seconds while the apple falls), and it "races" in 8ths
  during the Moon's minute. It counts the last bar into the loop.
- **The BOOM (signature 2)** is a short falling swell that lands on a deep thud: a fall that lands. It
  lands only on the **two questions and their two answers**: "Moon" (hook), "The Moon?", "around."
  and "Same". Four times in 117.6 s, same file, same gain (hook −8, the last −4).
- **Everything physical is the kit**: every landing (apple ×3, cannonballs) is a single kick; the cannon shots
  and the what-if crash are the kit's biggest accent (kick + taiko + sub hit). The BOOM never plays a
  story event.
- **The punchline**: "It just never **lands**." gets no hit, only one TICK. The beat doesn't land either.
  The clock counts in, and the drop arrives on frame 0 of the loop.

## 3. The spotting conflicts and how they're resolved

| question | S01–S03 sheet | S04–S05 sheet | decision | why |
|---|---|---|---|---|
| tempo | 92 BPM | 106.2 BPM ("lands" → seam = 1 bar) | **92 BPM, the whole video** | Words sit on 92 from frame 0 ("this?" beat 2, "falls" beat 4), "Moon" → "About" is exactly one bar (2.61 s vs 2.62), and the S04 grid from "circle" runs 10 s with "Newton" (82.04) and "Moon" (84.02) on beats. 106.2's claim fails on the real seam: "lands" (115.30) → 117.63 = 2.33 s = 103 BPM, and it misses "Moon" in S01. Rev 2 plays it in a 184 double-time feel (see Revision 2). |
| seam | frame 0 downbeat | bar line at "lands"+1 bar | **last bar anchored backwards from the seam** (115.02 → 117.63) | The last bar is dead (after the stop) except the TICK on "lands" and the count-in on beats 3 and 4, so no stretch is needed and the seam is sample-exact at any video length. |
| BOOM count | 8 (Moon, The Moon?, Fire, faster, fast, around, crash, circle) | 2 (Same, gravity) | **4**: Moon, The Moon?, around, Same | Two questions, two answers. Rare enough to stay a payoff; the user's "one or two signatures used identically". "circle" and "gravity" restate answers: soft drops (kick + taiko + groove), no BOOM. |
| cannon | the BOOM is the cannon | (n/a) | **the cannon is the kit, not the BOOM** | A cannon is a story event; the BOOM is a verdict. Three BOOMs in 10 s would spend it. The kit accent (kick +3, taiko, sub hit) fires each shot on the flash; the shots escalate by what the groove does next: shot 1 nothing, shot 2 the pulse, shot 3 the first full groove. |
| TICK in S04 | quarters on the grid | a literal clock in real seconds, then racing 8ths | **literal clock** (90.84 … 95.84, 1.000 s apart, off-grid; the grid is stopped), then 8ths on the grid from "minute" | It's the experiment: the apple's one second is heard. 1.0 s ticks vs 0.326 s 8ths = the minute "racing" three times faster. |
| rewinds | reversed BOOM | (n/a) | **reverse cymbal swell** (same sample, 0.45 s and 0.9 s) | A reversed BOOM is a third variant of the signature; the kit's reverse swell is already "time running backwards". |
| hold after "too?" | music drops out at 4.57 | (n/a) | **drops out** after two beats (4.55), BOOM tail only, re-enters on "About" (5.87) on the same grid | The user's request. |
| "lands" | (n/a) | no hit, one TICK, count-in | **kept** | The withheld drop is the joke; frame 0 pays it. |

## 4. Beat spec

**Tempo:** 92 BPM: beat 0.6522 s, 8th 0.326 s, bar 2.609 s. After every dead stop the downbeat
re-anchors on the reveal word; where there's no stop the grid runs on. One deliberate off-grid passage:
the S04 stopwatch (grid stopped).

**Feel (rev 2):** 184 BPM double-time on the 92 grid.

**Patterns** (16 steps per 92 bar; a step is 0.163 s, one 8th of the 184 feel):
- T = TICK on every step: quarters +3.5 dB, 8ths 0, in-betweens −6 dB.
- Tq = TICK on 92-quarters only.
- In the 184 feel, beats 1–4 are steps 0, 2, 4, 6.

| name | kick (steps) | backbeat (steps) | TICK | other | use |
|---|---|---|---|---|---|
| intro | 0, 4, 8, 12 | hand drum 6, 14 | T | taiko on 4 | frame 0 ("this?" step 4, "falls" step 12) |
| pulse | 0, 8 | – | 8ths of 92 | shaker on odd steps | restarts, the cannon set-up, shot 2, the minute's first bar, under the B03.11 steps (kick muted) |
| drive | 0, 4, 8, 12 | hand drum 6, 14 + rim 2, 10 | T | | **the explaining groove** |
| drive2 | 0, 4, 8, 11, 12 | hand drum 3, 6, 14, 15 + rim 2, 10 | T | shaker | more motion ("racing", "thousands", the minute's last bar) |
| full | 0, 4, 8, 11, 12 | **snare 2, 6, 10, 14** | T | shaker, wash on 15 | payoffs (the 184 backbeat) |
| ticks | – | – | Tq | | the clock alone |
| tk4 / tk8 / sn8 | | | | taiko on quarters / 8ths, snare-edge crescendo (8, 10, 12, 13, 14, 15) | build layers, one per bar |

**Kit** (★ = signature; all on disk, licensed, copied in phase 2):

| voice | sample | treatment |
|---|---|---|
| ★ TICK | `clock_tick_close` (Mixkit 1059): two consecutive beats of the clock, **tick and tock** | 90 ms each, HP 3.5 kHz (2nd order), tock −1.5 dB; alternate (natural round-robin), −5 dB, quarters +2.5 |
| ★ BOOM | `boom_fall.wav`, pre-mixed once by `make_beat.py`: last 0.5 s of `impact_big_cine` (Mixkit 788) swell, LP 1.2 kHz, landing on `heart_deep_impact` (Mixkit 498) + 788's hit tail LP 2.5 kHz | 3.6 s, peak at 0.50 s, centroid 117 Hz; 80–250 Hz is 5 dB above 30–80 Hz, 1.5–4.5 kHz is −41 dB under the body. `sfx_boom.toml`, `align = "peak"` |
| Kick | Renoise stop-kicks (+1 reso) ×4 round-robin, 0.22 s, HP 45 Hz, + `sub_drum_bass_hit` 0.15 (rev 2: shorter, lighter, −2 dB) | the landing of everything |
| Kit impact | kick +3 dB + taiko +2 + `sub_drum_bass_hit` (0.5 s, −9) | cannon shots ×3, the crash |
| Small hand drum | Mixkit 558 / 562 varispeeded up ×1.45 / ×1.6, 0.2 s, LP 2.2 kHz, −8 (rev 2) | the light backbeat of drive / drive2, ghosts |
| Rim | Renoise rim L2 / R4, 0.25 s, −14 (rev 2) | drive backbeat; muted under stressed words |
| Shaker | Renoise closed hat L/R ×2, first 60 ms, HP 6.5 kHz, −17 (rev 2) | off-16ths in pulse / drive2 / full |
| Snare | Renoise snare centre L/R ×2 velocities | `full` backbeat only, −6, muted under stressed words |
| Snare edge | Renoise L/R ×2 | sn8 crescendo into "around" |
| Wash | Renoise open hat L/R, HP 3.8 kHz, −15 | 4-and of `full` only, and once at 107.10 |
| Taiko | Mixkit 558 / 562 at normal speed, alternating, 0.35–0.4 s, LP 2 kHz, −7 | accents, build layers, the bonk, the steps |
| Roll | Mixkit 577, the 2.6 s to its peak, LP 1.8 kHz | once: into the stop before "around" |
| Riser | `riser_trailer`, LP 1.4 kHz | ends dead at stops (clouds?, mountain., "it", too.) |
| Rewind | `cymbal_crash_pd` reversed, last 0.45 s / 0.9 s | the gag rewind and the Moon rewind |
| Crash | `cymbal_crash_pd`, LP 7 kHz, −14 | once: "Same" |
| Drone | `sub_rumble_hum` 0.8–6.0 s looped, **−27** (rev 2), +7 dB only in the three music-carried holds | the floor; gated by every stop |
| Tape-stop | the stem itself, 1 → 0 over "stopped," (0.45 s) | once |

**Levels and EQ in the stem:** presence carve −4 dB at 1.5–4.5 kHz; −8 dB below 70 Hz (rev 2), +3 dB at
90–220 Hz; filters and carve run on a circular pad so the seam is clean. Builds ride +2…+2.5 dB as `[[auto]]`.

**Mix:** bed_db 13, duck_db 4, attack 0.15, release 0.4, fade_in 0, fade_out 0, loop = true. Target
−16.5…−17 dB under speech.

## 5. Pause grammar

| situation | treatment | where |
|---|---|---|
| a question or answer lands (truth) | **dead stop** → downbeat + **BOOM** + fuller groove on the word | Moon 3.25, The Moon? 24.38, around 51.40, Same 103.84 |
| a held question | **music drops out** (drone too) | after "too?" 4.55–5.87 (BOOM tail only), after "hit us?" 30.00–31.32 |
| a command | dead stop → **kit impact** on the flash; the groove after it grows per shot | Fire 33.98, faster 38.18, fast 43.85 |
| waiting for the next shot | the TICK counts down 3 quarters | 36.22, 36.87, 37.53 → "faster" |
| a "what if it stopped" twist | **tape-stop** on "stopped," then dead while the Moon falls, kit impact on "crash" | 60.13–62.31 |
| rewind ("not what happens") | reverse swell ending where the replay ends | 16.05→16.50, 63.29→64.19 |
| a restated answer / the title line | soft drop: kick + taiko + groove, **no BOOM** | circle 74.22, gravity 109.28 |
| a landing | one kick on the landing frame | apple 12.73, ball 1 34.95, ball 2 39.48 (on the grid), apple 93.84, apple 111.04 |
| comic wait / the stated fact | the clock alone (quarters) | "And… no," 12.98–15.65 (stops on the freeze); "checked." 82.70–83.35; "gravity" 109.93… |
| a measurement | the stopwatch: real seconds, off-grid | 90.84 … 95.84 |
| time racing | TICK 16ths on the grid, layers per bar, LP opening 700 Hz → 3 kHz | "minute" 96.26 → "too." 102.09 |
| "weaker" | filter-down to 500 Hz, the grid runs on | "thousands" 87.15 → "second," 90.68 |
| the punchline | dead, one TICK on "lands", count-in into frame 0 | 114.22 → 117.63 |
| small or dense words | snare and rim out (kick, hand drum, TICK only) | "curves away beneath it", "Same pull", "five metres", S04 explaining |

## 6. Beat map (draft word times, video seconds; PoC-rendered)

"drop" = downbeat + kick (+2 dB) + taiko. Grid times are anchor + n × 0.652.

### S01 hook (0–5.83)
| time | words / picture | beat | events |
|---|---|---|---|
| **0.00** | frame 0, apple falling | **intro at full level, no fade**: drive feel, TICK 16ths, low drone | the count-in from 116.33 lands here |
| 0.65 | "this?" | beat 2: kick + taiko | |
| 1.96 | "falls" | beat 4: kick | |
| 2.41–3.25 | "does the" | **dead** | |
| **3.25** | "**Moon** fall too?" | **DROP 1** (re-anchor), drive for 2 beats | **BOOM −8** |
| 4.55–5.87 | 1.5 s hold on the Moon | **music drops out** (user request) | BOOM tail decays |

### S02 apple (5.87–25.96)
| time | words / picture | beat | events |
|---|---|---|---|
| 5.87 | "About 360 years ago," | soft re-entry on the same grid (one bar after "Moon"): pulse → drive | |
| 7.83 | "Newton" (portrait) | taiko accent | |
| 11.41 / 11.74 | whip back on "watching" | taiko pickup (2 hands) | no whoosh |
| 12.63 → 12.73 | "falling apple." apple lands | groove out; **landing kick** | |
| 13.04–15.00 | "And… no, it didn't hit him" | **the clock alone** (quarters) | bonk = taiko slap on "hit" 15.18 |
| 15.65 | "head." freeze | the tick that should fall here is skipped; **dead** | |
| 16.05–16.50 | rewind | | **reverse swell (0.45 s)** into "Earth" |
| 16.50 | "Earth pulls the apple down." | re-anchor, soft drop, drive | |
| 19.11 | "But how high does that pull reach?" | strip to pulse; ride −1.5 → +2 dB to 23.75 | |
| 21.72 / 23.02 | "The treetop?" / "The clouds?" | drive + taiko; + taiko 8ths from "clouds"; riser | |
| 23.75–24.38 | "The" | **dead** | |
| **24.38** | "**The Moon?**" | **DROP 2**, full (carries the 1.0 s hold and the swap) | **BOOM −6** |

### S03 falling and missing (25.96–78.5)
| time | words / picture | beat | events |
|---|---|---|---|
| 26.99 | "But if the Moon is falling," | drive | |
| 28.29–30.00 | "why doesn't it ever hit us?" | the clock alone; kick at 29.60 (the lurch ends) | |
| 30.00–31.32 | 1.0 s hold | **music drops out** (script NOTE) | |
| 31.32 | "Put a cannon on top of a very tall mountain." | pulse, ride −1 → +2; riser ends dead at 33.60 | |
| 33.60–33.98 | | **dead** | |
| **33.98** | "**Fire.**" flash | **kit impact**, nothing after (shot 1 is lonely) | |
| 34.95 | ball 1 lands | single kick | |
| 36.22 / 36.87 / 37.53 | "It falls back to the ground." | the TICK counts down | dead groove |
| **38.18** | "Fire it **faster.**" | **kit impact** + pulse → pulse + taiko → drive + taiko 8ths (shot 2 = the pulse) | ball 2 lands 39.48 = the grid's kick |
| 40.79 / 41.48 | "It lands farther away." | + taiko quarters, taiko pair on the mark pulses (41.48, 41.88), + taiko 8ths; riser ends dead on "it" 43.22 | |
| 43.22–43.85 | "it really" | **dead** | |
| **43.85** | "Now fire it really **fast.**" | **kit impact** + **the first full groove**, ride −1 → +2.5 dB | carries the 3.0 s flight |
| 46.46–49.66 | "The round Earth curves away beneath it." | full + taiko 8ths → drive + sn8 crescendo; snare out under the words; **the roll** ends dead at 49.66 | |
| 49.66–51.40 | "It falls all the way" | **dead** (1.7 s, voice alone) | |
| **51.40** | "**around.**" | **DROP 3**, full + wash | **BOOM −6** |
| 52.70 | "That's the Moon." | taiko accent | |
| 54.01–60.13 | "It's always falling … a kilometre every second." | drive → **drive2** + taiko 8ths from "racing" (56.6) | |
| 60.13–60.58 | "If it ever **stopped,**" | **tape-stop** | the Moon stops |
| 60.58–62.31 | "it would fall straight down and" | **dead** (the Moon falls in silence) | |
| **62.31** | "**crash** into Earth." | **kit impact**, tail only | |
| 63.29–64.19 | the Moon rewinds | | **reverse swell (0.9 s)** |
| 64.19 | the Moon moves again ("But" on beat 2) | re-anchor, **drive** | |
| 66.45–73.08 | "So every moment … Forward, and down." | **breakdown: the steps over ticks + shaker (pulse, kick muted)** (taiko on each "forward" 67.86 / 69.93 / 71.79, kick on each drop 69.15 / 70.86 / 72.75) | |
| 73.08–74.22 | "That makes a" | **dead** | |
| **74.22** | "**circle.**" | **soft drop**, full + wash (the steps blur in the hold) | no BOOM |
| 76.83 | "It keeps falling, and it keeps missing." | drive | |

### S04 same pull (78.5–108.8)
| time | words / picture | beat | events |
|---|---|---|---|
| 79.44 | "But is it the same pull as the apple's?" | **drive** (same grid since "circle") | |
| 82.05 | "Newton checked." | kick + taiko on "Newton" (on the beat) | |
| 82.70 / 83.35 | 1.0 s hold | **the clock alone** | |
| 84.01 | "The Moon is so far away," | drive, then **drive2** from 86.62, on "Moon" | |
| 87.15–90.68 | "thousands of times weaker. So in one second," | **filter-down to 500 Hz**, grid runs | |
| 90.68 | end of "second," | **dead stop** | |
| 90.84 … 95.84 | hold, "the apple falls about five metres.", "And in one whole" | **the stopwatch**: TICK every 1.000 s; apple lets go on 92.84, **lands on 93.84 with a kick** | |
| 96.26 | "**minute**," | soft re-entry, pulse → drive (16th TICKs = the clock races, 6× the stopwatch), LP 700 Hz opening to 3 kHz | |
| 98.87 / 101.48 | "the Moon falls about five metres too." | + taiko quarters, + taiko 8ths (out under "five metres"); riser; ride −2 → +2.5 | "the" lands on the bar line |
| 102.09–103.84 | "The numbers match." | **dead**, two TICKs on the label pulses (102.61 tick, 102.97 tock) | |
| **103.84** | "**Same** pull." | **DROP 4, the biggest**: full + taiko quarters → 8ths, crash | **BOOM −4** + crash |
| 107.10 | "…to the Moon." dots arrive | last kick + one wash | |
| 107.05–109.28 | 1.5 s hold, "That's" | **dead** | |

### S05 sting and loop (108.8–117.63)
| time | words / picture | beat | events |
|---|---|---|---|
| 109.28 | "That's **gravity.**" | **soft drop** (kick + taiko), then **the clock alone** | no BOOM |
| 111.04 | "The apple falls." lands | single kick | mirrors S02's landing |
| 112.54 | "The Moon falls too." tilt up | + taiko quarters, LP opening with the tilt | |
| 114.22 | | **dead stop** ("It just never" dry) | |
| **115.30** | "It just never **lands.**" | **no drop**: one TICK | |
| 116.33 / 116.98 / 117.31 | 1.6 s hold, camera settles on frame 0 | TICK count-in on beats 3 and 4 of the last bar, soft taiko pickup on 4-and | the last bar runs 115.02 → 117.63 |
| **117.63 = 0.00** | **seam** | frame 0's downbeat **is** the missing landing | |

## 7. The loop

- The stem is rendered on a circular buffer exactly the **video stream** length (`video_length()`, 117.63 s
  in draft), so tails wrap onto frame 0 and first play = loop.
- The last bar is anchored backwards from the seam; nothing needs stretching. If the final render's length
  differs, re-running `make_beat.py <profile>` re-places it.
- `fade_in = fade_out = 0`, `loop = true` (duck envelope wraps across the seam).
- The draft video stream decodes to 3439 frames at a nominal 30 fps (29.24 fps average, so some frames
  are dropped or held). The seam uses the stream's end time, not the frame count; QA should still check that
  the final render is CFR.

## 8. Implementation plan (phase 2)

1. **Copy** (no downloads) into `videos\newton-moon\assets\sfx\`, and log them in `assets\LICENSES.md`
   (the source rows from ocean-waves / honest-map):
   - `beat\acoustic_kit\`: kick_stop_4/5, kick_reso_5/6, snare_center_{l,r}_{3,4}, snare_edge_{l,r}_{2,3},
     hat_open_{l,r}_2 (from ocean-waves), plus `LICENSE_acoustic_kit.txt`
   - `beat\`: taiko_dry, taiko_hand, roll_tension
   - `cinematic\`: clock_tick_close, impact_big_cine, heart_deep_impact, sub_drum_bass_hit, sub_rumble_hum,
     riser_trailer, cymbal_crash_pd; rev 2 adds `beat\acoustic_kit\` snare_rim_l_2, snare_rim_r_4, hat_closed_{l,r}_{2,3}
2. **`sound\make_beat.py`** (written, PoC-tested): without `--poc` it writes `build\beat\beat_stem_<profile>.wav`,
   `assets\sfx\cinematic\boom_fall.wav` (derived from Mixkit 788 + 498, logged as such),
   `sound\music_automation_beat.toml` (one `[[seg]]` + `[[auto]]` rides: 19.11→23.75, 31.32→33.60,
   43.85→49.66, 96.26→102.09) and `sound\sfx_boom.toml` (4 cues: B01.2 moon −8, B02.3 moon −6,
   B03.8 around −6, B04.7 same −4, all `align = "peak"`).
   Before rendering, re-measure the scene event offsets at the top of the script (apple landing in S02,
   ball 1 landing) from the scenes.
3. **`project.toml [mix]`** (replaces the placeholder):
   ```toml
   procedural_sfx = false
   sfx_cues = "sound/sfx_boom.toml"
   music_automation = "sound/music_automation_beat.toml"
   music_start = 0.0
   bed_db = 13.0
   duck_db = 4.0
   attack = 0.15
   release = 0.4
   fade_in = 0.0
   fade_out = 0.0
   loop = true
   ```
   `[metadata] music_credit`: Original beat built from sampled drums: "Acoustic Kit Two Handed" (Renoise, CC0)
   and Mixkit sound effects (Mixkit Free License).
4. `vid mix newton-moon draft` → audiograms S01–S05 → check list (drops ±20 ms, dead stops, 1.5–4.5 kHz under
   stressed words, 80–250 Hz present, seam continuous, music −16…−18 dB under speech) → ≤ 3 rounds →
   `vid qa` → audio-only preview `build\mix\audio_draft.m4a` for the user. Then LICENSES.md, decisions.md, NOTES.md.

**PoC results (on-disk sounds, `build\beat\poc_cards.png`):** every dead stop measures below −128 dBFS (v1 and v2); 80–250 Hz is 3.7 dB (v1) / 9.8 dB (v2) above
30–80 Hz; 1.5–4.5 kHz is 23 dB (v1) / 21.5 dB (v2) under the bass band; the seam card shows the count-in
ticks running into frame 0's downbeat. v1 is kept as `beat_poc_v1.wav` / `poc_cards_v1.png`.

## 9. Download request

**None needed.** Every sound is already on disk, licensed in honest-map / ocean-waves (Renoise kit CC0,
Mixkit Free License, Commons public domain). Total: **0 bytes**.

| file | URL | bytes (HEAD) | licence | why |
|---|---|---|---|---|
| (none) | | 0 | | the TICK, BOOM parts, kit, risers, crash and drone are all on disk |

---

## SFX layer (revision 3, 2026-11-23): real story sounds, above all the cannon

**Why:** the user asked for real sound effects, "especially in canon scene". This overrules "the cannon
is the kit only". The kit impact stays under each shot as the musical downbeat. A real blast now plays on
top of it.

**What doesn't change:** the beat, the TICK and the BOOM (4×). Keep this layer sparse: one sound per
event, the same sample reused per event type, and escalation by gain and rate, not by new sounds.

**Masking:** the three flashes land inside the command words ("Fire." 33.93–34.38, "faster."
38.18–38.72, "fast." 43.85–44.39). Each blast is low-passed at 1.4 kHz, so the body and boom stay and
the crack is withheld. Everything else that sits under a word is low-passed at ≤ 2 kHz or high-passed
at ≥ 4.5 kHz. The scene timing is unchanged.

**Plumbing:** kit.mix reads one `sfx_cues` file. `make_beat.py` will merge the hand-written
`sound/sfx_story.toml` and its own generated BOOM cues into `sound/sfx_cues.toml`, and
`[mix] sfx_cues` points there. No kit change is needed.

### Event times

From `scenes/s03_throw.py`, `s02/s04/s05`, and the draft word times.
- **Cannon flashes:** t_f = "Fire"+0.05 = 33.98, "faster" = 38.18, "fast" = 43.85. Recoil on each shot.
- **Ball landings:** flight time = (len(throw_path) − 1) × 7.5 / 1400.
  - Ball 1 (v 0.45): ≈ 0.95 s, so it lands at ≈ 34.93.
  - Ball 2 (v 0.72): ≈ 1.26 s, so it lands at ≈ 39.44.
  - Phase 2 recomputes both with the real muzzle.
- **Ball 3:** orbits for 7.55 s and closes the circle on "around" (51.40).
- **Mountain:** rises over t_top − 0.3 → +1.2 (31.77–32.97).
- **Cannon roll-in:** t_mount − 0.4 → +0.8 (32.78–33.58).
- **The Moon:** stops on "stopped" (60.13). It falls from "straight" − 0.1 and crashes at "crash"+0.05
  (62.31), with a camera shake. It rewinds 63.29–64.19.
- **Apple landings:** S02 12.73, S04 93.84, S05 111.04. S01's apple lands off-frame, so it gets no SFX.
- **S02 whip pan:** 11.31–12.0.

### Cue list (`sound/sfx_story.toml`)

Gains are in dB vs the voice speech RMS, as in kit.mix. "pk" = `align = "peak"`.

| time | event | file | gain | rate | filters / trim |
|---|---|---|---|---|---|
| 11.40 | S02 whip back to the tree | on disk `whoosh_cine_fast` (Mixkit 1492) | −18 | 1.0 | HP 4.5 kHz (over "watching"), dur 0.6 |
| 12.73 | S02 apple lands in the grass | **dl** `grass_heavy_step` (Mixkit 1922) | −16 | 1.0 | LP 1.5 kHz (under "apple."), pk |
| 31.77 | the mountain rises | on disk `sub_rumble_hum` (Mixkit 2297) | −14 | 1.0 | LP 400, from 0.3, dur 1.5, fade_in 0.3, fade_out 0.6 |
| 32.78 | the cannon rolls onto the summit | **dl** `creak_wood_scrap` (Mixkit 3157) | −22 | 1.0 | LP 1.5 kHz (under "tall mountain"), dur 0.8, fade_out 0.2 |
| **33.98** | **SHOT 1 blast** | **dl** `cannon_fire_oga` (OGA "Cannon fire") | **−10** | 1.08 (smaller) | LP 1.4 kHz, pk on the flash |
| 34.53 | shot 1 recoil settles | **dl** `creak_short` (Mixkit 176) | −20 | 1.0 | LP 3 kHz (after "Fire." ends) |
| 34.13 | ball 1 flight | on disk `whoosh_deep_air` (Mixkit 2604) | −16 | 1.0 | LP 4 kHz, dur 0.85, fade_in 0.1, fade_out 0.35 |
| 34.93 | ball 1 lands | **dl** `hit_gravel` (Mixkit 756) + **dl** `debris_dust_short` (Mixkit 404) | −14 / −22 | 1.0 | LP 2 kHz (distant) / HP 300, LP 5 kHz, dur 1.2 |
| **38.18** | **SHOT 2 blast** | `cannon_fire_oga` | **−7** | 1.0 | LP 1.4 kHz, pk |
| 38.73 | shot 2 recoil | `creak_short` | −18 | 1.0 | LP 3 kHz |
| 38.33 | ball 2 flight | `whoosh_deep_air` | −14 | 0.9 (longer) | LP 4 kHz, dur 1.15, fade_out 0.4 |
| 39.44 | ball 2 lands | `hit_gravel` + `debris_dust_short` | −12 / −19 | 1.0 | as shot 1 |
| **43.85** | **SHOT 3 blast** (the biggest) | `cannon_fire_oga` | **−5** | 0.9 (deeper) | LP 1.4 kHz, pk |
| 44.40 | shot 3 recoil | `creak_short` | −16 | 1.0 | LP 3 kHz |
| 44.00 | ball 3 flight that thins as it circles | on disk `swoosh_long_sweep` (Mixkit 167) | −13 | 1.0 | LP 4 kHz, fade_in 0.1, fade_out 3.0 (gone by ~47.4, when "The round Earth" starts) |
| 62.31 | **the Moon crashes** | **dl** `explosion_rocks_debris` (Mixkit 1703) | −7 | 0.9 | LP 1.8 kHz (under "into Earth."), pk, dur 1.6 incl. tail, fade_out 0.5 (ends before the rewind at 63.29) |
| 63.29→64.19 | the rewind | the kit's reverse swell (unchanged) | | | |
| 93.84 | S04 apple lands (panel) | `grass_heavy_step` | −18 | 1.0 | LP 1.5 kHz (under "five metres"), pk; with the stopwatch tick and kick |
| 111.04 | S05 apple lands | `grass_heavy_step` | −16 | 1.0 | LP 1.5 kHz (under "falls."), pk |

The blasts escalate: −10 / −7 / −5 dB and rate 1.08 / 1.0 / 0.9 (smaller → bigger). The music behind
each shot also grows (nothing, the pulse, the full groove). Balls 1 and 2 get a landing thud with a little
dust; ball 3 never lands, so its sweep thins out.

### Download request (HEAD-checked 2026-11-23, nothing downloaded)

| file (save as) | URL | bytes | licence (quote) | use |
|---|---|---|---|---|
| `cinematic/cannon_fire_oga.ogg` | https://opengameart.org/sites/default/files/cannon_fire_0.ogg (page: /content/cannon-fire, by Thimras) | 179,939 | CC0: "copy, modify, distribute and perform the work, even for commercial purposes" | the cannon blast ×3 |
| `cinematic/hit_gravel.mp3` | https://assets.mixkit.co/active_storage/sfx/756/756-preview.mp3 ("Falling hit on gravel") | 43,846 | Mixkit Free: "fine to use our sound effects in video projects" | ball landings |
| `cinematic/debris_dust_short.mp3` | https://assets.mixkit.co/active_storage/sfx/404/404-preview.mp3 ("Dusty debris short fall") | 56,264 | Mixkit Free (as above) | dust on the landings |
| `cinematic/creak_short.mp3` | https://assets.mixkit.co/active_storage/sfx/176/176-preview.mp3 ("Short creaking floorboard") | 25,365 | Mixkit Free | carriage recoil ×3 |
| `cinematic/creak_wood_scrap.mp3` | https://assets.mixkit.co/active_storage/sfx/3157/3157-preview.mp3 ("Creaky wooden scrap") | 51,082 | Mixkit Free | the cannon rolling in |
| `cinematic/explosion_rocks_debris.mp3` | https://assets.mixkit.co/active_storage/sfx/1703/1703-preview.mp3 ("Explosion with rocks debris") | 350,345 | Mixkit Free | the Moon's crash |
| `cinematic/grass_heavy_step.mp3` | https://assets.mixkit.co/active_storage/sfx/1922/1922-preview.mp3 ("Heavy grass step") | 20,249 | Mixkit Free | apple landings ×3 |

**Total: 727,090 bytes (0.69 MiB), 7 files.**

**Alternates** (only if a pick fails on the cards; not requested now):
- Wikimedia Commons `01_Salute_Cannon_Reveille.ogg`, a real US Military Academy salute cannon. Public
  domain. Only its first shot would be used; the rest is a bugle.
  https://upload.wikimedia.org/wikipedia/commons/2/2d/01_Salute_Cannon_Reveille.ogg, 951,153 bytes.
- Mixkit 1686 "Underground explosion impact echo" (133,619 bytes) for the crash.
- Mixkit 390 "Falling on undergrowth" (18,896 bytes) for the apples.

**Searched and not usable:**
- Mixkit has no real cannon; its "cannon" tag is a laser.
- Commons "Sexton artillery firing" is CC BY-SA, so it's out.
- Pixabay and Freesound were not tried (they block scripts or need a login).
- OGA's "battle-at-sea" `cannon_fire_1.ogg` is the same size as `cannon_fire_0.ogg` (it's the same
  file).

### As built (phase 2, 2026-11-23)

See `sound_design.md`. Deviations from the cue list and beat map above:
- Blasts at −8 / −5 / −3 dB (not −10 / −7 / −5).
- Snare, rim and snare-edge muted under "Moon", "The Moon?" and "around."
- The "minute" low-pass opens from 4.5 kHz (not 700 Hz).
- The cues are merged into the generated `sound/sfx_cues.toml`.
