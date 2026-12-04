# Review C10 · braess-paradox · Gate C, time-sign stills draft 4, fix check (round 2 of 2)

VERDICT: PASS. I checked only the re-rendered frames 2_bridge40, 6_race40_45 and 9_back65. All
four bugs from review_c9 are fixed, and the fixes did not cause any new bug. With the fixes,
every score review_c9 marked down is back to 4 (2: Surfaces 4; 6: Explanatory 4, Phone 4;
9: Explanatory 4).

Scope: I checked only the fixes, as asked. I did not re-review the set, did not re-read the bar
library and did not run step 0 (these are stills, so there is no opening video). I compared the
new frames with the earlier renders in `signs_v4/sheet.png` (19:51).

## The four review_c9 bugs

| # | Bug (review_c9) | Status | What the new pixels show |
|---|---|---|---|
| 1 | 6: road car in the race is under the captions and the button rail | **Fixed** | The camera was moved and the town was not rescaled. The purple road car's blue ring now sits at about x 69–83 %, y 45–51 %, well above the caption band. Only the ring's outer edge reaches 83 %, and it stays clear of the rail. The yellow ring on the bridge car is at x 15–30 %, y 47–54 %. Both sides of the race are in clear frame, and the lower 40 % of the frame holds only the south bridge, the river and the city roofs. At 360 px wide the race still reads, along with 40 MIN, 45 MIN and 0 MIN. |
| 2 | 6: the shortcut's "0 MIN" paint is missing | **Fixed** | "0 MIN" is painted on the teal deck again (x 230–420, y 1010–1150) and reads at phone size, matching 5, 7 and 8. |
| 3 | 9: the closed shortcut can't be read at phone size | **Fixed** | The tiny striped block with cones has been replaced by three full-height orange-and-white barricades, each with a yellow lamp. Together they span the deck (about 160 px at 1080 px wide, about 53 px on a phone) and cast shadows on the asphalt. The teal edge strips and the 0 MIN paint are gone, so the deck now reads as a plain grey road that is shut. In the 360 px downscale it reads as "striped barriers across that link". |
| 4 | 2: the red jam tint is a flat sheet wider than the deck | **Fixed** | The red now stays inside the deck outline, as thin kerb bands between the railings. Nothing sticks out over the water, and the near end of the deck (x 430–720, y 1300–1400) is plain beige with no red tray. It reads as a jammed road, not a red plate under the bridge. |

## New bugs caused by the fixes

None.

Minor note, not a bug: in 9, the first barricade stands right at the foot of the north bridge,
where it meets the west road. In the still it clearly sits on the shortcut. In motion, make sure
the north bridge's cars visibly turn west past it, so the closure doesn't look like it also blocks
the bridge.

## Noted but outside this check (not counted)

- 9: the "cleared" green tint on both bridges is the same kind of flat colour sheet as bug 4,
  and its bright edge bands run slightly outside the railings. It was already like this before
  these fixes (sheet.png). review_c9 kept the wide-view tint as it is, and at phone size it reads
  as green-edged bridges, so I don't raise it here. If the camera ever pushes in on a cleared
  bridge, it needs the same kerb-only treatment as frame 2.
- review_c9's taste points 1–4 and build_2's taste point 1 (the shortcut reads as a third bridge)
  are still with the user. Since then, the 0 MIN paint on the shortcut has been restored in 6.

## Single weakest thing

9_back65: the closure is now readable but still small, about 5 % of the frame width on a phone.
The motion of B05.1 (barricades dropping in, or a short push-in) will decide whether "close the
shortcut" lands.
