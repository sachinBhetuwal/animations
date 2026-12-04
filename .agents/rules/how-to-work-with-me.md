

## trigger: always\_on

# How to work with this user (SeemsNot animation workspace)

## Channel, audience & hardware constraints

- **Channel**: **SeemsNot** (`@seemsnot`, ) — YouTube Shorts and 16:9 long-form explainers.

- **Audience**: general viewers, mostly Americans 25–30+ ("don't expect much from them"). Make explanations intuitive, concrete, and eyes-closed followable rather than clever or math-heavy.

- **Goal & monetization strategy (2026-12-03)**: build a real Veritasium-calibre visual STEM channel (**Bucket 3**: everyday phenomenon → wrong gut instinct → deep physics/math law made visible in 3D/2D X-ray animation a camera cannot film) and unlock YPP via **`1,000 subs + 4,000 long-form watch hours in 365 days`** (~53k 16:9 views at $5–$12+ RPM, rather than the rolling 10M/90-day Shorts treadmill). Use **Shorts (1–2/wk, 60–90 s)** as a lean hook lab (`75%+` Stayed target), sub funnel, and `Related Video` bridge into **16:9 flagships (1 every 2–3 wks, 7–10 min)** built on proven hooks or evergreen STEM search, reusing `look.py` and 3D rigs.

- **Machine & budget**: Fedora Linux, 13 GB RAM, integrated Radeon GPU: use free tools only (no paid TTS) unless the user asks, and aim for full quality on the first pass.

- **Memory safety**: always cap ManimGX renders and frame scripts (`./vid render` locks and caps itself; set `VID_MEM=7G VID_SWAP=3G` when other apps are open, `9G`/`4G` only when dedicated). Wrap direct `manimgx inspect|render`, `kit.stills`, and heavy check scripts in `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G --` (or `9G`/`4G` if dedicated). One render at a time.

## Working style & collaboration

- **3-gate AGY Lean flow (2026-12-01; old Claude Max pipeline backed up in `.agents/backup-claude-max/`)**:

  - **Gate 1 (Audio)**: quick fact check + `script.md` + `edge-tts` draft WAV → after wording approval by ear, 1 Gemini `Puck` request → final WAV.

  - **Gate 2 (S01 Hook)**: build `look.py` + `scenes/common.py` + `s01_hook.py` directly (no `shots.yaml`, `lookdev.py` stills, or `motion.py`), inspect, render S01 draft. Once S01 is approved, build remaining scenes in 1–2 batches (inspecting each).

  - **Gate 3 (Final)**: adapt 150 BPM event-timed `soundtrack.py` → `./vid render final` → `./vid mix final` → `./vid deliver` → `./vid qa`.

  - Never self-approve (only exception: an explicit "run it AFK" instruction). Skip `references/narrative-audit.md`, cold-read subagent, parallel QA subagents, and `video-review` subagent unless explicitly asked.

- **Judges script & voice by ear**: "i only listen to audios, no text". Send the audio path to the user no need to listen yourself.

- **Ask permission before every download**: state file, source URL, byte size, and licence first. Never publish/post or `git push` without explicit approval.

- **"Save it (as usual)"**: copy `videos/<slug>/deliver/*` into `~/Videos/<slug>/`. It does **not** mean mark Gate E or upload.

- **Direct & honest**: reply in English, be direct, and give one concrete recommendation. Blunt feedback ("slop", "low quality") is about the work — fix the root cause without over-apologising.

- **Verification discipline**: say clearly whether an output is `draft` or `final`, give ETAs for long runs, never claim a check passed without verifying the checker/report, check geometry and continuity yourself (no vanishing or overlapping objects), and check if another session modified the video before writing.

- **Time-boxed ("super lean")**: skip optional steps under deadline and list what was skipped.

- **Incremental re-renders**: re-render only the part that changed. Exception: a voice change at the ending needs a full new take (a splice doesn't feel natural).

- **End every turn with**: what changed, what is unverified or skipped, and one clear question or recommendation.

- **Prototype first (2026-12-01)**: when building tools/plugins/software, ship a minimal working prototype first and skip formal packaging (`LICENSE`, `README`, boilerplate) until the prototype is proven and approved.

- **Persist new preferences**: when the user states a new cross-video rule or taste preference, append a dated bullet to `.agents/rules/how-to-work-with-me.md` or `.agents/rules/visual-taste-bar.md`.

## Story, voice & sound defaults (newest)

- **Topic & anti-canon STEM rule (2026-12-03, superseding 2026-12-01)**: stay strictly in **two physical STEM lanes** until returning viewers > 10%: (1) **Mechanics, Waves & Fluids** and (2) **Gravity, Space & Physical Systems in Motion** (no politics/maps, medical/abstract stats, mundane consumer settings trivia, school math, or game tech). Never mine `"paradox"` lists or STEM YouTubers' hits (Veritasium, Mould, CGP Grey, Zack D. Films). Go **upstream** (*Flying Circus of Physics*, IYPT problems, top `Physics StackExchange` / `r/askscience` puzzles, unpolished university lecture demos), verify **plain-English autocomplete/search demand**, and **auto-drop** topics already owned by Tier-1 STEM creators or 500k+ animated Shorts (unless expanding one of our own validated Shorts into 16:9). Log every search in `videos/ideas/README.md`.

- **Never-broken story rule**: wrong belief first, then the guess; never give the answer away early. Do a quick self-check that the opening states the belief/mystery and doesn't spoil the answer before spending a Gemini voice request.

- **Narration**: one continuous, eyes-closed-followable story (`references/script-craft.md` §5; 16:9: `references/longform-narration.md`). Model Short: `videos/moon-leaving` draft 2 + Puck take.

- **Voice**: draft in `edge-tts`; final in Gemini (`backend = "gemini"`, `model = "gemini-3.8-flash-tts"`, default voice **`Puck`**, superseding `Sadaltager`). Target pace: **134–140 wpm** (measured on captions with pauses included; `references/script-craft.md` §6) for both Shorts and 16:9 long form, with energy from the voice rather than speed. Whole script in 1 request (10/day free tier); verify transcript for skipped or invented lines.

- **Sound (2026-11-28 / 11-30)**: `@AcademaAI`-style event-timed design (`short-sound/references/event_timed.md`), replacing older "clock and the boom" silences. Shorts start with a fast energetic beat at full density from 0.0 (approved: 150 BPM four-on-the-floor, `videos/phantom-jam/sound/soundtrack.py`; rejected 104 BPM "cazar style"); SFX land on visual events; send a test video with sound from `build/sound_test/` before touching delivered video. Long form: per-part feels (`videos/braess-long/sound/soundtrack.py`), ~18 dB under talk, rising +5–7 dB on reveals/pauses; no pentatonic pluck ("asian style").

- **Intuitive analogies & no object agency (2026-12-01)**: lead explanations with visceral everyday physical analogies a 30-year-old has felt (e.g., pushing an empty plastic bottle underwater, pulling up on shoelaces). Never give agency to inanimate objects (avoid *"the water can't tell"*, *"the bottom/scale feels"*).

- **Natural human voice & no em-dashes in captions (2026-12-02)**: never put em-dashes (`—`, `–`, or `--`) in captions or script VO (use commas or periods instead). Avoid forced mid-sentence ALL-CAPS stress hints in Gemini TTS that punch wrong words; write clean, non-repetitive spoken phrasing so prosody lands naturally like a human speaker, and audit the generated WAV by ear before delivery.

