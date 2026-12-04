# Decisions: beaker-scale

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script, voice)

- 2026-11-30: Topic picked by the user from the argument-topic sweep (comments per 1,000 views: 4.6 on Veritasium's explained video, the most found; long form 1.58M + 1.0M, no big Short on the puzzle). Taste 8/12: a lab object, little personal link. REJECTED for now: escalator (11/12, Claude's pick), zipper merge, balloon in a braking car.
- 2026-11-30: Gate A approved: angle B "Your finger on the scale" (user: "Angle B"; taste 10/12). REJECTED A "Which side drops?" (Claude's pick, 9/12) and C "The heavy one doesn't count" (8/12). Closing comment question: "cut the thread, which side goes down?" (Claude's default; the user did not name one). A's second break (weight never counted) is not part of B.
- 2026-11-30: Script draft 1 written and audited (build/review/narrative_audit.md: cold read found no spoiler; 14 wording findings fixed, none open). Edge read-through 112.2 s (brief estimated ~65 s for angle B). AWAITING the user's wording review (Gate B step 1); opening A "Dip your finger..." used, B "Can you change a scale's number by touching only water?".
- 2026-11-30: For Gate C: balance with short travel and end stops, steel ball hung deep, or the tipping lifts it partly out of the water (facts F1).
- 2026-11-30: Draft 2 (user: "we'd need to explain why the weight counted is that of water"; viewers are general Americans 25-30, "don't expect much from them"): added the water-blob argument (B03.2-B03.4) and told the tied side as shoelaces on a bathroom scale (B05.2). Why: the draft 1 rule was asserted, not explained.
- 2026-11-30: Draft 3 (user: "Trim the repeats"): cut the second guess prompt and the two-sides recap; kept the pool line. Both ideas of draft 2 remain.
- 2026-11-30: REJECTED the closing "So try it tonight with your own finger" (user: "i dont' like the wording"). Draft 4: "Don't believe me? Put a glass on your kitchen scale and see. Then tell me: if we cut the ping-pong ball's thread before letting go, which side goes down?" (user picked option 3 of 3).
- 2026-11-30: Gate B step 1: draft 4 wording APPROVED by the user ("Approve wording"); "a glass" kept (the "glass of water" suggestion not taken). Final voice: Gemini Puck, one request, standard pace.
- 2026-11-30: Puck take recorded (sound/audition/Puck/take.wav, 116.6 s, ~208 wpm, take_check OK; cut into beats, board/beat_timings.json). The guess hold before the number rises (~12.8 s) is only 0.31 s. AWAITING the user's listen (Gate B step 2).
- 2026-11-30: Gate B closed (user: "Approve, add pause"): Puck take approved; 0.6 s of silence added at 13.03 s so the guess hold before the number rises is 0.92 s. Original kept as take_asread.wav; beats re-cut, take_check OK. Scenes and sound follow sound/audition/Puck/take.wav and board/beat_timings.json. Next: Gate C (shot plan + look), in a fresh session.

## Design (shot plan, look-dev, motion preview)
- 2026-11-30: Gate C done in the same session as the story (user: "do it here"). Downloads approved by the user: MakeHuman base mesh + rig (hand), Poly Haven studio_country_hall + blinds panoramas, oak_veneer_01, Wikimedia "Floating in a pool (Unsplash)" photo (assets/media/CREDITS.md).
- 2026-11-30: Scissors made small enough to sit wholly inside the glass (user: "make the scissors small enough to fit insdie the beaker").
- 2026-11-30: REJECTED the first even, soft lighting (user: "the lighting is not dynamic bro, it reads boaring as hell"). User picked "Mix A then B": golden window for the finger, night lamp from the two-glass puzzle, warm flare on the answer. REJECTED B-only, C teal/orange.
- 2026-11-30: Mixed media (user: "remember, we'll use mix of medias when possible"): hand-drawn notebook pages for the why (B03.2, B03.3, B05.2), a real photo for the pool line, a 3D bathroom vignette for the shoelaces. REJECTED the drawn pool postcard (review: clip-art) and the 3D swimmer in a tank (replaced by the photo).
- 2026-11-30: Review C1 FAIL, 14 bugs (board/review_c1.md): window shadows moved off hand and water (painted on the table), +4 in LCD segments, same hand holds the beam, own bathroom floor, thin twisted thread, mirror steel ball, whole-beam ghosts, at most 2-3 arrows, scale buttons. Fixes checked on frames by the author; no second full review yet (the notebook pages, photo and bathroom shot are new since C1).

- 2026-11-30: The drawn finger on the notebook page redrawn (user: "make the finger in 2d look better, i like the sketchy look tho"): now a whole hand traced from the 3D hand in ink and watercolour (sketch.draw_hand). The sketch style is liked: keep it.
- 2026-11-30: Scissors rebuilt (user: "the thread doen't seem to be between two feets of scissors"): held level and tipped toward the camera, thread inside the open V, bright blades; B06.1 close-up now looks slightly down (75,-93,1.85).
- 2026-11-30: Review C2 FAIL on the new frames (board/review_c2.md), round 2 of 2: sneakers rebuilt (collar, tongue, eyelets, threaded laces, shoulders centred), finer thread (kept red: its colour role; reviewer suggested off-white), page loop above the captions, round scale buttons above the seam, the extra water ball made a see-through drop. Fixes checked on frames by the author. No further full review; the user judges next.
- 2026-11-30: Shoelace hands fixed (user: "the thumbs should be inside, they are outside", then "laces not stuck in fingers"): hands swapped so thumbs face each other, thumb and index closed (pose "grip"), each lace wound round the index finger with its end hanging out. Then (user: "the laces shoudl go throguh the hole made by thumb and index finger") the coil was replaced: thumb and index tips closed in a ring facing the viewer, both laces threaded through it, ends hanging out (hand pose "ring").
- 2026-11-30: REJECTED the delicate pinch/ring grip (user: "as per the narration,we are pulling the laces, like to pull ourselves up, so we are grabbing it and pulling it hard"): clenched fists (hand pose "fist"), laces taut into them, ends hanging from the thumb side, one thin up-arrow per hand.
- 2026-11-30: Gate C step 1 APPROVED (user: "Approve as is"): stills and shot plan; the three offered tweaks and the other open taste points are not applied (accepted.md). Next: hook motion preview (B01.1-B01.2).
- 2026-11-30: Pipeline streamlined (user: "we'll do minimum ai review, we dont' have much time, strealine the pipeline"): no AI review on stills, preview or scenes; one video-review on the final render only; hero stills only in future Gate Cs (old skills in archive/workflow-v3_2026-11-30/).
- 2026-11-30: Motion preview rendered (build/motion_preview_captioned.mp4, 6.6 s, approved voice). AWAITING the user's verdict (Gate C step 2).

## Build (scenes)

## Finish (sound, QA, delivery)
- 2026-12-01: Motion preview feedback: "the finger moves so slowly, should be dipped by the time we finish
  saying finger". Hook retimed: in the water by 0.96 s; the readout shows dashes after the dip, so the
  answer is not given away. Why: the user's note; the question comes after the dip.
- 2026-12-01: The user had about 20 minutes left and asked to finish the whole video. Made a time-boxed
  full cut (board/clips.py + board/assemble.py): 3D motion for the key beats, approved stills with a slow
  move elsewhere, synthesized beat and event sounds. Skipped: per-scene approval, scenes/, vid qa/deliver,
  AI review. Gates C and E are NOT recorded as approved.
- 2026-12-01: Cover approved: "HEAVIER?" (finger in the glass, scale reading dashes; board/poster_plate2.py + poster_letter.py). Rejected: level-balance frame with title; close-up balance "WHICH SIDE SINKS?" (board/poster_a.png).
- 2026-12-01: New closing question (user): which is heavier, the glass with the ping-pong ball tied by a
  thread or the one where it floats free. Why: with the steel ball people already know the answer. Only
  the tail was rendered (sound/voice_ending.py, board/new_ending.py); old files in build/v1/.
- 2026-12-01: The spliced ending did not feel natural (user): full new Puck take (old one in
  sound/audition/Puck_v1), pauses opened before the answers (take_raw.wav is the take as sent), every
  shot retimed word by word (board/retime.py) and the whole video re-assembled. board/new_ending.py
  is obsolete. Previous delivery in build/v2/.
- 2026-12-01: Saved to ~/Videos/beaker-scale/ (user: "save as usual"). Not posted; Gate E not recorded.
