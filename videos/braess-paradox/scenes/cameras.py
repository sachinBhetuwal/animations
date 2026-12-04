"""The camera, one track for the whole video. The views are those of the approved stills
(board/lookdev.py); between them it eases, landing as the named word is spoken."""

from __future__ import annotations

import numpy as np

import routes as R
import stage
import views as W
from common import CLOCK as T
from common import Rig, V, from_view, nudge

# ── the hook: the approved motion preview's own keys ─────────────────────────────────────
MID = (540, 960)
QUESTION = V((0.0, 0.05, 5.66), (0.0, 2.55, 0.0), 46, (540, 820))
FRAME0 = V((0.45, -6.9, 2.7), (0.0, 0.1, 0.95), 52, MID)

WIDE = from_view(W.WIDE)


def ride(track, keys):
    """Behind a car, looking the way it drives (the heading smoothed, so a turn is not a snap).
    The car itself is the target, drawn above the captions. keys: ((T, (back, up, side, fov)), …):
    how far behind and above the camera rides, changing only where there is room (a bridge's
    portal is about 1.4 high)."""
    ts = [k[0] for k in keys]
    values = np.array([k[1] for k in keys], float)

    def view(t):
        back, up, side, fov = (np.interp(t, ts, values[:, i]) for i in range(4))
        p, d = R.heading(track, t)
        right = np.array([d[1], -d[0], 0.0])
        return V(p - d * back + right * side + [0, 0, up], p + [0, 0, 0.12], fov, (540, 910))  # ring above captions

    return view


def camera_rig() -> Rig:
    b, w = T.b, T.w
    t_slam, t_better = w("B01.1", "closed"), w("B01.1", "got")
    t2 = b("B01.2")
    q_end = V((0.0, 0.2, 5.45), (0.0, 2.58, 0.0), 46, (540, 820))
    b13, b21, b22, b23, b24 = (b(x) for x in ("B01.3", "B02.1", "B02.2", "B02.3", "B02.4"))
    b31, b32, b33, b34 = (b(x) for x in ("B03.1", "B03.2", "B03.3", "B03.4"))
    b41, b42, b43, b44, b45, b46 = (b(f"B04.{i}") for i in range(1, 7))
    b51, b52, b53 = (b(f"B05.{i}") for i in range(1, 4))

    side_low = V((3.6, -4.6, 1.9), (2.85, 0.4, 0.35), 48)
    keys = [
        (0.0, FRAME0),
        (t_slam + 0.4, V((0.42, -6.5, 2.65), (0.0, 0.05, 0.85), 51)),
        (t_better - 0.75, V((0.38, -6.6, 3.1), (0.0, 0.4, 0.7), 52)),
        (t_better - 0.05, V((2.35, -6.2, 11.6), (1.45, 2.8, 0.0), 55, (540, 815))),
        (t2 - 0.3, V((2.3, -5.9, 11.4), (1.4, 2.9, 0.0), 55, (540, 815))),
        (t2 + 0.8, QUESTION),
        (b13 + 0.15, q_end),
        (b13 + 1.9, side_low),
        (w("B01.3", "but") - 0.15, V((3.55, -3.6, 1.85), (2.85, 1.4, 0.35), 48)),
        (w("B01.3", "but") + 1.55, WIDE),
    ]

    # ── two ways ─────────────────────────────────────────────────────────────────────────
    home = from_view(W.HOME)
    w95 = from_view(W.W95)
    left_hi = V((-3.3, -0.35, 2.7), (-0.5, 2.05, 0.3), 42)  # the narrow way and its bridge
    right_long = V((5.3, -1.3, 3.5), (1.7, 2.55, 0.15), 52)  # the broad road round its mountain
    # the approved sign stills: the long road with its 45, and the bridge from the south
    long_45 = V((-1.15, -7.7, 3.7), (-1.55, -3.9, 0.0), 50, (505, 900))
    bridge_40 = V((-0.35, -2.5, 3.5), (-0.85, 2.0, 0.35), 40, (500, 880))
    fork = V((0.15, -0.7, 4.4), (0.05, 3.35, 0.1), 50)
    keys += [
        (b21, WIDE), (b21 + 0.95, home), (b21 + 2.5, nudge(home, 0.07)), (b21 + 3.85, w95),
        (b22, nudge(w95, 0.03)), (w("B02.2", "narrow") + 0.1, left_hi), (b22 + 2.1, nudge(left_hi, 0.06)),
        (w("B02.2", "long") + 0.35, right_long), (b22 + 4.0, nudge(right_long, 0.05)),
        (b23 + 0.65, long_45), (b23 + 3.9, nudge(long_45, 0.06)),
        (b23 + 4.9, bridge_40), (b24 - 0.1, nudge(bridge_40, 0.05)),
        (b24 + 0.95, fork), (b24 + 2.2, nudge(fork, 0.05)), (b24 + 3.7, WIDE), (b31, nudge(WIDE, 0.05)),
    ]

    # ── the shortcut ─────────────────────────────────────────────────────────────────────
    along = V((2.9, -2.35, 3.4), (0.0, 0.2, 0.35), 48, (540, 920))  # across the river at the gap
    top = V((0.0, -2.9, 6.6), (0.0, 0.15, 0.0), 58)
    shortcut = w("B03.1", "shortcut")
    race = V((1.0, -3.5, 8.4), (0.55, 2.35, 0.0), 60, (475, 780))  # the two first legs only
    zero = V((0.35, -3.05, 3.9), (0.0, 0.3, 0.1), 52, (525, 920))  # over the new road's 0
    junction = V((-1.7, 3.5, 3.1), (-0.55, 0.2, 0.1), 52, (540, 780))
    # drawn high in the frame: your car drives to the bottom of it and must stay above the caption
    over = V((0.3, -6.6, 10.2), (0.0, -0.5, 0.0), 66, (540, 700))
    one, cut, other, skip = (w("B03.2", x) for x in ("one", "cut", "other", "skip"))
    over_bridge, on_short = (1.25, 2.7, -0.1, 52), (1.9, 1.7, 0.35, 48)
    crossing = ride(R.YOU, ((cut + 0.45, over_bridge), (cut + 1.05, on_short)))
    turn = ride(R.YOU, ((b34, (1.7, 1.7, -0.3, 50)), (b34 + 2.0, (1.7, 1.7, -0.3, 50))))
    up = V((-2.4, -4.4, 4.9), (0.15, 0.1, 0.0), 54)
    keys += [
        (b31 + 1.1, along), (shortcut + 0.45, nudge(along, 0.05)), (shortcut + 1.6, top), (b31 + 5.9, nudge(top, 0.05)),
        (w("B03.1", "almost") + 0.1, zero), (b32 - 0.15, nudge(zero, 0.05)),
        (one - 0.35, crossing), (other - 0.5, crossing), (skip + 0.3, over), (b33 - 0.1, nudge(over, 0.03)),
        (b33 + 0.6, race), (b33 + 6.9, nudge(race, 0.05)), (b33 + 8.1, junction), (b34 - 0.1, nudge(junction, 0.04)),
        (b34 + 0.55, turn), (b34 + 1.7, turn), (b34 + 3.05, up), (b41 - 0.05, nudge(up, 0.05)),
    ]

    # ── the trap ─────────────────────────────────────────────────────────────────────────
    nw = V((-4.6, -1.9, 4.4), (-0.35, 1.75, 0.15), 50)
    low_r = V((3.4, -3.0, 2.1), (0.45, -1.85, 0.3), 42)  # low across the river at the other bridge
    before = from_view(W.BEFORE)
    now = from_view(W.NOW)
    near_l = V((-3.7, -2.9, 5.0), (-0.1, 0.9, 0.15), 50, (500, 870))
    pair = from_view(W.PAIR)
    near_sign = V((-3.9, -2.6, 5.0), (-0.8, 1.35, 0.3), 50, (505, 900))  # the left bridge with its whole sign
    # the shortcut and both queues, closer, while your ring goes back to them
    pick = V((0.9, -5.4, 5.6), (-0.05, 0.25, 0.0), 57, (345, 655))
    eighty = w("B04.4", "80")
    w84 = from_view(W.W84)
    # up to the billboard, about four fifths of the frame wide, both bridge signs still below it
    push_80 = from_view(stage.view_of("town_wide", phi=36, theta=-87, zoom=0.99, pin=(-0.28, 5.2, 1.84), at=(540, 350)))
    # the old way and the whole billboard, from the south (the approved 85 still)
    # (a little wider and higher than the still, so your car on the near 45 clears the caption)
    view_85 = V((-0.55, -11.2, 7.9), (-0.55, -0.55, 0.0), 61, (500, 790))
    jam_wide = from_view(stage.view_of("town_wide", phi=36, theta=-84, zoom=0.80, pin=(0.0, 0.65, 0.0), at=(485, 885)))
    becomes = w("B04.3", "becomes")
    keys += [
        (b41 + 0.55, nw), (b41 + 0.85, nw), (b42 - 0.15, low_r),
        (b42 + 0.75, before), (w("B04.2", "now") - 0.35, nudge(before, 0.05)),
        (w("B04.2", "now") + 0.45, now), (b43 - 0.1, nudge(now, 0.05)),
        (b43 + 0.65, near_sign), (becomes + 0.35, nudge(near_sign, 0.06)), (becomes + 1.15, pair),
        (b44 - 0.1, nudge(pair, 0.04)),
        (b44 + 0.75, w84), (b44 + 1.55, nudge(w84, 0.02)), (eighty - 0.05, push_80),
        (b45 + 0.7, nudge(push_80, 0.03)), (b45 + 1.7, bridge_40), (b45 + 2.65, nudge(bridge_40, 0.05)),
        (b45 + 3.5, view_85), (b46 + 3.1, nudge(view_85, 0.05)),
        (b46 + 4.4, pick), (b46 + 6.7, nudge(pick, 0.07)),
        (b46 + 8.5, jam_wide), (b51 + 0.1, nudge(jam_wide, 0.05)),  # still at the scene join (b51)
    ]

    # ── one road less ────────────────────────────────────────────────────────────────────
    shut = V((2.3, -2.35, 2.6), (-0.02, 0.15, 0.2), 42, (500, 940))
    ret = w("B05.2", "42nd") - 0.1
    name = from_view(W.NAME)
    back = V((0.3, -6.4, 3.4), (0.0, 0.5, 0.7), 52)
    # from the west of the street and yawed: a free-flowing avenue runs across the upper middle and
    # the cross traffic streams above the caption band
    low = V((-2.6, -11.0, 8.0), (0.7, -2.2, 0.0), 50, (590, 715))
    split = w("B05.1", "split")
    keys += [
        (b51 + 0.56, shut), (b51 + 2.3, nudge(shut, 0.08)), (split + 0.8, w84), (b52 - 0.1, nudge(w84, 0.065)),
        (b52 + 0.95, name), (ret - 0.5, nudge(name, 0.05)), (ret + 1.6, back),
        (b53 + 1.1, low), (b53 + 3.2, nudge(low, 0.05)), (T.end + 0.8, FRAME0),
    ]

    rig = Rig(keys)
    rig.shakes = [(t_slam, 0.045), (shortcut + 0.45, 0.04), (eighty, 0.05), (w("B05.1", "close"), 0.035)]
    return rig
