"""The stylized toy city (v2, after the user rejected the textured look on 2026-11-29: "the roads look
ugly, disconnected ... have some kinda stylized art style ... low poly").

One street grid; every road, the story's included, is painted into ONE ground picture, so streets
always meet in real junctions. Flat pastel colours, low-poly buildings, no photo textures.
Grid pitch P; story roads lie on grid lines (world units, z up):
  narrow_top   home H(-14, 2) -> A(-2, 2)        one-lane street            amber
  express_top  A -> north -> east -> south -> W  4-lane avenue, long way    blue
  express_bot  H -> south -> east -> north -> B  4-lane avenue, long way    blue
  narrow_bot   B(2, -2) -> work W(14, -2)        one-lane street            amber
  shortcut     A -> B, diagonal across the plaza, new pale concrete       green
"""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import models as MD
import shapes as G

P = 2.0
H, A, B, W = (-14.0, 2.0), (-2.0, 2.0), (2.0, -2.0), (14.0, -2.0)
CORNERS = {  # polylines through grid points; corners get rounded
    "narrow_top": [H, A],
    "express_top": [A, (-2.0, 8.0), (14.0, 8.0), W],
    "express_bot": [H, (-14.0, -8.0), (2.0, -8.0), B],
    "narrow_bot": [B, W],
    "shortcut": [A, B],
}
RADIUS = {"express": 2.2, "narrow": 0.6, "shortcut": 0.0}
HALF = {"minor": 0.24, "narrow": 0.32, "express": 0.95, "shortcut": 0.62}
EXT = (-36.0, 36.0, -24.0, 24.0)
PPU = 64
JUNCTION_R = 1.2
PLAZA = (-2.0, 2.0, -2.0, 2.0)  # x0, x1, y0, y1: no minor streets, paving + lawns
INK = {
    "ground": "#D9C7A4", "pavement": "#D8D2C6", "kerb": "#C9BFAE", "street": "#7E7C7A", "narrow": "#6E6B68",
    "express": "#4C4F57", "shortcut": "#3A3E46", "line": "#FFFFFF", "median": "#F2C14E", "lawn": "#7DBA4E",
    "plaza": "#E2B98E",
}
ROLE = {"narrow": "#FFB13D", "express": "#4FA3FF", "shortcut": "#3FD68A"}


def _fillet(pts, r, step=0.05):
    """A polyline with each inner corner replaced by a circular arc of radius r, evenly resampled."""
    pts = [np.asarray(p, float) for p in pts]
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        ang = np.arccos(np.clip(u @ v, -1, 1))
        t = r / np.tan(ang / 2) if r > 0 else 0.0
        p0, p1 = b + u * t, b + v * t
        out.append(p0)
        if r > 0:
            bis = (u + v) / np.linalg.norm(u + v)
            cen = b + bis * r / np.sin(ang / 2)
            a0, a1 = np.arctan2(*(p0 - cen)[::-1]), np.arctan2(*(p1 - cen)[::-1])
            d = (a1 - a0 + np.pi) % (2 * np.pi) - np.pi
            for k in np.linspace(0, 1, 24)[1:-1]:
                out.append(cen + r * np.array([np.cos(a0 + d * k), np.sin(a0 + d * k)]))
        out.append(p1)
    out.append(pts[-1])
    p = np.array(out)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = np.linspace(0, s[-1], max(8, int(s[-1] / step)))
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]


class Road:
    def __init__(self, name):
        self.name, self.kind = name, name.split("_")[0]
        self.p = _fillet(CORNERS[name], RADIUS[self.kind])
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))]
        self.length = float(self.s[-1])
        self.half = HALF[self.kind]

    def at(self, s):
        s = float(np.clip(s, 0, self.length))
        x, y = np.interp(s, self.s, self.p[:, 0]), np.interp(s, self.s, self.p[:, 1])
        s0, s1 = max(s - 0.05, 0), min(s + 0.05, self.length)
        dx = np.interp(s1, self.s, self.p[:, 0]) - np.interp(s0, self.s, self.p[:, 0])
        dy = np.interp(s1, self.s, self.p[:, 1]) - np.interp(s0, self.s, self.p[:, 1])
        return float(x), float(y), float(np.arctan2(dy, dx))


ROADS = {n: Road(n) for n in CORNERS}


def place(name, s, lane=0.0):
    x, y, yaw = ROADS[name].at(s)
    return x + np.sin(yaw) * lane, y - np.cos(yaw) * lane, yaw


def near_road(x, y, pad):
    return any(np.min(np.hypot(r.p[:, 0] - x, r.p[:, 1] - y)) < r.half + pad for r in ROADS.values())


def in_plaza(x, y, pad=0.0):
    x0, x1, y0, y1 = PLAZA
    return x0 - pad < x < x1 + pad and y0 - pad < y < y1 + pad


# ── the ground picture: blocks, every street, the story roads, markings ──────────────────
def _Q(x, y):
    return ((x - EXT[0]) * PPU, (EXT[3] - y) * PPU)


def _poly(d, pts, half, fill, caps=True):
    w = int(2 * half * PPU)
    q = [_Q(*p) for p in pts]
    if len(pts) > 2:  # a dense curved road: fill its outline (wide joined lines leave wedges on bends)
        p = np.asarray(pts, float)
        ring = np.vstack([_offset(p, half), _offset(p, -half)[::-1]])
        d.polygon([_Q(*v) for v in ring], fill=fill)
    else:
        d.line(q, fill=fill, width=w)
    for e in ((q[0], q[-1]) if caps else ()):
        r = half * PPU
        d.ellipse([e[0] - r, e[1] - r, e[0] + r, e[1] + r], fill=fill)


def _offset(p, off):
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    return p + np.c_[-d[:, 1], d[:, 0]] * off


def _dashes(d, p, off, fill, dash=0.35, gap=0.35, width=0.05, trim=0.0):
    q = _offset(p, off)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    t = trim
    while t < s[-1] - trim:
        idx = np.where((s >= t) & (s <= min(t + dash, s[-1] - trim)))[0]
        if len(idx) > 1:
            d.line([_Q(*q[i]) for i in idx], fill=fill, width=max(1, int(width * PPU)))
        t += dash + gap


def _solid(d, p, off, fill, width=0.05, trim=0.0):
    q = _offset(p, off)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    idx = np.where((s >= trim) & (s <= s[-1] - trim))[0]
    d.line([_Q(*q[i]) for i in idx], fill=fill, width=max(1, int(width * PPU)))


def minor_streets():
    """Grid lines as (a, b) segments, cut out of the plaza."""
    x0, x1, y0, y1 = EXT
    segs = []
    for x in np.arange(-36, 37, P):
        if PLAZA[0] < x < PLAZA[1]:
            segs += [((x, y0), (x, PLAZA[2])), ((x, PLAZA[3]), (x, y1))]
        else:
            segs.append(((x, y0), (x, y1)))
    for y in np.arange(-24, 25, P):
        if PLAZA[2] < y < PLAZA[3]:
            segs += [((x0, y), (PLAZA[0], y)), ((PLAZA[1], y), (x1, y))]
        else:
            segs.append(((x0, y), (x1, y)))
    return segs


@lru_cache(maxsize=None)
def ground_texture(shortcut: bool = True) -> np.ndarray:
    x0, x1, y0, y1 = EXT
    w, h = int((x1 - x0) * PPU), int((y1 - y0) * PPU)
    im = Image.new("RGB", (w, h), INK["pavement"])
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    hb = P / 2 - HALF["minor"] - 0.12  # block inner half size (inside the pavement ring)
    for cx in np.arange(-35, 36, P):
        for cy in np.arange(-23, 24, P):
            if in_plaza(cx, cy):
                continue
            col = INK["lawn"] if cx < -8 else G.mix(INK["ground"], "#FFFFFF", rng.uniform(0, 0.15))
            d.rounded_rectangle([*_Q(cx - hb, cy + hb), *_Q(cx + hb, cy - hb)], radius=int(0.12 * PPU), fill=col)
    # the plaza: paving, four lawns, a fountain
    px0, px1, py0, py1 = PLAZA
    d.rectangle([*_Q(px0, py1), *_Q(px1, py0)], fill=INK["plaza"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * 1.0, sy * 1.0)
            d.rounded_rectangle([*_Q(c[0] - 0.62, c[1] + 0.62), *_Q(c[0] + 0.62, c[1] - 0.62)], radius=int(0.2 * PPU), fill=INK["lawn"])
    # asphalt: every street into one mask, then rounded kerb corners at every junction (a morphological
    # closing), the fillets painted with the nearest road's colour, then one kerb ring round all of it
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)

    def lay(pts, half, fill, caps=True):
        _poly(d, pts, half, fill, caps)
        _poly(dm, pts, half, 255, caps)

    for a, b in minor_streets():
        lay([a, b], HALF["minor"], INK["street"])
    order = (["shortcut"] if shortcut else []) + ["narrow_top", "narrow_bot", "express_top", "express_bot"]
    for n in order:
        r = ROADS[n]
        lay(r.p, r.half, INK[r.kind], caps=False)
    pad = JUNCTION_R
    for node in (H, A, B, W):  # a round junction, the expressway's colour
        box = [*_Q(node[0] - pad, node[1] + pad), *_Q(node[0] + pad, node[1] - pad)]
        d.ellipse(box, fill=INK["express"])
        dm.ellipse(box, fill=255)
    from scipy import ndimage as nd
    M = np.asarray(mask) > 127
    R = 0.16 * PPU
    dil = nd.distance_transform_edt(~M) <= R
    closed = nd.distance_transform_edt(dil) > R
    yy, xx = np.mgrid[0:h, 0:w]
    near = np.zeros((h, w), bool)
    for node in (H, A, B, W):  # fillets only at the story's four junctions
        qx, qy = _Q(*node)
        near |= (xx - qx) ** 2 + (yy - qy) ** 2 < ((JUNCTION_R + 0.6) * PPU) ** 2
    closed = (closed & near) | M
    _, (iy, ix) = nd.distance_transform_edt(~M, return_indices=True)
    arr = np.asarray(im).copy()
    fill = closed & ~M
    arr[fill] = arr[iy[fill], ix[fill]]
    kerb = (nd.distance_transform_edt(~closed) <= 0.07 * PPU) & ~closed
    arr[kerb] = np.array(G.rgb(INK["kerb"]) * 255, np.uint8)
    im = Image.fromarray(arr)
    d = ImageDraw.Draw(im)
    for node in (H, A, B, W):  # a painted mini-roundabout in each junction
        for a0 in np.arange(0, 360, 30):
            box = [*_Q(node[0] - 0.5, node[1] + 0.5), *_Q(node[0] + 0.5, node[1] - 0.5)]
            d.arc(box, a0, a0 + 18, fill=INK["line"], width=int(0.05 * PPU))
        box = [*_Q(node[0] - 0.24, node[1] + 0.24), *_Q(node[0] + 0.24, node[1] - 0.24)]
        d.ellipse(box, fill=INK["line"])
    for n in order:  # markings stop short of the junction pads
        r = ROADS[n]
        if r.kind == "express":
            _solid(d, r.p, 0.0, INK["median"], 0.07, trim=1.35)
            for off in (-0.48, 0.48):
                _dashes(d, r.p, off, INK["line"], trim=1.4)
            for off in (-0.86, 0.86):
                _solid(d, r.p, off, INK["line"], 0.04, trim=1.1)
        elif r.kind == "shortcut":
            _solid(d, r.p, 0.0, INK["median"], 0.06, trim=1.35)
            for off in (-0.54, 0.54):
                _solid(d, r.p, off, INK["line"], 0.04, trim=1.15)
        else:
            for off in (-0.26, 0.26):
                _solid(d, r.p, off, INK["line"], 0.035, trim=1.1)
        for end in (0, 1):  # stop bar and a zebra where the road meets a pad
            k = int(1.3 / 0.05) if end == 0 else len(r.p) - 1 - int(1.3 / 0.05)
            if not 0 < k < len(r.p) - 1:
                continue
            q, t = r.p[k], r.p[min(k + 1, len(r.p) - 1)] - r.p[max(k - 1, 0)]
            t = t / np.linalg.norm(t)
            nrm = np.array([-t[1], t[0]])
            for j in np.arange(-r.half + 0.08, r.half - 0.05, 0.16):
                a, b = q + nrm * j + t * 0.0, q + nrm * (j + 0.08)
                c = q + nrm * (j + 0.08) + t * (0.28 if end == 0 else -0.28)
                e = q + nrm * j + t * (0.28 if end == 0 else -0.28)
                d.polygon([_Q(*a), _Q(*b), _Q(*c), _Q(*e)], fill=INK["line"])
    img = im.filter(ImageFilter.GaussianBlur(0.35))
    col = np.asarray(img, np.float32) / 255
    return G.rgba8(col)


def shadow_polys(boxes, sun):
    """Each box's shadow on z = 0 along the sun (`sun`: direction toward the sun): the convex hull
    of its footprint and its roof projected down."""
    from scipy.spatial import ConvexHull
    L = np.asarray(sun, float)
    L = L / np.linalg.norm(L)
    k = L[:2] / L[2]
    out = []
    for x0, x1, y0, y1, h in boxes:
        foot = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        pts = np.vstack([foot, foot - k * h])
        hull = ConvexHull(pts)
        out.append(pts[hull.vertices])
    return out


def baked(tex: np.ndarray, sun, strength=0.85, tint="#2E3A66") -> np.ndarray:
    """The ground picture darkened under every caster's shadow (one mask: no double darkening)."""
    h, w = tex.shape[:2]
    mask = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(mask)
    for poly in shadow_polys(CASTERS, sun):
        dm.polygon([_Q(*p) for p in poly], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(1.2))
    a = (np.asarray(mask, np.float32) / 255 * strength)[..., None]
    col = tex[..., :3].astype(np.float32) / 255
    shade = col * G.rgb(tint) * 1.6
    col = col * (1 - a) + np.clip(shade, 0, 1) * a
    return G.rgba8(col)


SUN = None  # direction toward the sun for baked shadows (set by the shot)


def ground(shortcut=True) -> m.MeshMobject:
    """The ground picture; with REGION set, only that part of it (a smaller shadow-map fit)."""
    X0, X1, Y0, Y1 = EXT
    x0, x1, y0, y1 = (max(REGION[0] - 2, X0), min(REGION[1] + 2, X1), max(REGION[2] - 2, Y0), min(REGION[3] + 2, Y1)) if REGION else EXT
    U = lambda x: (x - X0) / (X1 - X0)
    V = lambda y: (Y1 - y) / (Y1 - Y0)
    v, f, u = G.quad_parts([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)],
                           ((U(x0), V(y1)), (U(x1), V(y1)), (U(x1), V(y0)), (U(x0), V(y0))))
    tex = ground_texture(shortcut)
    if SUN is not None:
        tex = baked(tex, SUN)
    return G.textured(v, f, u, tex, roughness=0.95, reflectance=0.15)


def role_lines(name, frac=1.0, color=None, width=0.06, glow=1.0):
    """Thin lines in the road's role colour on its two kerbs (unlit)."""
    r = ROADS[name]
    if frac <= 0.01:
        return m.Group()
    trim = int((JUNCTION_R + 0.2) / 0.05)
    n = max(2, int((len(r.p) - 2 * trim) * frac))
    pts = r.p[trim:trim + n]
    parts = []
    for sgn in (-1, 1):
        q = _offset(pts, sgn * (r.half + 0.04))
        L, R = _offset(q, width / 2), _offset(q, -width / 2)
        z = np.full((n, 1), 0.012)
        V = np.concatenate([np.c_[L, z], np.c_[R, z]])
        a = np.arange(n - 1)
        F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
        parts.append((V, F))
    V, F = G.join(parts)
    c = np.clip(G.rgb(color or ROLE[r.kind]) * glow, 0, 1)
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[c, 1.0], (len(V), 1)))


# ── buildings: flat pastel low-poly ──────────────────────────────────────────────────────
PASTEL = ["#EE9A7E", "#F2C27A", "#8EC1E6", "#B5A2E0", "#E9D8B8", "#94D1A4", "#EFA3B5", "#E3C489"]
TOWER = ["#D6E6F2", "#A9D6DE", "#F1DDC2", "#9EC6EA", "#C6DDBF", "#EFC7AE"]


CASTERS = []  # (x0, x1, y0, y1, h) boxes, filled while the city is built: baked sun shadows
REGION = None  # (x0, x1, y0, y1): only build buildings and trees here (sharper sun shadows per shot)


def lots():
    out = []
    for cx in np.arange(-35, 36, P):
        for cy in np.arange(-23, 24, P):
            if in_plaza(cx, cy, 0.1) or near_road(cx, cy, 0.95):
                continue
            if REGION and not (REGION[0] <= cx <= REGION[1] and REGION[2] <= cy <= REGION[3]):
                continue
            work = 8 < cx < 21 and abs(cy) < 10
            out.append((float(cx), float(cy), "home" if cx < -8 else "work" if work else "mid"))
    return out


GLASS, FRAME = "#4C6E91", "#FFFFFF"
AWNING = [("#E8473B", "#FFFFFF"), ("#2BA59A", "#FFFFFF"), ("#F2A93B", "#FFFFFF"), ("#4F7FD9", "#FFFFFF")]


def _faces4(x0, x1, y0, y1):
    """(start point, along unit, outward normal, length) for the four walls."""
    return [((x0, y0), (1, 0), (0, -1), x1 - x0), ((x1, y0), (0, 1), (1, 0), y1 - y0),
            ((x1, y1), (-1, 0), (0, 1), x1 - x0), ((x0, y1), (0, -1), (-1, 0), y1 - y0)]


def _window(parts, c, along, out, z, w, h, frame=FRAME, glass=GLASS):
    ax, ay = along
    nx, ny = out
    yaw_w = (abs(ax) * w + abs(nx) * 0.03, abs(ay) * w + abs(ny) * 0.03)
    parts.append((G.box((c[0] + nx * 0.012, c[1] + ny * 0.012, z), (yaw_w[0] + abs(ax) * 0.04, yaw_w[1] + abs(ay) * 0.04, h + 0.04)), frame))
    parts.append((G.box((c[0] + nx * 0.022, c[1] + ny * 0.022, z), (yaw_w[0], yaw_w[1], h)), glass))
    parts.append((G.box((c[0] + nx * 0.03, c[1] + ny * 0.03, z - h / 2 - 0.02), (yaw_w[0] + abs(ax) * 0.06 + abs(nx) * 0.03,
                                                                             yaw_w[1] + abs(ay) * 0.06 + abs(ny) * 0.03, 0.025)), frame))


def _shop_or_flats(parts, rng, x0, x1, y0, y1, h, colour, street_side, detail=True):
    """A cartoon mid-rise: shop floor with awning and door on the street side, framed windows above,
    a parapet, and roof clutter (water tank, AC boxes, a stair hut)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    CASTERS.append((x0, x1, y0, y1, h + 0.1))
    base = 0.3
    parts.append((G.box((cx, cy, base / 2), (x1 - x0, y1 - y0, base)), G.mix(colour, "#FFFFFF", 0.35)))
    parts.append((G.box((cx, cy, base + (h - base) / 2), (x1 - x0, y1 - y0, h - base)), colour))
    parts.append((G.box((cx, cy, base + 0.01), (x1 - x0 + 0.05, y1 - y0 + 0.05, 0.035)), G.mix(colour, "#5A5060", 0.3)))
    parts.append((G.box((cx, cy, h + 0.04), (x1 - x0 + 0.04, y1 - y0 + 0.04, 0.08)), G.mix(colour, "#5A5060", 0.35)))
    parts.append((G.box((cx, cy, h + 0.07), (x1 - x0 - 0.08, y1 - y0 - 0.08, 0.04)), "#9C958C"))
    if not detail:
        return
    for k, ((sx, sy), along, out, L) in enumerate(_faces4(x0, x1, y0, y1)):
        n = max(1, int(L / 0.26))
        for i in range(n):
            t = (i + 0.5) * L / n
            c = (sx + along[0] * t + out[0] * 0.0, sy + along[1] * t + out[1] * 0.0)
            z = base + 0.2
            while z < h - 0.12:
                _window(parts, c, along, out, z, 0.12, 0.15)
                z += 0.3
        if k == street_side:  # shop window, door, awning
            mid = (sx + along[0] * L / 2, sy + along[1] * L / 2)
            _window(parts, (mid[0] - along[0] * L * 0.22, mid[1] - along[1] * L * 0.22), along, out, 0.14, L * 0.3, 0.16, "#FFFFFF", "#6FA3C8")
            parts.append((G.box((mid[0] + along[0] * L * 0.2 + out[0] * 0.02, mid[1] + along[1] * L * 0.2 + out[1] * 0.02, 0.11),
                                (abs(along[0]) * 0.1 + abs(out[0]) * 0.03, abs(along[1]) * 0.1 + abs(out[1]) * 0.03, 0.22)), "#8A5A3C"))
            a, b = AWNING[rng.integers(len(AWNING))]
            m_ = 6
            for j in range(m_):
                t0 = L * 0.08 + (L * 0.84) * j / m_
                cc = (sx + along[0] * (t0 + L * 0.84 / m_ / 2) + out[0] * 0.09, sy + along[1] * (t0 + L * 0.84 / m_ / 2) + out[1] * 0.09)
                parts.append((G.box((cc[0], cc[1], 0.27), (abs(along[0]) * L * 0.84 / m_ + abs(out[0]) * 0.18,
                                                           abs(along[1]) * L * 0.84 / m_ + abs(out[1]) * 0.18, 0.03)), a if j % 2 else b))
    r = rng.random()  # roof clutter
    if r < 0.45:
        tx, ty = cx + rng.uniform(-0.15, 0.15), cy + rng.uniform(-0.15, 0.15)
        for ox in (-0.06, 0.06):
            for oy in (-0.06, 0.06):
                parts.append((G.box((tx + ox, ty + oy, h + 0.15), (0.025, 0.025, 0.2)), "#6B5A4A"))
        parts.append((G.cyl((tx, ty, h + 0.34), 0.11, 0.22, n=10), "#B9845A"))
        parts.append((G.cyl((tx, ty, h + 0.5), 0.12, 0.1, n=10, r1=0.01), "#7A5A44"))
    elif r < 0.8:
        for _ in range(2):
            ax, ay = cx + rng.uniform(-0.2, 0.2) * (x1 - x0), cy + rng.uniform(-0.2, 0.2) * (y1 - y0)
            parts.append((G.box((ax, ay, h + 0.13), (0.13, 0.11, 0.09)), "#D7DCE0"))
            parts.append((G.cyl((ax, ay, h + 0.18), 0.04, 0.01, n=8), "#4A5058"))
    else:
        parts.append((G.box((cx + 0.1, cy, h + 0.17), (0.22, 0.18, 0.18)), G.mix(colour, "#FFFFFF", 0.2)))
        parts.append((G.box((cx + 0.1, cy, h + 0.275), (0.26, 0.22, 0.03)), "#6E6670"))


def _tower(parts, rng, x0, x1, y0, y1, h, colour, detail=True):
    """A cartoon office tower: a podium with a canopy, a glass curtain wall drawn as mullions and
    floor bands, a crown, and an antenna or a rooftop box."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    CASTERS.append((x0, x1, y0, y1, h + 0.15))
    glass = G.mix("#7FB2DA", colour, 0.25)
    parts.append((G.box((cx, cy, 0.2), (x1 - x0 + 0.08, y1 - y0 + 0.08, 0.4)), G.mix(colour, "#FFFFFF", 0.4)))
    parts.append((G.box((cx, cy, 0.4 + (h - 0.4) / 2), (x1 - x0, y1 - y0, h - 0.4)), glass))
    if detail:
        for (sx, sy), along, out, L in _faces4(x0, x1, y0, y1):
            n = max(2, int(L / 0.2))
            for i in range(n + 1):  # mullions
                t = i * L / n
                c = (sx + along[0] * t + out[0] * 0.012, sy + along[1] * t + out[1] * 0.012)
                parts.append((G.box((c[0], c[1], 0.4 + (h - 0.4) / 2), (0.035, 0.035, h - 0.4)), colour))
            mid = (sx + along[0] * L / 2 + out[0] * 0.12, sy + along[1] * L / 2 + out[1] * 0.12)
            parts.append((G.box((mid[0], mid[1], 0.42), (abs(along[0]) * L * 0.5 + abs(out[0]) * 0.24,
                                                         abs(along[1]) * L * 0.5 + abs(out[1]) * 0.24, 0.04)), "#F2F2F2"))
        z = 0.4 + 0.3
        while z < h - 0.05:  # floor bands
            parts.append((G.box((cx, cy, z), (x1 - x0 + 0.03, y1 - y0 + 0.03, 0.05)), colour))
            z += 0.3
    parts.append((G.box((cx, cy, h + 0.06), (x1 - x0 + 0.06, y1 - y0 + 0.06, 0.12)), colour))
    if rng.random() < 0.5:
        parts.append((G.cyl((cx, cy, h + 0.45), 0.02, 0.7, n=6), "#C8CCD0"))
        parts.append((G.cyl((cx, cy, h + 0.82), 0.04, 0.04, n=8), "#E8473B"))
    else:
        parts.append((G.box((cx, cy, h + 0.22), ((x1 - x0) * 0.5, (y1 - y0) * 0.5, 0.2)), G.mix(colour, "#FFFFFF", 0.3)))


def buildings() -> m.MeshMobject:
    rng = np.random.default_rng(11)
    parts = []
    hb = P / 2 - HALF["minor"] - 0.2
    for cx, cy, kind in lots():
        far = abs(cx) > 24 or abs(cy) > 15
        detail = not (abs(cx) > 28 or abs(cy) > 18)
        if kind == "home":
            continue
        if kind == "mid":
            pieces = ((-hb / 2, 0, hb / 2 - 0.04, hb), (hb / 2, 0, hb / 2 - 0.04, hb)) if rng.random() < 0.6 else ((0, 0, hb, hb),)
            for dx, dy, wx, wy in pieces:
                h = rng.uniform(0.75, 1.45) * (1.2 if far else 1.0)
                c = PASTEL[rng.integers(len(PASTEL))]
                _shop_or_flats(parts, rng, cx + dx - wx, cx + dx + wx, cy + dy - wy, cy + dy + wy, h, c, int(rng.integers(4)), detail)
        else:
            h = rng.uniform(2.2, 3.4) + np.clip((cx - 8) / 10, 0, 1) * rng.uniform(0.5, 3.0)
            c = TOWER[rng.integers(len(TOWER))]
            if rng.random() < 0.45:
                _tower(parts, rng, cx - hb, cx + hb, cy - hb, cy + hb, h * 0.6, c, detail)
                _tower(parts, rng, cx - hb * 0.66, cx + hb * 0.66, cy - hb * 0.66, cy + hb * 0.66, h, c, detail)
            else:
                _tower(parts, rng, cx - hb * 0.9, cx + hb * 0.9, cy - hb * 0.9, cy + hb * 0.9, h, c, detail)
    return G.coloured(parts, roughness=0.7, reflectance=0.25)


def houses() -> m.MeshMobject:
    rng = np.random.default_rng(12)
    walls, roofs = ["#F3E2C8", "#F0C994", "#E6B7A0", "#C9DCE6", "#F5E8D2"], ["#D9553E", "#C8483A", "#E0723F", "#B9473F"]
    Vs, Fs, Cs, off = [], [], [], 0
    hb = P / 2 - HALF["minor"] - 0.2
    for cx, cy, kind in lots():
        if kind != "home":
            continue
        for dx in (-hb / 2, hb / 2):
            for dy in (-hb / 2, hb / 2):
                if rng.random() < 0.15:
                    continue
                V, F, C, part, _ = MD.load("suburban", f"house_type{int(rng.integers(1, 9)):02d}")
                C = C.copy()
                for mat, col in {"_defaultMat": walls[rng.integers(5)], "roof": roofs[rng.integers(4)], "border": "#FFFFFF",
                                 "window": "#7FA8C8", "door": "#B97A57"}.items():
                    C[part == mat] = G.rgb(col)
                yaw = (np.pi / 2 if dy > 0 else -np.pi / 2)
                c, s_ = np.cos(yaw), np.sin(yaw)
                Wv = V * 0.5 @ np.array([[c, s_, 0], [-s_, c, 0], [0, 0, 1]]) + [cx + dx, cy + dy, 0.0]
                CASTERS.append((cx + dx - 0.22, cx + dx + 0.22, cy + dy - 0.22, cy + dy + 0.22, 0.42))
                Vs.append(Wv); Fs.append(F + off); Cs.append(np.c_[C, np.ones(len(V))]); off += len(V)
    mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
    mob.set_material(m.Material(roughness=1.0, reflectance=0.05))
    return mob


def trees() -> m.MeshMobject:
    """Low-poly lollipops and cones, flat-shaded, along the avenues, in gardens and the plaza."""
    rng = np.random.default_rng(13)
    sites = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for _ in range(3):
                x, y = sx * 1.0 + rng.uniform(-0.45, 0.45), sy * 1.0 + rng.uniform(-0.45, 0.45)
                if not near_road(x, y, 0.25):
                    sites.append((x, y, 0.28))
    for n in ("express_top", "express_bot"):
        r = ROADS[n]
        for s in np.arange(1.0, r.length - 1.0, 1.0):
            x, y, yaw = r.at(s)
            for sgn in (-1, 1):
                q = (x + np.sin(yaw) * sgn * (r.half + 0.55), y - np.cos(yaw) * sgn * (r.half + 0.55))
                if not near_road(*q, 0.3) and not in_plaza(*q):
                    sites.append((*q, 0.22))
    hb = P / 2 - HALF["minor"] - 0.2
    for cx, cy, kind in lots():
        if kind == "home" and rng.random() < 0.7:
            sites.append((cx + rng.uniform(-hb, hb) * 0.8, cy + rng.uniform(-0.1, 0.1), 0.2))
    greens = ["#7FBF5A", "#5FA857", "#94C96A", "#6DB36B", "#4E9A5A"]
    Vs, Fs, Cs, off = [], [], [], 0

    def add(V, F, col):
        nonlocal off
        soup = V[F].reshape(-1, 3)
        Vs.append(soup); Fs.append(np.arange(len(soup)).reshape(-1, 3) + off)
        Cs.append(np.tile(np.r_[G.rgb(col), 1.0], (len(soup), 1))); off += len(soup)

    if REGION:
        sites = [q for q in sites if REGION[0] <= q[0] <= REGION[1] and REGION[2] <= q[1] <= REGION[3]]
    for x, y, r in sites:
        CASTERS.append((x - r * 0.75, x + r * 0.75, y - r * 0.75, y + r * 0.75, r * 2.2))
        add(*G.cyl((x, y, r * 0.5), r * 0.14, r * 1.0, n=6), "#9A6B4A")
        g = greens[rng.integers(len(greens))]
        if rng.random() < 0.35:
            V, F = G.cyl((x, y, r * 1.6), r * 0.75, r * 1.8, n=7, r1=0.0)
        else:
            t = np.linspace(0, 2 * np.pi, 7, endpoint=False)
            ring1 = np.c_[x + r * 0.9 * np.cos(t), y + r * 0.9 * np.sin(t), np.full(7, r * 1.35)]
            ring2 = np.c_[x + r * 0.9 * np.cos(t + 0.45), y + r * 0.9 * np.sin(t + 0.45), np.full(7, r * 2.05)]
            V = np.vstack([ring1, ring2, [[x, y, r * 0.95]], [[x, y, r * 2.45]]])
            F = []
            for k in range(7):
                a, b = k, (k + 1) % 7
                F += [[a, b, 7 + b], [a, 7 + b, 7 + a], [14, b, a], [15, 7 + a, 7 + b]]
            F = np.array(F)
        add(V, F, g)
    mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
    mob.set_material(m.Material(roughness=0.9, reflectance=0.15))
    return mob


def barriers(open_=1.0) -> m.MeshMobject:
    r = ROADS["shortcut"]
    parts = []
    for s, sgn in ((1.65, 1), (r.length - 1.65, -1)):
        x, y, yaw = r.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        post = np.array([x, y]) + side * sgn * (r.half + 0.14)
        parts.append((G.box((*post, 0.17), (0.09, 0.09, 0.34)), "#4A4F5A"))
        ang = open_ * np.radians(80)
        L = 2 * r.half + 0.1
        dirv = -side * sgn
        base = np.array([*post, 0.32])
        tip = np.array([*(post + dirv * L * np.cos(ang)), 0.32 + L * np.sin(ang)])
        for k in range(6):
            a, b = base + (tip - base) * k / 6, base + (tip - base) * (k + 1) / 6
            parts.append((G.beam(a, b, 0.06, 0.06), "#E8473B" if k % 2 == 0 else "#FFFFFF"))
    return G.coloured(parts, roughness=0.6)


def scenery(shortcut=True) -> m.Group:
    CASTERS.clear()
    rest = m.Group(houses(), buildings(), trees())  # registers the casters first
    return m.Group(ground(shortcut), rest)


def env_hdr(path) -> str:
    from pathlib import Path

    path = Path(path)
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    stops = [(-1.0, (0.5, 0.47, 0.42)), (-0.1, (0.75, 0.70, 0.62)), (0.02, (1.0, 0.90, 0.78)),
             (0.3, (0.86, 0.86, 0.84)), (1.0, (0.62, 0.70, 0.84))]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)
