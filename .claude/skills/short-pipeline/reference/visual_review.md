# Independent visual review

User rule (2026-11-30: "we'll do minimum ai review, we dont' have much time"). It replaces the
2026-11-27 rule of one full review per gate and scene.

The reviewer is its own skill, `.claude/skills/video-review/SKILL.md` (isolated agent):

    video-review  <slug> <C | build | E> <frame paths or globs> [output .md]

- **Once per video**, on the final render before Gate E. Otherwise only when the user asks.
- Pass only the slug, stage and frame paths, never your opinion or an earlier verdict.
- Fix the bugs it finds and check only those fixes on single frames. No second round.
- Show the user its taste points once; they decide.
- Everywhere else the user is the reviewer: look at each frame once for plain bugs and show it.
- `videos/<slug>/accepted.md`: the user's own acceptances, one line each, in their words.
