# Sound design: Perlin noise (round 3)

User note on round 2: "you are putting music as a passive bg thing, it should be part of the design
narration; when you have sudden pauses for anticipation or anything, pause everything."
Machine spec: `music_automation.toml` (same times). Times = global s from `build\mix\timeline_draft.json`.

## Principles

1. **Silence is a cue, not an absence.** Cut music *and* SFX dead (30 ms) right before a question or
   reveal; the voice lands dry; the music returns on the payoff word. A quiet beat before a reveal
   adds drama; cutting music just before a key reveal heightens it ([pippit](https://www.pippit.ai/blog/using-silence-in-video-editing),
   [invideo](https://invideo.io/faq/when-should-i-use-silence-instead-of-music-or-sound-effects/),
   [Krotos](https://krotos.studio/blog/no-sound-in-sound-design)).
   Dry gaps stay 0.3-1.6 s: long enough to feel, short enough not to read as a dropout.
2. **Make silence look intentional:** stop on a cut, never let a phrase fade half-finished; re-enter
   on a downbeat of a new section ([foximusic](https://www.foximusic.com/blog/explainer-video-music-background/)).
3. **Bar-aligned edits.** Voxel Revolution is 120 BPM (measured): 1 bar = 2.0 s. Re-entries start on
   the track's own section starts (src 14, 59, 77), so every drop is a real downbeat.
4. **Arrangement follows the story** (trailer practice: sparse -> build -> riser -> silence -> hit -> full):
   sparse intro for the hook, full groove for building, the breakdown for "layers" and for 3D density,
   full B for payoffs. Volume steps per octave make the music *literally* stack in S04.
5. **Risers into payoffs, impacts on key words, low-pass for "something is wrong / not yet".**
   Filter-muffled music = anticipation; opening the filter = reveal.
6. **Keep ducking under voice** (bed well under narration, ~20 dB in explainer practice per
   [foximusic](https://www.foximusic.com/blog/explainer-video-music-background/), [Descript](https://www.descript.com/blog/article/how-to-sound-design-a-youtube-video));
   automation rides *on top* of the existing duck. Stingers/risers are not ducked but sit in pauses.
7. **Motif:** the hook's four rising pulses return as the sting's hits (Same / seed / same / mountain),
   closing the loop.
8. **Mobile/Shorts:** master stays -14 LUFS / -1 dBTP (YouTube normalises loud uploads down). Phone
   speakers drop below ~150 Hz, so impacts must carry 200 Hz-2 kHz body + a click, not only sub;
   fewer, stronger cues beat constant SFX ([Clueso](https://www.clueso.io/cluebooks/tasteful-screen-recording--using-sound-effects-sparingly)).

## Music

**Keep: "Voxel Revolution", Kevin MacLeod, CC BY 4.0** (already downloaded and logged in
`assets\LICENSES.md`; incompetech.com, file https://incompetech.com/music/royalty-free/mp3-royaltyfree/Voxel%20Revolution.mp3).
129.9 s, 120 BPM. Measured map (1 s RMS): intro 0-14 sparse, A 14-59 full, breakdown 59-77 sparse,
B 77-122 full, tail 122-126. Blocky chiptune-meets-electronic: fits the voxel world, energetic, and
its clear sections are exactly what the edit needs. The 162 s video reuses sections (6 segments), so
length is not an issue.

Fallbacks (need a download + the user's yes; length/BPM not verified online, incompetech's index
blocks automated fetches): Kevin MacLeod "Pixelland" (CC BY 4.0, chiptune, playful) and "Cipher"
(CC BY 4.0, electronic, darker dusk feel), both on incompetech.com. Attribution line in the
description as for Voxel Revolution.

**Stingers:** no clearly CC0 riser/impact pack was found (search hits were paid packs; OpenGameArt
"wierd whooshes" is multi-licence per file). So render them ourselves with kit.sfx (no licence needed):
- `sfx/gen/riser_2s.wav`: 2.0 s white-noise + saw sweep 200 Hz -> 4 kHz, exp gain -30 -> 0 dB, ends hard.
- `sfx/gen/riser_1s5.wav`: same, 1.5 s.
- `sfx/gen/impact_low.wav`: 55 Hz sine boom 0.8 s decay + 180 Hz body + 5 ms noise click, plus a soft 2 kHz "tok" (reads on phones).
- `sfx/gen/impact_soft.wav`: same at half length, -6 dB, no sub.

## Signature moments (6)

1. **Hook pulses** (0.21, 2.93, 3.35, 3.77): four rising block thumps, pitch climbing; soft impact on the 4th.
2. **"So what is it?"** (8.12-9.67): everything stops; the question hangs dry; groove A drops in on "Let's" 9.71.
3. **"That's Perlin noise"** (riser 49.95 -> silence 51.92 -> impact + full B at 52.30).
4. **"Rocks."** (73.67): S04's breakdown has grown a step per layer; riser under "tiny bumps", 0.47 s dry, impact + full B on "Rocks." (the track's own breakdown->B boundary).
5. **The overhang flaw** (102.11-106.77): music sinks underwater (lp 450 Hz, -8 dB) on "has a flaw", then total silence for "It can't make an overhang", the thud of the crossed-out ghost at 105.57 alone, music returns muffled on "So Minecraft uses noise in 3D".
6. **Y 256 peak** (riser 149.52, dry 151.35, impact + lift on "Y" 151.64) and **"Same seed, same mountain"** loop (music out at 159.30; four dry hits echo the hook; the loop restarts into the hook's music).

## Beat-by-beat score

Columns: music | stinger/hit | SFX (vs `sfx.toml`) | silence.

| beat | t | music | stingers | SFX | silence |
|---|---|---|---|---|---|
| B01.1 | 0.00-4.18 | intro src 0, -2 dB, open | impact_soft 3.77 | KEEP mountain/four x3 pulses; retune rates 0.7 / 0.85 / 1.0 / 1.2 (rising) | - |
| B01.2 | 4.43-9.37 | intro continues; **hard stop 8.10** | - | REMOVE knifeSlice + minimize on "So" | **8.12-9.67** |
| B02.1 | 9.67-12.95 | **drop in** groove A (src 14) at 9.67 on "Let's" | - | KEEP swing whoosh, chops | - |
| B02.2 | 13.20-15.95 | lp 700 Hz + -5 dB from 14.3 ("static") | - | KEEP glitch on "static", error on "hills" | - |
| B02.3 | 16.20-19.92 | filter opens + 0 dB at 16.2 ("Real ground") | - | KEEP scroll, confirmation | - |
| B03.1 | 20.24-25.48 | dip -5 dB (history aside) | - | KEEP open on "Ken" | - |
| B03.2 | 25.73-30.88 | back to -1 dB by 26.5 | - | KEEP | - |
| B03.3 | 31.13-35.66 | play | - | KEEP pluck | - |
| B03.4 | 35.91-40.45 | play | - | KEEP | - |
| B03.5 | 40.70-45.37 | play | - | KEEP | - |
| B03.6 | 45.62-51.87 | play; lp dips 1.5 kHz at 50.2 and opens with the riser; **cut 51.90** | riser_2s 49.95 | KEEP tick on "zero"; REMOVE minimize on "hides" (riser owns it) | - |
| B03.7 | 52.12-55.83 | **drop** full B (src 77) at 52.30 on "Perlin", +3 dB | impact_low 52.30 | KEEP award chime | **51.92-52.30** |
| B04.1 | 56.14-60.03 | breakdown (src 59) at 56.10, -6 dB, thin | - | KEEP thump | - |
| B04.2 | 60.28-66.07 | step -4 dB at "Layer two" 60.32 | - | KEEP thump on "Add" | - |
| B04.3 | 66.32-71.39 | step -2 dB at "Layer three" 66.36 | - | KEEP | - |
| B04.4 | 71.64-74.72 | step 0 dB at "Layer four" 71.69; cut 73.20; **drop** full B at 73.67 "Rocks." +3 dB | riser_1s5 71.69, impact_low 73.67 | KEEP doorClose on "Rocks" (layered with impact) | **73.20-73.67** |
| B04.5 | 74.97-81.01 | full B; one-bar swell +3 dB on "music" 77.36 | - | REMOVE bong (the music answers) | - |
| B04.6 | 81.26-85.32 | play | - | (none) | - |
| B04.7 | 85.57-92.10 | from 88.6 sink -6 dB, lp to 900 Hz by 92.0 ("never reaches") | - | KEEP glass on "twice" | - |
| B05.1 | 92.41-96.44 | crane-up: filter + level sweep open 92.0 -> 96.7 | - | KEEP rise on "height" | - |
| B05.2 | 96.69-101.81 | full, +2 dB on "height map", settles 99.0 | - | REMOVE doorOpen (music swell owns the reveal) | - |
| B06.1 | 102.11-106.52 | "has a flaw": lp 450 Hz, -8 dB by 103.5; music out at 102.11+fade 0.4 | impact_soft 105.57 | KEEP error thud at 105.57 (first sound after the dry line) | **104.20-105.52** |
| B06.2 | 106.77-112.24 | breakdown (src 59) returns on "So", -3 dB, lp 600 Hz (inside the density) | - | KEEP | - |
| B06.3 | 112.49-116.30 | lp opening | - | KEEP stone, water | - |
| B06.4 | 116.55-121.38 | lp 2.5 kHz by 116.5, opening | - | KEEP | - |
| B06.5 | 121.63-126.50 | full B arrives ~124.77 under "cliffs" (src 77); filter fully open 124.36 | - | KEEP creak | - |
| B06.6 | 126.75-131.31 | full B | - | KEEP | - |
| B06.7 | 131.56-139.17 | play | - | KEEP 3 selects | - |
| B06.8 | 139.42-144.82 | play | - | KEEP 3 switches | - |
| B06.9 | 145.07-153.43 | build to +2 dB; riser lp; **drop** +4 dB at "Y" 151.64 | riser_2s 149.52, impact_low 151.64 | KEEP maximize on "jagged", confirmation on "256" | **151.35-151.64** |
| B06.10 | 153.68-157.51 | settle -2 dB, recede | - | KEEP glass on "octaves" | - |
| B07.1 | 157.81-162.13 | recede to -6 dB, lp 1.2 kHz; **music out 159.30**; ends dry | impact_soft 160.90 | KEEP whoosh at start, tick on "seed", footstep on "mountain"; ADD footstep on "Same" 159.65 and "same" 160.60 (hook motif) | **159.30-159.62** |

The loop: the video ends on a dry hit + decay; the replay opens with the hook's intro, so the restart
feels like the music arriving, not a jump.

## Notes for kit.mix

- Automation applies to the music bus *after* voice ducking; silences mute music + SFX + stingers.
- SFX edits above go into `sfx.toml` (remove 4, retune 4, add 2).
- `sfx/gen/*.wav` need rendering before the mix (specs above).
