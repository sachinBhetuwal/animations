# Narrative audit: spoilers, loose claims, broken promises

Blocking at Gate B (wording, before any voice request), again on the final voice take, and at Gate
E on everything around the video. Shorts and long form alike.

**Why it exists (braess-long, 2026-11-30).** After every section was approved and the final render
was done, the user caught that the cold open said cutting the string makes the weight rise, which
was the S06 guess. An audit then found a second giveaway ("close that shortcut again" plus barriers
swinging shut on screen, both giving away B05.1), a loose claim (B03.4: a switcher adds one car to
one narrow road, not both), and a chapter named "Close it" in the progress bar. Fixing them after
Gate C meant splicing an approved voice take, editing two scenes and re-rendering. Each would have
cost one line of text at Gate B. The author is the worst reader: you know the ending, so a spoiler
reads as a nice callback. That is why step 5 is a cold read by someone who has not seen the plan.

## 1. Reveal map (the spoiler check)

Write it in the audit file before judging anything. One row for every question asked of the
viewer, every guess it invites, every surprise or turn, and every payoff, number or name that lands
as a reveal.

| # | reveal | asked in | answered in | words or pictures that give it away |
|---|---|---|---|---|
| R1 | cutting the string lifts the weight | B06.4 | B06.5 | rises, higher, float, up, lifts |
| R2 | closing the shortcut fixes it | B05.1 | B05.1 (last line) | close, shut, remove, barrier down |

For each row, search **everything before the "answered in" beat** for its giveaway words and
meanings: VO and bracketed spans; SHOT lines and built scenes (barriers closing, a number already
on a sign, a result glimpsed in a "coming up" tease); section titles (they become chapter names,
visible from second 0); title, cover text, description, pinned comment, captions (Gate E).

**Teasers tease the object or the question, never the outcome.** "I'll show you the same trick in a
weight hanging from two springs" is fine; "where cutting the string makes it float higher" is the
answer. A cold open may show the *setup* of a later scene (scissors at the string), never its
result. Chapter names for a section holding a reveal name the question ("A backwards idea"), not the
answer ("Close it").

## 2. Precision pass (loose claims)

Paraphrase every causal or quantitative sentence into a literal claim about the model on screen,
then check it per unit (per car, per road, per minute, per person): is it true for *each* one, or
only in total, on average, or for most? Watch: always / never / every / both / all / only / the same
/ exactly; comparatives without a reference ("faster" than what?); "doubles" vs "goes up"; words
that drift from `facts.yaml`'s `wording:`. Anything the sim or `checks.py` can confirm, confirm
there: a number on screen must equal the sim's number at that frame.

## 3. Promises and callbacks

Every promise ("by the end you'll see…", "remember the…") is listed with the beat that keeps it; a
promise with no payoff, or a payoff that differs, is a defect. Every callback refers to something
the viewer actually saw and heard, in the same words and colours. The ending introduces no fact the
video never set up.

## 4. Consistency and order

Names, numbers, units and terms are identical everywhere (script, signs in the scene, captions,
description): one term per thing. Every rule is given before it is used and every term before it is
needed; no beat relies on something said only in a NOTE, a SHOT line or the description. The wrong
belief is named and given room before it is broken, and never broken early by accident.

## 5. Cold read (isolated subagent, blocking)

Spawn one fresh `general-purpose` agent. Give it only `script/script.md` (VO, SHOT and section
titles; NOTE lines may be skipped), `research/facts.yaml`, and this file, never your own audit.
Brief:

> You are a first-time viewer and a fact-checker. Read script.md top to bottom once, as the viewer
> would meet it. Build the reveal map (narrative-audit.md §1) from your own reading, then run §1–4.
> For each finding return: beat id, type (spoiler / loose claim / broken promise / inconsistency /
> order), the exact words, why it is a problem (for a spoiler: which later beat it gives away), and
> a fix that keeps the words and timing as close as possible. Return "none found" for a section
> only after checking it. No style or taste notes.

Merge its findings with yours into `build/review/narrative_audit.md`; where you disagree, keep the
finding and write why. Show the user every spoiler and loose claim with a proposed fix; the user
decides each.

## 6. When it runs

| When | What is checked | Extra |
|---|---|---|
| Gate B step 1 (wording) | §1–5 on script.md | blocking before any Gemini request |
| Gate B step 2 (final voice) | the take's word transcript vs script.md | Gemini skips and invents lines; a dropped "not" or added "always" is a §2 defect |
| Any later wording change | §1–4 on the changed beat *and* every beat before it | a fix can create a new spoiler |
| Gate C (shots.yaml) | §1 on SHOT and motion | teaser shots, signs, numbers |
| Gate E (package) | §1 on chapters, title, cover, description, captions | chapter names come from section titles |

The audit file lists the date and which rows it covers. Gate B and E stay open while a spoiler or
loose claim is open, unless the user keeps it on purpose (log it in `decisions.md`).
