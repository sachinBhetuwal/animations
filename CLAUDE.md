# Animations workspace

Read `llms.txt` in this folder first: ManimGX's own guide for AI agents (a saved copy of
https://manimgx.academa.ai/llms.txt), with install, scene, inspect/render steps and links to
every docs page (https://manimgx.academa.ai/llms-full.txt has them all in one file).

**Strategy and taste come first:** before picking a topic, writing a script or designing frame 0,
read `references/channel-strategy.md` (audience, lanes, packaging, scoreboard, plan) and
`references/taste.md` (the channel's own numbers and the taste score). Defaults, not a cage.
The one rule never broken (strategy §0): **wrong belief first, then the guess.** Name a belief the
viewer holds right now, let it look right, make them guess, then break it on screen, then the why.
Its twin: **never give the answer away early.** Every script passes `references/narrative-audit.md`
(spoilers, loose claims, broken promises, cold read by an isolated subagent) before any voice request.

## Environment (Fedora Linux)

- ManimGX 0.1.1 is a uv tool on Python 3.14 (`manimgx` in `~/.local/bin`; uv itself is in
  `~/.local/share/uv-boot`), with the kit's deps added via `--with` (numpy scipy vosk pyyaml
  pyloudnorm soundfile edge-tts imageio-ffmpeg pillow sympy manifold3d; reinstall with all of
  them or they are dropped). `./vid ...` runs on that Python; the old `.venv/` (3.15, no ManimGX)
  is only its fallback. For scene scripts use `~/.local/share/uv/tools/manimgx/bin/python`.
- Gemini key: `~/.config/gemini/api_key` (chmod 600), read by `kit/gemini_voice.py`.
- `FAL_KEY` is not set up (fal.ai / ElevenLabs narration never worked). `edge-tts` is installed in
  the ManimGX venv as the free draft voice.
- Gemini TTS works: free tier = 10 requests/day per TTS model, so voice with `./vid voice <slug>`
  (one request per section, or 1 whole-script request) before `./vid readthrough`. Backend:
  `kit/gemini_voice.py`; word timings from Vosk (`library/models/vosk-model-small-en-us-0.15`, no
  PyTorch needed; avoid torch-based tools).
- Swapping a voice without re-rendering: `videos/honest-map/sound/refit_voice.py` lays the new
  voice on the old word timeline, then `./vid mix <slug> final` and remux into `deliver/`.
- Viewing outputs: give the user the file path (or `xdg-open <path>` if requested).

## ManimGX notes from source (0.1.1)

- Frame 14.2 × 8 units. `inspect` writes a storyboard PNG and flags layout problems: look at it.
- `m.ImageMobject(np_array)` shows a numpy RGBA image; swap frames per tick with
  `img.paint = img.paint.but(texture=read_only_uint8_array)` (good for numpy simulations).
- Sound mixes at 48 kHz, AAC-LC 224 kbps/channel. `self.add_sound(path, time_offset=, gain=)`,
  `Sound.duck(db)` dips music under any Speech (fixed 0.15 s / 0.5 s ramps).
- `self.say(script, *anims)`: `[brackets]` mark animation spans, so Eleven v3 audio tags like
  `[curious]` cannot go in the script; wrap the voice to add them. Any callable
  `text -> m.Speech` (frozen dataclass = cache key) works as `voice`; cached in `voice/`.
- `self.add_subcaption(text, duration, offset)`; render writes `.srt` beside the MP4.
