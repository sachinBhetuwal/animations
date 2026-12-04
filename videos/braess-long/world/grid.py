"""The grid city (layout option 1, board/layout_sketches/city_layouts.py opt1), as a lit model.

World units, z up. The sketch's coordinates times S. Home (red-roof houses) on the left, work
(towers) on the right, a straight street grid everywhere, and the four roads of the story laid over it:
  narrow_top   home -> A   one lane, direct            (amber)
  express_top  A -> work   3 lanes each way, long way  (blue)
  express_bot  home -> B   3 lanes each way, long way  (blue)
  narrow_bot   B -> work   one lane, direct            (amber)
  shortcut     A -> B      2 lanes each way, new, across the central plaza (green)
"""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

import city
import models as MD
import shapes as G

S = 2.2
P = lambda x, y: (x * S, y * S)
HOME, WORK, A, B = P(-6.3, 0.0), P(6.3, 0.0), P(-0.45, 0.62), P(0.45, -0.62)
CTRL = {
    "narrow_top": [HOME, P(-4.0, 0.0), P(-1.6, 0.05), A],
    "express_top": [A, P(0.4, 2.5), P(3.2, 3.05), P(5.6, 1.4), WORK],
    "express_bot": [HOME, P(-5.6, -1.4), P(-3.2, -3.05), P(-0.4, -2.5), B],
    "narrow_bot": [B, P(1.6, -0.05), P(4.0, 0.0), WORK],
    "shortcut": [A, B],
}
HALF = {"narrow": 0.25, "express": 0.86, "shortcut": 0.6}
EXT = (-30.0, 30.0, -20.0, 22.0)  # the ground
PITCH, STREET = 2.0, 0.42  # block grid: centre spacing, street width
PLAZA = (0.0, 0.0, 2.3)  # centre and half size of the square the shortcut crosses
ROLE = {"narrow": "#FFB13D", "express": "#4FA3FF", "shortcut": "#3FD68A"}


def _spline(ctrl, n=40):
    c = np.asarray(ctrl, float)
    if len(c) == 2:
        return np.linspace(c[0], c[1], 24)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    out.append(c[-2][None])
    p = np.concatenate(out)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]  # resample evenly
    t = np.linspace(0, s[-1], max(24, int(s[-1] / 0.05)))
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]


class Road:
    def __init__(self, name):
        self.name, self.kind = name, name.split("_")[0]
        self.p = _spline(CTRL[name])
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.length = float(self.s[-1])
        self.half = HALF[self.kind]

    def at(self, s):
        """(x, y, yaw) at distance s."""
        s = float(np.clip(s, 0, self.length))
        x, y = np.interp(s, self.s, self.p[:, 0]), np.interp(s, self.s, self.p[:, 1])
        d = np.interp(min(s + 0.05, self.length), self.s, self.p[:, 0]) - np.interp(max(s - 0.05, 0), self.s, self.p[:, 0]), \
            np.interp(min(s + 0.05, self.length), self.s, self.p[:, 1]) - np.interp(max(s - 0.05, 0), self.s, self.p[:, 1])
        return float(x), float(y), float(np.arctan2(d[1], d[0]))


ROADS = {n: Road(n) for n in CTRL}


def near_road(x, y, pad):
    return any(np.min(np.hypot(r.p[:, 0] - x, r.p[:, 1] - y)) < r.half + pad for r in ROADS.values())


# ── ground: pavements, the minor street grid, the plaza ──────────────────────────────────
PPU = 36


@lru_cache(maxsize=None)
def ground_texture() -> np.ndarray:
    x0, x1, y0, y1 = EXT
    w, h = int((x1 - x0) * PPU), int((y1 - y0) * PPU)
    street = G.rgb("#77787A")
    col = street[None, None] * (0.86 + 0.28 * G.noise(h, w, 2, 11))[..., None]
    col *= (0.9 + 0.2 * G.fbm(h, w, 80, 13, 3))[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    Q = lambda x, y: ((x - x0) * PPU, (y1 - y) * PPU)
    half_blk = (PITCH - STREET) / 2
    for cx in np.arange(x0 + PITCH / 2, x1, PITCH):
        for cy in np.arange(y0 + PITCH / 2, y1, PITCH):
            d.rectangle([*Q(cx - half_blk, cy + half_blk), *Q(cx + half_blk, cy - half_blk)], fill=(214, 208, 196))
            d.rectangle([*Q(cx - half_blk + 0.12, cy + half_blk - 0.12), *Q(cx + half_blk - 0.12, cy - half_blk + 0.12)],
                        fill=(196, 190, 178))
    px, py, ph = PLAZA  # the plaza: pale paving and lawn corners
    d.rectangle([*Q(px - ph, py + ph), *Q(px + ph, py - ph)], fill=(222, 214, 196))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (px + sx * ph * 0.55, py + sy * ph * 0.55)
            d.rectangle([*Q(c[0] - ph * 0.38, c[1] + ph * 0.38), *Q(c[0] + ph * 0.38, c[1] - ph * 0.38)], fill=(112, 150, 78))
    col = np.asarray(im, np.float32) / 255
    col *= (0.95 + 0.1 * G.noise(h, w, 3, 17))[..., None]
    return G.rgba8(col)


def ground() -> m.MeshMobject:
    x0, x1, y0, y1 = EXT
    v, f, u = G.quad_parts([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)])
    return G.textured(v, f, u, ground_texture(), roughness=0.92, reflectance=0.22)


# ── the story's roads ────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def asphalt(kind: str) -> np.ndarray:
    """u across, v along (one unit of road per picture)."""
    w, h = 256, 128
    base = {"narrow": "#5E5A54", "express": "#3E4147", "shortcut": "#8E9196"}[kind]
    col = G.rgb(base)[None, None] * (0.86 + 0.28 * G.noise(h, w, 2, 41 + len(kind)))[..., None]
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    white = G.rgb("#ECE8DC")
    edge = (0.03, 0.055) if kind != "narrow" else (0.06, 0.1)
    for lo, hi in (edge, (1 - edge[1], 1 - edge[0])):
        col[:, (u > lo) & (u < hi)] = white
    dash = v[:, None] < 0.55
    if kind == "express":
        col[:, (u > 0.49) & (u < 0.51)] = G.rgb("#E8C04A")  # the median line
        for c in (1 / 6, 2 / 6, 4 / 6, 5 / 6):
            mask = (u > c - 0.006) & (u < c + 0.006)
            col[np.ix_(dash[:, 0], mask)] = white
    elif kind == "shortcut":
        col[:, (u > 0.49) & (u < 0.51)] = G.rgb("#E8C04A")
        for c in (0.25, 0.75):
            mask = (u > c - 0.008) & (u < c + 0.008)
            col[np.ix_(dash[:, 0], mask)] = white
    return G.rgba8(col)


def _strip(L, R):
    n = len(L)
    V = np.concatenate([L, R])
    a = np.arange(n - 1)
    return V, np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])


def edges(road: Road, half, offset=0.0, z=0.0, s0=0.0, s1=None):
    s1 = road.length if s1 is None else s1
    idx = (road.s >= s0 - 1e-6) & (road.s <= s1 + 1e-6)
    p, s = road.p[idx], road.s[idx]
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    side = np.c_[-d[:, 1], d[:, 0]]
    c = p + side * offset
    zz = np.full(len(p), z)
    return np.c_[c + side * half, zz], np.c_[c - side * half, zz], s


ZR = {"narrow": 0.02, "express": 0.03, "shortcut": 0.036}


def road(name: str, frac: float = 1.0) -> m.Group:
    r = ROADS[name]
    z = ZR[r.kind]
    L, R, s = edges(r, r.half, z=z, s1=r.length * frac)
    g = m.Group()
    kL, kR, _ = edges(r, r.half + 0.08, z=z - 0.006, s1=r.length * frac)  # pale kerb
    g.add(G.solid(_strip(kL, kR), "#D7CFBE", roughness=0.95, reflectance=0.2))
    cuts = list(np.arange(0, s[-1], 1.0)) + [s[-1]]
    for lo, hi in zip(cuts[:-1], cuts[1:]):
        idx = np.where((s >= lo - 1e-6) & (s <= hi + 1e-6))[0]
        if len(idx) and idx[-1] + 1 < len(s):
            idx = np.r_[idx, idx[-1] + 1]
        if len(idx) < 2:
            continue
        V, F = _strip(L[idx], R[idx])
        v = np.clip(s[idx] - lo, 0, 1)
        uv = np.concatenate([np.c_[np.zeros_like(v), v], np.c_[np.ones_like(v), v]])
        g.add(G.textured(V, F, uv, asphalt(r.kind), roughness=0.88, reflectance=0.25))
    return g


def role_strips(name: str, frac: float = 1.0, glow: float = 1.1, color: str | None = None, width: float = 0.05):
    """Two lines in the road's role colour along its edges (unlit, they glow a little in bloom)."""
    r = ROADS[name]
    if frac <= 0.01:
        return m.Group()
    parts = []
    for sgn in (-1, 1):
        L, R, _ = edges(r, width / 2, offset=sgn * (r.half + 0.11), z=ZR[r.kind] + 0.004, s0=0.25, s1=0.25 + (r.length - 0.5) * frac)
        parts.append(_strip(L, R))
    V, F = G.join(parts)
    c = np.clip(G.rgb(color or ROLE[r.kind]) * glow, 0, 1)
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[c, 1.0], (len(V), 1)))


def place(name: str, s: float, lane: float = 0.0):
    """(x, y, yaw) of a car on a road at distance s, `lane` metres to the right of the centre line."""
    x, y, yaw = ROADS[name].at(s)
    return x + np.sin(yaw) * lane, y - np.cos(yaw) * lane, yaw


# ── buildings ────────────────────────────────────────────────────────────────────────────
def district(x, y):
    if x < -9.5:
        return "home"
    if x > 9.5:
        return "work"
    return "mid"


@lru_cache(maxsize=None)
def lots():
    """(cx, cy, kind) for every block that is free of the story's roads and the plaza."""
    out = []
    x0, x1, y0, y1 = EXT
    for cx in np.arange(x0 + PITCH / 2, x1, PITCH):
        for cy in np.arange(y0 + PITCH / 2, y1, PITCH):
            if abs(cx - PLAZA[0]) < PLAZA[2] + 0.2 and abs(cy - PLAZA[1]) < PLAZA[2] + 0.2:
                continue
            if near_road(cx, cy, 1.05):
                continue
            out.append((float(cx), float(cy), district(cx, cy)))
    return out


def _house_mesh(kind: int, wall: str, roof: str, x, y, yaw, size):
    V, F, C, part, _ = MD.load("suburban", f"house_type{kind:02d}")
    C = C.copy()
    for mat, color in {"_defaultMat": wall, "roof": roof, "border": "#F4EDE0", "window": "#35566E", "door": "#6B412C"}.items():
        C[part == mat] = G.rgb(color)
    c, s_ = np.cos(yaw), np.sin(yaw)
    W = V * size @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]) + [x, y, 0.0]
    return W, F, C


def houses() -> m.MeshMobject:
    rng = np.random.default_rng([G.SEED, 501])
    walls = ["#EFE4CF", "#E4D2B0", "#D9C2A0", "#F2EADB", "#C9D3D8", "#E8C9A8"]
    roofs = ["#B8432F", "#A63A2A", "#C4583A", "#8E3A2E", "#B24E36"]
    Vs, Fs, Cs, off = [], [], [], 0
    hb = (PITCH - STREET) / 2
    for cx, cy, kind in lots():
        if kind != "home":
            continue
        for dx in (-hb / 2, hb / 2):
            for dy in (-hb / 2, hb / 2):
                if rng.random() < 0.12:
                    continue
                yaw = (np.pi / 2 if dy > 0 else -np.pi / 2) + rng.normal(0, 0.03)
                V, F, C = _house_mesh(int(rng.integers(1, 9)), walls[rng.integers(len(walls))], roofs[rng.integers(len(roofs))],
                                      cx + dx, cy + dy, yaw, 0.55)
                Vs.append(V); Fs.append(F + off); Cs.append(np.c_[C, np.ones(len(V))]); off += len(V)
    mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
    mob.set_material(m.Material(roughness=0.75, reflectance=0.3))
    return mob


def buildings() -> m.Group:
    """Mid-rise brick and stone in the middle, glass towers at work, taller further out."""
    rng = np.random.default_rng([G.SEED, 502])
    walls: dict[str, list] = {}
    roofs, surfaces = [], {}
    hb = (PITCH - STREET) / 2 - 0.08
    for cx, cy, kind in lots():
        if kind == "home":
            continue
        if kind == "work":
            far = np.clip((cx - 9.5) / 12, 0, 1)
            pieces = [(cx, cy, hb, hb)] if rng.random() < 0.6 else \
                [(cx - hb / 2, cy, hb / 2 - 0.04, hb), (cx + hb / 2, cy, hb / 2 - 0.04, hb)]
            for x, y, wx, wy in pieces:
                h = rng.uniform(1.4, 2.4) + far * rng.uniform(1.0, 3.5)
                style = ["glass", "steel", "glass", "lime"][rng.integers(4)]
                walls.setdefault(style, []).extend(city._faces(x - wx, x + wx, y - wy, y + wy, 0.0, h, tile=0.5))
                roofs += city._roof(x - wx, x + wx, y - wy, y + wy, h, rng, False, surfaces)
        else:
            for k in range(int(rng.integers(2, 4))):  # a row of narrow fronts along the block
                n = 3
                w = 2 * hb / n
                for j in range(n):
                    if rng.random() < 0.15:
                        continue
                    x0 = cx - hb + j * w
                    y0, y1 = (cy - hb, cy - 0.05) if k % 2 == 0 else (cy + 0.05, cy + hb)
                    h = rng.uniform(0.3, 0.75)
                    style = ["tan", "lime", "brick", "tan", "lime"][rng.integers(5)]
                    walls.setdefault(style, []).extend(city._faces(x0 + 0.02, x0 + w - 0.02, y0, y1, 0.0, h, tile=0.32))
                    roofs.append((G.box((x0 + w / 2, (y0 + y1) / 2, h + 0.015), (w - 0.04, y1 - y0, 0.03)),
                                  ["#9A9184", "#B3A996", "#8A8378", "#A0634E"][rng.integers(4)]))
                if k >= 1:
                    break
    g = m.Group()
    for style, qs in walls.items():
        gloss = style in ("glass", "steel")
        g.add(G.quads(qs, city.facade(style), roughness=0.25 if gloss else 0.8, reflectance=0.7 if gloss else 0.3))
    for kind, qs in surfaces.items():
        g.add(G.quads(qs, city.roof_texture(kind), roughness=0.95, reflectance=0.2))
    g.add(G.coloured(roofs))
    return g


# ── trees ────────────────────────────────────────────────────────────────────────────────
def _ico(level=1):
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
    return np.array(V), np.array(F)


def tree_sites():
    rng = np.random.default_rng([G.SEED, 503])
    sites = []
    px, py, ph = PLAZA
    for sx in (-1, 1):
        for sy in (-1, 1):
            for _ in range(7):
                x, y = px + sx * ph * 0.55 + rng.uniform(-0.7, 0.7), py + sy * ph * 0.55 + rng.uniform(-0.7, 0.7)
                if not near_road(x, y, 0.35):
                    sites.append((x, y, 0.32))
    hb = (PITCH - STREET) / 2
    for cx, cy, kind in lots():  # gardens in home, street trees elsewhere
        if kind == "home":
            for _ in range(2):
                sites.append((cx + rng.uniform(-hb, hb) * 0.9, cy + rng.uniform(-0.15, 0.15), 0.2))
        elif rng.random() < 0.6:
            sites.append((cx + rng.choice([-1, 1]) * (hb + 0.08), cy + rng.uniform(-hb, hb), 0.16))
    for r in ROADS.values():  # trees along the expressways' verges
        if r.kind != "express":
            continue
        for s in np.arange(1.0, r.length - 1.0, 0.9):
            x, y, yaw = r.at(s)
            for sgn in (-1, 1):
                q = (x + np.sin(yaw) * sgn * (r.half + 0.45), y - np.cos(yaw) * sgn * (r.half + 0.45))
                if not near_road(*q, 0.3):
                    sites.append((*q, 0.2))
    return sites


def trees() -> m.MeshMobject:
    rng = np.random.default_rng([G.SEED, 504])
    greens = ["#3F6B2E", "#4C7A30", "#5C8A34", "#36603A", "#6B8E2F"]
    V0, F0 = _ico(1)
    Vs, Fs, Cs, off = [], [], [], 0
    for x, y, r in tree_sites():
        trunk_v, trunk_f = G.cyl((x, y, r * 0.6), r * 0.12, r * 1.2, n=6)
        Vs.append(trunk_v); Fs.append(trunk_f + off); Cs.append(np.tile([*G.rgb("#6A4A32"), 1], (len(trunk_v), 1))); off += len(trunk_v)
        for k in range(3):
            c = np.array([x, y, r * 1.6]) + (rng.normal(0, r * 0.35, 3) * [1, 1, 0.5] if k else 0)
            v = V0 * (1 + rng.normal(0, 0.18, len(V0)))[:, None] * r * (1.0 if k == 0 else 0.7) + c
            soup = v[F0].reshape(-1, 3)
            col = G.rgb(greens[rng.integers(len(greens))]) * (1 + rng.normal(0, 0.1, len(F0)))[:, None]
            Vs.append(soup); Fs.append(np.arange(len(soup)).reshape(-1, 3) + off)
            Cs.append(np.c_[np.clip(np.repeat(col, 3, 0), 0, 1), np.ones(len(soup))]); off += len(soup)
    mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
    mob.set_material(m.Material(roughness=0.9, reflectance=0.2))
    return mob


# ── barriers at the shortcut's mouths ────────────────────────────────────────────────────
def barriers(open_: float = 1.0) -> m.Group:
    """A striped boom across each mouth of the shortcut; open_ 1 = raised, 0 = down."""
    r = ROADS["shortcut"]
    parts, stripes = [], []
    for s, sgn in ((0.55, 1), (r.length - 0.55, -1)):
        x, y, yaw = r.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        post = np.array([x, y]) + side * sgn * (r.half + 0.12)
        parts.append((G.box((*post, 0.18), (0.08, 0.08, 0.36)), "#3A3D42"))
        ang = open_ * np.radians(80)
        tip_len = 2 * r.half + 0.1
        d = -side * sgn
        tip = np.array([*(post + d * tip_len * np.cos(ang)), 0.34 + tip_len * np.sin(ang)])
        base = np.array([*post, 0.34])
        n = 8
        for k in range(n):
            a, b = base + (tip - base) * k / n, base + (tip - base) * (k + 1) / n
            stripes.append((G.beam(a, b, 0.05, 0.05), "#D9382E" if k % 2 == 0 else "#F4F1EA"))
    return m.Group(G.coloured(parts, roughness=0.6), G.coloured(stripes, roughness=0.5))


def scenery() -> m.Group:
    g = m.Group(ground(), houses(), buildings(), trees())
    for name in ("express_top", "express_bot", "narrow_top", "narrow_bot"):
        g.add(road(name))
    return g


def env_hdr(path) -> str:
    from pathlib import Path

    path = Path(path)
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    stops = [(-1.0, (0.16, 0.15, 0.14)), (-0.1, (0.40, 0.37, 0.33)), (0.02, (0.95, 0.80, 0.62)),
             (0.3, (0.50, 0.66, 0.90)), (1.0, (0.18, 0.32, 0.66))]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    img[18:44, 20:70] += 0.9
    img[30:52, 150:180] += 0.5
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)
