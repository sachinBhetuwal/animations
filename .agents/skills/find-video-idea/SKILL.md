---
name: find-video-idea
description: >-
  Stage 0 of the SeemsNot pipeline: find untouched Bucket-3 STEM video ideas (ordinary everyday
  observation -> wrong gut instinct -> deep physics/math law made visible in 3D/2D X-ray animation)
  by mining upstream physics/STEM sources, verifying plain-English search demand, and auto-dropping
  topics already farmed by Veritasium, Steve Mould, CGP Grey, or big animated Shorts. Evaluates both
  60-90 s Short hook-lab fit and 7-10 min 16:9 flagship expandability toward the 4,000-hour YPP goal.
  Use for "new video idea", "what should I make next", "find a topic", "is <idea> a good video",
  "give me ideas", or whenever someone is about to start a video without a vetted topic.
---

# Find the next video idea (SeemsNot V2)

Goal: spend days animating **only** when a topic sits in **Bucket 3** (`references/channel-strategy.md` §4)
— an everyday sight or sound every 30-year-old knows, where their gut instinct is wrong and a real
physics or math law clicks inside a 3D/2D X-ray toy world a camera could never film — **without**
recycling over-farmed creator canon or stooping to mundane consumer trivia.

> **V2 Strategy Rules (2026-12-03):**
> - **Stay in our 2 tight STEM lanes** (until returning viewers > 10%): **(1) Mechanics, Waves & Fluids**
>   and **(2) Gravity, Space & Physical Systems in Motion**. Drop politics/maps, medical/abstract
>   stats, mundane appliance/settings tips, school math, and game tech.
> - **Never mine `"paradox"` lists or STEM YouTubers' uploads:** searching `"paradox"` or browsing
>   Veritasium / Mould / CGP Grey guarantees creator-farmed canon (phantom jam, widening roads,
>   Monty Hall, survivorship planes). Go **upstream** (§1) and enforce the **Anti-Canon Filter** (§2).
> - **Shorts Lab -> 16:9 Flagship (4,000-hour YPP engine):** Shorts (60-90 s) test hooks for `75%+`
>   Stayed to Watch and funnel viewers via Related Video; proven hooks and evergreen searched STEM
>   questions become 7-10 min 16:9 flagships reusing `look.py` and 3D assets.

## 0. Read first (every time)

1. `references/channel-strategy.md` (§0, §2, §4-§6): Bucket-3 identity, active STEM lanes,
   4,000-hour monetization engine, and anti-canon rules.
2. `references/taste.md` §3 & `references/taste-log.md`: diagnostic score table and what our own
   uploads actually did.
3. `videos/ideas/README.md`: **the idea bank**. Check made, searched, dropped, and rejected rows
   first so you never re-propose a dead or already-made topic without saying so.

## 1. Gather candidates upstream (fetch a real archive page/year first — NEVER brainstorm from LLM memory)

**Hard rule:** Never invent candidates from LLM memory (which always collapses onto recycled internet
canon). Check the Search log at the bottom of `videos/ideas/README.md` to see which archive years/pages
were already mined, then **actually fetch/read a fresh specific year, page, or category** from one or
more of these verified upstream sources before generating candidates (aim for 15–25 raw items):

1. **IYPT Problems Archive (`https://archive.iypt.org/problems/`):** 35+ years × 17 real-world
   tabletop/outdoor physics mysteries per year (pick 1–2 unmined years and read all 17 problems).
2. **IPT Archive (`https://ipt.science/archive`):** university-level sister tournament (moved from
   `iptnet.info`), 17 open physical problems per year plus team slides/reports.
3. **Paul Hewitt's *Next-Time Questions* (`https://www.arborsci.com/` — search `"Next-Time Questions"`,
   or *Conceptual Physics Next-Time Questions* on `https://archive.org/`):** ~150 everyday mechanics,
   gravity, and fluid puzzles with built-in A/B/C wrong-guess traps that only exist as 1990s 2D cartoons.
4. **University Lecture-Demo Catalogs:** **Harvard Natural Sciences Lecture Demonstrations**
   (`https://sciencedemonstrations.fas.harvard.edu/presentations`) and **UMD *Physics Question of the
   Week* (Richard Berg archive)** — grainy tripod demos where the invisible pressure/force vectors
   haven't been animated in 3D.
5. **APS Gallery of Fluid Motion (`https://gfm.aps.org/`):** annual peer-reviewed fluid, droplet,
   bubble, vortex, and wave phenomena with DOIs (goldmine for Lane 1).
6. **Atmospheric Optics (`https://www.atoptics.org.uk/`, Les Cowley) & M. Minnaert's *Light and Color
   in the Outdoors* (`https://archive.org/`):** naked-eye street, shadow, puddle, window, and sky
   illusions solvable by 3D ray/wave geometry.
7. **Physics Stack Exchange (`https://physics.stackexchange.com/questions/tagged/everyday-life?tab=Votes`):**
   **skip page 1** (already farmed) and fetch **pages 3–10** (or combine with `[fluid-dynamics]`,
   `[acoustics]`, `[newtonian-mechanics]`, `[optics]`), looking for 30–100+ vote plain-English questions
   where commenters argue over walls of equations with zero 3D animations.
8. **Jearl Walker's *The Flying Circus of Physics* (`https://archive.org/` Open Library):** 600+
   numbered naked-eye phenomena with primary journal citations, plus **user's own real-life notes**,
   **Studio comments on winners**, or **16:9 expansions** of our Shorts that cleared `75%+` Stayed.

Write each raw candidate as one **seems / not** line plus the **foundational STEM law** underneath
(and note the exact source + year/page it came from):
- No "seems" -> drop (it's a lecture).
- No foundational STEM law (just a consumer setting, product tip, or trivia fact) -> drop (Bucket 2).

## 2. Two-Query Check: Plain-English Search Demand vs. Creator Saturation

Run **two checks** via `search_web` (and optionally the `browser` subagent on `youtube.com`) for
surviving candidates:

### Query A — Plain-English Search Demand (do normal adults ask this?)
Translate the textbook STEM name into the **exact plain-English words** a 30-year-old types (e.g.,
search `"how do noise cancelling headphones block sound"` or `"why do ships pull together"`, **never**
`"destructive acoustic interference"` or `"hydrodynamic bank effect"`):
- Does Google / YouTube autocomplete the plain-English phrasing, or do `Physics.SE` / `r/askscience`
  / `r/explainlikeimfive` threads have strong read/upvote volume?
- Note whether it has **evergreen search pull** (huge bonus for banking 16:9 watch hours 365 days a year).
- Never drop a strong Bucket-3 puzzle solely because *YouTube Shorts* views are low (`braess-paradox`
  had 7k Shorts views and hit 452.9k).

### Query B — Anti-Canon Creator Check (has STEM YouTube already farmed it?)
Search **both** the plain-English question and the technical STEM name on YouTube (long-form + Shorts):

```js
// Optional Shorts search helper on a youtube.com tab:
const t = await (await fetch('/results?search_query=' + encodeURIComponent(q) + '&sp=EgIYAQ%253D%253D')).text();
// views: /"accessibilityText":"([^"]{5,120}?), ([\d\.,]+ (?:thousand|million|billion)?\s?views)/g
// ids:   /"reelWatchEndpoint":\{"videoId":"([^"]+)"/g
```

Classify who owns the top results:
- **AUTO-DROP (Bucket 1 — Creator Canon):** already covered by Veritasium, Steve Mould, CGP Grey,
  MinutePhysics, SmarterEveryDay, Kurzgesagt, Vox, Zack D. Films, AstroKobi, or 2+ animated Shorts
  over 500k views. *(Only exception: expanding one of our own proven Shorts into 16:9, or explicit
  user request.)*
- **GREEN LIGHT (Open STEM Gap):** people search/argue the question, while YouTube's top results are
  only dry professor whiteboards, raw lab/dashcam footage, talking-head trades/surface tips (showing
  *settings* instead of *physics*), or 10-year-old low-visual clips.

## 3. Score survivors on Bucket-3 & Animation Advantage

Use `references/taste.md` §3 (`Seems`, `Unknown answer`, `Personal`, `Play`, `Retell`, `Frame 0`) as
a diagnostic guide, plus four mandatory gates:
1. **Invisible X-ray mechanism:** why *must* this be animated? Name the single wave, force field,
   cutaway, or variable-toggle simulation a real camera cannot film cleanly. None -> drop.
2. **Answer not a tired meme:** if viewers recognize the punchline at frame 0, drop.
3. **Fact & science solidity:** settled physics/math only; flag or drop contested mechanisms
   (Mpemba, ice slipperiness).
4. **Short -> 16:9 Flagship potential:** can a 60-90 s Short test the hook cleanly AND, if it holds
   `75%+` Stayed (or has strong evergreen search), can the same `look.py` + 3D world expand into a
   7-10 min 16:9 video for the 4,000-hour YPP bank?

## 4. Present a shortlist of 3-5 (concise, anti-slop titles)

**Title rule (no LLM clickbait):** Write every candidate title as a literal, conversational question
or broken expectation using **plain everyday nouns + a verb, ≤ 9 words (~50 chars)** (model:
*"Can closing a road make traffic faster?"*). **Ban hype adjectives** (`secret`, `bizarre`, `insane`,
`weird`, `simple`, `actual`, `genius`), **ban meta-words** (`paradox`, `effect`, `law`, `physics`,
`math`, `nobody`, `99%`), and **ban dramatic two-sentence period templates** (*"X did Y. Everyone got Z."*).

One block per idea:

```
<Plain-English Title as the viewer's question (<=9 words, ~50 chars, zero hype words)>
Source: <exact archive + year/page/problem #>
Lane & STEM law: <Lane 1 or 2> · <underlying physics/math law>
Seems / not: ...
Demand & supply gap: <plain-English search/forum signal> vs. <what currently ranks on YouTube + links>
Opening (Short): frame 0 = ...; first line = "..." (<=12 words, playable guess)
The X-ray picture: <the invisible mechanism / knob we toggle in 3D/2D>
16:9 Flagship path: <how it expands to 7-10 min if the Short holds 75%+ Stayed · reusable assets>
Score: x/12 · fact risk: ...
```

Rank them and recommend **one** pick in a single line (noting whether to launch as a 60-90 s Short
test first or go straight to 16:9). Also list **3-5 dropped candidates** (especially any dropped for
creator-canon saturation or Bucket-2 triviality) so the user sees the filter working.

## 5. Save every search (always, even if the user picks nothing)

Update `videos/ideas/README.md` before ending the turn:
- Every evaluated idea goes in §2 (go/maybe) or §3 (dropped) with notes, supply-gap check, and date;
- Ideas cut for canon saturation or retired lanes go in §3/§4 with the reason;
- Add one line in the Search log: date, upstream sources & phrasings checked, what changed.
Keep tables sorted by status/score. Never delete rows; move them between sections.

## 6. After the user picks

- Move the pick to §1 (status `research`), noting format (`Short hook test` or `16:9 flagship`).
- Hand off to Gate 1 / `short-research` (`brief.md`), carrying over the wrong belief, guess question,
  X-ray visual mechanism, and existing reference links.
- Facts in this skill's output are unchecked until research verifies them.

## Studio reference & Don'ts

- Reading Studio (when user is signed in): `studio.youtube.com/video/<id>/analytics/hub_overview`
  (stayed to watch, watch hours) and `.../hub_engagement` (avg % viewed, still watching at 0:30,
  shares). Read only; log in `references/taste-log.md`.
- **Don'ts:**
  - Never brainstorm candidates from LLM memory — always fetch a specific upstream archive year/page first and log which slice was mined in `videos/ideas/README.md`.
  - Never propose Wikipedia paradox canon or remake Veritasium / Mould / CGP Grey hits.
  - Never propose mundane consumer/appliance trivia with no deep STEM law ("explaining any shit").
  - Never remake our own flopped uploads.
  - Never open with a date, name, history lesson, or "what you were taught is wrong".
  - Don't start research or production inside this skill.
