"""newton-moon asset test bench: realistic props built in ManimGX only (no Blender, no downloads).

    python -m kit.stills videos/newton-moon/board/assetbench.py AppleBench end videos/newton-moon/board/bench_apple.png

Tests: lit + textured meshes (shade_in_3d=True), procedural photo-style textures (numpy noise),
displaced geometry (bark ridges), instanced grass blades and leaves in one mesh (triangle budget).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from scipy.ndimage import gaussian_filter

from kit import three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
DEG = m.DEGREES
RNG = np.random.default_rng(7)


# ── procedural noise (periodic in u so textures wrap round a lathe) ─────────────
def fbm(h, w, octaves=5, base=4.0, wrap_x=True, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = max(w / (base * 2 ** o), 0.6)
        n = gaussian_filter(r.standard_normal((h, w)), (s * h / w, s), mode=("nearest", "wrap" if wrap_x else "nearest"))
        n /= n.std() + 1e-9
        out += amp * n
        tot += amp
        amp *= 0.55
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-9)


def rgba(img):
    a = np.clip(img, 0, 1)
    if a.shape[-1] == 3:
        a = np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)
    return np.ascontiguousarray((a * 255).astype(np.uint8))


def lathe(profile, n_phi, center=(0, 0, 0), rfun=None):
    """profile: (k, 2) of (radius, z) from top to bottom. Returns V, F, UV (seam duplicated)."""
    k = len(profile)
    ph = np.linspace(0, 2 * np.pi, n_phi + 1)
    rr, zz = profile[:, 0][:, None], profile[:, 1][:, None]
    PH = np.broadcast_to(ph[None, :], (k, n_phi + 1))
    R = rr * np.ones_like(PH)
    if rfun is not None:
        R = R * rfun(np.linspace(0, 1, k)[:, None] * np.ones_like(PH), PH)
    V = np.stack([R * np.cos(PH), R * np.sin(PH), zz * np.ones_like(PH)], -1).reshape(-1, 3) + center
    U = np.stack([PH / (2 * np.pi), np.linspace(0, 1, k)[:, None] * np.ones_like(PH)], -1).reshape(-1, 2)
    i = np.arange(k - 1)[:, None] * (n_phi + 1) + np.arange(n_phi)[None, :]
    i = i.ravel()
    F = np.concatenate([np.stack([i, i + n_phi + 1, i + 1], 1), np.stack([i + 1, i + n_phi + 1, i + n_phi + 2], 1)])
    return V, F, U


# ── apple ───────────────────────────────────────────────────────────────────────
def apple_texture(h=512, w=1024):
    v = np.linspace(0, 1, h)[:, None]  # 0 = stem cavity, 1 = calyx
    base = fbm(h, w, 5, 3, seed=1)
    streak = fbm(h, w * 1, 4, 40, seed=2)  # fine vertical streaks
    streak = gaussian_filter(streak, (h / 60, 0.6), mode=("nearest", "wrap"))
    streak = (streak - streak.min()) / np.ptp(streak)
    blush = np.clip(0.55 + 0.6 * (base - 0.5) + 0.5 * (streak - 0.5), 0, 1)
    # yellow-green ground colour shows through near the cavity and in streak gaps
    ground = np.array([0.78, 0.66, 0.22])
    red_dk = np.array([0.36, 0.03, 0.035])
    red = np.array([0.62, 0.07, 0.05])
    shoulder = np.exp(-(v / 0.12) ** 2)[..., None]
    k = np.clip(blush[..., None] * (1 - 0.75 * shoulder), 0, 1)
    col = ground * (1 - k) + (red * (1 - streak[..., None] * 0.6) + red_dk * streak[..., None] * 0.6) * k
    # russet in the cavity
    col = col * (1 - 0.6 * shoulder) + np.array([0.42, 0.33, 0.16]) * 0.6 * shoulder
    # lenticels: small pale dots, denser at the shoulder
    dots = np.zeros((h, w))
    n = 2600
    yy = (RNG.random(n) ** 1.6 * (h - 1)).astype(int)
    xx = RNG.integers(0, w, n)
    dots[yy, xx] = 1
    dots = gaussian_filter(dots, 0.8, mode=("nearest", "wrap"))
    dots = np.clip(dots / dots.max() * 2.4, 0, 1)[..., None]
    col = col * (1 - 0.55 * dots) + np.array([0.93, 0.85, 0.55]) * 0.55 * dots
    return rgba(col)


def apple(R=0.075, center=(0, 0, 0)):
    th = np.linspace(0, np.pi, 72)
    x = R * np.sin(th) * (1 + 0.10 * np.cos(th)) * (1 - 0.06 * np.cos(2 * th))
    z = R * 0.92 * np.cos(th)
    z -= R * 0.42 * np.exp(-(th / 0.42) ** 2)  # stem cavity
    z += R * 0.18 * np.exp(-((np.pi - th) / 0.33) ** 2)  # calyx basin
    x[0] = x[-1] = 0
    prof = np.stack([x, z], 1)
    lobes = lambda s, ph: 1 + 0.035 * s ** 3 * np.cos(5 * ph) + 0.015 * np.cos(2 * ph + 0.7)
    V, F, U = lathe(prof, 128, center, lobes)
    body = m.MeshMobject(V, F, uvs=U, texture=apple_texture(), shade_in_3d=True)
    body.paint = body.paint.but(material=three.material("satin", roughness=0.32, reflectance=0.55))
    # stem: a curved tapered tube out of the cavity
    c = np.array(center, float)
    top = c + [0, 0, R * 0.92 - R * 0.42]
    s = np.linspace(0, 1, 16)
    path = top + np.stack([0.012 * s ** 2, 0.004 * s, 0.045 * s], 1)
    stem = tube_mesh(path, 0.0028 * (1 - 0.35 * s), [0.30, 0.22, 0.12], 10)
    return m.Group(body, stem)


def tube_mesh(path, radius, color, n=12, rough=0.8):
    path = np.asarray(path, float)
    T = np.gradient(path, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.array([1.0, 0, 0]) if abs(T[0, 0]) < 0.9 else np.array([0, 1.0, 0])
    N = np.cross(T, a)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    B = np.cross(T, N)
    ph = np.linspace(0, 2 * np.pi, n, endpoint=False)
    r = np.broadcast_to(np.asarray(radius, float), (len(path),))[:, None, None]
    ring = np.cos(ph)[None, :, None] * N[:, None] + np.sin(ph)[None, :, None] * B[:, None]
    V = (path[:, None] + r * ring).reshape(-1, 3)
    k = len(path)
    i = (np.arange(k - 1)[:, None] * n + np.arange(n)[None]).ravel()
    j = (np.arange(k - 1)[:, None] * n + (np.arange(n)[None] + 1) % n).ravel()
    F = np.concatenate([np.stack([i, i + n, j], 1), np.stack([j, i + n, j + n], 1)])
    col = np.tile(np.r_[color, 1.0], (len(V), 1))
    mob = m.MeshMobject(V, F, vertex_colors=col, shade_in_3d=True)
    mob.paint = mob.paint.but(material=three.material("matte", roughness=rough))
    return mob


# ── bark trunk ──────────────────────────────────────────────────────────────────
def bark_texture(h=1024, w=512):
    ridge = fbm(h, w, 4, 22, seed=4)
    ridge = gaussian_filter(ridge, (h / 25, 0.8), mode=("nearest", "wrap"))  # vertical plates
    ridge = (ridge - ridge.min()) / np.ptp(ridge)
    plates = np.clip((ridge - 0.30) * 2.2, 0, 1)  # raised plates, deep furrows between
    cracks = np.clip(1 - np.abs(ridge - 0.5) * 7, 0, 1) * np.clip((fbm(h, w, 3, 30, seed=8) - 0.3) * 3, 0, 1)
    fine = fbm(h, w, 5, 60, seed=5)
    lichen = np.clip((fbm(h, w, 4, 6, seed=6) - 0.62) * 4, 0, 1) * np.clip((fine - 0.4) * 3, 0, 1)
    col = np.array([0.40, 0.31, 0.23]) * (0.55 + 0.6 * fine[..., None]) * (0.25 + 0.9 * plates[..., None])
    col = col * (1 - 0.8 * cracks[..., None])
    ridge = plates
    col = col * (1 - lichen[..., None]) + np.array([0.50, 0.55, 0.40]) * lichen[..., None] * (0.7 + 0.4 * fine[..., None])
    return rgba(col), ridge


def trunk(center=(0, 0, 0), r0=0.16, r1=0.11, height=1.6):
    tex, ridge = bark_texture()
    k = 240
    z = np.linspace(height, 0, k)
    flare = 1 + 0.6 * np.exp(-(z / 0.25))
    prof = np.stack([(r1 + (r0 - r1) * (1 - z / height)) * flare, z], 1)
    hh, ww = ridge.shape

    def disp(s, ph):  # displace by the same ridge map the texture uses (plates stand out)
        yi = np.clip((s * (hh - 1)).astype(int), 0, hh - 1)
        xi = np.clip((ph / (2 * np.pi) * (ww - 1)).astype(int), 0, ww - 1)
        lean = 1 + 0.05 * np.sin(ph * 2 + s * 4)
        return lean * (1 + 0.16 * (ridge[yi, xi] - 0.5))

    V, F, U = lathe(prof, 360, center, disp)
    mob = m.MeshMobject(V, F, uvs=U, texture=tex, shade_in_3d=True)
    mob.paint = mob.paint.but(material=three.material("matte", roughness=0.95, reflectance=0.05))
    return mob


# ── grass: instanced blades in one vertex-coloured mesh ───────────────────────
def grass(center=(0, 0, 0), size=(3.0, 3.0), n=30000, h=(0.05, 0.16), keep=None):
    c = np.array(center, float)
    P = np.column_stack([(RNG.random(n) - 0.5) * size[0], (RNG.random(n) - 0.5) * size[1], np.zeros(n)]) + c
    if keep is not None:
        P = P[keep(P)]
        n = len(P)
    H = h[0] + (h[1] - h[0]) * RNG.random(n) ** 1.5
    W = 0.004 + 0.003 * RNG.random(n)
    yaw = RNG.random(n) * 2 * np.pi
    bend = (0.2 + 0.5 * RNG.random(n)) * H
    side = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 1)
    lean = np.stack([-np.sin(yaw), np.cos(yaw), 0 * yaw], 1)
    # 3 segments: 7 vertices per blade (pairs at 0, 1/3, 2/3, tip)
    ts = np.array([0, 1 / 3, 2 / 3])
    Vs = []
    for t in ts:
        cen = P + lean * (bend * t ** 2)[:, None] + np.c_[0 * H, 0 * H, H * t]
        ww = (W * (1 - t))[:, None]
        Vs += [cen - side * ww, cen + side * ww]
    tip = P + lean * bend[:, None] + np.c_[0 * H, 0 * H, H]
    Vs.append(tip)
    V = np.stack(Vs, 1).reshape(-1, 3)
    b = np.arange(n)[:, None] * 7
    loc = np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6]])
    F = (b[:, None, :] + loc[None]).reshape(-1, 3)
    hue = RNG.random(n)
    base = np.array([0.10, 0.16, 0.05])
    tipc = np.stack([0.22 + 0.15 * hue, 0.34 + 0.12 * hue, 0.10 + 0.04 * hue], 1)
    dry = RNG.random(n) < 0.12
    tipc[dry] = [0.45, 0.40, 0.22]
    tk = np.array([0, 0, 1 / 3, 1 / 3, 2 / 3, 2 / 3, 1.0])
    C = base[None, None] * (1 - tk[None, :, None]) + tipc[:, None] * tk[None, :, None]
    C = np.concatenate([C.reshape(-1, 3), np.ones((len(V), 1))], 1)
    mob = m.MeshMobject(V, F, vertex_colors=C, shade_in_3d=True)
    mob.paint = mob.paint.but(material=three.material("matte", roughness=0.7, reflectance=0.2))
    return mob


def soil(center=(0, 0, 0), size=8.0):
    k = 200
    tex = fbm(k, k, 6, 6, wrap_x=False, seed=9)
    col = np.array([0.12, 0.13, 0.06]) * (0.5 + 0.8 * tex[..., None])
    g = np.linspace(-size / 2, size / 2, k)
    X, Y = np.meshgrid(g, g)
    V = np.stack([X, Y, 0.01 * (tex - 0.5)], -1).reshape(-1, 3) + center
    i = (np.arange(k - 1)[:, None] * k + np.arange(k - 1)[None]).ravel()
    F = np.concatenate([np.stack([i, i + 1, i + k], 1), np.stack([i + 1, i + k + 1, i + k], 1)])
    C = np.concatenate([col.reshape(-1, 3), np.ones((k * k, 1))], 1)
    mob = m.MeshMobject(V, F, vertex_colors=C, shade_in_3d=True)
    mob.paint = mob.paint.but(material=three.material("matte", roughness=1.0, reflectance=0.0))
    return mob


# ── leaves: instanced curved leaf blades, vertex-coloured ─────────────────────
def leaves(anchors, normals_hint=None, L=0.07, petiole=0.012):
    """Apple leaves: ovate, pointed tip, folded along the midrib, drooping; separate front/back
    vertices (darker glossy top, paler underside). 12 stations x 3 = 36 verts per side."""
    n = len(anchors)
    s = np.linspace(0, 1, 12)
    wprof = 0.36 * np.sin(np.pi * s ** 0.8) ** 0.9 * (1 - 0.15 * s)  # widest below the middle
    d = RNG.standard_normal((n, 3))
    d[:, 2] = -np.abs(d[:, 2]) * 0.8 - 0.3
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    up = np.cross(d, np.cross([0, 0, 1.0], d))  # leaf face roughly toward the sky
    up = up / (np.linalg.norm(up, axis=1, keepdims=True) + 1e-9)
    up += RNG.normal(0, 0.35, (n, 3))
    up -= (up * d).sum(1, keepdims=True) * d
    up /= np.linalg.norm(up, axis=1, keepdims=True)
    side = np.cross(d, up)
    Ls = L * (0.8 + 0.4 * RNG.random(n))[:, None]
    base = anchors + d * petiole
    rows = []
    for t, wv in zip(s, wprof):
        cen = base + d * (Ls * t) - up * (Ls * 0.35 * t ** 2)  # droop
        fold = up * (Ls * 0.10 * wv)  # V-fold along the midrib
        rows += [cen - side * (Ls * wv) + fold, cen, cen + side * (Ls * wv) + fold]
    V1 = np.stack(rows, 1)  # (n, 36, 3)
    V2 = V1 - up[:, None] * 0.0008
    V = np.concatenate([V1, V2], 1).reshape(-1, 3)
    loc = []
    for r in range(11):
        a = r * 3
        loc += [[a, a + 3, a + 1], [a + 1, a + 3, a + 4], [a + 1, a + 4, a + 2], [a + 2, a + 4, a + 5]]
    loc = np.array(loc)
    loc = np.concatenate([loc, loc[:, ::-1] + 36])
    b = np.arange(n)[:, None] * 72
    F = (b[:, None, :] + loc[None]).reshape(-1, 3)
    hue = RNG.random(n)[:, None]
    top = np.array([0.07, 0.17, 0.045]) * (1 - hue) + np.array([0.14, 0.26, 0.07]) * hue
    bot = top * 1.4 + 0.05
    rib = np.tile([0, 1, 0], 12).astype(float)[None, :, None]
    C = np.concatenate([np.broadcast_to(top[:, None], (n, 36, 3)) * (1 + 0.5 * rib),
                        np.broadcast_to(bot[:, None], (n, 36, 3)) * (1 + 0.3 * rib)], 1)
    C = np.concatenate([C.reshape(-1, 3), np.ones((len(V), 1))], 1)
    mob = m.MeshMobject(V, F, vertex_colors=np.clip(C, 0, 1), shade_in_3d=True)
    mob.paint = mob.paint.but(material=three.material("satin", roughness=0.38))
    petioles = [tube_mesh(np.linspace(a, b_, 4), 0.0012, [0.25, 0.28, 0.10], 6) for a, b_ in zip(anchors, base)]
    return m.Group(mob, *petioles)


class AppleBench(m.ThreeDScene):
    """Close-up: a windfall apple in the grass at the trunk foot, one hanging apple with leaves,
    moonlight key + warm rim (orchard rig values)."""

    def construct(self):
        O = LOOK.extra["orchard"]
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = 1.6
        cam.bloom = 0.06
        cam.ambient_occlusion = 0.8
        self.set_camera_orientation(phi=80 * DEG, theta=-100 * DEG, zoom=11.0, focal_distance=1.3)
        look = np.array([-0.05, 0.1, 0.30])
        three.pin_to_screen(self, look, np.array([0.0, 0.0]))
        self.add(m.EnvironmentLight(intensity=0.45),
                 m.SunLight(np.array([-3, 2, 4.0]), color=O["key"], intensity=3.2),
                 m.SunLight(np.array([4, 6, 1.5]), color=O["rim"], intensity=0.8, shadows=False))
        self.add(soil(), trunk(center=(0.35, 0.55, 0)))
        self.add(grass(size=(3.0, 3.0), n=45000,
                       keep=lambda P: np.hypot(P[:, 0] - 0.0, P[:, 1] + 0.05) > 0.09))
        self.add(apple(center=(0.0, -0.05, 0.068)))
        hang = np.array([-0.12, 0.25, 0.62])
        self.add(apple(center=hang))
        twig = tube_mesh(np.linspace(hang + [0, 0, 0.12], hang + [0.45, 0.30, 0.20], 20), 0.009, [0.25, 0.18, 0.12], 12)
        anchors = hang + [0, 0, 0.12] + np.linspace(0, 1, 14)[:, None] * [0.45, 0.30, 0.08] + RNG.normal(0, 0.01, (14, 3))
        self.add(twig, leaves(anchors, L=0.085))
        self.wait(0.1)
