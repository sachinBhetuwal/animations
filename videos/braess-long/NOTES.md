# Pipeline notes: braess-long

- 2026-11-29: First horizontal (16:9) long-form video. The kit is 9:16 throughout: kit/short.py PROFILES,
  kit/layout.py (frame 8 × 14.22, Shorts UI safe zones), kit/deliver.py (1080×1920, cover size),
  caption placement. A 16:9 mode is needed before Build (Gate C); do not edit the kit for this before
  the user approves the angle.
- Sister video: videos/braess-paradox (the approved 2:13 Short). Its town world, cars, signs and
  verified facts F1-F7 can be reused.
- 2026-11-29: Draft 3 mixes three modes per beat (3D world, 2D flat diagrams, IMAGE photos). Build needs: a 2D diagram layer in 16:9 (map, sums, spring diagram) and an image layer with slow push-ins, alongside the 3D scenes.
- 2026-11-29: kit/short.py now uses a 16:9 video's own [profiles] size for draft and final (9:16 drafts unchanged) and honours [captions] style = "none" (sets VID_NOCAPTIONS; beat logs still give the .srt). kit/layout.py regions, kit/qa.py safe-zone checks and kit/deliver.py (1080×1920, cover) are still 9:16 only: do not run `vid qa`'s safe-zone checks or `vid deliver` on this video until they learn 16:9.
