# Notes: Why Airplane Wings Really Lift

Pipeline friction log. Tags: `[plan] [missing] [slow] [env] [manimgx]`.

## Voice
- [env] Gemini TTS (gemini-3.8-flash-tts) ad-libbed extra words on first S01 attempt: em-dashes in B01.2 tripped the model into improvising. Fixed by: (1) simplifying B01.2 to plain short questions; (2) adding "Read the transcript exactly as written, word for word, nothing added" to [voice] style in project.toml.
- [env] "boat" clipped in first S03 take; lexicon respelling boat → "bowt" fixed it on re-voice.
- [env] Gemini ignores DIR rate/pitch; B02.1 (252 wpm) and B02.3 (223 wpm) can only be slowed by rewording or added /pause markers — user approved as-is.

## Design (look-dev)
- [manimgx] Fibre smoke is a numpy-painted texture on a flat sheet (fiber.py): flow maps 8 s per wing pose (cached in build\air_*.npz; bump wake.stamp after changing Air._solve), about 2 s a frame to paint at 150 px per unit.
- [slow] Three render users (two asset subagents + main) on one flock made stills wait minutes for the single GPU.
- [env] Do not edit board/all.sh while it runs: bash reads it as it goes and the run failed with exit 2.
- [plan] A uniform smoke field hides a 10-14 deg downwash on stills; fiber focus=1 (dense and calm near the wing, thin elsewhere) makes the physical bend read without exaggerating it.
- [plan] Triangulated flow maps and noise on the stream coordinate made the smoke read as wavy hair; column-wise interpolation of s and tau at full resolution, with noise only along the flow, gives clean filaments.
- [missing] No motion blur in ManimGX: the whip transition is a post step on the rendered MP4 (board/motion.py `whip`, before captions); Build needs the same step at the sky and lake transitions.
- [manimgx] Switching sets inside one Short3D scene (remove all but cam.frame and the caption holder, clear frame updaters, add new lights) works.
- [manimgx] A strong see-through shadow plane behind a smoke sheet turns the strands black (soot look): keep it about 75 % under smoke, full only without.
- [plan] B03.6 at true scale: a 9.35 m cube is 0.85 of the Cessna's span, so a 55 % span leaves room for one cube only; three need a pull-back.

## Build
- [slow] manimgx inspect on a frame-driven scene steps every frame (6 min for S01 in draft), so it is no cheaper than a draft render: extract frames from the draft clip instead, and catch code errors first by calling each beat's frame function without rendering.
- [missing] Whip pans are a post step: kit/build.py now runs a video's scenes/post.py on each rendered clip (new, opt-in by the file existing).
- [env] manimgx inspect does not create the output folder.
- [missing] Stills of single beat moments without a full render: subclass the scene, replace `run` to call the beat function at chosen times and wait 4 frames, grab frame index now+2 (a change made just before a short wait shows one frame late). Much cheaper than re-rendering a 20-min scene to check a fix.
- [manimgx] A dark flat silhouette behind translucent smoke sheets reads as a hole in the smoke; put readable props in front of the sheets.
- [manimgx] Glossy models near the tunnel's warm point lamp bloom badly; keep the model lit and move it along the view ray toward the lens (scale to match), not unlit (reads as a sticker).
- [env] Colour maths past 1.0 wraps round when cast to uint8 (green speckles in a gold dye): clip before casting.
- [manimgx] A spinning glossy propeller blade can flare for a single frame through bloom (cyan flash); check frame-to-frame spikes, or set `cam.bloom = 0` for that set.
- [plan] Repeated full re-reviews after small changes cost a 35-40 min render each round; user rule 2026-11-27: one full review, then check fixes on single frames.
- [slow] Final 720p render of 87.6 s took 2 h 22 min: s01 1296 s, s02 815 s, s03 3622 s, s04 2668 s.

## Sound
- [missing] kit.audiogram needs an existing mix; for spotting a voice-only video, call `render_section` with silent music/sfx stems (done once, qa/audio/voice_S0N_audiogram.png).
- [plan] One subagent did spotting and phase 1 design together (nothing to spot but voice and picture): sound/sound_bible.md, 12.5 min.
- [env] Mixkit's licence page answers scripts with a bot check; terms rest on the 2026-11-21 record in videos/honest-map/assets/LICENSES.md. Open https://mixkit.co/license/ by hand before delivery.
- [missing] kit/mix.py's pre-limiter (ffmpeg alimiter) delays the audio by 144 samples (3 ms), leaving zeros at the start and dropping the end: a looped master can click. Workaround here: both buses dip to zero for 12 ms at the seam (sound/make_beat.py). Not fixed in kit.
- [missing] vid mix has no per-bus effect level or ducking for subject sounds: render them as one ducked stem and feed it as a single sfx cue, with a gain that undoes cue_track's loud-part normalisation.
- [env] kit.audiogram mix groups beats into sections by ID: with the reordered beats the S01 sheet shows no B02.1/B02.2 words (they are on S02's).
- [env] Downloaded Mixkit wind and paper-in-wind files have little above 1 kHz and whistle lines: card them before designing around them.
- [plan] LUFS 'beat under speech' passed (-15.5) while the user heard no beat: it was kick below 200 Hz under a continuous wind bed. Before a preview, check the beat above 200 Hz against any continuous bed (beat at least 3 dB over it; about -14 dB vs speech here).

## QA and delivery
- [missing] Caption chunker breaks only after .,!?;: so a line ending in an em-dash strands the last word ("top—"). deliver_fix.py hand-sets those lines; plain `vid deliver` would bring the bug back.
- [slow] kit.deliver.cover re-renders the whole cover scene (21 min for S01) for one still; deliver_fix.py cuts the plate from the final clip.
- [plan] 2026-11-27: poster covers are now kit standard ([cover] poster), so deliver_fix.py only hand-sets the two caption lines; the cover note above no longer applies.
