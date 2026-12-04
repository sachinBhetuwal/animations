"""World geometry for newton-moon: the orchard (tree, apple, ground, hills, farmhouse, night sky,
Moon disc) and space (textured Earth with clouds, cratered Moon, star field, Newton's mountain,
stone trajectories). Look values come from look.LOOK.extra. Units: orchard 1 = 1 m; space is
stylised (Earth R = 1.6, Moon at 8.8): never presented as to scale.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np

from look import LOOK

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "assets" / "media"
CACHE = HERE / "build" / "cache"
X = LOOK.extra
O, S = X["orchard"], X["space"]
Q = LOOK.q


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def mat(world: dict, name: str):
    return m.Material(**world["materials"][name])


def mesh(V, F, C, material=None, opacity=1.0):
    """Vertex-coloured mesh; lit (PBR) when a material is given, else unlit (emissive look)."""
    C = np.asarray(C, float)
    if C.shape[1] == 3:
        C = np.c_[C, np.full(len(C), opacity)]
    mob = m.MeshMobject(np.asarray(V, float), np.asarray(F, np.int64), vertex_colors=C,
                        shade_in_3d=material is not None)
    if material is not None:
        mob.set_material(material)
    return mob


def _grid_faces(nu, nv, wrap_u=True):
    """Faces of a (nu(+1) × nv) vertex grid, index = i * nv + j."""
    F = []
    iu = nu if wrap_u else nu - 1
    for i in range(iu):
        i2 = (i + 1) % nu
        for j in range(nv - 1):
            a, b, c, d = i * nv + j, i2 * nv + j, i2 * nv + j + 1, i * nv + j + 1
            F += [[a, b, c], [a, c, d]]
    return np.array(F, np.int64)


def _noise3(P, freq, seed, octaves=3):
    """Cheap smooth 3D value noise (sum of random sinusoids): deterministic, vectorised."""
    rng = np.random.default_rng(seed)
    out = np.zeros(len(P))
    amp = 1.0
    for o in range(octaves):
        for _ in range(6):
            k = rng.normal(size=3)
            k *= freq * (2 ** o) / np.linalg.norm(k)
            out += amp * np.sin(P @ k + rng.uniform(0, 2 * np.pi))
        amp *= 0.5
    return out / 6


def uv_sphere(center, r, n=(64, 32), color=None, disp=None):
    """Sphere mesh data: V, F, normals N. disp(N) -> radial scale; color(N) -> (n,3)."""
    nu, nv = n
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(-np.pi / 2, np.pi / 2, nv)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    N = np.stack([np.cos(Vv) * np.cos(U), np.cos(Vv) * np.sin(U), np.sin(Vv)], -1).reshape(-1, 3)
    s = disp(N) if disp is not None else 1.0
    V = np.asarray(center, float) + N * (r * np.asarray(s).reshape(-1, 1) if np.ndim(s) else r * s)
    return V, _grid_faces(nu, nv), N


# ── glowing lines (unlit + bloom) ────────────────────────────────────────────────────────
def tube(points, color, radius: float = 0.03, sides: int = 10, opacity: float = 1.0):
    p = np.asarray(points, float)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]
    p = p[keep]
    if len(p) < 2:
        p = np.array([p[0], p[0] + [0, 0, 1e-4]])
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    nrm = np.cross(tan, ref); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    bi = np.cross(tan, nrm)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = (np.cos(ang)[None, :, None] * nrm[:, None] + np.sin(ang)[None, :, None] * bi[:, None]) * radius
    V = (p[:, None] + ring).reshape(-1, 3)
    F = []
    for i in range(len(p) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            F += [[a, b, b + sides], [a, b + sides, a + sides]]
    return mesh(V, F, np.tile(_rgb(color), (len(V), 1)), opacity=opacity)


def dashed(points, color, radius=0.03, dash=0.25, gap=0.18, opacity=1.0):
    """A dashed glowing tube along a polyline (dash/gap in scene units of arc length)."""
    p = np.asarray(points, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    out, t = m.Group(), 0.0
    while t < s[-1]:
        a, b = t, min(t + dash, s[-1])
        ss = np.linspace(a, b, 6)
        q = np.stack([np.interp(ss, s, p[:, k]) for k in range(3)], 1)
        out.add(tube(q, color, radius, opacity=opacity))
        t += dash + gap
    return out


def arrow3d(start, end, color, radius=0.035, head=0.16, head_r=0.08, opacity=1.0):
    s, e = np.asarray(start, float), np.asarray(end, float)
    d = e - s
    d /= np.linalg.norm(d)
    shaft = tube([s, e - d * head * 0.9], color, radius, opacity=opacity)
    ref = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, ref); u /= np.linalg.norm(u); v = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    base = e - d * head
    Vc = [e] + [base + head_r * (np.cos(t) * u + np.sin(t) * v) for t in ang] + [base]
    F = [[0, 1 + k, 1 + (k + 1) % 16] for k in range(16)] + [[17, 1 + (k + 1) % 16, 1 + k] for k in range(16)]
    return m.Group(shaft, mesh(Vc, F, np.tile(_rgb(color), (len(Vc), 1)), opacity=opacity))


# ── night sky (orchard) ──────────────────────────────────────────────────────────────────
def moon_dir():
    a, e = np.radians(O["moon_az"]), np.radians(O["moon_el"])
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def _stars(radius, n, el_min, seed, center=(0, 0, 0), size=0.0022, bright=1.0):
    rng = np.random.default_rng(seed)
    th = rng.uniform(0, 2 * np.pi, n)
    ph = np.arcsin(rng.uniform(np.sin(np.radians(el_min)), 1, n))
    sz = radius * size * rng.uniform(0.5, 1.5, n)
    cen = np.stack([np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph)], -1) * radius * 0.98
    cen = cen + np.asarray(center)
    rel = cen - np.asarray(center)
    t1 = np.cross(rel, [0.3, 0.2, 1.0]); t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-9
    t2 = np.cross(rel, t1); t2 /= np.linalg.norm(t2, axis=1, keepdims=True) + 1e-9
    q = np.stack([cen - sz[:, None] * t1, cen - sz[:, None] * t2, cen + sz[:, None] * t1, cen + sz[:, None] * t2], 1)
    V = q.reshape(-1, 3)
    s = np.arange(n) * 4
    F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1),
                        np.stack([s, s + 2, s + 1], 1), np.stack([s, s + 3, s + 2], 1)])
    br = (0.55 + 0.45 * rng.uniform(0, 1, n) ** 3) * bright
    tint = rng.uniform(-0.08, 0.08, n)
    C = np.stack([br * (1 + tint), br, br * (1 - tint) * 1.05], 1).clip(0, 1)
    return mesh(V, F, np.repeat(C, 4, 0))


def night_sky(radius: float = 160.0, stars: int = 1400):
    """Gradient dome: deep zenith -> blue -> pale moonlit horizon; a soft glow around the Moon."""
    sk = O["sky"]
    stops = [(-90, sk["below"]), (-2, sk["below"]), (0, sk["horizon"]), (8, sk["glow"]), (26, sk["mid"]),
             (90, sk["zenith"])]
    el = np.array([s[0] for s in stops], float)
    cs = np.array([_rgb(s[1]) for s in stops])
    nu = 128
    vs = np.radians(np.concatenate([np.linspace(-90, -3, 8), np.linspace(-2, 40, 50), np.linspace(42, 90, 16)]))
    us = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    U_, V_ = np.meshgrid(us, vs, indexing="ij")
    D = np.stack([np.cos(V_) * np.cos(U_), np.cos(V_) * np.sin(U_), np.sin(V_)], -1).reshape(-1, 3)
    deg = np.degrees(V_).ravel()
    col = np.stack([np.interp(deg, el, cs[:, c]) for c in range(3)], -1)
    md = moon_dir()
    cosang = D @ md
    glow = np.exp(-(1 - cosang) / 0.012) * 0.55 + np.exp(-(1 - cosang) / 0.08) * 0.22
    col = np.clip(col + glow[:, None] * (_rgb(sk["moonglow"]) - col), 0, 1)
    dome = mesh(D * radius, _grid_faces(nu, len(vs)), col)
    # fewer stars near the Moon (its glare)
    return m.Group(dome, _stars(radius, stars, 10, 3, size=0.0011, bright=0.9))


def moon_disc(radius: float = 150.0, size: float = 7.0):
    """The Moon in the orchard sky: unlit disc with soft maria, a halo, facing the origin."""
    d = moon_dir()
    u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(u, d)
    rr = np.linspace(0, 1, 18)
    aa = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    Rr, Aa = np.meshgrid(rr, aa, indexing="ij")
    x, y = (Rr * np.cos(Aa)).ravel(), (Rr * np.sin(Aa)).ravel()
    c = d * (radius - 0.5)
    V = c + size * (x[:, None] * u + y[:, None] * v)
    P3 = np.c_[x, y, np.sqrt(np.clip(1 - x * x - y * y, 0, 1))]
    maria = np.clip(_noise3(P3, 1.8, 41, 3) * 2.0 + 0.05, 0, 1)
    base, dark = _rgb("#E6DFCB"), _rgb("#8F8B80")
    limb = 0.78 + 0.22 * P3[:, 2]
    C = (base * (1 - 0.6 * maria[:, None]) + dark * 0.6 * maria[:, None]) * limb[:, None] * 1.0
    F = []
    na = len(aa)
    for i in range(len(rr) - 1):
        for k in range(na):
            a, b = i * na + k, i * na + (k + 1) % na
            F += [[a, b, b + na], [a, b + na, a + na]]
    disc = mesh(V, F, C.clip(0, 1))
    # halo
    hr = np.r_[1.0, 1.6, 3.2]
    Vh, Ch = [], []
    for k, r in enumerate(hr):
        Vh.append(c + d * 0.3 + size * r * (np.cos(aa)[:, None] * u + np.sin(aa)[:, None] * v))
        Ch.append(np.tile(np.r_[_rgb(O["sky"]["moonglow"]), [0.45, 0.18, 0.0][k]], (na, 1)))
    Fh = []
    for i in range(2):
        for k in range(na):
            a, b = i * na + k, i * na + (k + 1) % na
            Fh += [[a, b, b + na], [a, b + na, a + na]]
    halo = mesh(np.concatenate(Vh), Fh, np.concatenate(Ch))
    return m.Group(halo, disc)


# ── orchard ground, hills, farmhouse ─────────────────────────────────────────────────────
def ground(radius: float = 140.0):
    """Lit grass near the tree (noisy tones), fading to dark hazy far ground."""
    rs = np.r_[0, np.geomspace(0.5, radius, 40)]
    aa = np.linspace(0, 2 * np.pi, 120, endpoint=False)
    Rr, Aa = np.meshgrid(rs, aa, indexing="ij")
    V = np.stack([Rr * np.cos(Aa), Rr * np.sin(Aa), np.zeros_like(Rr)], -1).reshape(-1, 3)
    n = _noise3(V * [1, 1, 0], 0.6, 5, 3)
    near, far = _rgb(O["grass"]), _rgb(O["grass_far"])
    k = np.clip(Rr.ravel() / 40, 0, 1)[:, None]
    hz = _rgb(O["sky"]["horizon"]) * 0.35 + _rgb(O["sky"]["below"]) * 0.65
    C = near * (1 - k) + far * k
    C *= (1 + 0.18 * n)[:, None]
    kh = np.clip((Rr.ravel() - 50) / 90, 0, 1)[:, None] ** 1.5
    C = C * (1 - kh) + hz * kh
    na = len(aa)
    F = []
    for i in range(len(rs) - 1):
        for j in range(na):
            a, b = i * na + j, i * na + (j + 1) % na
            F += [[a, a + na, b + na], [a, b + na, b]]
    return mesh(V, F, C.clip(0, 1), material=mat(O, "grass"))


def hills(r0=55.0, r1=95.0, seed=9):
    """A ring of soft dark hills on the horizon, hazed (unlit silhouettes)."""
    aa = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    rng = np.random.default_rng(seed)
    h = np.zeros_like(aa)
    for k, a in ((2, 3.0), (3, 2.2), (5, 1.4), (9, 0.7), (17, 0.35)):
        h += a * np.sin(k * aa + rng.uniform(0, 2 * np.pi))
    h = 3.5 + np.clip(h, -3, None)
    rr = r0 + (r1 - r0) * (0.5 + 0.5 * np.sin(3 * aa + 1.0))
    V = np.concatenate([np.c_[rr * np.cos(aa), rr * np.sin(aa), np.full_like(aa, -0.2)],
                        np.c_[rr * np.cos(aa), rr * np.sin(aa), h]])
    n = len(aa)
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [[i, j, j + n], [i, j + n, i + n], [i, j + n, j], [i, i + n, j + n]]
    base = _rgb(O["hills"])
    hz = _rgb(O["sky"]["horizon"])
    C = np.concatenate([np.tile(base * 0.8 + hz * 0.2, (n, 1)), np.tile(base * 0.6 + hz * 0.4, (n, 1))])
    return mesh(V, F, C)


def _box(c, size):
    x, y, z = np.asarray(c, float)
    w, d, h = size
    V = np.array([[x - w / 2, y - d / 2, z], [x + w / 2, y - d / 2, z], [x + w / 2, y + d / 2, z], [x - w / 2, y + d / 2, z],
                  [x - w / 2, y - d / 2, z + h], [x + w / 2, y - d / 2, z + h], [x + w / 2, y + d / 2, z + h], [x - w / 2, y + d / 2, z + h]])
    F = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]
    return V, F


HOUSE = (13.0, 36.0, 0.0)  # on the horizon right of the tree in the hook's view


def farmhouse(pos=HOUSE, yaw=-0.45):
    """A small stone farmhouse with a gabled roof and two warm lit windows (they motivate the
    warm rim light)."""
    Vw, Fw = _box((0, 0, 0), (7.0, 4.5, 3.6))
    roof_V = np.array([[-3.8, -2.7, 3.6], [3.8, -2.7, 3.6], [3.8, 2.7, 3.6], [-3.8, 2.7, 3.6], [-3.8, 0, 5.8], [3.8, 0, 5.8]])
    roof_F = [[0, 1, 5], [0, 5, 4], [2, 3, 4], [2, 4, 5], [0, 4, 3], [1, 2, 5]]
    Rz = np.array([[np.cos(yaw), -np.sin(yaw), 0], [np.sin(yaw), np.cos(yaw), 0], [0, 0, 1]])
    place = lambda V: np.asarray(V, float) @ Rz.T + np.asarray(pos)
    walls = mesh(place(Vw), Fw, np.tile(_rgb("#5B5A55"), (8, 1)), material=m.Material(metallic=0, roughness=0.95, reflectance=0.3))
    roof = mesh(place(roof_V), roof_F, np.tile(_rgb("#2B2522"), (6, 1)), material=m.Material(metallic=0, roughness=0.9, reflectance=0.3))
    wins = m.Group()
    for x0 in (-2.0, 1.2):
        Vq = np.array([[x0, -2.27, 1.2], [x0 + 0.9, -2.27, 1.2], [x0 + 0.9, -2.27, 2.3], [x0, -2.27, 2.3]])
        wins.add(mesh(place(Vq), [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], np.tile(_rgb(O["house_glow"]) * 1.0, (4, 1))))
    chimney_V, chimney_F = _box((2.4, 1.0, 4.2), (0.6, 0.6, 1.8))
    chim = mesh(place(chimney_V), chimney_F, np.tile(_rgb("#4A4844"), (8, 1)), material=m.Material(metallic=0, roughness=0.95, reflectance=0.3))
    return m.Group(walls, roof, chim, wins)


# ── the tree and the apple ───────────────────────────────────────────────────────────────
TREE_TOP = 4.3  # canopy top (m)
HERO_APPLE = np.array([0.95, -0.75, 2.2])  # hangs under the canopy, camera side
APPLE_R = 0.075  # a big apple (15 cm): readable on a phone at orchard distances


def _branch(p0, p1, r0, r1, sides=10, bend=0.0, seed=0):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, 9)[:, None]
    mid = (np.asarray(p0) + np.asarray(p1)) / 2 + rng.normal(size=3) * bend
    P = (1 - t) ** 2 * np.asarray(p0) + 2 * (1 - t) * t * mid + t ** 2 * np.asarray(p1)
    tan = np.gradient(P, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    nrm = np.cross(tan, ref); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    bi = np.cross(tan, nrm)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rad = (r0 + (r1 - r0) * t)
    ring = (np.cos(ang)[None, :, None] * nrm[:, None] + np.sin(ang)[None, :, None] * bi[:, None]) * rad[:, :, None]
    V = (P[:, None] + ring).reshape(-1, 3)
    F = []
    for i in range(len(P) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            F += [[a, b, b + sides], [a, b + sides, a + sides]]
    n = _noise3(V * 6, 1.0, seed + 3, 2)
    C = _rgb(O["bark"])[None] * (0.85 + 0.25 * n)[:, None]
    return V, F, C


def tree(seed=4, apples=16):
    """An old apple tree: bent trunk, five limbs, a lumpy canopy of leaf clusters (noise-displaced
    spheres, lit, darker inside), small apples on the canopy's outer shell."""
    rng = np.random.default_rng(seed)
    parts = []
    trunk = _branch([0, 0, -0.05], [0.12, 0.05, 1.8], 0.2, 0.13, bend=0.08, seed=seed)
    parts.append(trunk)
    tips = []
    for k in range(5):
        a = 2 * np.pi * k / 5 + rng.uniform(-0.3, 0.3)
        tip = np.array([1.3 * np.cos(a), 1.3 * np.sin(a), 2.6 + rng.uniform(-0.2, 0.4)])
        parts.append(_branch([0.12, 0.05, 1.7], tip, 0.1, 0.04, bend=0.15, seed=seed + k + 1))
        tips.append(tip)
    Vs, Fs, Cs, off = [], [], [], 0
    for V, F, C in parts:
        Vs.append(V); Fs.append(np.asarray(F) + off); Cs.append(C); off += len(V)
    wood = mesh(np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Cs), material=mat(O, "bark"))
    # canopy clusters
    centers = [np.array([0.1, 0.0, 3.2])] + [t + [0, 0, 0.3] for t in tips]
    for k in range(22):  # many small clusters: a leafy, broken outline instead of five blobs
        a = rng.uniform(0, 2 * np.pi)
        rad = rng.uniform(0.5, 1.55)
        z = 2.55 + rng.uniform(0, 1.5) * (1 - 0.35 * rad / 1.55)
        centers.append(np.array([rad * np.cos(a), rad * np.sin(a), z]))
    leaf, lit = _rgb(O["leaf"]), _rgb(O["leaf_lit"])
    Vs, Fs, Cs, off = [], [], [], 0
    for i, c in enumerate(centers):
        r = 0.9 if i == 0 else rng.uniform(0.38, 0.6)
        V, F, N = uv_sphere(c, r, (36, 18), disp=lambda N, i=i: 1 + 0.13 * _noise3(N, 3.5, 100 + i, 2)
                            + 0.07 * _noise3(N, 16.0, 150 + i, 1))
        hgt = np.clip((V[:, 2] - 2.2) / 2.2, 0, 1)
        n = _noise3(V * 5, 1.0, 200 + i, 2)
        C = leaf * (1 - 0.6 * hgt[:, None]) + lit * 0.6 * hgt[:, None]
        C = C * (0.8 + 0.35 * n)[:, None]
        Vs.append(V); Fs.append(F + off); Cs.append(C); off += len(V)
    canopy = mesh(np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Cs).clip(0, 1), material=mat(O, "leaf"))
    fruit = m.Group()
    for k in range(apples):
        c = centers[1 + k % (len(centers) - 1)]
        d = rng.normal(size=3); d[2] = -abs(d[2]) * 0.5; d /= np.linalg.norm(d)
        fruit.add(apple(c + d * 0.55, r=APPLE_R))
    return m.Group(wood, canopy, fruit)


def apple(pos, r=0.05, stem=True):
    """A waxy red apple: squashed sphere with a top dimple, a hint of yellow, a stem."""
    def disp(N):
        return 1 - 0.12 * np.exp(-((1 - N[:, 2]) / 0.08)) - 0.06 * np.exp(-((1 + N[:, 2]) / 0.1))
    V, F, N = uv_sphere(pos, r, (32, 18), disp=disp)
    V[:, 2] = pos[2] + (V[:, 2] - pos[2]) * 0.9
    red, yel = _rgb(Q("apple")), _rgb("#E8B04A")
    n = _noise3(N, 3.0, 7, 2)
    k = np.clip(0.25 + 0.3 * n - 0.3 * N[:, 0], 0, 0.6)[:, None]
    C = red * (1 - k) + yel * k
    body = mesh(V, F, C, material=mat(O, "apple"))
    g = m.Group(body)
    if stem:
        g.add(mesh(*_branch(np.asarray(pos) + [0, 0, r * 0.75], np.asarray(pos) + [0.01, 0, r * 1.6], 0.006, 0.004, sides=6, seed=1),
                   material=mat(O, "bark")))
    return g


# ── space ────────────────────────────────────────────────────────────────────────────────
def star_field(radius=220.0, n=7000):
    """Dense stars plus a faint Milky Way band (unlit dome)."""
    nu, nv = 96, 48
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(-np.pi / 2, np.pi / 2, nv)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    D = np.stack([np.cos(Vv) * np.cos(U), np.cos(Vv) * np.sin(U), np.sin(Vv)], -1).reshape(-1, 3)
    axis = np.array([0.3, -0.5, 0.81]); axis /= np.linalg.norm(axis)
    band = np.exp(-(D @ axis) ** 2 / 0.02) * (0.6 + 0.4 * _noise3(D, 3.0, 12, 3))
    base = _rgb("#03050C")
    C = base + band[:, None] * _rgb("#1B2140") * 0.9
    dome = mesh(D * radius, _grid_faces(nu, nv), C.clip(0, 1))
    rng = np.random.default_rng(2)
    stars = _stars(radius, n, -90, 21, size=0.0007, bright=0.85)
    return m.Group(dome, stars)


LON0 = 0.0


@lru_cache(None)
def _countries():
    gj = json.loads((MEDIA / "ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))
    rings = []
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            if len(poly[0]) >= 3:
                rings.append(np.asarray(poly[0], float))
    return rings


def earth_texture(w=2048, h=1024):
    """Our own satellite-ish Earth: deep sea with lighter shelves, land green by latitude with
    desert belts and polar ice, a little noise. (h, w, 4) uint8."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "earth_tex_v1.png"
    from PIL import Image, ImageDraw
    if f.exists():
        t = np.array(Image.open(f).convert("RGBA"))
        t.flags.writeable = False
        return t
    from scipy.ndimage import gaussian_filter
    S2 = 2
    W2, H2 = w * S2, h * S2
    img = Image.new("L", (W2, H2), 0)
    d = ImageDraw.Draw(img)
    for r in _countries():
        x = ((r[:, 0] + 180) % 360) / 360 * W2
        x = np.degrees(np.unwrap(np.radians(x / W2 * 360))) / 360 * W2
        y = (90 - r[:, 1]) / 180 * H2
        for s in (-W2, 0, W2):
            d.polygon([(a + s, b) for a, b in zip(x, y)], fill=255)
    land = np.asarray(img.resize((w, h), Image.LANCZOS), float) / 255
    lat = np.linspace(90, -90, h)[:, None] * np.ones((1, w))
    rng = np.random.default_rng(3)
    n = gaussian_filter(rng.standard_normal((h, w)), 6); n /= np.abs(n).max()
    n2 = gaussian_filter(rng.standard_normal((h, w)), 1.5); n2 /= np.abs(n2).max()
    near = np.clip(gaussian_filter(land, 6) * 2.5, 0, 1)
    sea = _rgb(S["sea"]) * (1 - near[..., None] * 0.6) + _rgb(S["shelf"]) * near[..., None] * 0.6
    sea *= (1 + 0.05 * n)[..., None]
    desert = np.exp(-((np.abs(lat) - 24) / 9) ** 2) * np.clip(0.6 + 0.8 * n, 0, 1)
    green = _rgb(S["land"]) * (1 + 0.12 * n2)[..., None]
    ground = green * (1 - desert[..., None]) + _rgb(S["desert"]) * desert[..., None]
    ice = np.clip((np.abs(lat) - 66) / 6, 0, 1)[..., None]
    ground = ground * (1 - ice) + _rgb(S["ice"]) * ice
    rgb = sea * (1 - land[..., None]) + ground * land[..., None]
    polar_sea = np.clip((np.abs(lat) - 78) / 5, 0, 1)[..., None]
    rgb = rgb * (1 - polar_sea) + _rgb(S["ice"]) * polar_sea
    out = np.dstack([np.clip(rgb, 0, 1) * 255, np.full((h, w), 255)]).astype(np.uint8)
    Image.fromarray(out).save(f)
    out.flags.writeable = False
    return out


def cloud_texture(w=1024, h=512):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "cloud_tex_v2.png"
    from PIL import Image
    if f.exists():
        t = np.array(Image.open(f).convert("RGBA")); t.flags.writeable = False
        return t
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(8)
    a = sum(gaussian_filter(rng.standard_normal((h, w)), s, mode="wrap") * s ** 1.1 for s in (4, 9, 18, 36))
    a = (a - a.mean()) / a.std()
    lat = np.linspace(90, -90, h)[:, None]
    belt = 0.35 + 0.25 * np.cos(np.radians(lat) * 6) ** 2
    alpha = np.clip((a - 0.5) * 0.8, 0, 1) ** 0.8 * belt * S["cloud_alpha"] * 2
    out = np.dstack([np.full((h, w, 3), 255), np.clip(alpha, 0, 1) * 255]).astype(np.uint8)
    Image.fromarray(out).save(f)
    out.flags.writeable = False
    return out


def _tex_sphere(center, r, texture, n=(160, 80), lon0=LON0, material=None, opacity=1.0):
    nu, nv = n
    lo = np.linspace(-180, 180, nu + 1)
    la = np.linspace(-90, 90, nv + 1)
    LO, LA = np.meshgrid(lo, la, indexing="ij")
    a, b = np.radians(LO + lon0), np.radians(LA)
    V = np.asarray(center) + r * np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], -1).reshape(-1, 3)
    uv = np.c_[((LO.ravel() + 180) / 360), (90 - LA.ravel()) / 180]
    F = _grid_faces(nu + 1, nv + 1, wrap_u=False)
    mob = m.MeshMobject(V, F, uvs=uv, texture=texture, shade_in_3d=material is not None)
    if material is not None:
        mob.set_material(material)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def earth(center=(0, 0, 0), lon0=-20.0, clouds=True):
    """Lit Earth: textured globe + a cloud shell (both lit by the Sun: day/night edge)."""
    R = S["R"]
    g = m.Group(_tex_sphere(center, R, earth_texture(), lon0=lon0, material=mat(S, "earth")))
    if clouds:
        g.add(_tex_sphere(center, R * 1.012, cloud_texture(), n=(120, 60), lon0=lon0 + 37,
                          material=m.Material(metallic=0, roughness=0.9, reflectance=0.4)))
    return g


def atmosphere_ring(center, view_dir, color=None, opacity=0.5):
    """A soft glowing limb around the Earth: an unlit annulus facing the camera (computed per
    shot: no billboards in 0.1.1), opaque-ish at the limb, fading outward."""
    R = S["R"]
    d = np.asarray(view_dir, float); d /= np.linalg.norm(d)
    u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(d, u)
    aa = np.linspace(0, 2 * np.pi, 180, endpoint=False)
    rs = R * np.array([0.995, 1.012, 1.035, 1.07])
    al = np.array([0.0, 1.0, 0.45, 0.0]) * opacity
    c = np.asarray(center) + d * 0.0
    V = np.concatenate([c + r * (np.cos(aa)[:, None] * u + np.sin(aa)[:, None] * v) for r in rs])
    C = np.concatenate([np.tile(np.r_[_rgb(color or S["atmo"]), a], (len(aa), 1)) for a in al])
    na = len(aa)
    F = []
    for i in range(len(rs) - 1):
        for k in range(na):
            a, b = i * na + k, i * na + (k + 1) % na
            F += [[a, b, b + na], [a, b + na, a + na], [a, b + na, b], [a, a + na, b + na]]
    return mesh(V, F, C)


def moon_globe(center, r=None):
    """Grey cratered Moon: maria (dark noise patches) and crater rings baked into vertex colours."""
    r = r or S["moon_r"]
    V, F, N = uv_sphere(center, r, (96, 48))
    maria = np.clip(_noise3(N, 1.6, 31, 3) * 1.6 - 0.1, 0, 1)
    rng = np.random.default_rng(17)
    crat = np.zeros(len(N))
    for _ in range(70):
        c = rng.normal(size=3); c /= np.linalg.norm(c)
        size = rng.uniform(0.04, 0.22) ** 1.3
        dist = np.arccos(np.clip(N @ c, -1, 1))
        crat += -0.35 * np.exp(-(dist / size) ** 2) + 0.45 * np.exp(-((dist - size) / (size * 0.25)) ** 2)
    base, dark = _rgb(S["moon_base"]), _rgb(S["moon_dark"])
    C = base * (1 - 0.5 * maria[:, None]) + dark * 0.5 * maria[:, None]
    C = C * (1 + 0.12 * crat + 0.05 * _noise3(N, 12, 9, 2))[:, None]
    return mesh(V, F, C.clip(0, 1), material=mat(S, "moon"))


def mountain(center=(0, 0, 0), h=0.55, base=0.42):
    """Newton's thought-experiment mountain on top of the Earth (exaggerated on purpose):
    a rocky lit cone with a snow cap, standing on the north pole (+z)."""
    R = S["R"]
    nu, nv = 72, 18
    aa = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    t = np.linspace(0, 1, nv)
    A, T = np.meshgrid(aa, t, indexing="ij")
    prof = np.maximum((1 - T) ** 1.4, 0.16)  # a small flat summit for the cannon
    rr = base * prof * (1 + 0.12 * np.sin(5 * A) * (1 - T) + 0.06 * np.sin(11 * A + 2))
    ang = rr / R
    z = (R - 0.04) + h * T
    V = np.stack([np.sin(ang) * np.cos(A) * z, np.sin(ang) * np.sin(A) * z, np.cos(ang) * z], -1).reshape(-1, 3)
    V += np.asarray(center)
    rock, snow = _rgb("#9A8E7E"), _rgb("#F0F2F5")
    s = np.clip((T.ravel() - 0.72) / 0.1, 0, 1)[:, None]
    n = _noise3(V * 8, 1.0, 4, 2)
    C = rock * (0.85 + 0.25 * n)[:, None] * (1 - s) + snow * s
    return mesh(V, _grid_faces(nu, nv), C.clip(0, 1), material=mat(S, "mountain"))


def summit(center=(0, 0, 0), h=0.55):
    return np.asarray(center, float) + np.array([0, 0, S["R"] - 0.04 + h])


def throw_path(v_frac, center=(0, 0, 0), h=0.55, direction=(1.0, 0.0, 0.0), turns=1.0, n=900, start=None):
    """The stone's path from the summit, thrown horizontally at v_frac × circular speed, under an
    inverse-square pull toward the Earth's centre. Stops when it hits the ground (r < R) or after
    `turns` revolutions. Returns (k,3) points."""
    c = np.asarray(center, float)
    p0 = (summit(center, h) if start is None else np.asarray(start, float)) - c
    r0 = np.linalg.norm(p0)
    GM = 1.0
    v = v_frac * np.sqrt(GM / r0) * np.asarray(direction, float)
    p = p0.copy()
    T = 2 * np.pi * np.sqrt(r0 ** 3 / GM)
    dt = T * turns / n
    pts = [p.copy()]
    ang = 0.0
    for _ in range(n):
        a = -GM * p / np.linalg.norm(p) ** 3
        v = v + a * dt * 0.5
        p_new = p + v * dt
        a2 = -GM * p_new / np.linalg.norm(p_new) ** 3
        v = v + a2 * dt * 0.5
        ang += np.arccos(np.clip(p @ p_new / np.linalg.norm(p) / np.linalg.norm(p_new), -1, 1))
        p = p_new
        if np.linalg.norm(p) < S["R"] * 1.002:
            pts.append(p / np.linalg.norm(p) * S["R"] * 1.002)
            break
        pts.append(p.copy())
        if ang >= 2 * np.pi * turns:
            break
    return np.array(pts) + c


CANNON_LEN = 0.26  # barrel length (stylised: the mountain is exaggerated too)


def cannon(center=(0, 0, 0), h=0.55, recoil=0.0, s=1.8):
    """An iron cannon on a wooden carriage at the summit, barrel level, aimed +x (the throw
    direction). recoil shifts it back along -x. Returns (group, muzzle point)."""
    base = summit(center, h) + np.array([-recoil - 0.04, 0, 0.0])
    axis_z = base[2] + 0.07
    iron, wood = _rgb("#2E3136"), _rgb("#6B4A2F")
    metal = m.Material(metallic=0.2, roughness=0.6, reflectance=0.35)  # high metallic blew a giant bloom under the space sun
    timber = m.Material(metallic=0.0, roughness=0.85, reflectance=0.35)
    g = m.Group()
    # barrel: tapered tube with a breech knob and a muzzle ring
    x0, x1 = base[0] - 0.08, base[0] - 0.08 + CANNON_LEN
    V, F, C = _branch([x0, base[1], axis_z], [x1, base[1], axis_z], 0.042, 0.03, sides=24, seed=2)
    g.add(mesh(V, F, np.tile(iron, (len(V), 1)), material=metal))
    for (x, r) in ((x1 - 0.008, 0.036), (x0 + 0.01, 0.047)):
        Vr, Fr, _ = uv_sphere([x, base[1], axis_z], r, (24, 12))
        Vr[:, 0] = x + (Vr[:, 0] - x) * 0.35
        g.add(mesh(Vr, Fr, np.tile(iron, (len(Vr), 1)), material=metal))
    Vk, Fk, _ = uv_sphere([x0 - 0.035, base[1], axis_z], 0.022, (16, 8))
    g.add(mesh(Vk, Fk, np.tile(iron, (len(Vk), 1)), material=metal))
    # carriage block and two wheels
    Vb, Fb = _box((base[0] - 0.02, base[1], base[2] - 0.01), (0.2, 0.09, 0.06))
    g.add(mesh(Vb, Fb, np.tile(wood, (8, 1)), material=timber))
    for side in (-1, 1):
        for xw in (base[0] - 0.08, base[0] + 0.05):
            # a short solid cylinder (separate vertices per face: a double-sided disc sharing
            # vertices gave zero normals -> NaN shading -> a frame-filling bloom)
            yw = base[1] + side * 0.058
            V, F, C = _branch([xw, yw - 0.008, base[2] + 0.035], [xw, yw + 0.008, base[2] + 0.035], 0.04, 0.04, sides=28, seed=5)
            g.add(mesh(V, F, np.tile(wood * 0.8, (len(V), 1)), material=timber))
    pivot = summit(center, h)
    g.scale(s, about_point=pivot)  # stylised size, like the mountain
    return g, pivot + (np.array([x1 + 0.01, base[1], axis_z]) - pivot) * s


def muzzle_flash(muzzle, size=1.0, seed=1):
    """Unlit starburst at the muzzle, thrown forward (+x): a hot core + 9 tapering spikes."""
    rng = np.random.default_rng(seed)
    g = m.Group()
    V, F, _ = uv_sphere(np.asarray(muzzle) + [0.02 * size, 0, 0], 0.03 * size, (16, 8))
    g.add(mesh(V, F, np.tile(_rgb("#FFF2C2"), (len(V), 1))))
    for k in range(9):
        d = np.array([1.0, rng.uniform(-0.7, 0.7), rng.uniform(-0.7, 0.7)])
        d /= np.linalg.norm(d)
        L = rng.uniform(0.08, 0.2) * size * (1.6 if k == 0 else 1.0)
        if k == 0:
            d = np.array([1.0, 0, 0])
        V, F, C = _branch(muzzle, np.asarray(muzzle) + d * L, 0.014 * size, 0.001, sides=8, seed=k)
        col = "#FFC66B" if k % 2 else "#FF8A2D"
        g.add(mesh(V, F, np.tile(_rgb(col), (len(V), 1))))
    return g

def smoke(muzzle, n=7, spread=0.18, seed=3, opacity=0.4):
    """A puff of grey smoke balls drifting forward/up from the muzzle (lit, translucent)."""
    rng = np.random.default_rng(seed)
    g = m.Group()
    for k in range(n):
        c = np.asarray(muzzle) + [rng.uniform(0, spread * 1.6), rng.uniform(-spread, spread) * 0.5, rng.uniform(0, spread)]
        V, F, N = uv_sphere(c, rng.uniform(0.035, 0.075), (18, 10), disp=lambda N, k=k: 1 + 0.15 * _noise3(N, 3, k, 1))
        mob = mesh(V, F, np.tile(_rgb("#6E727A"), (len(V), 1)), material=m.Material(metallic=0, roughness=1.0, reflectance=0.2))
        mob.set_opacity(opacity)
        g.add(mob)
    return g


def cannonball(pos, r=0.032):
    V, F, N = uv_sphere(pos, r, (24, 12))
    return mesh(V, F, np.tile(_rgb("#26282C"), (len(V), 1)), material=m.Material(metallic=0.2, roughness=0.6, reflectance=0.35))


def stone(pos, r=0.045):
    V, F, N = uv_sphere(pos, r, (20, 12), disp=lambda N: 1 + 0.15 * _noise3(N, 2.5, 3, 2))
    return mesh(V, F, np.tile(_rgb("#CFC6B6"), (len(V), 1)), material=mat(S, "stone"))
