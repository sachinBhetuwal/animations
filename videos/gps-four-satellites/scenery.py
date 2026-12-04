"""3D building blocks for the GPS video: textured Earth (day map lit by the Sun, city lights glowing
on the night side), atmosphere rim, starfield, our own GPS satellite model, signal wavefronts /
range spheres with a camera-facing glowing rim, glowing tubes.

Units: 1 unit = 1000 km (world.py). Everything unlit (MeshMobject vertex colours / shade_in_3d off)
reads as emissive and blooms; the Earth and the satellite are PBR-lit by one SunLight along
world.SUN_DIR.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np

import world as W

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "assets" / "media" / "dl"


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


# ── textures ────────────────────────────────────────────────────────────────────────────────
@lru_cache(None)
def _img(name, w=None):
    from PIL import Image

    im = Image.open(MEDIA / name).convert("RGB")
    if w and im.width != w:
        im = im.resize((w, w // 2), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0


def _lonlat_grid(h, w):
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    n = np.stack([np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)], -1)
    return n


@lru_cache(None)
def day_texture(gain=1.0, w=2048):
    img = _img("Land_ocean_ice_2048.jpg", w)
    out = np.clip(img * gain, 0, 1)
    a = np.ones(out.shape[:2] + (1,), np.float32)
    t = (np.concatenate([out, a], -1) * 255).round().astype(np.uint8)
    t.flags.writeable = False
    return t


@lru_cache(None)
def night_texture(color="#FFC27A", gain=1.6, soft=0.12, w=4096):
    """City lights, only where the Sun is down (baked with world.SUN_DIR), RGBA with alpha = light."""
    img = _img("city_lights.jpg", w)
    lum = img.mean(-1)
    lum = np.clip((lum - 0.06) / 0.94, 0, 1) ** 1.2
    n = _lonlat_grid(*lum.shape)
    cos_sun = n @ W.SUN_DIR_GEO
    night = np.clip((-cos_sun + 0.02) / soft, 0, 1)
    a = np.clip(lum * night * gain, 0, 1)
    col = np.broadcast_to(rgb(color), lum.shape + (3,)) * 0 + rgb(color)
    col = col * (0.75 + 0.25 * lum[..., None])
    t = np.concatenate([col, a[..., None]], -1)
    t = (np.clip(t, 0, 1) * 255).round().astype(np.uint8)
    t.flags.writeable = False
    return t


def _sphere_uv(s, radius, center=(0, 0, 0)):
    p = (s.points - np.asarray(center)) / radius
    lon = np.arctan2(p[:, 1], p[:, 0])
    lat = np.arcsin(np.clip(p[:, 2], -1, 1))
    return np.stack([(lon + np.pi) / (2 * np.pi), 0.5 - lat / np.pi], axis=1)


def _uv_sphere(radius, res=(192, 96)):
    # u = longitude (seam at -pi), v = from the south pole up; matches _sphere_uv exactly
    s = m.Surface(lambda u, v: radius * np.array([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), -np.cos(v)]),
                  u_range=(-np.pi, np.pi), v_range=(1e-4, np.pi - 1e-4), resolution=res, checkerboard_colors=False)
    s.set_stroke(width=0)
    # exact uvs from the parameters (no seam smear)
    nu, nv = res
    U, V = np.meshgrid(np.linspace(-np.pi, np.pi, nu + 1), np.linspace(1e-4, np.pi - 1e-4, nv + 1), indexing="ij")
    # image row 0 = north: v runs from the south pole, so flip it
    s.uvs = np.stack([(U + np.pi) / (2 * np.pi), 1.0 - V / np.pi], -1).reshape(-1, 2)
    return s


def earth(day_gain=1.0, roughness=0.62, lights=True, res=(192, 96)):
    """The Earth at true radius: PBR day side + glowing city lights on the night side."""
    e = _uv_sphere(W.R, res)
    e.set_fill(m.WHITE, opacity=1)
    e.paint = e.paint.but(texture=day_texture(day_gain), colormap=False)
    e.set_material(m.Material(metallic=0.0, roughness=roughness, reflectance=0.35))
    parts = [e]
    if lights:
        n = _uv_sphere(W.R * 1.0015, res)
        n.set_fill(m.WHITE, opacity=1)
        n.paint = n.paint.but(texture=night_texture(), colormap=False)
        n.set_shade_in_3d(False) if hasattr(n, "set_shade_in_3d") else None
        parts.append(n)
    g = m.Group(*parts)
    for p in parts:  # ECEF -> scene frame (user on top)
        p.points = p.points @ W.Q.T
    return g


def atmosphere(color="#6FB4FF", layers=6, thick=0.045, opacity=0.06):
    """Thin translucent shells: limb reads brighter where many layers overlap edge-on."""
    g = []
    for k in range(layers):
        r = W.R * (1.002 + thick * (k + 1) / layers)
        s = m.Sphere(radius=r, resolution=(96, 48))
        s.set_fill(color, opacity=opacity * (1 - k / layers)).set_stroke(width=0)
        s.set_shade_in_3d(False) if hasattr(s, "set_shade_in_3d") else None
        g.append(s)
    return m.Group(*g)


# ── unlit meshes ────────────────────────────────────────────────────────────────────────────
def mesh(V, F, color, opacity=1.0):
    C = np.tile(np.r_[rgb(color) if isinstance(color, str) else color, opacity], (len(V), 1))
    return m.MeshMobject(np.asarray(V, float), np.asarray(F, np.int64), vertex_colors=C)


def tube(points, color, radius=0.03, sides=10, opacity=1.0, closed=False, taper=0.0):
    """Glowing tube along a polyline. taper > 0: opacity fades to 0 over that fraction at both ends."""
    V, F = tube_mesh(points, radius, sides, closed)
    n = len(V) // sides
    s = np.linspace(0, 1, n)
    a = np.full(n, opacity) if taper <= 0 else np.clip(np.minimum(s, 1 - s) / taper, 0, 1) ** 1.5 * opacity
    C = np.c_[np.tile(rgb(color) if isinstance(color, str) else color, (len(V), 1)), np.repeat(a, sides)]
    return m.MeshMobject(V, F, vertex_colors=C)


def tube_mesh(points, radius=0.03, sides=10, closed=False):
    p = np.asarray(points, float)
    if closed:
        p = np.vstack([p, p[:1]])
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]
    p = p[keep]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    nrm = np.cross(tan, ref)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    bi = np.cross(tan, nrm)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    r = np.broadcast_to(np.asarray(radius, float), (len(p),))
    ring = (np.cos(ang)[None, :, None] * nrm[:, None] + np.sin(ang)[None, :, None] * bi[:, None]) * r[:, None, None]
    V = (p[:, None] + ring).reshape(-1, 3)
    i = np.arange(len(p) - 1)[:, None] * sides
    k = np.arange(sides)[None, :]
    a, b = (i + k).ravel(), (i + (k + 1) % sides).ravel()
    F = np.concatenate([np.stack([a, b, b + sides], 1), np.stack([a, b + sides, a + sides], 1)])
    return V, F.astype(np.int64)


def stars(radius=2500.0, n=7000, seed=7):
    """Starfield on a huge sphere + a faint Milky Way band (unlit)."""
    rng = np.random.default_rng(seed)
    d = rng.normal(size=(n, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    # Milky Way: extra faint stars near a tilted great circle
    gal = W.unit([0.3, -0.6, 0.74])
    extra = rng.normal(size=(n, 3))
    extra -= np.outer(extra @ gal, gal) * 0.94
    extra /= np.linalg.norm(extra, axis=1, keepdims=True)
    d = np.vstack([d, extra])
    br = np.r_[rng.uniform(0.25, 1.0, n) ** 2.2, rng.uniform(0.15, 0.55, n) ** 1.5]
    sz = radius * 0.0006 * np.r_[rng.uniform(0.5, 1.4, n), rng.uniform(0.35, 0.8, n)]
    cen = d * radius
    t1 = np.cross(d, [0.0, 0.0, 1.0])
    t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-9
    t2 = np.cross(d, t1)
    q = np.stack([cen - sz[:, None] * t1, cen - sz[:, None] * t2, cen + sz[:, None] * t1, cen + sz[:, None] * t2], 1)
    V = q.reshape(-1, 3)
    s = np.arange(len(d)) * 4
    F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1),
                        np.stack([s, s + 2, s + 1], 1), np.stack([s, s + 3, s + 2], 1)])
    tint = np.where(rng.uniform(size=len(d))[:, None] < 0.2, [[1.0, 0.86, 0.72]], [[0.82, 0.9, 1.0]])
    C = np.c_[np.repeat(np.clip(tint * br[:, None], 0, 1), 4, 0), np.ones(len(V))]
    return m.MeshMobject(V, F, vertex_colors=C)


# ── the satellite (our own model, after public-domain GPS IIR/IIF art) ───────────────────────
def _box(c, size, color, mat):
    b = m.Prism(dimensions=size).move_to(c) if hasattr(m, "Prism") else m.Cube()
    b.set_fill(color, opacity=1).set_stroke(width=0)
    b.set_material(mat)
    return b


def satellite(pos, scale=0.5, face=None, accent="#FFD166"):
    """A GPS satellite at `pos`: gold-foil body, two blue solar wings along the orbit-normal,
    antenna cluster facing Earth. `scale` = body edge in scene units (icon size, not true size)."""
    pos = np.asarray(pos, float)
    down = -W.unit(pos)                                  # antennas face Earth
    wing = W.unit(np.cross(down, [0.0, 0.0, 1.0])) if face is None else W.unit(face)
    third = np.cross(down, wing)
    gold = m.Material(metallic=0.3, roughness=0.42, reflectance=0.6)
    panel = m.Material(metallic=0.1, roughness=0.3, reflectance=0.6)
    s = scale
    M = np.stack([wing, third, -down], 1)  # local x = wing, y = third, z = up (away from Earth)

    def place(mob):
        mob.apply_matrix(M) if hasattr(mob, "apply_matrix") else None
        return mob.shift(pos)

    parts = []
    body = m.Prism(dimensions=[s, s * 0.9, s * 1.1]).set_fill("#F2B94B", opacity=1).set_stroke(width=0)
    body.set_material(gold)
    parts.append(body)
    for sgn in (-1, 1):
        arm = m.Prism(dimensions=[s * 0.9, s * 0.06, s * 0.06]).set_fill("#B8BCC4", 1).set_stroke(width=0)
        arm.set_material(m.Material(metallic=1.0, roughness=0.4, reflectance=0.5)).shift([sgn * s * 0.95, 0, 0])
        pan = m.Prism(dimensions=[s * 2.6, s * 0.95, s * 0.04]).set_fill("#3A64B8", 1).set_stroke(width=0)
        pan.set_material(panel).shift([sgn * (s * 1.4 + s * 1.3), 0, 0])
        parts += [arm, pan]
        # cell grid + frame on the wing (thin bright-metal bars just above the panel face)
        x0, x1 = sgn * s * 1.4, sgn * (s * 1.4 + s * 2.6)
        for kx in np.linspace(0, 1, 7):
            x = x0 + (x1 - x0) * kx
            bar = m.Prism(dimensions=[s * 0.025, s * 0.95, s * 0.05]).set_fill("#C9D3E6", 1).set_stroke(width=0)
            bar.set_material(m.Material(metallic=0.9, roughness=0.35, reflectance=0.5)).shift([x, 0, 0.004 * s])
            parts.append(bar)
        for ky in (-0.475, 0.0, 0.475):
            bar = m.Prism(dimensions=[s * 2.6, s * 0.025, s * 0.05]).set_fill("#C9D3E6", 1).set_stroke(width=0)
            bar.set_material(m.Material(metallic=0.9, roughness=0.35, reflectance=0.5)).shift(
                [(x0 + x1) / 2, ky * s, 0.004 * s])
            parts.append(bar)
    # foil seams on the body (darker gold bands) and a nadir dish
    for kz in (-0.2, 0.25):
        band = m.Prism(dimensions=[s * 1.01, s * 0.91, s * 0.05]).set_fill("#B07A22", 1).set_stroke(width=0)
        band.set_material(gold).shift([0, 0, kz * s])
        parts.append(band)
    dish = m.Cylinder(radius=s * 0.32, height=s * 0.05, resolution=(24, 2)).set_fill("#ECE8DE", 1).set_stroke(width=0)
    dish.set_material(m.Material(metallic=0.4, roughness=0.4, reflectance=0.5)).shift([0, s * 0.3, s * 0.58])
    parts.append(dish)
    # antenna cluster (12 short helices as cylinders) on the Earth-facing face
    for i in range(4):
        for j in range(3):
            c = m.Cylinder(radius=s * 0.07, height=s * 0.28, resolution=(10, 2))
            c.set_fill("#E8E4DA", 1).set_stroke(width=0).set_material(m.Material(metallic=0.2, roughness=0.5, reflectance=0.5))
            c.shift([(i - 1.5) * s * 0.2, (j - 1) * s * 0.22, -s * 0.55 - s * 0.14])
            parts.append(c)
    g = m.Group(*parts)
    g.apply_matrix(M)
    g.shift(pos)
    return g


def sphere_patch(center, radius, color, half_km=18.0, opacity=0.16, res=24, around=None):
    """The exact piece of a range sphere near the user (a ~flat sheet at this scale)."""
    c = np.asarray(center, float)
    a = W.unit((W.USER if around is None else np.asarray(around, float)) - c)
    u = W.unit(np.cross(a, [0.0, 0.0, 1.0]) if abs(a[2]) < 0.95 else np.cross(a, [1.0, 0, 0]))
    v = np.cross(a, u)
    h = half_km / 1000.0 / radius
    s = m.Surface(lambda p, q: c + radius * W.unit(a + p * u + q * v), u_range=(-h, h), v_range=(-h, h),
                  resolution=(res, res), checkerboard_colors=False)
    s.set_fill(color, opacity=opacity).set_stroke(width=0)
    s.set_shade_in_3d(False) if hasattr(s, "set_shade_in_3d") else None
    return s


def patch_edge(center, radius, color, half_km=18.0, width_km=0.12, around=None, n=64):
    """Glowing border of sphere_patch (the sheet's outline)."""
    c = np.asarray(center, float)
    a = W.unit((W.USER if around is None else np.asarray(around, float)) - c)
    u = W.unit(np.cross(a, [0.0, 0.0, 1.0]) if abs(a[2]) < 0.95 else np.cross(a, [1.0, 0, 0]))
    v = np.cross(a, u)
    h = half_km / 1000.0 / radius
    t = np.linspace(-h, h, n)
    sq = np.r_[np.c_[t, -h + 0 * t], np.c_[h + 0 * t, t], np.c_[t[::-1], h + 0 * t], np.c_[-h + 0 * t, t[::-1]]]
    pts = np.array([c + radius * W.unit(a + p * u + q * v) for p, q in sq])
    return tube(pts, color, radius=width_km / 1000.0, sides=6, closed=True)


def ground_trace(center, radius, half_km=40.0, n=96, around=None):
    """Where a range sphere meets the local ground plane (z = R): an exact circle, a nearly
    straight line at this scale. Returns points within half_km of `around` (default: the user)."""
    c = np.asarray(center, float)
    h = c[2] - W.R
    rr = np.sqrt(max(radius**2 - h**2, 0.0))
    o = np.array([c[0], c[1], W.R])
    p0 = W.USER if around is None else np.asarray(around, float)
    ang0 = np.arctan2(p0[1] - o[1], p0[0] - o[0])
    da = half_km / 1000.0 / rr
    t = np.linspace(ang0 - da, ang0 + da, n)
    return o + rr * np.c_[np.cos(t), np.sin(t), np.zeros(n)] + W.UP * 3e-5


def dusk_sky(radius=0.35, n_stars=900, seed=3):
    """Local sky dome over the user (unlit): warm glow on the horizon toward the set Sun, deep blue up."""
    nu, nv = 96, 40
    us = np.linspace(-np.pi, np.pi, nu + 1)
    vs = np.radians(np.r_[np.linspace(-20, -1, 6), np.linspace(0, 25, 24), np.linspace(28, 90, 12)])
    U, V = np.meshgrid(us, vs, indexing="ij")
    P = np.stack([np.cos(V) * np.cos(U), np.cos(V) * np.sin(U), np.sin(V)], -1) * radius + W.USER
    deg = np.degrees(V)
    stops = [(-90, "#05080F"), (-1, "#0A1020"), (0, "#3B3550"), (4, "#22305A"), (14, "#121C3C"), (90, "#050915")]
    el = np.array([s[0] for s in stops], float)
    cs = np.array([rgb(s[1]) for s in stops])
    col = np.stack([np.interp(deg, el, cs[:, k]) for k in range(3)], -1)
    saz = np.arctan2(W.SUN_DIR[1], W.SUN_DIR[0])
    warm = np.clip(np.cos(U - saz), 0, 1) ** 4 * np.exp(-np.abs(deg - 1.5) / 6)
    col = np.clip(col + warm[..., None] * (rgb("#FF9A5C") - col) * 0.85, 0, 1)
    Vv = P.reshape(-1, 3)
    C = np.c_[col.reshape(-1, 3), np.ones(len(Vv))]
    a = (np.arange(nu)[:, None] * len(vs) + np.arange(len(vs) - 1)[None, :]).ravel()
    F = np.concatenate([np.stack([a, a + len(vs), a + len(vs) + 1], 1), np.stack([a, a + len(vs) + 1, a + 1], 1)])
    F = np.concatenate([F, F[:, ::-1]])
    return m.MeshMobject(Vv, F, vertex_colors=C)


def city_lights_local(half_km=60.0, n=2600, seed=5, color="#FFC27A"):
    """Procedural warm street lights around the user: clustered towns + road strings (unlit)."""
    rng = np.random.default_rng(seed)
    towns = rng.uniform(-half_km, half_km, (14, 2))
    towns[0] = [2.0, -3.0]  # "your" town around the dot
    w = rng.uniform(0.6, 1.0, len(towns)); w[0] = 3.0
    k = rng.choice(len(towns), n, p=w / w.sum())
    xy = towns[k] + rng.normal(size=(n, 2)) * rng.uniform(1.0, 3.5, len(towns))[k, None]
    # roads between towns
    pts = [xy]
    for i in range(len(towns) - 1):
        t = rng.uniform(0, 1, 60)[:, None]
        pts.append(towns[i] * (1 - t) + towns[i + 1] * t + rng.normal(size=(60, 2)) * 0.15)
    xy = np.vstack(pts)
    xy = xy[np.hypot(*xy.T) < half_km]
    sz = rng.uniform(0.025, 0.06, len(xy)) / 1000.0
    cen = W.USER + W.UP * 4e-5 + np.c_[xy / 1000.0, np.zeros(len(xy))]
    q = np.stack([cen + np.c_[-sz, 0 * sz, 0 * sz], cen + np.c_[0 * sz, -sz, 0 * sz],
                  cen + np.c_[sz, 0 * sz, 0 * sz], cen + np.c_[0 * sz, sz, 0 * sz]], 1)
    V = q.reshape(-1, 3)
    s = np.arange(len(xy)) * 4
    F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1)])
    br = rng.uniform(0.6, 1.0, len(xy))
    C = np.c_[np.repeat(np.clip(rgb(color)[None] * br[:, None], 0, 1), 4, 0), np.ones(len(V))]
    return m.MeshMobject(V, F, vertex_colors=C)


def ground_local(half_km=40.0, step_km=5.0, color="#0B1322", line="#2C4A70"):
    """Local ground at the user: a dark disc tangent to the Earth with a km grid (map-table look)."""
    k = half_km / 1000.0
    n = 72
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rim = np.c_[k * np.cos(t), k * np.sin(t), np.zeros(n)] + W.USER + W.UP * 1e-5
    V = np.vstack([W.USER + W.UP * 1e-5, rim])
    F = np.array([[0, 1 + i, 1 + (i + 1) % n] for i in range(n)])
    disc = mesh(V, F, color, 1.0)
    lines = []
    g = np.arange(-half_km, half_km + 1e-9, step_km) / 1000.0
    for x in g:
        y = np.sqrt(max(k * k - x * x, 0))
        if y < 1e-9:
            continue
        for p0, p1 in (([x, -y], [x, y]), ([-y, x], [y, x])):
            a = W.USER + W.UP * 2e-5 + np.r_[p0, 0]
            b = W.USER + W.UP * 2e-5 + np.r_[p1, 0]
            lines.append(tube([a, b], line, radius=0.00004, sides=4, opacity=0.7))
    return m.Group(disc, *lines)


def beacon(pos, color, radius=0.4, opacity=0.35):
    """A soft glowing halo around a satellite so it reads in wide shots (unlit, nested shells)."""
    g = []
    for k, (f, a) in enumerate([(1.0, opacity * 0.35), (0.62, opacity * 0.6), (0.33, opacity)]):
        s = m.Sphere(center=np.asarray(pos, float), radius=radius * f, resolution=(20, 10))
        s.set_fill(color, opacity=a).set_stroke(width=0)
        s.set_shade_in_3d(False) if hasattr(s, "set_shade_in_3d") else None
        g.append(s)
    return m.Group(*g)


# ── range spheres / wavefronts ──────────────────────────────────────────────────────────────
def shell(center, radius, color, opacity=0.09, res=(96, 48)):
    s = m.Sphere(center=np.asarray(center, float), radius=radius, resolution=res)
    s.set_fill(color, opacity=opacity).set_stroke(width=0)
    s.set_shade_in_3d(False) if hasattr(s, "set_shade_in_3d") else None
    return s


def silhouette_ring(center, radius, cam_pos, n=180):
    """The circle where a sphere's surface is tangent to sight lines from cam_pos (its rim on screen)."""
    c = np.asarray(center, float)
    d = np.asarray(cam_pos, float) - c
    D = np.linalg.norm(d)
    if D <= radius:
        return None
    nrm = d / D
    cc = c + nrm * radius**2 / D
    rr = radius * np.sqrt(1 - radius**2 / D**2)
    u = W.unit(np.cross(nrm, [0.31, 0.27, 0.91]))
    v = np.cross(nrm, u)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return cc + rr * (np.outer(np.cos(t), u) + np.outer(np.sin(t), v))


def _rot(cam):
    from manimgx.rendering.feed import rotation

    return rotation(cam.get_phi(), cam.get_theta(), cam.get_gamma())


def camera_position(scene):
    """World position of the ThreeDScene eye: frame centre + focal distance along the view axis
    (exactly as manimgx.rendering.feed.view builds it)."""
    cam = scene.camera
    return np.asarray(cam.frame_center, float) + cam.get_focal_distance() * _rot(cam)[2]


def project(scene, p):
    """World point -> screen point (scene units from the frame centre), as the renderer projects it."""
    cam = scene.camera
    r = _rot(cam)
    d = np.asarray(p, float) - np.asarray(cam.frame_center, float)
    w = 1.0 - (r[2] @ d) / cam.get_focal_distance()
    z = cam.get_zoom()
    return np.array([z * (r[0] @ d) / w, z * (r[1] @ d) / w, 0.0])
