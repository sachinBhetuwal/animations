# Independent visual review

User rule (2026-11-30: "we'll do minimum ai review, we don't have much time"). It replaces the
2026-11-27 rule of one full review per gate and scene.

The reviewer is its own skill, `.agents/skills/video-review/SKILL.md` (runs in an isolated
subagent via `invoke_subagent` with `TypeName: "self"` or a dedicated reviewer type defined via
`define_subagent` with `EnableWriteTools: true`, `EnableSubagentTools: false`, `Model: "pro"` or
`"inherit"`, `Role: "Independent Visual Reviewer"`, and a `Prompt` containing ONLY):

    Read .agents/skills/video-review/SKILL.md and execute it for:
    <slug> <C | build | E> <frame paths or globs> [output .md]

Rules for the author (the one who made the frames):

- **Once per video**, on the final render before Gate E. Otherwise only when the user asks.
- Pass only the slug, stage and frame paths: never your opinion, "this is the approved look",
  the shot plan's reasons, render-cost excuses or an earlier verdict.
- Fix the **BUG** items it finds and check only those fixes on single frames. **No second round.**
- Show the user its **TASTE** points once; they decide.
- Everywhere else the user is the reviewer: look at each frame once for plain bugs and show it.
- `videos/<slug>/accepted.md`: the user's own acceptances, one line each, in their words.
- At each gate the user judges, add a few frames (and a 0.5 s filmstrip for motion) of what they
  approved or rejected to `library/bar/pass/` or `fail/`, with their words in `BAR.md`, so the bar
  follows the user's taste.
- Log creative decisions in `decisions.md`; pipeline friction in `NOTES.md`.
