---
name: short-qa
description: >-
  QA and the fix loop for the Shorts pipeline: `vid qa`
  (video/audio/hook/beats/captions/pacing/loop/math checks), safe-zone contact sheets, scene
  seams, plan-vs-render review, issues tied to beat IDs, parallel QA subagents, the phone watch
  checklist and Gate E. Use for "check", "QA", "review the render", "is it ready", "what's wrong
  with…", or reading qa/report.md.
---

# Short QA (stage 6 → Gate E)

## Run

```bash
./vid qa <slug> draft
PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m kit.seams <slug> draft
```

`vid qa <slug> <profile> [video.mp4]` defaults to `build/<profile>/mixed.mp4` (run
`vid mix` first). Writes `qa/report.json`, `qa/report.md`, `qa/frames/safe_<profile>.png`
(beat-end frames with Shorts/Reels UI zones: red hard, orange strict). `vid deliver` also runs it
on the delivered file (`qa/report_youtube.md`; a second `report_instagram.md` only when the
final profile isn't 30 fps and the two uploads differ).

With `[captions] style = "glass"`, `mixed.mp4` has no captions. To see them before delivery:
`./vid captions <slug> <profile>`, then `./vid qa <slug> <profile> videos/<slug>/build/<profile>/captioned.mp4`
for the safe sheet. The captioned file is always 1080×1920, so on `draft` or `final` ignore its
video size failure.

| Check | Fails / warns when |
|---|---|
| video: size, nominal fps (tbr), CFR, < 3:00, h264 yuv420p, bt709 tags | mismatch. CFR and bt709 only *warn* on draft/review: **ManimGX writes VFR** (held frames once; a "30 fps" draft averages ~25) and tags sRGB; delivery fixes both |
| audio: AAC 48 kHz stereo, −14 ±0.5 LUFS, ≤ −1 dBTP, music 16–26 dB under speech | outside |
| hook: first word ≤ 0.5 s, motion by 0.3 s | late start |
| beats: every script beat used exactly once | missing / duplicated |
| captions: every word captioned, ≤ max_words per chunk, band in the hard safe zone | mismatch |
| pacing: ≤ 200 spoken wpm per beat, no silence > 1.5 s | warn |
| video: no black frames, no freeze > 2.5 s | found |
| loop: last frame ≈ first (mean Δ < 6) | jump |
| math: `research/checks.py` exits 0 | a FAIL line |

Seams: last frame of each scene clip vs the next one's first, plus the loop seam →
`qa/seams_<profile>.png` (pilot: joins < 3/255, loop 0.17 at final).

## Reading it (eyes, not just the table)

- Open `qa/report.md`, `qa/frames/safe_<profile>.png`, `qa/seams_<profile>.png` (`read_file`).
- 3D scenes have no automatic layout or safe-zone check: inspect the contact sheet for the hero
  under red zones, the formula outside `TOP`, captions over the subject.
- Plan match: compare the contact sheet with the hero stills and `shots.yaml`.
- Colour: translucent teal over gold turning green; objects visible before their span
  (`TransformFromCopy` / `Indicate` add at beat start).
- Exact frames for a closer look: `manimgx inspect … -t <times>` (on Linux under
  `systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G --` when other apps are open,
  `9G`/`4G` when dedicated) or `python -m kit.stills` (ffmpeg seeking near the end of a ManimGX
  clip can find no frame).

## Subagents (optional, for a full pass)

Independent reviews in parallel (`invoke_subagent`), each writing findings to its own file under `qa/` and
returning pass/fail with beat IDs: (1) plan-vs-render (contact sheet vs hero stills and `shots.yaml`), (2) captions
(`srt` vs `script`, line breaks, orphans), (3) pacing (`build/mix/timeline_<profile>.json`),
(4) math/facts (`checks.py`, script wording vs `facts.yaml`). Anything that renders or grabs frames
uses the GPU: one at a time (on Linux under the memory cap).

## One visual review (the only one, before Gate E)

On the final-profile frames, invoke the `video-review` skill **once** in a fresh isolated subagent
(`invoke_subagent`): `<slug> E videos/<slug>/qa/frames/*.png` → `qa/review_final.md`. Fix its
**BUG** items, check those fixes on single frames (**no second round**). Show it at Gate E with
any **TASTE** points for the user to decide.

## `issues.md` and the fix loop

`qa/issues.md`: one line per issue, `- [ ] B03.1 (s03_why): <what is wrong> → <fix>`, blockers first.
Fix: edit the scene → `./vid render <slug> draft` (only scenes whose imports changed
re-render, and later ones if the changed scene's saved end state changed; `--only s05` for a
quick look; `--force` re-renders all; set `VID_MEM=7G VID_SWAP=3G` with other apps open) → `./vid mix` → `./vid qa`.
A wording change re-voices that beat only (exception: an ending voice change needs a full new take).
Each fix (or batch for one scene) can be its own small session.

## Gate E

Before showing the package, run the narrative audit's Gate E row
(`reference/narrative-audit.md` §6) on the chapter names (= section titles), title, cover text,
description and captions: none may give away a reveal the video asks the viewer to guess. Add
the result to `build/review/narrative_audit.md`.

After `final` + `./vid deliver` (`short-deliver`): give the path to `deliver/youtube.mp4` (or `xdg-open` if requested),
show `qa/report_youtube.md` and the safe sheet, and give the phone checklist:

- Sound on and muted: does the hook land in 2 s? Captions readable muted, never over the subject?
- Any step confusing, any visual early/late against its word?
- Proportions true (nothing rescaled to fit)? Colours as in the hero stills?
- Voice: misreads, odd joins, pronunciation (I can't hear them).
- Loop: does the end flow into the start?

Gate E may take rounds (the pilot's round 2: true-size unroll, boxed captions). Record
`E_final = "approved <date> (round n: …)"`, decisions in `decisions.md`, friction in `NOTES.md`.
