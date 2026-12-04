---
name: short-narration
description: >-
  Narration for the Shorts pipeline: edge-tts (kit.narrate.EdgeVoice) while drafting, Gemini TTS
  (kit.gemini_voice) once the wording is approved: voice audition, VO/DIR phrase prosody, pauses,
  lexicon respellings, takes, the read-through and the cleanup chain, up to Gate 1's final-voice
  approval. Use for "voice", "audition", "re-record a line", "pronunciation", "too fast",
  "read-through", or editing lexicon.yaml / [voice] in project.toml.
---

# Short narration (Gate 1: Audio)

Code: `kit/narrate.py` (`EdgeVoice`, `Phrase`, `Chain`, lexicon), `kit/script.py` (phrases from
VO/DIR), `kit/cli.py` (readthrough, audition). **I cannot listen to audio** and the user judges
by ear: send the WAV path, keep the reply short, and let the user judge joins, misreads, pronunciation.

## Standard pace & style (updated 2026-12-03)

Target **134–140 wpm** for both Shorts and 16:9 long form (measured on captions with pauses
included, energy from the voice rather than speed; `references/script-craft.md` §6). This
replaces the older ~200–215 wpm (`moon-leaving` take 5) and ~160–170 wpm targets. Avoid forced
mid-sentence ALL-CAPS stress hints in Gemini TTS that punch wrong words (`how-to-work-with-me.md`).
Recipe: Gemini **`Puck`**, one whole-script request (`videos/honest-map/sound/voice_design.py` or
`videos/moon-leaving/sound/voice_audition.py`), no time-stretch, then `take_check.py` (no skipped
or invented lines).

## Two stages

1. **Drafting and refining** (read-throughs, trial renders): `edge-tts`
   (`[voice] backend = "edge"`). Spend no Gemini requests while wording is open.
2. **Wording approved** (Gate 1 step 1): switch to Gemini, voice **`Puck`**, re-read, and get
   Gate 1 final-voice approval before building `scenes/`. If the free quota (10/day) is used up,
   wait until it resets.

```toml
[voice]
backend = "gemini"
voice = "Puck"
model = "gemini-3.8-flash-tts"
```

## Gemini request format (prefer 1 whole-script request)

Use the single whole-script request pattern (`speech_metadata.style` + verbatim `text`; working
example `videos/honest-map/sound/voice_design.py`, or `GeminiVoice.voice_batch`), then run
`./vid readthrough <slug>`. `kit/gemini_voice.py` (`./vid voice <slug>`) sends one request per
section using the older layout and consumes the 10/day free quota faster — only use it for
single-section fixes (`./vid voice <slug> S04`) with the user's OK. Gemini ignores DIR rate/pitch
(pauses still apply) and timings come from Vosk (`library/models/vosk-model-small-en-us-0.15`), so
re-check scene/sound cues after switching. Notes on quirks: `videos/newton-moon/NOTES.md`.

## Voice choice (drafting voice)

```bash
./vid audition 0,-10
```

8 voices (Andrew, Brian, Ava, Emma Multilingual, Christopher, Ryan GB, Sonia GB, William AU)
× rates → `library/audition/*.wav` + `index.html` (give path or `xdg-open` if requested).
Existing clips are reused. The user picks in the main conversation; write it to `project.toml`:

```toml
[voice]
backend = "edge"
voice = "en-US-AndrewMultilingualNeural"   # empty = this default
rate = "-8"                                # percent; pilot value
```

## Direction syntax (`script.md`)

- `VO:` `/` = phrase break (own prosody, 0.12 s), `/0.3` = exact pause. `DIR:` one entry per
  phrase split by `|`: `rate +4, pitch -2` (%, Hz), relative to `[voice]`.
- Each phrase is a separate edge request, joined with exact silences; use phrases sparingly:
  the rise into a question, the slow-down at the payoff.
- Punctuation changes edge's intonation and pauses (`?` rises, `.` falls). No tested table yet:
  note what you learn in `NOTES.md`.
- Edge speeds through short lines (260–310 wpm for an 8-word question at +0 %); longer lines
  land at 150–190. Base −8 %; slow short lines per phrase. A rate of −10 only slows ~12 %.
- **Lexicon** `script/lexicon.yaml`: `"4πr²": four pie are squared`, `Archimedes: Arkimeedeez`.
  Captions keep the written form; timings map back. One caption word per written whitespace
  token, so a respelling may be several spoken words. (Also spell numbers in `lexicon.yaml` for Gemini so `inserted_words` doesn't reject valid takes.)
- **Takes**: edge is deterministic; a retake means new wording, punctuation or prosody.
  `TAKE: 2` keeps the old one in the cache for A/B.

## Read-through (Gate 1)

```bash
./vid readthrough <slug>
```

Prints each beat's seconds and spoken wpm, writes `build/readthrough.wav/.json`. Uncached it
takes 3–4 min (~4–5 s per phrase request): **run it in the background** (`WaitMsBeforeAsync: 500` with `NotificationTimeoutSeconds`). edge-tts throttles:
"No audio was received" and hangs are service-side; the kit retries 12× with backoff, a 25 s
timeout and 0.4 s between requests. Don't parallelise requests. The cache
(`scenes/voice/`) is keyed by voice settings + bracket-free text, so later scene renders reuse it.

## Cleanup chain (`Chain`, part of the cache key)

48 kHz; high-pass 80 Hz; presence +2.5 dB at 3.5 kHz; de-ess 6 dB; compression −22 dB / 2.5:1;
internal silences > 0.45 s shortened; voice stem at −16 LUFS, peaks ≤ −1.5 dBFS.

## Voice QA and licence

- No automated transcription check: the user listens at Gate 1 and again at Gate 3.
- Licence: edge-tts has no commercial licence (logged in `assets/LICENSES.md`). Swappable
  backends needing no scene changes: Azure AI Speech free tier, Kokoro-82M. `FAL_KEY`
  (ElevenLabs) is not set up.
