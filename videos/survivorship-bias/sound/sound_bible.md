# Sound bible: survivorship-bias ("Engine and steel")

Stage 5, 2026-11-26. **Design and downloads approved by the user; audio preview built, the user
approved preview v4 ("Sounds good", 2026-11-26).** v5 puts that sound on the finished draft
picture, **approved by the user ("Sounds good", 2026-11-26)**: `sound/preview/video_preview_v5.mp4` (57.37 s), made by
`sound/make_beat.py draft`. Nothing in `build/` or `project.toml` changed.
Method: `.claude/skills/short-sound/`.

**Preview, as built** (differs from the plan below where noted):
- -13.9 LUFS, -1.3 dBTP, all five stops dead.
- ENGINE = "Propeller engine loop", not "War plane loop": the war loop is mostly below 120 Hz and
  would hardly play on a phone (sound card).
- CLANG = factory strike + submarine body + deep drum, front-loaded. `clang_hammer` unused.
- Stop 1 is fully dead (no whoosh).
- **v2 (user: "i still don't hear the sound effects of planes"):** the engine had been 20-27 dB
  under the voice above 200 Hz. It now has its own level (about 14 dB under speech with the passes),
  is brighter, and has plane passes: fly-in, descent, take-off, landing, leaving, climb, three dives,
  fly-past. Beat up 2.5 dB (about 14.5 dB under speech). v1 kept as `audio_preview_v1.m4a`.
- **v3 (user: "Download the fly-bys"):** the plane passes are now real recordings (Mixkit
  "Aircraft flyby", "Low airplane flying over", "Vintage airplane landing"), pitch-glided where the
  picture climbs or falls; dives keep the falling engine with a real pass over it. Passes and engine
  about 10 dB under speech; voice 10 dB over everything else at 1-4 kHz. `audio_preview.m4a` =
  v2 kept.
- **v4 (S03 airfield reworked in Build):** take-off swell from 16.10, two tyre thumps at 17.83 and
  18.25 (instead of the beat's soft taps), the big lost plane sweeps out to the left from 18.90,
  chocks at 19.49. Replaces the B03.2-B03.3 timings in the cue sheet. The last far rows touch
  down up to 18.53, inside stop 2 (starts 18.35). `audio_preview.m4a` = `audio_preview_v4.m4a`.
- **v5 (on `build/draft/stitched.mp4`):** voice and word times from the video (`kit.mix.timeline`);
  S01-S03 events unchanged from v4. S04-S07 cues retimed to the scene files and `built:` notes
  (the cue-sheet times below are superseded), from sounds already downloaded. Added: wall rises and
  lands (S04), door and cloud air, engines lighting, newcomers pass (S05), second clamp, rim swell,
  hinges, snap shut (S06; the glint on "few" is gone), rows of clocks and three lights-off clicks,
  flak before the seam (S07). The bomber wipe is a pass peaking at scene 2.22; the returning bomber
  (scene 10.0) and the frame-0 fly-in are now one pass across the loop. -13.9 LUFS, -1.3 dBTP, beat
  14.4 and planes 10.3 dB under speech, five stops dead, four hits within 2 ms of their words.
  `make_beat_v4.py` is the approved read-through version.
- Not done: the final render's mix (`sound/make_beat.py final` once `build/final` exists; the
  output is in `sound/preview/`, and `vid mix` / `vid deliver` do not use it yet: no `[mix]` in
  project.toml).

## 1. Concept

A tight, non-melodic beat that counts, over a **twin-engine drone**. The engine is what a plane
needs to come home: it cuts out dead at every stop and fails when a plane goes down. The **steel
hit** is the armour plate: it rejects the wrong answer and later delivers the right one.

### Two signature sounds

| | what | used | rule |
|---|---|---|---|
| **ENGINE** (floor) | looped propeller aircraft, low-passed about 1.2 kHz under speech | all flight and airfield sections, thinner indoors | gated by every stop; falls in pitch (tape-stop) for a lost plane; returns on the loop |
| **CLANG** (hit) | heavy steel strike layered with a deep drum (`impact_drum_deep`) | **4 times only**: "Wrong", "41", "39", "engines" | peak on the word, same sound every time; -6 dB vs the voice ("engines" -4) |

### Beat

- **115 BPM** (beat 0.522 s, bar 2.087 s). Frame 0 > "heavy" is 2 bars (4.174 vs 4.18). After a
  stop the grid re-anchors on the reveal word: 4 beats after "Wrong" falls within 40 ms of
  "back"; 2 bars after "engines" within 30 ms of "bias"; 4 bars within 60 ms of "4 AM".
- Kit, all on disk: acoustic kick + sub, rim click as the counting tick, snare backbeat in
  payoffs, taiko and roll in builds.
- Patterns: `intro` (kick lub-dub, rim 8ths) · `half` (explaining) · `full` (payoffs) ·
  `build` (taiko quarters > 8ths) · `ticks` (rim alone, held questions).

## 2. The five stops (voice only, music and effects dead)

| # | from | to (drop) | length | note |
|---|---|---|---|---|
| **1** | end of "right?" (B02.1) | "Wrong" | **about 0.8 s** | the key stop: fully dead while the plate hangs and falls |
| 2 | "41" -0.55 (B03.3, after "come back") | "41" | 0.55 s | real pause in the take |
| 3 | "only" -0.24 (B04.4, after "show") | "39" | about 0.45 s | "only" is spoken dry |
| 4 | "the" -0.14 (B06.1, after "armour") | "engines" | about 0.25 s | "the" is spoken dry; a reverse swell ends where the stop begins |
| 5 | "Nobody" -0.04 (B07.4) | engine only, on "podcast" | about 1.15 s | the punchline is dry; no hit |

Stop 1 in detail: groove and ENGINE cut within 30 ms of "right?" ending. Dead while the plate
hangs and while it dives. CLANG peak, kick downbeat and the full groove land on "Wrong"; sparks
hiss 0.4 s behind it. The ENGINE returns on B02.2. Alternative if preferred: an air whoosh
(`whoosh_deep_air`, about -18 dB, rising) on the dive, "Wrong" -0.32 s, leaving about 0.5 s dead.

The pause has changed twice (about 0.5 s, then 1.2 s, now 0.8 s, to be confirmed by ear). The
cues are tied to words, so another change moves only the seconds.

Stop 5 (about 1.15 s) is longer than stop 1 but has no hit; stop 1 stays the loudest contrast.

## 3. Cue sheet

Cues are **beat + word + offset**. `t` is a derived reference in video seconds: S01-S03 from the
draft of 2026-11-26 12:30 (0.8 s pause); S04-S07 are **estimates** (read-through
+0.14, scenes not built), and their picture events come from `board/shots.yaml`, so check them
against the `built:` fields. `@x` = seconds after the beat starts.

| beat · t | music | stop / hit | effects (cue → sound) |
|---|---|---|---|
| **B01.1** 0.0 | `intro` at full level from frame 0, ENGINE up | | flak: @0.04 and @0.40, distant burst ×2 · holes: @1.29, @1.45, @1.90 (the three light kicks), one bullet-on-metal ping each, 3 different samples |
| **B01.2** 2.54 | `intro`, rim 8ths | | "add" -0.3: soft air movement (sleeve drops in) · "armour": one quiet steel ring as it stops |
| **B01.3** 4.03 | downbeat on "heavy", `half`; ENGINE bends down about 1 semitone as the plane sags | | "heavy" +0.19 and +0.67: two heavy slams for the clamps (not seven) · "can't": falling whoosh, ENGINE springs back to pitch |
| **B02.1** 5.97 | "Where" to "right?": rim + low kick, filter opening, no riser | **stop 1** · **CLANG on "Wrong"** (7.92) | "Wrong": spark hiss (nothing during the flares or the dive) |
| **B02.2** 8.48 | `full` for 1 bar, then `half` | | @0.45: air swoosh through the cloud; ENGINE filter changes from open air to ground · @0.84 (9.32): one tyre thump (low kick), a softer one @1.04 · "back": downbeat; taxi = ENGINE low |
| **B03.1** 10.54 | `half`, light (rim, soft kick); ENGINE fades out indoors @0.6-1.2 | | @0.60: low swoosh (desk arrives) · @1.35: paper slide · @2.89-3.53: pencil scratch, one pass · @3.98: low swoosh (desk leaves) |
| **B03.2** 14.47 | `build`: taiko quarters from "400", 8ths on "fly" | | @4.55-5.43 of S03 (count 0>400): rim 16ths rising · "fly" (16.52): ENGINE swells, many layers, pitch rising |
| **B03.3** 17.29 | falls back as the planes land, rim only | **stop 2** · **CLANG on "41"** (19.00) | "359" to "back": ENGINE settles, soft landing taps on the beat · "41" +0.25: far engine drifting away, falling pitch · @+0.18..+0.6 after "41": one soft knock as the chocks drop |
| **B04.1** 19.87* | drop continues as `half`; hangar: ENGINE out, low room drone | | @0.0: low swoosh (push into the hangar) · "carry" to "202": rim ticks in four rising groups (four hole waves) |
| **B04.2** 22.06* | `half`, rim 8ths = random hits | | "bigger parts": hat-like shower on the 16ths, quiet, 1 bar |
| **B04.3** 25.15* | `build` from "So": taiko quarters, then 8ths into "54" | | "over a quarter": one low swell (engines glow) · "54": 4 rim hits rising (sockets open; not 54 clicks) |
| **B04.4** 30.12* | build cut at "show" | **stop 3** · **CLANG on "39"** (31.42*) | "39" +0.1..+0.3: one cluster of metal clinks (rounds drop into the rack) · then the groove stays thin for the 15 empty sockets |
| **B05.1** 32.16* | `ticks`: rim alone under "Why so few?", then `half` with kick on "never" | held question, not a stop | hollow wind from "Why" · "never made it back": far ENGINE, thinning |
| **B05.2** 35.85* | `half`, storm low drone | | "one" (@1.24): two steel pings (tracers; not five) · @2.74 and @3.35: **ENGINE tape-stops twice** (the two planes dive) |
| **B05.3** 40.14* | `light`; everything small | | "fuselage": two light pings · @1.50: one single engine tape-stop, quieter |
| **B06.1** 42.63* | thin, then drop | **stop 4** · **CLANG on "engines"** (43.45*) then `full`, ENGINE back strong | "armour": plate air movement · "engines" +0.15: one latch slam under the CLANG tail · "too few holes": one bright rim accent |
| **B07.1** 46.59* | `full`; downbeat on "bias" | | "survivorship": low swell · @1.57: swoosh (clock swings in), ENGINE fades out into the studio · @2.4: switch tap (ON AIR) |
| **B07.2** 50.09* | `half`; clock-like rim, room drone | | "millionaire": soft swell (figure rises) · "4": mechanical alarm bell, low under "4 AM", up in the 0.6 s gap after "AM", cut by B07.3 |
| **B07.3** 52.74* | thinning: one layer off per row that goes dark | | "went broke": two switch clicks (lights off) |
| **B07.4** 55.04* | silence under "Nobody invites them on a"; "podcast": ENGINE fades in and the pickup bar of frame 0 begins | **stop 5** · loop seam | "Nobody" -0.2 (in the gap after "broke?", mic turns): one microphone thump, then dead until "podcast" |

`*` estimate.

The cue sheet replaces the `sfx:` lines in `shots.yaml` where they ask for many repeated sounds
(54 plucks, 41 ticks, 39 clicks, 20 pings): those are grouped, because stuttering repeats were
rejected before.

## 4. Loop, levels, build

- Loop: last frame = frame 0. The stem is rendered on a circular buffer the length of the video;
  the last bar is shortened and stretched about 1 % to end on a downbeat. `loop = true`,
  `fade_in = fade_out = 0`.
- Mix: `bed_db = 13`, `duck_db = 4`, `attack = 0.15`, `release = 0.4`; music about 16.5-17 dB
  under speech; -14 LUFS, -1 dBTP. Carve 1.5-4.5 kHz by -4 dB; low end -6 dB below 70 Hz, +3 dB
  at 90-220 Hz (phone speakers). CLANG tail faded in the voice band so "Wrong" and "41" stay clear.
  Story effects -14 to -20 dB vs the voice.
- Phase 2: `sound/make_beat.py` reads the build's word timings (never fixed seconds) and writes
  the stem, `music_automation_beat.toml` and `sfx_boom.toml`. Tape-stops and pitch bends are made
  in `make_beat.py`; no `kit/` change. Wait for all scenes to be built before the final timing.
- Check by audiogram: hits within 20 ms of words, stops dead, user hears
  `build/mix/audio_draft.m4a` first.
- Timing note: the voice take is quieter than the word timings suggest just before "41" and "only"
  (word onsets can be up to about 70 ms early or ends late). Verify stops 2 and 3 on the audiogram.

## 5. Download request (nothing downloaded yet)

Sizes from HEAD requests, 2026-11-26. ★ = recommended pick; "alt" = compare by sound card and drop.

| ★ | local name | source title / URL | bytes | licence |
|---|---|---|---|---|
| ★ | `engine_war_loop.mp3` | Mixkit "War plane loop" (0:08) https://assets.mixkit.co/active_storage/sfx/1568/1568-preview.mp3 | 266,816 | Mixkit SFX Free |
| alt | `engine_prop_loop.mp3` | Mixkit "Propeller engine loop" (0:10) …/sfx/1571/1571-preview.mp3 | 340,529 | Mixkit SFX Free |
| ★ | `clang_factory.mp3` | Mixkit "Factory metal hard hit" …/sfx/2980/2980-preview.mp3 (attack) | 62,433 | Mixkit SFX Free |
| ★ | `clang_submarine.mp3` | Mixkit "Submarine metal impact" (0:08) …/sfx/783/783-preview.mp3 (body, tail) | 275,760 | Mixkit SFX Free |
| alt | `clang_hammer.mp3` | Mixkit "Metal hammer hit" …/sfx/833/833-preview.mp3 | 22,338 | Mixkit SFX Free |
| ★ | `flak_distant.mp3` | Mixkit "Bomb distant explotion" (sic) …/sfx/2772/2772-preview.mp3 | 164,727 | Mixkit SFX Free |
| alt | `flak_distant_2.mp3` | Mixkit "Distant explosion" …/sfx/1690/1690-preview.mp3 | 171,672 | Mixkit SFX Free |
| ★ | `ping_1.wav` | OpenGameArt "Metal impact sounds" https://opengameart.org/sites/default/files/clink1_0.wav | 27,692 | CC0 |
| ★ | `ping_2.wav` | same, https://opengameart.org/sites/default/files/clink2.wav | 22,572 | CC0 |
| ★ | `ping_3.wav` | same, https://opengameart.org/sites/default/files/clink3.wav | 25,644 | CC0 |
| ★ | `slam_metal.mp3` | Mixkit "Prison metal door close" …/sfx/201/201-preview.mp3 | 58,043 | Mixkit SFX Free |
| ★ | `alarm_bell.mp3` | Wikimedia Commons "Mechanical Clock Ring (Directory.Audio)" https://upload.wikimedia.org/wikipedia/commons/6/69/Mechanical_Clock_Ring_%28Directory.Audio%29.mp3 | 684,791 | CC0 |
| ★ | `pencil.mp3` | Mixkit "Writing pencil" …/sfx/3194/3194-preview.mp3 | 49,001 | Mixkit SFX Free |
| ★ | `switch.mp3` | Mixkit "On or off light switch tap" …/sfx/2585/2585-preview.mp3 | 35,811 | Mixkit SFX Free |
| ★ | `mic_thump.mp3` | Mixkit "Microphone hit" …/sfx/2181/2181-preview.mp3 | 26,719 | Mixkit SFX Free |

`…` = `https://assets.mixkit.co/active_storage`. **12 ★ files: 1,700,009 bytes. With the 3 alts,
15 files: 2,234,548 bytes (2.2 MB).** Recommended: approve all 15.

Licence proof:
- Mixkit: https://mixkit.co/license/ (Sound Effects Free License). Terms as recorded in
  `videos/honest-map/assets/LICENSES.md` on 2026-11-21 (free in YouTube / Instagram videos, no
  credit required, no redistribution as stand-alone sounds). The licence text was not re-read today.
- OpenGameArt: https://opengameart.org/content/metal-impact-sounds (CC0, by BMacZero; credit optional).
- Commons: https://commons.wikimedia.org/wiki/File:Mechanical_Clock_Ring_(Directory.Audio).mp3
  (listed CC0 by the Commons API).

Not chosen: OpenGameArt "airplane prop loop" (CC BY 3.0, needs a credit; fallback if both Mixkit
engines are poor); Commons "Alarmclock-mechanical.ogg" (CC BY-SA, not allowed); Freesound B-25
recordings (login needed; one is non-commercial). No free, clearly licensed B-25 recording was found,
so the engine is a generic propeller loop, **not** a claim of the real aircraft.

### Reused from `videos/honest-map/assets/sfx/` (local copy, already licensed there; log again)

- `beat/`: Renoise Acoustic Kit samples (CC0), `taiko_dry.mp3`, `taiko_hand.mp3`, `roll_tension.mp3`.
- `cinematic/`: `impact_drum_deep`, `sub_drum_bass_hit`, `sub_rumble_hum`, `whoosh_deep_air`,
  `paper_slide`, `riser_trailer`, `cymbal_crash_pd` (reversed swell), `gavel_sub_wood_hit` (chock knock).
- Wind for B05.1 and the room drones come from processing these and the engine loop; if that
  fails on the audiogram, a wind clip would be a further download request.
