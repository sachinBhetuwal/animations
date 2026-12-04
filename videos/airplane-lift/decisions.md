# Decisions: Why Airplane Wings Really Lift

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script, voice)
- 2026-11-26: User prefers listening to audio over reading text ("Note: I only listen to audios, no text"). Why: Keep chat responses minimal and spoken-friendly, and provide audio files when reviewing narration.
- 2026-11-26: Approved Gate A with Angle 1 (The Myth-Busting Wind Tunnel, ~65-70 s). Why: User selected option 1.
- 2026-11-26: REJECTED Angle 2 (Paper Airplane Paradox) and Angle 3 (Tons of Air Per Second). Why: User chose Angle 1.
- 2026-11-26: Added boat-paddling analogy for Newton's 3rd law in S03 (B03.3-B03.4). Why: User requested an everyday analogy ("push water backward -> boat goes forward") so general audiences immediately recognize the reaction force.
- 2026-11-26: Selected Hook Option 2 ("The reason you were taught airplanes fly is completely wrong..." + paper planes / upside-down jets). Why: User preferred the immediate curiosity gap ("gets people asking what?").
- 2026-11-26: Simplified B01.2 to remove em-dashes ("how do flat paper planes fly? How do jets fly upside down?"). Why: Gemini TTS repeatedly ad-libbed extra words around the em-dash list; shorter cleaner questions passed inserted_words check.
- 2026-11-26: Added lexicon respelling boat → "bowt". Why: "boat" was cut off in first Gemini take; respelling fixed pronunciation in re-voice.
- 2026-11-26: Added style directive to project.toml [voice] to constrain Gemini to read verbatim. Why: Default style allowed model to ad-lib notes mid-line on first attempt.

- 2026-11-27: Beat order changed: B02.1 and B02.2 (race story, "it doesn't happen") now come before B01.2 (paper planes, upside-down jets), inside S01; IDs unchanged. Wording and voice takes unchanged. Why: user, "i feel like beat 2.1 and 2.2 should come before 1.2".

## Design (shot plan, look-dev, motion preview)
- 2026-11-26: REJECTED drawn smoke lines / streamlines for the airflow; use a thin, fibre-like smoke cloud in which the flow is visible. Why: user, "no, not satisfied with lines for showing the fluid motion like this, i prefer cloud, but not thick one, kinda like fiber, you see the flow, almost like fiber". Applies to every flow in this video (air, wake, water).
- 2026-11-26: Tunnel lit with a warm pool on the wing against a darker wall (not the black smoke-tunnel look). Why: user's choice after review_c1.
- 2026-11-26: Keep the side-on view for the explaining shots. Why: user's choice; the airflow reads best.
- 2026-11-26: Pressure clouds stronger, with "low" / "high" lettered in the scene, no boxes. Why: user's choice.
- 2026-11-26: Keep the procedural aerobatic jet (no downloaded model). Why: user's choice.

- 2026-11-27: B03.6 downwash made airy (faint, cool, swept back, tip curls, fading into haze) instead of a bright falling curtain. Why: user chose "Make it airy" after review_c2.
- 2026-11-27: Height scale removed from the tunnel wall, in every view so it cannot pop in during the continuous camera moves. Why: user chose "Remove in side views" (unused and cut off).

- 2026-11-27: Visual review rounds 1-3 FAIL, round 4 PASS (board/review_c4.md). Plan changes from them: smoke focused near the wing wherever air is thrown down; hard smoke veil in the 3/4 views; hook path arches clear of the wing; B03.6 pulls back to fit three true-size cubes; wall shadow strong without smoke, softer under it. Why: downwash, solidity and readability bugs.

- 2026-11-27: Gate C stills approved, with two changes. Why: user, "approve, smooth path, but also make the air less curly, right now it's wavy, like water, or wavy hair, instead a proper fluid simulation kinda look using navier stokes would look good imo, something to fake it or do it in real."

- 2026-11-27: Air redrawn as smooth filaments on the exact flow solution (no noise on the stream coordinate), melting into a soft band in the wake (a vortex street was tried and removed after review_c5: it read as wavy hair); no full viscous Navier-Stokes solver. Why: user asked for a fluid-simulation look, real or faked; the exact solution stays attached to the wing, which is what the lesson shows. Also fixed: the dye's dividing line was seeded 1 unit out of step with the true split height.
- 2026-11-27: B01.2 aircraft arrive from the right and leave left. Why: they fly nose toward -x, so any other way reads as flying backward.

- 2026-11-27: After review_c5: no trails of ruled lines behind the aircraft (soft short wisps), the jet stays to the end of B01.2, and the tunnel-to-sky whip is a blurred pan made after the render (board/motion.py whip). Why: review bugs; the camera pan showed the set's edge.

- 2026-11-27: For the new beat order the hook runs straight into the race diagram (one camera swing), the sky excursion sits between B02.2 and B02.3, and the motion preview is B01.1 + B02.1. Why: user, "Yes, update visuals".

## Build (scenes)
- 2026-11-27: Build deviations from the shot plan are in shots.yaml `built:` (B01.1, B02.2, B02.4, B03.2, B03.3, B04.2, B04.4). Why: word timing, the review_c6 red-piece bug and an exact loop.

- 2026-11-27: Build review 1 failed all four scenes; the listed bugs are fixed (details in shots.yaml `built:` and build/review/s0N_1.md); taste points go to the user.
- 2026-11-27: Build review 3 passed all four scenes (build/review/s0N_3.md). Open style points shown to the user (build/review/choices.png).
- 2026-11-27: Style points, user: "your choice". Chosen: air at about half while puffs fly (focus also keeps half-strength smoke away from the wing); fibres show through the dye bands; more smoke through the flip and the flat-on view passes sooner (no blur: engine has none); clouds stream about 4x faster; red X moved to where the dots met. Kept: the quiet pause, the solid pilot jet. Overrides the earlier "keep as is" answers in the question box.
- 2026-11-27: Build review 4: s01, s03, s04 PASS; s02 FAIL (gappy smoke front, 1.0-1.6 s). That and s03's one-frame flash are fixed and checked on single frames only, per the user's new rule (one full review, then check fixes). Review 4 style points are closed. Next: final render, then the user watches.
- 2026-11-27: Wording about top-air speed (B02.4, B03.5, B04.4) stays as voiced. Raised: it can sound contradictory (race called wrong, then fast top air gives low pressure); rewrite offered. User: "Keep as is".
- 2026-11-27: Final 720p render done (build/final/stitched.mp4); both review-4 fixes hold on its frames. Waiting for the user to watch it before sound.
- 2026-11-27: User watched the final render and approved the picture: "Yes, looks good". Sound is next (separate session).

## Finish (sound, QA, delivery)
- 2026-11-27: smoke rewritten in fiber.py: dense, soft masses that visibly travel along the streamlines, fibres inside; still no waves or curls. Race beat dims to 0.65 (was 0.45). Why: user, "the air looks bad, it doesn't look flowing, the air also feels thin." Old version: build/fiber_thin_streaks.py. Motion review_c6 PASS; to fix: shattered red dashes cross the wing at 4.2-4.6 s.
- 2026-11-27: Gate C approved (motion preview with dense air, "approve"). Next: Build, hook scene from board/motion.py; fix the dashes crossing the wing; refresh stills as reference only if needed (they show the old smoke).
- 2026-11-27: Sound design "Air on the wing" (sound/sound_bible.md) approved with 7 Mixkit downloads; user: "Yes, download them". The OpenGameArt wing zip is left out (source recording's licence unconfirmed); WHUMP uses the Mixkit wing file plus on-disk drums and whooshes.
- 2026-11-27: Sound built to the bible on the final picture (sound/sound_design.md has every deviation); mix NOT yet heard or approved by the user. Agent choices: wind notched and brightened with fan hiss under it, paper layered with an on-disk rustle, a word-by-word 1-4 kHz guard, lake raised, bed_db 11.3, a 12 ms dip at the loop seam (kit limiter delay). Why: the downloaded wind and paper files carry little above 1 kHz, and the voice must stay on top.
- 2026-11-27: Sound mix approved (build/mix/audio_final.m4a, build/final/mixed.mp4), no changes; user: "Approve the mix". Next: QA (short-qa), then delivery (short-deliver, Gate E). Open https://mixkit.co/license/ by hand before delivery.
- 2026-11-27: REJECTED mix v1 (approval above withdrawn). Why: user, "there's only sound effects, where' the bgm, beats whatever we call them" — the beat must be clearly heard; the continuous wind buried it (beat above 200 Hz 11 dB under the wind). Old preview: build/mix/audio_final_v1.m4a.
- 2026-11-27: Mix v2 built, awaiting the user: beat in front (hats and snare throughout, beat about 10 dB louder above 200 Hz, wind about 8 dB quieter, effects unchanged). Preview build/mix/audio_final.m4a.
- 2026-11-27: Mix v3: beat 3 dB lower than v2 (bed_db 11), nothing else changed; awaiting the user. Why: user, "now the beats is a bit loud". v2 preview kept: build/mix/audio_final_v2.m4a.
- 2026-11-27: Mix v4: beat 3 dB lower again (bed_db 14, about 17 dB under speech) and wind 2 dB lower; awaiting the user. Why: user, "Still too loud" on v3. v3 preview kept: build/mix/audio_final_v3.m4a.
- 2026-11-27: Mix v4 APPROVED (build/mix/audio_final.m4a, build/final/mixed.mp4); user: "Yes, approve". Next: QA (short-qa), then delivery (short-deliver, Gate E). Open https://mixkit.co/license/ by hand before delivery.
- 2026-11-27: QA and delivery run (user: "Yes, run them"): no QA blockers, visual review E PASS (qa/review_final.md), caption lines of B03.5 and B04.4 set by hand. Cover: the red-cross frame at 3.8 s, "Why wings really lift / the school answer is wrong" (agent choice). Waiting for Gate E.
- 2026-11-27: New poster cover APPROVED (deliver/cover.png = build/thumb/thumb_test.png, from board/thumb.py d + board/thumb_letter.py; old: deliver/cover_old.png). User: "it's amazing". vid deliver would overwrite it: copy it back afterwards.
- 2026-11-27: Gate E APPROVED: deliver/youtube.mp4 (instagram.mp4 is the same file), cover deliver/cover.png; user: "Approve final". Review taste points left as they are (qa/issues.md). Uploading is the user's; open https://mixkit.co/license/ first.
- 2026-11-27: Poster covers are the pipeline standard; this one is board/poster.png ([cover] poster), so vid deliver keeps it. Supersedes the earlier copy-back note. User: "these kinds of posters should be the standard".
