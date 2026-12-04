# Decisions: Every map lies (honest-map)

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script)

- 2026-11-21: Polished v2 of the approved pilot in a new folder; the pilot (videos\sphere-area) stays untouched. Why: the user saw potential in the pilot and asked for a polished version.
- 2026-11-21: Narration must be a logical chain, each beat answering the question the previous one raised, with a hook that grabs a general audience and stays followable. REJECTED the pilot's structure (result first, then "why", then a list of facts). Why: the user said the narration "can't just be thesis + thesis + random sentences".

- 2026-11-21: Gate A: angle 3 (maps lead). The 4πr² formula is dropped entirely; this is its own video (slug honest-map, folder renamed from sphere-area-v2), not a version of the sphere-area pilot. Archimedes' ball-in-a-can survives only as the reason the honest map works. REJECTED angle 1 ("you can't flatten a ball" → 4πr²) and angle 2 ("same paint"). Why: user's choice; "skip the whole 4πr² thing if we truly don't need it, as if we are working on a totally different video".

- 2026-11-21: Gate B round 1 feedback: hook on the 4 Sept 2026 UN "Correct the map" vote (164–1) and close on Equal Earth, the map it named. Why: user wants the video tied to the news event. Facts from UN News (the Guardian link can't be fetched by tools).
- 2026-11-21: News pace: base voice rate -8 → +6 (~175 wpm average); pauses only before reveals. Why: user said the narration felt too slow, "we want it like a news".
- 2026-11-21: Headline strip on screen is our own design, never an outlet's branding (Guardian/UN logos). Why: no impersonation of real organisations.

- 2026-11-21: Gate B approved: script draft 2 (114.8 s read-through), voice en-US-AndrewMultilingualNeural at +6 %.

## Design (storyboard, look-dev, voice, animatic)

- 2026-11-21: Look "chart room" (look.py): a cartographer's desk at night (walnut planks, desk-lamp SpotLight with shadows, dark wall with lamp bokeh); the Earth as an old hand-coloured globe (parchment land, teal sea, coastal shelf, graticule) made by us from Natural Earth. Why: topic-fitting environment per the visual bar; maps are paper on a desk.
- 2026-11-21: ONE textured Earth mesh for the whole video (world.py): globe, paper tube, Lambert, Mercator and Equal Earth are vertex positions of the same lon/lat grid with fixed uvs, so every section hand-off is a morph. Why: persist-and-morph rule; the unroll IS the explanation.
- 2026-11-21: Colour meanings: greenland cyan, africa orange, stretch rose, squash violet, area gold (honest map, tube, push arrows), lie red. Gold moved #F2C14E → #F7D560 (too close to africa for deuteranopes).
- 2026-11-21: Comparison shots of flat maps are top-down (phi 12–16°). Why: a tilted camera foreshortens the map, and the video is about true proportions.
- 2026-11-21: True-size Greenland copies are rigid moves on the sphere (world.rotate_to: longitude spin, then along the meridian, north kept up), then projected. Africa/Greenland = 14.06 on Lambert from the real outlines (matches the script's 14).
- 2026-11-21: S05 proof is exactly side-on and near-orthographic, Greenland on the right limb, with a glowing cross-section circle + tube edges and a camera-side fill light (the lamp is behind that camera).
- 2026-11-21: The user approved downloading Natural Earth, NASA Blue Marble and the three portraits. Natural Earth downloaded; Wikimedia returned 429 for the portraits (pending, CREDITS.md); Blue Marble not needed for this look.
- 2026-11-21 (Gate C feedback): REJECTED pill/rounded-rectangle tags around on-screen text. Why: user: "the typical AI look, the em-dash of video". Labels are now lettered like an old map (Georgia Bold Italic, soft halo, hairline leader + dot); the vote counter uses serif old-style figures over a gold rule, no plate.
- 2026-11-21: REJECTED a satellite (Blue Marble) globe. Why: the hand-coloured chart look fits "maps" and our colour meanings better, and it is ours.
- 2026-11-21: Gate C approved (round 2): shots.yaml, boards, look "chart room", hero stills S01–S07 with lettered labels. Headline strip and boxed captions stay boxed. Why: user approved after the pill labels were replaced.

- 2026-11-21 (Gate D round 1 feedback): B03.4 "So, / can a map keep sizes / [honest]?" with pauses and a slow, louder "honest"; B04.2 "or lying, /0.35 just differently?" (stress on "differently"); B04.1 "push" → "project every point"; B06.1 "Shapes are squashed flat". Why: user said B03.4 felt fast and badly paced; wording. Emphasis = phrase split + rate/pitch/volume (edge has no SSML emphasis).
- 2026-11-21 (Gate D round 2): B04.2 ends "or lying... just differently?" as ONE phrase (take C of three A/B takes). REJECTED splitting "just differently?" into its own boosted phrase. Why: the question rise landed on "differently" only; the user wants "just differently?" as the question. B05.1/B05.4 "push" → "projection".
- 2026-11-21 (Gate D round 3): B02.2 "what?" stretched (own phrase after a 0.2 s pause, rate -38, pitch +3, louder; ~0.35 s). A side chat tried 0.3 s / rate -56 / pitch +4; the user asked to restore the -38 take; B06.2 "No flat map can keep both sizes and shapes" as one phrase, no comma. Why: user: "what" too short; the pause after "both" felt wrong.
- 2026-11-21 (Gate D round 4): REJECTED a "Because size matters." joke tag after B07.3 (tried, then removed by the user). B07.3 stays "…to pick the one that's honest about size."
- 2026-11-21: Gate D approved: animatic 1:59.6 on the real voice (read-through 117.5 s). Wording and pacing are now fixed; after this only fixes.

## Build (scenes)

- 2026-11-20 (pilot, carries over): Never rescale geometry to fit; move the camera.
- 2026-11-21: shots.yaml re-timed from the Gate D read-through (117.5 s): `t:` is now [start, dur] for every beat; each beat's deviations are in its `built:` field. Why: the wording changed at Gate D.
- 2026-11-21: Motion is timed by word cues from the real cached voice (common.Beat + Director tweens), not by say()'s one-animation-per-[span]. Every change still starts on a bracketed (or cue) word. Why: several beats need many timed changes per span, camera moves landing on words, and B06.2 lost its spans at Gate D.
- 2026-11-21: Every flat ↔ round hand-off is one vertex route: the sheet tips up into a wall at the globe's front, rolls into the tube, and the tube pushes in onto the sphere (the projection reversed). Why: persist and morph, and it re-states the video's construction each time.
- 2026-11-21: The globe sits at the origin for the whole video, and FADES out while flat maps are on the desk (S04, S06, S07), coming back as the sheet rolls up. REJECTED "leaves frame top". Why: with top-down comparison shots the floating globe would sit over the map.
- 2026-11-21: Portraits (Mercator, Archimedes/Fetti, Lambert) are lettered placeholder cards (silhouette, "portrait to come") until the files are saved in assets\media; common.portrait_card shows the real image automatically once the file exists. Why: Wikimedia 429 (CREDITS.md).
- 2026-11-21: S07's brass can is 0.6 opaque (not 0.85), so the ball's lit band reads through it. Why: at 0.85 the matching slices on the ball disappeared.
- 2026-11-21: The S05 counters are lettered km² rows (6° × 6° patch areas on a 6371 km Earth: 115 000 / 222 000 / 385 000 / 445 000 km² at 75/60/30/0°), no plates. Why: real numbers make "match exactly" concrete; no-pill rule.
- 2026-11-21: The loop: S07 ends with highlights and frame at 0, the sheet 60 % from Equal Earth to Mercator, strip on; S01 frame 0 starts from exactly that (strip already on). Why: a seamless loop beats the strip's slide-in on frame 0.
- 2026-11-21 (draft 1 feedback): REJECTED draft 1's animation as "lazy, kind of static, less visual: the narration says so much, the visuals don't do much work" (the look, models and lighting are fine). Shot plan rewritten as v2 (board/shots.yaml; v1 in board/archive/shots_v1_built.yaml): do the verb, a change every 1–1.5 s, every number built from countable things, fill the frame, threads (gold coins, true-size Greenland, slice stripes) across sections. Gate C reopened for the shot plan only (look, voice, timing unchanged). Why: user feedback.
- 2026-11-21: Gate C round 3 approved ("Approve, rebuild"): shot plan v2; all seven scenes rebuilt from it (draft 2).
- 2026-11-21: Build v2: 4× at 60°N shown as four equator coins pouring into the four quarters of the 60° coin (equal-area sector morph), because four discs can't physically fit a circle of twice the radius. Why: honest geometry over a cheat.
- 2026-11-21: Build v2: S05 proof uses Greenland's span 60°–80° (arc : height 2.9) instead of 65°–75°. Why: 65–75 was ~70 px tall on a phone. S06's squash close-up drops Alaska (Greenland + Scandinavia only). Why: legibility.
- 2026-11-21: Build v2: verdict words instead of ✓/✗ (Georgia has no such glyphs, and words say what is wrong); B07.3's flip labels follow F17 ('Equal Earth: true sizes, bent shapes').

## Finish (sound, QA, delivery)

- 2026-11-20 (pilot, carries over): Boxed streaming / YouTube-CC style captions.
- 2026-11-21: Music "Investigations" (Kevin MacLeod, CC BY 4.0). REJECTED the other candidates offered. Why: user's pick. The track is shorter than the video (93.5 s vs 117.8 s), so it is cut into six sections hidden inside dead silences, and its ending is never used (sound/sound_design.md).
- 2026-11-21: Score narrates. It has seven dead silences before reveals, a 900 Hz low-pass on both "The price" lines, lifts on 'honest' / 'same area' / 'Equal Earth' / 'honest about size', and in-house impacts and risers on those words. Music sits 16.3 dB under speech (duck_db 13.5). Why: the user's standing sound preferences.
- 2026-11-21: SFX are 79 sampled Kenney CC0 cues, one sound family per meaning (paper = book flips/cloth, coins, gold chime = honest, metal = can, knife = slices, plucks = candidates, error blips = the lie); no procedural tones.
- 2026-11-21 (Gate E round 1): REJECTED "Investigations" as a song. The bed is now a cinematic underscore: Volatile Reaction (the user's pick for the hook), then Movement Proposition, Impact Andante, Interloper and Impact Lento (P2). Why: the user wants "beats that show anticipation", like film cues.
- 2026-11-22 (Gate E round 2): REJECTED both the Kenney game sounds and an 81-cue cinematic palette (shimmers, braams, foley for every prop). Now there are TWO signature sounds, reused identically: impact_whoosh_deep on 9 reveal words and whoosh_deep_air on 8 big moves. Why: the user wants "one or two sound that defines the tone of the video".
- 2026-11-22: The user accepted the signature-sound mix ("good for now"), then asked for a final, designed beat.
- 2026-11-22: Gate E approved. The user saved the three portraits by hand. The cover is the hook's 14 Greenlands in Africa at 12.7 s, titled "Africa = 14 Greenlands" / "so why does your map say otherwise?". The description credits Natural Earth and the three portraits; the beat needs no attribution.
- 2026-11-22: FINAL sound approved: "The clock and the boom" (117 BPM beat stem, sound_bible.md). The user said "Yes, go to Gate E". Gate E itself is still open.
- 2026-11-22 (sound round 5, final): "The clock and the boom" replaces the MacLeod underscore and the move whooshes. It is a 117 BPM beat stem from sampled one-shots (sound/make_beat.py), whose downbeat re-anchors on every reveal word. Signatures: the TICK and the BOOM. It has stops, a count-in, two tape-stops, two filter-downs, and a circular seam. Why: the user approved sound_bible.md and the 5 downloads ("Yes, download and build").
- 2026-11-21: QA fix: common.keep_safe nudges pinned labels inside the side margins and clear of the button rail (candidates, ×1.00, scorecard verdicts, 'a little height', S01's Greenland count). Why: the draft 2 safe-zone sheet had five labels crossing the rail or the frame edge.
- 2026-11-25: Voice changed from edge (Andrew) to Gemini TTS "Sadaltager", whole script in ONE request. REJECTED the edge voice. Why: user: it sounds ugly. No re-render: sound/refit_voice.py fits the new voice to the old word timeline, then `./vid mix honest-map final` and an audio-only remux into deliver/. Edge originals: build/edge_backup/. A later scene re-render would take Gemini's own timings; don't run the refit on top of it.
- 2026-11-26: Voiceover redesigned from scratch (same voice, Sadaltager), sent as ONE request: `sound/voice_design.py` (one part per section, direction in `speech_metadata.style`, <short pause>/<long pause> tags, CAPITALS for stress). The raw take is `sound/voice_take/` (148 s). REJECTED the refit voice (Gemini squeezed onto edge timing). Why: user: "it sounds totally wrong". Words unchanged.
- 2026-11-26: After the take: tempo +3..10 % (pitch unchanged), peak limit, voice lufs -20, pause floors (`/0.3`) and per-beat `HOLD:` in script.md. Final = 720×1280@30 (standing plan). refit_voice.py is obsolete: don't run it on this render. Before: archive/before_voice_v2_2026-11-26/.
- 2026-11-26: Re-rendered (scenes follow the new word times; user asked about audio-only first: beats differ -18..+64 %). Georgia copied from the user's Windows drive (mounted read-only, georgia*.ttf only, unmounted) with their approval.
- 2026-11-26: FINAL v2 in deliver/: 2:17.8, 1080x1920@30, -14.0 LUFS, QA no blockers (WARN B06.2 204 wpm). Added a push-in during the pause before "fourteen", the can lowering over the ball and a band flash on "1772" (new pauses had left them still).
- 2026-11-26: video-review stage E on the first final: FAIL (qa/review_E_voice_v2.md). It exposed a scene-join fault (picture 0.8 s early from S06), now fixed. Not re-run. Open, all in the design approved 2026-11-22 and not changed: B02.1 peel/press look primitive, B03.1 ship small, S06 verdict lettering over land, some labels in the button rail. Only the user can waive or ask for fixes; Gate E for v2 is not approved yet.
- 2026-11-26: Gate E approved for voice v2 (user: "Approve and save"), with the review's open design points left as they are. Saved to ~/Videos/honest-map/ (youtube, instagram, cover, captions, metadata). Nothing posted.
- 2026-11-27: New poster cover APPROVED ("Yes, replace all"): deliver/cover.png = build/thumb/thumb_test.png (board/thumb.py + thumb_letter.py; old: deliver/cover_old.png). vid deliver would overwrite it: copy it back afterwards.
- 2026-11-27: Poster covers are the pipeline standard; this one is board/poster.png ([cover] poster), so vid deliver keeps it. Supersedes the earlier copy-back note. User: "these kinds of posters should be the standard".
