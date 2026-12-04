# Sound design: honest-map

## Final: The clock and the boom (2026-11-22, current)

The design is in `sound_bible.md` (research, beat spec, second-by-second beat map). Here is what is built.

- **Music:** a beat stem, not a library track.
  - `sound/make_beat.py <profile>` renders it to `build/beat/beat_stem_<profile>.wav` and writes
    `music_automation_beat.toml` (one `[[seg]]` plus `[[auto]]` build rides) and `sfx_boom.toml`.
  - 117 BPM, re-anchored on every reveal word. The tempo stays the same throughout; the downbeat
    lands on the word.
  - Kit: acoustic CC0 kick (+ a sub layer), round-robin snare, clock TICK as the hi-hat, taikos
    558/562, roll 577, sub knocks, riser, reverse cymbal, rumble drone.
  - Stops, filter moves, the two tape-stops and the count-in are rendered into the stem.
- **SFX:** the BOOM only (impact_whoosh_deep), peak-aligned on 164, fourteen, this, what, four,
  honest, match, Equal and honest (−4). The move whooshes are retired.
- **Mix** (`project.toml [mix]`): `bed_db = 13`, `duck_db = 4`, `attack = 0.15`, `release = 0.4`,
  `fade_in = fade_out = 0`, `loop = true` (the duck wraps across the seam; opt-in in kit/mix.py).
- **Phone translation.**
  - The kit's own kicks are 62–72% energy at 80–250 Hz.
  - The stem's low end is reshaped: the sub shelf is cut 6 dB below 70 Hz and the body is lifted
    3 dB at 90–220 Hz. Stem bands: <80 Hz −34.7 dB, 80–250 Hz −30.4 dB, so the body is now above
    the sub (PoC: sub 2 dB above the body).
  - Every drop downbeat adds a kick and a taiko under the BOOM.
- **Measured, draft** (`build/mix/report_draft.json`):
  - −14.0 LUFS, −1.5 dBTP, loudnorm linear, music −16.9 dB under speech.
  - The 12 drop onsets land −20…+11 ms from their words.
  - Every stop measures −115 to −178 dBFS on the music bus. The "Equal" window holds its intended
    reverse swell at −56.
  - The music's 1.5–4.5 kHz band is 23 dB below the music's total level.
  - `vid qa`: no blockers.
- **Loop length:** the stem is the stitched *video* stream's length (117.86 s). The scene-clip sum
  is 117.83 s and the audio stream ~118.04 s; `-shortest` cuts mixed.mp4 to the video.
- **Round 4 reproducible:** `make_score.py draft mixed` → `music_automation.toml` with
  `sfx_sig.toml`. Point `[mix]` back at them and restore bed 6 / duck 11.5 / attack 0.25 /
  release 0.6 / fade_out 0.005, without `loop`.

Generated files: `music_automation.toml` (make_score.py) and `sfx.toml` (make_sfx.py), both from
the real word timings. Re-run both after any re-render, then `.\vid.cmd mix honest-map <profile>`.

## Music: "Investigations" (Kevin MacLeod), news-desk tension

The track is 93.5 s and the video is 117.8 s. It is cut into six sections, and every cut hides in a
dead silence. The track's ending (from 88 s) is never used.

| video | track | why |
|---|---|---|
| 0 → 'So,' (B03.4) | 0–43 s | news hook, builds through S01–S03 |
| 'honest' (B03.4) | 43 s → | re-enters on the question with a low impact |
| B05.1 | 58 s → | "differently" turn |
| B05.3 | 66 s → | from the side |
| B06.1 | 10 s → | the price, calmer material |
| 'Equal' (B07.2) | 0 s → | the opening theme returns for the answer and the loop |

**Silences (music stops dead):**
- 'Africa.' → 'fourteen'
- the pause before 'what?'
- 'So,' → 'honest'
- '…lying' → B05.1
- 'But look from the side'
- 'exactly' → B06.1
- 'lie' → 'The UN'
- the last 0.35 s, so the loop seam is clean

**Something's wrong:** a 900 Hz low-pass on 'The price:' → 'doesn't' (S03) and on 'The price?' →
'shapes' (S06).

**Lifts:** +2 dB on 'honest', +3 dB on 'same area', +2 dB on 'Equal Earth', +3 dB on 'honest about
size'. The music drops −3 dB for "No flat map…".

**Stingers (in-house):**
- Low impacts on '164', 'fourteen', 'honest', 'same' and 'honest about size'.
- Soft impacts on 'this', 'ball', 'what', B05.3, 'Equal' and 'The UN'.
- 1.5 s risers into 'honest', 'same' and the final 'honest'.

## SFX: one sound family per meaning (79 cues, Kenney CC0)

- Paper and sheets: book flips and cloth.
- Gold coins and Greenland copies: coin handling.
- 'Honest' and equal area: a gold chime (glass and confirmation).
- The brass can: metal pot.
- Slices: knife.
- Candidates and verdicts: plucks.
- The lie and the doubt: error blips.

No rapid clicks: the fastest run is three plucks 0.16 s apart, and three book flips 0.48 s apart.

## Mix (project.toml [mix])

bed_db 6 and duck_db 13.5 give music at −16.3 dB under speech (measured). Earlier tries: 10 gave
−14.4 and 12 gave −15.6, because the lifts add. The master is −14.0 LUFS integrated, −1.5 dBTP,
with loudnorm in linear mode.

## Signature pass (2026-11-22): current

The cinematic palette below was REJECTED by the user: "we want one or two sound that defines the tone of the video". Now there are two sounds, the same every time (sound\make_sfx_sig.py → sfx_sig.toml):
- **Reveal:** impact_whoosh_deep, peak-aligned on 9 words: 164, fourteen, wrong, what, four, honest, match, Equal, honest (the last one +2 dB).
- **Move:** whoosh_deep_air, trimmed to 1.4 s and low-passed at 2.5 kHz, on 8 big moves: Greenland slides, sheet → globe, Greenland home, unroll, side swing, Mercator slides in, roll into the tube, flip-through.

The music is unchanged from the cinematic pass (make_score.py 'mixed'). The mix measures −14.0 LUFS, −1.5 dBTP, music −16.8 dB under speech.

## Cinematic pass (2026-11-21), rejected

Replaces the Kenney list and the in-house stingers (both rejected). Brief: spotting_S01-S04.md and
spotting_S05-S07.md. Cues: sound\make_sfx_cine.py -> sfx_cine.toml (81 cues, about 70 events;
`[mix] sfx_cues` points at it; the old make_sfx.py / sfx.toml stay on disk unused). Score:
make_score.py `draft mixed` -> music_automation.toml (no [[stinger]]s any more: every hit is a cue).

**Palette, one family per meaning** (files in assets\sfx\cinematic, sources in sfx_sources.md):
- Camera and object moves: whooshes (swoosh_cine, swoosh_cine_wind, swoosh_long_sweep,
  whoosh_cine_fast, whoosh_deep_air, whoosh_tunnel_reverb), low-passed 0.8-3 kHz under words. 14 cues.
- Reveals: sub booms and impacts (impact_drum_deep, impact_trailer_epic, impact_whoosh_deep,
  impact_big_cine, impact_epic_movie, heart_deep_impact, sub_* hits). 22 cues.
- The four biggest turns: braams. 4 cues (+1 low-passed echo).
- Suck-ins: reverse swells (reversed cymbal, whoosh_deep_air, impact_drum_deep, swoosh_cine_wind),
  cut dry on the hit. 8 cues.
- Builds: risers (riser_trailer, riser_space_stutter section, drone_bass_swell), all low-passed at
  800-900 Hz with a fade-in ramp, so nothing hashes 1-4 kHz under the words. 6 cues.
- The honest-map answer only: shimmer ('honest?', 'same area', 'same deal', 'honest about size'). 4 cues.
- Props: real foley. Paper (map_open/close, paper_slide, paper_scroll, paper_quick_move,
  paper_rip_oga) 11 cues; glass/metal (glass_hit_metal, glass_plate_slide, metal_whoosh_hit,
  gavel_sub_wood_hit, blade_swish) 10 cues; one real coin drop (coin_drop_oga).
- Dropped from the brief on purpose: shimmer on the 14 copies (12.0) and the three candidates
  (23.6) (shimmer is reserved for the answer); the compass tick at 32.6 (too close to the coin).
  No clock, heartbeat loop, ding or Kenney file anywhere.

**Braams and the big hits** (gain dB vs voice speech RMS):
- 0.00 frame 0: sub_drum_bass_hit, < 100 Hz, -12 (the loop's downbeat)
- 2.05 '164': impact_drum_deep -6, after a low-passed riser under the stud sweep
- 11.29 'fourteen': **braam 1** braam_horn_trailer_hit -6 + sub_futuristic_bass
- 15.05 'this wrong?': impact_trailer_epic, its swell = the riser through 'most famous map'
- 24.80 'what?': impact_epic_movie -5, long tonal tail, no bed under it
- 36.93 'four times': **braam 2** braam_eerie_horn -8, after a 3.2 s sub riser under the coin climb
- 45.37 'honest?': impact_big_cine -8 (its swell is swallowed by the silence) + shimmer
- 57.05 'huge': reversed drum swell into a sub boom
- 83.44 'same area': impact_epic_movie -8 + shimmer tail
- 86.25 'match exactly': **braam 3** braam_threat_trumpets -12 on impact_big_cine -9, whose 2.2 s
  swell carries the pull-out
- 90.22 the 14 Greenlands lock: callback to 'fourteen' (same braam, low-passed at 400 Hz, -16)
- 106.38 'Equal Earth': impact_trailer_epic -8
- 116.31 'honest about size': **braam 4** braam_warfare_horn -8 on impact_whoosh_deep -5,
  shimmer under 'size'; both end before the seam

**Music changes (mixed variant):**
- Level: excerpt intents raised (Volatile Reaction 0 -> +3, Movement Proposition -1 -> +3.5,
  Andante +1/+1.5/+2) and duck_db 13.5 -> 11.5, so the bed sits about 15-18 dB under the voice
  instead of 20-26.
- Arc: -3 dip on 'small'; +3 held after 'fourteen'; +4 into 'this wrong?'; gear-down for S02; ramp
  'stretches' -> 'is:'; warm +2 on the sailing line; +2/+3 climb to 'four'; build through the scan
  to +4 on 'unroll'; +2 on 'huge', then -3 and a 2.5 kHz filter on 'But'; S05 rises 0 -> +1 -> +2
  -> +3 -> +4.5 -> peak +5.5 on 'match'; S06 calmer, -3 on 'No flat map', lowest (-4.5) at the
  verdict; one continuous rise 96.5 -> 'Equal'; +2 into 'honest about size'.
- Silences: 'Africa.' -> 'fourteen' (1.3 s, kept); the music dies on 'is:' (24.10) and stays out
  under 'what?' until the B03.1 unwrap (25.40); 'So, can a map keep sizes' (kept); '...just
  differently?' (kept); 'bigger' -> 'But' (69.24-69.70) with the music out until the side-on landing
  (70.70); 0.3 s before 'same'; 0.28 s before 'Equal' (hides the cut to Lento); 'lie.' -> 'The UN';
  a 0.25 s music breath on "that's". The 87.39 silence that cut the 'match' tail is gone: a 0.3 s
  crossfade under the tail instead.
- Low-pass: 900 Hz only 'price' -> 'four' (3.6 s, was 10 s), snapping open on 'four'; S06 'price?'
  -> 'shapes' kept (2.5 s); a short 2.5 kHz close on 'But'.
- Old in-house risers (riser_1s5, 2-8 kHz hash over 'equator, doesn't', 'three times flatter', 'asked
  the world') removed; their jobs are low-passed riser cues ending dead at the silences.
- S06 tone: the Interloper 76 s excerpt holds a 1.24 kHz line ~30 dB proud of its neighbours
  (spectral scan 64-120 s). S06-S07.1 now use Interloper from 182 s (line prominence ~6 dB, normal
  for music); the S06 audiogram shows no line.
- Lento (B07.2) intent +1.5 -> -1: its sub-heavy swell came within ~12 dB of the voice.

**Loop seam:** no fade, no silence, no finale. From 'The UN' (113.59) the score returns to Volatile
Reaction, cut so its excerpt reaches VR 109.48 s exactly at the loop point (117.87 s, the video
length; the AAC runs ~0.17 s longer). VR 109.48 is the spot whose onset pattern best matches VR's
first 3 s, so the jump back to VR 0 reads as a bar line. Both VR excerpts share one gain. The mix's
fade_in/fade_out are 0 / 0.005 s. After "size." the duck releases, so the automation rides the bed
down 8 dB over the last 0.37 s to frame 0's ducked level (measured: about -37 dBFS at the end vs
-36 to -40 in the first 0.3 s). A 0.35 s reverse cymbal (low-passed at 3 kHz) runs into the seam and
lands on the frame-0 sub boom.

**Final draft mix** (build\mix\report_draft.json): -14.0 LUFS integrated, -1.5 dBTP true peak,
loudnorm linear, music -16.8 dB under speech. Audio-only preview: build\mix\audio_draft.m4a.
