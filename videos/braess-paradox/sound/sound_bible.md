# Sound design: braess-paradox (event-timed v2, in the video since 2026-11-28; Gate E open)

Method: `.claude/skills/short-sound/reference/event_timed.md` (learned from @AcademaAI Shorts).
User: "we are totally changing the sound design"; on test v2: "tell main to use it". It replaces the
earlier "tu tu" opening + B2 pulse soundtrack (`make_beat.py`, kept; see "Earlier version").

## Files

| file | what |
|---|---|
| `academa.py` | the beat and the master; writes `build/sound_test/braess_academa_v2.m4a` (and .mp4, .png) |
| `test_events.py` | `events()`: 61 short sounds timed to what moves on screen |
| `make_beat.py`, `sketches.py` | still imported: story times, helpers, hats and rim |
| `apply_academa.py` | stream-copies the master into `mixed.mp4`, `captioned.mp4` and `deliver/` |

Do **not** run `vid mix` here ([mix] was removed from project.toml). If the picture or voice timing
changes: run `academa.py` (it overwrites the v2 test files), then `apply_academa.py`.

## Beat (104 BPM, video times)

| time | style, bass root | story |
|---|---|---|
| 0.00-10.96 | full, D | the closed street, from frame 0, thin pitched line |
| 11.01-12.77 | thin, D | "But watch this little town" |
| 12.77-40.00 | walk, D | town, two ways |
| 40.75-42.00 | full, F | 65 |
| 42.00-44.15 | thin, D | the city builds |
| 44.95-73.03 | drive, F | the road lands; ticks join as drivers follow |
| 73.03-92.50 | heavy, C | the jam |
| 93.16-101.41 | walk, D | 80 |
| 102.06-108.12 | heavy, B | 85, then a low held note under "and everyone loses" |
| 111.70-118.96 | walk, D | barriers, drivers split |
| 119.61-126.85 | drive, F | 65 again |
| 128.15-end | full, D | the opening groove, into frame 0 |

A rising note leads into 65, the road landing, 80, 85, 65 again and the loop return. The bass moves
on the next bar after a new spoken line.

## Event sounds

Thuds with a metal slam (barriers), a thud (road lands, 80, 85), soft chords (65, 80, 85, 65
again), single notes (sign numbers), pops (things arriving, signs climbing), noise sweeps (moves and
cuts), ticks (blinks), a buzz (bridges turn red). Times: `test_events.events()`.

## Measured (not heard by Claude)

- Master -14.1 LUFS, -1.2 dBTP; 132.767 s, the picture's length.
- While the voice speaks: beat 13.0 dB under it (19.0 above 200 Hz); effects 15.2 dB under (19.4).
- First 50 ms already sounding (-18.6 dB RMS in the finished master).
- Only the user has listened (they accepted v2). No phone check recorded.

## Earlier version (not in the video)

`make_beat.py` A1: "tu tu TUU tu" opening, then B2 low pulse, two effects. Preview:
`build/mix/braess_soundtrack_preview.m4a`. Its [mix] settings, if ever needed: sfx_cues
"sound/sfx_hits.toml", music_automation "sound/music_automation.toml", bed_db 11.9, duck_db 3.0,
attack 0.15, release 0.4, fade_in 0, fade_out 0, loop true. Old mix report:
`build/old/mix_make_beat/report_final.json`.
