# Blockers and fallbacks (autonomous run, 2026-11-21)

Things I could not do or verify on my own, and the fallback used. Please check these first.

1. **I cannot listen to audio.** Voice joins, misreads, pronunciation ("GPS", "milliseconds",
   "thirty-eight millionths") and the music/SFX mix were judged from timings, wpm and loudness
   numbers only. Fallback: the read-through wpm table, slowed payoff lines, and `vid mix`'s loudness report.
   Please listen to `deliver\youtube.mp4` on a phone before posting.
2. **No commercial licence for the edge-tts voice** (pipeline-wide, see sphere-area LICENSES).
   Fallback: same voice as the previous videos.
3. **Audio-only preview skipped.** Your standing preference is to hear the scored mix before the
   video is rendered; you were AFK, so I scored it from the music's measured energy envelope and the
   word timings and went ahead. The audio alone is `build\mix\audio_final.m4a` (if kit.mix wrote it)
   or the track of `deliver\youtube.mp4`. To change the score: edit `sound\make_score.py` /
   `sound\sfx.toml`, then `.\vid.cmd mix gps-four-satellites final` and `.\vid.cmd deliver gps-four-satellites`
   (no re-render needed).
4. **Whisper round-trip QA unavailable** on Python 3.14 here (pipeline-wide); `vid qa` reports it as skipped.
