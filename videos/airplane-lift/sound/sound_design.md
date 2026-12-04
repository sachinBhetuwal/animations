# Sound as built: airplane-lift ("Air on the wing")

Built 2026-11-27 on `build/final/stitched.mp4` (87.567 s). **Mix v4 (below) is approved.**
The tables further down describe v1, which the user rejected. The design is `sound_bible.md`
(beat map, pause grammar, loop); this file records what differs and what was measured.

## Mix v2: the beat in front (current)

User on v1: "there's only sound effects, where' the bgm, beats". The beat was mostly kick under
200 Hz and the continuous wind covered the rest.

| change | v1 | v2 |
|---|---|---|
| beat above 200 Hz under speech | -24.0 dB | -13.8 dB |
| beat under speech, full band | -15.5 dB | -11.2 dB |
| tunnel / sky wind level (before calibration) | -9.5 / -14 | -17.5 / -21 (about 8 dB quieter) |
| effects (jet, paddle, paper, Cessna, whips) | as built | unchanged (v1 calibration, now fixed) |
| patterns | sparse half-time | closed-hat 8ths or quarters throughout, open hat in `full`, snare in `intro` and `light`, hand drum in `half` and `full` |
| `bed_db` / `duck_db` | 11.3 / 4 | 8 / 3 |
| beat EQ and low-pass | -4 dB 1.5-4.5k; low-pass to 600-1500 Hz | no carve, +2 dB 250-1200; low-pass to 1100-2400 Hz |
| beat word guard (1-4 kHz) | 14 dB under, 14 dB max cut | 8 dB under, 10 dB max cut |
| race-diagram rim hits | -1, -4, +3 | -6, -8, -6 |

Measured: -13.9 LUFS, -1.3 dBTP, linear; five stops still digital silence; voice over everything
else at 1-4 kHz 17.1 dB overall (v1 19.8), 18 of 247 words under 10 dB (v1 2), worst "the" at
11.12 s (0.7 dB, a snare lands on it). QA: no blockers.

### v3: beat 3 dB lower

User on v2: "now the beats is a bit loud". Only `bed_db` changed (8 -> 11). Beat under speech
-14.2 dB, above 200 Hz -16.8 dB; voice over everything else at 1-4 kHz 18.7 dB overall, 15 of 247
words under 10 dB; -13.9 LUFS, -1.3 dBTP; stops silent; QA no blockers. Not yet approved.

### v4: beat and wind lower (current, APPROVED)

User on v3: "Still too loud". `bed_db` 11 -> 14; wind beds 2 dB down (-19.5 / -23) so the beat is
not covered again; effects events unchanged. Beat under speech -17.2 dB, above 200 Hz -19.7 dB;
voice over everything else at 1-4 kHz 20.1 dB overall, 10 of 247 words under 10 dB; -13.9 LUFS,
-1.3 dBTP; stops silent; QA no blockers. Approved by the user.

## Rebuild

From `/home/sachin/Projects/animations`, with `PYTHONPATH` set to it and the ManimGX Python:

    python videos/airplane-lift/sound/make_beat.py final   # stems, whump.wav, both TOMLs
    ./vid mix airplane-lift final                          # build/final/mixed.mp4, build/mix/
    python videos/airplane-lift/sound/check.py final       # the numbers below

- Preview: `build/mix/audio_final.m4a`. Video with sound: `build/final/mixed.mp4`.
- `make_beat.py` reads `bed_db` and `duck_db` from `[mix]`: rerun it after changing them.
- `sfx_air.toml` and `music_automation_beat.toml` are generated.

## Measured (round 3 of 3)

| check | result | target |
|---|---|---|
| integrated / true peak | -13.9 LUFS / -1.3 dBTP (AAC in the MP4: -1.2), loudnorm linear | -14 ±0.5, <= -1 |
| beat under speech | -15.5 dB | about -15.5 |
| subject stem above 200 Hz, under speech / in gaps | -10.9 / -11.2 dB (LUFS) | about -11 |
| same above 500 Hz (against the voice above 500 Hz) | -13.9 dB | none set |
| five stops (beat, air, effects) | digital silence | dead |
| ten drops vs picture/word | -2 to +14 ms on the buses; the master is 3 ms later (limiter) | within 20 ms |
| voice over everything else, 1-4 kHz | 19.8 dB overall, median 19.1; 2 of 247 words under 10 dB ("a" 22.30: 9.0, "do" 18.60: 9.2) | voice clearly on top |
| seam | no step at the wrap (stems and master); subject -33.2 / -33.5 dB over the last / first 200 ms | continuous |
| WHUMP plus air above 200 Hz against speech (effects bus, first 0.3 s) | -3.5 to -6.4 dB, measured in round 1 (WHUMP unchanged since) | none set |
| beat above 200 Hz under speech | -24.0 dB | none set |

## Deviations from the bible

- **WHUMP**: no large-wing flap (not approved). It is the acoustic kick, a hand taiko slowed to
  0.65, the Mixkit wing file at 0.7 and `whoosh_deep_air`, with the level after the first 25 ms
  held under the attack so the loudest 10 ms stay on the word.
- **Wind**: the file has whistle lines and almost nothing above 1 kHz. Only 2.0-6.8, 34.6-41.2 and
  43.0-49.0 s are used (plus a reversed copy), notched at 253, 557 and 1107 Hz, high-passed at
  190 Hz (bible: 150) and lifted 8 dB above 520 Hz. The fan file's steady part (3-7 s, above
  900 Hz) is mixed under the tunnel air throughout as hiss (bible: fan only at 20.8-23).
- **Paper**: the downloaded file is mostly low wind, so it is high-passed at 600 Hz and layered with
  honest-map's `paper_quick_move` (on disk) at arrivals and departures.
- **1-4 kHz**: a word-by-word guard on both buses (held 14 dB under the voice, at most 14 dB cut)
  was added on top of the static carve.
- **Air movement**: tunnel level moves 1.25 times the bible-round values; it dips before the roll.
- **Beat**: rim on quarters in half-time passages (8ths only in intro, full and light accents); rim,
  snare and taiko raised 2-3.5 dB so more of the beat is above 200 Hz; `bed_db` 11.3 (bible: 12).
  `riser_trailer`, `roll_tension` and a snare crescendo were not needed and not copied.
- **Lake**: bed -14.5 (bible: -18), splash -6, stroke -6, surge -5.5 so the water reads.
- **Stops and seam**: stops are gated inside the stems. Both buses dip to zero for about 12 ms at
  the seam, because `kit/mix.py`'s limiter delays the master by 3 ms and drops the last 3 ms,
  which would click on the loop.

## Open

- Nobody has listened. The wind may still whistle; the swimming file may sound like swimming
  rather than paddling; the propeller files may not sound like a Cessna; the fly wings in the WHUMP
  may flutter.
- The beat is mostly 80-250 Hz and may be faint on a phone speaker.
- Weakest subject passage by measurement: the canoe surge at 46.1-47.0 s (-12 dB) and the race
  diagram (-11.9 dB).
- Open Mixkit's licence page by hand before delivery (`assets/LICENSES.md`).
