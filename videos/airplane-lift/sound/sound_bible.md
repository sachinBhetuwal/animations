# Sound bible: airplane-lift ("Air on the wing")

Stage 5, phase 1 (design only), 2026-11-27. Nothing downloaded, nothing mixed, no file outside
`sound/` written. Method: `.claude/skills/short-sound/`. Picture: `build/final/stitched.mp4`
(87.567 s, 30 fps, narration only). Times are global seconds from `build/mix/timeline_final.json`
(words), the scene files (events) and frames of the final video. The main hits were checked on frames
(cross 3.43, finish line 9.77, shatter 13.77, cross 14.10, gold on the line 26.73, lift arrow
50.90 and 80.87); the rest come from the scene code.

## 0. Spotting verdict

1. Voice only now: none of the flows, aircraft, water, breaks or arrows has a sound.
2. The story is a myth broken (S01), the experiment (S02), the push (S03), the flip and loop (S04).
   Energy should rise to "up" (51.99), mirror it at "up" (82.06), then hand back to frame 0.
3. Real pauses are few (2.3, 12.55-13.0, 25.72-25.99, 32.2-32.9, 50.12-50.45, 80.3-80.57), so most
   stops carry on under dry words and drop on the reveal word.
4. Biggest silent pictures: smoke flooding in (21.4), puff race (24.4-29.4), canoe stroke
   (43.3-47.5), jet roll (18.7-19.6), wing roll (72.3-73.7), Cessna and air cubes (60-67).
5. Risk: wind is broadband and masks speech more than an engine or drums. Carve 1-4.5 kHz.

## 1. Concept

**"Air on the wing": the wind tunnel is the instrument.** A real rush of air is the floor of the
whole video and does what the smoke does (floods in, freezes, speeds up, dives, stops). Under it a
sparse non-melodic half-time beat; the reveals are a heavy air stroke, as if one wingbeat threw the
air down.

### Two signature sounds

| | what | used | rule |
|---|---|---|---|
| **AIR** (floor) | real wind recording, high-passed 150 Hz | every tunnel shot; a thinner, brighter version in the sky; off on the lake | follows the smoke on screen; cut dead at every stop; seamless across the loop |
| **WHUMP** (hit) | layered wing stroke: large-wing flap + bird-wing air + low taiko (pitched down) + kick sub | **4 times only**: "wrong" 3.43, "happen" 14.10, "up" 51.99, "up" 82.06 | identical every time, peak on the word; -6 dB vs voice (51.99: -4); tail carved at 1.5-4.5 kHz |

Not reused as signatures: honest-map/newton TICK and BOOM, ocean-waves SPRAY (hats) and BREAK
(`impact_drum_deep`, `impact_whoosh_deep`), survivorship ENGINE and CLANG. The propeller loop
appears only as the subject sound of the Cessna shot (7 s). No hats, clock or deep-drum impact here.

## 2. Tempo, grid, kit

- **140 BPM, half-time** (felt 70): beat 0.4286 s, bar 1.714 s. One tempo.
- Frame 0 to the first drop = 2 bars (3.429; the cross lands at 3.433).
- It also falls well later: 14.10-21.40 = 17.0 beats, 51.99-63.15 = 26.0, 63.15-80.32 = 40.1.
- Re-anchor a downbeat on: 3.43, 14.10, 21.40, 26.73, 33.33, 39.29, 51.99, 63.15, 82.06, 84.98.
  The last block is anchored back from the seam: 84.98-87.567 = 6 beats at 139.2 BPM (+0.6 % stretch).

| voice | sample (all on disk) | role |
|---|---|---|
| kick + sub | `kick_stop_4/5`, `kick_reso_5` + `sub_drum_bass_hit` | heartbeat; 80-250 Hz kept for phones |
| rim | `snare_rim_l_2`, `snare_rim_r_4` | quiet 8ths, the pulse |
| snare | `snare_center_l/r_3`, `snare_edge_l/r_2/3` | beat 3 (half), 2+4 only in payoffs, crescendos |
| hand drums | `taiko_dry`, `taiko_hand` | build layers, the arrow strokes, the air cubes |
| swells | `cymbal_crash_pd` reversed (low-passed 3 kHz), `riser_trailer` (low-passed 1.4 kHz), `whoosh_cine_fast` | into drops only |
| roll | `roll_tension` | once, into 51.40 only if the swell reads thin |

Patterns: `intro` (kick lub-dub, rim 8ths) · `half` (explaining) · `full` (payoffs) · `build`
(hand drums quarters, then 8ths) · `heart` (kick lub-dub only) · `light` (soft kick, rim on 4).

## 3. Pause grammar

| situation | treatment | where |
|---|---|---|
| the big reveals | **dead stop** (voice only, beat + air + effects at zero), drop on the word | S1-S5 below |
| "except it doesn't": the twist | tape-stop 12.90-13.30 (beat and air wind down as the smoke freezes), then dead | S2 |
| mirrored payoff | same shape twice: dead, 0.6 s reverse swell, WHUMP on "up" | S4, S5 |
| smaller reveal | beat out, the air keeps going and rises, drop without WHUMP | 25.75-26.73, 62.80-63.15 |
| source switches on | air closed until the word | 20.84-21.40 |
| doubt, question, pressure | low-pass the groove | 30.2-32.2, 56.0-58.0 |
| the closing line | breakdown to air + heartbeat | 83.78-84.98 |

| stop | dead from | to | drop | length | picture inside the silence |
|---|---|---|---|---|---|
| **S1** | 2.34 (after "fly") | 3.43 | WHUMP "wrong" | 1.09 | dashes turn red and snap |
| **S2** | 13.30 (tape-stop from 12.90) | 14.10 | WHUMP "happen" | 0.80 | cracks, dashes shatter (deliberately silent) |
| **S3** | 32.20 (after "up?") | 33.33 | downbeat + air "tilt" | 1.13 | reference line draws |
| **S4** | 50.12 (after "down,") | 51.40, swell to 51.99 | WHUMP "up" (biggest) | 1.28 + 0.59 | lift arrow starts rising at 50.9 |
| **S5** | 80.32 (after "downward,") | 81.40, swell to 82.06 | WHUMP "up" | 1.08 + 0.66 | lift arrow rises, locks |

A level check of the final audio puts the voice onsets at "happen", "tilt" and both "up" within about
0.1 s of the word times ("Except" really starts at 13.0, not 12.90); "wrong" has no clear onset
(it runs on from "completely"). Verify each drop on the phase 2 audiogram.

## 4. Beat map

AIR levels are given in section 5. "whip" = the same `whoosh_deep_air`, peak on the cut, every time.

### S01 · 0.00-20.73

| t | word / picture | beat | air, subject, effects |
|---|---|---|---|
| 0.00-2.34 | "The reason you were taught airplanes fly"; dashed path draws 0.09-1.1, gold dot 1.14-2.2 | `intro` at full level from frame 0 | AIR full from frame 0; rim to 16ths with the dot |
| **2.34-3.43** | "is completely"; path red 2.64, snaps 3.0 | **S1 dead** | |
| **3.43** | **"wrong"**, cross lands, camera shakes | **drop**, `full` 1 bar | **WHUMP 1**; AIR back |
| 4.00-4.70 | red pieces blow away | `half` | air gust, rising then settling |
| 4.40-5.85 | camera swings to side view | `half` | AIR tone moves from wide to close |
| 6.23-6.80 | "story"; smoke dims | | AIR -2 dB with it |
| 7.09-7.73 | dots arrive, part on "splits" | | soft two-hand rim pair at 7.73 |
| 9.74-10.2 | finish line drops ("race") | | one low hand-drum knock at 9.95 |
| 11.24 | dots reach the line ("back") | | one quiet rim accent (the ping) |
| 12.05, 12.41 | "Sounds neat", dots pulse | beat thins | two soft taps on the pulses |
| **12.90-13.30** | "Except", everything freezes | **tape-stop** | AIR tape-stops with the smoke |
| **13.30-14.10** | "it doesn't"; shatter 13.77 | **S2 dead** | |
| **14.10** | **"happen"**, cross slams | **drop** | **WHUMP 2**; AIR back as the shards blow |
| 14.81 | whip to the sky | `light` | whip; tunnel AIR out, open-sky air in |
| 15.1-18.3 | paper dart arrives, tips up 16.86, leaves 17.8-18.3 ("flat paper planes fly") | `light` | paper flutter, in from the right, lifts with the climb, trails out |
| 18.1-18.75 | gap after "fly?"; jet enters 18.33 | rim only | jet pass swells in the gap, peak 18.75 on "jets" |
| 18.72-19.58 | jet rolls inverted ("upside") | `light` | pass pitch bends down through the roll |
| 19.6-20.6 | holds inverted | | jet recedes |

### S02 · 20.73-29.87

| t | word / picture | beat | air, subject, effects |
|---|---|---|---|
| 20.73 | whip to the tunnel | out | whip |
| 20.84-21.40 | "Watch what"; nozzles light top to bottom | out | tunnel fan spools up, no air rush yet |
| **21.40** | **"actually"**, smoke bursts out | **drop** (`half`, no WHUMP) | AIR opens, rising with the front to 23.1 |
| 23.13-24.38 | "Air over the top"; puff forms, splits 24.38 | `half`, rim 8ths | one soft air puff at the split |
| 24.7-25.75 | gold surges up the curve | `build` | air sweep starts, rising |
| 25.75-26.73 | "It rockets" | **beat out** | air only, rising |
| **26.73** | **"past"**, gold crosses, line flares | **drop** `full` | sweep peaks |
| 27.0-28.2 | camera pulls back ("long before") | `half` | |
| 29.23 | cyan crosses at last ("gets there") | thin | one dull low drum, quiet |

### S03 · 29.87-67.13

| t | word / picture | beat | air, subject, effects |
|---|---|---|---|
| 30.17-31.47 | "So what actually holds"; wing eases level | `half`, low-pass closing 20 kHz to 600 Hz | AIR softens |
| 31.69-32.18 | wing sags on "up?" | | AIR pitch dips about 15 % with the sag |
| **32.20-33.33** | "Look at the" | **S3 dead** | |
| **33.33** | **"tilt"**, wing pitches up | **drop** | AIR back, brighter through the pitch to 34.3 |
| 35.48 | gold dye floods the top | `build`: kick half + quarters | soft air sweep |
| 37.92 | cyan underneath ("angled bottom") | + hand-drum 8ths | second, lower sweep |
| **39.29** | **"bend"**, both pour down | small drop `full` | |
| 41.68 | surge ("downward") | | falling air whoosh, peak 41.75 |
| 42.53 | whip to the lake | `light`, 3 dB lower | whip; AIR off; quiet water bed |
| 43.27 | blade bites ("paddling") | | splash |
| 44.28-45.53 | sweep back ("push water backward") | | one long paddle stroke, peak about 44.9, foam |
| 45.96-47.5 | canoe surges ("water pushes you forward") | | water rush swells, peak 46.45, light drips as blade leaves |
| 47.87 | whip back | `half` returns | whip; AIR in |
| 48.42 | "here"; wake pulse | | air pulse |
| 49.23, 49.55, 49.87 | "Push air down", three arrows | beat thins | three different low drums falling in pitch, with a downward air stroke |
| **50.12-51.40** | "and the air pushes the"; arrow rises | **S4 dead** | |
| 51.40-51.99 | "wing" | reverse swell only | |
| **51.99** | **"up"**, wing heaves | **drop** `full`, loudest bar | **WHUMP 3** (-4 dB); AIR at its widest |
| 53.18-56.28 | "speeds up", puffs race over the top | `half` | AIR speeds up (pitch and brightness up), settles by 56.3 |
| 56.03-57.0 | "dropping the pressure above", violet cloud | low-pass to 900 Hz | hollow reverse suck, peak on "above" 57.0 |
| 58.18, 58.48, 58.78 | "pushes from below", three arrows up | filter reopens | three soft low drums rising in pitch |
| 60.02 | whip to the sky | `light` | whip |
| 60.0-67.1 | Cessna flies in (peak 61.0), rocks 61.0-62.2 | `light` | real fly-in pass, then light propeller loop; open-sky air |
| 61.6-62.7 | downwash streams down | | air sheet falling away |
| 62.80-63.15 | "over" | beat out, reverse swell | propeller stays |
| **63.15** | **"three"**, cube 1 | **drop** | drum + sub on the cube |
| 63.76, 64.17 | cubes 2 and 3 | `half` | same drum, alternate hands |
| 65.02-65.7 | cubes fall | | low falling whoosh |
| 65.47, 65.87, 66.27 | "every single second", new cubes | | the same drum, lighter each time |

### S04 · 67.13-87.567

| t | word / picture | beat | air, subject, effects |
|---|---|---|---|
| 67.13-68.6 | whip; dart glides in, settles on the sting | `half`, light | whip; AIR; the same paper flutter as at 15.1 |
| 69.29-70.13 | "flies", dart pitches, smoke bends | | AIR brightens and tilts down |
| 69.86-70.43 | dashed hump draws (gap before "no") | rim 8ths | |
| 70.68 | "curved", small cross | | one rim crack (not WHUMP) |
| 71.03-71.38 | lift arrow ("top needed") | | short rising air swish |
| 72.0-72.6 | dart lifts away, wing arrives | | flutter leaves upward |
| 72.31-73.71 | "Flip a stunt plane upside down?", wing rolls | `half`, filtered | **roll sweep** (`swoosh_long_sweep`), peak 73.0 flat-on; air churns |
| 74.21-75.91 | "The pilot", small jet crosses | | distant jet, the same recording, low-passed |
| 75.06-76.46 | "tilts the nose up", wing pitches | `build` | AIR brightens with the pitch, bump 76.46 |
| 77.23-80.32 | "The inverted wing still bends air"; puff 78.0 | `half` | soft air puff |
| 79.61, 79.88, 80.15 | "downward", three arrows | | the same three drums as 49.23 |
| **80.32-81.40** | "so lift still" | **S5 dead** | |
| 81.40-82.06 | "points" | reverse swell only | |
| **82.06** | **"up"** | **drop** `full` 1 bar | **WHUMP 4**; AIR back |
| 82.78-83.63 | "Not a race", wing rolls upright | `full` ends 83.78 | the roll sweep again, shorter |
| 83.78-84.98 | "across the top"; race dashes flicker, swept 84.4 | **breakdown** `heart` | AIR; one air swipe at 84.4 |
| **84.98** | **"tilted"**, arrows punch in 84.98/85.23/85.48 | soft drop: `intro` pattern | the three drums, quieter; no WHUMP |
| 85.43-86.9 | lift arrow, "throwing air at the ground" | `intro` | AIR builds |
| 86.88-87.33 | arrows blow downstream, camera home | `intro` | air gust that settles into frame 0's level |
| 87.567 | = frame 0 | bar line | no fade |

## 5. Subject sounds and levels

Level = loudness against the speech, measured above 200 Hz.

| sound | source | in gaps / under words | treatment |
|---|---|---|---|
| tunnel AIR | wind 2658 (alt 1267) | -11 / -13.5; surges up to -9 | HP 150, -6 dB at 1.5-4.5 kHz; speed-up and tilt = varispeed + high shelf; crossfaded loop segments, no audible repeat |
| tunnel fan | fan 1832 | -14, 20.8-23 only | spool-up, then buried in AIR |
| open-sky air | same wind, HP 400 | -16 | sky shots |
| paper plane | paper-in-wind 2653 | -11 | same cut both times |
| jet | jet 1580 | -9 peak (18.75); -16 (74.9) | peak-aligned, pitch bend |
| Cessna | disk: `flyby_pass`, `engine_prop_loop` | -10 | HP 180 so it is not sub only |
| paddle | splash 1311, strokes 1181 | -9 splash, -11 stroke and rush | the only close, wet sound |
| lake bed | quiet part of 1181 (alt 3126) | -18 | |
| whips, roll | disk: `whoosh_deep_air`, `swoosh_long_sweep`, `swoosh_cine_wind` (swipe) | -10 | one file per job |
| WHUMP | layered | -6 (51.99: -4) vs voice peak-RMS | |

- Beat stem: **-15.5 dB under speech** (window -14.5 to -17); carve 1.5-4.5 kHz by -4 dB; -6 dB
  below 70 Hz, +3 dB at 90-220 Hz.
- Voice at least 10 dB over everything else at 1-4 kHz while a word is spoken.
- Subject sounds duck 2.5 dB under words (attack 0.12, release 0.35); passes and splashes sit in
  gaps where the picture allows.

## 6. Loop

- Both stems are rendered on a circular buffer of exactly the mix length (87.567 s), so tails and
  reverbs wrap onto frame 0. `loop = true`, `fade_in = fade_out = 0`.
- The last block (84.98-87.567) plays the frame-0 `intro` pattern, 6 beats, ending on the bar line.
- AIR: same source position, level and filter at 87.567 as at 0.0 (equal-power crossfade across the
  seam, mirroring the picture's smoke-clock crossfade at 86.4-87.4).
- The seam's downbeat is frame 0's kick. No hit on the seam.

## 7. Implementation (phase 2, no `kit/` or `scenes/` change)

1. Download the approved files into `assets/sfx/air/` and `assets/sfx/subject/`; verify byte sizes;
   unpack the zip into its own folder and take only the audio. Card everything
   (`kit.audiogram card`) and reject takes that are mostly below 200 Hz, have voices, birds or music,
   or sound-card as synthetic.
2. Copy from disk into `assets/sfx/` and log in a new `assets/LICENSES.md`:
   - honest-map: the acoustic kit samples above, `taiko_dry`, `taiko_hand`, `roll_tension`,
     `sub_drum_bass_hit`, `riser_trailer`, `cymbal_crash_pd`, `whoosh_deep_air`,
     `swoosh_long_sweep`, `swoosh_cine_wind`, `whoosh_cine_fast`.
   - survivorship-bias: `flyby/flyby_pass.mp3` (Mixkit 3170), `new/engine_prop_loop.mp3` (Mixkit 1571).
3. `sound/make_beat.py` reads word times from `kit.mix.timeline` (picture offsets from section 4)
   and writes `build/beat/beat_stem_final.wav`, `subject_stem_final.wav`, `whump.wav`,
   `sound/music_automation_beat.toml` (one `[[seg]]`, no extra gating beyond the stops) and
   `sound/sfx_air.toml` (cue 1: the subject stem at B01.1 offset 0, its `gain` computed to undo
   `cue_track`'s loud-part normalisation; cues 2-5: WHUMP, `align = "peak"`). Stops and tape-stop
   are made in the stems, because `kit.mix` `[[silence]]` cannot keep the air while muting the beat.
4. `project.toml` `[mix]`: `bed_db = 12`, `duck_db = 4`, `attack = 0.15`, `release = 0.4`,
   `loop = true`, `fade_in = 0`, `fade_out = 0` (tune `bed_db` to the -15.5 target).
5. `vid mix airplane-lift final`, audiograms per section, at most 3 rounds; send
   `build/mix/audio_final.m4a` first.

Checks: -14 LUFS, -1 dBTP, linear; five stops below -90 dBFS; drops within 20 ms; beat and subject
levels as above (subject measured above 200 Hz); 80-250 Hz present; no same sample repeating faster
than 0.5 s (the arrow triples use three different drums or hands); seam continuous.

## 8. Download request (nothing downloaded)

Byte sizes from HEAD requests on 2026-11-27 (all HTTP 200). "star" = needed; "alt" = to compare by
sound card. Mixkit direct URL = `https://assets.mixkit.co/active_storage/sfx/N/N-preview.mp3`.
Licence "Mixkit" = Mixkit Sound Effects Free License, proof https://mixkit.co/license/.

| pick | local name | title / role | direct URL | source page | bytes | licence + proof |
|---|---|---|---|---|---|---|
| star | `wind_ambience.mp3` | "Wind blowing ambience" 1:01, **AIR** | https://assets.mixkit.co/active_storage/sfx/2658/2658-preview.mp3 | https://mixkit.co/free-sound-effects/wind/ | 1,880,530 | Mixkit, https://mixkit.co/license/ |
| star | `fan_starting.mp3` | "Stove extractor fan starting" 0:10, spool-up | https://assets.mixkit.co/active_storage/sfx/1832/1832-preview.mp3 | https://mixkit.co/free-sound-effects/fan/ | 231,966 | Mixkit |
| star | `wings_flap_large.zip` | "Large Wings Flap", **WHUMP** | https://opengameart.org/sites/default/files/wings_flap_large.zip | https://opengameart.org/content/large-wings-flap | 97,610 | CC0 (page licence field) |
| star | `wings_movement.mp3` | "Fly wings movement" 0:05, WHUMP air layer | https://assets.mixkit.co/active_storage/sfx/2697/2697-preview.mp3 | https://mixkit.co/free-sound-effects/wings/ | 133,978 | Mixkit |
| star | `jet_flyover.mp3` | "Fast jet engine flying over" 0:16 | https://assets.mixkit.co/active_storage/sfx/1580/1580-preview.mp3 | https://mixkit.co/free-sound-effects/jet/ | 500,820 | Mixkit |
| star | `paper_wind.mp3` | "Papers blowing in the windstorm" 0:05 | https://assets.mixkit.co/active_storage/sfx/2653/2653-preview.mp3 | https://mixkit.co/free-sound-effects/paper/ | 163,483 | Mixkit |
| star | `swim_loop.mp3` | "Sea swimming loop" 0:10, paddle strokes | https://assets.mixkit.co/active_storage/sfx/1181/1181-preview.mp3 | https://mixkit.co/free-sound-effects/water/ | 337,494 | Mixkit |
| star | `water_splash.mp3` | "Water splash" 0:01, blade bite | https://assets.mixkit.co/active_storage/sfx/1311/1311-preview.mp3 | https://mixkit.co/free-sound-effects/water/ | 52,302 | Mixkit |
| alt | `wind_mountain.mp3` | "Wind in the top of the mountain" 0:31 (AIR) | https://assets.mixkit.co/active_storage/sfx/1267/1267-preview.mp3 | https://mixkit.co/free-sound-effects/wind/ | 995,006 | Mixkit |
| alt | `dragonflap.wav` | "Dragon Flap" (heavier WHUMP) | https://opengameart.org/sites/default/files/dragonflap.wav | https://opengameart.org/content/dragon-flap-0 | 833,482 | CC0 (page licence field) |
| alt | `air_punch.mp3` | "Punch through air" 0:02 (WHUMP attack) | https://assets.mixkit.co/active_storage/sfx/2141/2141-preview.mp3 | https://mixkit.co/free-sound-effects/air/ | 29,127 | Mixkit |
| alt | `jet_landing.mp3` | "Landing jet flying whoosh" 0:11 | https://assets.mixkit.co/active_storage/sfx/1576/1576-preview.mp3 | https://mixkit.co/free-sound-effects/jet/ | 357,632 | Mixkit |
| alt | `water_flow.mp3` | "Water flowing ambience loop" 0:51 (lake, wake) | https://assets.mixkit.co/active_storage/sfx/3126/3126-preview.mp3 | https://mixkit.co/free-sound-effects/water/ | 1,693,046 | Mixkit |

**Totals: 8 needed files 3,398,183 bytes; 5 alternates 3,908,293 bytes; all 13: 7,306,476 bytes.**

### Not verified

- No candidate has been heard or carded; titles and page text are all that is known about them.
- **Mixkit's licence page was not re-read**: it answered a script with a bot check (and a later page
  request with HTTP 429); I did not get around it. Terms rely on the record of 2026-11-21 in
  `videos/honest-map/assets/LICENSES.md`. A human should open the page once before delivery.
- "Large Wings Flap": its page says it is based on a "chop sound by dave.des"; that origin's licence
  was not checked. "Dragon Flap": recorded or synthesised unknown.
- Not found on the allowed sites searched: a real wind-tunnel recording, a sail or flag snap, a real
  canoe paddle stroke. The wind, wing and swimming files stand in for them.
- Whether `flyby_pass` / the propeller loop sound like a light single-engine plane is unconfirmed.

Fallbacks: weak splash/strokes: OpenGameArt "40 CC0 water / splash / slime SFX" (2,259,262 bytes,
not in the request). WHUMP flaps rejected: build it from `whoosh_deep_air` + low taiko + kick sub
(on disk), after telling the user.
