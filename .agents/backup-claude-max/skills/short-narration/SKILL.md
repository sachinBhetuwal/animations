---
name: short-narration
description: >-
  Narration for the Shorts pipeline: edge-tts (kit.narrate.EdgeVoice) while drafting, Gemini TTS
  (kit.gemini_voice) once the wording is approved: voice audition, VO/DIR phrase prosody, pauses,
  lexicon respellings, takes, the read-through and the cleanup chain, up to Gate B's final-voice
  approval. Use for "voice", "audition", "re-record a line", "pronunciation", "too fast",
  "read-through", or editing lexicon.yaml / [voice] in project.toml.
---

# Short narration (Gate B)

Code: `kit/narrate.py` (`EdgeVoice`, `Phrase`, `Chain`, lexicon), `kit/script.py` (phrases from
VO/DIR), `kit/cli.py` (readthrough, audition). **I cannot listen to audio** and the user judges
by ear: send the WAV path, keep the reply short, and let the user judge joins, misreads, pronunciation.

## Standard pace (user, 2026-11-29, moon-leaving)

The approved Short standard is `moon-leaving`'s **take 5 as Gemini read it**
(`videos/moon-leaving/sound/audition/Puck/take.wav`: 114 s for 402 script words, about
**210 wpm**). Recipe: Gemini **`Puck`**, one whole-script request with the style in
`videos/moon-leaving/sound/voice_audition.py` ("normal, relaxed conversational speed"), no
time-stretch, then `take_check.py` (no skipped or invented lines). Aim for about **200–215 wpm** by
script words for Shorts (too fast: ~230–250 wpm; too slow: 0.88x / ~185 wpm). For 16:9 long form
(`braess-long`), aim for excited delivery at **~160–170 wpm**, slower on reveals.

## Two stages (user rule, 2026-11-25)

1. **Drafting and refining** (read-throughs, trial renders): edge-tts,
   `[voice] backend = "edge"`. Spend no Gemini requests while wording is open.
2. **Wording approved** (Gate B step 1): switch to Gemini, voice **`Puck`** (superseding `Sadaltager`),
   re-read, and the user approves the final voice (Gate B step 2). Shot timings come from this
   read-through. If the free quota is used up, Gate B stays open until it resets.

```toml
[voice]
backend = "gemini"
voice = "Puck"
model = "gemini-3.8-flash-tts"
```

Run `./vid voice <slug>` **before** `./vid readthrough`: one request per section
(free tier 10/day), and name section IDs to limit it (`./vid voice <slug> S04`). To use a single
request for the whole script, pass all beat texts to one `GeminiVoice.voice_batch` call, or put direction in `speech_metadata.style` (one part per section; see `videos/honest-map/sound/voice_design.py`). Gemini
ignores DIR rate/pitch (pauses still apply) and its timings come from Vosk, so check scenes and
sound cues again after the switch. For wording edits to a finished video, preview in edge first.
Notes on its quirks: `videos/newton-moon/NOTES.md`.

## Gemini request format (conflict noted 2026-11-28)

The newer user-approved method (2026-11-26, memory `gemini-tts-3-8-request-format`) puts direction in
`speech_metadata.style`, reads `text` verbatim and voices the whole script in as few requests as
possible; working example `videos/honest-map/sound/voice_design.py`. `kit/gemini_voice.py`, and so
`vid voice`, still sends the older "DIRECTOR'S NOTES" layout, one request per section. Prefer the
newer method; tell the user before spending requests on the old one (10 a day).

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

## Read-through (Gate B)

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

- No automated transcription check: the user listens at Gate B and again at Gate E.
- Licence: edge-tts has no commercial licence (logged in `assets/LICENSES.md`). Swappable
  backends needing no scene changes: Azure AI Speech free tier, Kokoro-82M. `FAL_KEY`
  (ElevenLabs) is not set up.
