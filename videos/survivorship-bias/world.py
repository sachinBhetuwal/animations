"""Our own models and environments, all generated here (no downloads): a twin-engine bomber,
bullet holes, a rendered cloud sea (sky/), a concrete apron, the 400-plane fleet.

Units are scene units, z up, the nose points to +y. Wingspan 6.4."""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "sky"))
import clouds as C  # noqa: E402
sys.path[:0] = [str(HERE), str(HERE.parents[1])]

import manimgx as m
import manimgx_fonts

from look import LOOK

X = LOOK.extra
PAINT, LIGHT = X["paint"], X["light"]
FONTS = Path(manimgx_fonts.__file__).parent
SEED = 1943


def rgb(c) -> np.ndarray:
    return np.array(m.ManimColor(c).to_rgb(), float)


def noise(h: int, w: int, cell: int, seed: int) -> np.ndarray:
    """Smooth value noise in 0..1 (bicubic upsampled random grid)."""
    r = np.random.default_rng([SEED, seed]).random((h // cell + 3, w // cell + 3))
    im = Image.fromarray((r * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, float)[:h, :w] / 255


def fbm(h, w, cell, seed, octaves=5):
    out, amp, tot = 0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * noise(h, w, max(cell >> k, 1), seed + k)
        tot += amp
        amp *= 0.55
    return out / tot


def frozen(a: np.ndarray) -> np.ndarray:
    a = np.ascontiguousarray(a)
    a.setflags(write=False)
    return a


# ── mesh helpers ──────────────────────────────────────────────────────────────────────────
def loft(rings: list[np.ndarray], closed: bool = True, caps: bool = True):
    """Join equal-length point rings into a surface. Returns (V, F) wound outward."""
    n = len(rings[0])
    V = np.concatenate(rings)
    F = []
    for i in range(len(rings) - 1):
        for k in range(n if closed else n - 1):
            a, b = i * n + k, i * n + (k + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
    if caps:
        for i, flip in ((0, True), (len(rings) - 1, False)):
            c = len(V)
            V = np.vstack([V, rings[i].mean(0)])
            for k in range(n if closed else n - 1):
                a, b = i * n + k, i * n + (k + 1) % n
                F.append([c, b, a] if not flip else [c, a, b])
    F = np.array(F, np.int64)
    vol = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if vol < 0:
        F = F[:, ::-1]
    return V, F


def join(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def solid(parts, color, metallic=0.0, roughness=0.6, reflectance=0.4, opacity=1.0, lit=True):
    V, F = join(parts) if isinstance(parts, list) else parts
    mob = m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[rgb(color), opacity], (len(V), 1)))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def unlit(parts, color, opacity=1.0, lift=1.0):
    V, F = join(parts) if isinstance(parts, list) else parts
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[np.clip(rgb(color) * lift, 0, 1), opacity], (len(V), 1)))


def textured(V, F, uvs, tex, roughness=0.6, reflectance=0.4, metallic=0.0, lit=True):
    mob = m.MeshMobject(V, F, uvs=uvs, texture=frozen(tex))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def quad(w, h, tex, center=(0, 0, 0), roughness=0.8, lit=True, nx=2, ny=2):
    """A textured rectangle in the xy plane."""
    xs, ys = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny)
    X_, Y_ = np.meshgrid(xs, ys, indexing="xy")
    V = np.stack([X_, Y_, np.zeros_like(X_)], -1).reshape(-1, 3) + np.asarray(center, float)
    uv = np.stack([X_ / w + 0.5, 0.5 - Y_ / h], -1).reshape(-1, 2)
    F = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F += [[a, a + 1, a + nx + 1], [a, a + nx + 1, a + nx]]
    return textured(V, np.array(F), uv, tex, roughness=roughness, lit=lit)


def _tube_mesh(points, radius, sides=8):
    p = np.asarray(points, float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tan, a)
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = [p[i] + radius * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(p))]
    return loft(rings, caps=False)


def tube(points, color, radius=0.02, sides=8, opacity=1.0, lift=1.0):
    return unlit(_tube_mesh(points, radius, sides), color, opacity, lift)


# ── the bomber ────────────────────────────────────────────────────────────────────────────
# fuselage stations: y, half width, half height, centre z
FUSE = np.array([
    [-2.66, 0.02, 0.03, 0.13], [-2.52, 0.08, 0.10, 0.12], [-2.05, 0.13, 0.17, 0.10], [-1.35, 0.22, 0.28, 0.05],
    [-0.6, 0.31, 0.38, 0.0], [0.2, 0.34, 0.43, -0.01], [1.0, 0.34, 0.43, 0.0], [1.5, 0.31, 0.37, -0.02],
    [1.95, 0.27, 0.29, -0.05], [2.3, 0.22, 0.23, -0.06], [2.52, 0.13, 0.13, -0.065], [2.6, 0.015, 0.015, -0.065]])
# wing stations: x, leading-edge y, chord, z, thickness (gull dihedral, rounded tip)
WING = np.array([
    [0.0, 0.80, 1.42, 0.02, 0.19], [0.55, 0.78, 1.32, 0.07, 0.17], [1.15, 0.72, 1.12, 0.13, 0.14],
    [1.9, 0.56, 0.86, 0.15, 0.095], [2.6, 0.40, 0.62, 0.18, 0.062], [2.93, 0.31, 0.49, 0.195, 0.045],
    [3.08, 0.22, 0.36, 0.20, 0.03], [3.17, 0.11, 0.20, 0.205, 0.016], [3.2, 0.01, 0.05, 0.205, 0.004]])
ENG_X, ENG_Z = 1.15, -0.04
# nacelle stations: y, radius, z  (short: it ends just behind the wing's trailing edge)
NAC = np.array([
    [-0.60, 0.012, 0.06], [-0.52, 0.055, 0.055], [-0.35, 0.12, 0.04], [-0.1, 0.19, 0.01], [0.25, 0.245, -0.02],
    [0.6, 0.275, ENG_Z], [0.84, 0.285, ENG_Z], [0.86, 0.265, ENG_Z]])
COWL = [(0.80, 0.30), (0.84, 0.335), (0.98, 0.352), (1.16, 0.350), (1.26, 0.332), (1.30, 0.30), (1.305, 0.268),
        (1.24, 0.258)]  # the engine cowling ring: y, radius
TAIL_Y, TAIL_X, TAIL_Z = -2.08, 1.12, 0.17
TEX_X, TEX_Y0, TEX_Y1 = 3.4, -2.85, 2.7  # the planar paint map covers this box
TW, TH = 2176, 1664


def uv_top(V):
    return np.stack([(V[:, 0] + TEX_X) / (2 * TEX_X), (TEX_Y1 - V[:, 1]) / (TEX_Y1 - TEX_Y0)], -1)


def _dense(table, key, n):
    k = np.linspace(table[0, key], table[-1, key], n)
    k = np.unique(np.r_[k, table[:, key]])
    return np.stack([np.interp(k, table[:, key], table[:, c]) for c in range(table.shape[1])], -1)


def fuselage_mesh(n=40):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = [np.stack([rx * np.cos(t), np.full(n, y), zc + rz * np.sin(t)], -1)
             for y, rx, rz, zc in _dense(FUSE, 0, 48)]
    return loft(rings)


def _airfoil(n=18):
    s = (1 - np.cos(np.linspace(0, np.pi, n))) / 2  # 0 leading edge .. 1 trailing edge
    th = 5 * (0.2969 * np.sqrt(s) - 0.126 * s - 0.3516 * s**2 + 0.2843 * s**3 - 0.1015 * s**4)
    return s, th


def wing_mesh(side=1):
    s, th = _airfoil()
    rings = []
    for x, le, c, z, t in _dense(WING, 0, 24):
        up = np.stack([np.full(len(s), side * x), le - c * s[::-1], z + t * th[::-1] * 0.62], -1)
        lo = np.stack([np.full(len(s) - 1, side * x), le - c * s[1:], z - t * th[1:] * 0.38], -1)
        rings.append(np.vstack([up, lo]))
    return loft(rings, closed=False, caps=False)


def tailplane_mesh():
    s, th = _airfoil(12)
    rings = []
    for x in np.linspace(-TAIL_X - 0.04, TAIL_X + 0.04, 15):
        c = 0.66 - 0.2 * abs(x) / TAIL_X
        le = TAIL_Y + c * 0.5
        up = np.stack([np.full(len(s), x), le - c * s[::-1], TAIL_Z + 0.07 * th[::-1] * 0.55], -1)
        lo = np.stack([np.full(len(s) - 1, x), le - c * s[1:], TAIL_Z - 0.07 * th[1:] * 0.45], -1)
        rings.append(np.vstack([up, lo]))
    return loft(rings, closed=False, caps=False)


FIN = np.array([  # z above the tailplane, leading-edge y offset, trailing-edge y offset
    [-0.36, 0.02, -0.20], [-0.33, 0.14, -0.34], [-0.22, 0.24, -0.43], [0.0, 0.30, -0.46], [0.28, 0.24, -0.47],
    [0.50, 0.14, -0.46], [0.64, 0.02, -0.40], [0.70, -0.12, -0.30], [0.715, -0.18, -0.22]])


def fin_mesh(side):
    s, th = _airfoil(14)
    rings = []
    for z, le, te in FIN:
        le, te, z = TAIL_Y + le, TAIL_Y + te, TAIL_Z + z
        c, x0 = le - te, side * (TAIL_X + 0.03)
        a = np.stack([x0 + 0.085 * c * th[::-1] * 0.5, le - c * s[::-1], np.full(len(s), z)], -1)
        b = np.stack([x0 - 0.085 * c * th[1:] * 0.5, le - c * s[1:], np.full(len(s) - 1, z)], -1)
        rings.append(np.vstack([a, b]))
    return loft(rings, closed=False, caps=False)


def revolve(x, z, profile, n=32, caps=True):
    """Solid of revolution about an axis parallel to y through (x, z); profile rows (y, r)."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return loft([np.stack([x + r * np.cos(t), np.full(n, y), z + r * np.sin(t)], -1) for y, r in profile], caps=caps)


def nacelle_mesh(side, n=36):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = [np.stack([side * ENG_X + r * np.cos(t), np.full(n, y), z + r * np.sin(t)], -1)
             for y, r, z in _dense(NAC, 0, 30)]
    return loft(rings, caps=True)


def dome(center, rx, ry, rz, n=28, k=9):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = [np.stack([rx * np.cos(a) * np.cos(t), ry * np.cos(a) * np.sin(t), np.full(n, rz * np.sin(a))], -1)
             + np.asarray(center) for a in np.linspace(-0.25, np.pi / 2 - 0.04, k)]
    return loft(rings)


@lru_cache(maxsize=None)
def paint(kind: str = "olive") -> np.ndarray:
    """The airframe's paint, seen from above: mottled olive, panel lines, rivets, soot, wear."""
    u = lambda x: (x + TEX_X) / (2 * TEX_X) * TW
    v = lambda y: (TEX_Y1 - y) / (TEX_Y1 - TEX_Y0) * TH
    base = rgb(PAINT[kind])
    mott = fbm(TH, TW, 256, 3) - 0.5
    fine = fbm(TH, TW, 24, 9) - 0.5
    a = np.clip(base[None, None] * (1 + 0.42 * mott + 0.22 * fine)[..., None], 0, 1)
    fade = np.clip((fbm(TH, TW, 128, 21) - 0.52) * 3, 0, 1)[..., None]
    a = a * (1 - 0.35 * fade) + np.array([0.55, 0.53, 0.38]) * 0.35 * fade
    im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ov)
    dark, light = (24, 28, 14, 150), (205, 205, 160, 80)

    def seam(p0, p1, rivets=True):
        d.line([p0, p1], fill=dark, width=3)
        d.line([(p0[0] + 3, p0[1] + 3), (p1[0] + 3, p1[1] + 3)], fill=light, width=1)
        if rivets:
            n = int(np.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 15)
            for k in range(n + 1):
                x, y = p0[0] + (p1[0] - p0[0]) * k / max(n, 1), p0[1] + (p1[1] - p0[1]) * k / max(n, 1)
                d.ellipse([x - 2, y + 6, x + 2, y + 10], fill=(18, 20, 10, 120))

    for side in (1, -1):
        for frac in (0.22, 0.48, 0.70):  # spanwise seams
            pts = [(u(side * x), v(le - c * frac)) for x, le, c, *_ in WING[:5]]
            for p0, p1 in zip(pts, pts[1:]):
                seam(p0, p1)
        for x in (0.62, 0.95, 1.55, 1.9, 2.35, 2.75):
            le, c = np.interp(x, WING[:, 0], WING[:, 1]), np.interp(x, WING[:, 0], WING[:, 2])
            seam((u(side * x), v(le - 0.03)), (u(side * x), v(le - c + 0.02)), rivets=x % 1 > 0.5)
        # control surfaces
        d.line([(u(side * 1.55), v(-0.22)), (u(side * 2.95), v(-0.08))], fill=(10, 12, 6, 230), width=7)
        d.line([(u(side * 0.4), v(-0.30)), (u(side * 0.82), v(-0.26))], fill=(10, 12, 6, 230), width=7)
        # fuel caps
        for x, y in ((0.62, 0.25), (0.78, -0.02)):
            d.ellipse([u(side * x) - 16, v(y) - 16, u(side * x) + 16, v(y) + 16], outline=(20, 20, 12, 220), width=4)
    for y in (-2.25, -1.75, -1.25, -0.8, -0.35, 0.95, 1.35, 1.7):
        rx = np.interp(y, FUSE[:, 0], FUSE[:, 1])
        seam((u(-rx), v(y)), (u(rx), v(y)))
    for fx in (-0.55, 0.0, 0.55):
        pts = [(u(fx * rx), v(y)) for y, rx, *_ in FUSE]
        for p0, p1 in zip(pts, pts[1:]):
            d.line([p0, p1], fill=dark, width=2)
    for fr in (0.45, 0.72):  # tailplane
        seam((u(-1.1), v(TAIL_Y + 0.3 - 0.55 * fr)), (u(1.1), v(TAIL_Y + 0.3 - 0.55 * fr)))
    rng = np.random.default_rng([SEED, 8])
    for side in (1, -1):  # replaced panels, a shade off
        for _ in range(26):
            x, f = rng.uniform(0.35, 2.8), rng.uniform(0.15, 0.8)
            le, c = np.interp(x, WING[:, 0], WING[:, 1]), np.interp(x, WING[:, 0], WING[:, 2])
            y = le - c * f
            tone = (190, 190, 130, 38) if rng.random() < 0.5 else (10, 14, 4, 50)
            d.rectangle([u(side * x), v(y), u(side * x) + rng.uniform(30, 110) , v(y) + rng.uniform(25, 80)], fill=tone)
        # black rubber de-icer boot along the leading edge
        edge = [(x, le) for x, le, *_ in WING if x > 0.4]
        inner = [(x, le - max(0.07 * c, 0.025)) for x, le, c, *_ in WING if x > 0.4]
        d.polygon([(u(side * x), v(y)) for x, y in edge + inner[::-1]], fill=(16, 17, 18, 235))
        # paint chipped to bare metal behind the boot, at the wing walk and cowl line
        for _ in range(260):
            x = rng.uniform(0.35, 3.0)
            le, c = np.interp(x, WING[:, 0], WING[:, 1]), np.interp(x, WING[:, 0], WING[:, 2])
            y = le - 0.075 * c - abs(rng.normal(0, 0.012))
            r = rng.uniform(0.7, 2.0)
            d.ellipse([u(side * x) - r, v(y) - r, u(side * x) + r * 1.6, v(y) + r], fill=(196, 198, 190, int(rng.uniform(60, 130))))
        for _ in range(130):
            x, y = rng.uniform(0.33, 0.62), rng.normal(0.05, 0.22)
            r = rng.uniform(1, 3)
            d.ellipse([u(side * x) - r, v(y) - r * 1.6, u(side * x) + r, v(y) + r], fill=(180, 182, 172, int(rng.uniform(60, 170))))
    d.polygon([(u(x), v(y)) for x, y in ((-0.12, 2.0), (0.12, 2.0), (0.19, 1.55), (-0.19, 1.55))], fill=(18, 20, 16, 235))  # anti-glare
    im = Image.alpha_composite(im, ov)
    soot = Image.new("L", im.size, 0)
    s = ImageDraw.Draw(soot)
    rng = np.random.default_rng([SEED, 5])
    for side in (1, -1):
        for _ in range(260):
            x = side * ENG_X + rng.normal(0, 0.13)
            y0 = rng.uniform(-0.55, 0.1)
            s.line([(u(x), v(y0)), (u(x + side * 0.02), v(y0 - rng.uniform(0.15, 0.7)))], fill=int(rng.uniform(25, 70)), width=7)
    soot = soot.filter(ImageFilter.GaussianBlur(7))
    black = Image.new("RGBA", im.size, (14, 12, 10, 255))
    im = Image.composite(black, im, soot)
    return frozen(np.asarray(im.convert("RGBA")))


def surface_z(x: float, y: float) -> float | None:
    """The top of the airframe above (x, y), or None off the plane (fins ignored)."""
    z = []
    if FUSE[0, 0] <= y <= FUSE[-1, 0]:
        rx, rz, zc = (np.interp(y, FUSE[:, 0], FUSE[:, c]) for c in (1, 2, 3))
        if abs(x) < rx:
            z.append(zc + rz * np.sqrt(1 - (x / rx) ** 2))
    ax = abs(x)
    if ax <= WING[-2, 0]:
        le, c, wz, t = (np.interp(ax, WING[:, 0], WING[:, k]) for k in (1, 2, 3, 4))
        if le - c <= y <= le:
            s, th = _airfoil(40)
            z.append(wz + t * 0.62 * np.interp((le - y) / c, s, th))
    if NAC[0, 0] <= y <= 1.28:
        r, _, nz = nacelle_profile(y)
        if abs(ax - ENG_X) < r:
            z.append(nz + np.sqrt(r * r - (ax - ENG_X) ** 2))
    if abs(x) <= TAIL_X:
        c = 0.66 - 0.2 * abs(x) / TAIL_X
        le = TAIL_Y + c * 0.5
        if le - c <= y <= le:
            z.append(TAIL_Z + 0.025)
    return max(z) if z else None


def bomber(prop_angle: float = 0.5, gear: bool = False) -> m.Group:
    """The hero aircraft: textured airframe, cowled radials with props, glazing, turret, twin fins."""
    tex = paint("olive")
    parts = []
    for V, F in [fuselage_mesh(), wing_mesh(1), wing_mesh(-1), tailplane_mesh(), nacelle_mesh(1), nacelle_mesh(-1)]:
        parts.append(textured(V, F, uv_top(V), tex, roughness=0.5, reflectance=0.5))
    for side in (1, -1):
        V, F = fin_mesh(side)
        uv = np.stack([0.36 + (V[:, 2] - TAIL_Z) * 0.1, (TEX_Y1 - V[:, 1]) / (TEX_Y1 - TEX_Y0)], -1)
        parts.append(textured(V, F, uv, tex, roughness=0.5))
        fx = side * (TAIL_X + 0.03)
        for dx in (-0.032, 0.032):  # rudder hinge and the tail number bar
            parts.append(solid(_tube_mesh([[fx + dx, TAIL_Y - 0.2, TAIL_Z + z] for z in (-0.3, 0.0, 0.4, 0.64)], 0.007), "#191C10"))
            parts.append(solid(_tube_mesh([[fx + dx * 1.1, TAIL_Y - 0.15, TAIL_Z + 0.34], [fx + dx * 1.1, TAIL_Y + 0.06, TAIL_Z + 0.34]], 0.022), "#D9B85C"))
        x = side * ENG_X
        parts.append(textured_revolve(x, ENG_Z, COWL, tex))
        parts.append(solid(revolve(x, ENG_Z, COWL[-3:] + [(1.20, 0.256)], caps=False), "#B9BDC4", metallic=0.9, roughness=0.3))
        for a in np.linspace(np.radians(200), np.radians(340), 8):  # cowl flaps / exhaust stubs below
            p = [x + 0.31 * np.cos(a), 0.83, ENG_Z + 0.31 * np.sin(a)]
            parts.append(solid(_tube_mesh([p, [p[0] + 0.02 * np.cos(a), 0.66, p[2] + 0.02 * np.sin(a)]], 0.026), "#3B2A22", metallic=0.8, roughness=0.45))
        parts.append(solid(revolve(x, ENG_Z, [(1.08, 0.262), (1.12, 0.258)]), "#0B0C0F", roughness=0.9))
        heads, rods = [], []
        for a in np.linspace(0, 2 * np.pi, 15)[:-1]:
            ring = [np.array([x + r * np.cos(a), y, ENG_Z + r * np.sin(a)]) for r, y in ((0.09, 1.16), (0.235, 1.15))]
            heads.append(_tube_mesh([ring[0] + 0.45 * (ring[1] - ring[0]), ring[1]], 0.034))
            rods.append(_tube_mesh(ring, 0.012))
        parts.append(solid(heads, "#5C6068", metallic=0.85, roughness=0.4))
        parts.append(solid(rods, "#9A9EA6", metallic=0.9, roughness=0.35))
        parts.append(solid(revolve(x, ENG_Z, [(1.12, 0.095), (1.30, 0.085), (1.34, 0.06)]), "#34373E", metallic=0.8, roughness=0.4))
        parts.append(solid(revolve(x, ENG_Z, [(1.34, 0.072), (1.43, 0.062), (1.50, 0.04), (1.54, 0.006)]), "#C9CCD2", metallic=0.95, roughness=0.22))
        blades, tips, blur = [], [], []
        for k in range(3):
            a = prop_angle + k * 2 * np.pi / 3 + (0.4 if side < 0 else 0)
            def ring_at(r, w, twist, a=a):
                rad = np.array([np.cos(a), 0, np.sin(a)])
                tan = np.array([-np.sin(a), 0, np.cos(a)])
                chord = tan * np.cos(twist) + np.array([0, 1, 0]) * np.sin(twist)
                th = np.cross(rad, chord) * 0.012
                c = np.array([x, 1.40, ENG_Z]) + r * rad
                return np.array([c - w * chord, c - 0.4 * w * chord + th, c + 0.4 * w * chord + th, c + w * chord,
                                 c + 0.4 * w * chord - th, c - 0.4 * w * chord - th])
            sec = [(0.05, 0.022, 1.0), (0.16, 0.040, 0.8), (0.30, 0.074, 0.55), (0.46, 0.080, 0.38), (0.60, 0.064, 0.28),
                   (0.67, 0.045, 0.24), (0.71, 0.012, 0.22)]
            blades.append(loft([ring_at(*q) for q in sec[:5]]))
            tips.append(loft([ring_at(*q) for q in sec[4:]]))
            t = np.linspace(a - 0.55, a - 0.12, 14)  # a motion smear trailing each blade
            V = np.vstack([np.c_[x + r * np.cos(t), np.full(14, 1.40), ENG_Z + r * np.sin(t)] for r in (0.22, 0.70)])
            F = np.array([f for i in range(13) for f in ([i, i + 1, i + 15], [i, i + 15, i + 14])])
            blur.append((V, F))
        parts.append(solid(blades, "#17181B", metallic=0.6, roughness=0.35))
        parts.append(solid(tips, "#E3AE2E", roughness=0.4))
        parts.append(unlit(blur, "#C9CFDE", opacity=0.10))
    glass = dict(metallic=0.35, roughness=0.06, reflectance=1.0)
    parts += greenhouse(glass)
    parts.append(solid(dome((0, -0.55, 0.34), 0.17, 0.19, 0.17), "#27465E", **glass))  # dorsal turret
    parts.append(solid(revolve_z((0, -0.55, 0.30), [(0.0, 0.215), (0.05, 0.19)]), "#2C3120", roughness=0.7))
    for y, z in ((-0.55, 0.43),):
        for dx in (-0.055, 0.055):
            parts.append(solid(_tube_mesh([[dx, y - 0.08, z], [dx, y - 0.58, z + 0.02]], 0.014), "#121316", metallic=0.85, roughness=0.35))
    for dx in (-0.045, 0.045):  # tail guns
        parts.append(solid(_tube_mesh([[dx, -2.55, 0.12], [dx, -2.86, 0.12]], 0.012), "#121316", metallic=0.85, roughness=0.35))
    for side in (1, -1):  # waist windows
        parts.append(solid(dome_side((side * 0.232, -1.15, 0.12), side, 0.07, 0.2, 0.11), "#27465E", **glass))
    parts.append(solid(_tube_mesh([[0, 0.55, 0.43], [0, 0.55, 0.62]], 0.012), "#22241A"))  # aerial mast
    parts.append(solid(_tube_mesh([[0, 0.55, 0.62], [side * 0 + TAIL_X * 0, -2.4, 0.2]], 0.004), "#3A3C36"))
    if gear:
        parts += landing_gear()
    return m.Group(*parts)


def textured_revolve(x, z, profile, tex, n=40):
    V, F = revolve(x, z, profile, n=n, caps=False)
    return textured(V, F, uv_top(V), tex, roughness=0.4, reflectance=0.6)


def revolve_z(center, profile, n=28):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.asarray(center, float)
    return loft([c + np.stack([r * np.cos(t), r * np.sin(t), np.full(n, h)], -1) for h, r in profile])


def dome_side(center, side, rx, ry, rz):
    V, F = dome((0, 0, 0), rz, ry, rx)
    V = np.c_[side * V[:, 2], V[:, 1], -side * V[:, 0] * 0 + V[:, 0]] + np.asarray(center)
    if side < 0:
        F = F[:, ::-1]
    return V, F


def _top(y, f):
    """A point on the fuselage's upper skin at station y, f = -1 (left) .. 1 (right)."""
    rx, rz, zc = (np.interp(y, FUSE[:, 0], FUSE[:, c]) for c in (1, 2, 3))
    a = np.pi / 2 - f * np.pi / 2
    return np.array([rx * np.cos(a), y, zc + rz * np.sin(a)])


def greenhouse(glass) -> list:
    """The glazed bombardier's nose and the framed cockpit."""
    out = []
    t = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    stations = [y for y in (1.98, 2.12, 2.3, 2.42, 2.52, 2.58, 2.605)]
    def ring(y, grow=1.012):
        rx, rz, zc = (np.interp(y, FUSE[:, 0], FUSE[:, c]) for c in (1, 2, 3))
        return np.stack([grow * rx * np.cos(t), np.full(len(t), y), zc + grow * rz * np.sin(t)], -1)
    out.append(solid(loft([ring(y) for y in stations]), "#2D5470", **glass))
    for y in (1.98, 2.3):
        r = ring(y, 1.02)
        out.append(solid(_tube_mesh(np.vstack([r, r[:1]]), 0.012), "#9A9F7A", metallic=0.5, roughness=0.4))
    for k in range(0, 36, 6):
        out.append(solid(_tube_mesh([ring(y, 1.02)[k] for y in stations], 0.009), "#9A9F7A", metallic=0.5, roughness=0.4))
    # cockpit: a raised, faceted windscreen
    ys = [0.82, 1.0, 1.30, 1.52, 1.66]
    lift = [0.0, 0.15, 0.17, 0.09, 0.0]
    fs = np.array([-0.62, -0.4, -0.16, 0.16, 0.4, 0.62])
    bump = np.array([0.0, 0.8, 1.0, 1.0, 0.8, 0.0])
    rings = [np.array([_top(y, f) + [0, 0, 0.004 + h * b] for f, b in zip(fs, bump)]) for y, h in zip(ys, lift)]
    V, F = loft(rings, closed=False, caps=False)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]).sum() < 0:
        F = F[:, ::-1]
    Vc, Fc = V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3)
    out.append(solid((Vc, Fc), "#2D5470", **glass))
    for r in rings[1:4]:
        out.append(solid(_tube_mesh(r + [0, 0, 0.004], 0.011), "#8E946C", metallic=0.5, roughness=0.4))
    for k in (1, 2, 3, 4):
        out.append(solid(_tube_mesh([r[k] + [0, 0, 0.004] for r in rings], 0.010), "#8E946C", metallic=0.5, roughness=0.4))
    return out


GROUND = -0.66  # the wheels' contact height


def wheel(x, y, r, w):
    tyre = revolve_x((x, y, GROUND + r), [(-w / 2, r * 0.72), (-w * 0.3, r), (w * 0.3, r), (w / 2, r * 0.72)])
    hub = revolve_x((x, y, GROUND + r), [(-w * 0.56, r * 0.2), (-w * 0.52, r * 0.45), (w * 0.52, r * 0.45), (w * 0.56, r * 0.2)])
    return [solid(tyre, "#131315", roughness=0.85), solid(hub, "#A9ADB5", metallic=0.9, roughness=0.35)]


def revolve_x(center, profile, n=24):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.asarray(center, float)
    return loft([c + np.stack([np.full(n, h), r * np.cos(t), r * np.sin(t)], -1) for h, r in profile])


def landing_gear() -> list:
    out = []
    for x, y, r, top in ((ENG_X, 0.2, 0.17, -0.2), (-ENG_X, 0.2, 0.17, -0.2), (0.0, 1.75, 0.12, -0.3)):
        out += wheel(x, y, r, r * 0.7)
        out.append(solid(_tube_mesh([[x + 0.09, y, GROUND + r], [x + 0.09, y - 0.05, top]], 0.028), "#8D929B", metallic=0.9, roughness=0.35))
        out.append(solid(_tube_mesh([[x, y, GROUND + r], [x + 0.09, y, GROUND + r]], 0.022), "#8D929B", metallic=0.9, roughness=0.35))
    return out


# ── hits ──────────────────────────────────────────────────────────────────────────────────
PART_HITS = {"engines": 39, "fuselage": 78, "fuel": 31, "other": 54}  # Wald's example, 202 in all


def _sample(rng, boxes, n, gap):
    pts = []
    tries = 0
    while len(pts) < n and tries < 60000:
        tries += 1
        x0, x1, y0, y1 = boxes[rng.integers(len(boxes))]
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        z = surface_z(x, y)
        g = gap * (1 if tries < 30000 else 0.5)
        if z is None or any((x - a) ** 2 + (y - b) ** 2 < g * g for a, b, _ in pts):
            continue
        pts.append((x, y, z))
    return pts


@lru_cache(maxsize=None)
def hit_points(seed: int = 4) -> dict[str, tuple]:
    """Positions of Wald's 202 survivor hits on our airframe, by part (illustrative places)."""
    rng = np.random.default_rng([SEED, seed])
    boxes = {
        "engines": [(s * ENG_X - 0.3, s * ENG_X + 0.3, -0.35, 1.24) for s in (1, -1)],
        "fuselage": [(-0.34, 0.34, -2.3, 1.9)],
        "fuel": [(0.42, 0.8, -0.38, 0.65), (-0.8, -0.42, -0.38, 0.65)],
        "other": [(1.55, 3.0, -0.35, 0.6), (-3.0, -1.55, -0.35, 0.6), (0.22, 1.05, -2.25, -1.75),
                  (-1.05, -0.22, -2.25, -1.75)],
    }
    gap = {"engines": 0.085, "fuselage": 0.095, "fuel": 0.095, "other": 0.12}
    return {k: tuple(_sample(rng, boxes[k], n, gap[k])) for k, n in PART_HITS.items()}


@lru_cache(maxsize=None)
def ghost_points(seed: int = 12) -> tuple:
    """The 15 engine hits we would expect and do not see (54 − 39)."""
    rng = np.random.default_rng([SEED, seed])
    taken = list(hit_points()["engines"])
    boxes = [(s * ENG_X - 0.26, s * ENG_X + 0.26, -0.2, 1.2) for s in (1, -1)]
    out = []
    while len(out) < 15:
        x0, x1, y0, y1 = boxes[len(out) % 2]
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        z = surface_z(x, y)
        if z is None or any((x - a) ** 2 + (y - b) ** 2 < 0.1**2 for a, b, _ in taken + out):
            continue
        out.append((x, y, z))
    return tuple(out)


def _normal(x, y, e=0.012):
    z = lambda a, b: surface_z(a, b)
    z0 = z(x, y)
    dx = [(s, z(x + s * e, y)) for s in (1, -1)]
    dy = [(s, z(x, y + s * e)) for s in (1, -1)]
    gx = np.mean([(v - z0) / (s * e) for s, v in dx if v is not None] or [0])
    gy = np.mean([(v - z0) / (s * e) for s, v in dy if v is not None] or [0])
    n = np.array([-np.clip(gx, -2, 2), -np.clip(gy, -2, 2), 1.0])
    return n / np.linalg.norm(n)


def _disc(c, n, r0, r1, k=18, lift=0.012, jag=0.0, rng=None):
    a = np.cross(n, [0, 1, 0])
    a /= np.linalg.norm(a)
    b = np.cross(n, a)
    t = np.linspace(0, 2 * np.pi, k, endpoint=False)
    c = np.asarray(c) + n * lift
    wob = np.ones(k) + (rng.uniform(-jag, jag, k) if rng is not None else 0)
    ring = lambda r: c + (r * wob)[:, None] * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)
    V = np.vstack([ring(r1), ring(max(r0, 1e-4))])
    F = []
    for i in range(k):
        j = (i + 1) % k
        F += [[i, j, k + j], [i, k + j, k + i]]
    return V, np.array(F)


def hits(points, color=None, r=0.03, ring: bool = False, opacity: float = 1.0) -> m.Group:
    """Bullet holes: a black puncture, torn bare-metal petals curling up, a soot halo. `ring`
    adds a thin painted circle in the data colour (counting shots only)."""
    soot, core, petals, rings = [], [], [], []
    for x, y, z in points:
        rng = np.random.default_rng(int(abs(x * 7919 + y * 104729)) % 2**31)
        n = _normal(x, y)
        rr = r * rng.uniform(0.85, 1.2)
        a = np.cross(n, [0, 1, 0])
        a /= np.linalg.norm(a)
        b = np.cross(n, a)
        c = np.array([x, y, z])
        soot.append(_disc(c, n, rr, rr * 2.2, lift=0.008, jag=0.35, rng=rng))
        core.append(_disc(c, n, 0.0, rr * 1.08, lift=0.016, jag=0.3, rng=rng))
        petals.append(_disc(c, n, rr * 1.0, rr * 1.42, k=22, lift=0.013, jag=0.32, rng=rng))
        k = 5
        for i, ang in enumerate(np.linspace(0, 2 * np.pi, k, endpoint=False) + rng.uniform(0, 1)):
            d = lambda t: np.cos(t) * a + np.sin(t) * b
            base = [c + rr * 1.2 * d(ang + s_) + n * 0.014 for s_ in (-0.4, 0.4)]
            tip = c + rr * rng.uniform(1.55, 1.95) * d(ang + rng.uniform(-0.2, 0.2)) + n * (0.014 + rr * rng.uniform(0.1, 0.3))
            V = np.array([base[0], base[1], tip])
            petals.append((V, np.array([[0, 1, 2]])))
        if ring:
            rings.append(_disc(c, n, r * 2.15, r * 2.75, k=24, lift=0.017))
    out = [unlit(soot, "#0B0907", 0.42 * opacity), unlit(core, "#030304", opacity),
           solid(petals, "#B7BAB6", metallic=0.7, roughness=0.38, opacity=opacity)]
    if ring:
        out.append(unlit(rings, color or LOOK.q("hits"), opacity))
    return m.Group(*out)


def sockets(points, color=None, r=0.05) -> m.Group:
    """Places where a round is missing: a drilled recess (dark bore, bevelled steel lip) with a
    cyan floor."""
    bore, floor_, lip = [], [], []
    for x, y, z in points:
        n = _normal(x, y)
        bore.append(_disc((x, y, z), n, 0.0, r, lift=0.012))
        floor_.append(_disc((x, y, z), n, 0.0, r * 0.62, lift=0.015))
        a = np.cross(n, [0, 1, 0])
        a /= np.linalg.norm(a)
        c = np.cross(n, a)
        t = np.linspace(0, 2 * np.pi, 19)
        ring = lambda q, up: np.array(x and 0) if False else np.array([x, y, z]) + n * up + q * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * c)
        lip.append(loft([ring(r * 1.32, 0.013), ring(r * 1.12, 0.045), ring(r * 0.96, 0.016)], closed=False, caps=False))
    return m.Group(unlit(bore, "#020608"), unlit(floor_, color or LOOK.q("expected"), 0.85),
                   solid(lip, "#6E7885", metallic=0.85, roughness=0.35))


def bullet(p, h=0.2, r=0.036):
    """A standing round: brass case and ogive tip (returns two (V, F) parts)."""
    p = np.asarray(p, float)
    case = revolve_z(p, [(0.0, r * 1.15), (h * 0.08, r), (h * 0.62, r)], n=14)
    tip = revolve_z(p, [(h * 0.62, r * 0.92), (h * 0.8, r * 0.72), (h * 0.93, r * 0.4), (h, r * 0.04)], n=14)
    return case, tip


def bullets(points, h=0.2, r=0.036) -> m.Group:
    parts = [bullet(p, h, r) for p in points]
    return m.Group(solid([c for c, _ in parts], "#FFB82E", metallic=0.75, roughness=0.28),
                   solid([t for _, t in parts], "#FFE29A", metallic=0.7, roughness=0.22))


def tally_rack(center, cols=18, rows=3, filled=39, total=54, pitch=0.27) -> m.Group:
    """54 sockets on a steel tray: 39 hold a round, 15 stay empty and lit."""
    cx, cy, cz = center
    w, d = cols * pitch + 0.2, rows * pitch * 1.15 + 0.2
    ring = box(cx, cy, cz, w, d, 0.16, 0.05)
    V, F = loft(list(ring))
    parts = [solid((V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3)), "#2C3242", metallic=0.7, roughness=0.4)]
    spots = [np.array([cx + (i - (cols - 1) / 2) * pitch, cy + ((rows - 1) / 2 - j) * pitch * 1.15, cz + 0.082])
             for i in range(cols) for j in range(rows)][:total]
    parts.append(bullets(spots[:filled], h=0.34, r=0.075))
    t = np.linspace(0, 2 * np.pi, 25)
    bore, floor_, lips = [], [], []
    for p in spots[filled:]:
        ring = lambda q, dz: p + [0, 0, dz] + np.c_[q * np.cos(t), q * np.sin(t), 0 * t]
        for out, q, dz in ((bore, 0.11, 0.003), (floor_, 0.062, 0.006)):
            vv = np.vstack([ring(q, dz), p + [0, 0, dz]])
            out.append((vv, np.array([[i, i + 1, 25] for i in range(24)])))
        lips.append(loft([ring(0.14, 0.002), ring(0.118, 0.055), ring(0.1, 0.006)], closed=False, caps=False))
    parts += [unlit(bore, "#020608"), unlit(floor_, LOOK.q("expected"), 0.85), solid(lips, "#8C97A8", metallic=0.9, roughness=0.3)]
    return m.Group(*parts)


@lru_cache(maxsize=None)
def steel_plate_texture(seed: int = 61) -> np.ndarray:
    """Dull armour steel: uneven grey, grime toward the edges, fine scratches."""
    n = 512
    mott, fine = fbm(n, n, 128, seed) - 0.5, fbm(n, n, 8, seed + 1, 4) - 0.5
    a = np.clip(rgb("#8D949C")[None, None] * (1 + 0.55 * mott + 0.30 * fine)[..., None], 0, 1)
    yy, xx = np.mgrid[0:1:n * 1j, 0:1:n * 1j]
    edge = np.clip(1 - np.minimum.reduce([xx, 1 - xx, yy, 1 - yy]) / 0.09 + 1.2 * mott, 0, 1)[..., None]
    a = a * (1 - 0.55 * edge) + rgb("#3C4030") * 0.55 * edge
    im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ov)
    rng = np.random.default_rng([SEED, seed])
    for _ in range(170):
        x, y = rng.uniform(0, n, 2)
        ang, long = rng.normal(0.5, 0.35), rng.uniform(8, 70)
        tone = (205, 208, 205, int(rng.uniform(35, 105))) if rng.random() < 0.6 else (20, 20, 18, int(rng.uniform(50, 120)))
        d.line([(x, y), (x + long * np.cos(ang), y + long * np.sin(ang))], fill=tone, width=int(rng.integers(1, 3)))
    return frozen(np.asarray(Image.alpha_composite(im, ov)))


def sleeve(y0, y1, profile, x0=0.0, a0=18, a1=162, gap=0.045, thick=0.045) -> m.Group:
    """A curved riveted steel plate that wraps over a body of revolution. profile(y) ->
    (half width, half height, centre z)."""
    ys, ang = np.linspace(y0, y1, 20), np.radians(np.linspace(a0, a1, 40))

    def skin(extra):
        rows = []
        for y in ys:
            rx, rz, zc = profile(y)
            rows.append(np.stack([x0 + (rx + extra) * np.cos(ang), np.full(len(ang), y), zc + (rz + extra) * np.sin(ang)], -1))
        return rows

    outer, inner = skin(gap + thick), skin(gap)
    rings = [np.vstack([o, i[::-1]]) for o, i in zip(outer, inner)]
    V, F = loft(rings)
    zc = profile((y0 + y1) / 2)[2]
    turn = np.mod(np.degrees(np.arctan2(V[:, 2] - zc, V[:, 0] - x0)) + 90, 360) - 90
    uv = np.c_[(turn - a0) / (a1 - a0), (V[:, 1] - y0) / (y1 - y0)]
    body = textured(V, F, np.clip(uv, 0, 1), steel_plate_texture(), roughness=0.58, reflectance=0.4, metallic=0.5)
    edge = []
    for line in (outer[0], outer[-1], [r[0] for r in outer], [r[-1] for r in outer]):
        edge.append(_tube_mesh(np.asarray(line), 0.018))
    rivets = []
    for r in (skin(gap + thick)[2], skin(gap + thick)[-3]):
        for k in range(3, 38, 5):
            rivets.append(dome(r[k] - [0, 0, 0.008], 0.021, 0.021, 0.018, n=10, k=5))
    for k in (3, 36):
        for j in range(5, 16, 4):
            rivets.append(dome(skin(gap + thick)[j][k] - [0, 0, 0.008], 0.021, 0.021, 0.018, n=10, k=5))
    return m.Group(body, solid(edge, "#474B3A", metallic=0.35, roughness=0.65),
                   solid(rivets, "#33363A", metallic=0.6, roughness=0.5))


def nacelle_profile(y):
    if y > 0.82:
        r = np.interp(y, [c[0] for c in COWL[:6]], [c[1] for c in COWL[:6]])
        return r, r, ENG_Z
    r, z = np.interp(y, NAC[:, 0], NAC[:, 1]), np.interp(y, NAC[:, 0], NAC[:, 2])
    return r, r, z


def fuselage_profile(y):
    return tuple(np.interp(y, FUSE[:, 0], FUSE[:, c]) for c in (1, 2, 3))


def engine_halo(side, color=None, radius=0.46, tube_r=0.016, y=1.0):
    t = np.linspace(0, 2 * np.pi, 90)
    pts = np.stack([side * ENG_X + radius * np.cos(t), np.full_like(t, y), ENG_Z + radius * np.sin(t)], -1)
    return tube(pts, color or LOOK.q("danger"), tube_r)


def engine_outline(side, color=None, tube_r=0.018, pad=0.07):
    """A glowing loop round a nacelle, seen from above."""
    y = np.linspace(-0.55, 1.34, 40)
    r = np.array([nacelle_profile(v)[0] for v in y]) + pad
    pts = [[side * ENG_X + a, b, 0.42] for a, b in zip(r, y)]
    pts += [[side * ENG_X - a, b, 0.42] for a, b in zip(r[::-1], y[::-1])]
    pts.append(pts[0])
    return tube(pts, color or LOOK.q("danger"), tube_r)


# ── armour ────────────────────────────────────────────────────────────────────────────────
def box(cx, cy, cz, w, d, h, bevel=0.03):
    def ring(z, inset):
        x0, x1, y0, y1 = cx - w / 2 + inset, cx + w / 2 - inset, cy - d / 2 + inset, cy + d / 2 - inset
        b = bevel
        return np.array([[x0 + b, y0, z], [x1 - b, y0, z], [x1, y0 + b, z], [x1, y1 - b, z], [x1 - b, y1, z],
                         [x0 + b, y1, z], [x0, y1 - b, z], [x0, y0 + b, z]])
    return ring(cz - h / 2, bevel * 0.6), ring(cz - h / 2 + bevel, 0), ring(cz + h / 2 - bevel, 0), ring(cz + h / 2, bevel * 0.6)


def armour_plate(w=0.9, d=1.15, h=0.12) -> m.Group:
    """A riveted steel plate centred on the origin."""
    body = loft([r for r in box(0, 0, 0, w, d, h)])
    V, F = body
    V, F = V[F].reshape(-1, 3), np.arange(len(F) * 3).reshape(-1, 3)  # crisp edges
    parts = [solid((V, F), LOOK.q("armour"), metallic=0.85, roughness=0.38)]
    rivets = []
    for x in np.linspace(-w / 2 + 0.1, w / 2 - 0.1, 5):
        for y in (-d / 2 + 0.1, d / 2 - 0.1):
            rivets.append(dome((x, y, h / 2), 0.035, 0.035, 0.03, n=12, k=5))
    for y in np.linspace(-d / 2 + 0.1, d / 2 - 0.1, 6)[1:-1]:
        for x in (-w / 2 + 0.1, w / 2 - 0.1):
            rivets.append(dome((x, y, h / 2), 0.035, 0.035, 0.03, n=12, k=5))
    parts.append(solid(rivets, "#E4EAF2", metallic=0.9, roughness=0.25))
    return m.Group(*parts)


# ── camera helpers ────────────────────────────────────────────────────────────────────────
def cam_basis(phi, theta):
    """Camera right, up and forward (angles in degrees)."""
    p, t = np.radians(phi), np.radians(theta)
    right = np.array([-np.sin(t), np.cos(t), 0.0])
    up = np.array([-np.cos(p) * np.cos(t), -np.cos(p) * np.sin(t), np.sin(p)])
    return right, up, -np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])


def billboard(center, w, h, tex, phi, theta):
    r, u, _ = cam_basis(phi, theta)
    c = np.asarray(center, float)
    V = np.array([c - r * w / 2 + u * h / 2, c + r * w / 2 + u * h / 2, c + r * w / 2 - u * h / 2, c - r * w / 2 - u * h / 2])
    uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)


def sky_dome(radius=220.0, night: float = 0.0) -> m.Group:
    """The far surround of an indoor or airfield set: a clean gradient, a few stars at night."""
    if night > 0.5:
        stops = [(-90, "#05070F"), (-8, "#090D1F"), (-1, "#18224A"), (5, "#141C40"), (20, "#0D1330"), (90, "#05070F")]
    else:
        stops = [(-90, "#6C95C4"), (-10, "#A9CBEA"), (-2.5, "#C9E0F2"), (-0.3, "#D8ECF9"), (0.6, "#BCDDF7"), (2.0, "#7DBAEF"),
                 (4.2, "#4293E0"), (8, "#1F6FC6"), (14, "#13549F"), (90, "#062455")]
    el = np.array([q[0] for q in stops], float)
    cs = np.array([rgb(q[1]) for q in stops])
    us = np.linspace(0, 2 * np.pi, 145)
    vs = np.radians(np.r_[np.linspace(-90, -14, 8), np.linspace(-12, 30, 90), np.linspace(33, 90, 14)])
    U, V_ = np.meshgrid(us, vs, indexing="ij")
    P = np.stack([np.cos(V_) * np.cos(U), np.cos(V_) * np.sin(U), np.sin(V_)], -1) * radius
    deg = np.degrees(V_)
    col = np.stack([np.interp(deg, el, cs[:, c]) for c in range(3)], -1)
    nv = len(vs)
    a = (np.arange(len(us) - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    dome_ = m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(len(us) * nv)])
    rng = np.random.default_rng([SEED, 31])
    n = 500
    th, ph = rng.uniform(0, 2 * np.pi, n), np.arcsin(rng.uniform(np.sin(np.radians(14 if night > 0.5 else 24)), 1, n))
    stars = []
    for t, p, q in zip(th, ph, radius * 0.0013 * rng.uniform(0.5, 1.5, n)):
        c = np.array([np.cos(p) * np.cos(t), np.cos(p) * np.sin(t), np.sin(p)]) * radius * 0.99
        e1 = np.array([-np.sin(t), np.cos(t), 0])
        e2 = np.cross(c / np.linalg.norm(c), e1)
        stars.append((np.array([c - q * e1, c - q * e2, c + q * e1, c + q * e2]), np.array([[0, 1, 2], [0, 2, 3]])))
    return m.Group(dome_, unlit(stars, "#FFFFFF", 0.8 if night > 0.5 else 0.0))


def _warped(size, cell, seed, warp):
    base = fbm(size, size, cell, seed, 7)
    wx = ((fbm(size, size, cell, seed + 50, 4) - 0.5) * warp).astype(int)
    wy = ((fbm(size, size, cell, seed + 90, 4) - 0.5) * warp).astype(int)
    yy, xx = np.mgrid[0:size, 0:size]
    d = base[(yy + wy) % size, (xx + wx) % size]
    lo, hi = np.percentile(d, (1, 99))
    return np.clip((d - lo) / (hi - lo), 0, 1)


# ── flying: the cloud backdrop and its light ───────────────────────────────────────────────
_BLUE = C.Sky(exposure=0.93, cover=0.64, sun=("#FFE2B0", 1.45), ambient=("#B4D2F2", 0.62), shadow=("#4A74B0", 0.62), sun_az=48, sun_el=24,
              glow=0.8)
SKIES = {  # one sky per section: (weather and light, where the sky camera is)
    "home": (_BLUE, dict(pitch=11.0, heading=0.0, pos=(0.0, 0.0, 3.2))),  # S01: late sun, broken heaps
    "high": (C.replace(_BLUE, cover=0.58, zenith="#062A66", middle="#2268B8", sun_az=-55, sun_el=38, weather=60.0, haze=75.0),
             dict(pitch=13.0, heading=20.0, pos=(14.0, 30.0, 4.4))),  # S02: higher, deeper blue, sun from the left
    "storm": (C.replace(_BLUE, cover=0.74, top=2.4, shape=6.0, thick=18.0, zenith="#0A1E3A", middle="#24466E",
                        horizon="#8CA6C0", sun=("#E9E2D8", 1.05), ambient=("#7E9CC0", 0.42), shadow=("#223A5C", 0.5),
                        sea="#16304E", sun_az=70, sun_el=14, haze=48.0, glow=0.5),
              dict(pitch=11.0, heading=-35.0, pos=(40.0, 5.0, 3.9))),  # S05: heavy, dark, dangerous
    "clear": (C.replace(_BLUE, cover=0.72, top=1.9, sun_az=34, sun_el=19, sun=("#FFD99A", 1.65), horizon="#E4E9E8", glow=1.0),
              dict(pitch=7.0, heading=55.0, pos=(-25.0, 60.0, 3.3))),  # S06: bright, warm, resolved
    "field": (C.replace(_BLUE, cover=0.46, shape=3.6, weather=30.0, sun_az=-62, sun_el=34, haze=40.0, zenith="#1457A8",
                        middle="#4E97DA", horizon="#BFD6EA", shadow=("#6A8DBA", 0.7), glow=0.4, sea="#B8CEDE"),
              dict(pitch=12.0, heading=0.0, pos=(8.0, -4.0, -2.6), half_v=26.9)),  # S03: a bright day over the airfield
}


def _linear(c) -> np.ndarray:
    return rgb(c) ** 2.2


def sky_hdr(name: str) -> str:
    """The surroundings the aircraft reflects: that sky above, its bright cloud sea below, as a
    Radiance panorama (the sun itself is a separate SunLight, so it can cast shadows)."""
    sky = SKIES[name][0]
    path = HERE / "build" / f"env_{name}.hdr"
    w, h = 256, 128
    el = np.linspace(np.pi / 2, -np.pi / 2, h)
    z = np.sin(el)
    sun = rgb(sky.sun[0])
    stops = [(-1.0, _linear(sky.shadow[0]) * 0.8), (-0.35, (_linear(sky.shadow[0]) + _linear(sky.ambient[0])) * 0.55),
             (-0.04, _linear(sky.horizon) * 0.95), (0.04, _linear(sky.horizon) * 0.9), (0.3, _linear(sky.middle) * 0.9),
             (1.0, _linear(sky.zenith) * 0.9)]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    img = img * (1 + 0.15 * (sun - 1))[None, None]
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


def flight_lights(scene, name: str, theta: float, key_i: float = 1.7, env: float = 0.38):
    """The aircraft lit by the sky behind it: the sun on the same side (swung to the side of the
    view so it models the form), a warm edge from nearer the sun, cool bounce off the clouds."""
    sky, view = SKIES[name]
    right, _, fwd = cam_basis(90, theta)
    ahead = fwd / np.linalg.norm(fwd)
    side = np.sign((sky.sun_az - view["heading"] + 180) % 360 - 180)

    def toward(az, el):
        a, e = np.radians(az), np.radians(el)
        return (right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8

    warm = sky.sun[0]
    scene.add(m.EnvironmentLight(sky_hdr(name), intensity=env),
              m.SunLight(toward(side * 108, 30), color=warm, intensity=key_i, shadows=True),
              m.SunLight(toward(side * 40, 14), color=warm, intensity=key_i * 1.1, shadows=False),
              m.SunLight(toward(-side * 40, -55), color="#8FB8F0", intensity=0.3, shadows=False))


def backdrop(scene, name: str, depth: float = 12.0, size=(1080, 1920), drift=(0.0, 0.0), samples: int = 3) -> m.MeshMobject:
    """The rendered cloud sea on a card `depth` behind the pinned point, filling the view exactly."""
    sky, view = SKIES[name]
    img = C.render(sky, size[0], size[1], samples=samples, drift=drift, **view)
    cam = scene.camera
    phi, theta = np.degrees(cam.phi_tracker.get_value()), np.degrees(cam.theta_tracker.get_value())
    zoom, f = cam.zoom_tracker.get_value(), cam.focal_distance_tracker.get_value()
    right, up, fwd = cam_basis(phi, theta)
    c = cam.frame.get_center() + fwd * depth
    k = (f + depth) / f / zoom * 1.004
    hw, hh = m.config.frame_width / 2 * k, m.config.frame_height / 2 * k
    V = np.array([c - right * hw + up * hh, c + right * hw + up * hh, c + right * hw - up * hh, c - right * hw - up * hh])
    tex = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), tex, lit=False)


def lights(scene, key=None, key_i=None, env=None, shadows=True):
    L = LIGHT
    scene.add(m.EnvironmentLight(intensity=L["env"] if env is None else env),
              m.SunLight(np.array(key or L["key"], float), color=L["key_color"], intensity=L["key_i"] if key_i is None else key_i,
                         shadows=shadows),
              m.SunLight(np.array(L["rim"], float), color=L["rim_color"], intensity=L["rim_i"], shadows=False))


# ── the airfield and the fleet ────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def concrete(size: int = 3072, seed: int = 77) -> np.ndarray:
    """An airfield apron about 30 units across: slabs with tar joints, tyre marks, oil stains,
    painted taxi lines."""
    a = 0.30 + 0.17 * (fbm(size, size, 512, seed) - 0.5) + 0.16 * (fbm(size, size, 24, seed + 9, 4) - 0.5)
    rng = np.random.default_rng([SEED, seed])
    step = size // 7
    for i in range(7):
        for j in range(7):
            a[j * step:(j + 1) * step, i * step:(i + 1) * step] *= rng.uniform(0.86, 1.12)
    speck = noise(size, size, 3, seed + 4)
    a += 0.10 * (speck - 0.5)
    stains = np.clip((_warped(size, 200, seed + 3, 90) - 0.68) * 3.2, 0, 1)
    a = a * (1 - 0.55 * stains)
    col = np.dstack([a * 1.02, a * 0.99, a * 0.95])
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ov)
    for i in range(0, size + 1, step):
        for p0, p1 in (((i, 0), (i, size)), ((0, i), (size, i))):
            d.line([p0, p1], fill=(12, 11, 10, 220), width=9)
            d.line([(p0[0] + 7, p0[1] + 7), (p1[0] + 7, p1[1] + 7)], fill=(220, 214, 200, 60), width=3)
    for _ in range(40):  # cracks
        p = np.array(rng.uniform(0, size, 2))
        ang = rng.uniform(0, 6.3)
        pts = [tuple(p)]
        for _ in range(22):
            ang += rng.normal(0, 0.45)
            p = p + 22 * np.array([np.cos(ang), np.sin(ang)])
            pts.append(tuple(p))
        d.line(pts, fill=(18, 16, 14, 130), width=2)
    im = Image.alpha_composite(im, ov)
    tyres = Image.new("L", im.size, 0)
    t = ImageDraw.Draw(tyres)
    for _ in range(16):
        cx, cy, r = rng.uniform(0, size), rng.uniform(0, size), rng.uniform(300, 1400)
        a0 = rng.uniform(0, 360)
        for off in (0, 70):
            t.arc([cx - r - off, cy - r - off, cx + r + off, cy + r + off], a0, a0 + rng.uniform(30, 80), fill=int(rng.uniform(70, 140)), width=26)
    im = Image.composite(Image.new("RGBA", im.size, (10, 9, 9, 255)), im, tyres.filter(ImageFilter.GaussianBlur(5)))
    paint_ = Image.new("RGBA", im.size)
    q = ImageDraw.Draw(paint_)
    for x in (int(size * 0.17), int(size * 0.83)):
        q.line([(x, 0), (x, size)], fill=(226, 176, 52, 215), width=26)
        q.line([(x + 46, 0), (x + 46, size)], fill=(226, 176, 52, 150), width=10)
    wear = Image.fromarray((np.clip((fbm(size, size, 20, 91, 3) - 0.35) * 2.4, 0, 1) * 255).astype(np.uint8))
    alpha = np.asarray(paint_.getchannel("A"), float) * np.asarray(wear, float) / 255
    paint_.putalpha(Image.fromarray(alpha.astype(np.uint8)))
    return frozen(np.asarray(Image.alpha_composite(im, paint_)))


def apron(size=34.0, z=GROUND, center=(0, 0)) -> m.MeshMobject:
    return quad(size, size, concrete(), (center[0], center[1], z), roughness=0.9)


@lru_cache(maxsize=None)
def shadow_texture() -> np.ndarray:
    n = 128
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    a = np.clip(1 - np.sqrt(xx**2 + yy**2), 0, 1) ** 0.8
    return frozen(np.dstack([np.zeros((n, n, 3)), a * 175]).astype(np.uint8))


def contact(center, w, h) -> m.MeshMobject:
    """A soft dark patch under something that stands on the ground."""
    return quad(w, h, shadow_texture(), center, lit=False)


def mini_parts():
    """A mid-detail bomber one unit across for the flight line: (paint, dark, metal) meshes,
    nose +y, wings at z = 0, wheels reaching z = -0.1."""
    t = np.linspace(0, 2 * np.pi, 10, endpoint=False)

    def body(x, stations, z=0.0):
        return loft([np.stack([x + r * np.cos(t), np.full(len(t), y), z + r * np.sin(t)], -1) for y, r in stations])

    def slab_(pts, z, th):
        p = np.array(pts, float)
        return loft([np.c_[p, np.full(len(p), z - th / 2)], np.c_[p, np.full(len(p), z + th / 2)]])

    paint_ = [body(0, [(-0.43, 0.006), (-0.33, 0.026), (-0.12, 0.052), (0.1, 0.060), (0.27, 0.052), (0.34, 0.040)])]
    wing = [(0.0, 0.125), (0.18, 0.118), (0.43, 0.065), (0.485, 0.045), (0.5, 0.01), (0.47, -0.02), (0.2, -0.06), (0.0, -0.08)]
    paint_.append(slab_(wing + [(-x, y) for x, y in wing[-2:0:-1]], 0.012, 0.022))
    paint_.append(slab_([(-0.2, -0.30), (0.2, -0.30), (0.21, -0.38), (-0.21, -0.38)], 0.03, 0.014))
    dark, metal = [], []
    for s_ in (-1, 1):
        x = s_ * 0.18
        paint_.append(body(x, [(-0.1, 0.006), (-0.03, 0.026), (0.08, 0.042), (0.17, 0.050), (0.19, 0.050)], -0.004))
        dark.append(body(x, [(0.19, 0.050), (0.2, 0.040), (0.205, 0.012)], -0.004))
        metal.append(body(x, [(0.205, 0.014), (0.232, 0.004)], -0.004))
        for ang in (0.5, 0.5 + 2.09, 0.5 + 4.19):
            tip = np.array([x + 0.1 * np.cos(ang), 0.212, -0.004 + 0.1 * np.sin(ang)])
            dark.append(_tube_mesh([[x, 0.212, -0.004], tip], 0.007, 5))
        fx = s_ * 0.205
        fin = np.array([[-0.40, -0.04], [-0.31, -0.045], [-0.285, 0.02], [-0.32, 0.09], [-0.37, 0.10], [-0.405, 0.06]])
        paint_.append(loft([np.c_[np.full(len(fin), fx + d), fin[:, 0], fin[:, 1]] for d in (-0.007, 0.007)]))
        dark.append(body(x, [(0.02, 0.012), (0.03, 0.028), (0.06, 0.028), (0.07, 0.012)], -0.075))
        metal.append(_tube_mesh([[x, 0.045, -0.07], [x, 0.045, -0.02]], 0.006, 5))
    dark.append(body(0, [(0.34, 0.040), (0.38, 0.028), (0.405, 0.006)]))
    dark.append(body(0, [(0.15, 0.008), (0.19, 0.032), (0.25, 0.030), (0.29, 0.008)], 0.040))
    dark.append(body(0, [(0.24, 0.01), (0.25, 0.024), (0.27, 0.024), (0.28, 0.01)], -0.078))
    return join(paint_), join(dark), join(metal)


def fleet_slots(cols=16, rows=25, dx=0.40, dy=0.37):
    return np.array([[(i - (cols - 1) / 2) * dx, ((rows - 1) / 2 - j) * dy, 0.0] for j in range(rows) for i in range(cols)])


@lru_cache(maxsize=None)
def missing_slots(n=41, total=400) -> tuple:
    rng = np.random.default_rng([SEED, 41])
    return tuple(sorted(rng.choice(total, n, replace=False).tolist()))


def fleet(slots, idx, scale=0.36, color="#C6BC78", z=0.0, opacity=1.0, yaw=0.0):
    """Merged meshes of parked bombers at slots[idx]; z is where the wheels touch."""
    parts = mini_parts()
    c, s_ = np.cos(yaw), np.sin(yaw)
    R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    off = np.array([0, 0, 0.103 * scale + z])
    place = lambda V, F: [((V @ R.T) * scale + slots[i] + off, F) for i in idx]
    return m.Group(solid(place(*parts[0]), color, roughness=0.55, opacity=opacity),
                   solid(place(*parts[1]), "#17222C", metallic=0.5, roughness=0.25, opacity=opacity),
                   solid(place(*parts[2]), "#D5D8DE", metallic=0.85, roughness=0.3, opacity=opacity))


def chocks(slots, idx, scale=0.5, z=0.0) -> m.Group:
    """Two yellow wheel chocks left standing in each empty parking place."""
    parts = []
    for i in idx:
        for s_ in (-1, 1):
            x, y = slots[i][0] + s_ * 0.18 * scale, slots[i][1] + 0.045 * scale
            for dy in (-0.07, 0.07):
                w, d, h = 0.085 * scale, 0.05 * scale, 0.05 * scale
                tri = np.array([[y + dy * scale - d / 2, z], [y + dy * scale + d / 2, z], [y + dy * scale + (d / 2 if dy < 0 else -d / 2), z + h]])
                parts.append(loft([np.c_[np.full(3, x + k * w / 2), tri[:, 0], tri[:, 1]] for k in (-1, 1)]))
    return solid(parts, "#F2B92B", roughness=0.5)


def outline2d():
    """The bomber's silhouette as a closed polyline, 1 unit across."""
    half = [(0, 0.40), (0.05, 0.34), (0.065, 0.13), (0.125, 0.125), (0.135, 0.22), (0.225, 0.22), (0.235, 0.11),
            (0.5, 0.045), (0.5, -0.025), (0.22, -0.055), (0.18, -0.1), (0.13, -0.06), (0.05, -0.07), (0.035, -0.29),
            (0.22, -0.29), (0.22, -0.40), (0, -0.40)]
    pts = half + [(-x, y) for x, y in half[::-1]]
    return np.array([[x, y, 0] for x, y in pts + pts[:1]], float)


def empty_places(slots, idx, scale=0.36, color=None, radius=0.007, z=0.02, opacity=1.0):
    o = outline2d() * scale
    tubes = [_tube_mesh(o + slots[i] + [0, 0, z], radius, 6) for i in idx]
    return unlit(tubes, color or LOOK.q("expected"), opacity)


def empty_pads(slots, idx, scale=0.39, color=None, opacity=0.22, z=-0.02):
    """A dim glowing parking square under each empty place."""
    h = scale * 0.5
    v = np.array([[-h, -h * 0.94, 0], [h, -h * 0.94, 0], [h, h * 0.94, 0], [-h, h * 0.94, 0]])
    f = np.array([[0, 1, 2], [0, 2, 3]])
    return unlit([(v + slots[i] + [0, 0, z], f) for i in idx], color or LOOK.q("expected"), opacity)


def hangar(x, y, w=7.0, d=4.0, z=GROUND) -> m.Group:
    """A barrel hangar facing -y: ribbed roof, front wall, an open lit doorway."""
    t = np.linspace(0, np.pi, 30)
    arc = lambda yy, k=1.0: np.stack([x + k * w / 2 * np.cos(t), np.full_like(t, yy), z + k * w * 0.34 * np.sin(t)], -1)
    roof = solid(loft([arc(yy) for yy in (y, y + d)], closed=False, caps=False), "#5E6678", metallic=0.55, roughness=0.45)
    ribs = [solid(_tube_mesh(arc(yy, 1.012), 0.05), "#262B38", metallic=0.5) for yy in np.linspace(y, y + d, 7)]
    front = arc(y - 0.01, 0.995)
    V = np.vstack([front, [x, y - 0.01, z]])
    F = np.array([[len(front), i, i + 1] for i in range(len(front) - 1)])
    wall = solid((V, F), "#3A4152", metallic=0.3, roughness=0.7)
    dw, dh = w * 0.30, w * 0.21
    n = 24
    zz = np.linspace(0, 1, n)
    Vd = np.array([[x + sx * dw, y - 0.05, z + k * dh] for k in zz for sx in (-1, 1)])
    cols = np.array([np.r_[rgb("#FFC469") * (1 - k) + rgb("#5A3A24") * k, 1] for k in zz for _ in (0, 1)])
    Fd = np.array([f for i in range(n - 1) for f in ([2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2])])
    door = m.MeshMobject(Vd, Fd, vertex_colors=cols)
    frame = solid(_tube_mesh([[x - dw, y - 0.08, z], [x - dw, y - 0.08, z + dh], [x + dw, y - 0.08, z + dh], [x + dw, y - 0.08, z]], 0.07), "#1B1F29")
    return m.Group(roof, wall, door, frame, *ribs)


# ── the podcast corner ────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def clock_face(lit: bool) -> np.ndarray:
    n = 512
    im = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(im)
    paper = (252, 238, 204, 255) if lit else (62, 70, 100, 255)
    ink = (42, 26, 20, 255) if lit else (150, 160, 196, 255)
    d.ellipse([0, 0, n - 1, n - 1], fill=paper)
    font = ImageFont.truetype(str(FONTS / "NotoSans[wght].ttf"), 58)
    font.set_variation_by_axes([800])
    c = n / 2
    for k in range(60):
        a = k * np.pi / 30
        r0 = 220 if k % 5 == 0 else 232
        d.line([(c + r0 * np.sin(a), c - r0 * np.cos(a)), (c + 246 * np.sin(a), c - 246 * np.cos(a))], fill=ink, width=8 if k % 5 == 0 else 3)
    for h in range(1, 13):
        a = h * np.pi / 6
        d.text((c + 180 * np.sin(a), c - 180 * np.cos(a)), str(h), font=font, anchor="mm", fill=ink)
    d.line([(c, c), (c, c - 190)], fill=ink, width=14)  # minute hand at 12
    a = 4 * np.pi / 6
    d.line([(c, c), (c + 125 * np.sin(a), c - 125 * np.cos(a))], fill=ink, width=26)  # hour hand at 4
    d.ellipse([c - 22, c - 22, c + 22, c + 22], fill=(220, 70, 50, 255) if lit else ink)
    return frozen(np.asarray(im))


def alarm_clock(x, y, z, s=1.0, lit=False) -> m.Group:
    """A twin-bell alarm clock reading 4:00, facing -y; (x, y, z) is where it stands."""
    cz = z + 0.60 * s
    body_col, chrome = ("#C8452F", "#E8EAF0") if lit else ("#242C48", "#5A6484")
    metal = dict(metallic=0.85, roughness=0.28)
    parts = [solid(revolve(x, cz, [(y + yy * s, r * s) for yy, r in ((-0.17, 0.40), (-0.14, 0.46), (0.12, 0.46), (0.18, 0.38), (0.2, 0.1))]), body_col, **metal),
             solid(revolve(x, cz, [(y + yy * s, r * s) for yy, r in ((-0.17, 0.41), (-0.21, 0.415), (-0.215, 0.37), (-0.175, 0.36))], caps=False), chrome, **metal)]
    t = np.linspace(0, 2 * np.pi, 49)[:-1]
    R = 0.37 * s
    V = np.vstack([[x, y - 0.185 * s, cz], np.c_[x + R * np.cos(t), np.full(48, y - 0.185 * s), cz + R * np.sin(t)]])
    uv = np.vstack([[0.5, 0.5], np.c_[0.5 + 0.5 * np.cos(t), 0.5 - 0.5 * np.sin(t)]])
    F = np.array([[0, i + 1, (i + 1) % 48 + 1] for i in range(48)])
    parts.append(textured(V, F, uv, clock_face(lit), lit=False))
    bells, rods = [], []
    for side in (-1, 1):
        a = np.radians(90 - side * 38)
        c = np.array([x + 0.57 * s * np.cos(a), y, cz + 0.57 * s * np.sin(a)])
        V_, F_ = dome((0, 0, 0), 0.2 * s, 0.2 * s, 0.17 * s)
        rot = a - np.pi / 2
        V_ = np.c_[V_[:, 0] * np.cos(rot) - V_[:, 2] * np.sin(rot), V_[:, 1], V_[:, 0] * np.sin(rot) + V_[:, 2] * np.cos(rot)] + c
        bells.append((V_, F_))
        rods.append(_tube_mesh([[x + 0.44 * s * np.cos(a), y, cz + 0.44 * s * np.sin(a)], c], 0.025 * s))
        leg = np.radians(270 + side * 38)
        rods.append(_tube_mesh([[x + 0.44 * s * np.cos(leg), y, cz + 0.44 * s * np.sin(leg)], [x + 0.40 * s * side, y, z]], 0.04 * s))
    rods.append(_tube_mesh([[x - 0.2 * s, y, cz + 0.66 * s], [x, y, cz + 0.76 * s], [x + 0.2 * s, y, cz + 0.66 * s]], 0.022 * s))
    rods.append(_tube_mesh([[x, y, cz + 0.45 * s], [x, y, cz + 0.62 * s]], 0.018 * s))
    parts += [solid(bells, chrome, **metal), solid(rods, chrome, **metal)]
    return m.Group(*parts)


def microphone(head, s=1.0) -> m.Group:
    """A broadcast dynamic mic on a jointed boom arm, its grille toward -x."""
    h = np.asarray(head, float)
    ax = np.array([0.93, 0.05, -0.36])
    ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    t = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    ring = lambda d, r: h + s * (ax * d + r * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2))
    metal = dict(metallic=0.9, roughness=0.32)
    grille = loft([ring(d, r) for d, r in ((0.0, 0.02), (0.04, 0.2), (0.12, 0.27), (0.3, 0.29), (0.46, 0.28))])
    body = loft([ring(d, r) for d, r in ((0.46, 0.31), (0.52, 0.31), (0.58, 0.25), (1.2, 0.21), (1.34, 0.12))])
    parts = [solid(grille, "#9298A4", metallic=0.8, roughness=0.5), solid(body, "#1B1D23", **metal)]
    wires = [_tube_mesh(np.vstack([ring(d, r), ring(d, r)[:1]]), 0.007 * s) for d, r in
             ((0.05, 0.215), (0.11, 0.272), (0.17, 0.283), (0.23, 0.29), (0.3, 0.297), (0.37, 0.293), (0.43, 0.288))]
    for k in range(0, 36, 3):
        wires.append(_tube_mesh([ring(d, r)[k] for d, r in ((0.01, 0.03), (0.05, 0.215), (0.12, 0.275), (0.3, 0.297), (0.46, 0.287))], 0.006 * s))
    parts.append(solid(wires, "#E4E7EE", **metal))
    parts.append(solid([_tube_mesh(np.vstack([ring(d, 0.315), ring(d, 0.315)[:1]]), 0.025 * s) for d in (0.49, 0.64)], "#C9A45C", **metal))
    mount = h + s * ax * 0.95
    elbow = mount + s * np.array([1.0, 0.15, -1.15])
    foot = elbow + s * np.array([1.9, 0.1, -0.3])
    arm = [_tube_mesh([mount + [0, 0, -0.2 * s], elbow], 0.055 * s), _tube_mesh([mount + [0.1 * s, 0, -0.32 * s], elbow + [0.14 * s, 0, -0.06 * s]], 0.03 * s),
           _tube_mesh([elbow, foot], 0.055 * s)]
    parts.append(solid(arm, "#30333C", **metal))
    parts += [solid(revolve(q[0], q[2], [(q[1] - 0.11 * s, 0.11 * s), (q[1] + 0.11 * s, 0.11 * s)]), "#C9A45C", **metal) for q in (elbow, mount + [0, 0, -0.24 * s])]
    return m.Group(*parts)


def foam_wall(y, w=16.0, z0=-1.0, h=11.0, cell=1.15) -> m.Group:
    """Acoustic wedge foam behind the table."""
    a, b = [], []
    for i in range(int(w / cell)):
        for j in range(int(h / cell)):
            x0, zz = -w / 2 + i * cell, z0 + j * cell
            corners = [np.array([x0 + dx * cell * 0.96, y, zz + dz * cell * 0.96]) for dx, dz in ((0, 0), (1, 0), (1, 1), (0, 1))]
            if (i + j) % 2:
                r0 = (corners[0] + corners[3]) / 2 + [0.5 * cell * 0.96, -0.42, 0]
                faces = [(corners[0], corners[1], r0), (corners[2], corners[3], r0), (corners[1], corners[2], r0), (corners[3], corners[0], r0)]
            else:
                r0 = (corners[0] + corners[1]) / 2 + [0, -0.42, 0.5 * cell * 0.96]
                faces = [(corners[0], corners[1], r0), (corners[1], corners[2], r0), (corners[2], corners[3], r0), (corners[3], corners[0], r0)]
            (a if (i + j) % 2 else b).extend((np.array(f), np.array([[0, 1, 2]])) for f in faces)
    return m.Group(solid(a, "#242040", roughness=0.95), solid(b, "#2D2850", roughness=0.95))


@lru_cache(maxsize=None)
def on_air_texture() -> np.ndarray:
    im = Image.new("RGBA", (640, 220), (40, 8, 8, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 629, 209], 26, outline=(255, 96, 70, 255), width=9)
    f = ImageFont.truetype(str(FONTS / "NotoSans[wght].ttf"), 124)
    f.set_variation_by_axes([800])
    d.text((320, 112), "ON AIR", font=f, anchor="mm", fill=(255, 150, 120, 255))
    return frozen(np.asarray(im))


# ── daylight airfield and the inside of a hangar ──────────────────────────────────────────
@lru_cache(maxsize=None)
def floor_texture(tone: float = 0.55, tint=(1.0, 0.99, 0.96), slabs: int = 8, seed: int = 131, size: int = 2048) -> np.ndarray:
    """Clean swept concrete: gentle mottling and thin slab joints, no blotches."""
    a = tone * (1 + 0.16 * (fbm(size, size, 640, seed, 4) - 0.5) + 0.14 * (fbm(size, size, 12, seed + 1, 3) - 0.5))
    rng = np.random.default_rng([SEED, seed])
    step = size // slabs
    for i in range(slabs):
        for j in range(slabs):
            a[j * step:(j + 1) * step, i * step:(i + 1) * step] *= rng.uniform(0.95, 1.05)
    for i in range(0, size, step):
        a[i:i + 4] *= 0.68
        a[:, i:i + 4] *= 0.68
    col = np.clip(a[..., None] * np.array(tint), 0, 1)
    return frozen(np.dstack([col * 255, np.full((size, size), 255)]).astype(np.uint8))


def floor(w, d, tex, center=(0, 0), z=GROUND, roughness=0.8) -> m.MeshMobject:
    return quad(w, d, tex, (center[0], center[1], z), roughness=roughness, nx=12, ny=12)


def corrugated(x0, x1, y, z0, z1, color, pitch=0.55, depth=0.16, metallic=0.55, roughness=0.42) -> m.MeshMobject:
    """A ribbed steel sheet standing in the xz plane."""
    n = int((x1 - x0) / pitch * 10) + 2
    xs = np.linspace(x0, x1, n)
    ys = y + depth * 0.5 * np.sin(xs * 2 * np.pi / pitch)
    V = np.vstack([np.c_[xs, ys, np.full(n, z)] for z in (z0, z1)])
    F = np.array([f for i in range(n - 1) for f in ([i, i + 1, n + i + 1], [i, n + i + 1, n + i])])
    return solid((V, F), color, metallic=metallic, roughness=roughness)


def hangar_lamp(x, y, z, r=0.55) -> m.Group:
    shade = revolve_z((x, y, z), [(0.0, r), (0.12, r * 0.92), (0.34, r * 0.4), (0.42, r * 0.16)])
    t = np.linspace(0, 2 * np.pi, 33)[:-1]
    V = np.vstack([[x, y - 0.0, z - 0.012], np.c_[x + 0.86 * r * np.cos(t), y + 0.86 * r * np.sin(t), np.full(32, z - 0.012)]])
    F = np.array([[0, (i + 1) % 32 + 1, i + 1] for i in range(32)])
    return m.Group(solid(shade, "#2B3A34", metallic=0.7, roughness=0.35), unlit((V, F), "#FFE9B8", 1.0, 1.4),
                   solid(_tube_mesh([[x, y, z + 0.4], [x, y, z + 4.0]], 0.025), "#15171C"),
                   billboard((x, y - 0.05, z - 0.05), r * 3.4, r * 2.2, glow_texture("#FFDCA0", 0.55), 62, -90))


@lru_cache(maxsize=None)
def glow_texture(color: str, alpha: float) -> np.ndarray:
    n = 128
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    a = np.clip(1 - np.sqrt(xx**2 + yy**2), 0, 1) ** 2 * alpha
    col = np.tile(rgb(color), (n, n, 1))
    return frozen((np.dstack([col, a]) * 255).astype(np.uint8))


def hangar_interior(back=6.2, top=7.5) -> m.Group:
    """Looking into a hangar: swept floor with a painted bay, ribbed back wall with a half-open
    door onto the sky, steel posts and trusses, hanging lamps."""
    z = GROUND
    parts = [floor(30, 36, floor_texture(0.40, (0.96, 0.98, 1.04), 9, 141), (0, -6), z - 0.0, 0.5)]
    door_w, door_h = 3.8, 3.6
    parts += [corrugated(-13, -door_w, back, z, z + top, "#6D7C86"), corrugated(door_w, 13, back, z, z + top, "#6D7C86"),
              corrugated(-door_w, door_w, back, z + door_h, z + top, "#5A6872")]
    # the sliding door, shut but for a bright crack of daylight
    parts.append(corrugated(-door_w, door_w, back + 0.1, z, z + door_h, "#3C4854", pitch=1.1, depth=0.1, roughness=0.5))
    crack = quad(0.09, door_h * 0.98, frozen(np.full((4, 4, 4), (214, 236, 255, 255), np.uint8)), (0, 0, 0), lit=False)
    parts.append(crack.rotate(np.pi / 2, axis=m.RIGHT, about_point=m.ORIGIN).shift([-3.35, back - 0.02, z + door_h / 2]))
    steel = lambda pts, r: solid(_tube_mesh(pts, r, 6), "#2E3A45", metallic=0.7, roughness=0.4)
    for x in (-door_w, door_w):
        parts.append(steel([[x, back - 0.15, z], [x, back - 0.15, z + door_h]], 0.14))
    parts.append(steel([[-door_w, back - 0.15, z + door_h], [door_w, back - 0.15, z + door_h]], 0.14))
    for x in (-8.4, -5.8, 5.8, 8.4):
        parts.append(steel([[x, back - 0.35, z], [x, back - 0.35, z + top]], 0.11))
    for y, h in ((back - 0.4, 5.1),):
        lo, hi = z + h, z + h + 0.9
        parts += [steel([[-12, y, lo], [12, y, lo]], 0.07), steel([[-12, y, hi], [12, y, hi]], 0.07)]
        parts += [steel([[x, y, lo if i % 2 == 0 else hi], [x + 1.2, y, hi if i % 2 == 0 else lo]], 0.045)
                  for i, x in enumerate(np.arange(-12, 10.9, 1.2))]
    for x in (-3.9, 3.9):  # the painted bay the aircraft stands in
        parts.append(quad(0.14, 10.5, frozen(np.full((4, 4, 4), (232, 180, 40, 255), np.uint8)), (x, -0.9, z + 0.006), roughness=0.6))
    for x, y in ((-3.3, back - 1.2), (3.3, back - 1.2)):
        parts.append(hangar_lamp(x, y, z + 3.9, 0.5))
    return m.Group(*parts)


def flight_line(slots, idx_here, idx_gone, scale=0.55, z=GROUND) -> m.Group:
    """Parked bombers with contact shadows; each lost one leaves a painted bay, its stencil and
    two chocks."""
    w, d = scale * 1.06, scale * 0.94
    def patches(idx, w_, d_, dz, off=(0.0, 0.0)):
        V = np.array([[-w_ / 2, -d_ / 2, 0], [w_ / 2, -d_ / 2, 0], [w_ / 2, d_ / 2, 0], [-w_ / 2, d_ / 2, 0]])
        parts = [(V + slots[i] + [off[0], off[1], z + dz], np.array([[0, 1, 2], [0, 2, 3]])) for i in idx]
        return join(parts)
    V, F = patches(idx_here, w * 0.95, d * 0.8, 0.006, (-0.12 * scale, -0.08 * scale))
    uv = np.tile(np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float), (len(idx_here), 1))
    shade = textured(V, F, uv, shadow_texture(), lit=False)
    bay = unlit(patches(idx_gone, w * 0.96, d * 0.98, 0.004), "#123E63", 0.92)
    o = outline2d() * scale
    stencil = unlit([_tube_mesh(o + slots[i] + [0, 0, z + 0.012], 0.034 * scale, 5) for i in idx_gone], LOOK.q("expected"), 1.0, 1.1)
    return m.Group(shade, bay, stencil, fleet(slots, idx_here, scale=scale, z=z), chocks(slots, idx_gone, scale=scale, z=z + 0.01))


# ── people, as silhouettes ────────────────────────────────────────────────────────────────
def _stack(rows, n=40, forward=None):
    """A smooth body from rows (z, half width, half depth, centre y)."""
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rows = np.asarray(rows, float)
    from scipy.interpolate import PchipInterpolator

    zs = np.linspace(rows[0, 0], rows[-1, 0], 90)
    cols = [PchipInterpolator(rows[:, 0], rows[:, k])(zs) for k in (1, 2, 3)]
    return loft([np.stack([a * np.cos(t), cy + b * np.sin(t), np.full(n, z)], -1) for z, a, b, cy in zip(zs, *cols)])


def _limb(points, radii, n=18):
    from scipy.interpolate import PchipInterpolator

    p = np.asarray(points, float)
    k = np.linspace(0, len(p) - 1, 64)
    path = np.stack([PchipInterpolator(np.arange(len(p)), p[:, c])(k) for c in range(3)], -1)
    r = PchipInterpolator(np.arange(len(p)), radii)(k)
    tan = np.gradient(path, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tan, a)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return loft([path[i] + r[i] * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(path))])


def host_parts(turn: float = -62.0):
    """A seated speaker: (body parts, headphone parts). The head is turned `turn` degrees from
    facing the camera (-y), toward -x, so nose, lips and chin read in outline."""
    torso = _stack([(-0.35, 0.82, 0.46, 0.0), (0.45, 0.74, 0.44, 0.0), (1.05, 0.90, 0.48, 0.0), (1.50, 1.06, 0.44, 0.02),
                    (1.72, 0.98, 0.38, 0.03), (1.88, 0.66, 0.32, 0.03), (1.98, 0.30, 0.27, 0.01), (2.30, 0.21, 0.22, -0.02)])
    head = _stack([(2.17, 0.06, 0.07, -0.30), (2.22, 0.19, 0.24, -0.17), (2.31, 0.28, 0.35, -0.07), (2.46, 0.34, 0.41, -0.03),
                   (2.62, 0.38, 0.45, -0.01), (2.80, 0.41, 0.48, 0.02), (2.97, 0.39, 0.46, 0.04), (3.12, 0.31, 0.36, 0.05),
                   (3.21, 0.18, 0.21, 0.05), (3.25, 0.02, 0.02, 0.05)])
    nose = _limb([[0, -0.36, 2.76], [0, -0.48, 2.62], [0, -0.53, 2.52], [0, -0.40, 2.46]], [0.07, 0.075, 0.065, 0.045])
    lips = _limb([[0, -0.37, 2.40], [0, -0.45, 2.355], [0, -0.37, 2.30]], [0.05, 0.04, 0.045])
    hair = _stack([(2.72, 0.43, 0.40, 0.17), (2.90, 0.45, 0.50, 0.07), (3.08, 0.38, 0.44, 0.03), (3.22, 0.24, 0.27, 0.01), (3.31, 0.03, 0.03, 0.01)])
    t = np.linspace(-0.12, np.pi + 0.12, 36)
    band = _limb(np.c_[0.47 * np.cos(t), np.full(36, 0.07), 2.68 + 0.68 * np.sin(t)], np.full(36, 0.055), 10)
    cups = [revolve_x((s_ * 0.45, 0.07, 2.62), [(-0.09, 0.15), (-0.06, 0.22), (0.06, 0.22), (0.09, 0.13)]) for s_ in (-1, 1)]
    R = np.radians(turn)
    Rm = np.array([[np.cos(R), -np.sin(R), 0], [np.sin(R), np.cos(R), 0], [0, 0, 1]])
    spin = lambda part: (part[0] @ Rm.T, part[1])
    # one unbroken sleeve per arm: shoulder, elbow on the table, wrist
    arms = [_limb([[-0.66, 0.04, 1.62], [-1.02, -0.02, 1.38], [-1.19, -0.18, 0.86], [-1.14, -0.46, 0.42], [-0.72, -0.82, 0.27], [-0.30, -0.98, 0.23]],
                  [0.30, 0.27, 0.215, 0.185, 0.14, 0.095]),
            _limb([[0.66, 0.04, 1.62], [1.05, -0.04, 1.36], [1.28, -0.26, 0.90], [1.34, -0.55, 0.66], [1.34, -0.84, 1.12], [1.22, -0.98, 1.52]],
                  [0.30, 0.27, 0.215, 0.18, 0.135, 0.09]),
            _limb([[-0.32, -0.98, 0.23], [-0.14, -1.01, 0.21], [0.04, -1.03, 0.18], [0.13, -1.03, 0.17]], [0.095, 0.135, 0.09, 0.02]),
            _limb([[1.23, -0.98, 1.50], [1.17, -1.01, 1.68], [1.10, -1.03, 1.90], [1.07, -1.03, 2.02]], [0.09, 0.15, 0.10, 0.025]),  # the open hand
            _limb([[1.19, -1.0, 1.62], [1.02, -1.04, 1.70], [0.92, -1.05, 1.82]], [0.07, 0.05, 0.025])]  # its thumb
    return [torso, *arms, *[spin(p) for p in (head, nose, lips, hair)]], [spin(p) for p in (band, *cups)]


def host(at=(0, 0, 0), scale=1.0, turn=-62.0) -> m.Group:
    body, phones = host_parts(turn)
    move = lambda parts: [(V * scale + np.asarray(at, float), F) for V, F in parts]
    return m.Group(solid(move(body), "#050609", roughness=0.9, reflectance=0.12),
                   solid(move(phones), "#10131C", metallic=0.7, roughness=0.3))


def crowd(spots, color="#05070F", seed=9) -> m.MeshMobject:
    """Standing figures as flat-dark shapes: the people nobody interviews. spots = (x, y, z, scale)."""
    rng = np.random.default_rng([SEED, seed])
    parts = []
    for x, y, z, k in spots:
        lean = rng.normal(0, 0.05)
        body = _stack([(0.0, 0.50, 0.3, 0), (0.9, 0.46, 0.3, 0), (1.55, 0.70, 0.32, 0), (1.85, 0.62, 0.28, 0),
                       (2.02, 0.24, 0.2, 0), (2.2, 0.17, 0.18, 0)], n=18)
        head = _stack([(2.12, 0.08, 0.1, 0), (2.25, 0.25, 0.28, 0), (2.5, 0.33, 0.35, 0), (2.75, 0.30, 0.32, 0), (2.9, 0.05, 0.05, 0)], n=18)
        for V, F in (body, head):
            V = V.copy()
            V[:, 0] += lean * V[:, 2]
            parts.append((V * k + [x, y, z], F))
    return unlit(parts, color)
