# Spotting sheet: honest-map S01–S04 (0–61 s)

Source: qa/audio/S01–S04 audiograms (variant "mixed"), script.md, board/shots.yaml, make_sfx.py,
make_score.py. Times are read off the audiograms (±0.05 s); word times match shots.yaml.
Levels are relative to the voice peaks (voice lane ≈ −12 dBFS). "Music action" is for the bed
(make_score.py); the effect column is for the SFX cue list (make_sfx.py) or stingers.

## Verdict (current S01–S04)

1. Structure is right, palette is wrong: the four silences and the low impacts on 164 / fourteen / honest sit on the right words, but all 38 SFX are Kenney UI/RPG sounds (blips, plucks, book flips) and none of them is cinematic.
2. The bed is flat and too low: about −33 to −36 dBFS through S01–S03 (−38/−40 in B03.1), so 20–26 dB under the voice. The target is 16–17. It doesn't build to fourteen or to "this wrong". Only S04 rises a little, towards "unroll".
3. The biggest pictures have no sound: the coin climbing north (33.6–36.8), the scan sweep (50.2–52.9) and the tube unrolling get one tiny blip each, or nothing.
4. SFX sit on stressed syllables ("UN", "1", "small", "swells", "honest") and double up the impact words ("164" + confirmation, "honest" + glass). The 3-pluck run on "question" and the two scratches on "this wrong" are the stutters that were rejected.
5. Two masking problems: the riser from 41.7 to 43.2 sweeps 0.5→4 kHz across "on the equator, doesn't". The descending blips on "small" (5.0 s and 54.5 s) streak 8→2 kHz across the word. The silence before "what?" (0.2 s) is too short to feel. The 10 s low-pass on 33–43 s muffles the 4× payoff.

---

## B01.1 · "This September, the UN voted, 164 to 1, to stop making Africa look small." (0.00–5.49)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 0.00 · "This" | frame 0 continues the loop; brass studs fade in, headline strip, camera sliding | cold open, news urgency, "something happened" | music starts at −33, nothing else | **add** | **sub boom**, 1.2 s, deep and dry, no click on top, starts exactly on frame 0, −10 dB | pulse starts at full tempo on frame 0 (no fade-in); bed +3 dB vs now |
| 1.05→2.05 · "the UN voted" | studs light gold in a sweep L→R; the tally rolls 0→164 | the count builds | maximize_002 −17 on "UN" (UI blip on a stressed word) | **replace** | **riser**, 1.0 s, a tight string/noise swell that pans L→R with the sweep, no tonal content 1–4 kHz, peaks into 164, −16 dB | hold |
| 2.05 · "164" | last stud lights, counter lands with a gold flash, 2 % camera bump | first payoff: a real vote | imp low −4 + confirmation_001 −11 (stacked UI chime) | **keep impact, remove chime** | **impact**, 0.8 s, a cinematic thud with a sub tail (it IS the word), −6 dB | +2 dB accent for 1 s, then back |
| 3.22 · "1" | one stud lights red, "1" drops in | the lone dissent, a sour note | error_004 −15 (error blip) | **replace** | **glass/metal foley** used as a hit: dark, pitched-down metal strike, 0.5 s, low-mid only, −12 dB | none |
| 3.7→4.42 · "stop making Africa" | studs sink into the paper; camera pulls back; Africa fills orange | widen to the real subject | nothing (minimize_004 −16 on "small" at 5.0) | **add** | **reverse swell**, 0.7 s, 3.7→4.40, airy and low, cuts dry just before "Af-", −16 dB | low string swell under the pull-back |
| 5.1 · "small" | the inflated north tints red; Africa looks small | the injustice | minimize_004 −16 (falling blip that streaks across the word) | **remove** | none: let the word land dry | dip the bed −3 dB on "small" for 0.6 s (it feels small) |

## B01.2 · "On the Mercator map, Greenland looks about as big as Africa. Africa is fourteen times bigger." (5.74–12.62)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 5.80 · "On the" | strip slides up; cartouche "MERCATOR · 1569" stamps in | name the culprit | bookPlace1 −13 at 5.95 (book) | **replace** | **paper foley**: a heavy stamp on paper over wood, 0.3 s, on "On", clear of "Mer-", −16 dB | none |
| 6.7→7.5 · "map, Greenland" | camera tilts north to Greenland; Greenland fills cyan (7.61) | look up at the giant | nothing | **add** | **whoosh**, 0.8 s, soft, airy, rising in pitch S→N, ends before "Greenland", −18 dB | none |
| 8.1→9.2 · "looks about as big as" | Mercator-size outline slides down the Atlantic onto Africa | the false equality, set up | cloth2 −17 at 8.0 (inaudible) | **replace** | **whoosh**, 1.1 s, long and falling N→S, follows the outline, 300 Hz–1 kHz kept light, −14 dB | none |
| 9.30 · "Africa." | outline settles on Africa; both pulse once | "see? the same" | nothing; silence starts 9.95 | **keep** | none | **drop to dead silence on the end of "Africa."** (current 10.0–11.3, 1.3 s: right length, keep) |
| 11.29 · "fourteen" | outline snaps to Greenland's true size, becomes a cyan tile | **hook reveal** | imp low −2 | **replace (upgrade)** | **braam** + **sub boom**, 2.0 s tail, unfiltered (it IS the word), −6 dB | music re-enters on "fourteen" a gear up: new pulse layer, **+3 dB lift held to the end of B01.2** (now it spikes and falls back to −33) |
| 12.0→12.9 · "times bigger" | 13 more copies drop into Africa; count runs 1→14 | the proof piles up | handleCoins −14 at 11.9 | **replace** | **shimmer**, 1.0 s, one granular cascade for the whole drop (not 13 ticks), mostly >6 kHz, −20 dB | hold the lift |

## B01.3 · "So why is the world's most famous map this wrong?" (12.87–15.64)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 12.9→13.6 · "So why" | the 14 copies fly north and merge into the huge Mercator Greenland | the lie in motion | cloth3 −16 at 13.1 | **replace** | **whoosh**, 0.7 s, S→N and swelling (pitch up, "inflating"), −14 dB | none |
| 13.85→15.05 · "most famous map" | fast pull-back to the whole sheet | build to the question | nothing | **add** | **riser**, 1.2 s, low strings plus a sub swell, energy below 800 Hz, lands on "this", −16 dB | bed builds +2 dB with the riser |
| 15.05 · "this wrong?" | red ink rings scribble around Greenland, Antarctica, Russia, Canada; "this wrong?" lettered | the accusation | imp soft −5 + scratch_001 −12 + scratch_002 −13 (stutter) | **keep impact (raise), remove both scratches** | **impact**, 0.6 s, a mid-low slam on "this", −8 dB; no pen foley (four scratches = stutter) | after "wrong?" the pulse stops; bed −6 dB into S02 (gear change, no new hit) |

## B02.1 · "The Earth is a ball, and a ball won't lie flat. Press an orange peel flat, and it tears." (15.89–20.98)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 15.9→16.43 · "The Earth is a ball" | sheet curls into the globe; the globe spins once | the physical truth | bookFlip1 −14 at 16.1 + imp soft −6 on "ball" | **replace both with one event** | **paper foley + whoosh**: a big sheet curling, then a spin whoosh, 0.9 s, ending in a soft **sub boom** thump on "ball", −12 dB | new quieter section: sparse pulse, low strings (intimate), keep −16/−17 under the voice |
| 17.55 · "won't lie flat" | globe's northern skin bulges and springs back | the refusal | creak1 −16 on "won't" (RPG creak on a stressed word) | **remove** | none (0.3 s wobble; music carries it) | a short low-string swell under the wobble |
| 17.9→18.6 · (before "Press") | orange rolls in from the left, stops; peel cap lifts | new prop, hands-on | dropLeather −15 at 18.1 | **replace** | **realistic foley**: an orange rolling on a wooden desk, 0.7 s, ends before "Press", −18 dB | none |
| 19.52 · "flat" | glass press plate drops onto the cap; rims flash | the press | glass_002 −12 (UI glass) | **replace** | **glass/metal foley**: a heavy glass plate thunking onto wood, plus a sub, 0.4 s (it IS the word), −10 dB | duck the bed −3 dB from 19.5 into "tears" |
| 20.32 · "tears" | the cap rips into 8 petals; the plate lifts | **section payoff** | cloth4 −10 | **replace** | **realistic foley**: a wet peel/fibre rip, 0.35 s, plus a low impact underneath (it IS the word), −10 dB | low hit in the score on "tears", then a 0.5 s hold |

## B02.2 · "So every flat map stretches something. The question is: what?" (21.23–25.15)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 21.3 · "So every flat map" | crane to top-down over the peel | breath, reset | nothing | **keep** | none | pulse thins out |
| 22.55 · "stretches something" | petals dragged closed; the grid shears and heats rose (0.9 s) | strain, the cost | creak2 −14 (RPG creak) | **replace** | **riser** (tension stretch), 1.0 s, a low bowed-string/rope strain with rising pitch, below 1 kHz, −14 dB | **start the build**: pulse doubles, filter opens over 1.5 s |
| 23.6 · "The question is" | three candidates pop: size?, shape?, distance? | the choices | 3× pluck_001 −15, 0.16 s apart (stutter) | **replace** | **shimmer**, 0.5 s, one soft sparkle for all three, >5 kHz, −20 dB | keep building |
| 24.2→24.82 · "is: … " | hold on the candidates | suspense | silence 24.62–24.82 (0.2 s, too short to feel) | **lengthen** | none | **cut the music dead at the start of "is:" (~24.2)**, giving ~0.6 s with no bed; better still, make the script pause /0.4 |
| 24.82 · "what?" | all three pulse; the grid flashes rose | the question lands | imp soft −4, then music back at once (−24) until the cut at 25.35 | **replace** | **impact** with a long tail (braam-lite), 1.2 s, −8 dB | **no bed on "what?"**: only the impact tail; the music re-enters with the B03.1 section at 25.35 |

## B03.1 · "In 1569, Mercator drew a map for sailors: a straight line on it is a steady compass heading." (25.40–32.51)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 25.3→26.1 · "In 1569" | peel slides off; globe unwraps onto the desk as the Mercator sheet | back in time, the craftsman | nothing (music crossfade) | **add** | **paper foley**: a large sheet unrolling, plus a soft whoosh, 0.8 s, peaking before "fifteen", −18 dB | new section: lighter, moving pulse (adventure). **Raise +4 dB**: now −38/−40, 24+ dB under |
| 27.0 · "Mercator" | portrait card slides in, top left | meet the man | bookOpen −14 at 27.3 | **replace** | **whoosh**, 0.4 s, short and airy L→R, offset −0.25 (before "Mer-"), −18 dB | none |
| 29.0 · "for sailors" | brass ship sets down with a bob | the use | bookPlace2 −14 at 29.4 | **replace** | **glass/metal foley**: a brass token set on paper, light knock, 0.25 s, −16 dB | none |
| 30.2→32.3 · "a straight line … heading" | ship sails along the line, leaving a wake; compass rides beside it | the virtue: steady and simple | cloth1 −17 at 30.4 (inaudible) | **replace** | **whoosh** as a sea/air bed: water hiss under the sail, 2.0 s, L→R, low-passed at 3 kHz, −20 dB | **+2 dB lift** (the one warm moment before the price) |
| 32.45 · after "heading." | last wedge stamps; "one heading" | proof, settled | confirmation_002 −14 on "compass" (UI chime) | **replace** | **glass/metal foley**: a compass needle settling, one brass tick, 0.3 s, after the word, −18 dB | resolve the phrase on the downbeat |

## B03.2 · "The price: the land stretches more and more toward the poles, four times too big by sixty degrees north." (32.75–39.16)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 32.75 · "The price:" | ship and wedges fade; a gold coin sets down on the equator | turn: something's wrong | low-pass starts 33.0 (900 Hz) + handleCoins2 −15 at 33.2 | **keep low-pass, replace coins** | **coins**: one realistic gold coin set down on paper, single, 0.3 s, after "price:", −16 dB | low-pass glide 0.5 s on "price" (keep), but **only until "four"** (now it runs 10 s to "doesn't") |
| 33.6→36.8 · "the land stretches more and more toward the poles" | the coin slides north and swells continuously; trail of growing stamps; gauge 1.0×→2× | dread growing, continuous | **nothing for 3.2 s** | **add** | **riser**, 3.1 s, slow, sub plus low strings, pitch rising with the gauge, kept below 800 Hz, −16 dB rising to −12 at the end | bed stays filtered but pulse accelerates |
| 36.82 · "four times too big" | gauge hits red 4×; four equator coins pour into the big coin | **payoff** | handleCoins −12 at 37.0 | **replace** | **braam**, 1.5 s, low brass, unfiltered (it IS the word), −8 dB | **filter snaps fully open on "four"**, +2 dB for 1.5 s |
| 37.9 · "sixty degrees north" | the 60° N parallel draws, lettered | caption the fact | pluck_002 −14 on "sixty" | **remove** | none (the braam tail covers it) | hold |

## B03.3 · "Greenland swells. Africa, on the equator, doesn't." (39.41–42.42)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 39.5→40.35 · "Greenland swells" | true Greenland slides north from the equator and inflates onto Mercator's | the lie, physically | maximize_006 −13 on "Greenland" (UI blip on a stressed word) | **replace** | **whoosh**, 0.9 s, inflating (pitch and swell rising), ends on the landing between "swells" and "Africa", −14 dB | darker tension pulse, full band (no low-pass) |
| 40.58 · "Africa, on the equator" | Africa outline drops onto Africa | contrast | nothing | **keep** | none (spacing) | none |
| 42.35 · after "doesn't." | it fits; gold flash on the outline | the quiet counter-proof | metalClick −12 (RPG) + riser 41.7–43.2 sweeping 0.5→4 kHz across "equator, doesn't" (masks) | **replace both** | **glass/metal foley**: a heavy low latch locking, 0.3 s, after the word, −14 dB. Then a **reverse swell**, 0.8 s, 42.4→43.15, low-passed below 1 kHz, −14 dB, cutting dry into the silence | stop the riser crossing the voice; music sucks out with the reverse swell |

## B03.4 · "So, can a map keep sizes honest?" (42.67–45.90)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 43.2→45.3 · "can a map keep sizes" | sheet curls into the globe; five equal coins drop onto it | the big question | dead silence 2.1 s (handleCoins2 cue muted inside it) | **keep the silence; delete the muted cue** | none | **keep silence 43.2–45.3**: the right place and length |
| 45.26 · "honest?" | the equator draws as a gold ring; coins glint | **mid-video reveal** (the goal named) | imp low 0 dB + glass_001 −10 (UI glass on the stressed word) | **keep impact, replace glass** | **impact** (keep, sub boom). **Shimmer**, 1.5 s, slow attack 0.2 s, starts 45.45 after the consonant, follows the ring drawing, −16 dB | re-enter on "honest" + 2 dB (keep, the spectrogram shows it strong) |

## B04.1 · "Here's the simplest way. Wrap paper around the globe at the equator, project every point straight out sideways, and unroll it." (46.15–53.83)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 46.2→47.0 · "Here's the simplest way" | a paper sheet slides in on the desk and rises | the method begins: craft | bookFlip2 −14 at 46.4 | **replace** | **paper foley**: a big sheet sliding over wood, then lifting, 0.8 s, −18 dB | steady building pulse starts (machine-like) |
| 47.5→48.7 · "Wrap paper around the globe" | paper rolls around the globe (1.2 s); rims ignite at the equator | the build | cloth2 −14 on "Wrap" | **replace** | **whoosh**, 1.2 s, orbiting (pans L→R→L) with paper flutter, its tail igniting into a faint glint, −15 dB | +1 dB |
| 50.2→52.9 · "project every point straight out sideways" | scan ring sweeps S→N; 36 gold rays shoot out; land prints line by line (**hero**) | wonder, the machine works | maximize_008 −14 at 50.4: one 0.3 s blip for a 2.7 s hero shot | **replace** | **riser**, 2.7 s, a scanner sweep: filtered noise plus a tonal glide rising with the ring height, notched 1–4 kHz (air above 6 kHz, body below 800 Hz), −16 → −12 dB | **build**: +2 dB ramp, pulse doubles under the scan |
| 53.16→53.9 · "unroll it" | tube unrolls, tips onto the desk; camera cranes over | section payoff, the honest map exists | bookFlip3 −12 at 53.3 | **replace** | **whoosh**, 0.8 s, a big unroll L→R, ending in **paper foley**: the sheet landing flat on wood with a soft low thud at ~53.9, −12 dB | peak of the section on "unroll" (lift +2 dB), then release |

## B04.2 · "Now Greenland is small, and Africa is huge. But is this map honest, or lying... just differently?" (54.08–60.91)

| time (s) · word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 54.7→55.0 · "is small" | red Mercator Greenland outline collapses onto Lambert's small Greenland | the fix: the giant deflates | minimize_004 −14 at 54.5 (falling blip streaking 8→2 kHz over "Greenland is") | **replace** | **sub drop**, 0.6 s, deflating, below 200 Hz so it can sit under "small", −14 dB | none |
| 55.9→57.0 · "and Africa is huge" | Africa fills orange; a true-size Greenland tile slides inside it, tiny | **reveal**: the S01 test, now honest | drop_002 −15 at 56.1 | **replace** | **reverse swell** from 56.1 into a **sub boom** on "huge" (57.0), 1.0 s plus a 1.5 s tail, −10 dB | **+2 dB lift on "huge"** |
| 57.5 · "But is this map honest" | printed coins light: same area, but the northern ones are wide, flat ovals | the turn: doubt | glass_003 −15 on "honest" (stressed) | **remove** | none (0.5 s after the boom; spacing) | **turn**: drop the lift and close the filter on "But" (−3 dB, 0.5 s) |
| 59.3→59.8 · "or lying…" | true-shape Greenland appears over Lambert's; rose and violet arrows squeeze it | suspicion | silence 59.8–61.4 (error_006 muted inside it) | **keep the silence; delete the muted cue** | **reverse swell**, 0.5 s, 59.3→59.8, low, cutting dry at the silence start, −16 dB | **keep silence 59.8–61.4** (1.6 s, right); the next hit belongs to B05.1 |

---

## The 8 most important changes (ranked)

1. **Swap the whole palette.** Delete all 38 Kenney cues in S01–S04 and spot the cinematic set above, which has about 28 events. That also removes the two stutters (the 3 plucks on "question", the double scratch on "this wrong").
2. **Sound the three un-sounded hero motions:** the coin-climb riser (33.6→36.8) into a braam on "four", the scanner riser under "project every point…" (50.2→52.9), and the unroll whoosh plus sheet landing (53.2→53.9).
3. **Raise the bed 3–4 dB in S01–S03** (B03.1 by +4–6). It now sits 20–26 dB under the voice against the 16–17 dB target.
4. **Make the music build:** a full-tempo pulse on frame 0, +3 dB held after "fourteen", a riser into "this wrong", a gear-down for S02, a build from "stretches" to "what?", a warm lift on the sailing line, and a build through the scan to "unroll".
5. **Shorten the low-pass to "price"→"four" and snap it open with a braam on "four".** The 10 s muffled stretch flattens the 4× payoff and "Greenland swells".
6. **Fix masking:** replace the riser at 41.7–43.2 (it sweeps 0.5→4 kHz over "equator, doesn't") with a reverse swell below 1 kHz into the silence. Drop the falling UI blips on "small" (5.0 s and 54.5 s); use the sub drop.
7. **Clear stressed syllables and impact words:** nothing on "UN", "small", "swells", "honest" (B04.2), "sixty". Remove the confirmation chime on "164" and the glass on "honest" (B03.4), so the impact alone IS the word.
8. **Make the "what?" silence felt:** cut the bed at "is:" (~0.6 s instead of 0.2 s; ideally script /0.4). Leave only the impact tail on "what?" until the B03.1 section enters. Delete the cues muted inside silences (handleCoins2 at 44.2, error_006 at 60.3) so the cue list says what plays.

## Effects to source (S01–S04)

| category | count | where |
|---|---|---|
| whoosh | 9 | tilt up (6.7), outline slide (8.1), copies north (12.9), card in (27.0), sail bed (30.2), Greenland swells (39.5), wrap (47.5), unroll (53.2), curl/spin (15.9; shares an event with the paper curl) |
| riser | 5 | UN sweep (1.05), into "this" (13.85), stretch (22.55), coin climb (33.6), scanner (50.2) |
| impact | 5 | 164, "1" (dark metal hit), "this", "what?", "honest" (existing) |
| reverse swell | 4 | into Africa (3.7), into the S03 silence (42.4), into "huge" (56.1), into the S04 silence (59.3) |
| sub boom | 3 | frame 0, "ball" (thump), "huge" |
| braam | 2 | "fourteen", "four" |
| shimmer | 3 | 14 copies (12.0), candidates (23.6), gold equator (45.45) |
| sub drop | 1 | "small" (54.7) |
| paper foley | 4 | cartouche stamp, Mercator unwrap, sheet slide-in, sheet landing |
| glass/metal foley | 4 | glass plate on "flat", brass ship set-down, compass tick, latch on "doesn't" |
| coins | 1 | coin set down (33.2) |
| organic foley (other) | 2 | orange roll, peel tear |
