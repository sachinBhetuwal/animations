---
name: short-research
description: >-
  Stage 1 of the Shorts pipeline: turn a topic into research/brief.md, a fact-checked
  research/facts.yaml, sources.md and a sympy checks.py, ending at Gate A. Use for "research
  <topic>", "new video about…", "fact-check the claims", "is this claim right", or when a video
  in videos/<slug> has no approved Gate A.
---

# Short research (→ Gate A)

> **No topic yet, or a topic without a vetted angle?** Run the `find-video-idea` skill first (idea bank: `videos/ideas/README.md`; recipe: `reference/why-braess-worked.md` §5 and `reference/channel-strategy.md`).

Example to copy from: `videos/sphere-area/research/` (`brief.md`, `facts.yaml`, `sources.md`, `checks.py`).

## brief.md (sections, in this order)

1. **Audience**: mostly 25+, a general audience (user, 2026-11-28). No heavy thinking: the
   explanation must feel intuitive; longer is fine (`reference/script-craft.md`).
2. **What they already know** (3–4 bullets) and **what they can explain afterwards** (a quote
   they could say to a friend).
3. **Core intuition**: one sentence.
4. **The aha**: one image that fits a 9:16 frame. Tall subjects and top-to-bottom motion suit
   it. If the aha can't be drawn in 9:16, the angle is wrong.
5. **Misconceptions**: table `misconception | how the video handles it`. Include wrong
   attributions (e.g. "Archimedes used this cos θ argument": credit the result, not the method).
6. **Angle options**: 2–3, each with hook line, its list of steps (one idea per section) and the
   estimated length at a comfortable pace (about 150 wpm, pauses included); one recommendation.
   Budget ideas, not seconds: the length follows from the steps (soft range: `short-script`,
   "Length and pacing"). The user chooses the angle in the main conversation. Never pick it for
   them.
7. **Fact status**: one paragraph.

## facts.yaml (every claim spoken or shown)

```yaml
- id: F1
  claim: >-
    Exact statement, as the video will use it.
  sources: [mathworld-hatbox, wiki-sphere-cylinder]   # keys in sources.md
  check: F1            # name of the checks.py line that recomputes it (math claims)
  verified: true       # only with a source actually opened this session
  note: what the video must NOT imply
  wording: "Say 'reportedly' or 'according to Plutarch'"   # history claims
```

- History gets "reportedly" / "according to <source>" unless solidly sourced.
- A claim only needed for an optional line still gets an entry (F6 in the pilot).

## sources.md

Markdown table `| key | source (author, title, site, URL) | used for |`. `./vid deliver` copies
the URLs into the upload description, so every row needs one.

## checks.py (required: `vid qa` runs it and fails on exit 1)

sympy/numeric recomputation of every number and equation, one `PASS/FAIL  <id> …` line each,
`sys.exit(0 if ok else 1)`. Copy the pattern from `videos/sphere-area/research/checks.py`.

```bash
~/.local/share/uv/tools/manimgx/bin/python videos/<slug>/research/checks.py
```

## Fact-checking with subagents

**One** subagent (`invoke_subagent`) for all the claims together (user, 2026-11-30: minimum AI review).
Note: the built-in `research` subagent runs in a read-only sandbox with no network access, so if web
lookups are needed, use `search_web` in the main conversation or delegate to `browser` / `self` as
appropriate. Brief: each claim, its id, the wording the script will use, and "find 1–2 reputable
sources (MathWorld, Wikipedia with its citations, MacTutor, primary texts, textbooks), open them,
return: verdict (true / true-with-caveat / false), source citations with URLs, and the exact safe
wording". Merge their results into `facts.yaml` and `sources.md` yourself; set `verified: true`
only from a returned, opened source.

## Topic check (Gate A)

The topic should arrive from `find-video-idea` with its Braess-shape check and comment-fight notes.
In `brief.md`, under each angle option:

- **Braess shape & comment fight**: common-sense belief, real event/observation, viewer choice, one
  picture, and evidence of a two-camp argument (`reference/why-braess-worked.md` §5). (If Shorts
  demand numbers exist in `videos/ideas/README.md`, cite them as context — not a drop gate.)
- **Score** with the taste table in `reference/taste.md` §3 (Seems, Unknown answer, Personal,
  Play, Retell, Frame 0) and name the one picture that makes it click.
- **Seems / not** line and **send sentence**, backed by `facts.yaml`.
- **Friend test**: would a listener answer the send sentence with "wait, really? why?" or with
  "oh, okay"? Say which.

The score never decides: the user picks.

## Gate A

Show: `brief.md` (angle options + recommendation), `facts.yaml` (all verified), the `checks.py`
output. Ask the user to pick the angle and approve its steps. Then record `A_research = "approved <date>"` in
`project.toml`, the chosen and rejected angles (with reasons) in `decisions.md`, and stop.
Next: `short-script`.
