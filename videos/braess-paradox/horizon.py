"""What a low camera sees past the model: a morning sky wall and hazed country (or a hazed
skyline) running out to it. Only added to shots that look at the horizon, and only on the side
the camera faces, away from the sun."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np

import shapes as G
import town

R = 34.0
HORIZON, MID, TOP = "#F2D9B8", "#A9CDEB", "#5A8FD0"


def sky(look_az: float, spread: float = 82.0, radius: float = R, centre=(0.0, 0.0), seed: int = 7) -> m.MeshMobject:
    """A curved sky behind the view (`look_az`: the way the camera faces, degrees)."""
    nu, nv = 200, 240
    az = np.radians(np.linspace(look_az - spread, look_az + spread, nu))
    z = np.linspace(-3, 34, nv)
    A, Z = np.meshgrid(az, z, indexing="ij")
    P = np.stack([centre[0] + radius * np.cos(A), centre[1] + radius * np.sin(A), Z], -1)
    el = np.degrees(np.arctan2(Z, radius))
    stops = [(-9, HORIZON), (0.4, HORIZON), (5, G.mix(HORIZON, MID, 0.65)), (12, MID), (30, TOP), (90, TOP)]
    col = np.stack([np.interp(el, [s[0] for s in stops], [G.rgb(s[1])[c] for s in stops]) for c in range(3)], -1)
    n1 = G.fbm(nv, nu, 15, seed, 5).T  # a cell is about three times wider than tall on this wall
    n2 = G.fbm(nv, nu, 5, seed + 9, 4).T
    k = np.clip((n1 * 0.74 + n2 * 0.26 - 0.52) * 3.6, 0, 1) * np.clip((el - 2.0) / 3.5, 0, 1)
    col = col * (1 - k[..., None]) + G.rgb("#FFF6EA") * k[..., None]
    a = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    return m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(nu * nv)])


@lru_cache(maxsize=None)
def _far_country():
    """The ground past the painted square: fields in the same patchwork, fading into haze, with
    clumps of trees on it."""
    x0, x1, y0, y1 = town.EXT
    xs = np.unique(np.r_[np.linspace(-R, R, 341), x0, x1])
    ys = np.unique(np.r_[np.linspace(-R, R, 341), y0, y1])
    X, Y = np.meshgrid(xs, ys)
    Z = town.height(X, Y) - 0.012
    code, edge, _ = town.fields(X, Y)
    tones = np.array([G.rgb(t) for t in ("#B49A4A", "#8A6440", "#4A7029", "#BCA85C", "#5E8630", "#9C7C44", "#76943A",
                                         "#527A2C")])
    col = tones[code % len(tones)] * (0.86 + 0.28 * G.noise(*X.shape, 5, 141))[..., None]
    col = np.where((edge < 0.16)[..., None], G.rgb("#35532A"), col)
    haze = np.clip((np.hypot(X, Y) - 13) / 19, 0, 1)[..., None] ** 0.8
    col = col * (1 - haze) + G.rgb("#CBC9B4") * haze
    nx, ny = len(xs), len(ys)
    a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + 1, a + nx + 1], 1), np.stack([a, a + nx + 1, a + nx], 1)])
    cx, cy = (X[:-1, :-1] + X[1:, 1:]).ravel() / 2, (Y[:-1, :-1] + Y[1:, 1:]).ravel() / 2
    keep = ~((cx > x0 + 0.1) & (cx < x1 - 0.1) & (cy > y0 + 0.1) & (cy < y1 - 0.1))
    F = F[np.tile(keep, 2)]
    C = np.concatenate([col, np.ones((*col.shape[:2], 1))], -1).reshape(-1, 4)
    ground = (np.stack([X, Y, Z], -1).reshape(-1, 3), F, C)

    rng = np.random.default_rng([G.SEED, 143])
    V, Fs, Cs, off = [], [], [], 0
    base_v, base_f = town._icosphere(1)
    for _ in range(420):
        ang, r = rng.uniform(0, 2 * np.pi), np.sqrt(rng.uniform(11**2, (R - 2) ** 2))
        px, py = r * np.cos(ang), r * np.sin(ang)
        if x0 < px < x1 and y0 < py < y1:
            continue
        k = np.clip((r - 13) / 19, 0, 1)
        green = G.mix(["#39622B", "#4C7A30", "#2F5433"][rng.integers(3)], "#C3C8B4", float(k**0.8))
        for _ in range(int(rng.integers(2, 6))):
            c = np.array([px + rng.normal(0, 0.35), py + rng.normal(0, 0.3), 0.0])
            s = rng.uniform(0.14, 0.3)
            c[2] = float(town.height(np.array(c[0]), np.array(c[1]))) + s * 0.7
            v = base_v * (1 + rng.normal(0, 0.18, len(base_v)))[:, None] * s + c
            soup = v[base_f].reshape(-1, 3)
            tint = np.clip(G.rgb(green) * (1 + rng.normal(0, 0.1, len(base_f)))[:, None], 0, 1)
            V.append(soup)
            Fs.append(np.arange(len(soup)).reshape(-1, 3) + off)
            Cs.append(np.c_[np.repeat(tint, 3, 0), np.ones(len(soup))])
            off += len(soup)
    return ground, (np.concatenate(V), np.concatenate(Fs), np.concatenate(Cs))


def country() -> m.Group:
    g = m.Group()
    for V, F, C in _far_country():
        mob = m.MeshMobject(V, F, vertex_colors=C)
        mob.set_material(m.Material(roughness=1.0, reflectance=0.15))
        g.add(mob)
    return g


def skyline(seed: int = 151) -> m.Group:
    """Hazed towers past the end of the city set."""
    rng = np.random.default_rng([G.SEED, seed])
    parts = []
    for _ in range(150):
        x, y = rng.uniform(-17, 17), rng.uniform(25.2, 31)
        if abs(x) < 1.5:
            continue
        w, h = rng.uniform(0.6, 1.5), rng.uniform(1.0, 5.5)
        tone = G.mix(["#7E6A66", "#8A93A4", "#A99A86", "#6F7C8C"][rng.integers(4)], HORIZON, rng.uniform(0.35, 0.65))
        parts.append((G.box((x, y, h / 2), (w, w, h)), tone))
        if rng.random() < 0.3:
            parts.append((G.box((x, y, h + 0.4), (w * 0.35, w * 0.35, 0.8)), tone))
    far = G.box((0, 28, -0.2), (36, 8, 0.2))
    return m.Group(G.coloured(parts, lit=False), G.solid(far, "#8C8C90", roughness=1.0))
