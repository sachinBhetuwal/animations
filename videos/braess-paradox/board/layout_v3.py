"""Stills for the mountain town (2026-11-28): slim narrow ways with a bridge over a lake each, broad
long roads round a mountain each. From the video's folder:

    PYTHONPATH=<workspace> <manimgx python> board/layout_v3.py [names]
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
OUT = HERE / "layout_v3"
LONG = ("long_l", "long_r")


def car(road, share, i=0, side=0, brake=False):
    d = share * town.ROADS[road].length
    lane = town.LANE * side * town.broad(road, d) if side else 0.0
    x, y, z, yaw, pitch = town.place(road, d, lane)
    return C.Car(x, y, z, yaw, 0.47, X["town_cars"][i % len(X["town_cars"])], pitch=pitch, brake=brake,
                 kind=L.TOWN_KINDS[i % len(L.TOWN_KINDS)], girth=1.2)


def free(road, shares, i=0):
    """A long road: two lanes, the cars far apart."""
    return [car(road, k, i + j, 1 if j % 2 else -1) for j, k in enumerate(shares)]


def quiet(i=0, road="bridge_l"):
    return [car(road, k, i + j) for j, k in enumerate((0.2, 0.5, 0.8))]


def packed(road, n=6, i=0):
    length = town.ROADS[road].length
    return [car(road, (length - 0.22 - L.SPACE * j) / length, i + j, brake=True) for j in range(n)]


def before():
    return (quiet(0, "bridge_l") + quiet(3, "bridge_r") + free("long_l", (0.16, 0.43, 0.49, 0.8), 5)
            + free("long_r", (0.2, 0.26, 0.57, 0.83), 1))


def signs_at(n, trip, color=None):
    face = signs.dots(((str(n), color or signs.AMBER, 2),))

    def one(which):
        def build(v):
            x, y = town.SIGN_SITES[which]
            return signs.board((x, y, 0.55), 0.52, face, min(v["phi"], 88), yaw=np.radians(v["theta"] + 90), posts=1)

        return build

    def clock(v):
        x, y = town.SIGN_SITES["trip"]
        return signs.board((x, y, 0.82), 2.3, L.trip_face(trip, color), v["phi"], yaw=np.radians(v["theta"] + 90))

    return [one("left"), one("right"), clock]


def places():
    def build(v):
        out = []
        for name in ("home", "work"):
            x, y = town.SIGN_SITES[name]
            out.append(signs.board((x, y, 0.7), 1.3, signs.green(((name.upper(), 150),)), v["phi"], posts=1,
                                   yaw=np.radians(v["theta"] + 90), frame="#E8EDE8", glow=False, rim=0.015))
        return m.Group(*out)

    return build


def barely(name):
    return L.SHOTS[name]


WIDE = stage.view_of("town_wide", phi=36, zoom=0.84, pin=(0.0, 0.65, 0.0), at=(480, 782))
GOLDBLUE = L.ROLE
OPEN = {**L.ROLE, "short": L.MINT}
RED = {**L.ROLE, "bridge_l": (Q("jam"), 1.0, 0.075), "bridge_r": (Q("jam"), 1.0, 0.075), "short": L.MINT}
RING = "#FFFFFF"

SHOTS = {
    "a_before": L.T(WIDE, strips=GOLDBLUE, cars=before, signs_=lambda: signs_at(3, "65") + [places()]),
    "b_shortcut": L.T(WIDE, strips=OPEN, short=0.0, cars=before, signs_=lambda: signs_at(3, "65"),
                      extra=lambda: [K.deck("short", Q("shortcut"), 0.55), town.culvert()]),
    "c_jam": L.T(WIDE, strips=RED, short=0.0, extra=lambda: [*L.jam_decks(), K.deck("short", Q("shortcut"), 0.55), town.culvert()],
                 sun=0.85, warm=False,
                 cars=lambda: packed("bridge_l") + packed("bridge_r", 6, 3),
                 signs_=lambda: signs_at(6, "80", Q("jam"))),
    # close: the thin way over the lake beside the broad road going round the mountain
    "d_fork": L.T(L.S((0.5, -2.4, 4.6), (0.55, 2.55, 0.1), 52, (500, 900)), strips=GOLDBLUE,
                  cars=lambda: packed("bridge_l", 4) + free("long_r", (0.1, 0.2, 0.33, 0.5, 0.56), 2)),
    "e_mountain": L.T(L.S((4.9, -1.3, 2.7), (1.15, 2.4, 0.3), 50, (500, 960)), strips=GOLDBLUE,
                      cars=lambda: quiet(0, "bridge_l") + free("long_r", (0.34, 0.5, 0.56, 0.74, 0.9), 1)),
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
