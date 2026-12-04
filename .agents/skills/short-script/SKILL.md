---
name: short-script
description: >-
  Step 1 of the Shorts pipeline (Gate 1: Audio): write or revise videos/<slug>/script/script.md
  (beats with VO/DIR/SHOT/KEEP/CHECK) and lexicon.yaml, voice and time it, and stop for ear
  approval. Use for "write the script", "revise the script", "change this line", "too long/too
  fast", or editing script.md.
---

# Short script (→ Gate 1: Audio)

`script.md` is the single source of narration, captions, beat timing and QA. Scene code never
contains narration text; it asks for a beat by ID. Parser: `kit/script.py`.
Example: `videos/sphere-area/script/script.md`.

## Format (exact: the parser is regex-based)

```markdown
## S02 · Slice it                               {scene: s02_slices}

### B02.2
VO:   The [band on the ball] / and the [band on the can] / have [the same area].
DIR:  rate -6 | rate -6 | rate -10, pitch -2
SHOT: sphere band (gold) and can band (teal) light up; equal counters tick up together
KEEP: ball, can, slabs, counters
CHECK: F1
```

- Section line: `## S<nn> · <title> {scene: <file stem>}`; the stem must match
  `scenes/sNN_<name>.py`. Beat line: `### B<s>.<n>`.
- `VO:` `/` splits phrases (0.12 s pause); `/0.3` splits with exactly 0.3 s.
- `DIR:` one entry per phrase, separated by `|`; each `rate ±N` (%), `pitch ±N` (Hz),
  `volume ±N`, comma-joined. Relative to the base voice in `project.toml`.
- `[brackets]` = one animation span each; `beat()` requires exactly that many animations.
  One span per visual change (one focus at a time). Brackets don't change the spoken text, so
  adding them after Gate 1 does **not** re-voice; changing words does.
- `TAKE: n` keeps an alternative take in the cache; `NOTE:` is ignored by the parser.
- Inline comments need two spaces before `#`.
- `CHECK:` cites `facts.yaml` ids.
- `MEDIA:` (optional) real media the beat wants: a photo when a person is introduced (never a
  name-only card), a place, an artefact, archive footage: `MEDIA: photo of Ken Perlin (Wikimedia
  Commons, CC BY)`. Decide media here, at Gate 1, so licences are cleared before Gate 2; only freely
  licensed or own material; downloads need the user's OK.

## Craft & structure

Read `references/script-craft.md` before drafting or revising (includes continuous eyes-closed
narration rules in §5, `134–140 wpm` pacing in §6, and `references/longform-narration.md` for
16:9). Opening and order follow `references/shorts-playbook.md` §4–5 and `references/taste.md` §2.
Non-negotiable craft rules:

- **Write the one click sentence** (no numbers, no terms) before writing any beat.
- **Wrong belief / playable mystery first** (≤12 words, finished by ~3 s; no date, name, greeting,
  or "what you were taught is wrong"); never give the answer away before the turn.
- **One everyday stage & earned numbers**: give each rule before it is used, let the viewer choose
  ("so which way would you go?"), answer their next objection, say comparisons in words ("twice the
  cars"), and **never show a total the viewer cannot work out** (paint the parts so the ear/eye does
  one simple sum, e.g. `20 + 45 = 65`).
- **Intuitive physical analogies & no object agency** (`how-to-work-with-me.md`): never write
  *"the water can't tell"* or *"the scale feels"*.
- **Pause ~0.5–0.8 s before the reveal**, payoff slower; name the term, person, and year late (or in
  the description), and end on a reason/twist looping back to frame 0.

## Writing for the ear & captions

- About 6–14 words a sentence, one idea each, concrete before abstract, no parentheticals, and
  **never use em-dashes (`—`, `–`, `--`) in VO or captions** (use commas or periods).
- Write what captions should **show** (`4πr²`, `2πr × 2r`); `script/lexicon.yaml` spells out how to
  speak it (`"4πr²": four pie are squared`). Each whitespace token is one caption word.
- Glass captions (`[captions] style = "glass"`) break at sentences and commas, ≤28 chars per line.

## Length & pacing

- **Length follows one idea** (no rigid target; longer is fine while every beat holds curiosity;
  `vid qa` fails at 3:00). Cut whole ideas only with the user's yes; never trim transitions/pauses.
- Target **134–140 wpm** for Shorts and 16:9 long form (measured on captions with pauses
  included; `references/script-craft.md` §6), slower on reveals (`vid qa` warns above 200 wpm).
- Edge voices race short lines (260–310 wpm at +0 %; pilot base rate `-8`). Slow rushed short lines
  per phrase.
- Estimate before voicing, then get real timing:

```bash
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -c "from kit import script as s; print(s.report(s.parse('videos/<slug>/script/script.md')))"
./vid readthrough <slug>
```

## Gate 1 checklist (Audio)

**Step 1 — Wording (`edge-tts` draft voice):**
- Every beat has `VO`, `SHOT`, `KEEP`; every factual claim matches a verified source/`checks.py`.
- **Author narrative & precision audit (mandatory before any Gemini request; `references/narrative-audit.md` §1–4)**:
  1. **Eyes-closed test**: every sentence hands off to the next; no line needs the screen to make sense.
  2. **Opening & reveal map**: hook words ≤0.5 s, tension/wrong belief by ~3–9 s, and **zero spoilers** in `VO`, `SHOT`, or section titles before the reveal (`braess-long` lesson).
  3. **Precision pass**: every causal or number claim is true *per car / per road / per person*, not only in total.
  4. **Pacing & crowding**: check fastest beats (>200 wpm), any beat carrying two ideas, and confirm a ~0.5–0.8 s pause before the reveal.
  *(Full `build/review/narrative_audit.md` + isolated cold-read subagent is optional unless asked.)*
- Run `./vid readthrough <slug>` and send the per-beat table + `build/readthrough.wav` (give the
  path, or `xdg-open` if requested). Keep text short: the user judges **by ear**.
- Stop for wording approval (`B_script = "wording approved <date>, final voice pending"`).

**Step 2 — Final voice (`short-narration`):**
- Switch `[voice]` to Gemini (`Puck`), send 1 whole-script request (`short-narration`), then run
  `./vid readthrough <slug>` and verify the transcript against `script.md` (no dropped/invented words).
- Show the new per-beat table + final WAV for **Gate 1** approval by ear.
- On approval, record `[gates]` in `project.toml` and move to `manimgx-scene` (S01 Hook → Gate 2)
  plus `short-lookdev` (`look.py`).
