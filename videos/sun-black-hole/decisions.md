# Decisions: sun-black-hole

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`

## Story (research, script, voice)

- 2026-11-30: User's own topic: the Sun turns into a black hole; it sucks nothing, it only pulls; Earth keeps orbiting; we still die. Super short and casual. Open by stating the belief, then break it. Demand: 14M and 7M Shorts (videos/ideas/README.md).
- 2026-11-30: Wording draft 1 liked (user: "i like the narration, casual"). Precision changes made to the user's words: "rotating" to "going around"; distance added beside mass; "every living thing dies" dropped (deep life would hang on); "Say" because the real Sun cannot collapse (note it in the description).

## Design (shot plan, look-dev, motion preview)

- 2026-11-30: Animation must be fun and casual, one gag per line (user: "i want to show newton doing some kinda funny shit when we sya plain old gravity"). Gag plan accepted for stills (user: "Yes, sketch them"): vacuum-cleaner black hole, old Newton, scale and tape, ice cubes.
- 2026-11-30: REJECTED the cartoon gag stills (board/stills.py, sheet.png): "this looks like slop, i still want it to be like veritasium like video, proper 2d visualization and explaination". Casual stays in the voice; the picture is accurate 2D explanation on the beaker-scale notebook page. No faces or mascots.
- 2026-11-30: New direction accepted (user: "yes much better, only one or two hilarious parts/frmaes"): clean diagrams from board/explain.py, plus two gags in board/frames.py: old Newton on "plain old gravity", frozen pair on "we freeze". Storyboard awaiting the user.

- 2026-11-30: Silent motion test of the opening rendered (board/motion.py -> board/motion_hook.mp4, 8.8 s, up to "Nope"; timing estimated, final voice sets it). Awaiting the user.

## Build (scenes)

- 2026-11-30: User approved the opening motion ("Yes, animate all"). Whole video animated silently (board/film.py, estimated timings: sound/estimate_timing.py). Voice held until the user decides audit items 3, 4, 5, 7 (build/review/narrative_audit.md). Then sound/draft_voice.py writes real timings and film.py re-renders.
- 2026-11-30: User: "add voice, but also, change the style of captions for this particular video". Audit picks applied: "Out here, they just pull"; "Same mass, same distance." Kept "like nothing happened" and the instant ice gag.

- 2026-11-30: Captions for THIS video only: notebook style (board/notecaps.py): words inked on the page as spoken, key words highlighter-swiped, chalk on dark. Awaiting the user. Draft voice: edge (sound/draft_voice.py, 30.0 s, -18 LUFS, not mixed). Video: board/film_draft.mp4.

## Finish (sound, QA, delivery)
- 2026-12-01: Sound approved by the user ("Yes, use it"): original synthesised background tune (sound/bg_tune.py, follows the story, ducks 7 dB under speech) plus the Newton cartoon effects (sound/newton_sfx.py -> newton_sfx.wav). Asked for a feel like Proko's intro; that intro was not found or heard, nothing copied. No samples, so no licences or credits. Installed in deliver/youtube.mp4 and instagram.mp4; voice-only originals kept in build/voice_only/. Mix measured -14.2 LUFS, -1.4 dBFS peak; not checked on a phone.
- 2026-12-01 (supersedes the tune entry above): user rejected the tune as "more musical than a bg", then approved the quiet bed with no melody ("Yes, use it"): sound/bg_bed.py -> build/sound_test/with_bg.mp4, with the same Newton effects, about 21 dB under speech. Installed in deliver/youtube.mp4 and instagram.mp4; the tune version stays in build/sound_test/with_music.mp4, voice-only masters in build/voice_only/. Synthesised, so no licences or credits. Measured -14.1 LUFS, -1.9 dBFS peak; not checked on a phone. `vid qa` does not run on this video (no look.py).
