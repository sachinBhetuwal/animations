# Sound bible: honest-map, round 5 (final sound design)

**Phase 2 built 2026-11-22.** See sound_design.md, "Final". Changes from this bible:
- Build-ups also ride +2 to +3 dB through `[[auto]]` keys: S04 scan, S05 proof, S07 build, "The UN".
- The stem's low end is reshaped for phones: −6 dB below 70 Hz, +3 dB at 90–220 Hz.
- Every drop downbeat adds a kick and a taiko accent under the BOOM.
- The loop length is the video stream (117.86 s), so the last 3 beats are 0.5167 s.

Status (phase 1 text below, kept as written): phase 1 (research and design). Nothing is downloaded, and the current mix
(`music_automation.toml`, `sfx_sig.toml`, `project.toml`) is untouched. The proof of concept is
`sound/make_beat.py`, built from on-disk sounds only, and it renders to `build/beat/`.

What the user asked for: "design the sound /beat/intro beat, or beats during buildups pauses,
throughout the video… no compromise." Rejected so far: a melodic library song as the bed, Kenney UI
blips, an 81-cue palette, and the cut-up MacLeod underscore ("still not satisfied"). The missing
piece is a **designed beat**.

---

## 1. Research: how editors score narration with beats

| # | Technique | What editors do | Source |
|---|---|---|---|
| R1 | **Sting out, then land the moment dry** | Stop the cue on the key line and let the reaction play with no music. If the cue is the same before and after, drop it out for a few beats to land the moment, then bring it back. A cue running through the moment "softens the punch". | [Frame.io, reality-TV techniques](https://blog.frame.io/2017/10/25/4-reality-tv-editing-techniques/) |
| R2 | **Swell that peaks on the cut** | Put a reversed cymbal or swell under the last shot so it peaks "just as you cut" into the next cue. Use the same sub hit on every angle of one action. | same Frame.io article |
| R3 | **Build, then sting out before the verdict** | In a judgment scene the cue builds, stops just before the reveal, and the reveal plays with no music. | same Frame.io article |
| R4 | **Silence before the drop** | Leave half a bar or a bar of silence before the drop, filled only by a riser or reverb tail so it doesn't read as dead air. | [EDMProd, build-ups guide](https://www.edmprod.com/ultimate-guide-build-ups/) |
| R5 | **Compounding snare roll** | Start with a snare on every beat, then 8ths, doubling the speed and shortening the length. Don't stack "10 different snare rolls". | same EDMProd guide |
| R6 | **Filter sweeps and high-pass** | Automate a low-pass cutoff upwards on synths or noise, and high-pass the drums or kick as the build speeds up, so the drop hits harder. | same EDMProd guide; [MusicRadar, synth sweep FX](https://www.musicradar.com/how-to/synth-sweep-fx) |
| R7 | **Bring the beat back filtered** | Re-introduce the drums in the last bars under a high-pass (about 250 Hz), which then opens on the drop. Mute everything, reverb sends included, right before the drop. | [MusicRadar, 6 build-up tricks](https://www.musicradar.com/how-to/6-essential-build-up-edit-and-fill-tricks) |
| R8 | **Layer the build gradually** | Automate loops and snare rolls to come up slowly over time. Vary the entry into the drop, for example "a unique gap of silence". | [Splice, 6 tips for build-ups](https://splice.com/blog/6-tips-for-effective-build-ups/) |
| R9 | **Taking away builds tension** | Removing elements can build more tension than adding them. | [musicproductionwiki, tension and drops](https://musicproductionwiki.com/articles/how-to-build-tension-and-drops-in-edm) (summary via search) |
| R10 | **Half-time / double-time feel** | Half-time comes from where the accents fall, not from the tempo: the snare moves to beat 3 while the hi-hat keeps the subdivision. Fewer snare hits feel slower. Switching to 2 and 4 doubles the felt energy at the same BPM. | [Soundbrenner, half-time feel](https://www.soundbrenner.com/blogs/articles/half-time-feel); [Wikipedia, Half-time (music)](https://en.wikipedia.org/wiki/Half-time_(music)) |
| R11 | **Tape-stop and record-scratch** | A tape stop is a pitch-down slide that kills the audio, a staple for the moment a plan falls apart. With a scratch, match its direction to the visual turn, and let the silence after the stop carry the reaction. | [Morphic, tape stop](https://morphic.com/resources/sounds/tape-stop-sound-effects); [Sonilo, record scratch](https://sonilo.com/sound-effects/record-scratch); [Kapwing](https://kapwing.com/resources/how-to-do-the-record-scratch-yep-thats-me-meme) |
| R12 | **Cut and splice on the beat** | Music follows a beat, so splice it on beats to fit a length, and trust the ear over the waveform. Cuts, captions and motion follow the same rhythm. | [Artlist, editing music into video](https://artlist.io/blog/?p=1289); [CapCut, beat-sync editing](https://www.capcut.com/create/sports-highlight-editing-beat-synced-ai-reels) |
| R13 | **Fit narration to musical phrases** | Ken Burns shortens or lengthens narration so it meets a musical phrase. Here that runs the other way: the beat re-anchors to the words. | [MasterClass, Ken Burns: the power of music](https://www.masterclass.com/classes/ken-burns-teaches-documentary-filmmaking/chapters/the-power-of-music-7d9d78c3-6050-4388-b73a-ddc4eee8a7a0) |
| R14 | **The first second** | Short-form guidance puts the hook in the first 0.5–1 s, with sound and picture deciding the first second. Treat this as editor consensus, not platform data. | [CapCut, first-3-second hook patterns](https://www.capcut.com/create/short-form-video-hooks-first-3-second-patterns); [OpusClip, editing tips](https://www.opus.pro/blog/video-editing-tips) |
| R15 | **Ducking amounts** | Typical starting duck is 6–12 dB with a 30–80 ms attack and a 250–700 ms release. The commonest mistake is over-ducking, where the audience "hears the automation". | [CapCut, audio ducking](https://www.capcut.com/create/audio-ducking-for-clear-dialogue-in-video) |
| R16 | **Duck only where it matters** | Dip the music under the key phrase and leave the rest. A bed "does not need to run through every instruction". | [ShortsFast, music under narration](https://shortsfast.com/blog/mix-background-music-under-narration-without-masking-speech/) |
| R17 | **Carve the voice band out of the music** | Cut the music 2–4 dB in the 2–5 kHz presence band instead of raising the voice. | [No Film School, dialogue trick](https://nofilmschool.com/2015/05/simple-trick-will-make-your-dialogue-sound-better-stand-out); [Vashi Visuals, EQ for video](https://vashivisuals.com/5-eq-audio-for-video-tips-) |
| R18 | **Explainer bed level and tempo** | Library guides suggest instrumental, steady beds at 90–115 BPM, mixed 20–25 dB under the voice. The user's standing target is 16–17 dB, louder than this. | [Foxi Music, explainer music](https://www.foximusic.com/blog/explainer-video-music-background/) |
| R19 | **Seamless loops** | Plan the ending to flow into the opening, make the audio loop too, and cut end and start on equivalent beats (the first beat of adjacent bars). Check the exported file, not only the timeline. | [vidIQ, looping Shorts](https://vidiq.com/blog/post/double-youtube-watch-time-looping-shorts); [CapCut, seamless loops](https://www.capcut.com/create/seamless-loop-videos-continuity-techniques); [VEGAS forum](https://www.vegascreativesoftware.info/us/forum/best-settings-for-seamless-shorts-loop--148867) |
| R20 | **Custom score per film** | Kurzgesagt's videos each get their own composed soundtrack (Epic Mountain), which gives each a distinct mood. I found no first-hand interview on how Vox, Johnny Harris or Veritasium cut beats to narration, so the channel claims here rest on the editing literature above. | [Kurzgesagt, our process](https://kurzgesagt.org/youtube/) |

**What this means for us (the rules this design follows):**
1. A beat under narration is **a groove that stops**. Its power comes from where it is absent (R1, R3, R4, R9).
2. Every reveal is a **drop**: silence or a swell, then the downbeat, the signature hit and the fuller groove together on the word (R2, R4, R7).
3. Build-ups **add one layer per bar**: kick, then ticks, then backbeat, then taiko quarters, then taiko 8ths with a roll, with a filter opening and a riser ending dead at the stop (R5, R6, R8).
4. **Half-time** for explanation, **double-time feel** (backbeat on 2 and 4) for payoffs, at one tempo (R10).
5. **Tape-stop** only for the two twists, where the idea "falls apart" (R11).
6. Under dense speech: a sparse kit, the presence band carved out, and a light duck instead of a deep one (R15–R17).
7. The loop seam is **a bar line** (R19).

---

## 2. The concept

**"The clock and the boom."** This is a story about measuring the world and finding the measurement
rigged, told at news pace. The beat is a **ticking investigation pulse at 117 BPM**, cinematic and
hybrid: a heartbeat kick, a real mechanical clock tick as the hi-hat, a dry acoustic snare for the
backbeat, and hand taikos for the builds, over a low rumble drone. Nothing in it is melodic, so
it never competes with the voice as a song would. Two sounds define the video. The **TICK** is the
clock that keeps measuring: it is the hat in every groove, and the only thing left in the long
held questions, where it counts in to the answer. The **BOOM** (impact_whoosh_deep, already the
reveal sound the user accepted) only ever lands on a reveal word, always as the downbeat of a drop.
The grid is one tempo, but it **re-anchors on every reveal**. Each stop is a fermata: the beat holds
its breath, and the next downbeat lands exactly on the word. So "164", "fourteen", "four", "honest",
"Equal" and the last "honest" are all bar ones. Explanation runs in half-time, payoffs switch to a
double-time feel, the two "wait, no" turns get a tape-stop, and the two "the price" turns drop the
beat underwater. The last bar is shortened to three beats, so the final "honest about size" groove
lands its fourth beat on frame 0, which is where the intro's heartbeat starts.

---

## 3. The beat spec

**Tempo:** 117 BPM. A beat is 0.5128 s, an 8th 0.256 s, a 16th 0.128 s, a bar 2.051 s.
- Why 117: frame 0 to "164" (2.05 s) is exactly one bar, so the intro is one bar and "164" is
  bar 2's downbeat.
- 8th-note ticks (3.9 per second) sit under a 185 wpm read without stuttering.
- R18 puts library explainer beds at 90–115 BPM; 117 sits just above that, matched to the news pace.
- The last bar's three beats stretch 1.2% (0.5067 s) so the seam is sample-exact.

**Grid rule:** one tempo; the downbeat re-anchors on the drop word after every stop. Where there is
no stop (the two "price" turns, S05 to S06), the grid runs on. S07's build is anchored *backwards*
from "Equal", so its first downbeat falls on the end of "shapes." (96.12).

**Patterns** (16 steps per bar; T = tick 8ths with quarters accented +3.5 dB):

| name | kick | snare / backbeat | tick | feel |
|---|---|---|---|---|
| intro | 1, 1-e (lub-dub) | none | 8ths | heartbeat plus a taiko pickup on 3, 4, 4-and |
| heart | 1, 1-e (lub-dub) | none | quarters | held breath |
| heart8 | lub-dub on 1 and 3 | none | 8ths | pulse quickens |
| half | 1, 2-a, 3-and | beat 3 | 8ths | **half-time** (explaining) |
| full | 1, 2-and, 3-and | 2 and 4 | 8ths | **double-time feel** (payoff) |
| light | 1, 2-and, 3-and | rim on 4 | 8ths | S03 sailing, warm |
| ticks | none | none | quarters | the clock alone |
| tk4 / tk8 | (build layer) taiko quarters / taiko 8ths, alternating the two hand drums | | | |
| sn8 | (build layer) snare 8ths on beats 3–4 of the last build bar, alternating hands, crescendo | | | |

**The kit** (★ = signature; *dl* = phase-2 download, see §6):

| voice | sample | treatment |
|---|---|---|
| Kick | *dl* acoustic kick (Renoise CC0 kit, muffled, two velocities) + on-disk `sub_drum_bass_hit` (first 0.35 s, −6 dB) for sub weight | The acoustic layer is what makes the kick audible on a phone. On-disk kicks are 96–98% sub (cards), which a phone speaker cannot reproduce. |
| ★ TICK (hat) | on-disk `clock_tick_close` (Mixkit 1059), one tick, 94 ms | Centroid 4.9 kHz, so it sits above the voice's presence band. Accents ±3.5 dB, quarters in silences. |
| Snare | *dl* Renoise snare centre, L and R hands × velocities (round-robin) | Backbeat −5 dB, a short room tail. Rolls use the snare edge. |
| Rim | *dl* Renoise rim shot | S03 "light" groove only |
| Taiko | *dl* Mixkit 558 "Tribal dry drum" + 562 "Hand tribal drum", alternating | Build layers only. Never under a stressed word on its own. |
| Roll | *dl* Mixkit 577 "Tension and suspense drum roll", trimmed so its crescendo ends at the stop | The two biggest builds (S07 last bar, "The UN"). A performed buzz roll, so it is not a clicky 16th stutter. |
| Sub knocks | on-disk `sub_knocking` (accelerating sub knocks, 3 s, LP 400 Hz) | Pre-drop acceleration into "what?" and "that's" |
| Riser | on-disk `riser_trailer`, LP 1.4 kHz | Ends dead at the stop. Kept off the 2–5 kHz band. |
| Reverse swell | on-disk `cymbal_crash_pd` reversed, last 1.0 s, LP 6 kHz | Sucks into "this", "unroll", "Equal" and frame 0. Rides through the stops (R2). |
| Drone | on-disk `sub_rumble_hum`, looped, −19 dB in the stem | Holds the floor. Gated by every stop, so the silences are truly dead. |
| ★ BOOM | on-disk `impact_whoosh_deep`, peak-aligned on the word (sfx_sig.toml) | Lands on the drop downbeat: 164, fourteen, this, what, four, honest, match, Equal, honest (+2). |
| Tape-stop | the beat itself, varispeed 1 → 0 over 0.40–0.42 s | DSP on sampled audio, not a synth sound |

**Retired:** the cut-up MacLeod underscore (all of it: different tempos would fight the grid) and
the `whoosh_deep_air` move cue (the user asked for one or two signature sounds; big moves are now
marked by beat events such as reverse swells, taiko fills and filter opens).

**Levels, EQ and ducking:**
- Beat (music bus) at **−17 dB LUFS under speech** and about −15.5 dB in the gaps.
  Measured on the proof-of-concept voice+beat preview: −17.0 under speech, −15.5 in gaps.
- **Duck only 4 dB** (attack 0.15 s, release 0.4 s), like a light sidechain. The beat keeps its
  punch, and the arrangement (sparse under dense speech) does the clearing, not a 11.5 dB duck that
  would make the groove pump (R15, R16).
- The stem carries its own **presence carve: −4 dB over 1.5–4.5 kHz** (R17). Ticks sit above it and
  kick and drone below it, so only snare and taiko bodies are thinned in the voice band.
- Filter moves are inside the stem: LP 1.6 kHz through S02, 320 Hz on both "price" turns, 900 Hz from
  "But" to "lying", 700 Hz → open over S07's last two build bars.
- The BOOM stays at −6 dB vs the voice (the last "honest" at −4), as now.

---

## 4. Beat map (word times: draft build, `kit.mix.timeline`)

Times are video seconds. "Drop" means: stop or swell, then on the word the downbeat, the BOOM where
listed, and the next groove. Every stop is a **dead** silence (beat and drone gated) unless it says
otherwise.

### Intro (0.00–2.05), the first second
| time | words | beat state | events |
|---|---|---|---|
| 0.00 | (frame 0) | **downbeat, full level, no fade**: lub-dub kick, ticks 8ths, drone | On a loop, the reverse swell from 116.8 lands here. On first play it is a cold open on a heartbeat. |
| 0.00–2.05 | "This September, the UN voted," | intro bar: heartbeat + ticks | Taiko pickup on 1.03 / 1.54 / 1.79 (beats 3, 4, 4-and) under the stud sweep |
| 2.05 | "**164**" | **DROP 1**: bar 2 downbeat | BOOM. Groove becomes **half-time**. |

### S01 hook (2.05–15.6)
| time | words | beat state | events |
|---|---|---|---|
| 2.05–8.20 | "164 to 1, to stop making Africa look small. On the Mercator map," | half-time groove | 4.90–5.55 on "small": kick and backbeat drop out, ticks only (it *feels* small) |
| 8.20–9.96 | "Greenland looks about as big as Africa." | half-time + **taiko quarters** (build 1) | the false equality builds |
| 9.96–11.29 | (pause) "Africa is" | **STOP, dead** (1.33 s), cut on the end of "Africa." | voice alone: "Africa is…" |
| 11.29 | "**fourteen**" | **DROP 2**: **double-time feel** (backbeat 2 and 4) | BOOM |
| 13.34–14.85 | "So why is the world's most famous map" | full + **taiko 8ths** | |
| 14.85–15.05 | (breath) | **STOP** 0.2 s | 1 s reverse swell sucks into "this" |
| 15.05 | "**this** wrong?" | **DROP 3**: full bar | BOOM on "this" (moved from "wrong", so it is the downbeat) |

### S02 a ball won't lie flat (15.6–25.2)
| time | words | beat state | events |
|---|---|---|---|
| 15.05–17.10 | "this wrong? The Earth is a ball," | the full bar runs out; **LP closes to 1.6 kHz** from 16.05 | the world goes soft: gear-down |
| 17.10–21.21 | "and a ball won't lie flat. Press an orange peel flat, and it tears." | **heartbeat** (lub-dub, quarter ticks), filtered | taiko accent on "tears" (20.36) |
| 21.21–23.26 | "So every flat map stretches something." | heart8 (pulse quickens, ticks 8ths); LP opens 1.6 kHz → full from "stretches" (22.60) to 24.1 | |
| 23.26–24.11 | "The question" | + taiko 8ths; accelerating sub knocks (3 s) end on "is" | build |
| 24.11–24.80 | "is:" | **STOP, dead** 0.69 s | |
| 24.80 | "**what?**" | **HIT** only: kick + taiko, no groove | BOOM; its ring is the only sound until 25.55, then the beat cuts |

### S03 Mercator's choice (25.5–46.0)
| time | words | beat state | events |
|---|---|---|---|
| 25.54–32.96 | "In 1569, Mercator drew a map for sailors: a straight line on it is a steady compass heading." | new groove **"light"** (rim on 4, ticks 8ths): the warm sailing bar | downbeats 25.54, 27.59, 29.64, 31.69 |
| 32.96 | "The **price**:" | **FILTER-DOWN**: LP 20 kHz → 320 Hz in 0.4 s; groove → heartbeat (grid continues) | something's wrong |
| 33.74–35.79 | "the land stretches more and more" | underwater heartbeat + taiko quarters | |
| 35.79–36.73 | "toward the poles," | heart8 + taiko 8ths; LP climbs 320 → 1.1 kHz; riser (LP 1.4 kHz) ends dead at 36.73 | |
| 36.73–36.93 | (breath) | **STOP** 0.2 s | |
| 36.93 | "**four** times too big" | **DROP 4**: the filter snaps open, full groove | BOOM |
| 36.93–41.03 | "…by sixty degrees north. Greenland swells." | full | |
| 41.03–42.12 | "Africa, on the equator," | half-time | |
| 42.12–43.16 | "doesn't. So," | groove drops out, **drone only** | the quiet counter-proof |
| 43.16–45.37 | "can a map keep sizes" | **STOP**: everything out except **the CLOCK counting in**: 4 quarter ticks (43.32, 43.83, 44.34, 44.86), a slight crescendo | "tick, tick, tick, tick…" |
| 45.37 | "**honest?**" | **DROP 5**: heartbeat bar | BOOM |

### S04 the honest map (46.0–61.4)
| time | words | beat state | events |
|---|---|---|---|
| 45.37–47.42 | "honest? Here's the simplest way." | heartbeat | |
| 47.42–49.47 | "Wrap paper around the globe" | **half-time** groove ("the machine") | |
| 49.47–51.52 | "at the equator, project every point" | half + taiko quarters | |
| 51.52–53.19 | "straight out sideways," | half + taiko 8ths + riser ending dead at "and" | the scan build |
| 53.19–53.31 | "and" | **STOP** (voice says "and" dry) | reverse swell into "unroll" |
| 53.31 | "**unroll** it." | **DROP 6**: full groove (no BOOM; the swell and the downbeat carry it) | |
| 57.03 | "Africa is **huge**." | full; taiko + kick accent on the 16th before beat 4 (57.03, 20 ms ahead of the word) | |
| 57.41–57.86 | | half-time | |
| 57.86 | "**But** is this map honest," | **FILTER closes** to 900 Hz in 0.4 s | doubt |
| 59.34–59.76 | "or **lying**…" | **TAPE-STOP 1**: the beat winds down to a halt, ending on the word's end | the idea falls apart |
| 59.76–61.41 | "…just differently?" | **STOP, dead** (1.65 s) | voice alone |

### S05 why it works (61.4–87.4)
| time | words | beat state | events |
|---|---|---|---|
| 61.41 | "**Follow** Greenland." | restart from nothing: heartbeat | |
| 63.46 | "the globe is narrow," | heart8 | |
| 65.51 | "the projection stretches it, about three times wider." | half-time | |
| 67.56 | "That should make it bigger." | half + taiko quarters | |
| 68.82–69.24 | "**bigger**." | **TAPE-STOP 2** | "that should…" — no |
| 69.24–70.72 | "But look from the side." | **STOP, dead** through the camera swing | |
| 70.72 | (camera lands side-on) | **DROP 7 (soft)**: heartbeat kick on the landing | |
| 70.72–83.11 | "Up here, the surface tilts … three times flatter:" | **the proof build: one layer per bar for 6 bars**:<br>70.72 heartbeat<br>72.77 + ticks 8ths ("A long walk north")<br>74.82 + half-time backbeat ("a little height. The projection")<br>76.87 + taiko quarters ("keeps only the height")<br>78.92 + taiko 8ths, filter opening ("Greenland gets about three times flatter")<br>80.97 **full** + riser ("Three times wider, three times flatter:"); "Three" lands on the bar line (81.02) | |
| 83.11–83.44 | (pause) | **STOP, dead** 0.33 s | |
| 83.44 | "**same** area." | **DROP 8**: full groove | kick + swell (no BOOM: it is saved for "match") |
| 84.47–86.25 | "And at every latitude, the two" | full + taiko 8ths + riser | |
| 86.25 | "**match** exactly." | the groove's kick on 2-and (83.44 + 5.5 beats = 86.26) | **BOOM**: the S05 peak |

### S06 the price (87.4–96.2)
| time | words | beat state | events |
|---|---|---|---|
| 87.54–89.59 | "So every country keeps its true size." | half-time (calmer; same grid, no stop) | "size." lands on the bar line (89.59) |
| 89.59–90.48 | "size." | heartbeat | |
| 90.48 | "The **price**?" | **FILTER-DOWN** to 320 Hz: the S03 rhyme | |
| 91.55 | "Shapes are **squashed**" | underwater heartbeat; taiko thud on "squashed" | |
| 92.45–92.95 | "flat near the poles." | filter re-opens | |
| 93.53–96.12 | "No flat map can keep both sizes and shapes." | **the clock alone** (quarter ticks) | the law, stripped bare |

### S07 back to the news (96.1–117.8) and the loop seam
| time | words | beat state | events |
|---|---|---|---|
| 96.12 | "shapes." (end) | downbeat of the **5-bar build, anchored backwards from "Equal"** | |
| 96.12–98.17 | "The trick goes back to Archimedes:" | heartbeat | |
| 98.17–100.22 | "a ball and the can around it" | heart8 | |
| 100.22–102.28 | "have the same surface, slice" | half-time | |
| 102.28–104.33 | "for slice. Lambert made it" | half + taiko quarters; LP drops to 700 Hz then sweeps fully open over the last two bars | |
| 104.33–106.08 | "a map in 1772." | half + taiko 8ths + **snare roll** (crescendo, ends dead) + riser | |
| 106.08–106.38 | (pause) | **STOP, dead** 0.3 s, with a 1 s reverse swell | |
| 106.38 | "**Equal** Earth," | **DROP 9**: full groove (106.38, 108.43) | BOOM |
| 110.48–112.53 | "every size true. Every map" | half-time | |
| 112.53–113.31 | "picks its lie." | **the clock alone** | the title line, bare |
| 113.31–113.61 | (pause) | **STOP, dead** | |
| 113.61–116.08 | "**The UN** just asked the world to pick the one" | heartbeat + taiko 8ths + snare roll; accelerating sub knocks end on "that's" | the final build |
| 116.08–116.31 | "that's" | **STOP, dead** (voice dry) | |
| 116.31 | "**honest** about size." | **DROP 10**: full groove, a 3-beat bar (beats 116.31 / 116.82 / 117.33) | BOOM +2 |
| 116.8–117.83 | "size." → seam | full groove; reverse swell (1 s) rises into frame 0 | |
| **117.83 = 0.00** | **loop seam** | the 4th beat of the last bar **is** frame 0, the intro's downbeat (heartbeat) | full → heartbeat is a bar-line breakdown, not an ending |

**How the loop seam works:**
- Same tempo, same kit, same drone on both sides, and the seam falls exactly on a beat (R19).
- The stem is rendered on a **circular buffer** the length of the video. Kick, snare and BOOM tails
  that ring past 117.83 wrap onto 0.00–0.4, so the first play's frame 0 already contains the loop's
  tails, and the seam is sample-exact (proof: `poc_seam_-4s+4s.wav`, its card shows one continuous
  groove).
- There is no fade: `[[seg]]` fade 0/0 and `[mix] fade_out = 0`.
- The duck envelope must also be circular (§5), or the voice gap across the seam (117.50 → 0.04)
  ducks differently at the end than at the start.

**Pause grammar (consistent throughout):**
- Dead stop before a reveal: 9.96, 24.11, 106.08, 113.31, 116.08, and 83.11.
- Breath (0.12–0.2 s) with a reverse swell into a reveal that follows without a real pause: 14.85,
  36.73, 53.19.
- Clock count-in for the one long question: 43.16–45.37.
- Tape-stop plus dead silence for the two "wait, no" twists: 59.34, 68.82.
- Filter-down for the two "price" turns: 32.96, 90.48.
- Breakdown to the clock alone for the two laws: 93.53 "No flat map", 112.53 "picks its lie".

---

## 5. Implementation plan (phase 2, after approval)

1. **Downloads** (§6) go to `assets/sfx/beat/`. Unzip `AcousticKitTwoHanded.xrni` (a zip of FLAC
   plus XML) into `assets/sfx/beat/acoustic_kit/`, keeping only the kick, snare centre/edge (L/R,
   velocities) and rim. Run Python with `-I` on the extracted files (untrusted-data rule). Add
   `LICENSE.txt` and log all of it in `assets/LICENSES.md`.
2. **`sound/make_beat.py`** (exists, the proof of concept):
   - Add `kit_final()`, which loads the downloads: kick = acoustic kick + sub layer; snare
     round-robin L/R × velocity; rim; taiko alternating 558/562; roll 577 trimmed to end at the stop.
   - Add a short room tail on the snare.
   - Write `build/beat/beat_stem_<profile>.wav`.
   - Card it. Tune GAIN per voice by card and by the voice+beat preview.
3. **`sound/make_score.py`**: add variant `beat`, which writes `music_automation.toml` as:
   - one `[[seg]] at=0 src="../build/beat/beat_stem_draft.wav" fade_in=0 fade_out=0 gain=0`;
   - no `[[silence]]`, `[[lp]]` or `[[auto]]`, since the stem renders its own stops and filters.
     The current file is kept as `music_automation_underscore.toml` for A/B.
4. **`sound/make_sfx_sig.py`**: the BOOM list becomes 164, fourteen, **this** (was "wrong"), what,
   four, honest, match, Equal, honest(−4). Drop the 8 `whoosh_deep_air` move cues.
5. **`project.toml [mix]`** (start values; tune until `report_draft.json` shows music_under_speech
   −16.5 to −17.0):
   - `bed_db = 13`, `duck_db = 4`, `attack = 0.15`, `release = 0.4`
   - `fade_in = 0`, `fade_out = 0`
   - `loop = true`
6. **`kit/mix.py`** (opt-in, other videos unaffected):
   - With `loop = true`, compute `ramp()` on the mask wrapped by 2 s at each end, then slice back,
     so the duck is continuous across the seam.
   - `_load` already accepts `../build/...` paths.
7. **QA**:
   - `vid mix honest-map draft`, then `python -m kit.audiogram mix honest-map draft`.
   - Check each section's audiogram against §4: stops dead, BOOMs on the drop words, no beat
     energy in 1.5–4.5 kHz above the voice.
   - Check the seam card, then do a phone listen. On a phone the kick must still read, which is
     why the acoustic kick is in the kit.

---

## 6. Download request (needs the user's approval; nothing downloaded)

Every URL below returned **HTTP 200 to a HEAD request** on 2026-11-22, and the byte counts are that
response's Content-Length. Everything else in the design is already on disk.

| id | title | source page | direct URL | bytes | licence | role |
|---|---|---|---|---|---|---|
| acoustic_kit | Acoustic Kit Two Handed (crash_noise_division), Renoise instrument: kick, snare centre/edge, rim, hats, L/R hands × velocities | https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/description.html | https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/AcousticKitTwoHanded.xrni | 18,768,099 | CC0 1.0 ("CC0, Public Domain", LICENSE.txt in the same folder); https://creativecommons.org/publicdomain/zero/1.0/ | The phone-audible kick, the backbeat snare (round-robin hands, so no machine-gun), the rim |
| acoustic_kit_licence | LICENSE.txt | same folder | https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/LICENSE.txt | 19 | (the licence record) | keep beside the kit |
| taiko_dry | Tribal dry drum (Mixkit 558) | https://mixkit.co/free-sound-effects/drum/ | https://assets.mixkit.co/active_storage/sfx/558/558-preview.mp3 | 17,695 | Mixkit Sound Effects Free License (commercial and YouTube use, no attribution); https://mixkit.co/license/ | Taiko build layer, hand 1 |
| taiko_hand | Hand tribal drum (Mixkit 562) | https://mixkit.co/free-sound-effects/drum/ | https://assets.mixkit.co/active_storage/sfx/562/562-preview.mp3 | 30,057 | Mixkit SFX Free License | Taiko build layer, hand 2 (alternates with 558) |
| roll_tension | Tension and suspense drum roll (Mixkit 577), 0:14 | https://mixkit.co/free-sound-effects/drum/ | https://assets.mixkit.co/active_storage/sfx/577/577-preview.mp3 | 433,120 | Mixkit SFX Free License | Crescendo roll into "Equal" and "honest about size" |

**Total: 5 files, 19,248,990 bytes (about 18.4 MiB).** 97.5% of it is the acoustic kit, whose
FLAC multisamples can't be fetched separately. Only its kick, snare and rim would be used.

**Considered and left out:**
- Wikimedia Commons drum one-shots (Snare drum unmuffled.ogg, Floor tom.ogg, Bass drum.ogg) are
  CC BY-SA, share-alike, which was excluded in round 3.
- Commons "02 Taiko2 (short).oga" is CC0, but it is a 25 s live performance with its own tempo,
  so it can't be used as one-shots.
- Breadmachine "Drumbrute Impact" (CC0, 2.4 MB) sits on itch.io behind a JavaScript download, with
  no direct URL.
- Freesound needs a login, and Pixabay blocks scripts.
- The USAF Band drum roll (public domain, 1,679,425 bytes) is a fallback if 577 does not fit.
- No tape-stop sample is needed: the tape-stop is rendered from the beat itself.

---

## 7. Proof of concept (on-disk sounds only): done

`.\.venv\Scripts\python.exe videos\honest-map\sound\make_beat.py draft --poc` renders these files
in `build/beat/`:
- `beat_poc.wav`: 117.83 s, every block, stop, filter and tape-stop in §4.
- `poc_S01_0-16s.wav`, `poc_S05_70-88s.wav` and `poc_seam_-4s+4s.wav`, carded in `poc_cards.png`.
- `preview_voice+beat_*.wav`: a voice+beat preview with a 4 dB duck at −17 dB, carded in
  `preview_cards.png`. It is not a `vid mix`; the mix is untouched.

Stand-ins:
- snare = wood knock + crash burst;
- taiko = trimmed `impact_drum_deep`;
- kick = `heart_deep_impact` + `sub_drum_bass_hit`.

Measured:
- **The stops are dead.** Stem RMS −240 dB in 9.96–11.29, 24.11–24.80, 59.76–61.41, 69.24–70.72.
  The count-in window holds only the ticks (−38.7 dB).
- **Beat level:** −17.0 dB under speech, −15.5 dB in gaps.
- **The seam card shows one continuous groove** across 117.83 → 0.
- **The kick is the weak point:** the proof-of-concept stem is 68–71% sub energy, so on a phone it
  would read mostly as ticks. This is why the acoustic kick is the main download.
