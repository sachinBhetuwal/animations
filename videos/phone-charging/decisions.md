# Decisions: Why phones charge slower the fuller they get

Creative and user decisions made in conversation, which the files don't already record.
**Every session reads this first and appends before it ends.** One line per decision, with its
reason. Newest entries at the bottom of each stage.

Pipeline friction (kit or ManimGX problems, workarounds) goes in `NOTES.md`, not here.

Format: `- YYYY-MM-DD: <decision>. Why: <reason>.`
Rejected options: `- YYYY-MM-DD: REJECTED <option>. Why: <reason>.`

## Story (research, script, voice)
- 2026-11-29: Topic picked by user ("why phones charge slower the fuller they get"). Demand check passed: biggest on-topic Short has 2.42M views ("Why does my phone stop charging at 80%", CarterPCs, https://www.youtube.com/shorts/426WApXmjPE) and adjacent troubleshooting Shorts reach 7.0M, while direct physics explainers sit under 7k—wide-open angle for the physical mechanism.
- 2026-11-29: Gate A approved with Angle 1 (The Last-20% Race & The Crowded Garage). User direction: after the hook, take the viewer on a smooth journey of intuition and light understanding.
- 2026-11-29: REJECTED Angle 2 (100-Watt Brick Test as opener) and Angle 3 (80% Limit setting as opener). Why: Angle 1's 0–80% vs 80–100% race is the cleanest intuitive setup, while the bigger-charger and 80%-limit points work better as moments inside the journey.
- 2026-11-29: Gate B Step 1 (script wording) approved by the user ("i like the narration").
- 2026-11-29: Final voice set to Gemini `Puck` (`gemini-3.8-flash-tts`, fast high-energy YouTube Shorts creator style via `speech_metadata.style` in one request, cut into beats with `sound/voice_take.py`) and updated pipeline rules from `.claude/skills/` adopted (hardest assets first, world-integrated on-screen lettering, key-beat before/after stills `key_<beat>_a/b.png`, `phone_sheet.py`, one-full-review + `accepted.md`, event-timed sound design from frame 0.0, and dedicated poster cover). Why: user instruction.
- 2026-11-29: REJECTED raw 1.0x fast Puck take (`63.8 s`, `269 wpm`: "feels a bit too fast") and 5-part slow conversational Puck take (`107.6 s`, `160 wpm`: "doesn't feel energetic now").
- 2026-11-29: Gate B approved with the high-energy Gemini `Puck` take slowed to `0.84x` tempo (`75.9 s`, `226 wpm`, `sound/voice_take/take.wav`). Why: user picked `0.84` for the balance of high-energy Shorts delivery and comfortable speed.

## Design (shot plan, look-dev, motion preview)
- 2026-11-29: Look "workshop-bench-carbon-garage" (`look.py`): warm oak electronics test bench with dark charcoal technical mat, angled brushed-aluminum smartphone dock, twin inline OLED timer modules (`FIRST 80%` vs `LAST 20%`), and inside the phone's cutaway battery bay, a 6-story × 5-bay graphite carbon parking garage across a porous separator from the cathode wall.
- 2026-11-29: Colour meanings locked across all 5 sections: gold (`#FFC83B`) = lithium ions & stored charge, cyan (`#36D6E7`) = fast-charging current & wide-open bays, crimson (`#FF4B42`) = congestion, slow 80–100% tail & over-current spike fault, silver-white (`#DCE6F2`) = raw lithium metal plating & dendrite spikes, amber (`#FFD23F`) on charcoal = in-world OLED displays & shelf stencils.
- 2026-11-29: World-integrated lettering system (no floating 2D/3D text or pill boxes): phone recessed OLED battery header (`30%` / `80%` / `100%`), twin desktop OLED timer modules (`36 MIN` vs `34 MIN`), charger brick faceplates (`20W FAST` / `100W LAPTOP`), top battery-frame OLED telemetry marquee (`CARBON LAYERS`, `30 OPEN BAYS`, `IONS PARKING`, `4 / 5 FULL`, `METAL SPIKES`, `FLOW: TRICKLE`), and stencil badges (`L1`..`L6`, bays `1`..`5`) on the carbon shelf lips.
- 2026-11-29: Hardest-assets test (`board/review_assets.md`) & Gate C Step 1 review (`board/review_c1.md`) bugs fixed: self-illuminated 3D-shaded golden ion spheres (preventing shelf-shadow olive/brown muddiness), contiguous multi-branched metallic silver dendrite crystals with 3D spark bursts, separator membrane capped below the top telemetry marquee so it never crosses headline text, mitred low-profile shelf lips with elevated camera so all 6 floors (`L1`–`L6`) show their hexagonal lattice and open cyan bays, and smooth cubic-Bézier USB-C + mains power cables.

## Build (scenes)

## Finish (sound, QA, delivery)
