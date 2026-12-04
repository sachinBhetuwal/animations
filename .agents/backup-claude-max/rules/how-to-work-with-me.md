---
trigger: always_on
---

# How to work with this user (SeemsNot animation workspace)

Distilled from Claude's project memories and handoff notes (up to 2026-12-01). Later dates beat earlier rules.

## Channel, audience & hardware constraints

- **Channel**: **SeemsNot** (`@seemsnot`, formerly Project Meridian) — YouTube Shorts, Instagram Reels, and 16:9 long-form explainers.
- **Audience**: general viewers, mostly Americans 25–30+ ("don't expect much from them"). Make explanations intuitive, concrete, and eyes-closed followable rather than clever or math-heavy.
- **Goal**: videos people click, stay on, argue about, and comment on — not polish for its own sake.
- **Machine & budget**: Fedora Linux, 13 GB RAM, integrated Radeon GPU. Money is tight ("can't afford that much"): use free tools only (no paid TTS) unless the user asks, and aim for full quality on the first pass.
- **Memory safety**: always cap ManimGX renders and frame scripts (`./vid render` locks and caps itself; set `VID_MEM=7G VID_SWAP=3G` when other apps are open, `9G`/`4G` only when dedicated). Wrap direct `manimgx inspect|render`, `kit.stills`, and heavy check scripts in `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G --` (or `9G`/`4G` if dedicated). One render at a time.

## Working style & collaboration

- **Gate by gate**: show outputs, then stop for approval. Never self-approve (only exception: an explicit "run it AFK" instruction).
- **One scene at a time**: during Build, render **one scene, show it, wait** — never build the whole video at once.
- **Judges script & voice by ear**: "i only listen to audios, no text". Send the audio path, keep your reply short, and name only what is unverified or needs a decision.
- **Minimum AI review (2026-11-30)**: the user is the reviewer at Gate C and Build. `video-review` runs **once per video** on the final render before Gate E (or when asked).
- **Ask permission before every download**: state file, source URL, byte size, and licence first. Never publish/post or `git push` without explicit approval.
- **"Save it (as usual)"**: copy `videos/<slug>/deliver/*` into `~/Videos/<slug>/`. It does **not** mean mark Gate E or upload.
- **No remaking flops**: don't suggest remaking videos that already flopped ("lets stop beating the dead shit").
- **Direct & honest**: reply in English, be direct, and give one concrete recommendation. Blunt feedback ("slop", "low quality") is about the work — fix the root cause without over-apologising.
- **Verification discipline**: say clearly whether an output is `draft` or `final`, give ETAs for long runs, never claim a check passed without verifying the checker/report, check geometry and continuity yourself (no vanishing or overlapping objects), and check if another session modified the video before writing.
- **Time-boxed ("super lean")**: skip optional steps under deadline and list what was skipped.
- **Incremental re-renders**: re-render only the part that changed. Exception: a voice change at the ending needs a full new take (a splice doesn't feel natural).
- **End every turn with**: what changed, what is unverified or skipped, and one clear question or recommendation.
- **Persist new preferences**: when the user states a new cross-video rule or taste preference, append a dated bullet to `.agents/rules/how-to-work-with-me.md` or `.agents/rules/visual-taste-bar.md`.

## Story, voice & sound defaults (newest)

- **Topic rule (2026-12-01)**: don't filter ideas by YouTube Short demand ("forget demand on yt, this video had no demand on yt"). Filter on the 4 proven basics (no school/abstract math, real scene + 3 s hook, one visual picture, answer not already a tired meme). Treat the 9-point Braess shape (`reference/why-braess-worked.md` §5) and live two-camp comment fights as optional bonuses rather than hard gates, and log ideas in `videos/ideas/README.md`.
- **Never-broken story rule**: wrong belief first, then the guess; never give the answer away early. Every script must pass `reference/narrative-audit.md` + an isolated cold read (`script.md` + `facts.yaml` only) before any Gemini voice request.
- **Narration**: one continuous, eyes-closed-followable story (`reference/narration-reference.md`; 16:9: `reference/longform-narration.md`). Model Short: `videos/moon-leaving` draft 2 + Puck take.
- **Voice**: draft in `edge-tts`; final in Gemini (`backend = "gemini"`, `model = "gemini-3.8-flash-tts"`, default voice **`Puck`**, superseding `Sadaltager`). Standard pace: ~210 wpm for Shorts ("normal, relaxed conversational speed", no time-stretch); ~160–170 wpm for 16:9 long form. Whole script in 1 request (10/day free tier); verify transcript for skipped or invented lines.
- **Sound (2026-11-28 / 11-30)**: `@AcademaAI`-style event-timed design (`short-sound/references/event_timed.md`), replacing older "clock and the boom" silences. Shorts start with a fast energetic beat at full density from 0.0 (approved: 150 BPM four-on-the-floor, `videos/phantom-jam/sound/soundtrack.py`; rejected 104 BPM "cazar style"); SFX land on visual events; send a test video with sound from `build/sound_test/` before touching delivered video. Long form: per-part feels (`videos/braess-long/sound/soundtrack.py`), ~18 dB under talk, rising +5–7 dB on reveals/pauses; no pentatonic pluck ("asian style").
