# Gate C review 2: plane-boarding (fix check against review_c1)

VERDICT: FAIL. Five of the twelve c1 bugs are fixed: bins, stow light, seated poses, caption size and the stray block. But the box hangar and empty walls still fill the top third of most cabin frames, two new clipping errors appeared, and B06.1_a, B06.2_a and B01.2_a still have their c1 problems.

Scope: round 2 only checks the c1 bugs on the new frames (hero_s01..s06, key_B01.1..B06.2 a/b, safe_heroes.png, hero_sheet.png). No new full review and no new scores. The c1 taste points go to the user and are not judged again. `accepted.md` does not exist, so nothing is waived.

## Status of the c1 bugs

| # | c1 bug | Status | Evidence on the new frames |
|---|---|---|---|
| 1 | Empty or placeholder environment | **OPEN (partly better)** | Sunset sky now sits behind B01.2_a, B05.2_a/hero_s05, B06.x and part of B03.1_b. The apron now has slab joints and stains. Still wrong: a flat grey box hangar (no corrugation, no lit doorway, no trusses) fills the top 25-35 % of B03.3_a, B03.3_b, B04.1_b and B03.1_b. A featureless grey band fills the top 20 % of hero_s02/B02.1_a/b/B01.2_b. An untextured brown wall fills the top 35 % of hero_s04/B04.2_a/b. A flat brown slab sits between sky and plane in hero_s05/B05.2_a and B01.2_a. B05.3_a/b has hangar bands and a plain beige plank behind the board. |
| 2 | Overhead bins missing | **FIXED** | Open bin boxes with dividers, doors and stowed bags show in hero_s02, hero_s03, hero_s04, B04.1_a and B05.2_b. |
| 3 | Gold stow light invisible | **FIXED** | Lit yellow bin floors read at sheet scale in B04.1_a, B04.2, B05.2_a and B05.2_b. |
| 4 | Seated passengers with both hands up | **FIXED** | Seated people have their arms down in B04.1_a, B05.2_b and B02.1. |
| 5 | Bodies passing through each other or props | **OPEN (new cases)** | Fixed: the B03.3_a hair mask, the B03.3_b totem, the B04.1_b doorway pile and the mid-air man in hero_s03. New: **B03.1_b**, where the lifted black suitcase swallows the whole head of the woman in the pink dress in front (worse than the c1 handle touch). **hero_s03 / B03.2_b**, where a second passenger is fused into the back of the woman lifting the red bag: a face shows between her raised arm and her ponytail. |
| 6 | Flat lighting | **PARTLY FIXED** | B06.1_a/b now have crisp, long, warm stanchion and sign shadows, and B01.2_a is warm. Still open: the shadows on the apron in hero_s02/B01.2_b/B02.1 are smeared blurs. No cutaway has sun pools through the windows, and B05.3 is flat. |
| 7 | Flat, stamped surfaces | **PARTLY FIXED** | The queue bags in B06.1_a are now real hard-shell cases (ribs, wheels, handles), the fuselage has faint panel seams and the apron has joints. Still open: the cabin bags are still rounded pill blobs with a strap (hero_s03, hero_s04, B03.1_b, B03.3_a, B05.2_a). Every seat is still the same untextured navy shape, and the aisle carpet is still plain. |
| 8 | Faceted people too close to the lens | **OPEN** | **B06.2_a** is unchanged: the rear woman's grey head and pink dress fill the right 45 % of the frame. In **B03.3_a**, a bun-haired head and the red bag with the lifter's arm still crowd the bottom-left corner. B05.2_a and B03.3_b are now acceptable. |
| 9 | Queue logic (bags apart from their owners) | **PARTLY FIXED** | B06.1_b is fixed: no bag lane and no wrong-way walker. **B06.1_a** is still wrong: every case stands in the stanchion line on the camera side of the rope, and the owners stand behind the rope. |
| 10 | Long captions shrunk | **FIXED** | Every caption is one line at the standard glass-pop size. The B03.1_b line is a touch smaller but readable. |
| 11 | Stray navy block, top right | **FIXED** | B03.3_a/b and B05.3_a/b have clean corners. |
| 12 | B01.2_a reveal has no clear subject | **OPEN** | The sky is now sunset, but the frame still has no people, no gate sign and no race. A big beige slab (the lifted crown) floats across the frame at 30-40 % height and reads as an unknown object. Faint translucent arcs above the cabins look like leftover wireframe. |

## Bugs still to fix (worst first)

1. **Box hangar and empty walls behind the cutaways** (B03.3_a/b, B04.1_b, B03.1_b, hero_s04/B04.2, hero_s02/B02.1/B01.2_b). Falls short of survivorship_t002 and airlift_lake, and echoes newtonmoon_t0.0's box house.
   - Fix: either build the real hangar the c1 fix asked for (corrugated wall panels, a lit open doorway, roof trusses), or lower and swing these cameras so the sunset sky fills the upper frame, as B05.2_a now does.
   - Replace the brown slab horizon with a distant terminal, tower and treeline silhouette band.
2. **New clipping errors.**
   - B03.1_b: move the lifter or the woman in front so the suitcase clears the woman's head by at least 0.3 m. Run the bag-vs-head clearance check from c1 on every lift.
   - hero_s03/B03.2_b: one passenger sits inside the bag-lifter's body. Separate them by about 0.5 m or drop the duplicate.
3. **B06.2_a near-lens figure.** Pull the camera back at least 1.6 m behind the last passenger, or frame past an out-of-focus shoulder, so the jet bridge and the queue read rather than one faceted head.
4. **B06.1_a: bags are separated from their owners by the rope.** Put each case beside its owner's legs on the owners' side of the stanchions, with the handle in hand, as B06.1_b now does.
5. **B01.2_a reveal.** Frame the lifting crown so it clearly sits on its cabin, not as a floating slab. Show people and the gate sign so it reads as "two cabins, a race". Remove the ghost arcs.
6. **Surfaces in the cabin.**
   - Use the hard-shell case model already used in B06.1_a for the cabin bags too (hero_s03/s04, B03.x, B05.2).
   - Add fabric texture and small per-seat variation to the seats, and a pattern to the carpet.
7. **Lighting leftovers.** Tighten the shadow frustum on the race view so the apron shadows of hero_s02/B02.1 come out crisp. Add sun pools through the window holes in the cutaways.

New minor items seen while checking (fix or confirm):
- **B05.3_a/b:** the right-hand times (2:10 / 3:36) run into the top of the button-rail zone (safe_heroes). Narrow the board or shift it left by about 60 px.
- **Thin pale diagonal strokes across seats** (bin-door struts?) in B04.1_a, B05.2_b and hero_s03. At phone size they read as scratches. Shorten them or make them darker.
- **Small red marks on the cabin floor** (B04.1_a aisle bars, hero_s03 under seats, B03.1_b). If they are meant as "blocked" markers, they are too small to read. If not, remove them.

## Taste points

Not judged again (see review_c1: people style, the 4:44 tie, race-view composition, BOARDING TIME angle). They go to the user.

## Accepted by the user / earlier bugs still open

- No `accepted.md`. Nothing waived.
- Still open from c1: 1, 5, 8 and 12. Partly open: 6, 7 and 9. Fixed: 2, 3, 4, 10 and 11.

## Single weakest thing

The background behind the cabin cutaways. The flat grey box hangar and the blank walls still take up a third of the frame in the S03/S04 beats, which carry the core idea.
