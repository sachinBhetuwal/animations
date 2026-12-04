"""The town: fields, two lakes, two narrow ways with a slim bridge each, two long broad roads that go
round a mountain each, the shortcut, houses at home, blocks at work, model trees, low hills.
World units, z up, +y = north = up the screen.

The layout is the argument (reference/script-craft.md): left way = bridge then long road, right way
= long road then bridge, the shortcut joins the far end of the first to the near end of the second.
A long road is three times as wide as a narrow one (it forks and merges at that narrow width) and
about three and a half times as long; the shortcut is the shortest piece."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import city
import models as MD
import shapes as G

S, A, B, E = (np.array(p, float) for p in ((-0.2, 3.45), (-0.65, 0.6), (0.65, -0.35), (0.25, -3.4)))
WATER_Z, BED_Z = -0.13, -0.36
# one river, as (x, y, half width): in from the west, under the left bridge, down between the two
# mountains, under the right bridge and away east. Only the two bridges and the shortcut cross it.
RIVER = ((-18.0, 3.0, 0.55), (-6.0, 2.4, 0.55), (-3.9, 2.12, 0.55), (-2.2, 2.16, 0.55), (-1.05, 2.05, 0.53),
         (-0.42, 1.92, 0.47), (-0.06, 1.45, 0.33), (0.03, 0.75, 0.29), (0.01, 0.1, 0.29), (-0.02, -0.65, 0.29),
         (0.02, -1.35, 0.33), (0.36, -1.84, 0.47), (1.05, -1.98, 0.53), (2.2, -2.04, 0.55), (3.9, -2.1, 0.55),
         (6.0, -2.4, 0.55), (18.0, -3.0, 0.55))
EXT = (-11.0, 11.0, -11.5, 13.5)  # the painted ground: x0, x1, y0, y1
PPU = 112  # texture pixels per unit
CORE = (4.15, 5.9)  # the meadow the town stands in: no fields inside this ellipse


# ── paths ────────────────────────────────────────────────────────────────────────────────
class Path:
    def __init__(self, pts):
        p = np.asarray(pts, float)
        self.p = p
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        self.length = float(self.s[-1])

    def at(self, s):
        """Position (x, y) and heading at distance s along the road."""
        s = float(np.clip(s, 0, self.length))
        i = int(np.clip(np.searchsorted(self.s, s, "right") - 1, 0, len(self.p) - 2))
        k = (s - self.s[i]) / max(self.s[i + 1] - self.s[i], 1e-9)
        d = self.p[i + 1] - self.p[i]
        return self.p[i] + d * k, float(np.arctan2(d[1], d[0]))


def spline(ctrl, n=24):
    """Catmull-Rom through the control points."""
    c = np.asarray(ctrl, float)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2
                          + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    out.append(c[-2][None])
    return Path(np.concatenate(out))


def straight(a, b, n=80):
    t = np.linspace(0, 1, n)[:, None]
    return Path(a + (b - a) * t)


def radius(p):
    """The radius of the bend at every inner point of a line."""
    a, b, c = p[:-2], p[1:-1], p[2:]
    u, v, w = b - a, c - b, c - a
    cross = np.abs(u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0])
    return np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1) * np.linalg.norm(w, axis=1) / (2 * cross + 1e-12)


def eased(path: Path, tightest: float, step: float = 0.04) -> Path:
    """The same road with no bend tighter than `tightest` (a broad road's inner edge would fold
    over itself): points move toward their neighbours' middle where the bend is too sharp."""
    s = np.linspace(0, path.length, int(path.length / step) + 1)
    p = np.array([path.at(k)[0] for k in s])
    for _ in range(4000):
        sharp = np.r_[False, radius(p) < tightest, False]
        if not sharp.any():
            break
        near = sharp.copy()
        for k in (1, 2, 3):
            near[k:] |= sharp[:-k]
            near[:-k] |= sharp[k:]
        near[[0, 1, -2, -1]] = False
        mid = p.copy()
        mid[1:-1] = (p[:-2] + p[2:]) / 2
        p[near] += 0.5 * (mid[near] - p[near])
    return Path(p)


_LONG_R = [S, (0.55, 4.25), (1.6, 4.45), (2.5, 3.95), (2.55, 3.1), (1.95, 2.35), (2.25, 1.5), (2.95, 0.75),
           (2.75, -0.15), (1.75, -0.6), B]
_LONG_L = [A, (-1.55, 0.75), (-2.4, 0.35), (-2.9, -0.55), (-2.35, -1.35), (-1.85, -2.2), (-2.55, -3.0),
           (-2.5, -3.9), (-1.55, -4.35), (-0.45, -4.15), E]
ROADS = {
    "bridge_l": spline([S, (-0.44, 2.02), A], 60),
    "long_r": eased(spline(_LONG_R, 40), 0.62),
    "bridge_r": spline([B, (0.46, -1.9), E], 60),
    "long_l": eased(spline(_LONG_L, 40), 0.62),
    "short": straight(A, B),
}
# "bridge_*" is a whole narrow way, approaches and all; only its middle stands over the water
WIDTH = {"bridge_l": 0.32, "bridge_r": 0.32, "long_l": 0.96, "long_r": 0.96, "short": 0.46}
LANE = 0.23  # a long road's two lanes, this far either side of its middle
FORK, TAPER = 0.40, 1.0  # a broad road's width at its ends, and how far it takes to open out


def broad(name: str, s: float) -> float:
    """0 at a long road's ends, 1 where it has its full width."""
    k = float(np.clip(min(s, ROADS[name].length - s) / TAPER, 0, 1))
    return k * k * (3 - 2 * k)


def half_at(name: str, s: float) -> float:
    if not name.startswith("long"):
        return WIDTH[name] / 2
    return (FORK + (WIDTH[name] - FORK) * broad(name, s)) / 2


DECK = 0.15  # how high a bridge deck rises


@lru_cache(maxsize=None)
def span(name: str) -> tuple[float, float]:
    """The stretch of a narrow way that stands over its lake, with a little shore at each end."""
    path = ROADS[name]
    ss = np.linspace(0, path.length, 400)
    pts = np.array([path.at(s)[0] for s in ss])
    wet = ss[water_dist(pts[:, 0], pts[:, 1]) < 0.1]
    return float(wet.min() - 0.14), float(wet.max() + 0.14)


def deck_z(name: str, s: float) -> float:
    """Road height: the bridges ramp up over the water."""
    if not name.startswith("bridge"):
        return 0.022
    a, b = span(name)
    k = np.clip(min(s - a, b - s) / 0.5, 0, 1)
    return 0.022 + DECK * k * k * (3 - 2 * k)


def place(name: str, s: float, lane: float = 0.0):
    """(x, y, z, yaw, pitch) of a car at distance s on a road, `lane` units right of the middle."""
    path = ROADS[name]
    p, yaw = path.at(s)
    p = p + lane * np.array([np.sin(yaw), -np.cos(yaw)])
    z = deck_z(name, s)
    pitch = float(np.arctan((deck_z(name, s + 0.12) - deck_z(name, s - 0.12)) / 0.24))
    return float(p[0]), float(p[1]), z, yaw, pitch


# ── the ground ───────────────────────────────────────────────────────────────────────────
def _segdist(X, Y, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy)


def water_dist(X, Y):
    """Distance to the nearest water's edge (negative inside the water), with a wandering shore."""
    d = np.full(np.shape(X), 1e9)
    river = np.array(RIVER)
    pts = spline(river[:, :2], 10).p
    wide = np.interp(np.linspace(0, len(river) - 1, len(pts)), np.arange(len(river)), river[:, 2])
    for a, b, ha, hb in zip(pts[:-1], pts[1:], wide[:-1], wide[1:]):
        d = np.minimum(d, _segdist(X, Y, a, b) - (ha + hb) / 2)
    wob = 0.07 * np.sin(2.3 * X + 1.1 * Y) + 0.05 * np.sin(5.1 * X - 3.7 * Y + 1.3)
    return d - 0.6 * wob


def height(X, Y):
    d = water_dist(X, Y)
    k = np.clip((0.06 - d) / 0.3, 0, 1)
    z = BED_Z * k * k * (3 - 2 * k)
    far = np.clip((Y - 17) / 16, 0, 1)  # low hills along the horizon
    hills = 2.8 * far * (0.55 + 0.45 * np.sin(0.23 * X + 1.7) * np.sin(0.11 * X - 0.4) + 0.12 * np.sin(0.71 * X))
    return z + np.clip(hills, 0, None)


def hill_height(X, Y):
    """Height of the mountains (0 off them): two peaks each along a ridge, with broken flanks."""
    X, Y = np.asarray(X, float), np.asarray(Y, float)
    z = np.zeros(np.broadcast(X, Y).shape)
    for i, (cx, cy, a, b, ang, h) in enumerate(HILLS):
        u = (X - cx) * np.cos(ang) + (Y - cy) * np.sin(ang)
        v = -(X - cx) * np.sin(ang) + (Y - cy) * np.cos(ang)
        sgn = 1 if i == 0 else -1
        wob = 1 + 0.12 * np.sin(5.3 * u + 2.1 * i) * np.sin(7.1 * v + 1.0) + 0.07 * np.sin(11.7 * u - 9.3 * v)
        for du, share, reach in ((0.22 * sgn, 1.0, 0.8), (-0.48 * sgn, 0.7, 0.55)):
            r = np.hypot((u - du * b) / (reach * b), v / a) * wob
            z = np.maximum(z, share * h * np.clip(1 - r, 0, 1) ** 1.12)
    return z


def mountains() -> m.MeshMobject:
    """Faceted rock, like the trees: grass at the foot, bare stone above, snow on the tops."""
    rng = np.random.default_rng([G.SEED, 91])
    V, F, C, off = [], [], [], 0
    for cx, cy, a, b, ang, h in HILLS:
        step = 0.115
        u, v = np.meshgrid(np.arange(-b - step, b + 2 * step, step), np.arange(-a - 2 * step, a + 3 * step, step))
        u = u + rng.uniform(-0.035, 0.035, u.shape) + (np.arange(u.shape[0]) % 2)[:, None] * step / 2
        v = v + rng.uniform(-0.035, 0.035, v.shape)
        x = cx + u * np.cos(ang) - v * np.sin(ang)
        y = cy + u * np.sin(ang) + v * np.cos(ang)
        z = hill_height(x, y)
        z = np.where(z > 0.002, z + rng.normal(0, 0.028, z.shape) * np.clip(z / 0.3, 0, 1), -0.03)
        pts = np.stack([x, y, z], -1).reshape(-1, 3)
        ny, nx = u.shape
        i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
        tri = np.concatenate([np.stack([i, i + 1, i + nx + 1], 1), np.stack([i, i + nx + 1, i + nx], 1)])
        soup = pts[tri]
        soup = soup[soup[:, :, 2].max(1) > 0]
        mean = soup[:, :, 2].mean(1) / h
        tones = np.array([G.rgb(c) for c in ("#55782F", "#6C7038", "#847258", "#9A8A74", "#EEF1EC")])
        level = np.digitize(mean + rng.normal(0, 0.045, len(mean)), (0.14, 0.3, 0.52, 0.75))
        col = np.clip(tones[level] * (1 + rng.normal(0, 0.07, len(mean)))[:, None], 0, 1)
        n = len(soup)
        V.append(soup.reshape(-1, 3))
        F.append(np.arange(3 * n).reshape(-1, 3) + off)
        C.append(np.c_[np.repeat(col, 3, 0), np.ones(3 * n)])
        off += 3 * n
    mob = m.MeshMobject(np.concatenate(V), np.concatenate(F), vertex_colors=np.concatenate(C))
    mob.set_material(m.Material(roughness=0.92, reflectance=0.2))
    return mob


def _village():
    """Sixteen homes (one per driver) along a main street and a cross street north of S."""
    walls = ["#F3E8CF", "#E4D2B8", "#F6EFE0", "#D5E0DC", "#EFD6A6", "#E9C9B5"]
    roofs = ["#B8472F", "#4F5F70", "#C8603A", "#8E3A32", "#6A4636", "#556A52"]
    sites = [(-1.78, 4.28, 0.12), (-1.18, 4.18, 0.06), (-0.58, 4.12, 0.0), (0.58, 4.12, 0.0), (1.18, 4.18, -0.06),
             (1.78, 4.28, -0.12), (-1.55, 4.88, 0.1), (-0.96, 4.82, 0.04), (-0.42, 4.78, 0.0), (0.42, 4.78, 0.0),
             (0.96, 4.82, -0.04), (1.55, 4.88, -0.1), (-0.95, 5.38, 0.08), (-0.38, 5.34, 0.0), (0.38, 5.36, 0.0),
             (0.95, 5.38, -0.08)]
    out = []
    for i, (x, y, yaw) in enumerate(sites):
        x, y = x * 0.92 - 1.93, (y - 4.12) * 1.12 + 4.22
        w = (0.44, 0.40, 0.47, 0.42)[i % 4]
        out.append((x, y, yaw + (0.0, 0.05, -0.04)[i % 3], w, 0.32, walls[i % 6], roofs[(i * 5 + 1) % 6]))
    return out


HOUSES = _village()
LAMPS = ((-2.18, 4.82, 0.0), (-1.68, 5.5, np.pi), (-3.3, 5.15, -np.pi / 2), (-0.55, 5.15, -np.pi / 2))
STREETS = (((-0.2, 3.45), (-0.8, 4.12), (-1.55, 4.45), (-1.93, 4.95), (-1.93, 6.05)),
           ((-3.75, 4.91), (-2.75, 4.78), (-1.93, 4.75), (-1.05, 4.78), (-0.35, 4.91)))
BLOCKS = [  # work: x, y, width, depth, height, facade; a street runs east from E between two rows
    (1.38, -3.55, 0.50, 0.40, 0.62, "stone"), (1.98, -3.52, 0.52, 0.42, 0.92, "glass"),
    (2.6, -3.56, 0.50, 0.42, 0.55, "brick"), (3.18, -3.52, 0.48, 0.42, 0.46, "stone"),
    (0.78, -4.85, 0.50, 0.42, 0.44, "brick"), (1.4, -4.88, 0.54, 0.44, 0.60, "glass"),
    (2.04, -4.85, 0.52, 0.42, 0.42, "stone"), (2.66, -4.82, 0.48, 0.42, 0.50, "glass"),
    (3.26, -4.8, 0.46, 0.42, 0.40, "brick"),
]
AVENUE = ((0.25, -3.4), (0.55, -3.95), (1.15, -4.2), (2.3, -4.2), (3.6, -4.15))
FARM = (1.8, 0.56)
MILL = (-1.78, -0.5)
BOATS = ((-3.05, 2.12, 0.15), (3.25, -2.08, 3.3))
SIGN_SITES = {"trip": (1.15, 5.85), "home": (-3.0, 6.25), "work": (2.05, -2.78), "left": (0.78, 0.64),
              "right": (-0.88, -0.92)}
# the two mountains the long roads go round: centre, half width, half length, bearing, height
HILLS = ((0.92, 2.45, 0.46, 1.22, np.radians(73), 1.1), (-0.95, -2.45, 0.46, 1.22, np.radians(73), 1.1))


def _px(p):
    return ((p[0] - EXT[0]) * PPU, (EXT[3] - p[1]) * PPU)


def fields(X, Y):
    """The patchwork: for every point its field's id, and how near it is to a hedge (units)."""
    c, s = np.cos(0.16), np.sin(0.16)
    u = X * c + Y * s + 0.25 * np.sin(0.45 * Y)
    v = -X * s + Y * c + 0.22 * np.sin(0.5 * X)
    ch, cw = 1.55, 2.05
    j = np.floor(v / ch)
    uu = u / cw + 0.37 * np.mod(j, 3)
    i = np.floor(uu)
    edge = np.minimum(np.minimum(uu - i, 1 - (uu - i)) * cw, np.minimum(v / ch - j, 1 - (v / ch - j)) * ch)
    # the field's own middle, to decide whether the whole field is farmed
    vm = (j + 0.5) * ch
    um = (i + 0.5 - 0.37 * np.mod(j, 3)) * cw
    xm, ym = um * c - vm * s, um * s + vm * c
    farmed = (xm / CORE[0]) ** 2 + (ym / CORE[1]) ** 2 > 1.25
    code = np.mod(i * 7 + j * 13 + i * j * 3, 97).astype(int)
    return code, edge, farmed


@lru_cache(maxsize=None)
def ground_texture() -> np.ndarray:
    w, h = int((EXT[1] - EXT[0]) * PPU), int((EXT[3] - EXT[2]) * PPU)
    X = (EXT[0] + (np.arange(w, dtype=np.float32) + 0.5) / PPU).astype(np.float32)
    Y = (EXT[3] - (np.arange(h, dtype=np.float32) + 0.5) / PPU).astype(np.float32)
    XX, YY = np.meshgrid(X, Y)
    broad = G.fbm(h, w, 260, 1, 4)
    mid = G.fbm(h, w, 40, 3, 3)
    fine = G.noise(h, w, 3, 2)
    a, b = G.rgb("#4E7A2E").astype(np.float32), G.rgb("#7DA63F").astype(np.float32)
    meadow = a + (b - a) * np.clip((broad * 0.75 + mid * 0.25 - 0.3) * 2.1, 0, 1)[..., None]

    stripe = 0.5 + 0.5 * np.sign(np.sin((XX * 0.8 + YY * 0.6) * 2 * np.pi / 0.62))
    tuft = G.noise(h, w, 11, 4)
    meadow *= (0.94 + 0.09 * stripe + 0.16 * (tuft - 0.5))[..., None]
    code, edge, farmed = fields(XX, YY)
    tones = np.array([G.rgb(t) for t in ("#D9B54A", "#9C6F42", "#4F7D2C", "#E2C96C", "#6E9A36", "#B98E4C", "#88AD3C",
                                         "#5C8A30")], np.float32)
    base = tones[code % len(tones)]
    along = np.where((code % 2 == 0)[...], XX + 0.16 * YY, YY - 0.16 * XX)
    furrow = 0.5 + 0.5 * np.sin(along * 2 * np.pi / 0.14)
    strength = np.where((code % 8 == 4) | (code % 8 == 7), 0.04, 0.17)
    field = base * (1 - strength * furrow)[..., None] * (0.92 + 0.16 * mid)[..., None]
    col = np.where(farmed[..., None], field, meadow).astype(np.float32)
    hedge = np.clip((0.075 + 0.035 * (G.noise(h, w, 9, 6) - 0.5) - edge) / 0.02, 0, 1) * farmed
    col = col * (1 - hedge[..., None]) + G.rgb("#2F4E22").astype(np.float32) * (0.8 + 0.4 * fine)[..., None] * hedge[..., None]
    col *= (0.95 + 0.10 * fine)[..., None]

    # banks: a crisp sandy edge, darker where wet
    d = water_dist(XX[::2, ::2], YY[::2, ::2]).astype(np.float32)
    d = np.asarray(Image.fromarray(d).resize((w, h), Image.BILINEAR))
    d = d + 0.025 * (G.noise(h, w, 12, 8) - 0.5)
    for edge0, edge1, tone in ((0.20, 0.17, "#436B2A"), (0.115, 0.09, "#D8C391"), (0.015, -0.015, "#8A754F"),
                               (-0.08, -0.3, "#1B3F4C")):
        k = np.clip((edge0 - d) / (edge0 - edge1), 0, 1)[..., None]
        col = col * (1 - k) + G.rgb(tone).astype(np.float32) * (0.9 + 0.2 * fine[..., None]) * k

    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    q = ImageDraw.Draw(im)
    # the village green and the paved ground at work, with their streets
    for hx, hy, yaw, hw_, hd_, *_ in HOUSES:
        x, y = _px((hx, hy - 0.05))
        q.ellipse([x - 38, y - 26, x + 38, y + 30], fill=(120, 154, 66))
    for x0, y0, x1, y1 in ((1.05, -3.28, 3.5, -3.9), (0.45, -4.55, 3.55, -5.15)):
        q.rectangle([*_px((x0, y0)), *_px((x1, y1))], fill=(186, 178, 160), outline=(214, 206, 188), width=7)
        for yy in np.arange(y0 - 0.16, y1, -0.18):
            q.line([_px((x0 + 0.04, yy)), _px((x1 - 0.04, yy))], fill=(170, 162, 146), width=2)
        for xx in np.arange(x0 + 0.22, x1, 0.22):
            q.line([_px((xx, y0 - 0.04)), _px((xx, y1 + 0.04))], fill=(170, 162, 146), width=2)
    fx, fy = FARM
    yard = Image.new("L", im.size, 0)
    ImageDraw.Draw(yard).ellipse([*_px((fx - 0.72, fy + 0.36)), *_px((fx + 0.72, fy - 0.62))], fill=235)
    im.paste(Image.new("RGB", im.size, (172, 146, 96)), (0, 0), yard.filter(ImageFilter.GaussianBlur(11)))
    col = np.asarray(im, np.float32) / 255
    away = np.clip((np.hypot(XX / CORE[0], (YY - 0.1) / (CORE[1] + 0.4)) - 0.95) / 0.75, 0, 1)
    col *= (1 - 0.24 * away * away * (3 - 2 * away))[..., None]
    haze = np.clip((YY - 6.6) / 9.0, 0, 1)[..., None] * 0.5
    col = col * (1 - haze) + G.rgb("#BCCFD0").astype(np.float32) * haze
    return G.rgba8(col)


def ground() -> m.MeshMobject:
    def axis(lo, hi, fine_lo, fine_hi, fine, coarse):
        return np.unique(np.r_[np.arange(lo, fine_lo, coarse), np.arange(fine_lo, fine_hi, fine),
                               np.arange(fine_hi, hi, coarse), hi])

    xs = axis(EXT[0], EXT[1], -7, 7, 0.07, 0.35)
    ys = axis(EXT[2], EXT[3], -6, 6, 0.07, 0.35)
    X, Y = np.meshgrid(xs, ys)
    V = np.stack([X, Y, height(X, Y)], -1).reshape(-1, 3)
    uv = np.stack([(X - EXT[0]) / (EXT[1] - EXT[0]), (EXT[3] - Y) / (EXT[3] - EXT[2])], -1).reshape(-1, 2)
    nx, ny = len(xs), len(ys)
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)])
    inner = G.textured(V, F, uv, ground_texture(), roughness=0.95, reflectance=0.2)

    return inner


def water() -> m.MeshMobject:
    """The river: pale in the shallows, deep blue in the channel, with drifting light on it."""
    xs = np.unique(np.r_[np.linspace(-13, -6, 60), np.linspace(-6, 6, 400), np.linspace(6, 13, 60)])
    ys = np.linspace(-4.6, 4.6, 300)
    X, Y = np.meshgrid(xs, ys)
    d = water_dist(X, Y)
    deep = np.clip(-d / 0.55, 0, 1)[..., None]
    shallow, mid, dark = G.rgb("#6FC3BC"), G.rgb("#2A86A0"), G.rgb("#12506E")
    col = np.where(deep < 0.5, shallow + (mid - shallow) * deep * 2, mid + (dark - mid) * (deep * 2 - 1))
    n = G.fbm(len(ys), len(xs), 9, 31, 3)
    glint = np.clip((G.noise(len(ys) * 3, len(xs), 6, 33)[::3] - 0.68) * 3.0, 0, 1)
    col = col * (0.92 + 0.16 * n)[..., None] + glint[..., None] * 0.2
    foam = np.clip(1 - np.abs(d + 0.035) / 0.03, 0, 1)[..., None]
    col = col * (1 - 0.55 * foam) + 0.55 * foam * G.rgb("#E8F4EC")
    V = np.stack([X, Y, np.full_like(X, WATER_Z)], -1).reshape(-1, 3)
    nx, ny = len(xs), len(ys)
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)])
    C = np.concatenate([np.clip(col, 0, 1), np.ones((*X.shape, 1))], -1).reshape(-1, 4)
    mob = m.MeshMobject(V, F, vertex_colors=C)
    mob.set_material(m.Material(roughness=0.55, reflectance=0.18))
    return mob


# ── roads ────────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def asphalt(kind: str) -> np.ndarray:
    """A strip of road, u across, v along (one unit of length)."""
    w, h = 192, 256
    base = {"long": "#43464D", "bridge": "#46474D", "short": "#2F363B", "plain": "#43464D", "plain_open": "#43464D"}[kind]
    col = G.rgb(base)[None, None] * (0.86 + 0.28 * G.noise(h, w, 2, 41))[..., None]
    col *= (0.92 + 0.16 * G.fbm(h, w, 60, 43, 3))[..., None]
    u = (np.arange(w) + 0.5) / w
    for lo, hi in (() if kind == "plain_open" else ((0.04, 0.075), (0.925, 0.96))):  # edge lines
        col[:, (u > lo) & (u < hi)] = G.rgb("#E6E2D6") * 0.9
    if kind in ("long", "short"):
        mask = (u > 0.485) & (u < 0.515)
        rows = (np.arange(h) % 128) < 70
        col[np.ix_(rows, mask)] = G.rgb("#E9E4D2" if kind == "long" else "#F2F0E4")
    return G.rgba8(col)


def ribbon(name: str, s0: float, s1: float, half, offset=0.0, lift: float = 0.0, n: int | None = None):
    """Left and right edge points along a road between two distances, following the deck. `half`
    and `offset` are numbers, or functions of the distance."""
    path = ROADS[name]
    n = n or max(2, int((s1 - s0) / 0.06) + 2)
    L, R = [], []
    for s in np.linspace(s0, s1, n):
        p, yaw = path.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        c = p + side * (offset(s) if callable(offset) else offset)
        z = deck_z(name, s) + lift
        h = half(s) if callable(half) else half
        L.append([*(c + side * h), z])
        R.append([*(c - side * h), z])
    return np.array(L), np.array(R)


def _strip(L, R):
    n = len(L)
    V = np.concatenate([L, R])
    a = np.arange(n - 1)
    F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
    return V, F


END = 0.55  # no lane markings this close to a junction


def road(name: str, frac: float = 1.0, lift: float = 0.0) -> m.Group:
    path = ROADS[name]
    kind = name.split("_")[0]
    s1 = path.length * frac
    n = max(2, int(s1 / 0.03) + 2)
    L, R = ribbon(name, 0, s1, lambda s_: half_at(name, s_), lift=lift, n=n)
    # one picture per unit of road: split into pieces so the texture never has to wrap
    group = m.Group()
    s = np.linspace(0, s1, n)
    end = TAPER if kind == "long" else END
    cuts = [0.0, end] + list(np.arange(end + 1.0, path.length - end, 1.0)) + [path.length - end, path.length]
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        idx = np.where((s >= lo - 0.02) & (s <= hi + 0.02))[0]
        if len(idx) < 2:
            continue
        V, F = _strip(L[idx], R[idx])
        v = np.clip(s[idx] - lo, 0, 1)
        uv = np.concatenate([np.c_[np.zeros_like(v), v], np.c_[np.ones_like(v), v]])
        look = "plain" if (hi <= end + 1e-6 or lo >= path.length - end - 1e-6) and kind != "bridge" else kind
        group.add(G.textured(V, F, uv, asphalt(look), roughness=0.9, reflectance=0.25))
    return group


def kerb(name: str, frac: float = 1.0, extra: float = 0.065, color: str = "#CFC3A4") -> m.MeshMobject:
    """The pale stone edge under a road: what makes it read crisply against the grass."""
    L, R = ribbon(name, 0, ROADS[name].length * frac, lambda s: half_at(name, s) + extra, lift=-0.008)
    return G.solid(_strip(L, R), color, roughness=0.95, reflectance=0.2)


def lane(points, half: float, z: float, color: str) -> m.MeshMobject:
    """A plain street through the village or the work blocks."""
    p = spline(points).p
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.c_[-d[:, 1], d[:, 0]]
    L = np.c_[p + side * half, np.full(len(p), z)]
    R = np.c_[p - side * half, np.full(len(p), z)]
    return G.solid(_strip(L, R), color, roughness=0.95, reflectance=0.2)


def strips(name: str, color: str, frac: float = 1.0, width: float = 0.045, opacity: float = 1.0, glow: float = 1.0):
    """Two glowing lines along a road's edges: its role colour."""
    path = ROADS[name]
    if frac <= 0.01 or opacity <= 0.01:
        return m.Group()
    parts = []
    trim = 0.24 if name.startswith("bridge") else 0.2 if name == "short" else 0.36
    end = trim + (path.length - 2 * trim) * frac
    for sgn in (-1, 1):
        L, R = ribbon(name, trim, end, width / 2, offset=lambda s: sgn * (half_at(name, s) + 0.03), lift=0.012)
        parts.append(_strip(L, R))
    V, F = G.join(parts)
    c = np.clip(G.rgb(color) * glow, 0, 1)
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[c, opacity], (len(V), 1)))


def _taper(foot, top, w0: float, w1: float, yaw: float):
    """A pylon leg: an eight-sided column narrowing upward, so its edges catch the light."""
    rings = []
    c, sn = np.cos(yaw), np.sin(yaw)
    for k, w in ((0.0, w0), (0.55, (w0 + w1) / 2 * 0.98), (1.0, w1)):
        mid = np.asarray(foot) * (1 - k) + np.asarray(top) * k
        e = w / 2
        b = e * 0.68
        pts = [(-b, -e), (b, -e), (e, -b), (e, b), (b, e), (-b, e), (-e, b), (-e, -b)]
        rings.append(np.array([mid + [u * c - v * sn, u * sn + v * c, 0] for u, v in pts]))
    return G.loft(rings, hard_caps=True)


def bridge_structure(name: str, color: str = "#E89A06") -> m.Group:
    """A slender footing of a suspension bridge in painted steel, no wider than its one lane: thin
    pylons, one beam across each pair, light cables, a shallow girder, stone piers."""
    path = ROADS[name]
    half = WIDTH[name] / 2
    a0, a1 = span(name)
    long_ = a1 - a0
    gold, deep, pale, stone, cap = [], [], [], [], []

    def point(s, off, dz=0.0):
        p, yaw = path.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        return np.array([*(p + side * off), deck_z(name, s) + dz])

    ss = np.linspace(a0, a1, 44)
    for sgn in (-1, 1):
        o = sgn * (half + 0.022)
        for k, (s0, s1) in enumerate(zip(ss[:-1], ss[1:])):
            gold.append(G.beam(point(s0, o, -0.008), point(s1, o, -0.008), 0.032, 0.02))
            deep.append(G.beam(point(s0, o, -0.04), point(s1, o, -0.04), 0.02, 0.046))
            gold.append(G.beam(point(s0, o, 0.07), point(s1, o, 0.07), 0.012, 0.012))  # hand rail
        for sv in np.linspace(a0 + 0.04, a1 - 0.04, 20):
            gold.append(G.beam(point(sv, o, 0.0), point(sv, o, 0.075), 0.009, 0.009))
    towers = (a0 + long_ * 0.28, a1 - long_ * 0.28)
    H = 0.52
    for st in towers:
        _, yaw = path.at(st)
        for sgn in (-1, 1):
            foot, top = point(st, sgn * (half + 0.055)), point(st, sgn * (half + 0.048), H)
            gold.append(_taper([foot[0], foot[1], BED_Z], top, 0.082, 0.044, yaw))
            gold.append(G.cyl(tuple(top + [0, 0, 0.018]), 0.03, 0.032, n=10, r1=0.016))
        a_, b_ = -(half + 0.045), half + 0.045
        gold.append(G.beam(point(st, a_, H - 0.03), point(st, b_, H - 0.03), 0.028, 0.028))
        c = point(st, 0)
        stone.append(G.cyl((c[0], c[1], (BED_Z + WATER_Z) / 2), 0.09, WATER_Z - BED_Z + 0.06, n=14, r1=0.075))
        cap.append(G.box((c[0], c[1], WATER_Z + 0.055), (0.36, 0.12, 0.035), yaw))
    spans = ((a0 + 0.02, towers[0], 0.03, H), (towers[0], towers[1], H, H), (towers[1], a1 - 0.02, H, 0.03))
    for sgn in (-1, 1):
        o = sgn * (half + 0.048)
        for s0, s1, h0, h1 in spans:
            t = np.linspace(0, 1, 26)
            sag = (H - 0.13) if h0 == h1 else 0.06
            hh = h0 + (h1 - h0) * t - sag * 4 * t * (1 - t)
            pts = np.array([point(s0 + (s1 - s0) * k, o, z) for k, z in zip(t, hh)])
            deep.append(G.tube(pts, 0.011, 6))
            for i in range(3, len(t) - 2, 3):
                low = point(s0 + (s1 - s0) * t[i], o, 0.07)
                if pts[i][2] - low[2] > 0.03:
                    pale.append(G.beam(low, pts[i], 0.006, 0.006))
    return m.Group(G.solid(gold, color, roughness=0.34, metallic=0.7, reflectance=0.6),
                   G.solid(deep, "#9A5A04", roughness=0.42, metallic=0.6),
                   G.solid(pale, "#F4D486", roughness=0.35, metallic=0.6),
                   G.solid(stone, "#A89C86", roughness=0.9), G.solid(cap, "#C9BEA6", roughness=0.85))


def culvert() -> m.Group:
    """What carries the shortcut over the river: a low flat deck of stone with dark openings under
    it. Not a bridge to look at: the road simply goes across."""
    path = ROADS["short"]
    ss = np.linspace(0, path.length, 200)
    pts = np.array([path.at(s)[0] for s in ss])
    wet = ss[water_dist(pts[:, 0], pts[:, 1]) < 0.12]
    a, b = float(wet.min() - 0.06), float(wet.max() + 0.06)
    _, yaw = path.at(path.length / 2)
    side = np.array([-np.sin(yaw), np.cos(yaw)])
    half = WIDTH["short"] / 2 + 0.07
    stone, dark = [], []

    def point(s, off, z):
        p, _ = path.at(s)
        return np.array([*(p + side * off), z])

    for sgn in (-1, 1):
        o = sgn * (half - 0.025)
        stone.append(G.beam(point(a, o, -0.05), point(b, o, -0.05), 0.05, 0.105))
        stone.append(G.beam(point(a, sgn * half, 0.028), point(b, sgn * half, 0.028), 0.035, 0.03))  # coping
        for s in np.linspace(a + 0.02, b - 0.02, 4):
            stone.append(G.box(point(s, o, -0.16), (0.09, 0.09, 0.28), yaw))  # the piers between the openings
        dark.append(G.beam(point(a, sgn * (half - 0.07), -0.12), point(b, sgn * (half - 0.07), -0.12), 0.02, 0.09))
    return m.Group(G.solid(stone, "#B5A98F", roughness=0.9), G.solid(dark, "#12313F", roughness=0.9))


# ── buildings ────────────────────────────────────────────────────────────────────────────
HOUSE_TYPES = (1, 7, 4, 14, 3, 9, 20, 13, 11, 19, 15, 17, 2, 12, 21, 6)  # one for each home


def prop(kit: str, name: str, x: float, y: float, yaw: float = 0.0, size: float = 1.0, z: float = 0.0,
         paint: dict | None = None, roughness: float = 0.7) -> m.MeshMobject:
    """A downloaded model set down at (x, y), its front turned to `yaw`; `paint` recolours materials."""
    V, F, C, part, _ = MD.load(kit, name)
    C = C.copy()
    for mat, color in (paint or {}).items():
        C[part == mat] = G.rgb(color)
    c, s_ = np.cos(yaw), np.sin(yaw)
    W = V * size @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]) + [x, y, z]
    mob = m.MeshMobject(W, F, vertex_colors=np.c_[C, np.ones(len(V))])
    mob.set_material(m.Material(roughness=roughness, reflectance=0.3))
    return mob


def house(x, y, yaw, w, d, wall, roof, kind: int = 1) -> m.MeshMobject:
    """A house from the pack facing south, its widest side `w` + a little."""
    name = f"house_type{kind:02d}"
    V = MD.load("suburban", name)[0]
    size = (w + 0.09) / max(float(np.ptp(V[:, 1])), float(np.ptp(V[:, 0])) * 0.85)
    return prop("suburban", name, x, y, yaw - np.pi / 2, size,
                paint={"_defaultMat": wall, "roof": roof, "border": "#F4EDE0", "window": "#35566E", "door": "#6B412C"})


@lru_cache(maxsize=None)
def facade(kind: str) -> np.ndarray:
    """One storey-and-a-half of a work building: a grid of windows."""
    w, h = 256, 256
    base = {"stone": "#D3C4A6", "brick": "#9C5A45", "glass": "#5C86A0"}[kind]
    col = G.rgb(base)[None, None] * (0.88 + 0.24 * G.noise(h, w, 3, 61))[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng([G.SEED, len(kind)])
    for j in range(4):
        for i in range(4):
            x, y = 12 + i * 62, 14 + j * 62
            lit = rng.random()
            glass = (40, 66, 90) if lit < 0.75 else (150, 180, 196)
            pad = 4 if kind == "glass" else 12
            d.rectangle([x - 4 + pad, y + pad - 4, x + 54 - pad, y + 54 - pad], fill=glass,
                        outline=(232, 228, 216), width=3)
    return G.frozen(np.dstack([np.asarray(im), np.full((h, w), 255, np.uint8)]))


def block(x, y, w, d, h, kind, seed: int = 0) -> m.Group:
    """An office block: a facade from the city set and a roof with its plant."""
    rng = np.random.default_rng([G.SEED, 160 + seed])
    style = {"stone": ("lime", "tan"), "brick": ("brick", "red"), "glass": ("glass", "steel")}[kind][seed % 2]
    x0, x1, y0, y1 = x - w / 2, x + w / 2, y - d / 2, y + d / 2
    walls = city._faces(x0, x1, y0, y1, 0.09, h, tile=0.34)
    surfaces: dict = {}
    parts = city._roof(x0, x1, y0, y1, h, rng, False, surfaces)
    parts = [((V * [1, 1, 1], F), c) for (V, F), c in parts]
    squash = []
    for (V, F), c in parts:  # the roof furniture at the model's smaller scale
        W = V.copy()
        W[:, 2] = h + (W[:, 2] - h) * 0.55
        squash.append(((W, F), c))
    base = [(G.box((x, y, 0.045), (w * 1.04, d * 1.04, 0.09)), ["#D9CDB4", "#5A5048", "#8C8378"][seed % 3])]
    g = m.Group(G.quads(walls, city.facade(style), roughness=0.4, reflectance=0.55))
    for k, qs in surfaces.items():
        g.add(G.quads(qs, city.roof_texture(k), roughness=0.95))
    g.add(G.coloured(squash + base))
    return g


# ── trees ────────────────────────────────────────────────────────────────────────────────
def _icosphere(level: int = 2):
    t = (1 + 5**0.5) / 2
    V = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1),
         (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    V = [np.array(v, float) / np.linalg.norm(v) for v in V]
    for _ in range(level):
        cache, new = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                p = V[a] + V[b]
                V.append(p / np.linalg.norm(p))
                cache[key] = len(V) - 1
            return cache[key]

        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            new += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        F = new
    return np.array(V), np.array(F, np.int64)


def _leaf_clump(centre, r, rng, level=2):
    """A ragged clump of foliage: a displaced ball, every triangle flat with its own green."""
    V, F = _icosphere(level)
    V = V * (1 + rng.normal(0, 0.2, len(V)))[:, None] * r
    V[:, 2] *= 0.85
    V = V + centre
    soup = V[F].reshape(-1, 3)
    Fs = np.arange(len(soup)).reshape(-1, 3)
    return soup, Fs


def _tree_sites():
    rng = np.random.default_rng([G.SEED, 71])
    wide = np.concatenate([ROADS[n].p[::2] for n in ("long_l", "long_r")])
    thin = np.concatenate([ROADS[n].p for n in ("bridge_l", "bridge_r", "short")])
    sites = []

    def free(x, y):
        if water_dist(np.array(x), np.array(y)) < 0.26:
            return False
        if np.min(np.hypot(wide[:, 0] - x, wide[:, 1] - y)) < 0.7:
            return False
        if np.min(np.hypot(thin[:, 0] - x, thin[:, 1] - y)) < 0.46:
            return False
        if hill_height(x, y) > 0.3:  # trees climb the foot of a mountain only
            return False
        if -3.75 < x < -0.2 and 4.05 < y < 6.05:  # the village
            return False
        if 0.2 < x < 3.8 and -5.35 < y < -3.05:  # work
            return False
        if np.hypot(x - FARM[0], y - FARM[1]) < 0.95 or np.hypot(x - MILL[0], y - MILL[1]) < 0.75:
            return False
        for name, (sx, sy) in SIGN_SITES.items():  # and a clear view of each sign
            wide_ = {"trip": 1.8, "home": 1.0, "work": 1.0}.get(name, 0.6)
            if abs(x - sx) < wide_ and -1.0 < y - sy < 0.45:
                return False
        return not any(np.hypot(x - a, y - b) < 0.21 for a, b in sites)

    # woods: the mountains' feet, round home and work, between the roads and the fields
    woods = [(0.55, 1.35, 5), (1.3, 3.55, 5), (0.7, 3.0, 4), (-0.6, -1.4, 5), (-1.35, -3.45, 5), (-0.75, -2.9, 4),
             (-2.5, 3.4, 12), (-3.5, 3.7, 8), (3.35, 4.9, 12), (0.5, 5.4, 8), (-0.6, 6.6, 10), (2.2, 6.9, 12),
             (3.7, 2.0, 8), (-3.7, -2.0, 8), (-1.2, 0.05, 2), (1.5, -0.1, 2), (-2.1, -5.3, 14), (-3.5, -4.9, 10),
             (1.2, -5.9, 8), (3.9, -5.6, 10), (4.3, 0.0, 10), (-4.3, 0.9, 8)]
    woods += [(rng.uniform(-12, 12), rng.uniform(-10, 14), int(rng.integers(3, 11))) for _ in range(34)]
    for cx, cy, n in woods:
        for _ in range(n * 2):
            x, y = cx + rng.normal(0, 0.1 + 0.032 * n), cy + rng.normal(0, 0.08 + 0.028 * n)
            if free(x, y):
                sites.append((x, y))
    # hedgerow trees along the field edges
    X = rng.uniform(-11, 11, 2600)
    Y = rng.uniform(-9, 13, 2600)
    _, edge, farmed = fields(X, Y)
    for x, y, e, f in zip(X, Y, edge, farmed):
        if f and e < 0.07 and free(x, y):
            sites.append((float(x), float(y)))
    return sites


def trees() -> m.MeshMobject:
    rng = np.random.default_rng([G.SEED, 72])
    greens = ["#39622B", "#4C7A30", "#5C8A34", "#2F5433", "#6B8E2F", "#436B38"]
    V, F, C, off = [], [], [], 0

    def add(v, f, color, vary=0.22):
        nonlocal off
        k = 1 + rng.normal(0, vary / 2, len(f))
        col = np.clip(G.rgb(color)[None] * k[:, None], 0, 1)
        col = np.repeat(col, 3, 0) if len(v) == 3 * len(f) else np.tile(G.rgb(color), (len(v), 1))
        V.append(v)
        F.append(f + off)
        C.append(np.c_[col, np.ones(len(v))])
        off += len(v)

    for x, y in _tree_sites():
        z = max(float(height(np.array(x), np.array(y))), float(hill_height(x, y)) - 0.04)
        r = rng.uniform(0.12, 0.2)
        green = greens[rng.integers(len(greens))]
        haze = float(np.clip((y - 7) / 12, 0, 0.6))
        green = G.mix(green, "#AFC4BE", haze)
        add(*G.cyl((x, y, z + r * 0.6), r * 0.13, r * 1.3, n=6), "#6A4A32")
        if rng.random() < 0.4:  # a fir: ragged tiers
            for i in range(4):
                n = 11
                t = np.linspace(0, 2 * np.pi, n, endpoint=False) + rng.uniform(0, 6)
                rad = r * (1.05 - 0.2 * i) * (1 + rng.normal(0, 0.16, n))
                zb = z + r * (0.55 + 0.55 * i)
                ring = np.c_[x + rad * np.cos(t), y + rad * np.sin(t), zb + rng.normal(0, r * 0.07, n)]
                tip = np.array([x, y, zb + r * 0.95])
                soup = np.array([[ring[k], ring[(k + 1) % n], tip] for k in range(n)]).reshape(-1, 3)
                add(soup, np.arange(3 * n).reshape(-1, 3), green)
        else:
            top = z + r * 1.7
            add(*_leaf_clump((x, y, top), r, rng), green)
            for _ in range(3):
                off_ = rng.normal(0, r * 0.55, 3) * [1, 1, 0.6]
                add(*_leaf_clump(np.array([x, y, top]) + off_, r * 0.6, rng, 1), G.mix(green, "#B9CF5A", rng.uniform(0, 0.3)))
    mob = m.MeshMobject(np.concatenate(V), np.concatenate(F), vertex_colors=np.concatenate(C))
    mob.set_material(m.Material(roughness=0.9, reflectance=0.2))
    return mob


# ── the whole set ────────────────────────────────────────────────────────────────────────
def barn(x, y) -> m.Group:
    g = m.Group(prop("suburban", "house_type05", x - 0.1, y, -np.pi / 2 + 0.28, 0.52,
                     paint={"_defaultMat": "#B8362A", "roof": "#59616B", "border": "#F4EDE0", "window": "#35566E",
                            "door": "#F4EDE0"}))
    silo = [(G.cyl((x + 0.43, y - 0.12, 0.3), 0.14, 0.6, n=20), "#D8D4C8"),
            (G.cyl((x + 0.43, y - 0.12, 0.66), 0.15, 0.13, n=20, r1=0.02), "#8D949C")]
    for z in (0.12, 0.3, 0.48):
        silo.append((G.cyl((x + 0.43, y - 0.12, z), 0.145, 0.018, n=20), "#A9A598"))
    bales = [(G.cyl((x - 0.3 + 0.19 * i, y - 0.36 - 0.04 * (i % 2), 0.055), 0.06, 0.13, axis="x", n=12), "#D9B44E")
             for i in range(3)]
    g.add(G.coloured(silo + bales, roughness=0.7))
    return g


def windmill(x, y, turn: float = 0.45) -> m.Group:
    n = 8
    t = np.linspace(0, 2 * np.pi, n, endpoint=False) + np.pi / n
    rings = [np.c_[x + r * np.cos(t), y + r * np.sin(t), np.full(n, z)] for r, z in ((0.25, 0.0), (0.15, 0.68))]
    tower = G.loft(rings, hard_caps=True)
    parts = [(tower, "#EFE6D2"), (G.cyl((x, y, 0.77), 0.18, 0.19, n=n, r1=0.03), "#7A4636"),
             (G.box((x, y - 0.23, 0.12), (0.1, 0.05, 0.22)), "#5C3A28"),
             (G.box((x, y - 0.17, 0.44), (0.09, 0.05, 0.1)), "#2E4456")]
    hub = np.array([x, y - 0.24, 0.68])
    sails = []
    for k in range(4):
        a = turn + k * np.pi / 2
        d = np.array([np.cos(a), 0.0, np.sin(a)])
        side = np.array([-np.sin(a), 0.0, np.cos(a)])
        parts.append((G.beam(hub, hub + d * 0.6, 0.025, 0.025), "#6A4A32"))
        sails.append((G.beam(hub + d * 0.14 + side * 0.065, hub + d * 0.6 + side * 0.065, 0.012, 0.11), "#FBF4E2"))
    parts.append((G.cyl(tuple(hub), 0.045, 0.07, axis="y", n=10), "#4A3A34"))
    return m.Group(G.coloured(parts + sails, roughness=0.75))


def boat(x, y, yaw) -> m.Group:
    c, s = np.cos(yaw), np.sin(yaw)

    def P(u, v, z):
        return np.array([x + u * c - v * s, y + u * s + v * c, WATER_Z + z])

    rings = []
    for u, hw in ((-0.26, 0.07), (-0.14, 0.11), (0.06, 0.11), (0.2, 0.065), (0.31, 0.006)):
        rings.append(np.array([P(u, -hw * 0.55, 0.0), P(u, hw * 0.55, 0.0), P(u, hw, 0.08), P(u, -hw, 0.08)]))
    hull = G.loft(rings, hard_caps=True)
    def sheet(a, b, c_):
        n_ = np.cross(b - a, c_ - a)
        n_ = n_ / np.linalg.norm(n_) * 0.004
        V = np.array([a + n_, b + n_, c_ + n_, a - n_, c_ - n_, b - n_])
        return V, np.array([[0, 1, 2], [3, 4, 5]])

    sail = sheet(P(0.05, 0.0, 0.12), P(-0.22, 0.015, 0.14), P(0.05, 0.0, 0.52))
    jib = sheet(P(0.08, 0.0, 0.12), P(0.27, -0.01, 0.12), P(0.08, 0.0, 0.42))
    wake = []
    for sgn in (-1, 1):  # two thin foam lines trailing off
        wake.append(G.beam(P(-0.26, sgn * 0.07, 0.003), P(-0.68, sgn * 0.17, 0.003), 0.018, 0.004))
    return m.Group(G.coloured([(hull, "#B4402F"), (G.beam(P(0.06, 0, 0.08), P(0.06, 0, 0.55), 0.014, 0.014), "#5A4030"),
                               (sail, "#FFF8E8"), (jib, "#F4E6C6")], roughness=0.6),
                   G.solid(wake, "#D8F0EC", opacity=0.55, lit=False))


def scenery() -> m.Group:
    """Everything that never moves (the shortcut and the cars are the scene's business)."""
    g = m.Group(ground(), water(), mountains(), trees())
    for i, pts in enumerate(STREETS):
        g.add(lane(pts, 0.19, 0.012 + 0.0006 * i, "#C9BC9C"), lane(pts, 0.13, 0.017 + 0.0006 * i, "#7C766C"))
    beyond = (AVENUE[-1], (7.0, -3.95), (13.0, -3.7))
    for pts, z in ((AVENUE, 0.0), (beyond, -0.0003)):
        g.add(lane(pts, 0.31, 0.0135 + z, "#CFC3A4"), lane(pts, 0.23, 0.0185 + z, "#43464D"))
    for name in ("long_l", "long_r", "bridge_l", "bridge_r"):
        g.add(kerb(name), road(name))
    for name in ("bridge_l", "bridge_r"):
        g.add(bridge_structure(name))
    for p in (S, A, B, E):
        g.add(junction(p, FORK / 2 + 0.065, "#CFC3A4", 0.0125), junction(p, FORK / 2))
    for i, h in enumerate(HOUSES):
        g.add(house(*h, kind=HOUSE_TYPES[i]))
    for x, y, yaw in LAMPS:
        g.add(prop("roads", "light_curved", x, y, yaw, 0.62, paint=None, roughness=0.5))
    for i, b in enumerate(BLOCKS):
        g.add(block(*b, seed=i))
    g.add(barn(*FARM), windmill(*MILL))
    for b in BOATS:
        g.add(boat(*b))
    return g


def junction(p, r: float = 0.33, color: str | None = None, z: float = 0.0206) -> m.MeshMobject:
    """A round apron where roads meet: the same asphalt, lying just under the roads that cross it."""
    t = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    V = np.vstack([[p[0], p[1], z], np.c_[p[0] + r * np.cos(t), p[1] + r * np.sin(t), np.full(48, z)]])
    F = np.array([[0, 1 + i, 1 + (i + 1) % 48] for i in range(48)])
    if color:
        return G.solid((V, F), color, roughness=0.95, reflectance=0.2)
    uv = np.clip((V[:, :2] - p) / (2.4 * r) + 0.5, 0, 1)
    return G.textured(V, F, uv, asphalt("plain_open"), roughness=0.9, reflectance=0.25)
