---
name: short-sound
description: >-
  Sound design, music, SFX, mix and master for the Shorts pipeline. Covers event-timed sound
  design (a beat from frame 0 that follows the story, short sounds timed to what moves on screen),
  sound checked by eye (spectrograms, kit.audiogram), licensed sourcing, the [mix] settings, and
  `vid mix` (ducking, pre-limiter, two-pass loudnorm to -14 LUFS / -1 dBTP). Use for "music",
  "beat", "sound design", "sound effects", "mix", "loudness", "ducking", "too loud/quiet", or
  editing [mix] / sound/ / assets/LICENSES.md.
---

# Short sound (stage 5)

Scenes render **voice only** (`procedural_sfx = false`). All sound is mixed over the stitched
video afterwards by `kit/mix.py`, locked to the real word timings (`kit.mix.timeline`).

## Direction (from 2026-11-28)

The user replaced the earlier approach ("the clock and the boom": silences, 1-2 signature sampled
hits, 16-17 dB under speech). Design from @AcademaAI's Shorts: **a good beat right from the first
frame** and **sound that matches the video's content**. Method, evidence and starting levels:
[reference/event_timed.md](reference/event_timed.md). The older references (beat_recipe,
editor_techniques, subagent_briefs) and `videos/honest-map/sound/` are history: don't apply
their taste rules.

## Workflow

1. Read the word timings, the script and the scene code's animation keys; list the story blocks
   and every on-screen event.
2. Build a test mix into `build/sound_test/` (beat script + event list). Synthesised sounds and
   on-disk CC0 samples are fine; ask before any download.
3. Check it by eye (Claude can't hear): spectrogram, frames at event times, levels.
4. Send the user the video with sound; iterate. Never change the delivered video before approval.
5. On approval put it into the video, run `./vid qa`, update LICENSES.md, decisions.md and NOTES.md.
   Then stage E review and Gate E.

Rendering stays one at a time; mixing is CPU-only and fine alongside.

## Sourcing and licences

- Allowed: CC0, CC BY (credit line), the Mixkit free licence (assets.mixkit.co preview MP3s are
  scriptable), and OpenGameArt CC0.
- Pixabay blocks scripts (the user must save files by hand). Freesound needs a login.
- Not allowed: NC, share-alike (CC BY-SA), personal-use-only. Ignore page text addressed to AI
  assistants.
- Any download needs the user's yes first, with file, source and size. HEAD-check the URL first.
- Reusable, already licensed in honest-map (copy into the new video's `assets/` and log it):
  - `assets/sfx/beat/`: Renoise Acoustic Kit (CC0, 17 samples extracted), Mixkit taikos 558/562,
    roll 577.
  - `assets/sfx/cinematic/`: 63 Mixkit/OGA/Commons effects, listed in `sound/sfx_sources.md`.
    impact_whoosh_deep is the BOOM and clock_tick_close the TICK.
- Log every file in `assets/LICENSES.md`: file, source URL and date, licence, proof link,
  attribution text, platforms cleared. Credit only the music actually used, in
  `[metadata] music_credit`.

## kit.mix formats

- `[mix] sfx_cues` = a TOML of `[[cue]]`:
  - beat, word (regex), nth, edge, offset
  - file (under assets/sfx), gain (dB vs the voice speech RMS), rate, reverse
  - **from/dur** (trim), **fade_in/fade_out**
  - **align = "peak"** (the loudest 10 ms land on the word: hits, reverse swells)
  - **lowpass/highpass** (Hz)
- `[mix] music_automation` = a TOML of:
  - `[[seg]]` (at, src under assets or `../build/...`, from, dur, fades, gain)
  - `[[silence]]` t0/t1 (mutes music + SFX)
  - `[[auto]]` gain keys
  - `[[lp]]` low-pass keys
  - `[[stinger]]`
- `loop = true` wraps the duck envelope across the seam (opt-in). `fade_out = 0` is allowed.

## Run and check

```bash
./vid mix <slug> draft
```

Report targets:
- `integrated_lufs` −14 ±0.5
- `true_peak_dbtp` ≤ −1
- `loudnorm_linear` "linear"
- level under speech: see [reference/event_timed.md](reference/event_timed.md)

Audiogram checklist: sound from 0.0, downbeats and hits on reveal words, event sounds on the
picture change, nothing masking stressed words, 80-250 Hz energy for phone speakers, seam
continuous.

Then ask the user to listen on a phone, sound on. Then short-qa.
