---
name: short-research
description: >-
  Step 1a of the Shorts pipeline (AGY Lean): quick fact check and angle/brief prep before
  writing script.md; full research/brief.md, facts.yaml, sources.md, and sympy checks.py are
  optional unless explicitly requested. Use for "research <topic>", "new video about…",
  "fact-check the claims", or "is this claim right".
---

# Short research (→ `short-script` / Gate 1)

> **No topic yet, or a topic without a vetted angle?** Run `find-video-idea` first (idea bank: `videos/ideas/README.md`; recipe: `references/why-braess-worked.md` §5 and `references/channel-strategy.md`).

In **AGY Lean (default)**, skip the separate Gate A stop and subagent overhead, **never** factual
rigour: open reputable primary/reference sources in this session for every claim, write real URLs
into `research/sources.md` (`./vid deliver` publishes them in the YouTube description), record the
verified claims in `research/facts.yaml`, and write a real `sympy`/numeric `research/checks.py`
whenever the video involves numbers, ratios, geometry, or equations (`kit/qa.py` runs `checks.py`
and fails on exit 1; only purely qualitative videos with zero numbers may use a pass-through script).

Example to copy from (full format): `videos/sphere-area/research/` (`brief.md`, `facts.yaml`, `sources.md`, `checks.py`).

## `brief.md` (short inline or file)

1. **Core belief, guess & one picture**: what the viewer believes now, the guess question, and the
   one 9:16 image that makes it click (`references/script-craft.md`, `references/taste.md` §3).
2. **Angle options**: 2–3 when exploring a new topic, each with hook line, step list (one idea per
   section), and estimated length at **134–140 wpm** (pauses included; `references/script-craft.md` §6).
   Never pick the angle for the user.
3. **Misconceptions & fact status**: any wrong attributions (credit results, not invented methods)
   and only claims verified from sources opened in this session.

## `facts.yaml`, `sources.md`, `checks.py` (minimal in AGY Lean; full when requested)

- `facts.yaml`: YAML list of `{id, claim, sources, verified}` (set `verified: true` only from a
  source opened this session; use `"reportedly"` / `"according to <source>"` for history).
- `sources.md`: Markdown table `| key | source (author, title, site, URL) | used for |` (`./vid deliver` copies URLs into the upload description).
- `checks.py`: `sympy`/numeric recomputation for real maths/number claims (exit 0 on PASS, 1 on FAIL):
  ```bash
  ~/.local/share/uv/tools/manimgx/bin/python videos/<slug>/research/checks.py
  ```

## Optional: fact-checking subagent (only when requested or heavy claims)

If delegating heavy lookups, use **one** subagent (`invoke_subagent`) for all claims together. Note
the built-in `research` subagent has no network access, so use `search_web` in the main session or
`self`/`browser` as appropriate.

- **AGY Lean hand-off**: once the angle and core facts are settled, proceed straight to `short-script` (Gate 1 stops after voicing). Only stop here if the user asked to review angle options first.
