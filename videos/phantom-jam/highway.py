"""S07's world: a morning highway on the edge of town, three lanes each way, an on-ramp on the
near side, a dot-matrix gantry over the lanes, houses and trees behind (braess Kenney CC0 models,
repainted). 1 unit = 4 m, traffic drives along +x in the near lanes (y < 0)."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image

import world as W  # noqa: F401  (puts braess on the path)
import cars as C
import models as MD
import shapes as G
import signs as SG
from look import LOOK

X = LOOK.extra
LANE = 0.9
NEAR = [-0.75 - LANE * (k + 0.5) for k in range(3)]  # lane centres, near carriageway (+x)
FAR = [0.75 + LANE * (k + 0.5) for k in range(3)]  # far carriageway (-x)
EDGE = 0.75 + 3 * LANE  # 3.45
RAMP_Y0 = -(EDGE + 0.2)
# the on-ramp's mouth: its edge meets the road at MEET, runs beside lane 3, then tapers away
MEET, TAPER0, TAPER1 = -8.8, 4.0, 14.0


@lru_cache(maxsize=None)
def _asphalt():
    h, w = 512, 4096
    n = 0.30 + 0.05 * (G.fbm(h, w, 64, 71, 4) - 0.5) + 0.03 * (np.random.default_rng(2).random((h, w)) - 0.5)
    col = np.stack([n, n * 1.01, n * 1.05], -1)
    return G.frozen((np.clip(np.dstack([col, np.ones((h, w))]), 0, 1) * 255).astype(np.uint8))


@lru_cache(maxsize=None)
def _fields():
    n = 2048
    big = G.fbm(n, n, 256, 91, 5)
    mid = G.fbm(n, n, 48, 93, 4)
    tones = np.array([G.rgb(t) for t in ("#6FA238", "#86B545", "#B7B25A", "#5E9433", "#7BAA40")])
    code = (big * 7 + mid * 3).astype(int) % len(tones)
    col = tones[code] * (0.85 + 0.3 * mid)[..., None]
    return G.frozen((np.clip(np.dstack([col, np.ones((n, n))]), 0, 1) * 255).astype(np.uint8))


def _quad(x0, x1, y0, y1, z=0.0):
    V = np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], float)
    return V, np.array([[0, 1, 2], [0, 2, 3]])


def prop(kit, name, x, y, yaw=0.0, size=1.0, z=0.0, paint=None):
    V, F, Cc, part, _ = MD.load(kit, name)
    Cc = Cc.copy()
    for mat, color in (paint or {}).items():
        Cc[part == mat] = G.rgb(color)
    c, s_ = np.cos(yaw), np.sin(yaw)
    Wv = V * size @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]) + [x, y, z]
    mob = m.MeshMobject(Wv, F, vertex_colors=np.c_[Cc, np.ones(len(V))])
    mob.set_material(m.Material(roughness=0.7, reflectance=0.3))
    return mob


def road() -> m.Group:
    L = 70.0
    V, F = _quad(-L, L, -EDGE - 0.35, EDGE + 0.35, 0.0)
    U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
    asphalt = G.textured(V, F, U, _asphalt(), roughness=0.8, reflectance=0.3)
    paint = []
    for sgn in (-1, 1):
        paint.append(G.box((0, sgn * 0.78, 0.004), (2 * L, 0.05, 0.004)))  # solid edge lines
        if sgn > 0:
            paint.append(G.box((0, EDGE, 0.004), (2 * L, 0.05, 0.004)))
        else:  # broken where the ramp joins: cars cross it there
            for a, b in ((-L, MEET), (TAPER1 - 1.0, L)):
                paint.append(G.box(((a + b) / 2, -EDGE, 0.004), (b - a, 0.05, 0.004)))
            for x in np.arange(MEET + 0.35, TAPER1 - 1.2, 0.8):
                paint.append(G.box((x + 0.2, -EDGE, 0.0055), (0.4, 0.07, 0.003)))
        for k in (1, 2):  # dashed lane lines
            y = sgn * (0.75 + LANE * k)
            for x in np.arange(-L, L, 3.0):
                paint.append(G.box((x, y, 0.004), (0.75, 0.04, 0.004)))
    lines = G.solid(paint, "#EDEDE6", roughness=0.6)
    median = G.solid([G.box((0, 0, 0.12), (2 * L, 0.18, 0.24)), G.box((0, 0, 0.03), (2 * L, 0.34, 0.06))], "#B9B6AE",
                     roughness=0.8)
    verge = []
    y = EDGE + 0.32  # guard rails on posts; the far one runs straight
    verge.append(G.box((0, y, 0.17), (2 * L, 0.03, 0.07)))
    for x in np.arange(-L, L, 1.0):
        verge.append(G.box((x, y, 0.09), (0.04, 0.04, 0.18)))
    # the near one stops where the ramp meets the road and carries on round the outside of the mouth
    for a, b in ((-L, MEET - 0.6), (TAPER1, L)):
        verge.append(G.box(((a + b) / 2, -y, 0.17), (b - a, 0.03, 0.07)))
        for x in np.arange(a, b, 1.0):
            verge.append(G.box((x, -y, 0.09), (0.04, 0.04, 0.18)))
    rail = [(x, min(ramp_edges(x)[0] - 0.32, -y)) for x in np.linspace(MEET + 0.4, TAPER1, 48)]
    for (x0, y0), (x1, y1) in zip(rail, rail[1:]):
        verge.append(G.beam((x0, y0, 0.17), (x1, y1, 0.17), 0.03, 0.07))
    for x, yy in rail[::3]:
        verge.append(G.box((x, yy, 0.09), (0.04, 0.04, 0.18)))
    rails = G.solid(verge, "#A9AFB5", roughness=0.35, metallic=0.7)
    return m.Group(asphalt, lines, median, rails)


def ramp() -> m.Group:
    """The on-ramp: a single lane coming in from the near side at a shallow angle, running into a
    short lane beside the road that tapers away; one asphalt with the road, an edge line along it."""
    xs = np.r_[np.linspace(-30, MEET, 48), np.linspace(MEET, TAPER1, 72)[1:]]
    edges = [ramp_edges(x) for x in xs]
    n = len(xs)
    V = np.array([(x, o, 0.002) for x, (o, _) in zip(xs, edges)] + [(x, i, 0.002) for x, (_, i) in zip(xs, edges)])
    F = np.array([f for k in range(n - 1) for f in ((k, k + 1, n + k + 1), (k, n + k + 1, n + k))])
    u = (xs + 70.0) / 140.0  # the road's own texture mapping, so the two read as one surface
    U = np.r_[np.c_[u, np.full(n, 0.04)], np.c_[u, np.full(n, 0.17)]]
    asphalt = G.textured(V, F, U, _asphalt(), roughness=0.8, reflectance=0.3)
    lines = []
    for k in range(n - 1):
        (o0, i0), (o1, i1) = edges[k], edges[k + 1]
        x0, x1 = xs[k], xs[k + 1]
        if o0 < -EDGE - 0.08:  # the outer edge, until it runs into the road's own line
            lines.append(G.beam((x0, o0 + 0.05, 0.005), (x1, o1 + 0.05, 0.005), 0.05, 0.002))
        if x1 <= MEET + 1e-6:  # the inner edge, up to where the two roads touch
            lines.append(G.beam((x0, i0 - 0.05, 0.005), (x1, i1 - 0.05, 0.005), 0.05, 0.002))
    return m.Group(asphalt, G.solid(lines, "#EDEDE6", roughness=0.6))


RAMP_STOP = (-12.0, None)


def ramp_y(x):
    t = np.clip((x + 30) / 26, 0, 1)
    return RAMP_Y0 - 3.2 * (1 - t) ** 1.6 - 0.45


def ramp_edges(x):
    """(outer, inner) y of the ramp's asphalt at x. The inner edge never passes lane 3's line."""
    c = ramp_y(x) + 0.15 * float(np.clip((x + 6.0) / 4.0, 0, 1))
    outer, inner = c - 0.5, c + 0.5
    k = float(np.clip((x - TAPER0) / (TAPER1 - TAPER0), 0, 1))
    k = k * k * (3 - 2 * k)
    outer = outer * (1 - k) + (-EDGE - 0.02) * k
    if x > MEET:
        inner = -EDGE
    return float(outer), float(inner)


def ramp_meter(state="red") -> m.Group:
    x = RAMP_STOP[0]
    y = ramp_y(x) - 0.75
    pole = G.solid([G.cyl((x, y, 0.55), 0.035, 1.1), G.box((x, y + 0.07, 1.0), (0.14, 0.1, 0.38))], "#30343A",
                   roughness=0.5, metallic=0.4)
    lamps = []
    for k, (col, on) in enumerate((("#FF2A2A", state == "red"), ("#3DFF7A", state == "green"))):
        c = (x - 0.075, y + 0.07, 1.1 - k * 0.17)
        lamps.append(G.solid([G.cyl(c, 0.05, 0.01, axis="x", n=20)], col if on else G.mix(col, "#111111", 0.8),
                             lit=False))
    stop = G.solid([G.box((x + 0.05, ramp_y(x), 0.006), (0.1, 0.95, 0.004))], "#EDEDE6")
    plate = SG.board((x - 0.06, y + 0.07, 0.62), 0.42, SG.dots((("1 CAR", "#F2F2F2", 1), ("PER", "#F2F2F2", 1),
                                                                 ("GREEN", "#3DFF7A", 1))),
                     phi=90, posts=1, ground=0.0, frame="#E8EDE8", depth=0.02, glow=True, rim=0.02,
                     yaw=-np.pi / 2)
    return m.Group(pole, *lamps, stop, plate)


def gantry(face: np.ndarray, x: float = 8.0) -> m.Group:
    parts = []
    for y in (-(EDGE + 0.5), EDGE + 0.5):
        parts.append(G.box((x, y, 1.05), (0.16, 0.16, 2.1)))
    for z in (1.95, 2.25):
        parts.append(G.box((x, 0, z), (0.1, 2 * EDGE + 1.0, 0.08)))
    for y in np.linspace(-EDGE - 0.4, EDGE + 0.4, 18):
        parts.append(G.beam((x, y, 1.95), (x, y + 0.35, 2.25), 0.04, 0.04))
    steel = G.solid(parts, "#9DA3A8", roughness=0.4, metallic=0.7)
    sign = SG.board((x - 0.1, -(0.75 + 1.5 * LANE), 2.1), 2.2, face, phi=90, posts=1, ground=2.0, frame="#22262B",
                    depth=0.12, glow=True, rim=0.06, yaw=-np.pi / 2)
    return m.Group(steel, sign)


def time_face(t: str):
    return SG.dots(((t, SG.AMBER, 2),))


@lru_cache(maxsize=None)
def scenery() -> m.Group:
    V, F = _quad(-90, 90, -90, 90, -0.01)
    U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
    ground = G.textured(V, F, U, _fields(), roughness=0.95, reflectance=0.2)
    import toy as T

    sky = T.sky(95.0, 0.0)  # a wall, no lid: a dome shades the road from the sun
    rng = np.random.default_rng(12)
    things = []
    roofs = ["#7A3B2E", "#3F4A57", "#5B4636", "#8A4B3A"]
    walls = ["#E8DCC6", "#D7C9AE", "#C9D2D6", "#EFE6D6"]
    for row, y0 in enumerate((9.0, 13.0, 17.5)):  # a suburb across the road
        for x in np.arange(-40, 45, 3.4 + row):
            k = int(rng.integers(1, 22))
            things.append(prop("suburban", f"house_type{k:02d}", x + rng.normal(0, 0.4), y0 + rng.normal(0, 0.5),
                               -np.pi / 2 + rng.normal(0, 0.1), 1.6,
                               paint={"_defaultMat": walls[k % 4], "roof": roofs[k % 4], "window": "#35566E"}))
    for _ in range(140):
        x, y = rng.uniform(-45, 45), rng.choice([rng.uniform(5, 22), rng.uniform(-22, -6.5)])
        if -32 < x < 0 and -7.5 < y < -4:
            continue
        things.append(prop("suburban", "tree_large" if rng.random() < 0.6 else "tree_small", x, y, rng.uniform(0, 6),
                           rng.uniform(1.4, 2.4), paint={"leaves": G.mix("#4F7A2C", "#7EA03E", rng.random())}))
    return m.Group(ground, sky, *things)


def car(x, lane_y, brake=False, i=0, color=None, kind=None):
    kinds = ("sedan", "hatch", "suv", "sedan", "van", "hatch", "sports", "suv")
    return C.Car(x, lane_y, 0.0, 0.0 if lane_y < 0 else np.pi, 1.0, color or X["highway_cars"][i % 8],
                 kind=kind or kinds[(i * 5) % 8], brake=brake, girth=1.0)
