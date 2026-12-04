# Spotting: S01–S03 (0–78.5 s), "If the apple falls, does the Moon fall too?"

Sound supervisor, first half. Spotted by eye from `qa\audio\S01–S03_audiogram.png`, the word times in
`build\mix\timeline_draft.json`, `script\script.md`, `board\shots.yaml` (`built:`), `decisions.md` and
the event times in `scenes\s01_hook.py`, `s02_apple.py`, `s03_throw.py`. The current mix is voice only.

## Verdict (5 lines)

1. Right now every silent hold really is silent (the voice lane drops to the floor, no music, no SFX), so the 1.5–3.0 s holds feel like dead air instead of planned stops. Nothing marks the cannon, the crash or the reveals.
2. The story has a clear energy curve: hook question → story → a ladder of questions up to "The Moon?" → three cannon shots, each bigger → "all the way around" → the what-if crash → "a circle". The beat should climb that ladder and **stop dead** before each top step.
3. One tempo, **92 BPM (beat 0.652 s)**, fits the takes very well: from frame 0, "this?" (0.67), "falls" (1.96), "Moon" (3.26), "too?" (3.91) and "About" (5.87) all sit on the grid, and so do "treetop / clouds / Moon?" from the 16.55 re-anchor.
4. Signatures: **★TICK** (a short, high-passed tick, the pulse of the whole film, and in S04 the clock's second) and **★BOOM** (one composite cannon + deep drum impact). The BOOM *is* the cannon, so "Fire" and every reveal are the same sound. Escalation comes from what the groove does after the BOOM, never from a different sample.
5. The `sound:` block in `shots.yaml` (felt piano, low strings, chimes, bell, glassy shimmer, whooshes, separate thud/stem-snap foley) predates the user's rules and is **superseded**: no melody, no whooshes, no chimes; rewinds use the reversed BOOM and stops use a tape-stop of the stem.

## The design in one table

| element | what | treatment | level |
|---|---|---|---|
| Tempo | 92 BPM, 4/4, beat 0.652 s, bar 2.609 s | frame 0 = downbeat (the loop seam is a bar line). One tempo; after each dead stop the downbeat re-anchors on the reveal word (anchors A1–A8 below) | – |
| ★TICK | closed-hat first ~60 ms (`acoustic_kit\hat_closed_*`, L/R round-robin) or a licensed clock tick | HP 4.5 kHz, a "tick", not a "tss"; quarters when alone, 8ths in the groove | −7 dB in stem |
| ★BOOM | ONE pre-mixed file: `cinematic\impact_drum_deep` (body, centroid ~250 Hz) + a sampled cannon shot LP 1.2 kHz (needs a licensed download, ask first; without it, the impact alone) | peak-aligned, identical gain every time | −6 dB vs voice peak (hook −8) |
| Kick | `kick_reso/stop` + `sub_drum_bass_hit` −9 | also plays every diegetic landing (apple, cannonball): the landing is a kick | |
| Snare | `snare_center`, backbeat 2 & 4 | only in **full** sections, never under dense speech | −4 |
| Hand drums | `taiko_hand` / `taiko_dry` | accents, builds, the B02.2 bonk, the B03.11 steps | |
| Drone | `sub_rumble_hum` loop | the floor; gated off in every dead stop | −19 |
| Rewind | the BOOM reversed (last 0.45–0.9 s) | B02.2 gag rewind and B03.10 Moon rewind: same sound (REWIND = "not what happens") | −10, LP 1.5 kHz |
| Tape-stop | the stem itself, varispeed 1 → 0 over 0.35 s | once only: "stopped" (B03.10), when the Moon stops | |
| Mix | `bed_db 13`, `duck_db 4`, attack 0.15, release 0.4; presence carve −4 dB 1.5–4.5 kHz in the stem | music ≈ 17 dB under speech, at full bed level in the holds | |

Grooves: **heart** = kick lub-dub on 1 + TICK quarters; **half** = kick 1, 2-a, 3-and + TICK 8ths + rim/snare on 3 (holds only); **full** = kick 1, 2-and, 3-and, snare 2 & 4, TICK 8ths, hand drums on 4-and; **tick** = TICK alone.

Grid anchors (video seconds): A1 0.00 · A2 16.55 · A3 31.37 · A4 38.18 · A5 43.85 · A6 51.40 · A7 64.19 · A8 74.22 (handed to S04: bar lines 74.22, 76.83, 79.44…).

## S01 · Hook (0–5.83)

| time / word | what's seen | emotion | current sound | wanted sound (category, length, character, level vs voice) | music action |
|---|---|---|---|---|---|
| 0.00 (frame 0, loop seam) | night orchard, the apple already falling in slow motion under its limb, Moon high | suspended, hushed | voice from 0.04, nothing under it | no SFX (the stem snapped before frame 0; a snap here would also click at the seam) | **downbeat at full bed level, no fade**: **heart** + drone. The same groove S05 hands over at 117.6 = 0.0 |
| 0.67 "this?" | apple keeps falling | challenge | voice | kick + hand drum on beat 1 (0.65), −12 | heart continues |
| 1.36–2.41 "If the apple falls," | gold dots down the apple's path (1.63), pull arrow (2.36) | tension | voice | – | TICK goes to 8ths from "apple"; kick on "falls" (1.96, beat 3) |
| 2.41–3.25 "(pause) does the" | crane starts (2.60) | breath held | 0.54 s gap, then voice | – | **DEAD STOP at 2.45** (drone gated too), "does the" dry |
| **3.26 "Moon"** | crane rising to the Moon | the hook lands | voice | **★BOOM** (−8, the hook: it sits on "Moon fall too?") | **DROP 1**: downbeat (re-anchor not needed: beat 5) + **full** for 2 beats ("Moon", "fall", "too?" 3.91) |
| 4.27–5.83 HOLD 1.5 "(the Moon)" | crane settles on the big Moon (arrives 4.62); hook apple lands off-frame ~5.0 | awe, the question sits | **1.6 s of true silence** (correct, keep) | no landing thud (off-frame), only the BOOM tail decaying | **music drops out at 4.57** (beat 7, as the crane lands): dead silence ~1.2 s once the tail is gone. Do NOT put a riser here |

## S02 · The apple (5.83–25.96)

| time / word | what's seen | emotion | current sound | wanted sound | music action |
|---|---|---|---|---|---|
| 5.87 "About 360 years ago," | tilt down off the Moon, telephoto travel to the farmhouse | storytelling begins | voice | – | soft re-entry on the A1 grid (beat 9 = 5.87): **heart** + drone, no BOOM |
| 7.79 "Newton" | Kneller portrait fades in over the roof, windows warm | recognition | voice | hand drum + kick accent on beat 12 (7.83), −12 | heart → **half** (still sparse: B02.1 is dense speech, no snare) |
| 8.4–11.2 "asked exactly that, on his family farm," | slow push on the house | warm | voice | – | half, presence carved; nothing on "farm" |
| 11.31–12.0 whip back on "watching" | 0.7 s whip pan to the tree | quick turn | voice | no whoosh: a 2-hit hand-drum pickup on the 8th before 11.74 and on 11.74, −14 | half continues |
| 12.08–12.73 "falling apple." | the apple snaps (12.08) and falls in real time, lands ≈12.73 (squash + bounce) | the famous moment | voice | **kick = the landing thud**, dry, single, ≈12.73 (snap is silent), −12 | groove stops after beat 19 (12.39): the landing kick is the last hit, alone |
| 13.12–14.67 "And… no," | camera swings to the gag; silhouette pops on "no" (13.75) | comic timing | long drawn words, 0.9 s inside "no," | – | **TICK alone** in quarters on the A1 grid (13.04, 13.70, 14.35, 15.00), like a clock waiting |
| **15.18 "hit"** | sticker apple drops onto the head: BONK strokes + camera shake | gag | voice | **bonk = `taiko_hand` slap, dry, 0.2 s**, −8, on the impact frame (15.20). No cartoon/game "boing" | TICK continues |
| 15.60 "head." | freeze; magenta strike-through 15.62–15.87; tips over 15.93 | "wrong" | voice | – | **the tick stops on the freeze** (skip 15.65): time freezes with the picture |
| 16.05–16.50 rewind | the apple flies back up to its stem, cyan dots | undo | voice starts 16.26 | **REWIND: reversed BOOM, 0.45 s**, peaking at 16.50, LP 1.5 kHz, −10 (it rises under "The Earth": keep the 1–4 kHz band clear) | silence under the rewind |
| 16.55 "Earth pulls the apple down." | gold pull arrow on "pulls" (16.89), tug on "down" (18.09) | plain fact | voice | – | **A2 = 16.55** downbeat on "Earth": **half** groove (no snare) |
| 19.02–20.70 "But how high does that pull reach?" | gold dotted line starts climbing, camera rises | curiosity | voice | – | strip to **heart** (19.16 bar): anticipation |
| 21.77 "The treetop?" | line reaches the treetop, bead pops (21.87) | step 1 | voice | hand-drum hit on the bead pop (21.77 downbeat), −12 | heart + TICK 8ths |
| 23.07 "The clouds?" | line through the clouds, bead pops (23.27) | step 2 | voice | hand-drum hit on beat 3 (23.07), −12 | + hand-drum 8ths, +2 dB riding up, ends at 23.70 |
| 23.70–24.38 | line races for the Moon | breath held | 0.6 s gap, "The" | – | **DEAD STOP at 23.72**, "The" dry |
| **24.38 "The Moon?"** | the line reaches the Moon; camera under the apple: apple + line + Moon | the big question | voice | **★BOOM** −6 | **DROP 2**: **full** groove (downbeat 24.38 on A2) |
| 24.9–25.96 HOLD 1.0 | push into the Moon until it overfills; bloom swells; crossfade into space | wonder, travel | silence | – | full groove carries the hold and the swap (no duck, so it rises to the bed level). Bar line 26.99 lands inside B03.1 |

## S03 · Falling and missing (25.96–78.5)

| time / word | what's seen | emotion | current sound | wanted sound | music action |
|---|---|---|---|---|---|
| 26.00–27.53 "But if the Moon is falling," | space: same Moon, pull back to the wide Earth + Moon | turn of thought | voice | – | full → **half** at 26.99 |
| 28.56–30.04 "why doesn't it ever hit us?" | the Moon lurches toward Earth on "hit" (29.37–29.62) | the puzzle | voice | kick on 29.60 = the lurch's end, −10 | strip to **TICK alone** from 28.30 (28.30, 28.95), kick 29.60 |
| 30.04–31.08 HOLD 1.0 | the Moon eases back up | the question sits | 1.0 s silence | – | **music drops out** (dead, drone gated) from 30.0 |
| 31.32 "cannon" | push to the summit begins | a plan | voice | – | **A3 = 31.37**: **heart** re-enters (kick + drone) |
| 32.07 "top" | the mountain rises out of the Earth | growth | voice | **drone swell**: `sub_rumble_hum` +6 dB over 1.2 s, LP 300 Hz (no separate rumble sample) | TICK count-in on 32.02, 32.67, 33.33 |
| 33.18 "mountain." | cannon rolls on, push settles on the summit | ready | voice | – | **DEAD STOP at 33.4** |
| **33.98 "Fire."** | flash, smoke, recoil, ball 1 leaves (t_f1 = 33.98) | the first shot | voice, short word | **★BOOM** −6 (A3 beat 4) | **DROP 3 is the BOOM only**: no groove after it (the smallest shot) |
| 34.42–36.22 HOLD 1.8 | camera pulls back; ball 1 arcs down, cyan dots, lands ≈34.95 | watch | 1.8 s silence | **kick = landing thud** ≈34.95, −12, single | BOOM tail, then silence; the first shot is lonely |
| 36.26–37.44 "It falls back to the ground." | landing mark pulses on "ground" (37.04) | plain | voice | – | TICK count-in on A4 (36.22, 36.88, 37.53) |
| 37.73 "Fire it" | summit | building | voice | – | dead from 37.6, "Fire it" dry |
| **38.18 "faster."** | bigger flash, more smoke, ball 2 leaves (t_f2 = 38.18) | step up | voice | **★BOOM** −6, identical | **A4 = 38.18**: **heart** + TICK 8ths start ON the BOOM (shot 2 = more beat) |
| 38.76–40.96 HOLD 2.2 | ball 2 flies a longer arc, lands ≈39.48 | watch, it goes farther | 2.2 s silence | **kick = landing**, on beat 3 (39.48): the landing is already on the grid | heart through the hold |
| 41.00–42.27 "It lands farther away." | marks 1 then 2 pulse on "farther" | progress | voice | hand-drum pair on the two pulses, −14 | heart; **DEAD STOP at 42.3** |
| 42.56–43.85 "Now fire it really" | camera back to the summit | anticipation peak | voice | – | dead 1.5 s (voice only) |
| **43.85 "fast."** | the biggest flash; ball 3 leaves; pull back to the whole Earth | release | voice | **★BOOM** −6, identical | **A5 = 43.85, DROP 4: first FULL groove** (snare 2 & 4) |
| 44.43–47.43 HOLD 3.0 | the ball flies on and on; the ground curves away; it passes the marks | flight, building | **3.0 s silence (longest gap)** | – | full, riding +2 dB; + hand-drum 8ths from bar 2 (46.46). This hold is where the music *carries* the story |
| 47.47–49.48 "The round Earth curves away beneath it." | dotted path, mint and gold arrows ride the ball | understanding | voice | – | full under voice (ducked), snare-edge 8ths crescendo from 48.8 into the stop |
| 49.72–51.40 | ball dives round the far side | breath held | 0.6 s gap, then "It falls all the way" | – | **DEAD STOP at 49.72** (A5 beat 9) |
| **51.40 "around."** | the dotted circle closes; the ball whips past the cannon | **payoff of S03** | voice | **★BOOM** −6 | **A6 = 51.40, DROP 5**: full + the open-hat wash on 4-and |
| 52.60 "That's the Moon." | the circle widens onto the Moon (51.8–52.6) | second reveal | voice | kick + hand-drum accent on beat 3 (52.70), −10 (not a 2nd BOOM 1.2 s after the last) | full |
| 53.50–59.45 "It's always falling toward us. But it's also racing sideways, about a kilometre every second." | gold pull arrow; mint arrow + Moon moving from "racing" (56.17); "1 km every second" lettering | explaining | dense voice | – | **half** (no snare; dense speech); + hand-drum 8ths from 56.6 (racing) |
| 59.74–60.13 "If it ever stopped," | arrows fade | what-if | voice | **tape-stop of the stem on "stopped"** (60.13, 0.35 s), matching the Moon's 0.3 s stop | the beat stops *with* the Moon |
| 60.5–62.31 "it would fall straight down and" | the Moon falls straight down along magenta dots (61.11→62.31, accelerating) | dread | voice | nothing: the Moon falls in silence | **dead** (drone gated too) |
| **62.31 "crash into Earth."** | magenta flash at the surface, camera shake | shock | voice ("into Earth" right after the hit) | **★BOOM** −6, identical (no glass shimmer, no extra debris) | no groove after it: tail only |
| 63.29–64.79 HOLD 1.5 | the Moon rewinds up (63.29–64.19), then moves again | "not what happens" | 1.5 s silence | **REWIND: reversed BOOM, 0.9 s** (63.29–64.19), −10, LP 1.5 kHz: the same sound as the B02.2 rewind | silence under the rewind |
| 64.19–65.55 "But it never stops." | the Moon moves again | relief | voice | – | **A7 = 64.19**: the beat restarts as the Moon restarts (**half**, "But" on beat 1 at 64.84) |
| 66.45–73.1 "So every moment, it moves forward, and falls a little. Forward, and down. Forward, and down." | step diagram: mint forward step, gold drop, three times | the mechanism | dense voice | **the steps are the beat**: hand-drum slap on each forward (67.86, 69.93, 71.79), kick on each drop ("little" 69.15, "down" 70.86, 72.75), −12. Sync them to the scene's step frames, not the grid | **breakdown: drone + step hits only** (the TICK would flam against the 0.93 s word rhythm) |
| 73.1–74.22 "That makes a" | the steps settle | breath held | 0.3 s gap + voice | – | **dead** from 73.1 |
| **74.22 "circle."** | the dotted orbit relights | reveal | voice | **★BOOM** −6 | **A8 = 74.22, DROP 6**: full |
| 74.65–76.15 HOLD 1.5 | steps get smaller and faster, blur into the smooth orbit | it clicks | 1.5 s silence | – | full at bed level (no duck): the groove *is* the blur; one open-hat wash on 4-and |
| 76.19–78.47 "It keeps falling, and it keeps missing." | pull back to the whole orbit; the Moon glides to the top | calm certainty | voice | – | gear down to **half** at 76.18 (A8 beat 3); "missing" ≈ beat 6 (78.13). Hand over to S04 on the A8 grid, still running (B04.1's "pulls back" hold is theirs) |

## Masking check (1–4 kHz)

- The voice fills 1–4 kHz in every word (formants plus strong /f/ and /s/ in "Fire", "faster", "fast", "sideways", "second"), and the takes are dense in B02.1, B03.9 and B03.11.
- **The three BOOMs land on their own command words.** The flash fires at "Fire."+0.05 (33.98, the word runs to 34.42), on the onset of "faster." (38.18–38.70) and on "fast." (43.85–44.40). A cannon crack would mask the payoff word. Keep the BOOM low-centred (the cannon layer LP 1.2 kHz) and carve −4 dB at 1.5–4.5 kHz. Better: ask whether the scene can fire each shot at the word's end (34.40 / 38.70 / 44.40) so the BOOM follows the command, as a real gun crew would.
- The crash BOOM (62.31) has "into Earth." (62.71–63.29) inside its tail. Duck its tail too, or shorten the composite's tail to 0.8 s.
- The reversed BOOM in B02.2 peaks at 16.50, on "Earth" (16.50–16.89): LP 1.5 kHz, −10.
- Snare and hand-drum slaps sit at 1–3 kHz. No snare under speech except in the full sections (47.47–49.48 "curves away beneath it" is the risk: carve, or put the snare-edge crescendo only after "it." at 49.48). Place hand-drum accents in word gaps.
- TICK: HP 4.5 kHz, under 60 ms, so it sits above the formants.

## Top 8 recommendations

1. **92 BPM, frame 0 = downbeat, anchors A1–A8.** The takes already sit on this grid ("this?", "falls", "Moon", "too?", "About"; "treetop", "clouds", "Moon?" from 16.55), so the drops need almost no nudging. The S04–S05 supervisor must land the last bar line exactly on 117.6 s (the seam) and hand frame 0 a running **heart** groove.
2. **Two signatures only: ★TICK and ★BOOM.** The BOOM is the cannon *and* the reveal hit (one pre-mixed file, peak-aligned, same gain every time). Retire the `shots.yaml` sound list (piano, strings, chimes, bell, shimmer, whooshes, stem snap, dust foley).
3. **Dead stops before the reveals:** 2.45→"Moon", 23.72→"Moon?", 33.4→"Fire", 37.6→"faster", 42.3→"fast", 49.72→"around", 73.1→"circle". Each one is followed by ★BOOM + downbeat + a fuller groove on the word.
4. **Escalate the cannon with the groove, not with louder booms.** Shot 1: BOOM, then silence and one landing kick. Shot 2: BOOM + heart (its landing lands on beat 3). Shot 3: BOOM + the first full groove, carrying the 3.0 s hold. Then the stop and the biggest drop on "around".
5. **Let the music drop out in the holds that are questions** (4.57–5.87 after "too?" and 30.0–31.37 after "hit us?") **and carry the holds that are motion** (24.9 push into the Moon, 44.43 the ball flies, 74.65 the steps blur).
6. **Make the sound act out the picture:** the tick stops on the gag's freeze (15.65); the tape-stop on "stopped" (60.13) as the Moon stops; the Moon falls in silence and crashes on the BOOM (62.31); the beat restarts as the Moon moves again (64.19); in B03.11 the steps themselves are the drum hits.
7. **One REWIND sound** (the reversed BOOM, LP 1.5 kHz, −10) for both rewinds: the gag at 16.05–16.50 and the Moon at 63.29–64.19. Every landing (apple 12.73, ball 1 34.95, ball 2 39.48) is the kit's kick, not foley.
8. **Protect the command words.** Either move the three muzzle flashes to the word ends (scene change: ask the user) or LP the cannon layer at 1.2 kHz with the 1.5–4.5 kHz carve. Mix at `bed_db 13 / duck_db 4` (music ≈17 dB under speech), then check on the audiogram that the gaps listed above are true −∞ silence where marked **dead**.
