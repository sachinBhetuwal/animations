# Independent Visual Review — `phone-charging` (Stage C · Asset Tests)

**VERDICT: FAIL** — Every asset test frame contains severe geometry interpenetration/clipping bugs, off-frame cropping, and primitive placeholder models (untextured background boxes/cylinders, flat slab phone with zig-zag tube cable, and low-poly faceted cone clusters for metallic spikes) that fall well below the `library/bar/pass/` floor.

---

## 1. Yardstick (from `library/bar/pass/` vs `library/bar/fail/`)

1. **Real, detailed hero and background geometry (`pass/survivorship_t002`, `pass/airlift_lake` vs `fail/newtonmoon_s01_t0.0`)**: Every visible object—both the hero prop and background furnishings—has credible bevels, thickness, and component detail; primitive stand-ins (untextured cylinders, flat boxes with coloured rectangles, sphere-blobs) are an automatic fail (`≤ 2`).
2. **Clean, non-intersecting physical assembly (`pass/survivorship_t005`, `pass/honestmap_t050`)**: Moving and seated parts fit into their housings without raw polygon interpenetration, sliced caps, open corner gaps, or z-fighting seams.
3. **Rich PBR materials and surface texture (`pass/honestmap_t015`, `pass/airlift_lake` vs `fail/newtonmoon_s01_t0.0`)**: Wood grain, brushed/anodised metal, glass translucency, and distinct material roughness replace flat plastic vertex colors and uniform Phong balls stamped identically across a grid.
4. **Directional key lighting with crisp contact shadows and depth (`pass/perlin_t100`, `pass/honestmap_t065`)**: A clear key light separates near and far planes and grounds every prop on its surface with contact shadows rather than flat, muddy fill.
5. **Designed topic environment (`pass/honestmap_t015`, `pass/airlift_dense_air` vs `fail/newtonmoon_s01_t5.9`)**: The background is a cohesive, finished world that fits the subject (a real workbench or complete battery interior), never a bare gradient wall with placeholder blocks.
6. **World-integrated lettering and solid explanatory props (`pass/perlin_t130`, `pass/honestmap_t065`, `pass/airlift_air_cubes`)**: Ideas and numbers are carried by solid 3D props and physical signs/readouts in the world, never pill boxes or clipped labels.
7. **9:16 phone composition and safe margins (`pass/perlin_t000`, `pass/survivorship_t002`)**: The hero fills the central stage without being sliced off by the left/right/top/bottom frame borders or hidden under the bottom ~30% caption zone and right-hand button rail.

---

## 2. Frame Scores (1–5) & Closest Library Frames

*(Motion score `-` is omitted because these are static asset test stills rather than sequential storyboards or filmstrips.)*

| Frame | Models | Surfaces | Light & Depth | Environment | Explanatory Objects | Motion | Phone Comp | Closest `pass/` frame | Closest `fail/` frame |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| `asset1_desk_v1.png` | 2 | 3 | 3 | 2 | 3 | - | 2 | `honestmap_t015.png` (overhead workbench concept with textured surface) | `newtonmoon_s01_t0.0.png` (primitive grey cylinder and box stand-ins on the back shelf; flat slab hero; left/right edge clipping) |
| `asset1_desk_v2.png` | 2 | 3 | 3 | 2 | 3 | - | 2 | `honestmap_t015.png` (overhead workbench concept with dark mat and wood desk) | `newtonmoon_s01_t0.0.png` (same primitive shelf blocks; black box interpenetrating bottom-left of phone; chopped cable stub; left-edge clipping) |
| `asset2_garage_v1.png` | 2 | 3 | 3 | 3 | 3 | - | 2 | `perlin_t095.png` (repeating modular 3D grid structure) | `newtonmoon_s01_t0.0.png` (floating spheres sliced flat by the shelf slabs above them; identical stamped khaki balls; open corner seams; right/bottom clipping) |
| `asset2_garage_v2.png` | 2 | 3 | 3 | 3 | 3 | - | 2 | `perlin_t095.png` (repeating modular 3D grid structure) | `newtonmoon_s01_t0.0.png` (identical to `v1`: floating spheres clipped flat by upper shelves; open shelf beam corners; edge clipping) |
| `asset3_spikes_v1.png` | 2 | 2 | 2 | 3 | 2 | - | 2 | `survivorship_t008.png` (physical damage/hazard prop interacting with hero structure) | `newtonmoon_s01_t0.0.png` (crude low-poly faceted cone/prism clusters crashing through shelf beams and spheres; clipped neon-red slab on left) |
| `asset3_spikes_v2.png` | 1 | 2 | 2 | 3 | 2 | - | 2 | `survivorship_t008.png` (physical hazard blocking incoming objects) | `newtonmoon_s01_t0.0.png` (spheres jammed directly inside low-poly spike faces and sliced in half by the left vertical grey post) |

---

## 3. Bugs (Worst First — Must Fix)

1. **`asset3_spikes_v1.png` & `asset3_spikes_v2.png` — Low-poly faceted spike clusters & raw polygon interpenetration (Models: 1–2, Surfaces: 2, Explanatory Objects: 2)**
   - **Where:** Left side of the shelf rack (`x = 0..45%, y = 0..95%`) across all four shelf levels.
   - **Falls short of:** `pass/survivorship_t005.png` and `pass/survivorship_t008.png` (where steel armour plates and debris have smooth, believable metallic geometry and clean physical contact), and resembles `fail/newtonmoon_s01_t0.0.png` (primitive placeholder geometry).
   - **What's wrong:** The "metallic spikes" (lithium dendrites) are built from crude, low-poly faceted cones and floating hexagonal prisms/boxes with flat-shaded polygonal faces, looking like grey paper origami debris rather than metallic crystal spikes. Worse, the grey prisms and cones crash directly through the horizontal shelf beams and the spheres, and in `asset3_spikes_v2.png` the two extra spheres on the left (`y = 18..30%` and `y = 42..52%`) are impaled inside the spike polygons and sliced in half by the vertical grey bar, while an unshaded neon-red bar (`#ff4433`) clips through the left post at the frame border.
   - **Concrete fix:** Model the dendrites as smooth, branching crystalline metallic growths (`manifold3d` or high-subdivision tapered branching meshes with metallic specular/roughness material) growing from a distinct electrode/separator surface without floating box fragments. Position the blocked ions so they press or bounce against the spike tips with real collision clearance instead of interpenetrating the spikes or the vertical post, and pull the camera slightly left/back so the electrode post and red warning glow are not sliced off by the left frame border.

2. **`asset2_garage_v1.png` & `asset2_garage_v2.png` — Floating spheres sliced flat by upper shelves & colliding with seated spheres (Models: 2, Phone Comp: 2)**
   - **Where:** Top-center floating sphere (`x = 33..56%, y = 14..28%`) and middle-right floating sphere (`x = 65..88%, y = 38..49%`), plus the duplicate output (`v1` and `v2` are pixel-identical).
   - **Falls short of:** `pass/honestmap_t050.png` and `pass/airlift_air_cubes.png` (clean 3D prop clearances).
   - **What's wrong:** Both floating spheres penetrate into the underside of the shelf slabs directly above them, slicing their top caps off along a flat horizontal chord (with a white specular bleed along the clipping line). The middle floating sphere also overlaps the seated sphere behind it in bay `2`. In addition, `asset2_garage_v1.png` and `asset2_garage_v2.png` are the exact same render.
   - **Concrete fix:** Increase the vertical shelf spacing (or reduce sphere radius) so moving ions have clear vertical headroom in the aisle between shelves without intersecting the ceiling slab, route incoming ions along an aisle in front of seated ions rather than intersecting them, and ensure `v1` vs `v2` actually render their two distinct states (e.g., empty/fast parking vs 80%-full crowded search).

3. **`asset1_desk_v1.png` & `asset1_desk_v2.png` — Primitive placeholder blocks on background shelf (Models: 2, Environment: 2)**
   - **Where:** Upper background above the wooden desk strip (`y = 8..19%`, left, left-center, and right).
   - **Falls short of:** `pass/honestmap_t015.png` and `pass/airlift_dense_air.png`, and directly repeats `fail/newtonmoon_s01_t0.0.png` ("box farmhouse", untextured primitive stand-ins).
   - **What's wrong:** Sitting on a flat brown shelf against a flat gradient wall are three untextured primitive shapes: a smooth flat-grey cylinder (`x = 26..36%`) and two flat-grey boxes with unshaded cyan and yellow rectangles pasted on their fronts (`x = 0..9%` and `x = 87..100%`, both cut off by the frame edges).
   - **Concrete fix:** Either tighten/tilt the camera down onto the workbench mat and wooden desk so the background wall is out of frame (like `pass/honestmap_t015.png`), or replace those primitives with real modelled workbench props (e.g., a multi-port bench power supply with detailed bevels, dials, and recessed LED screen, or dark blurred tool silhouettes with real geometry and materials).

4. **`asset1_desk_v1.png` & `asset1_desk_v2.png` — Left/right frame clipping, interpenetrating black box in `v2`, and kinked charging cable (Models: 2, Phone Comp: 2)**
   - **Where:** Bottom-left of the phone (`x = 0..22%, y = 55..75%`), mat label `...H · CC/CV TEST BAY` (`x = 0..40%, y = 81%`), and right-side vertical bar columns in `v1` (`x = 84..100%, y = 36..64%`).
   - **Falls short of:** `pass/perlin_t000.png` and `pass/honestmap_t065.png` (clean framing inside 9:16 safe margins).
   - **What's wrong:**
     - In `asset1_desk_v2.png`, a dark rectangular block on the far left (`x = 0..4%, y = 55..76%`) crashes directly into the lower-left side of the phone chassis, and the charging cable below the phone is chopped into a tiny disconnected fragment with two cyan blobs clipping through a black triangle.
     - In `asset1_desk_v1.png`, the charging cable (`x = 0..22%, y = 63..72%`) is a jagged polyline of straight cylinder segments with sharp kinks and unshaded cyan spheres clipping through it, plugging into the top face of the phone slab rather than a bottom USB-C port; on the right edge (`x = 88..100%`), the yellow vertical bar stack is sliced off by the right frame border inside the button-rail zone.
     - In both `v1` and `v2`, the left side of the phone and the mat stencil (`[BENC]H · CC/CV TEST BAY`) are cut off by the left edge of the frame (`x = 0`).
   - **Concrete fix:** Pull the camera back or re-center the rig so the entire phone, mat stencil (`BENCH · CC/CV TEST BAY`), and any side meters sit inside `x = 8..88%`. Remove the stray interpenetrating black block on the left of `v2`, plug a smooth curved cable (`open_tube` along a smooth cubic Bézier path) into a recessed bottom USB-C port on the phone edge, and place the current flow pulses cleanly inside a translucent cable jacket or along the port opening.

5. **`asset1_desk_v1.png` & `asset1_desk_v2.png` — Flat plastic slab phone model & overhanging 80% yellow divider bar (Models: 2, Explanatory Objects: 3)**
   - **Where:** Left hero prop (`x = 0..48%, y = 26..70%`).
   - **Falls short of:** `pass/survivorship_t002.png` and `pass/airlift_lake.png` (crafted hero model with real structural parts and materials).
   - **What's wrong:** The hero phone reads as a thick, flat-topped grey/charcoal rounded brick with visible polygon faceting at the bottom corners and flat 2D yellow/red pill bars floating on top of the opaque plastic, while the horizontal yellow 80% divider rule sticks out wider than the cell bars and nearly collides with the outer edges of the chassis.
   - **Concrete fix:** Give the phone a distinct metallic chamfered frame, a recessed dark glass screen/bay well with an internal rim around the 10-segment battery cell cavity (so the glowing charge bars sit *inside* a physical recessed battery bay rather than pasted on top of a flat slab), and trim the 80% threshold marker so it sits cleanly inside the bay bezel with tick marks on the rim.

6. **`asset2_garage_v1/v2.png` & `asset3_spikes_v1/v2.png` — Open corner seams on shelf beams, protruding hex pads, and bottom/right edge clipping (Models: 2, Phone Comp: 2)**
   - **Where:** Front-left corners of every shelf (`x = 16..24%`), top-left yellow hex pad (`x = 9..22%, y = 30%`), right edge (`x = 95..100%`), and bottom shelf (`y = 87..100%`).
   - **Falls short of:** `pass/perlin_t095.png` and `pass/airlift_dense_air.png`.
   - **What's wrong:** The front horizontal beam and left side beam of each graphite shelf do not meet at a closed corner—there is a dark gap/slit between the two box meshes, and the top-left yellow hex pad pokes out into mid-air past the left edge of the shelf slab. Meanwhile, the bottom shelf's spheres and yellow hex pads sit inside the bottom caption zone (`y = 85..100%`) and are sliced off by the bottom border, and the third column of bays on the right is sliced off at `x = 100%`.
   - **Concrete fix:** Mitre or overlap the shelf frame beams so the corners form a solid continuous rim, inset the yellow hex landing pads fully inside the shelf floor, and pull the camera back slightly so a complete 3-bay (or 2-bay) width and the active shelves sit above the bottom ~28% caption zone without half-sliced pads at the right border.

---

## 4. Taste Points (User Decides — 2–3 Options Each)

1. **Lithium-ion sphere material & visual identity (`asset2_garage_*`, `asset3_spikes_*`)**
   - Right now every ion is an identical dull olive-brown/khaki smooth sphere (`#8c6b32`), which looks muddy against the dark grey shelves and warm yellow landing pads.
   - **Option A (Recommended):** Warm metallic copper-gold or amber-core spheres with a subtle rim sheen / internal warm emissive core and slight per-ion variation, so they read immediately as energetic lithium ions against the dark graphite layers (low effort, big clarity and contrast gain).
   - **Option B:** Brushed silver-lithium metallic spheres with a warm gold ring/equator band that locks into the yellow hexagonal pad when parked (medium effort, reinforces the mechanical "parking in a slot" metaphor).
   - **Option C:** Keep the current matte bronze-brown spheres as is (zero effort).

2. **Right-side vertical block towers in `asset1_desk_v1.png` vs `asset1_desk_v2.png`**
   - `v1` includes two unlabelled vertical red/yellow block stacks to the right of the `34 MIN` / `36 MIN` timer modules (`x = 84..100%`), whereas `v2` omits them and keeps just the phone bay and the two timer modules.
   - **Option A (Recommended):** Omit the two extra vertical block stacks (as in `v2`) and let the phone's 10-bar battery bay on the left and the two angled LED timer modules (`FIRST 80% · 36 MIN` and `LAST 20% · 34 MIN`) on the right carry the comparison cleanly without crowding the right edge (low effort, much cleaner 9:16 composition).
   - **Option B:** Keep the vertical comparison bars, but house them inside a proper recessed meter frame between the phone and the timer displays (`x = 48..58%`) so they don't clip off the right edge (medium effort).
   - **Option C:** Keep as is in `v1` (not recommended due to right-edge clipping).

---

## 5. Accepted by the User & Earlier Bugs Still Open

- **Accepted by the user (`videos/phone-charging/accepted.md`):** None (`accepted.md` does not exist yet).
- **Earlier bugs still open:** None (this is the first review for `phone-charging`).

---

## 6. Single Weakest Thing in the Set

The **low-poly faceted spike clusters and raw sphere/beam polygon interpenetration in `asset3_spikes_v1.png` / `asset3_spikes_v2.png`** (closely followed by the floating spheres sliced flat by the upper shelf ceilings in `asset2_garage_v1.png` / `v2.png` and the untextured grey cylinder/box placeholders on the back shelf of `asset1_desk_v1.png` / `v2.png`).
