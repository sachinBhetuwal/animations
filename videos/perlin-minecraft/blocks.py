"""PBR block geometry for the 3D rework (look "strata", PBR pass).

- `voxels(occ, kind, block)`: any 3D occupancy grid -> bevelled blocks, hidden faces culled,
  one MeshMobject per material group (meadow, rock, snow, stone, soil, water), per-block colour
  and value variation, slightly brighter chamfers so every block edge catches the key light.
  Works for column fields (hook, S04 rows) and for density volumes with overhangs (S06).
- `column_kinds(hs)`: the strata recipe for a height field (top by height band, 2 soil-coloured
  blocks of the same band under it, warm stone below).
- `tube(points, color, radius)`: an unlit (emissive-looking) round tube along a polyline, for
  THE noise line, octave lines, slope arrows; it glows through bloom.
- `arrow3d(...)`: a tube shaft + cone head.
Noise comes only from world.py; colours from look.py.
"""

from __future__ import annotations

import manimgx as m
import numpy as np

import world as W
from look import LOOK

X, Q = LOOK.extra, LOOK.q
P = X["pbr"]  # the PBR material table (look.py)

AIR, MEADOW, ROCK, SNOW, STONE, SOIL_M, SOIL_R, WATER = range(8)
GROUPS = {  # kind -> material group
    MEADOW: "meadow", SOIL_M: "meadow", ROCK: "rock", SOIL_R: "rock", SNOW: "snow", STONE: "stone", WATER: "water",
}


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i: i + 2], 16) / 255 for i in (0, 2, 4)])


def kind_colors():
    c = P["colors"]
    return {MEADOW: _rgb(c["meadow"]), SOIL_M: _rgb(c["meadow_side"]), ROCK: _rgb(c["rock"]),
            SOIL_R: _rgb(c["rock_side"]), SNOW: _rgb(c["snow"]), STONE: _rgb(c["stone"]), WATER: _rgb(c["water"])}


def column_kinds(hs, hmax: int | None = None, depth: int | None = None):
    """(n, n, H) kind grid of a height field: strata recipe."""
    hs = np.asarray(hs, int)
    hmax = int(hs.max()) if hmax is None else hmax
    H = int(hs.max()) if depth is None else depth
    k = np.arange(H)[None, None, :]
    h = hs[..., None]
    frac = h / hmax
    top = np.where(frac >= X["bands"][3][0], SNOW, np.where(frac >= X["bands"][2][0], ROCK, MEADOW))
    soil = np.where(top == ROCK, SOIL_R, np.where(top == SNOW, SOIL_R, SOIL_M))
    kind = np.where(k < h - X["soil"], STONE, np.where(k == h - 1, top, soil))
    return np.where(k < h, kind, AIR).astype(np.int8)


def add_water(kind, level: int):
    """Fill air below `level` blocks with water (sea level)."""
    k = kind.copy()
    H = k.shape[2]
    if level > H:
        k = np.concatenate([k, np.zeros(k.shape[:2] + (level - H,), np.int8)], 2)
    k[:, :, :level][k[:, :, :level] == AIR] = WATER
    return k


# ── the bevelled voxel mesher ─────────────────────────────────────────────────────────────
_DIRS = [np.array(d) for d in ((0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, -1))]


def _tangents(n):
    a = np.array([0, 0, 1]) if abs(n[2]) < 0.5 else np.array([1, 0, 0])
    u = np.cross(n, a)
    u = u / np.linalg.norm(u)
    v = np.cross(n, u)
    return u, v


def _exposed(solid, d):
    """solid & the neighbour in direction d is not solid (outside the grid counts as open)."""
    nb = np.zeros_like(solid)
    sl_dst = [slice(None)] * 3
    sl_src = [slice(None)] * 3
    for ax in range(3):
        if d[ax] == 1:
            sl_dst[ax], sl_src[ax] = slice(0, -1), slice(1, None)
        elif d[ax] == -1:
            sl_dst[ax], sl_src[ax] = slice(1, None), slice(0, -1)
    nb[tuple(sl_dst)] = solid[tuple(sl_src)]
    return solid & ~nb


def voxels(kind, block: float, origin=(0.0, 0.0, 0.0), bevel: float | None = None, seed: int = 7,
           skip_faces=(), only=None, alpha_water: float | None = None, haze=None, unlit_groups=(), col_tint=None):
    """Bevelled block meshes for a kind grid (i, j, k) = (x, y, z), block i spanning
    origin + [i, i+1)·block. Returns {group: MeshMobject}. Water is meshed as its own
    occupancy (faces toward air only), everything else culls against all solid kinds.
    `skip_faces`: direction indices to drop (5 = bottom, by default always dropped).
    `only`: restrict to these groups."""
    e = (P["bevel"] if bevel is None else bevel) * block
    h = block / 2
    org = np.asarray(origin, float)
    cols = kind_colors()
    rng = np.random.default_rng([W.SEED, seed])
    shp = kind.shape
    val = 1 + P["value_jitter"] * rng.uniform(-1, 1, shp)
    hue = P["hue_jitter"] * rng.uniform(-1, 1, shp + (3,))
    out = {}
    groups = sorted({GROUPS[k] for k in np.unique(kind) if k != AIR})
    if only:
        groups = [g for g in groups if g in only]
    for g in groups:
        kinds = [k for k, gg in GROUPS.items() if gg == g]
        mine = np.isin(kind, kinds)
        if g == "water":
            solid_for_cull = kind != AIR  # water faces only toward air
            occ_any = solid_for_cull
        else:
            occ_any = (kind != AIR) & (kind != WATER)
        exp = []
        for di, d in enumerate(_DIRS):
            ex = mine & _exposed(occ_any, d) if g != "water" else mine & _exposed(occ_any, d)
            if di == 5 or di in skip_faces:
                ex = np.zeros_like(ex)
            exp.append(ex)
        # for the bevel's edge ownership we need, per block, which of its faces are exposed
        V, C = [], []
        for di, d in enumerate(_DIRS):
            idx = np.argwhere(exp[di])
            if len(idx) == 0:
                continue
            n = d.astype(float)
            u, v = _tangents(n)
            c = org + (idx + 0.5) * block  # block centres
            base = np.array([cols[k] for k in range(8)] if False else [cols.get(int(k), np.zeros(3)) for k in kind[tuple(idx.T)]])
            col = np.clip(base * val[tuple(idx.T)][:, None] + hue[tuple(idx.T)], 0, 1)
            if col_tint is not None and col_tint[1] > 0 and g != "water":  # ((nx, ny, 3) rgb, mix): per column
                tg, mx = col_tint
                col = col * (1 - mx) + tg[idx[:, 0], idx[:, 1]] * mx
            if haze is not None:  # (r0, r1, rgb, k0, k1): blend toward the sky with distance
                r0, r1, hz, k0, k1 = haze
                t = np.clip((np.hypot(c[:, 0], c[:, 1]) - r0) / (r1 - r0), 0, 1)
                k = (k0 + (k1 - k0) * t)[:, None]
                col = col * (1 - k) + np.asarray(hz) * k
            if g == "water":
                e_ = 0.0
            else:
                e_ = e
            a = h - e_
            fc = c + h * n
            # inner face
            quad = [fc + a * (su * u + sv * v) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            V.append(np.stack(quad, 1)); C.append(np.repeat(col[:, None], 4, 1))
            if e_ <= 0:
                continue
            ccol = np.clip(col * P["chamfer_lift"], 0, 1)
            for t, s in ((u, 1), (u, -1), (v, 1), (v, -1)):
                w = v if t is u else u
                # owner rule: emit the strip unless the neighbour face (direction s·t) is exposed
                # and has a lower direction index
                tdir = tuple((s * t).round().astype(int))
                tj = next(i for i, dd in enumerate(_DIRS) if tuple(dd) == tdir)
                if tj < di:
                    keep = ~exp[tj][tuple(idx.T)]
                else:
                    keep = np.ones(len(idx), bool)
                if not keep.any():
                    continue
                ck = c[keep]
                p0 = ck + h * n + a * s * t - a * w
                p1 = ck + h * n + a * s * t + a * w
                p2 = ck + a * n + h * s * t + a * w
                p3 = ck + a * n + h * s * t - a * w
                pts = np.stack([p0, p1, p2, p3], 1)
                # wind the quad so it faces outward (n + s·t)
                nrm = np.cross(pts[0, 1] - pts[0, 0], pts[0, 2] - pts[0, 0])
                if nrm @ (n + s * t) < 0:
                    pts = pts[:, ::-1]
                V.append(pts); C.append(np.repeat(ccol[keep][:, None], 4, 1))
            # corner triangles (as degenerate quads), owned by the lowest exposed face index
            for su in (1, -1):
                for sv in (1, -1):
                    tu = tuple((su * u).round().astype(int)); tv = tuple((sv * v).round().astype(int))
                    iu = next(i for i, dd in enumerate(_DIRS) if tuple(dd) == tu)
                    iv = next(i for i, dd in enumerate(_DIRS) if tuple(dd) == tv)
                    keep = np.ones(len(idx), bool)
                    for oj in (iu, iv):
                        if oj < di:
                            keep &= ~exp[oj][tuple(idx.T)]
                    if not keep.any():
                        continue
                    ck = c[keep]
                    q0 = ck + h * n + a * su * u + a * sv * v
                    q1 = ck + a * n + h * su * u + a * sv * v
                    q2 = ck + a * n + a * su * u + h * sv * v
                    pts = np.stack([q0, q1, q2, q2], 1)
                    nrm = np.cross(pts[0, 1] - pts[0, 0], pts[0, 2] - pts[0, 0])
                    if nrm @ (n + su * u + sv * v) < 0:
                        pts = pts[:, [0, 2, 1, 1]]
                    V.append(pts); C.append(np.repeat(ccol[keep][:, None], 4, 1))
        if not V:
            continue
        Vq = np.concatenate(V).reshape(-1, 3)
        Cq = np.concatenate(C).reshape(-1, 3)
        nq = len(Vq) // 4
        s = np.arange(nq) * 4
        F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1)])
        F = F[~((Vq[F[:, 1]] == Vq[F[:, 2]]).all(1) | (Vq[F[:, 0]] == Vq[F[:, 2]]).all(1))]  # drop degenerate halves
        alpha = 1.0 if g != "water" else (P["water_alpha"] if alpha_water is None else alpha_water)
        Ca = np.concatenate([Cq, np.full((len(Cq), 1), alpha)], 1)
        mob = m.MeshMobject(Vq, F, vertex_colors=Ca)
        if g not in unlit_groups:
            mob.set_material(material(g))
        out[g] = mob
    return out


def material(group: str):
    return m.Material(**P["materials"][group])


def field_mesh(hs, block: float, origin=None, water: int | None = None, hmax=None, **kw):
    """A height field (n × n) as bevelled strata blocks, centred on x, y like voxel_mesh."""
    hs = np.asarray(hs, int)
    kind = column_kinds(hs, hmax=hmax)
    if water:
        kind = add_water(kind, water)
    n0, n1 = hs.shape
    org = (-n0 * block / 2, -n1 * block / 2, 0.0) if origin is None else origin
    return voxels(kind, block, org, **kw)


# ── glowing lines ─────────────────────────────────────────────────────────────────────────
def tube(points, color, radius: float = 0.03, sides: int = 10, opacity: float = 1.0, lift: float = 1.0):
    """A round tube along a 3D polyline, unlit (no material): it reads as emissive and blooms.
    Corners get a joint ring so 90° steps (block skylines) stay round."""
    p = np.asarray(points, float)
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]
    p = p[keep]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    nrm = np.cross(tan, ref); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    bi = np.cross(tan, nrm)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = (np.cos(ang)[None, :, None] * nrm[:, None] + np.sin(ang)[None, :, None] * bi[:, None]) * radius
    # mitred joints: scale the ring at sharp corners a bit so the tube keeps its width
    Vt = (p[:, None] + ring).reshape(-1, 3)
    F = []
    L = len(p)
    for i in range(L - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            c, d = a + sides, b + sides
            F += [[a, b, d], [a, d, c]]
    rgb = np.clip(_rgb(color) * lift, 0, 1)
    Ct = np.tile(np.r_[rgb, opacity], (len(Vt), 1))
    mob = m.MeshMobject(Vt, np.array(F, np.int64), vertex_colors=Ct)
    return mob


def round_corners(pts, r: float, n: int = 4):
    """Replace each interior corner of a polyline by a short arc (radius ≤ r) so tubes along
    block skylines keep their width round 90° steps."""
    p = np.asarray(pts, float)
    out = [p[0]]
    for i in range(1, len(p) - 1):
        a, b, c = p[i - 1], p[i], p[i + 1]
        d0, d1 = b - a, c - b
        l0, l1 = np.linalg.norm(d0), np.linalg.norm(d1)
        if l0 < 1e-9 or l1 < 1e-9:
            continue
        rr = min(r, l0 / 2, l1 / 2)
        s, e = b - d0 / l0 * rr, b + d1 / l1 * rr
        for t in np.linspace(0, 1, n):
            out.append((1 - t) ** 2 * s + 2 * (1 - t) * t * b + t ** 2 * e)
    out.append(p[-1])
    return np.array(out)


def arrow3d(start, end, color, radius: float = 0.035, head: float = 0.16, head_r: float = 0.08,
            opacity: float = 1.0):
    """A glowing 3D arrow: tube shaft + cone head (both unlit)."""
    s, e = np.asarray(start, float), np.asarray(end, float)
    d = e - s
    L = np.linalg.norm(d)
    d /= L
    shaft = tube([s, e - d * head * 0.9], color, radius, opacity=opacity)
    ref = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, ref); u /= np.linalg.norm(u); v = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    base = e - d * head
    Vc = [e] + [base + head_r * (np.cos(t) * u + np.sin(t) * v) for t in ang] + [base]
    F = [[0, 1 + k, 1 + (k + 1) % 16] for k in range(16)] + [[17, 1 + (k + 1) % 16, 1 + k] for k in range(16)]
    Cc = np.tile(np.r_[_rgb(color), opacity], (len(Vc), 1))
    cone = m.MeshMobject(np.array(Vc), np.array(F, np.int64), vertex_colors=Cc)
    return m.Group(shaft, cone)


def sky_dome(radius: float = 160.0, center=(0, 0, 0), stars: int = 900, seed: int = 11):
    """An unlit gradient sky around the world: deep zenith -> blue band -> warm horizon glow,
    dark below the horizon, plus small stars in the upper sky. Fixed in the world, so camera
    moves show parallax against it."""
    sk = P["sky"]
    stops = [(-90, sk["below"]), (-2, sk["below"]), (0, sk["horizon"]), (6, sk["glow"]), (22, sk["mid"]),
             (90, sk["zenith"])]
    el = np.array([s[0] for s in stops], float)
    cs = np.array([_rgb(s[1]) for s in stops])
    nu, nv = 96, 64
    us = np.linspace(0, 2 * np.pi, nu + 1)
    vs = np.radians(np.concatenate([np.linspace(-90, -3, 8), np.linspace(-2, 30, 40), np.linspace(32, 90, 17)]))
    U_, V_ = np.meshgrid(us, vs, indexing="ij")
    P3 = np.stack([np.cos(V_) * np.cos(U_), np.cos(V_) * np.sin(U_), np.sin(V_)], -1) * radius + np.asarray(center)
    deg = np.degrees(V_)
    col = np.stack([np.interp(deg, el, cs[:, c]) for c in range(3)], -1)
    # the glow is warmest toward the key light's side (a sun just set there)
    kx, ky = P["key"][0], P["key"][1]
    az = np.arctan2(ky, kx)
    warm = np.clip(np.cos(U_ - az), 0, 1) ** 3 * np.exp(-np.abs(deg - 3) / 9)
    col = np.clip(col + warm[..., None] * (_rgb(sk["sun"]) - col) * 0.75, 0, 1)
    V = P3.reshape(-1, 3)
    C = np.c_[col.reshape(-1, 3), np.ones(len(V))]
    a = np.arange(nu)[:, None] * len(vs) + np.arange(len(vs) - 1)[None, :]
    a = a.ravel()
    F = np.concatenate([np.stack([a, a + len(vs), a + len(vs) + 1], 1), np.stack([a, a + len(vs) + 1, a + 1], 1)])
    dome = m.MeshMobject(V, F, vertex_colors=C)
    rng = np.random.default_rng([W.SEED, seed])
    th = rng.uniform(0, 2 * np.pi, stars)
    ph = np.arcsin(rng.uniform(np.sin(np.radians(14)), 1, stars))
    sz = radius * 0.0022 * rng.uniform(0.5, 1.4, stars)
    cen = np.stack([np.cos(ph) * np.cos(th), np.cos(ph) * np.sin(th), np.sin(ph)], -1) * radius * 0.98 + np.asarray(center)
    t1 = np.cross(cen - np.asarray(center), [0, 0, 1.0]); t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-9
    t2 = np.cross(cen - np.asarray(center), t1); t2 /= np.linalg.norm(t2, axis=1, keepdims=True) + 1e-9
    q = np.stack([cen - sz[:, None] * t1, cen - sz[:, None] * t2, cen + sz[:, None] * t1, cen + sz[:, None] * t2], 1)
    Vs = q.reshape(-1, 3)
    s = np.arange(stars) * 4
    Fs = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1),
                         np.stack([s, s + 2, s + 1], 1), np.stack([s, s + 3, s + 2], 1)])
    br = rng.uniform(0.45, 1.0, stars) * np.clip((np.degrees(ph) - 14) / 30, 0.2, 1)
    Cs = np.c_[np.repeat(np.stack([br, br, br * 1.05], 1).clip(0, 1), 4, 0), np.ones(len(Vs))]
    return m.Group(dome, m.MeshMobject(Vs, Fs, vertex_colors=Cs))


MOON_AZ, MOON_EL = 35.0, 24.0  # degrees; the key light comes from here


def moon_dir():
    a, e = np.radians(MOON_AZ), np.radians(MOON_EL)
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def moon(radius: float = 150.0, size: float = 4.5):
    """Unlit moon disc + a faint halo, toward moon_dir()."""
    d = moon_dir()
    u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u); v = np.cross(u, d)
    out = []
    for r, col, op, back in ((size * 2.2, "#3B3F66", 0.35, 1.0), (size, "#FFF1D2", 1.0, 0.0)):
        ang = np.linspace(0, 2 * np.pi, 49)[:-1]
        c = d * (radius - back)
        V = np.r_[[c], c + r * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * v)]
        F = np.array([[0, 1 + k, 1 + (k + 1) % 48] for k in range(48)] + [[0, 1 + (k + 1) % 48, 1 + k] for k in range(48)])
        C = np.tile(np.r_[_rgb(col), op], (len(V), 1))
        if r > size:
            C[1:, 3] = 0.0  # halo fades out at its rim
        out.append(m.MeshMobject(V, F, vertex_colors=C))
    return m.Group(*out)


def far_mountains(r0: float = 70.0, r1: float = 120.0, block: float = 1.6, gap=(90.0, 28.0)):
    """A ring of far voxel mountains from the same seed, hazed toward the horizon colour."""
    n = int(2 * r1 / block)
    ii = (np.arange(n) + 0.5) * block - r1
    Xg, Yg = np.meshgrid(ii, ii, indexing="ij")
    rr = np.hypot(Xg, Yg)
    f = W.fbm(Xg / block / 2.2 + 300, Yg / block / 2.2 + 300, 4)
    hs = np.round(np.clip((f + 4) * 0.9 * np.clip((rr - r0) / 12, 0, 1), 0, None)).astype(int)
    hs[(rr < r0) | (rr > r1)] = 0
    if gap:  # no far mountains behind the side views (the camera looks along +y there)
        da = (np.degrees(np.arctan2(Yg, Xg)) - gap[0] + 180) % 360 - 180
        hs[np.abs(da) < gap[1]] = 0
    H = int(hs.max())
    kind = np.where(np.arange(H)[None, None] < hs[..., None], STONE, AIR).astype(np.int8)
    top = np.arange(H)[None, None] == (hs[..., None] - 1)
    kind[top & (hs[..., None] >= 6)] = ROCK
    kind[top & (hs[..., None] >= 9)] = SNOW
    kind[top & (hs[..., None] < 6) & (hs[..., None] > 0)] = MEADOW
    sk = P["sky"]
    hz = _rgb(sk["mid"]) * 0.6 + _rgb(sk["horizon"]) * 0.4
    return voxels(kind, block, (-r1, -r1, -0.3), haze=(r0, r1, hz, 0.72, 0.92), seed=21)


def ground_disc(radius: float = 140.0, z: float = -0.32, color: str | None = None):
    """A wide dark ground to the horizon: the diorama stands in a world, not in a void."""
    # unlit rings: dark near the subject, fading into the horizon colour far away (fake haze)
    ang = np.linspace(0, 2 * np.pi, 97)[:-1]
    rs = radius * np.array([0.0, 0.05, 0.15, 0.3, 0.5, 0.75, 1.0])
    mix = np.array([0.0, 0.0, 0.05, 0.15, 0.35, 0.6, 0.85])
    g, hz = _rgb(color or P["sky"]["ground"]), _rgb(P["sky"]["below"]) * 0.5 + _rgb(P["sky"]["horizon"]) * 0.5
    V, C = [], []
    for r, k in zip(rs, mix):
        V.append(np.c_[r * np.cos(ang), r * np.sin(ang), np.full_like(ang, z)])
        C.append(np.tile(g * (1 - k) + hz * k, (96, 1)))
    V, C = np.concatenate(V), np.concatenate(C)
    F = []
    for i in range(len(rs) - 1):
        for k in range(96):
            a, b2 = i * 96 + k, i * 96 + (k + 1) % 96
            F += [[a, a + 96, b2 + 96], [a, b2 + 96, b2]]
    return m.MeshMobject(V, np.array(F, np.int64), vertex_colors=np.c_[C, np.ones(len(V))])


def ground_slab(w: float, d: float, color: str, z: float = -0.02, thick: float = 0.3):
    """A dark matte plinth under a diorama: catches the shadows, grounds the subject."""
    x0, x1, y0, y1, z0, z1 = -w / 2, w / 2, -d / 2, d / 2, z - thick, z
    V = np.array([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1],
                  [x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0]])
    F = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 1], [4, 1, 0], [5, 6, 2], [5, 2, 1], [6, 7, 3], [6, 3, 2],
                  [7, 4, 0], [7, 0, 3]])
    mob = m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[_rgb(color), 1.0], (8, 1)))
    mob.set_material(m.Material(metallic=0, roughness=0.95, reflectance=0.3))
    return mob
