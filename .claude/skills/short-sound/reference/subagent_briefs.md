# Subagent briefs for sound

Copy and fill in each brief. The subagents start fresh, so spell out every path. Shared rules for
all of them:
- Fedora Linux; use paths from workspace root; Python is `~/.local/share/uv/tools/manimgx/bin/python`.
- Edit files with the Edit/Write tools.
- No downloads (list them for the user with HEAD sizes); no renders.
- They judge sound by pictures.

## A. Spotting supervisor (one per half of the video, in parallel)
"You are the sound supervisor for <title> (videos/<slug>). You can't hear: the sound is shown as
pictures."
- **Read:**
  - `qa/audio/SNN_audiogram.png` for your sections (frames 1/s, words, spectrogram, level lanes:
    voice white, music orange, sfx cyan; events: cues, cuts, red = silence, blue = low-pass)
  - `script/script.md`, `board/shots.yaml`, `sound/sound_design.md`
- **Include the user's taste** from short-sound SKILL.md "What the user wants".
- **Judge:**
  - Does the music energy follow the story?
  - Silences: placed right, long enough?
  - Is each cue on its visual event, at the right level?
  - Which big visual moments have no sound?
  - Is anything in 1–4 kHz masking words?
- **Write** `sound/spotting_SXX-SYY.md`:
  - a 5-line verdict
  - per beat, a table: time/word, what's seen, emotion, current sound, verdict, wanted sound
    (category, length, character, level vs voice), music action
  - the top 8 changes
- **Return** under 250 words.

## B. Sound designer (fresh, two phases, kept alive with SendMessage)
- **Phase 1, design:**
  - Research editor technique (start from reference/editor_techniques.md).
  - Read the script, the shots, the spotting sheets, the audiograms, the word timings, the
    cards of on-disk assets, and kit/mix.py (cue_track, automation).
  - Write `sound/sound_bible.md`: research, concept, beat spec, beat map per section, pause
    grammar, loop, implementation plan, download request (HEAD-checked, licence-checked).
  - A proof of concept from on-disk sounds may render into `build/beat/`. Don't run `./vid mix`,
    and don't touch the current mix files.
  - Return the concept, BPM/kit, intro, builds/pauses, signatures, and the downloads with their
    total bytes.
- **Phase 2, build** (after the user approves and Claude downloads):
  - Extract only the samples used; treat archives as data.
  - Render the stem and write the automation and cue TOMLs, then update project.toml [mix].
  - Any kit/mix.py change must be opt-in, so other videos mix as before.
  - Run `./vid mix`, then the audiograms; iterate ≤ 3 rounds against the SKILL checklist.
  - Run `./vid qa`, then update the licences, design and decision notes.
  - Return the numbers, the QA result, deviations from the bible, anything not achieved, and the
    best PNGs.

## C. Sourcing (only when on-disk assets don't cover the design)
- Find candidates per category with direct URLs, HEAD byte sizes and licence quotes (under 15
  words). Allowed licences: see SKILL.md.
- Write `sound/sfx_sources.md`, with ★ picks and the total size.
- No downloads, no bypassing bot protection.
