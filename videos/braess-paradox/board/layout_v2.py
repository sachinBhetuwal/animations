"""Stills for the redrawn town (2026-11-28): home, bridges and work on one line, the long roads
wide half-loops. From the video's folder:

    PYTHONPATH=<workspace> <manimgx python> board/layout_v2.py [names]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]

import lookdev as L  # noqa: E402  (also sets the paths and the frame size)

import cars as C
import marks as K
import stage
import town

m, np, signs, X, Q = L.m, L.np, L.signs, L.X, L.Q
OUT = HERE / "layout_v2"
LONG = ("long_l", "long_r")


def car(road, share, i=0, lane=0.0, brake=False):
    x, y, z, yaw, pitch = town.place(road, share * town.ROADS[road].length, lane)
    return C.Car(x, y, z, yaw, 0.47, X["town_cars"][i % len(X["town_cars"])], pitch=pitch, brake=brake,
                 kind=L.TOWN_KINDS[i % len(L.TOWN_KINDS)], girth=1.2)


def free(road, shares, i=0):
    """A long road: two lanes, the cars far apart."""
    return [car(road, k, i + j, town.LANE * (1 if j % 2 else -1)) for j, k in enumerate(shares)]


def quiet(i=0, road="bridge_l"):
    return [car(road, k, i + j) for j, k in enumerate((0.2, 0.5, 0.8))]


def packed(road, n=6, i=0):
    length = town.ROADS[road].length
    return [car(road, (length - 0.2 - L.SPACE * j) / length, i + j, brake=True) for j in range(n)]


def before():
    return (quiet(0, "bridge_l") + quiet(3, "bridge_r") + free("long_l", (0.2, 0.52, 0.58), 5)
            + free("long_r", (0.22, 0.28, 0.74), 1))


def signs_at(n, trip, color=None):
    face = signs.dots(((str(n), color or signs.AMBER, 2),))

    def one(which):
        def build(v):
            x, y = town.SIGN_SITES[which]
            return signs.board((x, y, 0.62), 0.62, face, min(v["phi"], 88), yaw=np.radians(v["theta"] + 90), posts=1)

        return build

    def clock(v):
        x, y = town.SIGN_SITES["trip"]
        return signs.board((x, y, 1.1), 2.5, L.trip_face(trip, color), v["phi"], yaw=np.radians(v["theta"] + 90))

    return [one("left"), one("right"), clock]


def barely(name):
    return L.SHOTS[name]


WIDE = stage.view_of("town_wide", phi=36, zoom=0.79, pin=(0.0, 0.75, 0.0), at=(480, 820))
GOLDBLUE = L.ROLE
OPEN = {**L.ROLE, "short": L.MINT}
RED = {**L.ROLE, "bridge_l": (Q("jam"), 1.0, 0.075), "bridge_r": (Q("jam"), 1.0, 0.075), "short": L.MINT}
RING = "#FFFFFF"

SHOTS = {
    "a_before": L.T(WIDE, strips=GOLDBLUE, cars=before, signs_=lambda: signs_at(3, "65") + [L.places()]),
    "b_shortcut": L.T(WIDE, strips=OPEN, short=0.0, cars=before, signs_=lambda: signs_at(3, "65")),
    "c_jam": L.T(WIDE, strips=RED, short=0.0, extra=L.jam_decks, sun=0.85, warm=False,
                 cars=lambda: packed("bridge_l") + packed("bridge_r", 6, 3),
                 signs_=lambda: signs_at(6, "80", Q("jam"))),
    # close: one lane beside two
    "d_fork": L.T(L.S((1.5, -2.6, 5.2), (1.4, 2.9, 0.0), 50, (500, 900)), strips=GOLDBLUE,
                  cars=lambda: packed("bridge_l", 6) + free("long_r", (0.1, 0.22, 0.36, 0.5, 0.62), 2)),
}


def render(name):
    build = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build(self)
            self.wait(0.1)

    OUT.mkdir(exist_ok=True)
    L.stills.grab(Still, ["end"])["end"].convert("RGB").save(OUT / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHOTS):
        render(n)
