"""Stills of draft 4's time signs in the current town (2026-11-28). From the video's folder:

    PYTHONPATH=<workspace> <manimgx python> board/signs_v4.py [names]

Fixed times are paint (long road 45, shortcut 0), changing times are lamps (a sign per bridge, with
a place for each of its six cars), and a trip is an addition on the big sign, each part in the
colour of the place it comes from.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]

import layout_v3 as V3  # noqa: E402  (brings lookdev, which sets the paths and the frame size)

import marks as K
import stage
import town

L = V3.L
m, np, signs, Q = L.m, L.np, L.signs, L.Q
OUT = HERE / "signs_v4"

GOLD, BLUE, WHITE = signs.AMBER, "#5CC4FF", "#FFF3DC"
RED, GREEN = Q("jam"), Q("clear")
PAINT_LONG, PAINT_SHORT = "#7FD2FF", "#F2FFFA"

# where each time stands
ROAD_45 = {"long_r": 2.05, "long_l": 7.75}  # middle of the lettering, along the road
BRIDGE_SIGN = {"bridge_l": (-1.36, 2.12), "bridge_r": (1.36, -1.98)}  # in the river, outer side


def paint45(road):
    return signs.road_paint(road, ROAD_45[road], "45", 0, 0.66, PAINT_LONG)


def paint0():
    return signs.road_paint("short", town.ROADS["short"].length / 2, "0", 0, 0.36, PAINT_SHORT)


def paints(short=False):
    out = [paint45("long_l"), paint45("long_r")]
    return out + ([paint0()] if short else [])


def bridge(road, minutes, cars, color=GOLD, width=0.86):
    def build(v):
        face = signs.bridge_face(minutes, cars, color)
        x, y = BRIDGE_SIGN[road]
        z = width * face.shape[0] / face.shape[1] / 2 + 0.16
        return signs.board((x, y, z), width, face, min(v["phi"], 80), ground=town.BED_Z, posts=2,
                           yaw=np.radians(v["theta"] + 90), rim=0.045)

    return build


def both(minutes, cars, color=GOLD, **kw):
    return [bridge(r, minutes, cars, color, **kw) for r in ("bridge_l", "bridge_r")]


def total(rows, px, py, width_px, lift=0.45):
    """The trip sign: a roadside billboard standing on short posts behind the village, drawn with
    its middle at pixel (px, py), `width_px` wide."""
    face = signs.sum_face(rows)

    def build(v):
        width = 4.0
        for _ in range(8):
            z = width * face.shape[0] / face.shape[1] / 2 + lift
            x, y = stage.stand(v, px, py, z)
            right = np.array([-np.sin(np.radians(v["theta"])), np.cos(np.radians(v["theta"])), 0.0])
            a = np.array(stage.project(None, v, np.array([x, y, z]) - right * width / 2))
            b = np.array(stage.project(None, v, np.array([x, y, z]) + right * width / 2))
            width *= width_px / np.linalg.norm(b - a)
        print(f"trip sign at ({x:.2f}, {y:.2f}, {z:.2f}) width {width:.2f}", flush=True)
        return signs.board((x, y, z), width, face, min(v["phi"], 80), posts=2, yaw=np.radians(v["theta"] + 90))

    return build


def row(a, b, c, ca, cb, cc, op=WHITE):
    """a + b = c; a colour of None leaves that part dark."""
    return ((a, ca), ("+", op if cb else None), (b, cb), ("=", op if cc else None), (c, cc))


OLD = row("20", "45", "65", GOLD, BLUE, WHITE)
EIGHTY = row("40", "40", "80", RED, RED, RED)
DIM = row("20", "45", "65", "#B07C16", "#3E87B0", "#B8AE9C", "#B8AE9C")


def mine(road, share, ring=True):
    return L.you(road, share, ring)


def ring_on(road, share, color, side=0):
    d = share * town.ROADS[road].length
    x, y, z, *_ = town.place(road, d, -side * town.LANE * town.broad(road, d))
    return K.ring(x, y, z, 0.46, color, 0.036)


def closed():
    """Barriers as big as the road is wide, across both ends of the shortcut and its middle."""
    path = town.ROADS["short"]
    out = []
    for s in (0.24, path.length / 2, path.length - 0.24):
        p, yaw = path.at(s)
        out.append(L.city.barrier_row(0.0, half=0.30, n=1, yaw=yaw + np.radians(90), center=(p[0], p[1]),
                                      scale=0.9, lit=False))
    return out


def half_jam():
    return V3.packed("bridge_l") + V3.packed("bridge_r", 6, 3)


WIDE = stage.view_of("town_wide", phi=36, zoom=0.80, pin=(0.0, 0.65, 0.0), at=(485, 862))
WIDE_R = stage.view_of("town_wide", phi=36, theta=-84, zoom=0.80, pin=(0.0, 0.65, 0.0), at=(485, 868))
GOLDBLUE, OPEN, REDS = V3.GOLDBLUE, V3.OPEN, V3.RED
CLEAR = {**GOLDBLUE, "bridge_l": (GREEN, 1.0, 0.075), "bridge_r": (GREEN, 1.0, 0.075)}
JAMKW = dict(strips=REDS, short=0.0, sun=0.85, warm=False)


def shortcut():
    return [K.deck("short", Q("shortcut"), 0.45), town.culvert()]


def flow(left=(0.17, 0.36, 0.55)):
    """Three cars on each bridge, cars spread on the long roads clear of the lettering."""
    return (V3.quiet(0, "bridge_l") + V3.quiet(3, "bridge_r") + V3.free("long_l", left, 5)
            + V3.free("long_r", (0.38, 0.5, 0.68, 0.86), 1))


SHOTS = {
    # B02.3  the fixed time is painted on the road
    "1_road45": L.T(L.S((-1.15, -7.7, 3.7), (-1.55, -3.9, 0.0), 50, (505, 900)), strips=GOLDBLUE,
                    cars=lambda: V3.free("long_l", (0.43, 0.53, 0.615, 0.95), 2), extra=lambda: [paint45("long_l")]),
    # B02.3  the bridge's time climbs with its cars
    "2_bridge40": L.T(L.S((-0.35, -2.5, 3.5), (-0.85, 2.0, 0.35), 40, (500, 880)),
                      strips={k: v for k, v in GOLDBLUE.items() if k != "bridge_l"}, cars=lambda: V3.packed("bridge_l"),
                      extra=lambda: [K.deck_tinted("bridge_l", RED)],
                      signs_=lambda: [bridge("bridge_l", 40, 6, RED)]),
    # B02.4  one car's trip adds up along its way
    "3_sum_building": L.T(WIDE, strips=GOLDBLUE, cars=lambda: flow((0.12, 0.27, 0.42)), mine=lambda: mine("long_l", 0.615),
                          extra=paints,
                          signs_=lambda: [*both(20, 3), total((row("20", "45", "65", GOLD, BLUE, None),), 520, 345, 690)]),
    "4_sum65": L.T(WIDE, strips=GOLDBLUE, cars=flow, mine=lambda: mine("long_l", 0.955),
                   extra=paints,
                   signs_=lambda: [*both(20, 3), total((OLD,), 520, 345, 690)]),
    # B03.1  the shortcut takes no time
    "5_shortcut0": L.T(L.S((0.35, -3.05, 3.9), (0.0, 0.3, 0.1), 52, (525, 920)), strips={**OPEN, "long_l": GOLDBLUE["long_l"],
                       "long_r": GOLDBLUE["long_r"]}, short=0.0,
                       cars=lambda: [V3.car("short", 0.99, 0)] + V3.quiet(1, "bridge_l")[:2] + V3.quiet(4, "bridge_r")[1:],
                       extra=lambda: [*shortcut(), paint0()]),
    # B03.3  a packed bridge against a long road
    "6_race40_45": L.T(L.S((1.0, -3.5, 8.4), (0.55, 2.35, 0.0), 60, (475, 780)), strips={**OPEN,
                       "long_r": GOLDBLUE["long_r"], "long_l": GOLDBLUE["long_l"]}, short=0.0,
                       cars=lambda: V3.packed("bridge_l") + V3.free("long_r", (0.62,), 2),
                       extra=lambda: [*shortcut(), paint45("long_r"), ring_on("bridge_l", 0.922, "#FFE08A"),
                                      ring_on("long_r", 0.62, Q("long"), 1), paint0()],
                       signs_=lambda: [bridge("bridge_l", 40, 6)]),
    # B04.4  two bridges at 40, set under the old trip
    "7_sum80": L.T(WIDE_R, cars=half_jam, extra=lambda: [*L.jam_decks(), town.culvert(), *paints(True)],
                   signs_=lambda: [*both(40, 6, RED), total((DIM, EIGHTY), 520, 345, 690)], **JAMKW),
    # B04.6  going back is 85
    "8_sum85": L.T(L.S((-0.55, -11.2, 7.9), (-0.55, -0.55, 0.0), 52, (500, 900)),
                   cars=lambda: V3.packed("bridge_l", 5, 1) + V3.packed("bridge_r", 6, 3),
                   mine=lambda: mine("long_l", 0.93),
                   extra=lambda: [*L.jam_decks(), town.culvert(), paint45("long_l"), paint0()],
                   signs_=lambda: [*both(40, 6, RED),
                                   total((EIGHTY, row("40", "45", "85", RED, BLUE, RED)), 520, 345, 690)], **JAMKW),
    # B05.1  closed again: 20, and the trip is back to 65
    "9_back65": L.T(WIDE_R, strips=CLEAR, short=0.0, cars=flow,
                    extra=lambda: [K.deck("bridge_l", GREEN, 0.4), K.deck("bridge_r", GREEN, 0.4), *paints(),
                                   town.culvert(), *closed()],
                    signs_=lambda: [*both(20, 3, GREEN),
                                    total((row("20", "45", "65", GREEN, BLUE, GREEN),), 590, 285, 640)]),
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
