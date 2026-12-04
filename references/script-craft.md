# Script craft: an explanation a stranger can follow and retell

Read this before drafting or revising any script. It merges the old `script-craft.md` (how braess
draft 4 was built, approved by the user 2026-11-28) and `narration-reference.md` (how big Shorts
narrate, 2026-11-29). Approval is not audience data: nothing here is proven by views yet.

Companions: `taste.md` (what is worth making), `narrative-audit.md` (spoiler and loose-claim
check), `shorts-playbook.md` (platform evidence), the `short-script` skill (file format, gates).
If they disagree about how to explain, the user's words below win.

## Who it is for (user, 2026-11-28)

- Mostly **25+, a general audience**.
- "If we overcomplicate the explanation, people tend to skip." **Longer is fine; heavy thinking is
  not.** Do not shorten by making it denser.
- It has to **feel intuitive**: the viewer should nearly predict each next step.
- The topic is something **a friend would tell another friend out of curiosity**.

## 1. Pick an idea worth retelling

1. Write the send sentence: what one friend would say to another.
2. Test it: would the listener answer **"wait, really? why?"** or "oh, okay"? Drop the second kind.
   Chosen: "New York closed 42nd Street and traffic got better."
3. Cheapest real test before building: the user says the sentence to three or four friends.
4. Familiar things, a guess anyone can make, a surprising answer.

## 2. Check the facts before writing

State only what a source **opened this session** says. A `verified: true` from an earlier session
can rest on a page nobody could open: reopen the one the hook depends on. If it cannot be opened,
narrow the wording and log it in the `facts.yaml` note.

| Tempting line | What was supported | Written |
|---|---|---|
| "closed it for a day" | "temporary closing … for Earth Day" | "once closed", "for Earth Day" |
| "everyone expected chaos" | blogs only, secondhand | cut; "the others should get more crowded" is the viewer's own guess |
| "that's why it happened" | the paradox "has been used to explain" | "it helps explain" |
| the model presented as the city | a four-road model | "watch this little town" |

Numbers in scripts need the same check (open item: the Japanese circle experiment's car counts).

## 3. Turn the mechanism into something the viewer can reason with

1. **Find the one click sentence**, sayable with no numbers or terms. Braess: *the shortcut sends
   every car over both bridges.* If it cannot be written, the script is not ready.
2. **Build one small stage from everyday things**, mapped one-to-one onto the model (road taking
   T/100 minutes = a narrow bridge, "quick when quiet, slow when packed"; a fixed 45 minutes = a long
   wide road; a free link A→B = a shortcut "linking one bridge to the other"; 4,000 drivers =
   "everyone").
3. **Check the picture still obeys the maths.** `checks.py` covers numbers only; check the layout by
   hand. One way is bridge then long road, the other long road then bridge, and the shortcut joins
   the far end of the first bridge to the near end of the second. Draw it differently and the
   explanation is false.
4. **Say comparisons in words** ("a packed bridge is a bit quicker than a long road", "twice the
   cars", "even slower").
5. **Keep only the numbers that carry the payoff, but never show a total the viewer cannot work
   out** (user, after seeing draft 3: "we don't know how we came up with that 65 min time"). Give
   each part its time (road 45; bridge 20 or 40) and each total as one addition, painted on the
   parts themselves (20 + 45 = 65, 40 + 40 = 80).

Draft 2 made the viewer hold 65, 0, 40, 45, 80, 15, 85. Draft 3 held only 65 and 80, with "half" and
"twice" as comparisons; draft 4 restored the visible additions.

## 4. The shape that worked (braess, 2:12, 303 words)

| Job | Line | Time |
|---|---|---|
| Surprise, stated plainly | "New York once closed 42nd Street, and traffic got better." | 0:00 |
| The question | "How can that work?" | 0:05 |
| The viewer's belief, then a doorway | "Close one road, and the others should get more crowded. But watch this little town." | 0:09 |
| Only the rules needed, before they are used | bridge quick or slow; long road constant | 0:15–0:40 |
| Calm start, first number | "…and the trip takes 65 minutes." | about 0:40 |
| The tempting change | "Then the city builds a shortcut…" | 0:42 |
| Viewer chooses | "So which way would you go?" "You'd take the shortcut. And so would everyone else." | 1:07 |
| Turn and click | "But look at the bridges." "Now every driver crosses both." | about 1:13 |
| Consequence and number | each bridge gets twice the cars; "That 65 minute trip (pause) now takes 80." | 1:20–1:30 |
| The objection the viewer is forming | "So why not go back to your old way?… 85 minutes, even slower." | 1:33 |
| Payoff: undo the action | "Now close the shortcut…" back to 65 | 1:51 |
| Name and real world, late and brief | "It's called Braess's Paradox, and it helps explain 42nd Street…" | 2:01 |
| Send line, back to frame 0 | "Sometimes, the cure for traffic is one road less." | 2:11 |

Reusable moves: each step follows from the one before; "you" at the moment of choice (the viewer
makes the mistake); answer "why don't they just…?" as soon as it would occur to someone; the ending
does the opening's verb; the term, the person and the year wait (the year goes in the description);
spoken words, with as little new in each sentence as possible.

## 5. Narration rules (from the Shorts that narrate well)

| Short | Channel | Views | Length | Link |
|---|---|---|---|---|
| What if you jumped into a hole through the Earth? | AstroKobi | 12M | 43 s | https://www.youtube.com/shorts/axIjOvCWic0 |
| The Fastest Way To Board A Plane | Zack D. Films | 9.1M | 35 s | https://www.youtube.com/shorts/c43r9uda3u0 |
| This Is the Fastest Way to Board a Plane | Math Mellow | 1.2M | 64 s | https://www.youtube.com/shorts/-DAaE7MGZjM |
| Brachistochrone curve | Engineering and architecture | 101M | 7 s, no voice | https://www.youtube.com/shorts/H-qNPV4WSsE |

Same-topic copies of the hits sit at 248 to 7.6K views, so topic and title alone do not make the
difference. What the hits share: **one continuous story** where each sentence hands off to the next
("as you fall… as you pass… so…"); **one person or one process followed step by step**; **the rule
first, in one sentence** (Math Mellow: one shared aisle, so one stop makes everyone wait); a
**casual voice** ("well, obviously…", "let's pretend…"); **one number at most**; an ending on a
reason or twist (why airlines never used it; the exact travel time). Math Mellow, the smallest of
the three, piles up numbers in its second half and the captions turn them into mush. Zack D. Films'
writer brief is 65–150 words per script (job posting, read 2026-12-03). The brachistochrone
shows that when the sight is impossible, the picture does the talking.

Rules from here on:
1. **Eyes-closed test.** Read the VO aloud with the screen off. If a line needs the picture
   ("this one", "go", "wait"), rewrite it.
2. **Every sentence hands off to the next** (so, but, then, because, which means, that's why, or
   the same subject). No fragments as beats.
3. **The rule in the first 10 seconds**, said plainly before it is used.
4. **Follow one person.** "You", or one passenger, in order.
5. **Wrong belief first still holds** (`channel-strategy.md` §0); the guess question is one
   sentence, then straight on.
6. **One number** that carries the payoff, said once, unless a total would look pulled from
   nowhere (§3 step 5).
7. **One pause of about 0.5–0.8 s before the reveal**, payoff lines slower; no other dead air.
8. **Length follows one idea.** Longer is allowed (user) but each extra idea must pass the
   eyes-closed test. Cutting an approved idea needs the user's yes.
9. **End on a reason or twist**, not a slogan.

## 6. Pace

**Decided 2026-12-03 (user): 134–140 wpm.** This replaces the earlier 160–190 wpm (Shorts) and
160–170 wpm (long form) targets (user, 2026-11-29: the boarding video's about 240 wpm take was too
fast). Measured pace on our own captions (words ÷
caption end time, so pauses are included):

| Script | Words | Seconds | wpm | Result |
|---|---|---|---|---|
| Moon | 260 | 116 | about 134 | 6.7k; stayed 81.7% |
| Braess | 303 | 131.5 | about 138 | 452.9k engaged; stayed 77.2% |
| Traffic jam | 451 | 145 | about 186 | 1.1k; stayed 72.4% |
| Armour | 183 | 57 | about 193 | 1.7k; stayed 61.9% |
| Finger | 388 | 116 | about 201 | 1,123 in 48 h |
| 99% test | 281 | 82 | about 207 | 1.1k; stayed 52.8% |

The two top performers are the two slowest, and the hit references (150–190 wpm) are 35–45 s
single-idea Shorts. **Target: 134–140 wpm**, with the energy coming from the voice and not the
speed. Log each script's wpm in `taste-log.md` and re-check as videos accumulate. This rests on
seven data points and is not a proven cause (Moon and Braess have the same pace and a 70-fold gap).

Voice notes: Edge draft voice rates do not carry over; Gemini ignores DIR rate and pitch (pauses
still apply), so re-check pace after switching voices and spell numbers in `lexicon.yaml`. Braess's
Gemini take (approved 2026-11-28) measured about 0.8 s for the pause before "now takes 80". Edge
voices race short lines: four- and five-word lines at `rate -22` still read at about 210 wpm.
Captions show digits ("65"); odd names go in `lexicon.yaml`. `vid qa` warns above 200 wpm.

## 7. Before showing it

- Follow it **with eyes closed**: can a first-time listener keep the picture without seeing it?
- Count the numbers and new terms the listener must hold; more than two of either, simplify.
- Read each line as a tired 30-year-old: is any step a sum, a definition or a leap?
- Does every claim match `facts.yaml`, and does every DIR line have one entry per phrase?
- Run `narrative-audit.md`, then the Gate B checklist in `short-script`.

**How to show it:** the user reviews **by ear** ("I only listen to audios"): send the read-through
audio and keep the text short. Say what was left out and what could not be verified, and ask.
Praise is not a gate approval: confirm, then record it.

Commands (Linux, from the workspace root):

```bash
./vid readthrough <slug>
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -c "from kit import script as s; print(s.report(s.parse('videos/<slug>/script/script.md')))"
~/.local/share/uv/tools/manimgx/bin/python videos/<slug>/research/checks.py
```

Keep the previous draft (`script/script_draft<n>.md`) before rewriting. If a fetched PDF cannot be
read, `pdftotext <file> -` reads it. Worked files: `videos/braess-paradox/script/script.md`,
`script_draft2.md`, `research/`, `decisions.md`.
