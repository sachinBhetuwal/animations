# Pipeline friction log: sphere-area pilot

Newest at the bottom. Tags: [plan] wrong assumption in PIPELINE_PLAN, [missing] helper we lacked,
[slow] slow step, [env] machine/environment, [manimgx] engine behaviour.

## Stage 0: setup (2026-11-20)
- [env] `.venv` created from python.org 3.14.10 (`%LOCALAPPDATA%\Programs\Python\Python314`), not
  from the uv tool venv (that one has no pip). Installed: manimgx 0.1.1, edge-tts 7.3.1,
  manifold3d 3.5.5, pyloudnorm, soundfile, scipy, imageio-ffmpeg 0.8.1 (ffmpeg 9.0.2), sympy,
  PyYAML. Took ~1 min. faster-whisper not installed yet (model download needs approval).
- [slow] none so far. GPU smoke test (`lab/smoke_pbr.py`: metallic ball, translucent cylinder,
  studio env + sun with shadows, AgX, SSAO, bloom) at 1080×1920: 4 s of video in 13.6 s at
  30 fps and 8.3 s at 60 fps (the first run includes warm-up). So **60 fps is not more costly
  here**: final = 60 fps is fine. A 60 s Short ≈ 2–3 min of render.
- [manimgx] A translucent `Cylinder` shows a stray flat vertical panel (looks like the seam/OIT
  sorting) in the storyboard. To fix in look-dev (resolution, single-sided can, or a mesh can).
- [manimgx] `cd` inside a PowerShell call changes the session's working directory for later
  calls; always use paths from the project root.

## Stage 1: research
- Gate A approved 2026-11-20 (angle 1, sphere in a can).
- [missing] No `vid new` yet: skeleton made by hand. `research/checks.py` (sympy) stands in for
  `kit.mathx` CHECKs until the kit exists; its IDs are cited from facts.yaml.

## Stage 2: script
- [plan] `m.Word` is not exported at the package top level in 0.1.1: import `Speech, Word` from
  `manimgx.audio.sound`.
- [plan] ManimGX words are whitespace tokens (`\S+`) of the text the voice receives, so a voice
  must return one Word per written token. `EdgeVoice` does that: lexicon respelling per token,
  edge WordBoundary matched back by normalised characters (edge reports "4πr²" as one boundary).
- [plan] Per-phrase prosody cannot travel through `Scene.say(text)`: the voice gets only text.
  Solution: the beat's phrases (word counts + prosody) live in the voice dataclass itself
  (`beat.voice(base)`), which also makes them part of the cache key. Works cleanly.
- [slow] [env] edge-tts sometimes hangs forever on one request (the first read-through stalled
  >3 min on B03.1). Added a 25 s timeout + retries. Each phrase is a separate request: ~4–5 s
  each, ~15 s per beat, so a full read-through is ~3–4 min uncached. Parallel requests would
  help (todo: asyncio.gather per beat, but mind rate limits).
- [env] edge-tts "No audio was received" is intermittent service throttling, not bad
  parameters (the same request fails and then succeeds a minute later). 12 tries with growing
  backoff + 0.4 s between requests got a full read-through and a 16-clip audition through.
- [plan] Edge's neural voices speak short lines very fast (~260–310 wpm for an 8-word question
  at +0%); longer lines land at 150–190. Base rate set to -8%, rushed lines slowed per phrase.
  A `DIR` rate change of -10 points only slows a line ~12%. Read-through: 57.4 s of speech.
- [missing] I cannot listen to audio myself; until faster-whisper is installed, joins, misreads
  and lexicon respellings are only checked by you. (Whisper model ~0.5 GB: ask before fetching.)
- Gate B approved 2026-11-20 (Andrew Multilingual, base rate -8%).

## Stage 3: storyboard + look-dev
- [plan] Safe zones: no official numbers; published guides disagree widely (Shorts bottom
  300–672 px, right rail 96–192 px; Reels top 220–270, bottom 320–672). `kit.layout` uses two
  tiers (hard = organic UI, strict = ad margins). Still to do: measure real screenshots.
- [manimgx] `Scene.frame` is taken (an int): a helper method named `frame` on a Scene breaks.
- [manimgx] Per-word `Text`s arranged with aligned_edge=DOWN don't share a baseline ("up", "why"
  ride high). A chunk is now one `Text`; it has one glyph per non-space char, so word k is a
  glyph slice to recolour.
- [manimgx] Translucent `Cylinder` showed a stray flat panel: replaced by an open-tube `Surface`
  (`kit.three.open_tube`) + rim circles. Clean.
- [manimgx] Transparent bands blend: a gold band seen through a teal glass band turns green.
  Can bands are now a faint fill + bright edge rings. "Emissive" bands = unlit display paint.
- [missing] 3D layout has no inspect checks; `kit.three.pin_to_screen` keeps a 3D subject on a
  2D region by moving the look-at point every tick (orbit-safe).
- [missing] Grabbing an exact still: ffmpeg `select` on a short MP4 came back empty; added
  `kit.stills` (render(frames=sink) → PNG at any time). Will also make the cover.
- [env] PowerShell 5 `Get-Content | Set-Content` re-encodes UTF-8 as ANSI and garbled "4πr²":
  never round-trip source files through PowerShell; use the Edit tool.
- Gate C approved 2026-11-20.

## Stage 4: voice + animatic
- [plan] `kit.short` (Short2D/Short3D + `beat()`) built now rather than in stage 5: the animatic
  needs captions + beat timing anyway, and it is the same code path the final scenes use.
- [manimgx] `Scene.speech` caches voice beside the *scene file*; a scene in board/ would re-voice
  everything (slow, throttled). `kit.short` overrides `speech` to one cache per video.
- [manimgx] `say()` stretches a span to an animation's own run_time if longer (Indicate = 1 s), so
  short beats grow: B01.3 is 2.35 s for 1.8 s of speech. Fine, but QA should compare beat
  length vs speech length.
- [missing] `kit.stills.load_scene` must put the scene file's folder on sys.path (the CLI does).
- Animatic: 540×960, 59.2 s, rendered in 3.2 s from the voice cache. Voice stem -17.6 LUFS,
  true peak -1.4 dBTP before mastering.
- Gate D approved 2026-11-20.

## Stage 5: scenes
- [manimgx] **`TransformFromCopy` and `Indicate` add their mobject when the *beat* starts**, not
  when their delayed span does (say() wraps spans in Succession(Wait, anim)). Only animations
  that start invisible (Create, Write, FadeIn, Grow*) are safe on objects not yet on screen.
  Cost ~3 iterations to spot (gold bar visible during the camera swing). Belongs in the skill.
- [manimgx] **The camera frame's updaters only run if the frame is in the scene.** pin_to_screen
  silently stopped following the orbit; it showed only after a 114° camera swing (2D overlay
  0.5 units off the 3D ball). Fixed: `scene.add(cam.frame)`.
- [manimgx] 2D overlays over a 3D view must be pinned *before* their animation adds them
  (`camera.add_fixed_in_frame_mobjects` without adding), else they lie flat in 3D.
- [manimgx] Translucent colour mixing is the main look hazard: teal side paint over the gold
  ball turns it green (S01, S04, S05). Rule: teal over gold ≤ 0.08 opacity; identity via rims.
- [manimgx] `MathTex("a", "×", "b")` split into args set "2r" high; three MathTex arranged works.
- [manimgx] DecimalNumber counting from 0 grows from its left edge into its neighbour: re-arrange
  the row in an updater.
- [plan] Bracket spans had to be added to 4 beats after Gate D (one focus at a time needs one
  span per visual change). Brackets don't change the spoken text, so no re-voice: the voice
  cache key is the bracket-free text. Good property; keep it.
- [plan] 3D scenes get no inspect layout checks; `vid qa` contact sheets with UI overlays fill
  the gap but need eyes. A projected-bbox safe-zone check for 3D subjects is still missing.
- [missing] kit.seams (scene joins + loop): all joins mean |Δ| < 3/255, loop 0.42.
- [slow] Whole draft (540×960, 60 s) renders in ~60 s; inspect per scene ~10–20 s.

## Stage 6: sound
- [plan] FreePD (the CC0 source in the plan) closed in 2025. Used incompetech (CC BY 4.0):
  attribution required in descriptions, cleared for YouTube + Instagram with credit.
- [plan] loudnorm two-pass fell back to *dynamic* mode (needed gain would break -1 dBTP). Added
  a 4×-oversampled pre-limiter at (-1.6 dB - gain): now linear, -13.9 LUFS / -1.5 dBTP.
- [env] **faster-whisper unusable here**: CTranslate2 4.x crashes on import with an access
  violation (Python 3.14, Windows). Whisper QA is skipped (isolated in a subprocess). Options:
  openai-whisper + PyTorch CPU (~200+ MB, needs your OK) or a 3.13 side venv for QA only.
- [env] The tiny.en model (75 MB) was downloaded to %USERPROFILE%\.cache\huggingface before the
  crash; harmless, deletable.

## Stage 7: QA
- [manimgx] ManimGX writes held frames once (VFR): average fps 25 for a "30 fps" draft;
  seeking a few ms before the end finds no frame. Delivery re-encodes to CFR; QA reads tbr.
- [missing] Delivery: ManimGX tags its stream with the sRGB transfer (iec61966-2-1); `-color_trc
  bt709` alone does not override it. `setparams=...` in the filter chain does. QA now checks all
  three tags (ffmpeg prints a single "bt709" when they agree).
- [missing] `VID_NOCAPTIONS=1` gives clean plates (cover) through the same scene code.

## Stage 8: deliver (2026-11-20)
- youtube.mp4 1080×1920 60 fps CFR, instagram.mp4 30 fps CFR, H.264 High, bt709, faststart,
  AAC 320k; -13.9 LUFS / -1.5 dBTP; loop seam Δ 0.17; QA: no blockers (whisper skipped).
- Final render: ~4 min for 60 s at 1080×1920@60 on the integrated Radeon (s04 the slowest, 69 s).
- Not built yet (not needed by the pilot): the 11 skills, `vid new/status/animatic` commands,
  kit.mathx (Equation/step), kit.motion helpers, kit.meshes/manifold3d (the bands were
  analytic surfaces, so no CSG was needed), measured safe zones, 3D projected-bbox QA.

## Gate E round 1 (your notes, 2026-11-20)
- [plan] Unroll shrank the sheet (k = 0.40) to fit the stage, which broke "2r tall" against the
  ball. Now true size + the camera pulls back (zoom 1 -> 0.40); the ball shrinks with it, so its
  diameter visibly equals the sheet's height. Rule for the skill: **never rescale geometry to
  fit; move the camera.**
- [plan] The plan's caption rule (≥ 48 px, 1–4 pop words, word highlight) was the wrong default
  for you: switched to a "boxed" streaming/YouTube-CC style (kit.look.CaptionStyle(box=True)):
  medium white text on a 62 % black box, a clause per line, balanced breaks (no one-word
  orphans), ≤ 28 characters. Both styles stay in the kit; make boxed the default.
- [manimgx] `font_size` is not pixels: 42 gave ~35 px per character. Caption metrics now come
  from a probe glyph and each line is fitted to the caption band.
