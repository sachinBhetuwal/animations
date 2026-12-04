---
name: find-video-idea
description: >-
  Stage 0 of the Shorts pipeline: find the next SeemsNot video idea filtered by the proven basics
  (no school math, real scene + 3 s hook, one visual picture, non-meme answer), with Braess shape
  and two-camp comment potential as optional bonuses, scored against the channel's own numbers
  before any research or production starts. Use for "new video idea", "what should I make next",
  "find a topic", "is <idea> a good video", "give me ideas", or whenever someone is about to start
  a video without a vetted topic. Never propose generic ideas from memory alone.
---

# Find the next video idea

Goal: the user spends days on a video only when the topic fits **SeemsNot** and passes the four
proven basics: (1) not school/abstract math, (2) a real scene + 3 s hook, (3) one intuitive visual
picture, and (4) an answer not already a tired meme. Generic brainstorming is the failure this skill
exists to stop.

> **Topic rule update (2026-12-01):**
> - **Don't filter ideas by YouTube Short demand** ("forget demand on yt, this video had no demand on yt"): `braess-paradox` had 7k in Shorts (though 16.4M in long form) and hit 439.6k. Treat YouTube Shorts search as competitive-angle context, **never** a drop gate.
> - **Braess shape & two-camp fights are optional bonuses, not gates:** `braess-paradox` hit 439.6k views with only 37 comments (`0.08/1k`) — watch time and stayed-to-watch drove it, not comment wars. `newton-moon` (`81.9%` stayed, 6x higher sub rate) didn't follow the 9-point Braess checklist either. Never suggest remaking flopped videos ("lets stop beating the dead shit").

## 0. Read first (every time)

1. `reference/why-braess-worked.md` §5 (the winning recipe) and `reference/channel-strategy.md`:
   audience, brand ("seems / not"), pillars, retired lanes, §12 plan.
2. `reference/taste.md` §3: the score table. `reference/taste-log.md`: what our videos did.
3. `videos/ideas/README.md`: **the idea bank**. Made videos with their numbers, searched ideas,
   dropped and rejected ones. Never re-propose a made, dropped or rejected one without saying so.

## 1. Gather candidates (aim for 15–25)

Sources, in order:
- Sequels of our winners (taste-log: highest stayed-to-watch and shares). Newton → sky/gravity.
- The pillar lists in `channel-strategy.md` §5 that are not made yet.
- Big Shorts in our lanes: search YouTube Shorts for lane words ("why does the moon", "what if
  you", "paradox", "why doesn't") and harvest questions from 1M+ results.
- Comments on our own videos (Studio → Comments), if the user is signed in.

Each candidate is written as one **seems / not** line. No "seems" → drop it.

## 2. Angle & competitive check (optional Braess-shape / fight signals)

Optionally note if the idea fits the **Braess shape** (`reference/why-braess-worked.md` §5) or sparks a two-camp comment fight — both are strong **bonuses** for everyday-systems topics, not hard gates (space, astronomy, or architecture topics don't need them):
1. A common-sense belief the viewer holds right now.
2. A real event or everyday observation where that belief failed.
3. The viewer makes the choice on screen before the reveal.
4. One clear picture that makes it click.
5. Optional bonus: a live two-camp fight in comments.

Optionally use the `browser` subagent (`youtube.com`) or `search_web` to inspect existing Shorts and
long-form hits (Veritasium, Steve Mould, Up and Atom...) for **competitive angle**,
NOT as a demand drop gate (even 7k Shorts vs 16.4M long-form is an open Shorts gap: go!). For YouTube
search with the Shorts filter on a `youtube.com` page:

```js
const t = await (await fetch('/results?search_query=' + encodeURIComponent(q) + '&sp=EgIYAQ%253D%253D')).text();
// views: /"accessibilityText":"([^"]{5,120}?), ([\d\.,]+ (?:thousand|million|billion)?\s?views)/g
// ids:   /"reelWatchEndpoint":\{"videoId":"([^"]+)"/g
```

Record any notable existing Short or long-form reference (views, title, channel, link) and check its
title and first line so ours differs (opening, picture, or the question asked). Never drop an idea
solely for low Shorts search numbers.

## 3. Score survivors

Use the taste table (`taste.md` §3: Seems, Unknown answer, Personal, Play, Retell, Frame 0) as a
**diagnostic guide** rather than a strict 12/12 gate (space, astronomy, or architecture ideas
naturally score 1 on `Personal` and can still perform strongly), plus:
- **One picture**: name the single image that makes it click. None → drop.
- **Answer already known?** If the answer is a tired meme (survivorship planes), drop.
- **Cost**: can it reuse an existing world (Newton farm/sky, braess town)? Note it.
- **Facts risk**: contested science (Mpemba, ice slipperiness) → flag or drop.

## 4. Present a shortlist of 3–5 (short; the user reviews by ear and briefly)

One block per idea:

```
<Title as the viewer's question>
Seems / not: ...
Reference / fight: <two-camp comment fight + optional Short/long-form reference & link>
Our angle vs theirs: ...
Opening: frame 0 = ...; first line = "..." (≤12 words)
The picture: ...
Score: x/12 · reuses: ... · fact risk: ...
```

Rank them; say which you'd make and why in one line. Also list 3–5 dropped ideas with the reason,
so the user sees the filter worked.

## 5. Save every search (always, even if the user picks nothing)

Update `videos/ideas/README.md` before ending the turn:
- every evaluated idea goes in §2 (go/maybe) or §3 (dropped) with notes and date;
- ideas cut for other reasons go in §4 with the reason;
- one line in the Search log: date, phrasings, what changed.
Keep tables sorted by score/status. Never delete rows; move them between sections.

## 6. After the user picks

- Move the pick to §1 (status "research"); note who/why in the row.
- Hand off to `short-research` (Gate A). Put the Braess-shape notes and any reference links in `brief.md`.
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
  (avg % viewed, still watching at 0:30, shares). Read only; log in `reference/taste-log.md`.

## Don'ts

- No weak surprise or one-camp lecture ("oh, okay") — drop it even if it has views.
- No remakes of videos that already flopped.
- No retired lanes (pure maths concepts, algorithms, map projections, game tech) unless reached
  through an everyday "seems" and the user agrees.
- No date/name/history openers; no "what you were taught is wrong".
- Don't start research or production in this skill.
