# SeemsNot reference docs: index (cleaned 2026-12-03)

14 files became 11. Duplicates were merged, stale numbers replaced with current ones, and anything
already built or superseded was removed.

## Which file to open

| File | For | Read at |
|---|---|---|
| `taste.md` | which video is worth making; how it opens and feels | Gates A, B, C: read first |
| `channel-strategy.md` | goal, audience, lanes, topic picking, packaging, learning loop, plan | before any topic |
| `script-craft.md` | how to explain and narrate; measured pace | Gate B |
| `narrative-audit.md` | spoiler, loose-claim and promise check | Gate B, final voice take, Gate C, Gate E |
| `taste-log.md` | numbers per upload; **Studio metric definitions** | after every upload (48 h and 7 d) |
| `why-braess-worked.md` | the one escape: numbers, untested hypotheses, template | when planning a sequel |
| `shorts-playbook.md` | platform signals, research, platform rules, test queue | when a platform question comes up |
| `longform-narration.md` | what changes at 5–10 minutes | long form only |
| `media-mix.md` | which medium does which job | Gate C |
| `manifold3d.md` | building 3D solids in ManimGX | when building solids |

## What was removed or merged

| Old file | What happened |
|---|---|
| `insights.md` | deleted: a pasted chat that printed the same three title patterns three times, plus failed prompts and unverified title lists |
| `titles_and_hooks.md` | merged into `channel-strategy.md` §7 (the three patterns with their nine examples) |
| `narration-reference.md` | merged into `script-craft.md` §5 (per-line breakdown tables dropped: "watch the links") |
| `seemsnot_channel_analysis.md` | numbers moved into `taste-log.md`; plan into `channel-strategy.md` §9; the rest dropped. **It contained an error, see below** |
| `taste.md` | the 28 Nov table of 14 Shorts and Studio table dropped (superseded by `taste-log.md`); duplicate first-3-seconds and idea tables moved to one place |
| `channel-strategy.md` | duplicate "how a video starts / looks / sounds" sections moved into `taste.md` and `script-craft.md`; stale plan updated |
| `shorts-playbook.md` | dropped the 8-video measurement table, the rules section (duplicated strategy and taste), the pipeline-changes log and the superseded notes |
| `manifold3d.md` | dropped the "original proposal" code block (built long ago), the proposal-vs-built table, the smoke-test table |
| `longform-narration.md`, `narrative-audit.md`, `why-braess-worked.md` | trimmed repetition, kept every rule |

## A correction

An earlier analysis (the `seemsnot_channel_analysis.md` file and my reply with the comparison table)
compared Studio's **average % viewed** for the winner (75%) with figures I had calculated as watch
time ÷ views ÷ length for the others (22–57%). They are different metrics: Studio's is over viewers
who **stayed**; mine included everyone who swiped. On Studio's own basis the Moon Short matches
Braess (77% vs 75–77%). So the conclusions "the gap is mid-video retention" and "Shorts need about
55% average viewed to keep expanding" were wrong and are not in these files. What the data does
show: both escapes held 77–82% of the feed, every video under 75% stayed has stalled so far, and
nothing we measure explains why Braess reached 453k and Newton 6.7k. `taste-log.md` §1 now states
the metric definitions so this cannot recur.

## Changes of substance

1. **Pace set to 134–140 wpm** (user decision, 2026-12-03). The old rules said 160–190 wpm
   (Shorts) and 160–170 (long form). Our two best videos ran about 134 and 138; the five faster
   scripts with captions ran 186–207 and did not escape. Applied in `script-craft.md` §6,
   `longform-narration.md`, `channel-strategy.md` §9 and `shorts-playbook.md` §7.
2. **"Newton is our only escape"** (several places) is now "two escapes", with the caveat that no
   cause is proven.
3. **Scoreboard and plan refreshed** with 3 Dec data. A new decision row separates retention
   problems from reach problems.
4. **"Why Braess worked"** is now labelled hypotheses, with one added (proven long-form demand).

## Open items

1. **File references:** `AGENTS.md`, `CLAUDE.md`, `.agents/rules/`, and `.agents/skills/` have
   been updated to `references/*.md` (and `narration-reference.md` → `script-craft.md` §5). Only
   `videos/ideas/README.md` still carries `reference/*.md`.
2. **Tool status** in `media-mix.md` (Remotion not installed) is as of 30 Nov.
3. **Demand figures** in `channel-strategy.md` §5 date from 28 Nov searches.
4. **The "next six" plan** (28 Nov) was replaced by the §9 plan without sign-off.

**Decided 2026-12-03:** Linux is the environment (`manifold3d.md` paths converted); the
ocean-in-games script and the traffic-jam title note were removed from the docs.
