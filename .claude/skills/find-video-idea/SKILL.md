---
name: find-video-idea
description: >-
  Stage 0 of the Shorts pipeline: find the next SeemsNot video idea with proven search demand,
  scored against the channel's own numbers, before any research or production starts. Use for
  "new video idea", "what should I make next", "find a topic", "is <idea> a good video", "give me
  ideas", or whenever someone is about to start a video without a demand-checked topic. Never
  propose generic ideas from memory alone.
---

# Find the next video idea

Goal: the user spends days on a video only when the topic has **proven demand** and fits
**SeemsNot**. Generic brainstorming is the failure this skill exists to stop.

## 0. Read first (every time)

1. `references/channel-strategy.md`: audience, brand ("seems / not"), lanes, retired lanes,
   §6 picking a topic, §9 plan.
2. `references/taste.md` §3: the score table. `references/taste-log.md`: what our videos did.
3. `videos/ideas/README.md`: **the idea bank**. Made videos with their numbers, searched ideas
   with demand, dropped and rejected ones. Don't re-search an idea searched in the last 30 days
   (reuse its number); never re-propose a made, dropped or rejected one without saying so.

## 1. Gather candidates (aim for 15–25)

Sources, in order:
- Sequels of our winners (taste-log: highest stayed-to-watch and shares). Newton → sky/gravity.
- The pillar lists in `channel-strategy.md` §5 that are not made yet.
- Big Shorts in our lanes: search YouTube Shorts for lane words ("why does the moon", "what if
  you", "paradox", "why doesn't") and harvest questions from 1M+ results.
- Comments on our own videos (Studio → Comments), if the user is signed in.

Each candidate is written as one **seems / not** line. No "seems" → drop it.

## 2. Demand check (the gate; do not skip)

Use the built-in browser (`mcp__Claude_Browser__*`). For each candidate, fetch YouTube search with
the Shorts filter, 2–3 phrasings, from a youtube.com page:

```js
const t = await (await fetch('/results?search_query=' + encodeURIComponent(q) + '&sp=EgIYAQ%253D%253D')).text();
// views: /"accessibilityText":"([^"]{5,120}?), ([\d\.,]+ (?:thousand|million|billion)?\s?views)/g
// ids:   /"reelWatchEndpoint":\{"videoId":"([^"]+)"/g
```

Record the biggest Short (views, title, channel, length, link). Verdict per `channel-strategy.md`
§6: **1M+ go; 100k–1M only if it scores well; under 100k drop** (unless the user explicitly asks
for a test), **except** when a long-form video on the same question has 1M+ (search without the
Shorts filter too: Veritasium, Steve Mould, Up and Atom...). That is an open gap in Shorts: go.
Braess had 7k in Shorts and 16.4M in long form, and got 217k for us in 31 h
(`references/why-braess-worked.md`). Score each survivor against that file's recipe (§5) too. For each survivor, open the top Short's title and first line: what angle did it take?
Ours must differ (opening, picture, or the question asked).

## 3. Score survivors

Taste table (`taste.md` §3: Seems, Unknown answer, Personal, Play, Retell, Frame 0), plus:
- **One picture**: name the single image that makes it click. None → drop.
- **Answer already known?** If the answer is a meme (survivorship planes), drop.
- **Cost**: can it reuse an existing world (Newton farm/sky, braess town)? Note it.
- **Facts risk**: contested science (Mpemba, ice slipperiness) → flag or drop.

## 4. Present a shortlist of 3–5 (short; the user reviews by ear and briefly)

One block per idea:

```
<Title as the viewer's question>
Seems / not: ...
Demand: biggest Short 12M ("<title>", <channel>, 41 s) <link>
Our angle vs theirs: ...
Opening: frame 0 = ...; first line = "..." (≤12 words)
The picture: ...
Score: x/12 · reuses: ... · fact risk: ...
```

Rank them; say which you'd make and why in one line. Also list 3–5 dropped ideas with the reason
(usually the demand number), so the user sees the filter worked.

## 5. Save every search (always, even if the user picks nothing)

Update `videos/ideas/README.md` before ending the turn:
- every searched idea goes in §2 (go/maybe) or §3 (dropped) with biggest Short and date;
- ideas cut for other reasons go in §4 with the reason;
- one line in the Search log: date, phrasings, what changed.
Keep tables sorted by demand. Never delete rows; move them between sections.

## 6. After the user picks

- Move the pick to §1 (status "research"); note who/why in the row.
- Hand off to `short-research` (Gate A). Put the demand number and link in `brief.md`.
- Facts in this skill's output are unchecked: research verifies them.

## What we learned (2026-11-28, the session that built this skill)

- Every Short gets a ~1–2k test batch; only one that holds it escapes. 14 videos, one escape.
- Polish didn't move the floor: a 22 s flat 2D video beat most 3D ones on views.
- The swipe decides it: Newton 81.6% stayed vs 62–70% for the rest; once people stay, most of our
  videos hold 65–75%. So topic + first second matter most.
- A popular question is good (Newton's has 875k elsewhere). A topic whose answer is common
  knowledge is bad (survivorship: 45M elsewhere, our 62% stayed).
- Viewers: men 25–44, US first, 92–99% new. Write for a 30-something on a lunch break.
- Newton is the only video people shared (14). Retellable payoff matters.
- Reading Studio: the user signs in in the built-in browser; open
  `studio.youtube.com/video/<id>/analytics/hub_overview` (stayed to watch) and `.../hub_engagement`
  (avg % viewed, still watching at 0:30, shares). Read only; log in `references/taste-log.md`.

## Don'ts

- No idea without a searched demand number.
- No retired lanes (pure maths concepts, algorithms, map projections, game tech) unless reached
  through an everyday "seems" and the user agrees.
- No date/name/history openers; no "what you were taught is wrong".
- Don't start research or production in this skill.
