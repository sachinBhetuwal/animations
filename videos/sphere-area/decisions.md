# Decisions: Why a sphere's area is 4πr²

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Pipeline friction goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script)

## Design (storyboard, look-dev, voice, animatic)

## Build (scenes)

- 2026-11-20: Never rescale geometry to fit the frame when the proportion is the point; pull the camera back instead. Why: the shrunken unrolled can hid "2r tall = the ball's diameter".

## Finish (sound, QA, delivery)

- 2026-11-20: Captions in streaming / YouTube-CC style (medium white text on a translucent dark box, a clause per line, balanced breaks), via `CaptionStyle(box=True, …)` in `look.py`. REJECTED big word-pop captions. Why: at Gate E they looked too big.

(Seeded on 2026-11-20 from what was recorded after the pilot; earlier conversation-only decisions were not logged.)
