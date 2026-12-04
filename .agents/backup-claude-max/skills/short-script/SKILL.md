---
name: short-script
description: >-
  Stage 2 of the Shorts pipeline: write or revise videos/<slug>/script/script.md (beats with
  VO/DIR/SHOT/KEEP/CHECK) and lexicon.yaml from the approved brief, time it, and take it to Gate
  B. Use for "write the script", "revise the script", "change this line", "too long/too fast",
  or editing script.md.
---

# Short script (→ Gate B)

If `[gates] A_research` is not recorded in the video's `project.toml`, run `short-research` first.

`script.md` is the single source of narration, captions, beat timing and QA. Scene
code never contains narration text; it asks for a beat by ID. Parser: `kit/script.py`.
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
  adding them after Gate B does **not** re-voice; changing words does.
- `TAKE: n` keeps an alternative take in the cache; `NOTE:` is ignored by the parser.
- Inline comments need two spaces before `#`.
- `CHECK:` cites `facts.yaml` ids.
- `MEDIA:` (optional) real media the beat wants: a photo when a person is introduced (never a
  name-only card), a place, an artefact, archive footage: `MEDIA: photo of Ken Perlin (Wikimedia
  Commons, CC BY)`. Decide media here, at Gate B, so licences are found before Gate C; only freely
  licensed or own material; downloads need the user's OK. The storyboard turns each into a
  `media:` entry in `shots.yaml`.

## Intuitive first (user, 2026-11-28)

**Read `reference/script-craft.md` before drafting or revising**: how to make an explanation
intuitive, with a worked example the user praised (braess-paradox draft 3). For continuous
eyes-closed flow read `reference/narration-reference.md` (and `reference/longform-narration.md` for
16:9). The audience is mostly 25+ and general; longer is fine, heavy thinking is not. In short:

- Write the one click sentence (no numbers, no terms) before any beat.
- Carry the idea on one small stage of everyday things that still obeys the maths.
- Say comparisons in words ("twice the cars"); keep only the numbers that carry the payoff.
- Give each rule before it is used, let the viewer choose ("so which way would you go?"), and answer
  their next objection.
- Name the term, the person and the year late, or in the description.
- Never give an answer away before its beat: a cold open or "by the end" line teases the object
  or the question, never the result (`reference/narrative-audit.md`). Any later wording change
  re-runs the audit on that beat and every beat before it.

## Structure for a Short

Opening and order follow `reference/shorts-playbook.md` §5.2–5.3 (researched 2026-11-28, not yet
tested on our numbers).

hook (0–2 s, concrete surprise, the subject already moving) → tension stated by ~3 s (an explicit
question may follow, by ~5 s) → show why the obvious answer tempts, then break it → build-up in the
smallest steps that each feel inevitable, each leading into the next on a "but" or "so" → payoff
late (about 70–90 % through), after a pause (the aha, slower; a formula only if it earns its place) →
one short line worth repeating (the brief's send sentence may instead open the video), looping back
to frame 0 → stop. No intro, logo,
recap or "subscribe".

- The first sentence is the tension: 12 words or fewer, with no date, name, greeting or wind-up
  before it.
- History, names and dates wait until the viewer cares, or go in the description. A place or
  name that is itself the surprise ("New York once closed 42nd Street") belongs in the first line.

## Writing for the ear (and for boxed captions)

- About 6–14 words a sentence, one idea each, concrete before abstract, "this / here / watch" when
  pointing, no parentheticals.
- Write what captions should **show** (`4πr²`, `2πr × 2r`); `script/lexicon.yaml` says how to
  speak it (`"4πr²": four pie are squared`, `Archimedes: Arkimeedeez`). Keys are the written
  token with punctuation stripped. Each whitespace token is one caption word.
- Boxed captions break at sentence ends and commas, ≤ 28 characters a line: commas place the
  line breaks, so punctuate for reading too.
- Facts: wording from `facts.yaml` (`reportedly`, "the can's **side**").

## Length and pacing (user rules, 2026-11-25)

- **No length target.** Soft range 60–120 s (`[video] length_seconds`; narrower only if the user
  asks for it for this video). QA fails at 3:00. Don't pad a shorter script.
- **Budget ideas, not seconds.** The script covers the steps approved at Gate A, one idea per
  section, no arithmetic chains. A looser limit is not room for more material.
- **Write first, time second.** Draft in full, natural sentences with the pauses written in; the
  read-through then says how long it is.
- **Cut whole ideas, never words.** If it runs too long, offer a step or example to drop, say what
  the viewer loses, and wait for the user's yes. Never trim "because", transitions or pauses to
  save time. Keeping every idea and running past the range is also the user's call.
- Pace: current `Puck` standard is **~200–215 wpm** for Shorts (normal, relaxed conversational speed;
  ~160–170 wpm for 16:9 long form), slower on reveals (`vid qa` still uses an older 200 wpm warning threshold).
- Edge voices race short lines (260–310 wpm for an 8-word question at +0 %). The pilot's base
  rate is −8 %; slow rushed short lines per phrase. A DIR rate of −10 only slows a line ~12 %.
- Estimate before voicing:

```bash
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -c "from kit import script as s; print(s.report(s.parse('videos/<slug>/script/script.md')))"
```

- Real timing: `./vid readthrough <slug>` (see `short-narration`;
  3–4 min uncached, run in the background). `vid qa` warns above 200 spoken wpm per beat.

## Gate B checklist

Step 1, wording (draft voice):

- Every beat has `VO`, `SHOT`, `KEEP`; every factual line has `CHECK`.
- Hook words start by 0.5 s; tension stated by ~3 s; question explicit by ~5 s.
- **Opening and ending check**: quote the first sentence (word count, when it ends), name any
  history, date or name that comes before the viewer cares, say how far through the payoff
  lands, and quote the closing line.
- **Rushed-or-crowded check**, shown with the total length and the soft range: the fastest
  beats (every one above 200 wpm), any beat carrying two ideas, and any reveal with no pause
  before it. Propose a fix for each; cuts follow "Length and pacing".
- **Narrative audit (blocking, before any Gemini request)**: run `reference/narrative-audit.md`
  §1–5: the reveal map (no line, SHOT or section title before a reveal gives it away; teasers
  name the question, never the outcome), the precision pass (each causal or number claim true
  per car, per road, per person, not only in total), promises and callbacks, consistency, and
  the cold read by an isolated subagent (`invoke_subagent`). Write `build/review/narrative_audit.md`
  and show the user every spoiler and loose claim with a fix. `braess-long` shipped two spoilers
  and a loose claim past every gate; fixing them after the render cost a voice splice and a full
  re-render.
- Read-through done: show the per-beat table and `build/readthrough.wav` (give the path or
  `xdg-open` if requested).
  The user judges scripts and voices **by ear** ("i only listen to audios, no text"): send the WAV,
  keep the reply short, and note I can't listen to audio myself (user judges joins, misreads, respellings).
- Draft voice chosen (the default, or an audition: `short-narration`) in `[voice]`.
- Stop. On approval record `B_script = "wording approved <date>, final voice pending"`.

Step 2, final voice (`short-narration`, "Two stages"):

- First read `short-narration`, "Standard pace" and "Gemini request format": `vid voice` still sends the old layout.
- Switch `[voice]` to Gemini (`Puck`), run `./vid voice <slug>` (or whole-script request), then `./vid readthrough <slug>`.
- Check the take's word transcript against `script.md` (narrative audit §6: dropped "not",
  added "always", skipped lines).
- Show the new table, total length, WAV and the rushed-or-crowded check again (the final voice
  has its own pace). This is where pacing, pauses, holds and pronunciation are approved by ear. Stop.
- On approval record `B_script = "approved <date>"`, log wording decisions in `decisions.md`.
  Next: `short-storyboard` + `short-lookdev`.
