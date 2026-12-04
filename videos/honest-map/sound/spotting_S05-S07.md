# Spotting sheet: S05–S07 (61.0–117.8 s), honest-map

Source: qa\audio\S05/S06/S07/S01 audiograms, frames grabbed from build\draft\mixed.mp4, real word
timings from `kit.mix.timeline` (draft), make_sfx.py, make_score.py (variant "mixed"),
board\shots.yaml. All times are video seconds. The audiograms show voice peaks at about -12 to -14 dBFS.

**Levels** are given in dB under the voice peak (≈ -13 dBFS). In those terms the current Kenney
cues peak 18–24 dB under the voice, and the music sits about 23 dB under the voice peaks, which
measures about 16 dB under in loudness.

## Overall verdict

1. The energy curve is flat through S05: the orange lane sits at about -37 dBFS from 61 to 87 s, with one bump on 'same area'. Nothing builds to "match exactly". It gets a UI chime, and a dead silence then cuts the chime off.
2. S06 is sober enough (low-pass on 'price?', -3 dB on "No flat map"). Its two turns, 'price?' and the 14-Greenland payoff, have no hit, and the section ends on two plucks on stressed words.
3. The S07 arc is correct (-40 → -30 → -20 dBFS), but the cut to Lento is a hard cut on the word 'Equal'. The noise riser hashes 2–8 kHz under "asked the world to pick the one that's". On 'honest' the music comes within about 8 dB of the voice, and a chime sits on the same syllable.
4. All 43 SFX cues are Kenney UI/RPG sounds: book flips, plucks, maximize/minimize, confirmation chimes, knives and coins. About 30 of them sit on a stressed word. There are three stutter runs: footsteps 0.33 s apart, book flips 0.48 s apart, and knife slices 0.45 s apart. Every one of these cues must go.
5. The loop seam plays as a finale. The music fades 9 dB over the last 0.9 s, goes dead for 0.35 s, then S01 restarts hard on a different track (Volatile Reaction).

Big visual moments with no sound at all:
- the side-view swing (69.6–70.7)
- the arc straightening into a bar (77.0)
- the tube unrolling onto the desk (87.7)
- the 14 Greenlands locking beside Africa (90.0)
- the can unrolling into the map (104.0–104.9)
- the morph to Mercator at the seam

**Possible tonal clash (check).** A thin sustained line at about 1.2 kHz runs from 87.3 to 99 s. It disappears only under the 900 Hz low-pass, which suggests it is in the Interloper excerpt. It sits right in the voice's presence band. Notch it, or pick another excerpt.

---

## S05 · Why it works (the proof, builds to "match exactly")

### B05.1 (61.37–67.83) "Follow Greenland… about three times wider."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 60.97–61.37 (pause after "…differently?") | Lambert sheet starts to re-roll | question hangs | dead silence 0.40 s | keep | none | silence, then the impact_andante section enters at 61.37 |
| 61.30 "Follow" | sheet rolls back into the tube, globe returns, cyan pin drops on Greenland | restart: a new investigation | bookFlip1 -15 | replace | **paper foley**: stiff sheet rolling into a tube, 0.9 s, dry, low-mid, -24 | low pulse at base level, sparse |
| 63.54 "narrow" | 70° ring and equator ring light, radius lines draw | observation | pluck_001 -15 on the stressed word | remove | none (crowding); let the music carry it | – |
| 64.95 → 65.9 "stretches it" | 70° ring grows out to the tube; Greenland's patch widens east–west | first push | maximize_004 -13 on "stretches" | replace | **whoosh** (stretch): rising, airy, 0.8 s, band-limited to 150–800 Hz so it stays out of the voice; starts 64.95, peaks 65.25 before the stressed syllable, -26 | – |
| 67.85 after "wider." | three short rose bars lock end to end under the long one; "3× wider" | first fact lands | confirmation_003 -14 on "wider" | replace | **impact** (soft, low thump), 0.4 s tail, in the gap after "wider.", -18 | small accent in the pulse |

### B05.2 (68.12–70.68) "That should make it bigger. But look from the side."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 68.2 → 68.72 "should make it bigger" | rose ghost of Greenland blooms to 3× area | false expectation | maximize_002 -14 at 68.52 | replace | **reverse swell** (inflating), 0.55 s, ends at the onset of "bigger", warm, -20 | music leans up slightly (+1 dB) |
| 69.24–69.70 the 0.3 s pause + "But look" | ghost deflates; the swing begins | "wait, no." | silence runs 69.57–70.95 (1.4 s, over the whole line and swing); cloth3 at 69.32 | move the silence | silence 69.24 → 69.70 (from the end of "bigger" through the pause and "But"; voice continues) | dead silence starts on the end of "bigger" |
| 69.70 → 70.60 "from the side" | ONE camera swing to exactly side-on; the globe becomes a circle, the tube two lines | the turn of S05 | nothing (inside the silence) | add | **whoosh** (slow camera move), 0.9 s, deep and wide, little above 1 kHz, -22 | still out |
| 70.70 after "side." | camera lands side-on; outline glows fade in | reveal of the new view | impact soft at 70.97 on "Up" | replace and move | **sub boom** (soft), 1.0 s tail, at 70.70, before "Up", -16 | the impact_andante 68 s section re-enters at 70.70 under the boom, +1 dB over B05.1 |

### B05.3 (70.97–75.35) "Up here, the surface tilts. A long walk north climbs only a little height."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 71.6 → 72.4 "the surface tilts" | the level slides up the limb and lies almost flat; the bubble rolls | curiosity | creak3 -15 at 71.91 | replace | **glass/metal foley**: small brass-and-glass level sliding, with a bubble slosh, 0.8 s, low-mid, -26 | tension begins: pulse density up |
| 73.0 → 74.1 "A long walk north" | brass walker pin walks the limb leaving gold dots; the gauge barely moves | effort vs result | footstep01/02/03 -17, 0.33 s apart (a stutter, on "walk north") | remove | none as SFX. Put a **tick/heartbeat** in the music: a low pulse that speeds up slightly, under the voice | +1 dB ramp across B05.3 |
| 74.8 "little" | violet height bar lights; "a little height" | the clue | tick_002 -13 on "little" | remove | none (the next cue is 0.6 s later) | – |

### B05.4 (75.64–80.69) "The projection keeps only the height, so Greenland gets about three times flatter." (hero moment, F13)

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 75.40 → 75.70 before "The projection" | gold rays shoot sideways from the walker dots to the tube line | mechanism | drop_003 -15 on "projection" | replace | **whoosh** (short, airy, left→right), 0.4 s, pre-lap ending before "The", -24 | – |
| 76.58 "keeps" | – | – | maximize_003 -15 | remove | – | – |
| 77.72 after "height," | the gold arc peels off and straightens into a vertical bar beside the violet bar | comparison set up | nothing | add | **glass/metal foley**: a thin metal "ting" as the bar locks, 0.6 s ring, -24, in the gap 77.71–77.91 | hold |
| 79.3 → 80.69 "about three times flatter" | three violet copies stack beside the gold bar and match it; "3× flatter" | the aha (counted) | minimize_002 -13 on "flatter" | replace | **reverse swell**, 1.3 s, tonal and dark, peaking at the end of "flatter." -20, then **impact** (low, firm) at 80.72 in the gap before "Three", -14 | +2 dB from 79.3; accent on the impact |

### B05.5 (80.98–87.34) "Three times wider, three times flatter: same area. And at every latitude, the two match exactly."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 81.2 → 81.6 "Three times wider" | in TOP the 3×3 tile square stretches 3× wide; gaps open | recap, step 1 | maximize_004 -15 on "wider" | replace | **whoosh** (stereo widen), 0.5 s, pre-lap from 81.2, low-passed, -26 | – |
| 81.6 → 83.11 "three times flatter:" | tiles squash 3× flat into a 9×1 strip | recap, step 2, tension | riser 1s5 at 81.94 -7 (broadband hash 2–8 kHz under "three times flatter") + minimize_004 -15 | replace | **riser** (tonal, low-passed under 1 kHz, sub-weighted), 1.5 s, ending dead at 83.11, -20. Not noise. | the music rises with it |
| 83.11–83.42 the pause before "same" | the tiles settle | breath before the reveal | no silence (music and riser continue) | add | **dead silence** 83.11 → 83.42 | dead silence |
| 83.44 "same area" | strip and square outline flash gold; "same area · 9 = 9" | reveal 1 (medium) | impact low -2 + confirmation_001 -12, both on "same"; +3 dB lift brings the music to about -22 dBFS | replace | **impact + short braam** (warm, not menacing), 1.5 s, IS the word "same", -12; then **shimmer** tail at 84.27 after "area.", 0.8 s, -26 | re-enter on the hit at +2 dB (not +3); keep the music 12 dB or more under the voice |
| 84.3 → 85.3 "And at every latitude" | camera pulls out to 3/4; five coins push out onto the tube | widening to the general case | handleCoins2 -15 on "latitude" | replace | **whoosh** (big slow camera pull-out), 1.1 s, starts under "And at", deep, -22 | **swell starts here**: +2 → +4 dB over 84.3–86.2, pulse densifies |
| 86.25 "match exactly" | all patches flash gold; ×1.00 on every coin | **S05 payoff (largest hit of S05)** | confirmation_004 -13 on "exactly"; then a dead silence 87.39–87.65 cuts its tail | replace | **sub boom + braam** (resolving, major-ish), 2 s tail, IS the word "match", -10; **shimmer** tail under "exactly", -26 | peak of S05 on "match". Let the tail ring through 87.3–87.7; no dead silence. Cross to the S06 cue under the tail (0.3 s crossfade at about 87.5) |

## S06 · The price (sober)

### B06.1 (87.67–93.20) "So every country keeps its true size. The price? Shapes are squashed flat near the poles."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 87.6 → 88.4 "So every" | the tube unrolls onto the desk (big visual, silent now) | consequence | dead silence 87.39–87.65, then nothing | add | **paper foley**: large sheet unrolling and settling on wood, 0.8 s, -24, under the "match" tail | Interloper enters under the tail, -2 dB (calmer than S05) |
| 88.18 "country" | a light ripple runs out from the equator, each country flashing | everything is true | maximize_009 -16 on "country" | remove | none as SFX (0.6 s after the unroll); a high string or air shimmer in the music if the cue has one | – |
| 89.0 → 89.9 "keeps its true size" | 14 true-size Greenlands stream down the Atlantic into a block beside Africa | callback to the hook's "fourteen" | handleCoins -14 at 89.03 | replace | **whoosh** stream (soft, granular swish), 0.9 s, -24; landing **impact** at 90.22 after "size.": the SAME impact as S01's "fourteen" (callback), -16 | small accent, then thin out |
| 90.48 → 91.03 "The price?" | Lambert map holds | the turn: there's a cost | low-pass to 900 Hz from 90.78 | keep, and add | **sub drop** at 91.03, right after "price?", 1.2 s, -16 | keep the 900 Hz low-pass (the S03 "something's wrong" rhyme); music thins to a drone |
| 91.55 → 91.9 "Shapes are squashed" | camera pans north; violet arrows press the true shapes of Greenland and Scandinavia flat | the cost made visible | minimize_007 -12 on "squashed" | replace | **impact** (press thud with a short downward whoosh pre-lap from 91.55), landing at about 91.85 with the visual, IS the word "squashed", dull, under 500 Hz, -18 | low-pass releases at 92.4–93.0 as now |

### B06.2 (93.48–96.16) "No flat map can keep both sizes and shapes."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 93.4 → 93.9 "No flat map" | Mercator sheet slides in above Lambert; camera pulls back | the law | bookFlip3 -14 | replace | **paper foley**: heavy sheet sliding across wood, 0.5 s, -24 | -3 dB, as now (good) |
| 95.08 "sizes" / 95.59 "shapes" | lettered verdicts: "swollen sizes" / "true sizes", "true shapes" / "squashed shapes" | the scorecard | pluck_001 -13, pluck_002 -13, both on stressed words | remove | none on the words | – |
| 96.17 after "shapes." | scorecard complete; the sheets start to leave | verdict, then the turn to history | nothing | add | **sub drop** (low tension hit), 1 s, -16, ringing into S07 | the music drops to its lowest point here; the resolution build starts from 96.5 |

## S07 · Back to the news (resolution: Archimedes → Lambert → Equal Earth → "honest about size")

### B07.1 (96.50–106.05) "The trick goes back to Archimedes… Lambert made it a map in 1772."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 96.6 → 97.55 "The trick goes back to" | Mercator slides off; Lambert rolls into the tube; crane to 3/4 | into history, wonder | bookFlip1 -15 | replace | **reverse swell** (museum air, soft), 0.9 s, ending before "Archimedes", -22 | start a slow continuous rise from -3 dB here (no plateau until "Equal") |
| 98.52 after "Archimedes:" | the tube turns to a brass can, the globe an ivory ball; Fetti card | the ancient proof | metalPot1 -12 on "Archimedes" | replace | **glass/metal foley**: struck brass bowl, low hum, 2 s tail, -20, in the gap 98.50–98.70 | – |
| 100.12 → 100.55 "have the same surface" | the glass slicing plane descends and stops; one band on the ball and one on the can light gold together | the theorem | knifeSlice -12 at 100.37 | replace | **glass/metal foley**: glass sheet gliding down, soft, 0.45 s, pre-lap in the gap after "it", -24 | – |
| 101.75 → 102.6 "slice for slice" | the plane runs down fast; 8 bands stripe ball and can at once | the theorem everywhere | knifeSlice2 -13 + knifeSlice -14 (stutter, on "slice") | replace | ONE downward **whoosh** with a **shimmer** edge, 0.85 s, -22 (no per-slice ticks) | +1 dB |
| 103.21 "Lambert" | Lambert card replaces Fetti's | name drop | bookOpen -14 on "Lambert" | remove | none | – |
| 104.0 → 104.9 "map in 1772" | the striped can unrolls onto the desk as the Lambert map (big visual) | history becomes the map | bookFlip3 -12 on "map" | replace | **paper foley**: large sheet unrolling and laying flat, 0.9 s, after "map", -22 | the build continues |
| 106.08–106.36 after "1772." | striped Lambert lies flat | breath before the answer | no silence; the section cut happens at 106.35 on the word | add | **dead silence** 106.08 → 106.36 (the cut to Lento hides in it) | dead silence |

### B07.2 (106.34–111.56) "Equal Earth, the map the UN named, is a curvier cousin: same deal, every size true."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 106.38 "Equal Earth" | edges bend into Equal Earth; "EQUAL EARTH · 2018" stamps in | the answer arrives | impact soft -4 + cloth1 -15 at 106.48 (a hard cut on the word) | replace | **impact + braam** (warm, opening), 1.5 s, IS the word "Equal", -12 (covers the bend; no separate flex sound) | the Lento section enters on the hit; its swell at 124 s follows; +2 dB lift as now |
| 107.35 before "UN" | the headline strip flicks in for 0.6 s | callback to the news | bookPlace1 -15 on "UN" | replace | **whoosh** (short, bright but thin), 0.3 s, pre-lap ending before "UN", -26 | – |
| 110.42 after "deal," | stripes flash gold one by one from the equator out | same deal | confirmation_001 -13 on "same" | replace | **shimmer** sweep (rising), 0.8 s, -24, in the gap 110.42–110.62 | – |
| 110.8 "size" | a true-size Greenland travels to Africa; 14 ghosts flicker | every size true | handleCoins2 -15 on "size" | remove | none (0.4 s after the shimmer) | steady at about -30 dBFS |

### B07.3 (111.85–117.50) "Every map picks its lie. The UN just asked the world to pick the one that's honest about size."

| time / word | what you see | emotion / function | current sound | verdict | cinematic effect wanted | music action |
|---|---|---|---|---|---|---|
| 111.9 → 113.2 "Every map picks its lie" | the sheet flips Mercator → Lambert → Equal Earth with labels | every map lies (the title) | bookFlip1/2/3 -13, 0.48 s apart (a stutter) | replace | ONE **paper foley** riffle, 1.2 s continuous, low-passed, -24 | – |
| 113.30–113.59 after "lie." | – | breath before the news | dead silence | keep | – | dead silence |
| 113.59 "The UN" | the headline strip slides back into TOP | the news returns | impact soft -5 + bookPlace2 -14 (two sounds on "UN") | keep the impact; remove bookPlace2 | **impact** (soft, news-desk thump) -16 | Lento re-enters on the impact |
| 114.9 → 116.05 "just asked the world to pick the one" | camera eases in; Equal Earth holds | the build to the thesis | riser 1s5 at 114.79 -8 (broadband hash 2–8 kHz under the words) | replace | **riser** (tonal, low-passed under 1 kHz, sub-weighted), 1.15 s, -20 | music builds with it (pulse densifies) |
| 116.05–116.30 "that's" | – | the held breath | none | add | music-only **dead silence** 116.05 → 116.30 (voice continues on "that's") | dead silence |
| 116.31 "honest about size" | the gold frame flashes; Africa and Greenland glow | **the thesis: top hit of the video** | impact low -3 + confirmation_001 -11 on "honest"; +3 dB lift brings the music within about 8 dB of the voice | replace | **sub boom + braam** (warm, resolving), IS the word "honest", 2 s tail, -10; **shimmer** tail from 116.9 under "size", -26 | re-enter on the hit, +2 dB but 12 dB or more under the voice during "honest about"; the music resolves (cadence) on "size." 116.91 |
| 117.50 → 117.83 after "size." | the sheet morphs about 60 % toward Mercator and lands on frame 0's framing | the loop (see below) | music -9 dB fade over 0.5 s, then dead silence 117.48–117.83 | replace | **reverse swell**, 0.35 s, rising into the seam, -22 (see the loop seam note) | no fade, no silence: sustain the resolving chord into the swell |

---

## The 8 most important changes (ranked)

1. **Fix the loop seam.** Delete the -9 dB fade (END-0.9 → END-0.4) and the 0.35 s dead silence. Sustain the "size." resolution, run a 0.35 s reverse swell into the seam, and put a sub-only boom at 0.00 in S01. Details in the loop seam note below.
2. **Make "honest about size" the top hit.**
   - Replace the noise riser (2–8 kHz hash under 114.8–116.3) with a tonal riser low-passed under 1 kHz.
   - Add a 0.25 s music suck-out on "that's".
   - Put a sub boom and braam on "honest".
   - Remove the confirmation chime.
   - Cap the lift so the music stays 12 dB or more under the voice (now about 8).
3. **Make S05 build to "match exactly".**
   - Automate a rise through B05.3 → B05.4 → B05.5 (+1 / +2 / +4 dB).
   - Start the swell on "every latitude" with a pull-out whoosh.
   - Put the biggest S05 hit (sub boom + braam) on "match".
   - Replace the 87.39–87.65 dead silence, which cuts the payoff's tail, with a crossfade under the ringing tail.
4. **Rebuild the reveal on "same area".**
   - Make the riser tonal, keep it off the 1–4 kHz band, and end it dead at 83.11.
   - Add a 0.3 s dead silence before "same".
   - Use impact + short braam (one sound, not impact + chime).
   - Cut the lift to +2 so this hit stays below the one on "match".
5. **Re-place the "look from the side" silence.** Today it is 1.4 s and covers the whole swing. Make it 69.24–69.70, then a whoosh on the swing and a sub boom on the landing at 70.70 instead of on "Up". Add a reverse swell into "bigger".
6. **Add a dead silence before "Equal" (106.08–106.36)** so the cut to Lento is hidden instead of a hard cut on the word. Use one impact + braam on "Equal" and drop cloth1.
7. **Remove every stutter and stressed-word blip.**
   - footsteps ×3 → none (a tension pulse in the music instead)
   - book flips ×3 → one paper riffle
   - knife slices ×2 → one downward whoosh
   - plus all plucks, ticks, maximize/minimize, confirmation, coin and book cues
   - In total, 43 Kenney cues become about 33 cinematic events, none closer than about 1 s.
8. **Give S06 its turns.**
   - a callback impact (S01's "fourteen" sound) when the 14 Greenlands lock (90.22)
   - a sub drop after "price?" (91.03)
   - a press thud on "squashed"
   - a sub drop on the verdict at 96.17
   - paper foley for the unroll and the slide-in
   - Then start the resolution build at 96.5 instead of holding -3 dB to Archimedes.

## Loop seam

S07 ends on "size." at 117.50; S01 starts "This" at 0.04. Across the seam there is a 0.37 s voice
gap. The picture morphs toward Mercator and lands on frame 0's framing.

What happens now:
- The music ramps from +3 to -6 dB over 117.0–117.4 (a fade-out).
- It is dead for the last 0.35 s.
- S01 then starts Volatile Reaction at full bed level (about -36 dBFS) with no hit, and the first impact only arrives on "164" (2.03 s).

So the listener hears an ending, a gap, and a different track. That is a finale, not a loop.

What it should do:
- **No fade.** Lento resolves on "size." (116.91) and sustains at bed level, about -36 dBFS, the same level S01 opens at.
- **Swell into the seam.** A 0.35 s reverse swell, in the key and timbre of Volatile Reaction's opening, rises from 117.48 to the last frame.
- **Downbeat at 0.00.** S01 opens on a sub-only boom (under 100 Hz, so it cannot mask "This"), -18. On a loop the swell lands on it; on the first play it reads as a cold-open hit.
- **Better: end on the opening track.** Bring the last few seconds (from "The UN", 113.59) back to Volatile Reaction material, so the bed at 117.8 s is musically the bed at 0 s and the seam becomes an ordinary bar line.
- **Keep the seam clean.** No SFX within 0.3 s of the seam other than the swell and the boom.
