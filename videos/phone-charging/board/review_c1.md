# Independent Visual Review — `phone-charging` (Stage C · Hero & Key-Beat Stills)

**VERDICT: FAIL** — Although the major placeholder blocks and sphere-ceiling clipping from `review_assets.md` were fixed, this set still has blocking geometry/layout bugs: the vertical glass separator post slices directly across the top marquee lettering in all 12 wide anode frames, an unlit translucent grey rectangle floats over the top-left of `key_B02.1_b.png`, flat 2D red discs float at the dendrite tips in `hero_s04.png` / `key_B04.2_b.png`, the charger brick covers the mat's `LI-ION CHARGE BENCH` lettering inside the caption zone, right-edge badges (`L1`–`L6`, `3`) clip off-frame inside the button rail, and the camera elevation hides the top surfaces and open bays of shelves `L4`–`L6`.

---

## 1. Yardstick (from `library/bar/pass/` vs `library/bar/fail/`)

1. **Real, detailed hero and background geometry (`pass/survivorship_t002`, `pass/airlift_lake` vs `fail/newtonmoon_s01_t0.0`)**: Every visible object has clean, non-faceted 3D geometry and deliberate structural junctions; raw 2D discs, unlit floating rectangles, or visible polygon seam creases do not pass.
2. **Zero unintended occlusion or interpenetration (`pass/honestmap_t050`, `pass/survivorship_t005`)**: Props, glass dividers, and bricks never slice across on-screen signs, labels, or adjacent structural beams.
3. **Consistent surface detail across the whole hero (`pass/perlin_t130`, `pass/honestmap_t015`)**: When a stacked 3D prop carries the explanation (like the 3 stacked terrain slabs in `pass/perlin_t130`), the camera pitch shows the top surface, texture, and data markers clearly on every layer—not just the bottom half.
4. **Directional lighting, contact shadows, and depth (`pass/perlin_t100`, `pass/honestmap_t065`)**: Clear key lighting grounds every object with contact shadows and separates foreground props from background surfaces.
5. **Full-frame designed environment (`pass/honestmap_t015`, `pass/airlift_dense_air` vs `fail/newtonmoon_s01_t5.9`)**: The environment fills the 9:16 stage purposefully without leaving an empty flat gradient band across the top quarter of the frame.
6. **Unobstructed world-integrated lettering (`pass/perlin_t130`, `pass/honestmap_t065`, `pass/airlift_air_cubes`)**: All signs, numbers, and stencils built into the 3D world are 100% legible, never covered by another prop, and never clipped by the screen border.
7. **9:16 phone composition & safe zones (`pass/perlin_t000`, `pass/survivorship_t002`)**: Important readouts, badges, and props stay out of the bottom ~30% caption band, the top ~10% UI band, and the right-hand button rail (`safe_heroes.png`).

---

## 2. Frame Scores (1–5) & Closest Library Frames

*(Motion score `-` is omitted for individual stills; `key_<beat>_a/b` pairs are scored as stills below.)*

| Frame | Models | Surfaces | Light & Depth | Environment | Explanatory Objects | Motion | Phone Comp | Closest `pass/` frame | Closest `fail/` frame |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `hero_s01.png` (`key_B01.1_b`) | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` (angled overhead workbench setup) | `newtonmoon_s01_t0.0.png` (empty flat gradient wall across top 23%; charger brick occluding `LI-ION` mat text; chopped cable stub) |
| `hero_s02.png` (`key_B02.3_b`) | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` (stacked 3D layers with colour-coded state) | `newtonmoon_s01_t4.9.png` (glass post slicing through `IONS PARKING` sign; `L4`–`L6` top lattice invisible; spheres on `L6` buried behind fascia) |
| `hero_s03.png` (`key_B03.3_a`) | 4 | 4 | 4 | 4 | 4 | - | 2 | `perlin_t095.png` (close-up on 3D grid structure) | `newtonmoon_s01_t0.0.png` (`L4`–`L6` badges on right edge sliced in half at `x = 100%` inside button rail; `L5`–`L6` spheres half-hidden by shelf rim) |
| `hero_s04.png` (`key_B04.2_b`) | 2 | 4 | 4 | 4 | 3 | - | 3 | `survivorship_t008.png` (physical hazard on hero structure) | `newtonmoon_s01_t0.0.png` (two flat unshaded 2D red discs floating at left spike tips on `L3`/`L4`; badge `3` clipped at right edge; spike bases intersecting shelf corners) |
| `hero_s05.png` (`key_B05.1_b`) | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` (stacked 3D layers) | `newtonmoon_s01_t4.9.png` (glass post slicing across `96% - SEATED` sign; `L4`–`L6` top lattice hidden; marquee in top red zone) |
| `key_B01.1_a.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (charger occluding `LI-ION` mat stencil; empty top wall band; chopped cable stub) |
| `key_B01.2_a.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (same workbench defects: occluded mat stencil, empty top wall, cable stub) |
| `key_B01.2_b.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (same workbench defects) |
| `key_B02.1_a.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (`100W` brick covering `LI-ION CH` on mat stencil; empty top wall; cable stub) |
| `key_B02.1_b.png` | 2 | 3 | 3 | 3 | 2 | - | 2 | `honestmap_t050.png` (translucent glass prop over hero) | `newtonmoon_s01_t0.0.png` (unlit flat grey translucent rectangle floating over upper-left of phone & wall, clipped at `x = 0`) |
| `key_B02.2_a.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing through `CARBON LAYERS`; `L4`–`L6` top surfaces & bays invisible; bottom mat text clipped) |
| `key_B02.2_b.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing through `30 OPEN BAYS`; `L5`–`L6` show 0 open bays due to camera angle) |
| `key_B02.3_a.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing through `LITHIUM IONS`; `L5`–`L6` bays hidden) |
| `key_B03.1_a.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing across `WIDE OPEN`; `L5` sphere half-hidden behind shelf fascia) |
| `key_B03.1_b.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing across `FRONT ROW SNAP`; `L5`–`L6` spheres half-buried behind shelf fascia) |
| `key_B03.2_a.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing across `FILLING FAST`; `L5`–`L6` spheres half-buried) |
| `key_B03.2_b.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post overlapping `4 / 5 FULL` marquee; `L5`–`L6` spheres half-buried) |
| `key_B03.3_b.png` | 4 | 4 | 4 | 4 | 4 | - | 2 | `perlin_t095.png` | `newtonmoon_s01_t0.0.png` (right-edge `L1`–`L6` badges sliced in half at `x = 100%`) |
| `key_B04.1_a.png` | 4 | 4 | 4 | 4 | 4 | - | 3 | `perlin_t095.png` | `newtonmoon_s01_t0.0.png` (slot badge `3` and 4th ion column clipped at right border `x = 100%`) |
| `key_B04.1_b.png` | 4 | 4 | 4 | 4 | 4 | - | 3 | `perlin_t095.png` | `newtonmoon_s01_t0.0.png` (slot badge `3` and 4th ion column clipped at right border `x = 100%`) |
| `key_B04.2_a.png` | 3 | 4 | 4 | 4 | 4 | - | 3 | `survivorship_t008.png` | `newtonmoon_s01_t0.0.png` (emerging spike bases intersecting shelf corners; badge `3` clipped at right border) |
| `key_B05.1_a.png` | 4 | 4 | 4 | 4 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (glass post slicing across `FLOW: TRICKLE`; `L5`–`L6` spheres half-buried) |
| `key_B05.2_a.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (charger covering `LI-ION` mat text; empty top wall; cable stub) |
| `key_B05.2_b.png` | 3 | 4 | 4 | 3 | 4 | - | 3 | `honestmap_t015.png` | `newtonmoon_s01_t0.0.png` (charger covering `LI-ION` mat text; empty top wall; cable stub) |
| `safe_heroes.png` / `hero_sheet.png` | 3 | 4 | 4 | 3 | 3 | - | 2 | `perlin_t130.png` | `newtonmoon_s01_t4.9.png` (shows top marquee in top red unsafe zone, right badges in button rail, and mat text under caption pill) |

---

## 3. Bugs (Worst First — Must Fix)

1. **All 12 wide anode frames (`hero_s02`, `hero_s05`, `key_B02.2_a/b`, `key_B02.3_a/b`, `key_B03.1_a/b`, `key_B03.2_a/b`, `key_B05.1_a/b`) — Vertical glass separator post pokes up through the top marquee sign and blocks the headline text (Explanatory Objects: 3, Phone Comp: 2)**
   - **Where:** Top-left (`x = 5..18%, y = 4..16%`) of every wide anode frame.
   - **Falls short of:** `pass/perlin_t130.png`, `pass/honestmap_t065.png`, and `pass/airlift_air_cubes.png` (unobstructed, legible world lettering inside safe margins).
   - **What's wrong:** The vertical translucent separator glass column extends above shelf `L6` and cuts straight across the front of the top marquee display, slicing through the first letters of every headline (`CARBON` → `CA|RBON`, `30 OPEN BAYS` → `3|0 OPEN BAYS`, `LITHIUM` → `L|THIUM`, `IONS` → `I|NS`, `WIDE` → `|WIDE`, `FRONT` → `F|ONT`, `FILLING` → `F|ILLING`, `FLOW:` → `F|OW:`, `96%` → `|6%`). In addition, the left edge of the marquee housing is clipped at `x = 0`, and `safe_heroes.png` shows the entire marquee sitting inside the top 10% unsafe red band.
   - **Concrete fix:** Cap the top of the vertical separator glass slab at the underside of the marquee housing (`y ≈ 17%`, flush with the top of the shelf bay) so it never crosses in front of the marquee screen, and shift the marquee sign slightly right and down (or pull the camera slightly back) so the entire marquee bezel and text sit cleanly inside `x ≥ 6%` and below the top 10% unsafe zone.

2. **`key_B02.1_b.png` — Unlit flat translucent grey rectangle floating over the upper-left corner of the frame (Models: 2, Explanatory Objects: 2, Phone Comp: 2)**
   - **Where:** Upper-left quadrant (`x = 0..31%, y = 11..51%`) of `key_B02.1_b.png`.
   - **Falls short of:** `pass/honestmap_t050.png` and `pass/airlift_air_cubes.png` (3D glass props with clear rim thickness, specular highlights, and deliberate placement).
   - **What's wrong:** A flat, featureless, semi-transparent grey rounded rectangle floats over the left half of the phone, wooden desk, and upper wall, clipped off by the left frame border (`x = 0`). It has no 3D bevel, rim highlight, or shadow, reading as a stray 2D alpha rectangle rather than a physical glass cover being removed (and it does not visually communicate the beat's `"pouring water in a glass"` analogy either).
   - **Concrete fix:** Give the phone's removable glass cover real 3D thickness and a bright specular rim highlight, and either pose `key_B02.1_b` with the glass lid hinged/lifted cleanly inside the frame margins (or fully cleared from the phone bay) without a flat grey rectangle hanging half off the left border.

3. **`hero_s04.png` & `key_B04.2_b.png` (and `key_B04.2_a.png`) — Flat unshaded 2D salmon-red discs floating at the left dendrite tips and spike bases intersecting shelf corners (Models: 2, Explanatory Objects: 3)**
   - **Where:** Far-left of shelves `L3` and `L4` (`x = 4..9%, y = 30..36%` and `y = 44..50%`) in `hero_s04.png` and `key_B04.2_b.png`.
   - **Falls short of:** `pass/survivorship_t008.png` (3D sparks and physical contact geometry).
   - **What's wrong:** Two flat, unshaded salmon-red circular discs (`#ff6b5b`) float vertically in front of the left tips of the silver dendrite clusters on `L3` and `L4`, looking like raw 2D circle primitives or clipping-plane caps rather than 3D short-circuit sparks or contact hotspots. In addition, the bases of the silver spikes still clip directly through the grey front-left corners of the shelf slabs.
   - **Concrete fix:** Replace the flat 2D red discs with 3D emissive spark bursts / jagged contact flares (or a 3D glowing warning ring seated on the separator glass surface), and root the dendrite spike clusters cleanly onto the left edge face of the graphite shelves so they don't intersect the front fascia corners.

4. **All 9 workbench frames (`hero_s01`, `key_B01.1_a/b`, `key_B01.2_a/b`, `key_B02.1_a/b`, `key_B05.2_a/b`) — Charger brick occludes `LI-ION CHARGE BENCH` mat text inside the caption band, chopped cable stub, and empty top 23% brown wall (Models: 3, Environment: 3, Phone Comp: 3)**
   - **Where:** Bottom-left of the mat (`x = 3..30%, y = 60..73%`) and top wall strip (`y = 0..23%`).
   - **Falls short of:** `pass/honestmap_t015.png` (full-frame wooden desk environment, zero occluded lettering).
   - **What's wrong:**
     - The `20W FAST` / `100W` charger brick sits directly on top of the mat stencil `LI-ION CHARGE BENCH - CC/CV TEST BAY`, cutting off the start of the text (`...ION CHARGE BENCH` / `...ARGE BENCH`), while `safe_heroes.png` shows the caption pill directly colliding with that mat stencil line.
     - The short black USB-C cable stub coming out of the charger brick has two bright cyan/green rings around it and terminates abruptly in mid-air above the mat instead of leading off-desk like a real cord.
     - The top 23% of the frame above the desk molding is an empty flat brown gradient wall.
   - **Concrete fix:** Move the mat stencil `LI-ION CHARGE BENCH · CC/CV TEST BAY` to the upper border of the mat (or shift it right of the charger brick, clear of the bottom caption band), extend the charger's input power cord off the bottom-left edge of the frame (or plug the charger module directly into a recessed bench rail), and tilt/shift the camera slightly so the wooden workbench fills the upper background instead of an empty brown gradient band.

5. **All anode garage frames (`hero_s02..s05`, `key_B02.2..B05.1`) — Camera eye-level hides the hexagonal carbon lattice and cyan open bays on shelves `L4`–`L6` and buries upper-shelf ions behind the front fascia beams (Explanatory Objects: 3)**
   - **Where:** Upper shelves `L4`, `L5`, and `L6` (`y = 15..45%`).
   - **Falls short of:** `pass/perlin_t130.png` (where all stacked layers are viewed from an angle that shows every layer's top surface and data clearly).
   - **What's wrong:** Because the camera eye-level is near shelf `L4`, only shelves `L1`–`L3` show their hexagonal carbon mesh top surface and full seated ions. Shelves `L4`–`L6` are viewed nearly edge-on or from underneath: their hexagonal graphene lattice is invisible (they look like plain grey slabs), the cyan open-bay hexagons on `L5`–`L6` are completely hidden behind the front rim (so in `key_B02.2_b`, titled `30 OPEN BAYS`, only 15 bays on `L1`–`L3` and 5 thin slits on `L4` are visible!), and when gold ions park on `L5` and `L6` (`hero_s02..s05`), their bottom halves are blocked by the grey front fascia beam so they look like half-spheres sunk into the shelf.
   - **Concrete fix:** Raise the camera position and pitch it slightly downward (or use a slightly thinner front fascia lip on `L4`–`L6` / tighter vertical stack) so the viewer sees the top hexagonal lattice, cyan open bays, and full seated gold spheres on every shelf level from `L1` to the top shelf.

6. **`hero_s03.png`, `key_B03.3_a/b.png`, `hero_s04.png`, `key_B04.1_a/b.png`, `key_B04.2_a/b.png` — Right-edge badges (`L1`–`L6` and slot `3`) and 4th ion column clipped by the right screen border inside the button rail (Phone Comp: 2–3)**
   - **Where:** Far-right border (`x = 94..100%`).
   - **Falls short of:** `pass/perlin_t115.png` and `pass/honestmap_t085.png`.
   - **What's wrong:** In the medium zoom (`hero_s03`, `key_B03.3_a/b`), the `L1`–`L6` level badges on the right copper wall are sliced in half by the right edge of the frame (`x = 100%`) inside the red button-rail zone. In the close-up (`hero_s04`, `key_B04.1_a/b`, `key_B04.2_a/b`), slot badge `3` and the 4th column of gold ions clip against `x = 100%`.
   - **Concrete fix:** Pull the camera back ~6–8% or pan slightly left in the medium and close-up anode shots so that every visible badge sits either completely inside the safe margin (`x ≤ 88%`) or cleanly outside the frustum.

---

## 4. Taste Points (User Decides — 2–3 Options Each)

1. **Phone chassis corner seams & matte grey finish (`hero_s01`, `key_B01.*`, `key_B02.1_*`, `key_B05.2_*`)**
   - The phone bezel has visible dark crease lines at all four rounded corners where the straight rails meet the corner arcs, and a matte grey plastic appearance.
   - **Option A (Recommended):** Build the outer phone bezel as a single continuous rounded-rectangle ring with brushed metallic specular highlights so the four corner seam creases disappear (low effort, much more premium hardware look).
   - **Option B:** Turn the corner joins into deliberate darker rubberized bumper guards on a rugged battery-test fixture (low-medium effort).
   - **Option C:** Keep the phone chassis corners and finish as is (zero effort).

2. **Partial purple cathode slabs on the far-left border of wide anode frames (`key_B02.2_a/b`, `key_B02.3_a`, `key_B03.1_a`, `hero_s02`)**
   - In the wide anode shots, unlabelled purple slabs peek in along the far-left edge (`x = 0..7%` in `key_B02.2_a`, and a 2-pixel purple sliver at `x = 0` in `hero_s02` / `hero_s05`).
   - **Option A (Recommended):** Frame the wide anode shot slightly wider on the left during `B02.2`–`B02.3` so the cathode column is clearly readable as the source electrode ions stream from, and hide it completely in tighter anode shots (`hero_s02`, `hero_s05`) so it doesn't leave a 2-pixel purple artifact at `x = 0` (low effort).
   - **Option B:** Omit the purple left slabs entirely and let ions enter through the translucent separator channel from the left border (low effort).
   - **Option C:** Keep as is (zero effort).

---

## 5. Accepted by the User & Earlier Bugs Still Open

- **Accepted by the user (`videos/phone-charging/accepted.md`):** None (`accepted.md` does not exist).
- **Earlier bugs from `board/review_assets.md`:**
  - *Fixed:* Background shelf primitive cylinder/box stand-ins removed; right-side vertical block towers and phone left-edge clipping fixed; open shelf corner slits closed; gold ion material upgraded from dull olive-khaki to warm metallic gold.
  - *Still open / partially open:*
    - `review_assets.md` Bug #1 (dendrite spike geometry & left red bar): spikes are smoother metallic branches now, but their bases still intersect the shelf corners and two flat unshaded 2D red discs remain floating at the spike tips (`hero_s04`, `key_B04.2_b`).
    - `review_assets.md` Bug #4 (chopped charging cable & occluded mat text): the mat stencil `LI-ION CHARGE BENCH` is now occluded by the charger brick instead of the left frame edge, and the cable is still a short chopped stub with two cyan rings.

---

## 6. Single Weakest Thing in the Set

The **vertical translucent separator glass post slicing straight across the top marquee headline text (`IONS PARKING`, `CARBON LAYERS`, `30 OPEN BAYS`, `96% - SEATED`, etc.) in all 12 wide anode frames**, closely followed by the **unlit flat grey translucent rectangle floating over the upper-left corner of `key_B02.1_b.png`** and the **two flat 2D red discs floating at the dendrite tips in `hero_s04.png`**.
