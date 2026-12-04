# Event-timed sound design (current method, 2026-11-28)

Learned from @AcademaAI Shorts and first tried on braess-paradox. Worked example:
`videos/braess-paradox/sound/academa.py` (beat + mix) and `test_events.py` (`events()`: the
sounds timed to the picture).

## What was observed

Measured from in-browser playback (spectrograms and levels, not by ear; nothing downloaded):
youtube.com/shorts/y2Dl94f5s6M ("game draws a city") and /Udwg7lIWZo8 ("sun on Earth").

| Finding | Confidence |
|---|---|
| A good beat right from the first frame; sound matched to the content (the user's observation) | firm |
| Strong low sound from the first second of both | measured |
| Bass notes held about 0.5-1 s, changing as the script moves; no clear repeating loop in the openings | reading |
| A thin pitched line about 500-2000 Hz (sun opening) | reading |
| Later: short sounds in bursts (ticks, quick rising sweeps, held tones) | measured; link to motion likely, not checked event by event |
| One big loud pulsing sound filling a voice pause (city, about 111-114 s) | measured |
| Voice pauses far quieter than speech over the whole city video; sun video denser, soft low bed | reading |

Trap: a coarse analysis of the whole video (40 ms samples) reported "no steady beat" and missed
the openings. Analyse the first 15 s separately, from raw samples.

## Method

1. **Beat from 0.0.** First downbeat on frame 0, forward for the first second.
2. **Music follows the story.** Cut the timeline into blocks on word timings
   (`mix.timeline(VD, "final")`), each with a style (full, walk, drive, heavy, thin) and a root.
   The grid restarts at each block start, so its downbeat lands on the reveal. A new spoken line
   moves the bass at the next bar.
3. **Before a reveal:** a rising note, a short gap, then the hit on the word.
4. **Content in the sound:** e.g. car ticks that join as drivers follow.
5. **Event list.** One `put(t, sound, level, name)` per thing that moves on screen. Take times
   from the scene code's own keys, not only the words, and add the animation's lag (sign lamps
   that roll over 0.28 s: sound at +0.14 s; a landing barrier +0.07 s). One sound per change.
6. **Voice first.** Effects 3 dB lower while words are spoken, except the few big ones; low-pass
   effects near 7 kHz; the beat steps aside where counting sounds carry the picture.
7. **Loop:** the last bars are the opening groove, counted back from the end, tails wrapped to 0.
8. **Write tests to `build/sound_test/`**, muxed onto the viewing copy with `-c copy`.

## Starting levels (braess test v2; not yet judged on a phone)

Beat 13 dB under speech (19 dB above 200 Hz), +4 dB in pauses; effects 15 dB under; master
-14 LUFS, peak about -1.2 dBTP (alimiter, then `mix.loudnorm(tp=-1.5)`).

## Check

- Spectrogram (`ffmpeg showspectrumpic`): sound at 0.0, gaps before reveals, seam continuous.
- Frame sheets at the logged event times: the picture changes where the sound lands.
- Effects that overlap speech stay under the voice at 1-4 kHz.
- Claude cannot hear: say so, and send the user the video with sound.
