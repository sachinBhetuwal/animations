---
name: short-deliver
description: >-
  Final render and upload package for the Shorts pipeline: `vid render <slug> final`, `vid mix
  <slug> final`, `vid deliver <slug>` → deliver/youtube.mp4 (final-profile fps, CFR),
  instagram.mp4 (30 fps CFR), cover.png, captions.srt, metadata.md, plus QA. Use for "final render",
  "export", "deliver", "upload package", "cover image", "titles/description", or editing [cover]
  / [metadata] in project.toml.
---

# Short deliver (Gate 3: Final)

## Fill `project.toml` first

```toml
[cover]
poster = "board/poster.png"   # approved poster, 1080×1920 (see "Poster cover")

[metadata]
titles = ["…", "…", "…"]     # ≤ 9 words (~50 chars), plain everyday nouns + verb ("Can closing a road make traffic faster?"); ban hype words (secret, bizarre, insane, weird, genius) & meta-words (paradox, effect, law, physics, math, nobody, 99%)
description = """…"""        # sources and music credit are appended automatically
instagram = """…"""
hashtags = ["#math", "#shorts"]
music_credit = '<exact attribution text from assets/LICENSES.md>'
```

`kit/deliver.py` reads `research/facts.yaml`, `research/sources.md` (URLs from the table), and
`assets/LICENSES.md` unconditionally — ensure at least minimal valid files exist before running
`./vid deliver`.

## Poster cover (standard since 2026-11-27; make it before `./vid deliver`)

Covers must attract visitors on the user's website. A video frame with a title is rejected.
Examples the user approved: `deliver/cover.png` of `airplane-lift`, `newton-moon`, `perlin-minecraft`,
`honest-map`, `survivorship-bias`; code: their `board/thumb.py` + `thumb_letter.py`
(start from `videos/airplane-lift/board/`).

1. `board/thumb.py` renders a new plate just for the cover from the video's own assets: one huge
   subject filling most of the frame, one visual puzzle readable without words, a dramatic angle,
   strong light and contrast, one main colour per video. Try a few angles small, render the best
   at 1080×1920. The cover may stage things the video doesn't; sizes the video teaches stay true.
2. `board/thumb_letter.py` adds at most 3–4 big words, lettered to suit the topic (never the
   same style twice), saying more than the title. No subtitle, no boxes. Output
   `build/thumb/thumb_test.png`.
3. Text and subject inside y 240–1680. Look at it (`read_file`) at 180×320 beside the other covers.
4. Show the user. On their yes, copy it to `board/poster.png`.

One render at a time, memory-capped (`MemoryMax=7G -p MemorySwapMax=3G` when other apps are open,
`9G`/`4G` when dedicated). Parallel agents: separate helper scripts, never a shared one.

## Run (one at a time; run the final render in the background)

The final profile renders at 720×1280 @ 30 fps (`[profiles.final]` `size = [720, 1280]`,
`fps = 30`; older videos pin 1080×1920@60). Don't propose 1080p60 finals.
Scenes already rendered in the background during Build are reused (`cached`), so this pass only
renders what changed and stitches.

```bash
# ./vid render applies the cap and lock itself; use VID_MEM=7G VID_SWAP=3G when other apps are open:
VID_MEM=7G VID_SWAP=3G ./vid render <slug> final
./vid mix <slug> final
./vid deliver <slug>
```

Encodes from `build/final/mixed.mp4` (with `[captions] style = "glass"`, from
`captioned.mp4`, which deliver makes itself), upscaled to 1080×1920 (lanczos): H.264 High, CRF 16 slow, yuv420p, `+faststart`, AAC 320k
48 kHz stereo; `fps=` filter → **constant** frame rate (ManimGX writes VFR); `setparams` tags
bt709 primaries/transfer/matrix (ManimGX tags sRGB transfer, which `-color_trc` alone doesn't
override). At 30 fps `instagram.mp4` is a copy of `youtube.mp4` and QA runs once; a video with
another final fps gets two encodes and two reports. Blockers must be none.

## Outputs to check (open them)

- `deliver/youtube.mp4` 1080×1920 at the final fps (30; older videos 60), `instagram.mp4` @30.
- `deliver/cover.png`: a copy of the approved poster (`board/poster.png`). Never edit it by hand:
  change the poster.
- `deliver/captions.srt` (same chunks as the on-screen captions).
- `deliver/metadata.md`: titles with lengths, description + sources + music credit, Instagram
  caption, and the posting checklist (cover, 3:4 crop, credit present, edge-tts licence
  before monetising).

## Hand-off

Give the paths (`videos/<slug>/deliver/youtube.mp4`, or `xdg-open` if requested).
Uploading/posting is the user's to do; never publish on their behalf. Then complete **Gate 3**
(`short-qa`): approval goes into `[gates] E_final` (and `decisions.md` / `NOTES.md` if needed).
If the user says "Save it as usual", copy `videos/<slug>/deliver/*` into `~/Videos/<slug>/`
(this does not mark Gate 3 / `E_final` or post).
