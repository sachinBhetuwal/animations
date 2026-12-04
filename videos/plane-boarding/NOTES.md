# NOTES (friction log)

## Research
- [plan] 2026-11-29: three fact-check subagents in parallel (~2 min each) worked well; one caught that the idea bank's "United WilMA since 2017" style memories are wrong (dropped 2017, back Oct 2023).

## Script
- [env] 2026-11-29: edge-tts returned "No audio was received" once mid read-through (B03.1); a plain re-run worked (beats cached). Retry loop around `./vid readthrough` is enough.

- [missing] 2026-11-29: Puck take is one request for the whole script but not yet cut into beats (videos/braess-paradox/sound/voice_design.py `cut` does that); do it before Build so scene timings follow the take.
- [plan] Gemini takes end ~0.5 s after the last word; players clip it. Pad the review copy.

## Design
- [manimgx] 2026-11-29: EVERY mesh casts sun shadows, unlit ones too (a vertex-coloured sky dome with no material blacked out the sun). Use a partial sky wall placed only behind the view (braess horizon.sky does this), and never point a camera toward the sun's azimuth.
- [manimgx] 2026-11-29: a closed hangar (walls + roof) also killed the sun; moved outdoors. Keep big far meshes unlit (baked) so the shadow map stays tight.
- [missing] 2026-11-29: no glTF loader in kit; videos/plane-boarding/glb.py skins rigged GLBs per frame (clips + extra bone rotations, joint positions for props). Worth moving to kit.
- [env] 2026-11-29: Google Drive pack downloads hit "Quota exceeded"; poly.pizza serves the same Quaternius CC0 models as direct GLB links (static.poly.pizza/<uuid>.glb).
- [plan] 2026-11-29: voice_cut.py reads take.wav, not response.json: the approved take was trimmed after the request, so rebuilding from response.json would undo the trim. Fast takes have beat gaps < 0.12 s: cut at the quietest 5 ms instead.
- [plan] 2026-11-29: phone_sheet shrinks a long caption line to fit; list the caption CHUNK (<= 28 chars) per still, not the whole VO line.

### Gate C step 2 (motion preview), 2026-11-29
- [manimgx] Redrawing 80 people a frame with always_redraw was killed at the 7G cap, then raised "unknown shape" under memory pressure. Fix: rebuild only the people who move (front 12 of each line), and keep one memoised mesh per still state.
- [plan] Partial sky walls: any view that looks the other way (a crane looking back through a lifted roof) needs its own wall (W.sky(270, 50)), or the frame shows black.
- [plan] Two gate-sign textures with different layouts cross-faded into a ghost. The dark state must have the same layout (empty clock panel) and switch in one frame.
