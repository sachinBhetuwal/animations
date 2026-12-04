# Review C8 · braess-paradox · Gate C step 2, round 2 (fix check only)

VERDICT: PASS for the motion preview. All three C7 bugs are fixed in
`build/motion_preview_captioned.mp4`. One caveat: bug 2 is confirmed only on the cars in the clip.
`board/key_B03.2_a.png` (07:14) is older than `cars.py` (07:22) and still shows the old car, so
the close-up of your car is not yet verified.

Scope: only the three bugs in `review_c7.md`. Taste points belong to the user and are not
re-opened. The yardstick, scores and accepted points are as in C7. I skipped the cold-viewer check
in this round.

Sources: `board/motion_strip_1.png`, plus frames I pulled from the new clip: 5 fps and 30 fps at
3.2–5.0 s (right half), 15 fps barrier-foot crops at 1.0–1.6 s, and native-resolution crops of the
near cars at 0.0 s and 2.5 s.

## The three C7 bugs

| # | Bug | Status | What the pixels show |
|---|---|---|---|
| 1 | "Better" not done by cars (3.4–4.7 s) | **FIXED** | At 3.4–3.9 s the parallel avenue sits at about 58–77 % of the width. That is clear of the rooftops and the button rail. It is packed bumper to bumper and crawling. From about 3.9 s to 4.3 s, the 30 fps frames show the cars stream down the avenue quickly and the gaps open continuously. Nothing pops or teleports. By 4.4 s the avenue flows freely with wide gaps. The thin green edge lines arrive only after that (about 4.3 s on), as an accent rather than the event. The change itself plays on "traffic got better" (subtitle 3.42–4.64 s), in the upper 70 % of the frame. Expl. objects and Phone comp. for P8–P10 rise from 3 to **4**. |
| 2 | Your car: roof overhangs the cabin, mirrors are bare cubes | **FIXED in the clip; close-up not verified** | On every generated car in the clip, the roof now sits flush on the glasshouse. This includes the purple sedan and white car near the lens at 0.0–2.5 s, and the cabs. No pale underside or rear-pillar flaps show. The mirrors are small round heads on dark stalks, not grey cubes. The `key_B03.2_a.png` I was given is the 07:14 render, older than the 07:22 `cars.py`. It still shows the overhang flaps and cube mirrors. I may not render, so the close-range shot (car at half the frame) is not re-scored. |
| 3 | Barrier dust as flat grey discs (1.0–1.45 s) | **FIXED** | When the boards land, soft warm-grey wispy puffs billow at each foot. They rise slightly, drift, and fade by about 1.45 s. They read as dust kicked up, not as plates or shadows. |

## Bugs (worst first)

None open in the clip.

**Open action (not a new bug):** the author re-renders `key_B03.2_a` (and `key_B04.5_a`, the
other close-up of your car) with the current `cars.py`. Then check by eye that the roof is flush
and the mirrors are stalked heads at that size. The clip suggests it will hold, since both use
the same `Car` class.

## Taste points

Not re-opened (round 2). C7's three taste points still go to the user: the taxi stripe as dots,
the jam leaving as one rigid block, and the plain hold on the "?".

## Accepted by the user / earlier bugs

Accepted points from C7 are unchanged and not counted. All C7 bugs are closed in the clip. C6
bug 1 ("better" not done by cars) is closed with them.

## Single weakest thing

Your car at close range is still unverified, because the only still of it predates the fix.
