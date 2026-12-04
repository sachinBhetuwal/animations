# Decisions: plane-boarding

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script, voice)
- 2026-11-29: topic = plane boarding (idea bank, 9.1M demand), picked by the user over hole-through-Earth and continuing moon-leaving. Why: user's choice.
- 2026-11-29: angle 1 "the race" (two planes, back-to-front vs random, then why, then the Steffen order, bin-space sting). Why: user's pick; follows strategy §0 exactly; race is the sendable picture.
- 2026-11-29: REJECTED angle 2 (boarding-pass POV). Why: race comes later; guess is a yes/no.
- 2026-11-29: REJECTED angle 3 (chaos wins, ~50 s). Why: first line gives the answer before the guess.

- 2026-11-29: script draft 1 REJECTED by the user: "not followable" (fragments, staged pauses, six numbers). Draft 2 rewritten per reference/narration-reference.md (continuous story, rule early, numbers only "two minutes" and "twice"). Why: user feedback after studying big Shorts.
- 2026-11-29: user wants a quick voice suited to Shorts instead of the calm narrator. Four energetic Gemini voices auditioned on the whole draft 2 (sound/audition/). Why: user's request; see memory voice-energy-preference.
- 2026-11-29: voice = Gemini Puck (upbeat), fast Shorts-creator direction (sound/voice_audition.py STYLE), ~240 wpm take. Why: user picked it over Fenrir, Sadachbia, Zephyr.
- 2026-11-29: Gate B approved: draft 3 + Puck take (sound/voice_take/, from sound/audition/Puck). The final voice file ends at exactly 1:10.0 (last word at 1:08.8, then silence). Why: user asked to keep only up to 1:10.

## Design (shot plan, look-dev, motion preview)
- 2026-11-29: shot timing follows the approved Puck take, cut per beat by sound/voice_cut.py (board/beat_timings.json, word times). Script pauses are reported, NOT inserted (OPEN_PAUSES = False). Why: the take was approved as heard; inserting the /0.5 after "bags." would change it.
- 2026-11-29: REJECTED our own procedural people. User: "people don't look good, if you cant' make good ones, downnload good ones for free". Now Quaternius CC0 rigged characters (poly.pizza, assets/CREDITS.md), posed per frame by glb.py; shirt = zone colour. Why: user's request.
- 2026-11-29: user: "everything looks too packed man" (on the first race still: two cabins, 70+ people, bags on every shelf, enclosed hangar). Response: cabins further apart (x = +/-3.6), outdoor apron instead of a closed hangar, quieter backdrop, one cabin per shot outside the race and the result. Why: user's feedback.
- 2026-11-29: world = cabin mock-ups (the 2012 test's 12 rows x 6, one aisle) on an apron at sunset, boarded through glass jet bridges; frame 0 and the loop end inside the BTF cabin with its crown on. The crown lifts off in B01.2 (bins come with it); the mock-ups then show open bins with gold-lit shelves. Why: the race needs the cabins open from above; frame 0 needs a real cabin.
- 2026-11-29: lettering = airport wayfinding: gate signs on posts with lit race clocks (BACK TO FRONT / RANDOM / WINDOWS FIRST), a BOARDING TIME results board in B05.3 (three times in one glance), row numbers on bins, a PRIORITY sign. Clocks show the test's real times (6:54, 4:44, 3:36), each cabin's sim progress mapped onto its own measured time. Why: no floating text (user rule); the sim ranks the same but its gaps differ from the test.
- 2026-11-29: colour = information: shirt = zone (pink rows 10-12, violet 7-9, cyan 4-6, green 1-3), gold = a bag going up (bin shelf lights), red = standing still (aisle path lights). Caption keywords: random, faster, wait, together, twice, order.
- 2026-11-29: Gate C step 1: stills approved by the user ("Approve stills") with the open review points listed in accepted.md. Why: user's call after two review rounds.

## Build (scenes)

## Finish (sound, QA, delivery)
- 2026-11-29: The video switches from lit 3D to 2D ("Yes, go 2D", after the 3D hook preview failed review on an invisible "random order" shuffle). Gate C goes back to step 1: a 2D look, stills and shot plan. Kept: the voice cut, the beat timings, the race sim (race.py), colour meanings (shirt = zone, gold = stow, red = wait, sign yellow), the lettering system (gate signs, row numbers) and the centre-gap queues the user picked. Superseded: the 3D stills, board/motion.py and the CC0 people models. Rules that still hold: camera variety (not one top-down view all video), no diagram-like geometry, no floating text. Why: boarding is a flat problem (who stands where, who blocks whom); 3D kept hiding it, and taste.md shows polish did not move the views.
- 2026-11-29: Light soundtrack test mix (sound/light_mix.py -> build/remotion/final.mp4): procedural beat from frame 0 changing with each story part (104 BPM, CC0 kit copied from braess-paradox), accents only on random's clock stop, the bag into the bin, the red wait lights and "twice"; bed 15 dB under the voice, accents +6 dB over the bed; -14.1 LUFS / -1.0 dBTP. Not yet heard or approved by the user. Why: user, "build the light version" (no ambient sound effects).
- 2026-11-29: Light soundtrack mix approved, no changes; user: "Sounds good" (build/remotion/final.mp4). Next: QA and delivery (Gate E).
- 2026-11-29: Delivered the approved cut as-is (build/remotion/final.mp4, mix approved). User stopped the review-fix re-render: "don't redo shit, if it's ready, put it in right place, generate cover". Review e1 FAIL points (static hook 1-5 s, static ending, framing near captions/rail, no gold on "together") are NOT in the delivered video; the fixes stay in remotion-test/src for a later re-render. Cover: board/poster.png (YOU BOARD / WRONG split-flap board over the aisle), not yet approved by the user. Copied deliver/ to ~/Videos/plane-boarding/.
- 2026-11-29: Cover approved; user: "Cover is good" (board/poster.png -> deliver/cover.png).
