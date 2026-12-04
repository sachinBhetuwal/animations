# Decisions: phantom-jam

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script, voice)

- 2026-11-30: Topic phantom jam picked by the user from the 2026-11-30 find-video-idea sweep (28.6M Short, 44.6M long form). Why: commute topic for the Braess audience; reuses braess cars.
- 2026-11-30: User constraint: "we can't just do what others have done." Competition studied first (research/competition.md). The crash-ahead opening, the 22-car ring as "no cause" proof, the over-braking chain, "the jam travels backwards / the cause is long gone", and "keep a gap / self-driving cars" endings are all taken by the 28M, 14M, 4.3M, 4.2M Shorts and CGP Grey. Why: angles must differ in opening, picture or question.
- 2026-11-30: Brief offers A "Five more cars" (tipping point, 2013 ring: 25 smooth / 30 stop-and-go, ending on on-ramp lights), B "Even robots jam" (adaptive cruise amplifies 6 to 25 mph), C "Whodunit" (rewind to the culprit). Claude recommends A; user to pick at Gate A.
- 2026-11-30: Gate A approved: angle A "Five more cars" (2013 ring, 25 smooth / 30 stop-and-go, tipping point, on-ramp light). Why: the only angle whose question, picture and ending are absent from the top videos; 9/9 on the Braess recipe.
- 2026-11-30: Ending = a question, not a statement: "So who caused the jam: the driver who braked, or the five who joined?" Replaces the send line "A road doesn't fill up slowly. It tips." (that can still sit just before it). Why: Braess lacked a send/argue hook (0.33 shares per 1,000); this invites comments and loops to frame 0.
- 2026-11-30: REJECTED angle B "Even robots jam". Why: weaker belief, fact risk (no comparison with humans), weak undo. Kept as a sequel candidate in the same town.
- 2026-11-30: REJECTED angle C "Whodunit". Why: its payoff ("the cause is long gone, km up the road") is the 14M Short's and CGP Grey's.

- 2026-11-30: Script draft 1 written in this session (user: "start the script here"). You are one of the five extra cars; numbers held: 25 and five more; "about two metres / half a car" as the comparison; ending question as approved. Draft-voice read-through 147.6 s (edge); expect ~125 s with Puck at standard pace.
- 2026-11-30: B06.1 rewritten: dropped "It wasn't the drivers. It was five more cars." Why: user spotted it answered the closing question before it was asked. Now: drivers did drive safely; someone always taps the brakes; with 25 nobody noticed, with 30 the whole circle did. Both sides of the ending stay open (spark vs fuel).
- 2026-11-30: Gate B approved. Final voice = Gemini Puck whole-script take as read (sound/audition/Puck/take.wav, 144.2 s, ~189 wpm, take_check 456/456). REJECTED the 1.1x copy (131 s, ~210 wpm). Why: user's pick by ear; this video's slower natural read is preferred over the moon-leaving standard pace.

## Design (shot plan, look-dev, motion preview)

- 2026-11-30: Shot plan draft 1 written (board/shots.yaml, 18 beats, user: "start storyboard here", AFK). Beat times from the Puck take via sound/voice_cut.py (copied from moon-leaving) -> board/beat_timings.json. Lexicon gained "30": thirty so the take check matches.
- 2026-11-30: World = one indoor domed baseball stadium (true to F15), polished concrete floor that mirrors brake lights, a 314 m lane at true scale, stands, lattice dome, one LED board, one vehicle gate. Why: the real place of the experiment, and it gives in-world carriers for every number (LED board count, gate).
- 2026-11-30: Cars = braess-paradox generated hatches, all pearl-white; your car the only orange one (born B03.1). Red is reserved for braking (lamps, floor pools, the slowdown line, the knot).
- 2026-11-30: Cars driven by a real car-following sim (scenes/ring_sim.py, IDM/OVM, tuned so 25 damps and 30 jams from the same tap), not keyframes. The hook compresses minutes into seconds (dramatised, logged in shots.yaml).
- 2026-11-30: Lettering only in-world: LED board (CARS 25/30, RUN 1/2, DRIVE SAFELY · 30, B06.1 split replay), dash card + speedometer, gantry clock 7:40/7:50, ramp-meter plate. "Two metres / half a car" are counted with painted metre ticks and a glass ghost car. Script SHOT said "25 painted on the floor": moved to the LED board.
- 2026-11-30: Camera: two fast fly-throughs only (B05.3 back down the line, B07.1 out of the dome), one top-down (B04.2); otherwise slow single moves. Stadium -> highway by the fly; highway -> stadium by a match-dissolve on the red knot; last frame = frame 0 (the gate, five cars rolling out).
- 2026-11-30: Safe-zone check: board/layout_sketch.png (flat shapes per section). Fixes: the hook's nearest car and the B04.1 knot kept left of the button rail (x < 880 px).

- 2026-11-30: User on the layout sketch: "we don't need to go that extreme with the bottom part". shots.yaml camera_language now lets floor, cars and ring run to the frame's bottom behind the captions; only the caption line must not cover the beat's one subject.
- 2026-11-30: Look "stadium-night-ring" (look.py): world.py builds the dome (concrete floor with scuffs and joints, painted lane with metre ticks, teal lower / navy upper tier seats, lattice roof, lamp-head floodlight banks, vehicle gate, LED ribbon board on the upper-tier fascia carrying "CARS 25/30", centre-hung four-sided board for the B06.1 replay). Scale 1 unit = 4 m. Cars = braess hatches.
- 2026-11-30: Engine workarounds (ManimGX 0.1.1): no screen-space reflections, so the polished floor is 80 % opaque over a darkened mirrored copy of the cars; no HDR emissive, so brake glow is a painted halo quad behind each braking car plus a red pool decal on the floor; one fitted shadow map can't resolve car shadows in a 130 m dome, so every car gets a soft contact-shadow decal. Low cameras must pin their target at or below the frame's middle (y >= 960 px), or pin_to_screen drops the eye under the floor.
- 2026-11-30: The LED count moved from a far board over the outfield to a ribbon board round the upper tier, because low lane-level shots (most of the video) never see a board above the stands.

- 2026-11-30: Hero stills draft (board/hero_s01..s08.png, hero_sheet.png, safe_heroes.png). Independent review: round 1 FAIL (review_c1.md), round 2 FAIL (review_c2.md, 2 of 10 fixed, 6 partly). Two-round cap reached: the remaining points and the three taste points go to the user at Gate C step 1. Not approved yet.

- 2026-11-30: Round 3 (user: "Fix open points"; taste points left as they are: Braess cars, stands, grey palette). Fixed: tighter darker contact shadows; stronger concrete scuffs, slabs and tyre marks; padded wall panels with seams and a stripe; gate with door housing, guide rails, chevrons and a "GATE 3" plate; side mirrors remodelled as wedge housings (videos/phantom-jam/cars.py, a copy of the braess cars); S05 re-shot from above-behind so the lane runs up the frame, one gold strip of exactly 2.09 m plus a car-footprint outline for "half a car" (the glass ghost car was dropped, it read as doubled); S06 board block removed and the shot tightened; S01 from the infield side with the gate at the right edge; S07 closer to the road; S08 ribbon count in frame. No third independent review (two-round cap).

- 2026-11-30: Gate C step 1: hero stills APPROVED by the user ("Approve, do motion"). Accepted points in accepted.md. Next: hook motion preview (B01.1).

## Build (scenes)

- 2026-11-30: REJECTED the "stadium night ring" 3D look during Build. Why: user: it may not keep viewers watching, and it takes too much render time; go stylized and simplistic. Gate C's look is reopened; flat options in board/style_options.png, choice pending. All eight 3D scenes had rendered once as drafts (later fixes to S04/S05 not re-rendered or reviewed); scenes/ring_sim.py and the word timings stay usable.
- 2026-11-30: User on car_lineup.png: "ours look good": the ring keeps our sedan. Hook motion preview in the stadium look built: board/toy/motion.py -> build/motion_toy_captioned.mp4 (5.5 s; 720x1280 scene render took 20.5 s). User during framing tests: "why do you keep going dark": light turned so the sun sits behind the lens, as in the stills. Count is a sign beside GATE 3; lamps dark while cruising, bright with glow on braking. Review round 1 FAIL, round 2 PASS (review_toy_motion1/2.md). Left: 1.3 s still hold at the end (B01.2's creep-off must start there), nose dip invisible at phone size. Not yet approved by the user.
- 2026-11-30: user: "Approve, build scenes": the bright stadium hook preview is approved, **Gate C closed** (new look). Next: rebuild S01-S08 in it.
- 2026-11-30: S01-S08 rebuilt in the approved look (scenes/toy.py: stadium, light, sedan, boards; common.Stage uses it; highway relit with the same sun and greener fields). Draft: build/draft/stitched.mp4 (144.6 s, voice, no captions or music). A lid over the sky shaded the whole stadium: never close the sky with geometry. Video-review build: round 1 FAIL (board/review_build1.md), round 2 FAIL (board/review_build2.md; 4 of 8 fixed, 3 partly). Two-round cap reached. Open, for the user: (1) cockpit still reads as a placeholder; (2) B05.4: the 25-car tap that dies out is faint, the 30-car red floods in without bunching, lane sits under the captions; (3) still holds in S06, S07 7:50, S03, S05; (4) count board in two places (gate and infield); (5) S04 knot briefly under the button rail, S05 dark blob bottom left at the end, S08 red shape in the dissolve. Taste: cockpit vignette, red band, highway and stands. shots.yaml still describes the old dome look.
- 2026-11-30: S01-S08 rebuilt in the approved look (scenes/toy.py: lights with the sun behind the lens, ground, asphalt, sky wall, signs, red band; sedans; no dome). ManimGX friction: any mesh overhead (sky lid, dome) shades the whole set; forced eviction drops next-frame shapes ("unknown shape"), so toy.keep_shapes sets the budget, the highway (S07) with its own limit (GPU out of memory otherwise). Full draft: build/draft/stitched.mp4 (144.6 s+).
- 2026-11-30: Build review round 1 FAIL (review_build1.md), fixes, round 2 FAIL (review_build2.md). Two-round cap reached. Open for the user: (1) cockpit reads as a flat slab (S03/S04/S06, ~12 s); (2) B05.4: 25-car tap barely shows, 30-car red floods the lane at once, lane sits under the caption box; (3) still stretches S03 5-7.5, S05 8.5-11 and 14-16.5, S06 0.5-9, S07 6.5-10.5; (4) count board stands in two places; small: S04 7.5-8 knot under the button rail, S05 end shadow blob, S08 first quarter-second red splat. Taste: cockpit vignette, red band style, highway world, stands. Not approved by the user.

## Finish (sound, QA, delivery)

### Gate C step 2: hook motion preview (2026-11-30)
- board/motion.py: B01.1 as designed trajectories (the IDM sim comes with Build). Five cars roll out of GATE 3 as one column, the LED ribbon ticks CARS 25 -> 30 as each passes a point on the apron (0.2-1.5 s), they join the ring 8 units past the gate (2.5-3.8 s), the brake wave runs back from 3.15 s, the nearest car halts on 'stopped' (4.11 s). One slow camera move from the gate to the S01 framing (knot moved 2.1 units up the lane so the nearest car halts whole, left of the button rail).
- Review rounds 1-2 FAILed. After round 2 the user chose "fix both": the stadium light is now a low warm raking key from behind-left (look.py light.stadium: key (4.3, 8.2, 3.5) #FFD6A0 3.8, fill 0.55, env 0.18), a work light inside the gate tunnel, and a long cast-shadow decal per car (world.cast, also used by lookdev.stage). The hero stills were approved under the old flat light and have not been re-rendered.
- 2026-11-30: user approved the hook motion preview (v2, warm raking key + gate column): **Gate C closed.** Next: Build. Note for Build: the hero stills predate the new light; scenes use the new look.py light and world.cast shadows.

### Look change (2026-11-30)
- User picked "B with C close-ups, like the paradox video": a bright miniature world (braess "model town morning"), the whole ring from high up, low close-ups of the cars. Stills for approval: board/toy_sheet.png (board/toy/toy.py). Open-air stadium (no dome) for the bright look; B07.1's "fly out through the dome" and the shots.yaml environment need updating once approved. Render test: a 5 s clip at 720x1280 took 13 s.
- 2026-11-30: REJECTED the new toy ballpark models (stands, masts, bunting). Why: user: "the 3d models don't look good, use what we already have from the paradox video". Stills rebuilt only from braess-paradox's own cars, trees, houses, mountains, barn, windmill, fields, asphalt, sign, sky and light: board/braess_sheet.png (board/toy/braess_set.py). Your car is that video's blue (orange washed out on the red road). Open: these assets have no stadium, but B02.1 says "Inside a baseball stadium"; user to decide. Stills not yet approved.
- 2026-11-30: User: "bring back the stadium, and use different car models". Stills: board/stadium_sheet.png (board/toy/stadium_set.py): world.py's seating bowl, wall and gate open to the sky, braess grass, asphalt, light and sign; cars changed from the hatch to our sedan (all identical, yours blue). Alternatives offered in board/car_lineup.png (3 of ours, 3 Kenney pack cars already on disk; the user rejected pack cars for braess). Motion render time with this stadium not measured. Not yet approved.

## 2026-11-30 user rejects the full draft ("low quality"); rebuild scene by scene
- User: picture does not act the narration, mostly cars circling, weak in-car view, cars pass through
  each other, nothing felt. Wants designed graphics for spoken content (e.g. the two rules as a
  checklist), mixed media, and ONE scene at a time with their feedback before the next.
- Scene 1 rebuilt: hook car overlap fixed (KNOT_SHIFT 1.3), cut behind the nearest car as the knot
  brakes, 2D speed-gauge card (scenes/inserts.py) for "a little slower, not a stop", then the rewind.
  Overlap check now runs in every render (common.report_overlaps). Awaiting user feedback.

## 2026-11-30 scenes 2 and 3 rebuilt (user: "Yes, do scene 2", then "do scene 3 too, i am afk")
- S02: lap painted from above; card: lap unrolls beside three football fields; struck-out road signs
  over the empty lane; 25 cars in; designed driver's checklist; real sim tap with a five-car brake
  meter (peaks 1.0/.55/.36/.26/.18).
- S03: RUN 2 clapper; five newcomers into a gap on the standing circle (separate run, F2); YOU tag
  follows the blue car; 25-vs-30 gap panel (true ratio, no figures, S05 reveals the metres); quiz
  cards A/B/C for the guess. The in-car view is no longer used in S03 (still in the old S04/S06).
- Both: no car overlaps reported. Not independently reviewed. Awaiting user feedback. S04-S08 old.

## 2026-11-30 user: "car phased at 2 sec on scene 3"
- Real: newcomers stacked on each other in the gate and drove through the standing car beside the way
  in. The earlier "no overlaps" report was wrong: the check's footprint was too narrow and its
  messages never reached the render log.
- Fixed: S03 newcomers enter as a convoy, standing cars leave the merge stretch clear; S02's 25-car
  entry had the same fault, fixed the same way. Check now uses the drawn size and writes
  build/overlaps_<Scene>.log; S01, S02, S03 render with none.

## 2026-11-30 scene 4 rebuilt (user: "Yes, do scene 4")
- Quiz settles on C, stamped IT JAMS; behind the blue car on the 30-car sim (car 24: stop 136 s,
  roll, stop 143 s) with a live speed trace; struck-out signs on "nothing on the road"; 2D ring from
  the same sim (cars one way, jam the other), then the same ring from above with a red arrow riding
  the knot. The in-car view is gone from S04 (still in the old S06). No overlaps logged.
  Not independently reviewed. Awaiting user feedback. S05-S08 old.

## 2026-11-30 scene 5 rebuilt (user: "Yes, do scene 5")
- Tape-measure card (25 vs 30 gap, 2 m, half a car; F3); pedal traces "a moment late"; room bars;
  braking-per-car panels at 25 (fades) and 30 (grows, car six stops) from the same sim tap; "bit by
  bit" chart crossed out; two rings side by side; the jam from above. All panel values are sim data.
- The sim does not show the gap closing at a clearly faster rate with 30 (25: 8.7->7.3 m, 30:
  6.6->5.3 m), so the picture shows less room left, not a faster rate. No overlaps logged.
  Not independently reviewed. Awaiting user feedback. S06-S08 old.

## 2026-11-30 scene 6 rebuilt (user: "Yes, do scene 6")
- 'Careless drivers?' card (phone, coffee, dozing) struck out with NO.; head-on shot of the steady
  flow under a ticked instructions panel with their speed; low behind one car, one tap, tagged;
  25 cars from above (nobody noticed); 30 cars, lens drops onto the knot (the whole circle did).
  The in-car view and the hung board are gone. No overlaps logged. Not independently reviewed.
  Awaiting user feedback. S07-S08 old.

## 2026-11-30 scene 7 rebuilt (user: "Yes, do scene 7")
- 2D plank tipping card; highway with a big 7:40 -> 7:50 clock ('flowing' / 'stop and go'); amber
  cars join from the ramp as a 'cars on the road' bar crosses its tipping line; cut to the ramp
  meter, one car per green, blue car tagged YOU; the same bar stays just under the line.
- No stadium or hung board any more. The old scene dropped merging cars on top of others; they now
  enter only into a gap. Contact patches removed on the highway (they showed through 2D panels).
  No overlaps logged. The bar is schematic (no figure shown). Not independently reviewed.
  Awaiting user feedback. S08 old (its opening dissolve now uses the new S07 last frame once S08
  is re-rendered).

## 2026-11-30 scene 8 rebuilt (user: "Yes, do scene 8"); all scenes stitched
- Over the 30-car jam five cars are lifted away ('30 cars' -> '25 cars', 'flows again'); a card
  crosses out 'fills up slowly?' and tips the S07 plank ('it tips'); 'who caused the jam?' over the
  opening framing with 'braked?' and 'joined?' tags; the last frame matches S01's first (loop).
- A see-through 3D part drew over the 2D card; cars and gate lamps are now left out while it covers.
- All eight rebuilt scenes are in build/draft/stitched.mp4 (145.5 s, voice only); copies sent from
  build/send/. No overlaps logged. Not independently reviewed; no captions or sound effects yet.
  Awaiting user feedback.

## 2026-11-30 captions and sound (user: "Add captions and sound")
- Captions: 'F glass pop' via `vid captions`; gold keywords in project.toml. S08 tips card moved up
  to clear the caption box.
- Sound: sound/soundtrack.py (all synthesised, nothing downloaded): beat from frame 0 with a feel per
  part, the hook feel returns at the end; 271 event sounds timed from the scene keys and the ring sim.
  -14.0 LUFS, true peak -1.7 dBTP; music 14.9 dB and effects 15.7 dB under speech.
  Order: vid render draft -> sound/soundtrack.py draft -> vid captions draft.
- Sent build/send/phantom-jam_captions_sound.mp4 (720p). Not heard by Claude (checked by levels and
  spectrogram); not judged on a phone. Awaiting user feedback.

## 2026-11-30 beat replaced (user: no "cazar style" beat; energetic, rapid beat right in the intro)
- sound/soundtrack.py: 150 BPM electronic (four-on-the-floor kick, claps, 16th hats, pumping synth
  bass, stabs) at full density from frame 0; woodblock, mallet keys and rim removed; same drum kit
  at lighter densities later; intro rush returns at the end. Old script: sound/soundtrack_v1.py.
- -14.0 LUFS, -1.7 dBTP; music 13.6 dB under speech. Not heard by Claude. Sent
  build/send/phantom-jam_fastbeat.mp4 and _intro.mp4. Awaiting the user's ear.

## 2026-11-30 beat approved
- User: "Yes, that's it" to the 150 BPM beat (build/send/phantom-jam_fastbeat.mp4). Scene notes still open;
  no final render, QA or delivery yet.

## 2026-11-30 final render started; cover design
- User: "Yes, render final" (scene notes left as they are), then "do a cover desgin while rendering finishes".
- Cover: board/thumb.py (shot low2) + board/thumb_letter.py ("WHO BRAKED?", lit like brake lamps) ->
  build/send/phantom-jam_cover.png. Rendered beside the final under a 3G cap. NOT yet approved; on
  approval copy to board/poster.png, set [cover] poster, then `vid deliver` (never `vid mix`).
- 2026-11-30: cover approved ("Yes, use it") -> board/poster.png.

## 2026-11-30 cover approved with a change
- User: "Yes, but make the text kinda neon, little whtier than the glow". board/thumb_letter.py now draws a
  near-white neon tube with a red glow; saved as board/poster.png, [cover] set.
- The final render stopped when the session restarted (during S05); restarted, scenes 1-4 cached.

## 2026-11-30 final render and upload package
- deliver/: youtube.mp4 = instagram.mp4 (1080x1920@30, 145.5 s), cover.png, captions.srt, metadata.md
  (sources trimmed by hand to the ones used; `vid deliver` would restore the full list).
- S07 failed at final size ('unknown texture'): textures are now kept through evictions (s07_road.py).
- QA: all pass except 'loop: last frame ≈ first frame' (6.08, limit 6). Without the caption band the
  difference is 3.5: the last caption plus one frame of car motion; the loop picture is continuous.
  Pacing WARN on six beats of the approved voice take (B07.2 263 wpm).
- Cover plate (board/thumb.py) stages three queued cars a few cm into each other (overlap log).
- Not done: independent review, phone check, Gate E approval. Scene notes 3-7 left as they were.

## 2026-11-30 Gate E approved
- User: "Yes, approved" to the final video (deliver/). Uploading is the user's. Scene notes and the cover car
  overlap stay as they are.

## 2026-11-30 ramp joined to the highway (user: fix the side road in the 7:40 shot, redo only that part)
- highway.py: the on-ramp now runs into a lane beside the road that tapers away, shares the road asphalt,
  the near edge line is dashed there and the guard rail goes round the mouth.
- Rendered S07 only, plus S08 (--force) because its first 0.45 s dissolves from S07's last frame; S01-S06
  clips untouched. Restitched, same sound and captions, re-encoded deliver/ and ~/Videos/phantom-jam.
- Old files: build/old/before_ramp_fix/. QA unchanged (only the loop check fails). Awaiting user look.
- User: "Yes, looks good" to the joined ramp. This is the current approved version.
