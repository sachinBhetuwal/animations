"""Our own aircraft, all generated here (no downloads): lofted airframes with painted textures.

Every model is z up with its NOSE toward -x; +y is the pilot's right (starboard).

    cessna(prop_angle=0.5)   Cessna 172, true proportions, 1 m = 0.582 units (11.0 m span = 6.4)
    jet(prop=None)           single-seat aerobatic jet; red above, yellow below; roll about the x axis
    paper_plane()            folded paper dart; wings flat in z = 0

Each returns an m.Group of a few merged meshes. Extents (units): CESSNA_EXTENT, JET_EXTENT,
PAPER_EXTENT as ((x0, x1), (y0, y1), (z0, z1)).
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.interpolate import PchipInterpolator

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import manimgx as m

from mesh import FONTS, fbm, frozen, rgb

CESSNA_SCALE = 0.582  # units per metre
CESSNA_EXTENT = ((-1.69, 3.15), (-3.22, 3.22), (-1.02, 0.62))
JET_EXTENT = ((-3.17, 2.72), (-2.54, 2.54), (-0.46, 1.22))
PAPER_EXTENT = ((-2.30, 2.30), (-1.45, 1.45), (-0.75, 0.04))


# ── mesh building ─────────────────────────────────────────────────────────────────────────
def grid(P, uv=None, wrap=False):
    """Triangulate a lattice P[i, j] of points. Returns (V, F, UV|None)."""
    ni, nj = P.shape[:2]
    idx = np.arange(ni * nj).reshape(ni, nj)
    if wrap:
        idx = np.concatenate([idx, idx[:, :1]], 1)
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
    F = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)])
    return P.reshape(-1, 3), F, None if uv is None else uv.reshape(-1, 2)


def drop_slivers(V, F):
    n = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    return F[n > 1e-10]


def orient(V, F, outward):
    """Wind the triangles so their normals agree with outward(centroids) on balance."""
    c = V[F].mean(1)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    if np.einsum("ij,ij->i", n, outward(c)).sum() < 0:
        F = F[:, ::-1]
    return F


def closed_orient(V, F):
    c = V.mean(0)
    vol = np.einsum("ij,ij->i", V[F[:, 0]] - c, np.cross(V[F[:, 1]] - c, V[F[:, 2]] - c)).sum()
    return F[:, ::-1] if vol < 0 else F


def loft(rings, caps=True):
    """Closed rings joined into a tube; caps have their own vertices (a crisp edge)."""
    P = np.stack(rings)
    V, F, _ = grid(P, wrap=True)
    F = closed_orient(V, drop_slivers(V, F))
    if not caps:
        return V, F
    parts = [(V, F)]
    for i, other in ((0, 1), (-1, -2)):
        r = P[i]
        cv = np.vstack([r, r.mean(0)])
        n = len(r)
        cf = np.array([[n, k, (k + 1) % n] for k in range(n)])
        away = r.mean(0) - P[other].mean(0)
        parts.append((cv, orient(cv, cf, lambda c, away=away: np.tile(away, (len(c), 1)))))
    return join(parts)


def join(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def tube(points, radius, sides=10, caps=True):
    p = np.asarray(points, float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    a = np.zeros_like(tan)  # carried along the path (parallel transport): no twisting
    a[0] = np.cross(tan[0], np.eye(3)[np.argmin(np.abs(tan[0]))])
    for i in range(len(p)):
        v = a[max(i - 1, 0)] if i else a[0]
        v = v - np.dot(v, tan[i]) * tan[i]
        a[i] = v / (np.linalg.norm(v) + 1e-12)
    b = np.cross(tan, a)
    rad = np.broadcast_to(np.asarray(radius, float), (len(p),))
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = [p[i] + rad[i] * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(p))]
    return loft(rings, caps)


def revolve_x(center, xs, rs, n=40, caps=True, sy=1.0, sz=1.0):
    """Solid of revolution about an axis parallel to x."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.asarray(center, float)
    return loft([c + np.stack([np.full(n, x), sy * r * np.cos(t), sz * r * np.sin(t)], -1)
                 for x, r in zip(xs, rs)], caps)


def revolve_y(center, ys, rs, n=36):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.asarray(center, float)
    return loft([c + np.stack([r * np.cos(t), np.full(n, y), r * np.sin(t)], -1) for y, r in zip(ys, rs)])


def ellipsoid(center, rx, ry, rz, n=24, k=14):
    a = np.linspace(-np.pi / 2, np.pi / 2, k)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.asarray(center, float)
    rings = [c + np.stack([rx * np.cos(q) * np.cos(t), ry * np.cos(q) * np.sin(t), np.full(n, rz * np.sin(q))], -1)
             for q in a]
    return loft(rings, caps=False)


def curve(table, col):
    """A smooth, overshoot-free interpolation of column `col` against column 0."""
    T = np.asarray(table, float)
    return PchipInterpolator(T[:, 0], T[:, col])


class Builder:
    """Collects parts and merges them into one mesh per material / texture."""

    def __init__(self, scale=1.0, origin=(0, 0, 0)):
        self.s, self.o = scale, np.asarray(origin, float)
        self.solids: dict = {}
        self.maps: dict = {}

    def add(self, mesh, color, metallic=0.0, roughness=0.4, reflectance=0.5, opacity=1.0, lit=True):
        V, F = mesh
        col = np.empty((len(V), 4))
        if isinstance(color, np.ndarray) and color.ndim == 2:
            col[:, :3] = color
        else:
            col[:, :3] = rgb(color)
        col[:, 3] = opacity
        key = (metallic, roughness, reflectance, lit, opacity < 1)
        self.solids.setdefault(key, []).append((V, F, col))

    def paint(self, name, tex, V, F, uv, metallic=0.0, roughness=0.35, reflectance=0.5):
        self.maps.setdefault((name, metallic, roughness, reflectance), (tex, []))[1].append((V, F, uv))

    def group(self) -> m.Group:
        mobs = []
        for (_, metallic, roughness, reflectance), (tex, parts) in self.maps.items():
            V, F = join([(v, f) for v, f, _ in parts])
            uv = np.clip(np.concatenate([u for *_, u in parts]), 0, 1)
            mob = m.MeshMobject((V - self.o) * self.s, F, uvs=uv, texture=tex)
            mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
            mobs.append(mob)
        # translucent meshes last
        for key, parts in sorted(self.solids.items(), key=lambda kv: kv[0][4]):
            metallic, roughness, reflectance, lit, _ = key
            V, F = join([(v, f) for v, f, _ in parts])
            mob = m.MeshMobject((V - self.o) * self.s, F, vertex_colors=np.concatenate([c for *_, c in parts]))
            if lit:
                mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
            mobs.append(mob)
        return m.Group(*mobs)


# ── bodies and wings ──────────────────────────────────────────────────────────────────────
class Body:
    """A fuselage with superelliptic sections. Table rows: x, top z, bottom z, half width,
    exponent (2 = ellipse, higher = boxier)."""

    def __init__(self, table):
        self.x0, self.x1 = table[0][0], table[-1][0]
        self.zt, self.zb, self.w, self.n = (curve(table, c) for c in (1, 2, 3, 4))

    def point(self, x, t, out=0.0):
        """Surface point at station x and section angle t (0 = +y side, pi/2 = top)."""
        x, t = np.broadcast_arrays(np.asarray(x, float), np.asarray(t, float))
        zt, zb, w, n = self.zt(x), self.zb(x), self.w(x), self.n(x)
        zc, h = (zt + zb) / 2, (zt - zb) / 2
        c, s = np.cos(t), np.sin(t)
        cy = np.sign(c) * np.abs(c) ** (2 / n)
        cz = np.sign(s) * np.abs(s) ** (2 / n)
        P = np.stack([x, w * cy, zc + h * cz], -1)
        if out:
            g = np.stack([0 * x, np.sign(c) * np.abs(cy) ** (n - 1) / w, np.sign(s) * np.abs(cz) ** (n - 1) / h], -1)
            P = P + out * g / np.linalg.norm(g, axis=-1, keepdims=True)
        return P

    def angle(self, x, z):
        """The section angle (on the +y side) whose surface point is at height z."""
        zt, zb, n = self.zt(x), self.zb(x), self.n(x)
        q = np.clip((z - (zt + zb) / 2) / ((zt - zb) / 2), -1, 1)
        return np.arcsin(np.sign(q) * np.abs(q) ** (n / 2))

    def stations(self, count):
        k = (1 - np.cos(np.linspace(0, np.pi, count))) / 2
        u = 0.55 * k + 0.45 * np.linspace(0, 1, count)  # denser at the ends
        return self.x0 + (self.x1 - self.x0) * u


def airfoil(n=26, camber=0.0):
    """Chordwise stations 0..1 and upper / lower offsets for unit thickness."""
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2
    th = 5 * (0.2969 * np.sqrt(s) - 0.126 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1036 * s**4)
    p = 0.4
    cam = camber * np.where(s < p, (2 * p * s - s * s) / p**2, (1 - 2 * p + 2 * p * s - s * s) / (1 - p) ** 2)
    return s, th, cam


def wing(table, side, ny=60, tc_key=4, camber=0.0, split=4):
    """A wing panel. Table rows: |y|, leading-edge x, chord, chord-line z, thickness.
    Returns (upper, lower) as (V, F) so each can wear its own paint; the split sits just under
    the leading edge, where the skin is nearly flat."""
    ys = np.linspace(table[0][0], table[-1][0], ny)
    ys = np.unique(np.r_[ys, [r[0] for r in table]])
    T = np.asarray(table, float)
    le, ch, z, th = (np.interp(ys, T[:, 0], T[:, c]) for c in (1, 2, 3, tc_key))
    s, t, cam = airfoil(30, camber)
    up = np.stack([le[:, None] + ch[:, None] * s, np.repeat((side * ys)[:, None], len(s), 1),
                   z[:, None] + th[:, None] * t / 2 + ch[:, None] * cam], -1)
    lo = np.stack([le[:, None] + ch[:, None] * s, np.repeat((side * ys)[:, None], len(s), 1),
                   z[:, None] - th[:, None] * t / 2 + ch[:, None] * cam], -1)
    upper = np.concatenate([lo[:, split:0:-1], up], 1)
    lower = lo[:, split:]
    out = []
    for P, sign in ((upper, 1), (lower, -1)):
        V, F, _ = grid(P)
        F = drop_slivers(V, F)
        F = orient(V, F, lambda c, sign=sign: np.tile([0.0, 0.0, sign], (len(c), 1)))
        out.append((V, F))
    # the tip, closed
    ring = np.concatenate([up[-1], lo[-1][-2:0:-1]])
    cv = np.vstack([ring, ring.mean(0)])
    n = len(ring)
    cf = np.array([[n, k, (k + 1) % n] for k in range(n)])
    cf = orient(cv, cf, lambda c: np.tile([0.0, side, 0.0], (len(c), 1)))
    return out[0], out[1], (cv, cf)


# ── painting ──────────────────────────────────────────────────────────────────────────────
class Canvas:
    """A paint sheet addressed in model coordinates, drawn at 2x and scaled down."""

    def __init__(self, box, ppu, base, ss=2):
        (self.a0, self.a1), (self.b0, self.b1) = box
        self.W, self.H = int((self.a1 - self.a0) * ppu), int((self.b1 - self.b0) * ppu)
        self.ss, self.k = ss, ppu * ss
        self.im = Image.new("RGBA", (self.W * ss, self.H * ss), tuple(int(v * 255) for v in rgb(base)) + (255,))

    def px(self, a, b):
        return ((a - self.a0) * self.k, (self.b1 - b) * self.k)

    def draw(self, fn):
        ov = Image.new("RGBA", self.im.size)
        fn(ImageDraw.Draw(ov))
        self.im = Image.alpha_composite(self.im, ov)

    def poly(self, pts, fill):
        self.draw(lambda d: d.polygon([self.px(*p) for p in pts], fill=fill))

    def line(self, pts, fill, width):
        """width in model units."""
        w = max(int(round(width * self.k)), 1)
        self.draw(lambda d: d.line([self.px(*p) for p in pts], fill=fill, width=w, joint="curve"))

    def seam(self, pts, width, dark=(70, 78, 92, 150), light=(255, 255, 255, 120), rivets=0.0):
        self.line(pts, dark, width)
        self.line([(a + width, b - width) for a, b in pts], light, width * 0.7)
        if rivets:
            def fn(d):
                r = width * 0.75 * self.k
                for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
                    L = np.hypot(a1 - a0, b1 - b0)
                    if L < 1e-6:
                        continue
                    nx, ny = -(b1 - b0) / L, (a1 - a0) / L
                    for q in np.arange(rivets / 2, L, rivets):
                        x, y = self.px(a0 + (a1 - a0) * q / L + nx * width * 3.2, b0 + (b1 - b0) * q / L + ny * width * 3.2)
                        d.ellipse([x - r, y - r, x + r, y + r], fill=(80, 88, 100, 120))
            self.draw(fn)

    def ellipse(self, a, b, ra, rb, outline=None, fill=None, width=0.01):
        x0, y0 = self.px(a - ra, b + rb)
        x1, y1 = self.px(a + ra, b - rb)
        self.draw(lambda d: d.ellipse([x0, y0, x1, y1], outline=outline, fill=fill, width=max(int(width * self.k), 1)))

    def blur(self, pts, color, alpha, width, radius):
        """A soft stroke (shadow, soot, highlight)."""
        mask = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(mask).line([self.px(*p) for p in pts], fill=int(alpha), width=max(int(width * self.k), 1), joint="curve")
        mask = mask.filter(ImageFilter.GaussianBlur(radius * self.k))
        self.im = Image.composite(Image.new("RGBA", self.im.size, color), self.im, mask)

    def text(self, s, a, b, height, color, mirror=False, font="NotoSans[wght].ttf", weight="Bold", slant=0.18):
        path = next(iter(sorted(FONTS.rglob(font))), None) or next(iter(sorted(FONTS.rglob("*NotoSans*.ttf"))))
        f = ImageFont.truetype(str(path), int(height * self.k * 1.38))
        try:
            f.set_variation_by_name(weight)
        except (OSError, ValueError):
            pass
        l, t, r, bt = f.getbbox(s)
        pad = int((bt - t) * slant) + 4
        g = Image.new("RGBA", (r - l + 2 * pad, bt - t + 8))
        ImageDraw.Draw(g).text((pad - l, 4 - t), s, font=f, fill=color)
        g = g.transform(g.size, Image.AFFINE, (1, slant, -slant * g.height / 2, 0, 1, 0), Image.BICUBIC)
        if mirror:
            g = g.transpose(Image.FLIP_LEFT_RIGHT)
        x, y = self.px(a, b)
        ov = Image.new("RGBA", self.im.size)
        ov.paste(g, (int(x - g.width / 2), int(y - g.height / 2)))
        self.im = Image.alpha_composite(self.im, ov)

    def grain(self, amount, cell, seed):
        a = np.asarray(self.im, np.float32).copy()
        n = (fbm(a.shape[0], a.shape[1], cell, seed, 4) - 0.5).astype(np.float32)
        a[..., :3] *= (1 + amount * n)[..., None]
        self.im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

    def done(self):
        return frozen(np.asarray(self.im.resize((self.W, self.H), Image.LANCZOS)))


def uv_map(V, box, a=0, b=1):
    (a0, a1), (b0, b1) = box
    return np.stack([(V[:, a] - a0) / (a1 - a0), (b1 - V[:, b]) / (b1 - b0)], -1)


def ribbon(table, n=240):
    """Polygon of a stripe given rows (x, centre z, width)."""
    x = np.linspace(table[0][0], table[-1][0], n)
    z, w = curve(table, 1)(x), curve(table, 2)(x)
    return list(zip(x, z + w / 2)) + list(zip(x[::-1], (z - w / 2)[::-1]))


# ── Cessna 172 (metres: x from the spinner tip aft, z from the ground) ────────────────────
C_BODY = [  # x, top, bottom, half width, exponent
    [0.37, 1.485, 1.010, 0.300, 2.2], [0.43, 1.545, 0.935, 0.395, 2.4], [0.62, 1.605, 0.855, 0.475, 2.6],
    [1.00, 1.665, 0.800, 0.525, 2.8], [1.40, 1.705, 0.760, 0.548, 3.0], [1.68, 1.750, 0.735, 0.560, 3.0],
    [1.95, 1.955, 0.715, 0.570, 3.1], [2.28, 2.170, 0.705, 0.575, 3.2], [2.65, 2.225, 0.700, 0.575, 3.3],
    [3.20, 2.215, 0.715, 0.565, 3.3], [3.75, 2.150, 0.765, 0.525, 3.0], [4.20, 1.920, 0.850, 0.450, 2.7],
    [4.65, 1.720, 0.930, 0.370, 2.5], [5.50, 1.625, 1.055, 0.260, 2.4], [6.50, 1.550, 1.170, 0.160, 2.3],
    [7.40, 1.480, 1.265, 0.078, 2.2], [7.82, 1.435, 1.330, 0.012, 2.0]]
C_WING = [  # |y|, leading edge x, chord, z, thickness
    [0.00, 2.20, 1.63, 2.185, 0.196], [2.55, 2.20, 1.63, 2.262, 0.196], [5.00, 2.33, 1.22, 2.336, 0.135],
    [5.28, 2.355, 1.14, 2.345, 0.115], [5.40, 2.39, 1.06, 2.347, 0.085], [5.47, 2.46, 0.92, 2.348, 0.050],
    [5.50, 2.62, 0.66, 2.349, 0.012]]
C_TAIL = [
    [0.00, 6.62, 1.28, 1.43, 0.110], [0.35, 6.70, 1.18, 1.43, 0.100], [1.50, 6.97, 0.82, 1.43, 0.064],
    [1.65, 7.03, 0.74, 1.43, 0.048], [1.70, 7.12, 0.60, 1.43, 0.025], [1.715, 7.25, 0.40, 1.43, 0.006]]
C_FIN = [  # z, leading edge x, trailing edge x
    [1.36, 5.20, 7.76], [1.50, 5.70, 7.82], [1.62, 6.15, 7.88], [1.76, 6.50, 7.93], [2.00, 6.76, 8.02],
    [2.50, 7.27, 8.22], [2.62, 7.40, 8.28], [2.69, 7.52, 8.24], [2.725, 7.68, 8.12]]
SIDE_BOX = ((0.0, 8.4), (0.4, 2.85))
WING_BOX = ((1.9, 4.2), (-5.6, 5.6))
TAIL_BOX = ((6.4, 8.1), (-1.8, 1.8))
RED, NAVY, GOLD, WHITE = "#860008", "#0A1E48", "#E09000", "#EEF0F2"


def _c(h, a=255):
    return tuple(int(v * 255) for v in rgb(h)) + (a,)


@lru_cache(maxsize=None)
def cessna_side(side: int) -> np.ndarray:
    """The paint seen from the side (side = +1 starboard, -1 port): stripes, doors, seams."""
    c = Canvas(SIDE_BOX, 300, WHITE)
    c.blur([(0.3, 0.66), (4.0, 0.70), (7.8, 1.2)], _c("#8D99AA"), 110, 0.22, 0.12)  # belly grime
    main = [(0.36, 1.250, 0.030), (0.9, 1.285, 0.090), (1.8, 1.325, 0.165), (3.0, 1.315, 0.180), (4.4, 1.285, 0.135),
            (5.5, 1.315, 0.100), (6.4, 1.440, 0.115), (7.1, 1.750, 0.170), (7.7, 2.130, 0.230), (8.35, 2.520, 0.300)]
    c.poly(ribbon(main), _c(RED))
    c.poly(ribbon([(x, z - w / 2 - 0.045 - w * 0.12, w * 0.34) for x, z, w in main]), _c(NAVY))
    c.poly(ribbon([(x, z - w / 2 - 0.045 - w * 0.45, w * 0.08) for x, z, w in main]), _c(GOLD))
    c.poly(ribbon([(x, z + w / 2 + 0.035, w * 0.10) for x, z, w in main]), _c(NAVY))
    c.poly([(7.30, 2.55), (8.4, 2.60), (8.4, 2.85), (7.30, 2.85)], _c(NAVY))  # fin cap
    c.line([(7.25, 2.535), (8.4, 2.583)], _c(GOLD), 0.022)
    s = lambda pts, **k: c.seam(pts, 0.006, **k)
    for x in (0.66, 1.45, 1.52):
        s([(x, 0.6), (x, 1.95)], rivets=0.07)
    for x in (4.62, 5.30, 6.00, 6.65):
        s([(x, 0.8), (x, 1.76)], rivets=0.07)
    s([(0.4, 1.16), (0.66, 1.13), (1.45, 1.09)], rivets=0.09)
    s([(0.66, 1.50), (1.45, 1.56)])
    s([(3.9, 1.0), (4.62, 1.06), (6.0, 1.17), (7.5, 1.30)], rivets=0.075)
    s([(4.62, 1.58), (6.0, 1.50), (7.4, 1.43)], rivets=0.075)
    s([(1.52, 0.92), (3.9, 0.92)], rivets=0.075)
    door = [(2.00, 0.90), (2.99, 0.90), (2.99, 2.10), (2.37, 2.10), (1.97, 1.60), (2.00, 0.90)]
    s(door)
    c.line(door, (40, 48, 62, 150), 0.008)
    c.poly([(2.74, 1.49), (2.92, 1.49), (2.92, 1.525), (2.74, 1.525)], (40, 44, 52, 255))  # handle
    s([(4.02, 1.08), (4.45, 1.10), (4.45, 1.50), (4.02, 1.50), (4.02, 1.08)])  # baggage door
    s([(0.9, 1.46), (1.18, 1.47), (1.18, 1.60), (0.9, 1.59), (0.9, 1.46)])  # oil door
    for x, z in ((1.58, 1.0), (1.64, 1.0), (1.70, 1.0)):  # cooling louvres
        c.line([(x, z), (x + 0.09, z + 0.14)], (60, 66, 78, 170), 0.012)
    # rudder
    c.line([(7.42, 1.30), (7.50, 1.60), (7.98, 2.70)], (30, 38, 55, 235), 0.016)
    for q in np.linspace(0.12, 0.9, 7):
        a = np.array([7.50, 1.60]) + q * np.array([0.48, 1.10])
        c.line([tuple(a), (a[0] + 0.55, a[1] - 0.03)], (90, 100, 118, 80), 0.006)
    s([(6.45, 1.66), (7.55, 1.62)])
    s([(6.85, 1.60), (7.75, 2.66)], rivets=0.07)
    c.text("N172AL", 4.93, 1.50, 0.165, _c(NAVY), mirror=side > 0)
    c.text("172", 7.78, 1.755, 0.10, _c(NAVY), mirror=side > 0)
    c.blur([(1.25, 0.78), (2.6, 0.74), (3.6, 0.80)], _c("#4A4038"), 90, 0.07, 0.05)  # exhaust soot
    c.grain(0.035, 64, 11)
    return c.done()


@lru_cache(maxsize=None)
def cessna_wing_paint(top: bool) -> np.ndarray:
    c = Canvas(WING_BOX, 230, WHITE if top else "#E4E7EC")
    T = np.asarray(C_WING)
    at = lambda y, f: (np.interp(abs(y), T[:, 0], T[:, 1]) + f * np.interp(abs(y), T[:, 0], T[:, 2]), y)
    for side in (1, -1):
        span = lambda y0, y1: [side * y for y in np.linspace(y0, y1, 24)]
        band = lambda y0, y1, col: c.poly([at(y, -0.1) for y in span(y0, y1)] + [at(y, 1.1) for y in span(y0, y1)[::-1]], col)
        band(4.62, 4.70, _c(GOLD))
        band(4.74, 4.90, _c(NAVY))
        band(4.95, 5.6, _c(RED))
        for f in (0.10, 0.34, 0.55):
            c.seam([at(y, f) for y in span(0.55, 5.3)], 0.006, rivets=0.085)
        for y in (0.62, 1.15, 1.75, 2.38, 3.0, 3.62, 4.25, 4.95):
            c.seam([at(side * y, 0.02), at(side * y, 0.98)], 0.005, rivets=0.085)
        for y0, y1, f in ((0.62, 2.78, 0.70), (2.86, 4.98, 0.73)):  # flap, aileron
            outline = [at(side * y0, 1.05), at(side * y0, f)] + [at(y, f) for y in span(y0, y1)] + [at(side * y1, 1.05)]
            c.line(outline, (30, 36, 48, 235), 0.017)
            for q in np.linspace(0.18, 0.86, 5):  # corrugated skins
                line = [at(y, f + q * (1 - f)) for y in span(y0 + 0.03, y1 - 0.03)]
                c.line(line, (80, 92, 112, 110), 0.008)
                c.line([(a + 0.012, b) for a, b in line], (255, 255, 255, 120), 0.008)
        c.line([at(y, 0.012) for y in span(0.55, 5.35)], (150, 158, 170, 130), 0.03)  # leading edge
        if top:
            a, b = at(side * 1.45, 0.22)
            c.ellipse(a, b, 0.075, 0.075, outline=(60, 66, 78, 255), fill=_c("#B8BEC8"), width=0.016)
            c.ellipse(a, b, 0.025, 0.025, fill=(60, 66, 78, 255))
        else:
            for y in (1.3, 2.1, 3.45, 4.4):  # inspection covers
                a, b = at(side * y, 0.45)
                c.ellipse(a, b, 0.085, 0.085, outline=(90, 98, 112, 180), width=0.012)
            c.ellipse(*at(side * 2.65, 0.27), 0.15, 0.09, fill=_c("#AEB5C0", 180))
    if not top:  # registration under the left wing, read from below with the nose up
        g = Canvas(((-1.6, 1.6), (-0.3, 0.3)), 230, "#E4E7EC", ss=2)
        g.text("N172AL", 0, 0, 0.40, _c(NAVY), slant=0.0)
        im = g.im.rotate(90, expand=True)
        c.im.paste(im, tuple(int(v) for v in (c.px(2.62, -1.2)[0], c.px(2.62, -1.2)[1] - im.height / 2)))
    c.grain(0.035, 64, 13 if top else 14)
    return c.done()


@lru_cache(maxsize=None)
def cessna_tail_paint() -> np.ndarray:
    c = Canvas(TAIL_BOX, 300, WHITE)
    T = np.asarray(C_TAIL)
    at = lambda y, f: (np.interp(abs(y), T[:, 0], T[:, 1]) + f * np.interp(abs(y), T[:, 0], T[:, 2]), y)
    for side in (1, -1):
        span = lambda y0, y1: [side * y for y in np.linspace(y0, y1, 20)]
        for y0, y1, col in ((1.22, 1.29, GOLD), (1.32, 1.80, RED)):
            c.poly([at(y, -0.1) for y in span(y0, y1)] + [at(y, 1.1) for y in span(y0, y1)[::-1]], _c(col))
        c.line([at(side * 0.12, 1.05), at(side * 0.12, 0.62)] + [at(y, 0.62) for y in span(0.12, 1.62)] + [at(side * 1.62, 1.05)],
               (30, 36, 48, 235), 0.016)
        c.seam([at(y, 0.28) for y in span(0.1, 1.6)], 0.005, rivets=0.07)
        for y in (0.45, 0.85, 1.25):
            c.seam([at(side * y, 0.03), at(side * y, 0.6)], 0.005, rivets=0.07)
        for q in (0.72, 0.84):
            c.line([at(y, q) for y in span(0.16, 1.58)], (80, 92, 112, 100), 0.007)
    c.grain(0.035, 64, 15)
    return c.done()


GLASS = dict(metallic=0.55, roughness=0.07, reflectance=1.0)


def _glass_colors(V, z0, z1):
    q = np.clip((V[:, 2] - z0) / (z1 - z0), 0, 1)
    glint = np.exp(-(((V[:, 0] * 1.4 - V[:, 2] * 1.0 + np.abs(V[:, 1]) * 0.5) % 1.7 - 0.5) / 0.13) ** 2)
    col = rgb("#0C1A2A")[None] * (1 - q[:, None]) + rgb("#3E6688")[None] * q[:, None]
    return np.clip(col + 0.16 * glint[:, None], 0, 1)


def _cessna_windows(b: Builder, body: Body):
    frame = dict(color="#262B33", roughness=0.45, metallic=0.2)

    def patch(xs, t0, t1, nt=26):
        """A pane on the skin: stations xs, section angles from t0(x) to t1(x)."""
        k = np.linspace(0, 1, nt)[None]
        T = t0[:, None] + k * (t1 - t0)[:, None]
        P = body.point(xs[:, None] * np.ones_like(T), T, out=0.011)
        V, F, _ = grid(P)
        F = drop_slivers(V, F)
        ref = lambda c: np.c_[np.full(len(c), -0.15), c[:, 1] * 2, c[:, 2] - 1.45]
        b.add((V, orient(V, F, ref)), _glass_colors(V, 1.55, 2.2), **GLASS)
        outline = np.concatenate([P[:, 0], P[-1, :], P[::-1, -1], P[0, ::-1]])
        b.add(tube(outline, 0.014, 8, caps=False), **frame)
        return P

    # windscreen: over the top, down to a sill that sweeps back into the door posts
    xs = np.linspace(1.665, 2.27, 40)
    sill = PchipInterpolator([1.665, 1.72, 1.82, 1.95, 2.10, 2.27], [1.728, 1.655, 1.610, 1.665, 1.87, 2.11])(xs)
    sill = np.minimum(sill, body.zt(xs) - 0.006)
    t0 = body.angle(xs, sill)
    P = patch(xs, t0, np.pi - t0, 44)
    b.add(tube(P[:, P.shape[1] // 2] + [0, 0, 0.004], 0.011, 8), **frame)  # centre strip
    for xs, lo, hi in (
        (np.linspace(2.06, 2.90, 30), ([2.06, 2.9], [1.585, 1.59]), ([2.06, 2.37, 2.45, 2.9], [1.605, 2.025, 2.055, 2.055])),
        (np.linspace(3.06, 3.80, 28), ([3.06, 3.8], [1.59, 1.68]), ([3.06, 3.14, 3.40, 3.80], [2.02, 2.055, 2.02, 1.74])),
    ):
        zl = np.interp(xs, *lo)
        zh = np.maximum(np.interp(xs, *hi), zl + 0.004)
        r0, r1 = body.angle(xs, zl), body.angle(xs, zh)
        patch(xs, r0, r1)
        patch(xs, np.pi - r0, np.pi - r1)
    xs = np.linspace(3.90, 4.50, 28)  # the wrap-round rear window
    sill = np.minimum(np.interp(xs, [3.90, 4.0, 4.3, 4.5], [1.79, 1.725, 1.67, 1.70]), body.zt(xs) - 0.008)
    t0 = body.angle(xs, sill)
    patch(xs, t0, np.pi - t0, 36)


def _cessna_prop(b: Builder, angle: float):
    axis = np.array([0.215, 0.0, 1.25])
    xs = [0.0, 0.012, 0.045, 0.10, 0.18, 0.27, 0.345]
    rs = [0.004, 0.045, 0.090, 0.132, 0.163, 0.176, 0.176]
    xf = np.linspace(0, 0.345, 28)
    b.add(revolve_x((0, 0, 1.25), xf, PchipInterpolator(xs, rs)(xf)), RED, metallic=0.35, roughness=0.18, reflectance=0.8)
    b.add(revolve_x((0, 0, 1.25), [0.345, 0.375], [0.182, 0.182]), "#C9CED6", metallic=0.9, roughness=0.3)
    R = 0.965
    for k in range(2):
        a = angle + k * np.pi
        rad = np.array([0.0, np.cos(a), np.sin(a)])
        tan = np.array([0.0, -np.sin(a), np.cos(a)])
        rr = np.array([0.10, 0.17, 0.25, 0.38, 0.52, 0.66, 0.78, 0.84, 0.875, 0.905, 0.935, 0.955, R])
        w = np.interp(rr, [0.10, 0.2, 0.38, 0.55, 0.75, 0.88, 0.935, R], [0.055, 0.090, 0.165, 0.175, 0.145, 0.115, 0.080, 0.012])
        tw = np.radians(np.interp(rr, [0.1, 0.25, 0.5, 0.75, R], [62, 50, 33, 22, 16]))
        thick = np.interp(rr, [0.1, 0.25, 0.5, R], [0.055, 0.032, 0.018, 0.004])
        q = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        rings = []
        for r, wi, t, h in zip(rr, w, tw, thick):
            chord = tan * np.cos(t) + np.array([-1.0, 0, 0]) * np.sin(t)
            nrm = np.cross(rad, chord)
            rings.append(axis + r * rad + np.cos(q)[:, None] * chord * wi / 2 + np.sin(q)[:, None] * nrm * h / 2)
        b.add(loft(rings[0:8]), "#15171C", metallic=0.45, roughness=0.32)
        b.add(loft(rings[7:9]), "#F2F3F5", roughness=0.35)
        b.add(loft(rings[8:11]), RED, roughness=0.35)
        b.add(loft(rings[10:13]), "#F2F3F5", roughness=0.35)
        t = np.linspace(a - 0.34, a - 0.02, 20)  # a faint motion smear behind each blade
        V = np.vstack([axis + np.c_[0 * t, r * np.cos(t), r * np.sin(t)] for r in (0.24, 0.94)])
        F = np.array([f for i in range(19) for f in ([i, i + 1, i + 21], [i, i + 21, i + 20])])
        b.add((V, F), "#C8D2E4", opacity=0.07, lit=False)


def _pant(b: Builder, x, y, zw, k=1.0):
    """A wheel in its teardrop fairing; x, y the axle, zw the axle height."""
    r, wid = zw, 0.15 * k
    tyre = revolve_y((x, y, zw), [-wid / 2, -wid * 0.42, -wid * 0.22, wid * 0.22, wid * 0.42, wid / 2],
                     [r * 0.62, r * 0.88, r, r, r * 0.88, r * 0.62])
    b.add(tyre, "#121316", roughness=0.8, reflectance=0.3)
    b.add(revolve_y((x, y, zw), [-wid * 0.54, -wid * 0.5, wid * 0.5, wid * 0.54], [r * 0.2, r * 0.46, r * 0.46, r * 0.2]),
          "#B9C0CA", metallic=0.9, roughness=0.3)
    T = np.array([[-0.37, 0.065, 0.045, 0.004], [-0.33, 0.145, -0.010, 0.075], [-0.22, 0.225, -0.062, 0.115],
                  [-0.04, 0.275, -0.088, 0.132], [0.16, 0.255, -0.082, 0.122], [0.34, 0.180, -0.048, 0.088],
                  [0.50, 0.100, 0.005, 0.040], [0.58, 0.058, 0.040, 0.003]])  # dx, top dz, bottom dz, half width
    xs = np.linspace(T[0, 0], T[-1, 0], 120)
    top, bot, hw = (curve(T, c)(xs) for c in (1, 2, 3))
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    rings = []
    for dx, a, c_, w in zip(xs, top, bot, hw):
        cz, h = (a + c_) / 2, (a - c_) / 2
        rings.append(np.stack([np.full(96, x + dx * k), y + w * 1.08 * k * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** 0.8,
                               zw + k * (cz + h * np.sin(t))], -1))
    V, F = loft(rings, caps=False)
    dz = (V[:, 2] - zw) / k
    line = 0.078 - 0.05 * (V[:, 0] - x)
    col = np.tile(rgb(WHITE), (len(V), 1))
    soft = lambda d, w: np.clip(0.5 + (w - np.abs(d)) / 0.012, 0, 1)[:, None]
    col += soft(dz - line, 0.030) * (rgb(RED) - col)
    col += soft(dz - line + 0.062, 0.010) * (rgb(NAVY) - col)
    b.add((V, F), col, roughness=0.25, reflectance=0.6)


def _strip(path, chords, thicks, chord_dir=(1, 0, 0), n=20):
    """A streamlined strut: elliptical sections along a path."""
    p = np.asarray(path, float)
    cd = np.asarray(chord_dir, float)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = []
    for i, (c, h) in enumerate(zip(chords, thicks)):
        d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        nrm = np.cross(d, cd)
        nrm /= np.linalg.norm(nrm)
        rings.append(p[i] + np.cos(t)[:, None] * cd * c / 2 + np.sin(t)[:, None] * nrm * h / 2)
    return loft(rings)


@lru_cache(maxsize=None)
def _cessna_parts() -> Builder:
    """Everything but the propeller (cached)."""
    b = Builder(CESSNA_SCALE, (2.9, 0.0, 1.75))
    body = Body(C_BODY)
    gloss = dict(roughness=0.26, reflectance=0.4)
    xs = body.stations(150)
    sides = {1: cessna_side(1), -1: cessna_side(-1)}
    for side, (a0, a1) in ((1, (-np.pi / 2, np.pi / 2)), (-1, (np.pi / 2, 3 * np.pi / 2))):
        t = np.linspace(a0, a1, 64)
        P = body.point(xs[:, None] * np.ones((1, len(t))), t[None] * np.ones((len(xs), 1)))
        V, F, _ = grid(P)
        F = drop_slivers(V, F)
        F = orient(V, F, lambda c: np.c_[0 * c[:, 0], c[:, 1], c[:, 2] - (body.zt(c[:, 0]) + body.zb(c[:, 0])) / 2])
        b.paint(f"side{side}", sides[side], V, F, uv_map(V, SIDE_BOX, 0, 2), **gloss)
        # the fin's half on this side
        T = np.asarray(C_FIN)
        zs = np.unique(np.r_[np.linspace(T[0, 0], T[-1, 0], 50), T[:, 0]])
        le, te = np.interp(zs, T[:, 0], T[:, 1]), np.interp(zs, T[:, 0], T[:, 2])
        s, th, _ = airfoil(28)
        thick = np.interp(zs, [1.36, 1.62, 1.8, 2.5, 2.68, 2.725], [0.05, 0.085, 0.105, 0.065, 0.045, 0.008])
        P = np.stack([le[:, None] + (te - le)[:, None] * s, side * thick[:, None] * th / 2,
                      np.repeat(zs[:, None], len(s), 1)], -1)
        V, F, _ = grid(P)
        F = orient(V, drop_slivers(V, F), lambda c, side=side: np.tile([0.0, side, 0.0], (len(c), 1)))
        b.paint(f"side{side}", sides[side], V, F, uv_map(V, SIDE_BOX, 0, 2), **gloss)
    for side in (1, -1):
        up, lo, tip = wing(C_WING, side, 70, camber=0.02)
        b.paint("wtop", cessna_wing_paint(True), *up, uv_map(up[0], WING_BOX), **gloss)
        b.paint("wbot", cessna_wing_paint(False), *lo, uv_map(lo[0], WING_BOX), **gloss)
        b.add(tip, RED, **gloss)
        up, lo, tip = wing(C_TAIL, side, 30)
        for sur in (up, lo):
            b.paint("tail", cessna_tail_paint(), *sur, uv_map(sur[0], TAIL_BOX), **gloss)
        b.add(tip, RED, **gloss)
    # nose bowl: the cowl's front face, two cooling inlets, the chin intake, landing lamp
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    r0 = body.point(np.full(72, body.x0), t)
    ctr = np.array([body.x0, 0, 1.2475])
    rings = [ctr + (r0 - ctr) * q + [-0.045 * (1 - q**4), 0, 0] for q in (1.0, 0.96, 0.88, 0.7, 0.4, 0.02)]
    V, F, _ = grid(np.stack(rings), wrap=True)
    b.add((V, orient(V, drop_slivers(V, F), lambda c: np.tile([-1.0, 0, 0], (len(c), 1)))), WHITE, **gloss)

    def bowl_x(y, z):
        zt, zb, w, n = float(body.zt(body.x0)), float(body.zb(body.x0)), float(body.w(body.x0)), float(body.n(body.x0))
        q = (np.abs(y / w) ** n + np.abs((z - ctr[2]) / ((zt - zb) / 2)) ** n) ** (1 / n)
        return body.x0 - 0.045 * (1 - np.minimum(q, 1) ** 4)

    def opening(y, z, ry, rz):
        a = np.linspace(0, 2 * np.pi, 49)[:-1]
        rings = []
        for k in (1.0, 0.8, 0.55, 0.3, 0.02):
            Y, Z = y + k * ry * np.cos(a), z + k * rz * np.sin(a)
            rings.append(np.c_[bowl_x(Y, Z) - 0.008, Y, Z])
        V, F, _ = grid(np.stack(rings), wrap=True)
        F = orient(V, drop_slivers(V, F), lambda c: np.tile([-1.0, 0, 0], (len(c), 1)))
        b.add((V, F), "#08090B", roughness=0.95, reflectance=0.05)
        b.add(tube(np.vstack([rings[0], rings[0][:2]]), 0.011, 8, caps=False), "#9AA1AC", metallic=0.5, roughness=0.35)

    for side in (1, -1):
        opening(side * 0.215, 1.325, 0.092, 0.062)
    opening(0.0, 1.045, 0.100, 0.026)
    _cessna_windows(b, body)
    metal = dict(metallic=0.9, roughness=0.32)
    # wing struts
    for side in (1, -1):
        a, c = np.array([2.78, side * 0.50, 0.84]), np.array([2.66, side * 2.62, 2.205])
        q = np.array([0.0, 0.03, 0.09, 0.5, 0.91, 0.97, 1.0])
        path = a + q[:, None] * (c - a)
        b.add(_strip(path, [0.30, 0.22, 0.15, 0.14, 0.15, 0.22, 0.30], [0.09, 0.07, 0.048, 0.046, 0.048, 0.07, 0.09]),
              WHITE, **gloss)
        # main gear: a tapered spring leaf, its wheel and pant, a boarding step
        q = np.linspace(0, 1, 12)
        p0, p1 = np.array([2.98, side * 0.36, 0.80]), np.array([3.14, side * 1.17, 0.29])
        path = p0 + q[:, None] * (p1 - p0) + np.c_[0 * q, 0 * q, 0.07 * np.sin(np.pi * q)]
        b.add(_strip(path, 0.20 - 0.09 * q, 0.060 - 0.025 * q), WHITE, **gloss)
        _pant(b, 3.17, side * 1.27, 0.22)
        b.add(tube([[3.05, side * 0.78, 0.60], [2.93, side * 0.90, 0.58]], 0.016), "#8F97A3", **metal)
        b.add(ellipsoid((2.9, side * 0.93, 0.58), 0.09, 0.07, 0.018), "#2A2D33", roughness=0.8)
        b.add(tube([[3.15, side * 1.17, 0.24], [3.17, side * 1.27, 0.22]], 0.035), "#8F97A3", **metal)
        # wingtip lamps: red to port, green to starboard
        b.add(ellipsoid((2.50, side * 5.485, 2.347), 0.09, 0.035, 0.035), "#18E070" if side > 0 else "#FF2A20",
              metallic=0.2, roughness=0.12, reflectance=1.0)
        for y in (3.5, 4.3, 4.9):  # static wicks
            x = np.interp(y, [r[0] for r in C_WING], [r[1] + r[2] for r in C_WING])
            b.add(tube([[x - 0.02, side * y, 2.31], [x + 0.14, side * y, 2.305]], 0.005, 6), "#202226")
    # nose gear
    b.add(tube([[1.30, 0, 0.88], [1.39, 0, 0.44]], 0.050, 14), "#AAB2BD", **metal)
    b.add(tube([[1.37, 0, 0.55], [1.42, 0, 0.30]], 0.030, 12), "#E6E9ED", metallic=1.0, roughness=0.15)
    b.add(tube([[1.37, 0, 0.58], [1.55, 0, 0.45], [1.43, 0, 0.36]], 0.016), "#555C66", **metal)
    for side in (1, -1):
        b.add(tube([[1.42, side * 0.09, 0.19], [1.42, side * 0.085, 0.30], [1.40, side * 0.02, 0.42]], 0.022), "#8F97A3", **metal)
    _pant(b, 1.44, 0.0, 0.19, 0.84)
    # exhaust stack, antennas, beacon, pitot, tail tie-down
    b.add(tube([[1.22, 0.22, 0.86], [1.32, 0.23, 0.74], [1.46, 0.24, 0.64]], 0.038, 14, caps=False), "#6D625A", metallic=0.85, roughness=0.4)
    b.add(tube([[1.455, 0.24, 0.645], [1.466, 0.241, 0.637]], 0.029), "#0A0A0B", roughness=0.9)

    def blade(x, z, h, c, sweep):
        return _strip([[x, 0, z], [x + sweep, 0, z + h]], [c, c * 0.5], [0.022, 0.012])

    b.add(blade(4.75, 1.68, 0.24, 0.17, 0.12), WHITE, **gloss)
    b.add(blade(3.45, 2.28, 0.16, 0.11, 0.09), WHITE, **gloss)
    b.add(blade(3.3, 0.73, -0.16, 0.12, 0.08), "#C5CAD2", roughness=0.4)
    b.add(ellipsoid((7.86, 0, 2.74), 0.075, 0.042, 0.062), "#E3201C", metallic=0.2, roughness=0.12, reflectance=1.0)
    for side in (1, -1):  # VOR whiskers on the fin
        b.add(tube([[7.93, 0, 2.49], [8.30, side * 0.40, 2.50]], 0.008, 6), "#C5CAD2", **metal)
    b.add(tube([[2.62, -2.95, 2.15], [2.62, -2.95, 2.02], [2.36, -2.95, 2.02]], 0.013), "#9AA1AC", **metal)
    b.add(ellipsoid((2.225, -3.2, 2.275), 0.03, 0.17, 0.055), "#FFF6D8", metallic=0.5, roughness=0.08, reflectance=1.0)
    for side in (1, -1):  # control horns
        b.add(tube([[7.55, side * 0.55, 1.40], [7.62, side * 0.55, 1.30]], 0.012, 6), "#8F97A3", **metal)
    return b


def cessna(prop_angle: float = 0.5) -> m.Group:
    """A Cessna 172. Span 6.4 units (11.0 m), length 4.82 (8.28 m); nose toward -x, origin on the
    centre line under the wing (ground contact at z = -1.02). Extents: CESSNA_EXTENT.
    prop_angle (radians) turns the two-blade propeller about the x axis."""
    base = _cessna_parts()
    b = Builder(base.s, base.o)
    b.solids = {k: list(v) for k, v in base.solids.items()}
    b.maps = {k: (t, list(v)) for k, (t, v) in base.maps.items()}
    _cessna_prop(b, prop_angle)
    return b.group()


# ── the aerobatic jet (scene units; roll axis = x axis) ───────────────────────────────────
J_BODY = [  # x, top, bottom, half width, exponent
    [-2.80, -0.035, -0.060, 0.010, 2.0], [-2.68, 0.030, -0.115, 0.070, 2.0], [-2.40, 0.105, -0.180, 0.140, 2.1],
    [-1.95, 0.175, -0.245, 0.215, 2.2], [-1.40, 0.230, -0.295, 0.270, 2.3], [-0.65, 0.285, -0.335, 0.305, 2.4],
    [0.15, 0.345, -0.340, 0.315, 2.4], [0.95, 0.320, -0.305, 0.285, 2.3], [1.70, 0.260, -0.235, 0.230, 2.2],
    [2.25, 0.215, -0.185, 0.188, 2.0], [2.48, 0.195, -0.165, 0.172, 2.0]]
J_WING = [  # |y|, leading edge x, chord, z, thickness
    [0.00, -0.62, 1.78, -0.115, 0.135], [0.34, -0.40, 1.54, -0.105, 0.125], [2.38, 0.63, 0.60, 0.015, 0.048],
    [2.44, 0.67, 0.55, 0.018, 0.030]]
J_TAIL = [[0.00, 1.62, 0.82, 0.045, 0.060], [0.20, 1.73, 0.72, 0.045, 0.052], [1.05, 2.33, 0.34, 0.045, 0.022],
          [1.09, 2.38, 0.28, 0.045, 0.008]]
J_FIN = [[0.14, 0.95, 2.45], [0.28, 1.35, 2.46], [0.42, 1.58, 2.49], [1.10, 2.20, 2.70], [1.18, 2.29, 2.70],
         [1.215, 2.40, 2.64]]
J_FUSE_BOX = ((-2.8, 2.5), (-np.pi, np.pi))
J_WING_BOX = ((-0.75, 1.45), (-2.5, 2.5))
J_TAIL_BOX = ((1.5, 2.8), (-1.15, 1.15))
J_FIN_BOX = ((0.9, 2.75), (0.1, 1.25))
J_RED, J_YEL, J_NAVY, J_WHITE = "#820006", "#FFD200", "#08163C", "#EEF0F2"


def jet_belly_line(x):
    """Where red meets yellow: the angle from the top (radians) at station x."""
    return np.radians(PchipInterpolator([-2.8, -2.2, -1.2, 0.0, 1.0, 1.8, 2.5], [92, 100, 112, 108, 93, 90, 95])(x))


@lru_cache(maxsize=None)
def jet_body_paint() -> np.ndarray:
    """Unrolled fuselage: u along x, v = angle from the top (-pi .. pi, the seam on the belly)."""
    c = Canvas(((-2.8, 2.5), (-np.pi, np.pi)), 420, J_RED, ss=2)
    c.k = 420 * 2
    xs = np.linspace(-2.8, 2.5, 240)
    edge = jet_belly_line(xs)
    for s in (1, -1):
        band = lambda lo, hi, col: c.poly([(x, s * (e + lo)) for x, e in zip(xs, edge)]
                                          + [(x, s * (e + hi)) for x, e in zip(xs[::-1], edge[::-1])], _c(col))
        band(0.0, 4.0, J_YEL)
        band(-0.17, 0.02, J_WHITE)
        band(0.02, 0.09, J_NAVY)
        # a white flash sweeping from the nose up toward the fin
        f = lambda x: np.radians(np.interp(x, [-2.5, -1.2, 0.3, 1.3, 2.5], [86, 80, 62, 34, 6]))
        w = lambda x: np.radians(np.interp(x, [-2.5, -1.6, 0.0, 2.5], [0.1, 6, 11, 9]))
        xf = xs[(xs >= -2.4)]
        c.poly([(x, s * (f(x) - w(x))) for x in xf] + [(x, s * (f(x) + w(x))) for x in xf[::-1]], _c(J_WHITE))
        c.poly([(x, s * (f(x) - w(x) - 0.09)) for x in xf] + [(x, s * (f(x) - w(x) - 0.04)) for x in xf[::-1]], _c(J_NAVY))
        for x in (-2.15, -1.78, -0.1, 0.55, 1.2, 1.75, 2.15):
            c.seam([(x, 0.0), (x, s * np.pi)], 0.004, dark=(20, 10, 30, 110), light=(255, 255, 255, 60))
        for a in (45, 128, 158):
            c.seam([(-1.7, s * np.radians(a)), (2.3, s * np.radians(a))], 0.004, dark=(20, 10, 30, 100), light=(255, 255, 255, 60))
    for s in (1, -1):  # a navy spear down the belly
        spear = lambda grow, col: c.poly([(-2.1, s * np.pi), (-0.9, s * (np.pi - 0.16 - grow)), (1.2, s * (np.pi - 0.34 - grow)),
                                          (2.5, s * (np.pi - 0.40 - grow)), (2.5, s * 3.3), (-2.1, s * 3.3)], _c(col))
        spear(0.09, J_WHITE)
        spear(0.0, J_NAVY)
    # nose cone, anti-glare panel, belly gear doors and speed brake
    c.poly([(-2.8, -4), (-2.50, -4), (-2.50, 4), (-2.8, 4)], _c(J_NAVY))
    c.poly([(-2.50, -4), (-2.455, -4), (-2.455, 4), (-2.50, 4)], _c(J_WHITE))
    c.poly([(-2.42, 0.10), (-1.62, 0.36), (-1.62, -0.36), (-2.42, -0.10)], (14, 16, 22, 245))
    for x0, x1, a0, a1 in ((-2.05, -1.35, 2.82, 3.3), (0.15, 0.85, 2.55, 2.98), (-0.75, -0.25, 2.88, 3.3)):
        for s in (1, -1):
            box = [(x0, s * a0), (x1, s * a0), (x1, s * a1), (x0, s * a1), (x0, s * a0)]
            c.line(box, (30, 24, 10, 190), 0.008)
    c.grain(0.03, 64, 31)
    return c.done()


@lru_cache(maxsize=None)
def jet_wing_paint(top: bool) -> np.ndarray:
    c = Canvas(J_WING_BOX, 440, J_RED if top else J_YEL)
    T = np.asarray(J_WING)
    at = lambda y, f: (np.interp(abs(y), T[:, 0], T[:, 1]) + f * np.interp(abs(y), T[:, 0], T[:, 2]), y)
    for side in (1, -1):
        span = lambda y0=0.0, y1=2.5: [side * y for y in np.linspace(y0, y1, 40)]
        stripe = lambda f0, f1, col, y0=0.0, y1=2.5: c.poly(
            [at(y, f0(abs(y))) for y in span(y0, y1)] + [at(y, f1(abs(y))) for y in span(y0, y1)[::-1]], _c(col))
        if top:  # white sunburst: broad rays fanning out toward the tip
            for (a0, a1), (b0, b1) in (((0.04, 0.14), (0.02, 0.34)), ((0.34, 0.44), (0.50, 0.66)), ((0.60, 0.66), (0.80, 0.90))):
                k = lambda y: np.clip((y - 0.3) / 2.0, 0, 1)
                stripe(lambda y, a=a0, b=b0: a + (b - a) * k(y), lambda y, a=a1, b=b1: a + (b - a) * k(y), J_WHITE, 0.52)
            stripe(lambda y: -0.1, lambda y: 1.1, J_NAVY, 2.02, 2.5)
            stripe(lambda y: -0.1, lambda y: 1.1, J_WHITE, 1.95, 2.02)
        else:  # navy chordwise bars: unmistakable from below
            for y0, y1 in ((0.78, 1.02), (1.22, 1.46), (1.66, 1.90)):
                stripe(lambda y: -0.1, lambda y: 1.1, J_NAVY, y0, y1)
            stripe(lambda y: -0.1, lambda y: 1.1, J_RED, 2.12, 2.5)
        line = (25, 12, 30, 200)
        for y0, y1, f in ((0.42, 1.30, 0.74), (1.35, 2.22, 0.72)):
            c.line([at(side * y0, 1.05), at(side * y0, f)] + [at(y, f) for y in span(y0, y1)] + [at(side * y1, 1.05)], line, 0.010)
        for f in (0.16, 0.46):
            c.seam([at(y, f) for y in span(0.35, 2.3)], 0.003, dark=(20, 10, 30, 110), light=(255, 255, 255, 60), rivets=0.045)
        for y in (0.55, 1.0, 1.52, 2.0):
            c.seam([at(side * y, 0.02), at(side * y, 0.72)], 0.003, dark=(20, 10, 30, 100), light=(255, 255, 255, 60))
        c.line([at(y, 0.015) for y in span(0.35, 2.4)], (205, 212, 222, 255), 0.022)  # polished leading edge
    c.grain(0.03, 64, 32 if top else 33)
    return c.done()


@lru_cache(maxsize=None)
def jet_tail_paint(top: bool) -> np.ndarray:
    c = Canvas(J_TAIL_BOX, 440, J_RED if top else J_YEL)
    T = np.asarray(J_TAIL)
    at = lambda y, f: (np.interp(abs(y), T[:, 0], T[:, 1]) + f * np.interp(abs(y), T[:, 0], T[:, 2]), y)
    for side in (1, -1):
        span = lambda y0, y1: [side * y for y in np.linspace(y0, y1, 20)]
        for y0, y1, col in ((0.72, 0.80, J_WHITE if top else J_RED), (0.82, 1.15, J_NAVY)):
            c.poly([at(y, -0.1) for y in span(y0, y1)] + [at(y, 1.1) for y in span(y0, y1)[::-1]], _c(col))
        c.line([at(side * 0.18, 1.05), at(side * 0.18, 0.68)] + [at(y, 0.68) for y in span(0.18, 1.0)] + [at(side * 1.0, 1.05)],
               (25, 12, 30, 200), 0.009)
        c.line([at(y, 0.02) for y in span(0.2, 1.08)], (205, 212, 222, 255), 0.018)
    c.grain(0.03, 64, 34)
    return c.done()


@lru_cache(maxsize=None)
def jet_fin_paint(side: int) -> np.ndarray:
    c = Canvas(J_FIN_BOX, 480, J_RED)
    for x0, w, col in ((1.35, 0.30, J_WHITE), (1.72, 0.12, J_NAVY), (1.90, 0.07, J_YEL)):
        c.poly([(x0, 0.0), (x0 + w, 0.0), (x0 + w + 1.15, 1.3), (x0 + 1.15, 1.3)], _c(col))
    c.poly([(0.9, 1.04), (2.8, 1.04), (2.8, 1.3), (0.9, 1.3)], _c(J_NAVY))
    c.line([(0.9, 1.025), (2.8, 1.025)], _c(J_WHITE), 0.02)
    c.line([(2.20, 0.2), (2.52, 1.1)], (25, 12, 30, 220), 0.011)
    c.seam([(1.55, 0.27), (2.4, 0.27)], 0.004, dark=(20, 10, 30, 120))
    c.text("7", 2.12, 0.55, 0.26, _c(J_WHITE), mirror=side > 0, weight="Black")
    c.grain(0.03, 64, 35)
    return c.done()


def _jet_intake(b: Builder, body: Body, side: int):
    xs = np.linspace(-0.62, 1.35, 120)
    ry = PchipInterpolator([-0.62, -0.45, -0.1, 0.45, 0.95, 1.35], [0.120, 0.140, 0.155, 0.130, 0.065, 0.004])(xs)
    rz = PchipInterpolator([-0.62, -0.45, -0.1, 0.45, 0.95, 1.35], [0.180, 0.195, 0.195, 0.155, 0.085, 0.004])(xs)
    yc = side * PchipInterpolator([-0.62, 0.2, 1.35], [0.420, 0.340, 0.215])(xs)
    t = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    sq = lambda v: np.sign(v) * np.abs(v) ** 0.82
    rings = [np.stack([np.full(96, x), y + a * sq(np.cos(t)), 0.045 + h * sq(np.sin(t))], -1) for x, y, a, h in zip(xs, yc, ry, rz)]
    rings = [r + np.c_[0.12 * np.clip(1 - (x + 0.62) / 0.35, 0, 1) * np.clip(-(r[:, 1] - y) * side / a, 0, 1), np.zeros((96, 2))]
             for r, x, y, a in zip(rings, xs, yc, ry)]  # the lip raked back at the fuselage side
    V, F = loft(rings, caps=False)
    col = np.tile(rgb(J_RED), (len(V), 1))
    soft = lambda q: np.clip(0.5 + q / 0.006, 0, 1)[:, None]
    xv = np.clip(V[:, 0], body.x0, body.x1)
    belt = body.point(xv, np.pi / 2 - jet_belly_line(xv))[:, 2]  # the fuselage's colour line
    col += soft(belt + 0.062 - V[:, 2]) * (rgb(J_WHITE) - col)
    col += soft(belt + 0.012 - V[:, 2]) * (rgb(J_NAVY) - col)
    col += soft(belt - 0.015 - V[:, 2]) * (rgb(J_YEL) - col)
    b.add((V, F), col, roughness=0.22, reflectance=0.38)
    lip = rings[0]
    b.add(tube(np.vstack([lip, lip[:2]]), 0.013, 12, caps=False), "#DCE2EA", metallic=1.0, roughness=0.18)
    c0 = lip.mean(0)
    inner = [c0 + (lip - c0) * q + [d, 0, 0] for q, d in ((0.97, 0.004), (0.86, 0.07), (0.70, 0.16), (0.05, 0.20))]
    # the duct is seen from inside: wind it toward the mouth
    V, F, _ = grid(np.stack(inner), wrap=True)
    F = drop_slivers(V, F)
    F = orient(V, F, lambda c: np.c_[-np.ones(len(c)) * 0.3, (c0[1] - c[:, 1]) * 3, (c0[2] - c[:, 2]) * 3])
    shade = np.clip(1 - (V[:, 0] - c0[0]) / 0.18, 0, 1)[:, None]
    b.add((V, F), rgb("#06070A") + shade**2 * rgb("#2A2F3A"), roughness=0.8, reflectance=0.15)


def _jet_canopy(b: Builder, body: Body):
    xs = np.linspace(-1.80, 0.02, 70)
    h = PchipInterpolator([-1.80, -1.60, -1.30, -0.95, -0.55, -0.20, 0.02], [0.004, 0.105, 0.235, 0.300, 0.260, 0.130, 0.004])(xs)
    w = PchipInterpolator([-1.80, -1.60, -1.30, -0.95, -0.55, -0.20, 0.02], [0.012, 0.105, 0.180, 0.205, 0.185, 0.115, 0.012])(xs)
    tb = np.arccos(np.clip((w / body.w(xs)) ** (body.n(xs) / 2), 0, 1))
    sill = body.point(xs, tb)[:, 2]
    t = np.linspace(0, np.pi, 36)
    P = np.stack([xs[:, None] * np.ones((1, 36)), w[:, None] * np.cos(t), sill[:, None] + h[:, None] * np.sin(t) ** 0.88], -1)
    V, F, _ = grid(P)
    F = orient(V, drop_slivers(V, F), lambda c: np.c_[0 * c[:, 0], c[:, 1], c[:, 2] - 0.15])
    q = np.clip((V[:, 2] - 0.2) / 0.4, 0, 1)[:, None]
    glint = np.exp(-(((V[:, 0] + 1.12) + 0.9 * (np.abs(V[:, 1]))) / 0.06) ** 2)[:, None]
    col = np.clip(rgb("#1B3D5E") * (1 - q) + rgb("#8FC4E8") * q + 0.45 * glint, 0, 1)
    b.add((V, F), col, metallic=0.35, roughness=0.04, reflectance=1.0, opacity=0.46)
    frame = dict(color="#D9DEE6", metallic=0.6, roughness=0.28)
    for col_i in (0, -1):
        b.add(tube(P[:, col_i], 0.017, 10), **frame)
    for xb, r in ((-1.34, 0.014), (-0.30, 0.014)):
        i = int(np.argmin(np.abs(xs - xb)))
        b.add(tube(P[i], r, 10), color="#20242C", roughness=0.4, metallic=0.3)
    # cockpit: tub, coaming, seat, pilot
    inner = np.stack([xs, w * 0.92], -1)[3:-3]
    z = np.interp(inner[:, 0], xs, np.maximum(sill + 0.02, body.zt(xs) + 0.006))
    k = np.linspace(-1, 1, 12)
    Q = np.stack([inner[:, :1] * np.ones((1, 12)), inner[:, 1:] * k, z[:, None] - 0.028 * np.abs(k[None]) ** 2], -1)
    V, F, _ = grid(Q)
    b.add((V, orient(V, F, lambda c: np.tile([0.0, 0, 1], (len(c), 1)))), "#12151B", roughness=0.8)
    zf = float(body.zt(-0.95))
    b.add(ellipsoid((-1.40, 0, float(body.zt(-1.4)) + 0.035), 0.16, 0.125, 0.045), "#0B0D11", roughness=0.7)
    b.add(_strip([[-0.60, 0, zf - 0.03], [-0.53, 0, zf + 0.20]], [0.07, 0.055], [0.20, 0.13]), "#101319", roughness=0.8)
    b.add(ellipsoid((-0.545, 0, zf + 0.215), 0.045, 0.062, 0.035), "#7A1010", roughness=0.6)
    b.add(ellipsoid((-0.82, 0, zf + 0.045), 0.10, 0.13, 0.075), "#3E5230", roughness=0.8)
    b.add(ellipsoid((-0.85, 0, zf + 0.165), 0.092, 0.080, 0.085), J_WHITE, roughness=0.2, reflectance=0.7)
    b.add(ellipsoid((-0.912, 0, zf + 0.160), 0.048, 0.067, 0.044), "#E39A1C", metallic=0.9, roughness=0.12)
    b.add(ellipsoid((-0.915, 0, zf + 0.105), 0.035, 0.035, 0.035), "#16181D", roughness=0.6)
    for s in (1, -1):
        b.add(tube([[-0.80, s * 0.065, zf + 0.09], [-0.90, s * 0.04, zf + 0.0]], 0.012), "#30382A", roughness=0.8)


@lru_cache(maxsize=None)
def _jet_parts() -> Builder:
    b = Builder()
    body = Body(J_BODY)
    gloss = dict(roughness=0.22, reflectance=0.38)
    xs = body.stations(130)
    t = np.linspace(np.pi / 2 - np.pi, np.pi / 2 + np.pi, 129)  # from the belly, over the top, to the belly
    X_ = xs[:, None] * np.ones((1, len(t)))
    P = body.point(X_, t[None] * np.ones((len(xs), 1)))
    # unrolled coordinates: angle from the top, positive toward +y
    phi = np.pi / 2 - t
    uv = np.stack([(X_ - J_FUSE_BOX[0][0]) / 5.3, np.broadcast_to((np.pi - phi) / (2 * np.pi), X_.shape)], -1)
    V, F, UV = grid(P, uv)
    F = orient(V, drop_slivers(V, F), lambda c: np.c_[0 * c[:, 0], c[:, 1], c[:, 2]])
    b.paint("jbody", jet_body_paint(), V, F, UV, **gloss)
    for side in (1, -1):
        up, lo, tip = wing(J_WING, side, 50, camber=0.006)
        b.paint("jwtop", jet_wing_paint(True), *up, uv_map(up[0], J_WING_BOX), **gloss)
        b.paint("jwbot", jet_wing_paint(False), *lo, uv_map(lo[0], J_WING_BOX), **gloss)
        b.add(tip, J_NAVY, **gloss)
        up, lo, tip = wing(J_TAIL, side, 28)
        b.paint("jttop", jet_tail_paint(True), *up, uv_map(up[0], J_TAIL_BOX), **gloss)
        b.paint("jtbot", jet_tail_paint(False), *lo, uv_map(lo[0], J_TAIL_BOX), **gloss)
        b.add(tip, J_NAVY, **gloss)
        T = np.asarray(J_FIN)
        zs = np.unique(np.r_[np.linspace(T[0, 0], T[-1, 0], 40), T[:, 0]])
        le, te = np.interp(zs, T[:, 0], T[:, 1]), np.interp(zs, T[:, 0], T[:, 2])
        s, th, _ = airfoil(28)
        thick = np.interp(zs, [0.14, 0.42, 1.1, 1.215], [0.075, 0.072, 0.032, 0.006])
        Pf = np.stack([le[:, None] + (te - le)[:, None] * s, side * thick[:, None] * th / 2, np.repeat(zs[:, None], len(s), 1)], -1)
        V, F, _ = grid(Pf)
        F = orient(V, drop_slivers(V, F), lambda c, side=side: np.tile([0.0, side, 0.0], (len(c), 1)))
        b.paint(f"jfin{side}", jet_fin_paint(side), V, F, uv_map(V, J_FIN_BOX, 0, 2), **gloss)
        _jet_intake(b, body, side)
        # tip tank: a slim pod with fins of colour
        xs_t = np.linspace(0.27, 1.62, 40)
        r = PchipInterpolator([0.27, 0.36, 0.55, 0.9, 1.25, 1.50, 1.62], [0.003, 0.048, 0.080, 0.086, 0.062, 0.025, 0.003])(xs_t)
        V, F = revolve_x((0, side * 2.445, 0.016), xs_t, r, 36, caps=False)
        soft = lambda q: np.clip(0.5 + q / 0.008, 0, 1)[:, None]
        col = np.tile(rgb(J_WHITE), (len(V), 1))
        col += soft(0.52 - V[:, 0]) * (rgb(J_RED) - col)
        col += soft(V[:, 0] - 1.28) * (rgb(J_NAVY) - col)
        col += soft(-0.02 - (V[:, 2] - 0.016)) * (rgb(J_YEL) - col)
        b.add((V, F), col, **gloss)
        b.add(ellipsoid((0.46, side * 2.505, 0.02), 0.07, 0.025, 0.025), "#18E070" if side > 0 else "#FF2A20",
              metallic=0.2, roughness=0.1, reflectance=1.0)
        # ventral strake
        b.add(_strip([[1.80, side * 0.12, -0.18], [2.05, side * 0.22, -0.36]], [0.55, 0.25], [0.022, 0.010]), J_NAVY, **gloss)
        for y in (1.5, 1.9, 2.2):
            x = np.interp(y, [r_[0] for r_ in J_WING], [r_[1] + r_[2] for r_ in J_WING])
            zz = np.interp(y, [r_[0] for r_ in J_WING], [r_[3] for r_ in J_WING])
            b.add(tube([[x - 0.01, side * y, zz], [x + 0.08, side * y, zz]], 0.003, 6), "#202226")
    _jet_canopy(b, body)
    # jet pipe: a polished band, heat-tinted petals, a dark throat
    z0 = 0.015
    t = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    ring = lambda x, r: np.c_[np.full(48, x), r * np.cos(t), z0 + r * np.sin(t)]
    b.add(loft([ring(2.44, 0.185), ring(2.50, 0.178)], caps=False), "#D5DAE2", metallic=1.0, roughness=0.2)
    V, F = loft([ring(2.49, 0.170), ring(2.58, 0.162), ring(2.68, 0.138)], caps=False)
    q = np.clip((V[:, 0] - 2.49) / 0.19, 0, 1)[:, None]
    heat = np.where(q < 0.5, rgb("#8C8478") + 2 * q * (rgb("#6A5A86") - rgb("#8C8478")),
                    rgb("#6A5A86") + (2 * q - 1) * (rgb("#4A3C34") - rgb("#6A5A86")))
    b.add((V, F), heat, metallic=0.9, roughness=0.35)
    for a in t[::3]:
        b.add(tube([[2.50, 0.172 * np.cos(a), z0 + 0.172 * np.sin(a)], [2.68, 0.141 * np.cos(a), z0 + 0.141 * np.sin(a)]], 0.005, 6),
              "#2A241F", metallic=0.8, roughness=0.5)
    V, F = loft([ring(2.68, 0.134), ring(2.60, 0.115), ring(2.50, 0.07), ring(2.49, 0.004)], caps=False)
    F = orient(V, F, lambda c: np.c_[np.ones(len(c)) * 0.4, -c[:, 1] * 3, (z0 - c[:, 2]) * 3])
    b.add((V, F), "#0A0807", roughness=0.85, reflectance=0.1)
    # nose probe, antennas, fin-tip lamp
    b.add(tube([[-2.78, 0, -0.048], [-3.17, 0, -0.048]], [0.012, 0.005]), "#C5CCD6", metallic=1.0, roughness=0.2)
    b.add(_strip([[0.55, 0, 0.32], [0.70, 0, 0.47]], [0.14, 0.07], [0.018, 0.008]), J_WHITE, **gloss)
    b.add(_strip([[-0.2, 0, -0.33], [-0.08, 0, -0.46]], [0.13, 0.06], [0.018, 0.008]), J_NAVY, **gloss)
    b.add(ellipsoid((2.66, 0, 1.17), 0.06, 0.018, 0.022), "#FFFFFF", metallic=0.3, roughness=0.1)
    return b


def jet(prop=None) -> m.Group:
    """A single-seat aerobatic jet: bubble canopy, swept tapered wings with tip tanks, side intakes,
    red above and yellow with navy bars below. Span 5.06 units, length 5.9 (with the nose probe);
    nose toward -x; the x axis is its roll axis. Extents: JET_EXTENT. `prop` is unused."""
    return _jet_parts().group()


# ── the paper dart ────────────────────────────────────────────────────────────────────────
P_NOSE, P_TAIL, P_HALF, P_DEPTH, P_GAP = -2.30, 2.30, 1.45, 0.74, 0.048
P_BOX = ((-2.35, 2.35), (-1.5, 1.5))
P_KEEL_BOX = ((-2.35, 2.35), (-0.8, 0.05))
P_PAPER = "#EAF3FF"


def _edge_y(x):
    return P_HALF * (x - P_NOSE) / (P_TAIL - P_NOSE)


def _gap_y(x):
    return P_GAP * np.clip((x - P_NOSE) / 1.2, 0, 1) + 0.001


# each flap: where its free edge meets the leading edge, and where it meets the centre fold
P_FLAPS = ((0.72, 2.08), (-0.92, 0.55))


def _fibres(c: Canvas, seed: int, count: int, grain=1.0):
    """Paper: soft cloudiness, grain and thousands of short fibres."""
    rng = np.random.default_rng([1903, seed])
    (a0, a1), (b0, b1) = (c.a0, c.a1), (c.b0, c.b1)

    def fn(d):
        x, y = rng.uniform(a0, a1, count), rng.uniform(b0, b1, count)
        ang, ln = rng.uniform(0, np.pi, count), rng.uniform(0.008, 0.034, count)
        tone = rng.random(count)
        for i in range(count):
            col = (255, 255, 252, 125) if tone[i] < 0.55 else ((105, 104, 106, 95) if tone[i] < 0.985 else (80, 96, 130, 120))
            col = col[:3] + (int(col[3] * grain),)
            mx = (x[i] + ln[i] * 0.5 * np.cos(ang[i]) + rng.normal(0, 0.004), y[i] + ln[i] * 0.5 * np.sin(ang[i]) + rng.normal(0, 0.004))
            end = (x[i] + ln[i] * np.cos(ang[i]), y[i] + ln[i] * np.sin(ang[i]))
            d.line([c.px(x[i], y[i]), c.px(*mx), c.px(*end)], fill=col, width=2)

    c.draw(fn)
    c.grain(0.075 * grain, 96, seed + 1)
    c.grain(0.085 * grain, 6, seed + 2)


def _crease(c: Canvas, pts, strength=1.0, w=0.007):
    c.blur([(a, b + 2.2 * w) for a, b in pts], (135, 136, 144, 255), 125 * strength, w * 5, w * 2.4)
    c.blur([(a, b - 1.6 * w) for a, b in pts], (255, 255, 250, 255), 190 * strength, w * 3, w * 1.2)
    c.line(pts, (112, 114, 124, int(190 * strength)), w)


@lru_cache(maxsize=None)
def paper_wing_paint() -> np.ndarray:
    c = Canvas(P_BOX, 440, P_PAPER)
    _fibres(c, 41, 26000)
    for s in (1, -1):
        for k, (xe, xc) in enumerate(P_FLAPS):  # each folded layer sits a shade lighter
            c.poly([(P_NOSE, 0.0), (xc, s * _gap_y(xc)), (xe, s * _edge_y(xe))], (255, 255, 255, 34))
        for k, (xe, xc) in enumerate(P_FLAPS):  # the shadow each free flap edge casts, and the edge
            pts = [(xe, s * _edge_y(xe)), (xc, s * _gap_y(xc))]
            c.blur([(a + 0.05, b) for a, b in pts], (100, 100, 108, 255), 180, 0.085, 0.024)
            c.line([(a - 0.007, b) for a, b in pts], (255, 255, 252, 235), 0.011)
            c.line([(a + 0.006, b) for a, b in pts], (120, 110, 92, 170), 0.006)
        _crease(c, [(P_NOSE, s * 0.004), (P_TAIL, s * (P_GAP + 0.012))], 1.0, 0.008)
        _crease(c, [(P_NOSE + 0.05, s * 0.012), (P_TAIL, s * 0.60)], 0.55, 0.005)
        c.line([(P_NOSE, 0.0), (P_TAIL, s * P_HALF)], (140, 130, 112, 150), 0.016)  # the folded leading edge
        c.line([(P_NOSE + 0.1, s * 0.012), (P_TAIL, s * (P_HALF - 0.055))], (255, 255, 252, 90), 0.018)
        c.line([(P_TAIL - 0.006, s * 0.02), (P_TAIL - 0.006, s * P_HALF)], (150, 142, 126, 200), 0.012)
        c.blur([(P_NOSE, s * 0.02), (P_TAIL, s * 0.10)], (150, 150, 156, 255), 95, 0.12, 0.07)  # dip to the fold
        if s < 0:  # the two wings never catch the light quite alike
            c.poly([(P_NOSE, 0), (P_TAIL, 0), (P_TAIL, -P_HALF)], (120, 135, 165, 28))
    return c.done()


@lru_cache(maxsize=None)
def paper_keel_paint() -> np.ndarray:
    c = Canvas(P_KEEL_BOX, 440, "#FFF8EE")
    _fibres(c, 47, 5000, 0.4)
    c.blur([(P_NOSE, 0.0), (P_TAIL, -0.03)], (120, 108, 90, 255), 150, 0.16, 0.06)  # shade under the wing
    c.line([(P_NOSE, -0.028), (P_TAIL, -P_DEPTH + 0.018)], (255, 255, 250, 150), 0.022)  # the centre fold
    _crease(c, [(P_NOSE, -0.01), (2.3, -0.27)], 0.55, 0.005)
    c.blur([(-0.42, -0.085), (0.35, -0.40)], (108, 98, 80, 255), 110, 0.07, 0.025)  # an inner flap showing
    c.line([(-0.44, -0.085), (0.33, -0.40)], (255, 255, 250, 200), 0.010)
    c.line([(-0.42, -0.085), (0.35, -0.40)], (126, 114, 96, 170), 0.006)
    return c.done()


def _slab(top, thick):
    """A sheet of paper: a planar polygon (n, 3), its underside `thick` below, and its cut edges."""
    n = len(top)
    top = np.asarray(top, float)
    bot = top - [0, 0, thick]
    a = 1 if n == 4 else 0  # fan from the one reflex corner (where the centre fold bends)
    fan = np.array([[a, (a + i) % n, (a + i + 1) % n] for i in range(1, n - 1)])
    up = (top.copy(), orient(top, fan, lambda c: np.tile([0.0, 0, 1], (len(c), 1))))
    dn = (bot.copy(), orient(bot, fan, lambda c: np.tile([0.0, 0, -1], (len(c), 1))))
    edges = []
    ctr = top.mean(0)
    for i in range(n):
        j = (i + 1) % n
        V = np.array([top[i], top[j], bot[j], bot[i]])
        F = np.array([[0, 1, 2], [0, 2, 3]])
        edges.append((V, orient(V, F, lambda c: c - ctr)))
    return up, dn, join(edges)


@lru_cache(maxsize=None)
def _paper_parts() -> Builder:
    b = Builder()
    mat = dict(roughness=0.92, reflectance=0.22)
    wp, kp = paper_wing_paint(), paper_keel_paint()
    for s in (1, -1):
        gap = lambda x: s * float(_gap_y(x))
        base = [[P_NOSE, s * 0.001, 0.0], [P_NOSE + 1.2, gap(P_NOSE + 1.2), 0.0], [P_TAIL, gap(P_TAIL), 0.0],
                [P_TAIL, s * P_HALF, 0.0]]
        layers = [(base, 0.010)]
        for k, (xe, xc) in enumerate(P_FLAPS):
            z = 0.016 * (k + 1)
            poly = [[P_NOSE, s * 0.001, z * 0.1]]
            if xc > P_NOSE + 1.2:
                poly += [[P_NOSE + 1.2, gap(P_NOSE + 1.2), z * 0.7]]
            poly += [[xc, gap(xc), z], [xe, s * float(_edge_y(xe)), z]]
            P = np.array(poly)
            layers.append((P, 0.007))
        for poly, th in layers:
            up, dn, edge = _slab(poly, th)
            for sur in (up, dn):
                b.paint("pwing", wp, *sur, uv_map(sur[0], P_BOX), **mat)
            b.add(edge, "#C3C4C6", **mat)
        # one layer of the keel: from the wing's inner fold down to the centre fold
        xs = np.linspace(P_NOSE, P_TAIL, 40)
        k = np.linspace(0, 1, 9)
        top = np.stack([xs, s * _gap_y(xs), np.full(40, -0.002)], -1)
        depth = 0.012 + (P_DEPTH - 0.012) * (xs - P_NOSE) / (P_TAIL - P_NOSE)
        bot = np.stack([xs, np.full(40, s * 0.0015), -depth], -1)
        P = top[:, None, :] + k[None, :, None] * (bot - top)[:, None, :]
        # the sheet is a hair thick: an outer and an inner face
        for off, face in ((0.0045, 1), (-0.0005, -1)):
            Q = P + [0, s * off, 0]
            V, F, _ = grid(Q)
            F = orient(V, drop_slivers(V, F), lambda c, f=face, s=s: np.tile([0.0, s * f, 0.0], (len(c), 1)))
            b.paint("pkeel", kp, V, F, uv_map(V, P_KEEL_BOX, 0, 2), **mat)
        b.add(tube(P[-1] + [0, s * 0.002, 0], 0.0035, 6), "#CFD1D4", **mat)
        # the rounded shoulder of the wing fold (it also hides the shadow map's light leak)
        run = np.clip((xs - P_NOSE) / 0.35, 0, 1)[:, None] ** 0.6
        k = np.linspace(0, 1, 6)[None]
        y = s * (_gap_y(xs)[:, None] + 0.0052 + run * 0.115 * k)
        z = -0.0105 - run * 0.052 * (1 - k) ** 1.6
        S = np.stack([np.broadcast_to(xs[:, None], y.shape), y, z], -1)
        V, F, _ = grid(S)
        F = orient(V, drop_slivers(V, F), lambda c, s=s: np.tile([0.0, s * 0.3, -1.0], (len(c), 1)))
        b.paint("pkeel", kp, V, F, uv_map(V, P_KEEL_BOX, 0, 2), **mat)
    b.add(tube([[P_NOSE, 0, -0.008], [P_TAIL, 0, -P_DEPTH]], 0.006, 8), "#DCDFE3", **mat)  # the fold's rounded edge
    return b


def paper_plane() -> m.Group:
    """A folded paper dart: 4.6 units long, 2.9 across, keel 0.74 deep; nose toward -x, wings flat
    in z = 0, origin on the centre line at mid length. Extents: PAPER_EXTENT."""
    return _paper_parts().group()
