# Sound design: newton-moon (as built, 2026-11-23)

The design is in `sound_bible.md` (revision 2 beat + revision 3 SFX layer). This file records what
is actually in the mix and how to rebuild it.

## Rebuild

```powershell
.\.venv\Scripts\python.exe videos\newton-moon\sound\make_beat.py draft   # stem + BOOM + TOMLs
.\vid.cmd mix newton-moon draft
.\.venv\Scripts\python.exe -m kit.audiogram mix newton-moon draft
```

`make_beat.py <profile>` writes:
- `build\beat\beat_stem_<profile>.wav`: circular, exactly the video stream's length;
- `assets\sfx\cinematic\boom_fall.wav`;
- `sound\music_automation_beat.toml`, `sound\sfx_boom.toml`;
- `sound\sfx_cues.toml` = the BOOMs + `sound\sfx_story.toml`.

Edit `sfx_story.toml` or the script, never the generated files. Re-run it after any re-render that
changes the length or the word times. The final profile needs `make_beat.py final`.

## Layers

| layer | what | where |
|---|---|---|
| beat | 92 BPM grid in a 184 double-time feel: light kick, hand-drum/rim backbeat, TICK 16ths, shaker; snare only in payoffs; drone −27 (+7 in 3 holds); dead stops; tape-stop on "stopped,"; stopwatch in S04; count-in to the seam | `beat_stem_draft.wav` via `music_automation_beat.toml` (4 `[[auto]]` build rides) |
| ★ TICK | Mixkit 1059 tick/tock, HP 3.5 kHz | in the stem |
| ★ BOOM | `boom_fall.wav` (Mixkit 788 swell + 498 thud), peak on the word | Moon −8, The Moon? −6, around −6, Same −4 |
| story SFX | cannon blast (OGA CC0) ×3 at −8 / −5 / −3, rate 1.08 / 1.0 / 0.9, LP 1.4 kHz; recoil creaks; ball whooshes; gravel + dust landings for balls 1–2; long sweep for ball 3; mountain rumble; roll-in creak; Moon crash (Mixkit 1703, LP 1.8 kHz, 1.6 s); apple grass rustles HP 4 kHz; S02 whip whoosh HP 4.5 kHz | `sfx_story.toml` |

## Mix (`project.toml [mix]`)

bed_db 13, duck_db 4, attack 0.15, release 0.4, fade_in 0, fade_out 0, loop = true.

## Results (draft, mix round 3)

**Report:** −13.9 LUFS integrated, true peak −1.3 dBTP (vid qa −1.1 on the AAC), loudnorm linear, music
−17.2 dB under speech.

**Dead stops** (music bus):
- every stop measures below −138 dB;
- story SFX sit only in the intended shot holds;
- the BOOM's 0.5 s falling swell runs into its own word, as designed.

**1.5–4.5 kHz under stressed words** (music / SFX vs voice):
- "Fire" −27 / −38 dB;
- "faster" −24 / −42 dB;
- "fast" −23 / −24 dB;
- "crash" −31 / −21 dB;
- "into" (voice −30.2): SFX −59 dB.
- Exception: "The Moon?" is soft in that band (the voice is a nasal vowel there). The music sits 2.7 dB
  under it, mostly from the high ticks. It was left as is; check it on the phone.

**Bands:** 80–250 Hz is 10 dB above 30–80 Hz in the music bus.

**Seam:** circular stem. The count-in ticks (116.33, 116.98) and a taiko pickup lead into frame 0's
downbeat.

**Audiograms:** `qa\audio\S01–S05_audiogram.png`.

## Rounds

1. First mix: the cannon blasts read small (SFX lane −33 / −28 / −25 dB). Raised them +2 dB each. Muted
   snare/rim under the BOOM words.
2. The Moon's-minute low-pass started at 700 Hz and hid the racing ticks. It now opens from 4.5 kHz.
3. QA: every audio check passes.

## Open

- **Cannonball landing times** (34.93, 39.44) were recomputed from `props.throw_path`, not read from the
  scene. Check them on the video.
- **The OGA blast** is real and heavy: instant attack, 3.6 s tail, centroid 103 Hz, 89 % sub. On a phone
  its weight comes from the kit's kick under it. If it feels thin there, the Commons salute cannon (public
  domain, 951 KB) is the alternate. It needs the user's approval.
- **Video issues** (not sound): `vid qa` fails on black frames at 65.43, 77.23 and 83.43, and on
  last frame ≠ first frame. The draft is VFR.
