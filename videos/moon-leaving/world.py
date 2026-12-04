"""moon-leaving worlds: beach (night sea + sand + swash under a huge Moon), space (newton-moon's,
plus the water shell), Moon surface (regolith, reflector, boot print). One source for stills,
the motion preview and the scenes.

newton-moon's props are reused in place (its NASA Moon/Earth maps, sky, mountain, cannon):
`NP` below. Our own media (sand scans) are in assets/media (CREDITS.md).
"""

from __future__ import annotations

import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MEDIA = HERE / "assets" / "media"
NM = ROOT / "videos" / "newton-moon"
for p in (str(ROOT),):
    if p not in sys.path:
        sys.path.insert(0, p)

from kit import three  # noqa: E402

_spec = importlib.util.spec_from_file_location("nm_props", NM / "props.py")
NP = importlib.util.module_from_spec(_spec)
sys.modules["nm_props"] = NP
_spec.loader.exec_module(NP)

from look import LOOK  # noqa: E402

X = LOOK.extra
B, S, MS = X["beach"], X["space"], X["moon_surface"]
DEG = np.pi / 180


def rgb(h):
    return np.asarray(m.ManimColor(h).to_rgb(), float)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


@lru_cache(None)
def tex(rel, size=(1024, 1024), gain=1.0, gamma=1.0, tint=(1, 1, 1), sat=1.0):
    a = np.asarray(Image.open(MEDIA / rel).convert("RGB").resize(size, Image.LANCZOS), float) / 255
    L = a.mean(-1, keepdims=True)
    a = L + sat * (a - L)
    a = np.clip(gain * a ** gamma * np.asarray(tint), 0, 1)
    out = np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)
    out = (out * 255).astype(np.uint8)
    out.setflags(write=False)
    return out


@lru_cache(None)
def hmap(rel, size=(512, 512)):
    return np.asarray(Image.open(MEDIA / rel).convert("L").resize(size, Image.LANCZOS), float) / 255


def sample(img, u, v):
    h, w = img.shape[:2]
    return img[np.clip((v * (h - 1)).astype(int), 0, h - 1), np.clip((u * (w - 1)).astype(int), 0, w - 1)]


@lru_cache(None)
def _noise_grid(seed=1, n=256, blur=3.0):
    g = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n)), blur, mode="wrap")
    return (g - g.mean()) / g.std()


def noise(x, y, scale=1.0, seed=1, octaves=3):
    """Tileable fractal value noise ~N(0,1) at world points (x, y); `scale` = feature size in m."""
    out = np.zeros_like(np.asarray(x, float))
    for o in range(octaves):
        g = _noise_grid(seed + o)
        n = g.shape[0]
        f = 2 ** o / scale * 8
        from scipy.ndimage import map_coordinates
        xx, yy = np.asarray(x, float) * f, np.asarray(y, float) * f
        out = out + map_coordinates(g, [yy.ravel() % n, xx.ravel() % n], order=1, mode="grid-wrap").reshape(xx.shape) / 2 ** o
    return out / 1.5


# ── beach ───────────────────────────────────────────────────────────────────────
# Shore line along x at y = 0; sand rises toward -y (the viewer); the sea is +y.
SLOPE = 0.045


def sand_z(x, y):
    return -SLOPE * y + 0.04 * np.sin(0.35 * x + 0.2) * np.clip(-y / 6, 0, 1)


def sand(center=(0.0, -8.0), size=(60.0, 34.0), tile=1.0, k=40, wet_to=-2.2):
    """Tiled damp-sand scan; darker and glossier below `wet_to` (the swash zone)."""
    disp = hmap("textures/damp_beach_sand_disp_2k.jpg")
    nx, ny = int(np.ceil(size[0] / tile)), int(np.ceil(size[1] / tile))
    g = np.linspace(0, 1, k)
    U, Vv = np.meshgrid(g, g)
    Vs, Fs, UVs, Cs = [], [], [], []
    F0 = NP.grid_faces(k, k)[:, ::-1]
    for i in range(nx):
        for j in range(ny):
            Xg = center[0] - size[0] / 2 + (i + (U - 0.5) * 1.004 + 0.5) * tile
            Yg = center[1] - size[1] / 2 + (j + (Vv - 0.5) * 1.004 + 0.5) * tile
            ph = Yg + 0.35 * np.sin(0.6 * Xg + 0.3 * Yg) + 0.15 * np.sin(1.9 * Xg - 0.7 * Yg)
            env = 0.5 + 0.5 * np.sin(0.45 * Xg + 0.8 * np.sin(0.3 * Yg)) * np.sin(0.37 * Yg + 1.0)
            rip = 0.005 * env * np.sin(2 * np.pi * ph / 0.19) + 0.003 * np.sin(2 * np.pi * (0.8 * Xg + 0.6 * Yg) / 0.31)
            rip *= np.clip((-Yg - 2.5) / 3, 0, 1)  # ripples only on the dry, wind-blown sand
            Z = rip + sand_z(Xg, Yg) + 0.05 * (sample(disp, U.ravel(), 1 - Vv.ravel()).reshape(U.shape) - 0.5)
            Fs.append(F0 + len(Vs) * k * k)
            P = np.stack([Xg, Yg, Z], -1).reshape(-1, 3)
            Vs.append(P)
            UVs.append(np.stack([U, 1 - Vv], -1).reshape(-1, 2))
    V = np.concatenate(Vs)
    t = tex("textures/damp_beach_sand_diff_2k.jpg", gain=B.get("sand_gain", 0.62), gamma=1.45, sat=B.get("sand_sat", 0.5),
            tint=B.get("sand_tint", (0.8, 0.88, 1.06)))
    dry = NP.mesh(V, np.concatenate(Fs), uvs=np.concatenate(UVs), texture=t, material="matte",
                  roughness=0.9, reflectance=0.2)
    return dry


def wet_sheen(y0=-2.6, y1=0.15, x=(-30, 30), n=(120, 40)):
    """A thin glossy film on the wet sand (reflects the Moon key): dark, very smooth, faded edge."""
    xs = np.linspace(*x, n[0]); ys = np.linspace(y0, y1, n[1])
    Xg, Yg = np.meshgrid(xs, ys)
    Z = sand_z(Xg, Yg) + 0.012
    tt = np.clip((Yg - y0) / (y1 - y0), 0, 1)
    a = np.sin(np.pi * tt ** 1.4) ** 1.5 * 0.5 * (0.75 + 0.25 * noise(Xg, Yg, 0.6, seed=17).clip(-1, 1))  # soft at both ends, patchy
    c = np.concatenate([np.tile(rgb(B["water"]) * 0.8, (Xg.size, 1)), a.reshape(-1, 1)], 1)
    V = np.stack([Xg, Yg, Z], -1).reshape(-1, 3)
    mob = NP.mesh(V, NP.grid_faces(n[1], n[0])[:, ::-1], colors=c, material="satin", roughness=0.22,
                  reflectance=0.3)
    return mob


WAVES = [  # (wavelength m, heading deg from +y toward shore, kA, phase)
    (14.0, 0.0, 0.16, 0.0), (7.5, 14.0, 0.12, 1.3), (4.2, -22.0, 0.10, 2.1), (2.3, 38.0, 0.09, 0.7),
    (1.3, -55.0, 0.08, 2.9), (0.8, 70.0, 0.13, 4.0), (0.55, -80.0, 0.13, 5.1), (0.4, 25.0, 0.12, 0.4),
]
GRAV = 9.81


def sea_points(x0, y0, t):
    Xs, Ys, Zs = x0.copy(), y0.copy(), np.zeros_like(x0)
    damp_long = np.clip(y0 / 14.0, 0.06, 1.0) ** 1.3  # big swell calms right down near the shore (troughs must not bare the sand)
    J = np.ones_like(x0)
    for lam, hd, kA, ph in WAVES:
        damp = damp_long if lam > 2.0 else np.clip(y0 / 2.5, 0.25, 1.0)  # small chop survives inshore
        k = 2 * np.pi / lam; A = kA / k; w = np.sqrt(GRAV * k)
        d = np.array([np.sin(hd * DEG), -np.cos(hd * DEG)])  # travelling toward the shore (-y)
        th = k * (d[0] * x0 + d[1] * y0) - w * t + ph
        Xs -= damp * A * d[0] * np.sin(th)
        Ys -= damp * A * d[1] * np.sin(th)
        Zs += damp * A * np.cos(th)
        J -= damp * kA * np.cos(th)
    return Xs, Ys, Zs, J


def sea(t=0.0, x=(-140, 140), y=(-5.0, 260), n=(900, 760), surge=0.0, breaker=None):
    """Gerstner night sea; vertices packed densely near the shore and the camera."""
    xs = x[1] * np.sinh(3.2 * np.linspace(-1, 1, n[0])) / np.sinh(3.2)  # dense near x = 0, no sliver faces
    u = np.linspace(0, 1, n[1])
    ys = y[0] + (y[1] - y[0]) * u ** 2.0  # one smooth spacing law (the old two-part law left sliver rows: a seam)
    X0, Y0 = np.meshgrid(xs, ys)
    Xs, Ys, Zs, J = sea_points(X0, Y0, t)
    Zs = Zs - 0.02
    # shore break: a breaking crest line ~3 m out (ragged), white water from it to the shore
    brk = 3.0 + 0.5 * np.sin(0.23 * X0 + 1.1) + 0.3 * np.sin(0.71 * X0)
    nz = noise(X0, Y0, 0.9, seed=5)
    band = np.exp(-((Y0 - brk) / 0.45) ** 2) * np.clip(0.75 + 0.5 * nz, 0, 1.2)
    white = np.clip((brk - Y0) / brk, 0, 1) * np.clip(-0.25 + 0.5 * noise(X0, Y0, 0.35, seed=9), 0, 0.45)  # streaks of white water, not a sheet
    Zs = Zs + 0.42 * np.exp(-((Y0 - brk - 0.3) / 0.7) ** 2)  # the crest stands up a little
    if breaker is not None:  # a wave breaking along the shore, its white front running sideways
        run = np.exp(-((X0 - breaker) / 5.0) ** 2) * (X0 < breaker + 4)
        tail = np.clip((breaker - X0) / 25.0, 0, 1) * (X0 < breaker) * np.exp(-np.clip(breaker - X0, 0, None) / 18)
        band = band * (1 + 1.6 * run + 0.8 * tail)
        Zs = Zs + 0.25 * run * np.exp(-((Y0 - brk) / 0.8) ** 2)
    if surge:  # the swash: the water level near the shore lifts and runs up the sloping sand
        Zs = Zs + surge * np.exp(-np.clip(Y0, 0, None) / 3.0)
    sz = sand_z(X0, Y0)
    wash = np.exp(-np.clip(Zs - sz, 0, None) / 0.025) * (Y0 < 1.0)  # thin water over sand: foam lace
    foam = np.clip((0.45 - J) / 0.35, 0, 1) * 0.5 + band + white + 0.9 * wash * np.clip(0.6 + 0.6 * noise(X0, Y0, 0.3, seed=13), 0, 1)
    foam = np.clip(foam, 0, 1)[..., None]
    foam = np.clip(foam, 0, 1)
    wc = rgb(B["water"])
    if "water_far" in B:  # dusk: the far sea takes the sky's colour, the near sea stays blue
        k = (np.clip(Y0 / B.get("water_far_at", 140.0), 0, 1) ** 0.6)[..., None]
        wc = wc * (1 - k) + rgb(B["water_far"]) * k
    c = wc * (1 - foam) + rgb(B["foam"]) * 1.0 * foam
    c = np.concatenate([c.reshape(-1, 3), np.ones((c[..., 0].size, 1))], 1)
    V = np.stack([Xs, Ys, Zs], -1).reshape(-1, 3)
    return NP.mesh(V, NP.grid_faces(n[1], n[0])[:, ::-1], colors=c, material="satin",
                   roughness=B["water_rough"], reflectance=B["water_refl"])


def swash(reach=1.6, x=(-30, 30), n=(160, 36), t=0.0, seed=3):
    """The sheet of water running up the sand: a thin translucent layer from the shore to
    y = -reach, ragged foam lace at its edge."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(*x, n[0]); s = np.linspace(0, 1, n[1])
    Xg, Sg = np.meshgrid(xs, s)
    edge = -reach * (1 + 0.12 * np.sin(0.9 * Xg + 1.7) + 0.06 * np.sin(2.3 * Xg + t * 3))
    Yg = 0.2 + (edge - 0.2) * Sg
    Z = sand_z(Xg, Yg) + 0.018 * (1 - Sg) + 0.006
    lace = np.clip((Sg - 0.78) / 0.18, 0, 1) * (0.6 + 0.4 * np.sin(7 * Xg + rng.uniform(0, 6)) ** 2)
    col = rgb(B["water"]) * 1.6 * (1 - lace[..., None]) + rgb(B["foam"]) * 0.95 * lace[..., None]
    alpha = np.clip(0.9 - 0.5 * Sg + 0.5 * lace, 0, 1) * np.clip((1 - Sg) / 0.06, 0, 1).clip(0, 1) ** 0.2
    c = np.concatenate([col.reshape(-1, 3), alpha.reshape(-1, 1)], 1)
    V = np.stack([Xg, Yg, Z], -1).reshape(-1, 3)
    return NP.mesh(V, NP.grid_faces(n[1], n[0])[:, ::-1], colors=c, material="satin", roughness=0.3,
                   reflectance=0.18)


def pebbles(eye, n=160, seed=4):
    """Small stones and shell bits scattered near the lens (1-3 cm), so the near sand has scale."""
    rng = np.random.default_rng(seed)
    e = np.asarray(eye, float)
    P = np.stack([e[0] + rng.uniform(-2.5, 2.5, n), e[1] + rng.uniform(0.6, 5.0, n)], 1)
    P = P[P[:, 1] < -0.4]
    if not len(P):
        return m.Group()
    D, UV, F = NP.sphere_grid(10, 16)
    Vs, Fs, Cs = [], [], []
    for k, (x, y) in enumerate(P):
        r = rng.uniform(0.006, 0.02) * np.array([1.0, rng.uniform(0.6, 1.0), rng.uniform(0.35, 0.6)])
        c = np.array([x, y, sand_z(x, y) + r[2] * 0.3])
        Vs.append(D * r + c); Fs.append(F + k * len(D))
        g = rng.uniform(0.18, 0.55)
        Cs.append(np.tile([g, g * 0.97, g * 0.92, 1.0], (len(D), 1)))
    return NP.mesh(np.concatenate(Vs), np.concatenate(Fs), colors=np.concatenate(Cs), material="satin",
                   roughness=0.55, reflectance=0.3)


def headland():
    """A low dark hill silhouette far left, hazed into the night."""
    xs = np.linspace(-260, -60, 120); ys = np.linspace(120, 220, 30)
    Xg, Yg = np.meshgrid(xs, ys)
    Z = 22 * np.exp(-((Xg + 170) / 70) ** 2) * (0.7 + 0.3 * np.sin(Xg * 0.05)) * np.clip((Yg - 120) / 30, 0, 1) - 2
    V = np.stack([Xg, Yg, Z], -1).reshape(-1, 3)
    return NP.mesh(V, NP.grid_faces(30, 120)[:, ::-1], colors=np.r_[rgb(B.get("headland", "#0B1220")), 1.0], material="matte",
                   roughness=1.0, reflectance=0.05)


def beach_moon(dist=None, r=None, dir_=None):
    d = unit(dir_ or B["moon_dir"])
    dist = dist or B["moon_dist"]
    if B.get("dusk"):
        return _dusk_moon(r or B["moon_r"], d * dist, -d), d * dist
    return NP.moon(radius=r or B["moon_r"], center=d * dist, relief=0.0, n=(96, 192), face=-d, lit=False,
                   gain=B.get("moon_gain", 1.15)), d * dist


def _ramp(x, stops):
    """Piecewise-linear colour ramp: stops = [(x, "#hex"), ...] sorted by x."""
    xs = np.array([p for p, _ in stops]); cs = np.array([rgb(h) for _, h in stops])
    return np.stack([np.interp(x, xs, cs[:, i]) for i in range(3)], -1)


def dusk_dome(radius=450.0, n=(180, 240)):
    """Unlit sky at dusk, vertex-coloured. Facing the Moon (+y, east): the blue-grey band of
    Earth's shadow on the horizon, the pink 'belt of Venus' above it, soft blue overhead.
    Behind the camera (-y, west): the warm glow where the Sun has just set."""
    D, UV, F = NP.sphere_grid(*n)
    el = np.degrees(np.arcsin(np.clip(D[:, 2], -1, 1)))
    east = _ramp(el, DUSK["sky_east"]); west = _ramp(el, DUSK["sky_west"])
    w = ((1 - D[:, 1]) / 2) ** 1.6  # 0 toward the Moon, 1 toward the sunset
    c = east * (1 - w)[:, None] + west * w[:, None]
    c = np.concatenate([c, np.ones((len(c), 1))], 1)
    return NP.mesh(D * radius, F[:, ::-1], colors=c, lit=False)


def use_dusk():
    """Switch the beach to its dusk grade (draft 3 hook): updates B in place, so every beach
    part built after this call uses it."""
    B.update({k: v for k, v in DUSK.items() if not k.startswith("sky_")})
    B["dusk"] = True


def beach(scene, t=0.0, moon_dist=None, swash_reach=1.6, eye=(0.0, -6.0, 0.9)):
    """Adds the whole beach world. Returns the Moon's centre."""
    if B.get("dusk"):
        return _beach_dusk(scene, t, moon_dist, swash_reach, eye)
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = B["exposure"], B["bloom"], B["ssao"]
    moon, mc = beach_moon(dist=moon_dist)
    d = unit(B["moon_dir"])
    # the Moon is the key: a spotlight from its direction (a SunLight's shadow map would take in the dome)
    scene.add(m.SpotLight(np.asarray(eye) + d * 120, toward=np.asarray(eye) + np.array([0, 4, 0]), color=B["key"],
                          intensity=B["key_i"] * 120 ** 2, radius=2000, angle=35 * DEG, softness=0.4),
              m.AmbientLight(color=B["fill"], intensity=B["env"]))
    import os
    drop = os.environ.get("DROP", "swash").split(",")  # the swash sheet read as a glowing slab: off
    parts = dict(pebbles=lambda: pebbles(eye), dome=lambda: NP.sky_dome(450, gain=0.5), headland=headland, sand=sand, sheen=wet_sheen,
                 sea=lambda: sea(t), swash=lambda: swash(swash_reach, t=t), moon=lambda: moon)
    for k, f in parts.items():
        if k not in drop:
            scene.add(f())
    return mc


DUSK = X["beach_dusk"]


@lru_cache(None)
def _dusk_moon_texture():
    """The LRO Moon as it looks in a bright dusk sky: the sky's light lies over it (screen blend),
    so contrast drops, the maria fade and the whole disc goes pale and warm (low, reddened light)."""
    a = NP.image("moon/lroc_color_poles_4k.tif", size=(2048, 1024)).astype(float)[..., :3] / 255
    L = a.mean(-1, keepdims=True)
    a = L.mean() + (L - L.mean()) * DUSK["moon_contrast"] + 0.08 * (a - L)
    a = np.clip(a * DUSK["moon_gain_dusk"], 0, 1) * np.asarray(DUSK["moon_tint"])
    h = rgb(DUSK["moon_haze"]) * DUSK["moon_haze_k"]
    a = 1 - (1 - a) * (1 - h)
    return NP.rgba(a)


def _dusk_moon(r, center, face):
    D, UV, F = NP.sphere_grid(96, 192)
    f = unit(face); z = np.array([0.0, 0, 1]); z = unit(z - (z @ f) * f); y = np.cross(z, f)
    V = (D * r) @ np.stack([f, y, z], 1).T + np.asarray(center, float)
    moon = NP.mesh(V, F, uvs=UV, texture=_dusk_moon_texture(), lit=False)
    # a faint glow in the haze around the limb (thin air scatters a little of its light)
    n_r, n_a = 24, 128
    rr = np.linspace(1.0, 1.0 + DUSK["moon_glow_w"], n_r); aa = np.linspace(0, 2 * np.pi, n_a)
    Rg, Ag = np.meshgrid(rr, aa, indexing="ij")
    c0 = np.asarray(center, float) - f * r * 0.2  # just behind the limb plane
    P = c0 + r * (Rg[..., None] * (np.cos(Ag)[..., None] * y + np.sin(Ag)[..., None] * z))
    al = DUSK["moon_glow_a"] * (1 - (Rg - 1) / DUSK["moon_glow_w"]) ** 2.2
    col = np.concatenate([np.tile(rgb(DUSK["moon_glow"]), (al.size, 1)), al.reshape(-1, 1)], 1)
    glow = NP.mesh(P.reshape(-1, 3), NP.grid_faces(n_r, n_a), colors=col, lit=False)
    return m.Group(glow, moon)


def _beach_dusk(scene, t, moon_dist, swash_reach, eye):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = B["exposure"], B["bloom"], B["ssao"]
    moon, mc = beach_moon(dist=moon_dist)
    e = np.asarray(eye, float)
    sun = unit(DUSK["sun_dir"])  # low, behind the camera: long warm light on the sand and foam
    scene.add(m.SpotLight(e + sun * 120, toward=e + np.array([0, 6, 0]), color=B["key"],
                          intensity=B["key_i"] * 120 ** 2, radius=2000, angle=40 * DEG, softness=0.5),
              m.AmbientLight(color=B["fill"], intensity=B["env"]))
    import os
    drop = os.environ.get("DROP", "swash").split(",")
    parts = dict(pebbles=lambda: pebbles(eye), dome=dusk_dome, headland=headland, sand=sand, sheen=wet_sheen,
                 sea=lambda: sea(t), swash=lambda: swash(swash_reach, t=t), moon=lambda: moon)
    for k, f in parts.items():
        if k not in drop:
            scene.add(f())
    return mc


# ── Moon surface (1 unit = 1 m) ─────────────────────────────────────────────────
REFLECTOR = np.array([0.0, 0.0, 0.0])  # foot of the reflector
BOOT = np.array([-0.55, -0.35])  # centre of the boot print
BOOT_YAW = 0.5


def _craters(seed=12, n=60, area=40.0):
    rng = np.random.default_rng(seed)
    c = rng.uniform(-area, area, (n, 2))
    r = np.exp(rng.uniform(np.log(0.25), np.log(3.5), n))
    keep = np.hypot(c[:, 0], c[:, 1]) > r + 1.2  # keep the stage around the reflector clear
    return c[keep], r[keep]


CRATERS = _craters()


def boot_depth(x, y):
    """Apollo-style boot print: an oval sole 0.33 x 0.13 m pressed 2.5 cm, with cross ridges."""
    c, s = np.cos(BOOT_YAW), np.sin(BOOT_YAW)
    u = (x - BOOT[0]) * c + (y - BOOT[1]) * s
    v = -(x - BOOT[0]) * s + (y - BOOT[1]) * c
    w = 0.062 * (1 - 0.16 * np.tanh(u / 0.08)) * (1 - 0.22 * np.exp(-((u + 0.03) / 0.05) ** 2))  # heel + waist
    q = np.sqrt((u / 0.165) ** 2 + (v / w) ** 2)
    inside = np.clip((1.0 - q) / 0.035, 0, 1)  # steep wall, flat floor
    lug = 0.5 + 0.5 * np.sin(2 * np.pi * (u + 0.25 * np.abs(v)) / 0.026)  # chevron lugs
    ridges = 0.007 * np.clip((lug - 0.45) / 0.1, 0, 1)
    rim = 0.004 * np.exp(-((q - 1.06) / 0.05) ** 2)
    return (-0.022 + ridges) * inside + rim


def regolith_h(x, y):
    h = 0.008 * noise(x, y, 1.6, seed=21) + 0.004 * noise(x, y, 0.25, seed=31)
    for (cx, cy), r in zip(CRATERS, CRATERS_R):
        d = np.hypot(x - cx, y - cy) / r
        h = h + r * (-0.18 * np.clip(1 - d ** 2, 0, 1) + 0.05 * np.exp(-((d - 1.0) / 0.22) ** 2))
    return h + boot_depth(x, y)


CRATERS, CRATERS_R = CRATERS


def regolith(near=4.0, far=60.0):
    """Tiles of the gravelly-sand scan, greyed to regolith: 0.5 m tiles near (dense), 3 m tiles far."""
    t = tex("textures/gravelly_sand_diff_2k.jpg", gain=MS["regolith_gain"], gamma=1.1, sat=0.0)
    disp = hmap("textures/gravelly_sand_disp_2k.jpg")
    Vs, Fs, UVs = [], [], []
    for tile, k0, lo, hi in ((0.5, 44, -near, near), (3.0, 10, -far, far)):
        for x0 in np.arange(lo, hi, tile):
            for y0 in np.arange(lo, hi, tile):
                near_boot = tile < 1 and abs(x0 + 0.25 - BOOT[0]) < 0.5 and abs(y0 + 0.25 - BOOT[1]) < 0.5
                k = 170 if near_boot else k0
                F0 = NP.grid_faces(k, k)[:, ::-1]
                g = np.linspace(0, 1, k)
                U, Vv = np.meshgrid(g, g)
                if tile > 1 and abs(x0 + tile / 2) < near - 1.2 and abs(y0 + tile / 2) < near - 1.2:
                    continue  # under the near patch
                Xg = x0 + U * tile * 1.004
                Yg = y0 + Vv * tile * 1.004
                Z = regolith_h(Xg, Yg) + (0.012 if tile < 1 else 0.0) * (
                    sample(disp, U.ravel(), 1 - Vv.ravel()).reshape(U.shape) - 0.5)
                if tile > 1:
                    Z = Z - 0.004
                Fs.append(F0 + sum(len(v) for v in Vs))
                Vs.append(np.stack([Xg, Yg, Z], -1).reshape(-1, 3))
                UVs.append(np.stack([U, 1 - Vv], -1).reshape(-1, 2))
    return NP.mesh(np.concatenate(Vs), np.concatenate(Fs), uvs=np.concatenate(UVs), texture=t, material="matte",
                   roughness=1.0, reflectance=0.05)


def _box(c, size, R=np.eye(3)):
    """A box with its own 4 vertices per face (flat shading, no shared-normal artefacts)."""
    c = np.asarray(c, float); h = np.asarray(size, float) / 2
    V, F = [], []
    for ax in range(3):
        for sgn in (-1, 1):
            n = np.zeros(3); n[ax] = sgn
            u = np.zeros(3); u[(ax + 1) % 3] = 1
            w = np.cross(n, u)
            q = [n * h + (a * u + b * w) * h for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            k = len(V)
            V += q
            F += [[k, k + 1, k + 2], [k, k + 2, k + 3]]
    return np.array(V) @ R.T + c, np.array(F)


def _merge(parts):
    Vs, Fs, n = [], [], 0
    for V, F in parts:
        Vs.append(V); Fs.append(F + n); n += len(V)
    return np.concatenate(Vs), np.concatenate(Fs)


def reflector(tilt_deg=25.0, glint=-1):
    """LRRR-style reflector: a 46 cm square aluminium tray of 10 x 10 glass corner cubes, tilted
    toward Earth on a rear strut, on a low base plate. `glint` = index of a flashing cube."""
    a = tilt_deg * DEG
    R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    c = REFLECTOR + np.array([0, 0, 0.22])
    # tray: a plate with a raised machined rim (four bars) round the cube field
    frame = [_box(c + R @ [0, 0, -0.01], (0.50, 0.50, 0.03), R)]
    for dx, dy, sx, sy in ((0, 0.235, 0.50, 0.03), (0, -0.235, 0.50, 0.03), (0.235, 0, 0.03, 0.50), (-0.235, 0, 0.03, 0.50)):
        frame.append(_box(c + R @ [dx, dy, 0.022], (sx, sy, 0.028), R))
    # hinge brackets at the tray's sides, a rear strut, and two front feet
    hinge = [_box(REFLECTOR + [sx * 0.275, -0.05, 0.13], (0.02, 0.12, 0.2)) for sx in (-1, 1)]
    hinge += [_box(REFLECTOR + [sx * 0.275, -0.05, 0.22], (0.035, 0.035, 0.035)) for sx in (-1, 1)]
    legs = [_box(REFLECTOR + [0, 0.17, 0.11], (0.04, 0.04, 0.18)), _box(REFLECTOR + [-0.2, -0.17, 0.06], (0.03, 0.03, 0.08)),
            _box(REFLECTOR + [0.2, -0.17, 0.06], (0.03, 0.03, 0.08))]
    V, F = _merge(frame + hinge + legs)
    metal = NP.mesh(V, F, colors=[0.80, 0.80, 0.78], material="brushed", roughness=0.28, reflectance=0.95)
    # base plate with regolith dust settled on it (darker, warmer towards the edges)
    Vb, Fb = _box(REFLECTOR + [0, 0, 0.018], (0.66, 0.58, 0.03))
    edge = np.clip(np.maximum(np.abs(Vb[:, 0]) / 0.33, np.abs(Vb[:, 1]) / 0.29), 0, 1)
    cb = np.array([0.72, 0.72, 0.70]) * (1 - 0.35 * edge[:, None]) + np.array([0.42, 0.40, 0.37]) * 0.35 * edge[:, None]
    base = NP.mesh(Vb, Fb, colors=np.concatenate([cb, np.ones((len(Vb), 1))], 1), material="satin", roughness=0.75,
                   reflectance=0.4)
    cubes = []
    s = 0.044
    ang = np.linspace(0, 2 * np.pi, 19)[:-1]
    ring = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1) * s * 0.42
    for i in range(10):
        for j in range(10):
            p = np.array([(i - 4.5) * s, (j - 4.5) * s, 0.0262])
            Vd = np.vstack([[0, 0, -0.004], ring]) + p  # a shallow cone: the corner cube's facets
            Fd = np.array([[0, k + 1, (k + 1) % 18 + 1] for k in range(18)])
            cubes.append((Vd @ R.T + c, Fd))
    V, F = _merge(cubes)
    glass = NP.mesh(V, F, colors=[0.05, 0.06, 0.08], material="satin", roughness=0.03, reflectance=1.0)
    g = m.Group(metal, base, glass)
    if glint >= 0:
        i, j = divmod(glint, 10)
        p = c + R @ np.array([(i - 4.5) * s, (j - 4.5) * s, 0.03])
        V, F = _box(p, (s * 0.8, s * 0.8, 0.004), R)
        g.add(NP.mesh(V, F, colors=[0.7, 1.0, 0.75], lit=False))
    return g


def moon_surface(scene, earth_dir=(0.25, 1.0, 0.30), earth_dist=60.0, earth_r=4.5):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = MS["exposure"], MS["bloom"], MS["ssao"]
    az, el = MS["sun_az"] * DEG, MS["sun_el"] * DEG
    sd = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
    scene.add(m.SpotLight(sd * 40, toward=(0, 0, 0), color=MS["sun_color"], intensity=MS["sun_i"] * 40 ** 2,
                          radius=400, angle=30 * DEG, softness=0.15),
              m.AmbientLight(color="#7FA2E0", intensity=MS["earthshine"]))
    scene.add(NP.star_dome(300))
    ed = unit(earth_dir)
    ec = ed * earth_dist
    scene.add(m.SpotLight(ec + sd * 30, toward=ec, color=MS["sun_color"], intensity=1.2 * 30 ** 2, radius=200,
                          angle=12 * DEG, softness=0.2, shadows=False))
    scene.add(NP.earth(center=ed * earth_dist, R=earth_r, lon0=-40))
    scene.add(regolith(), reflector())
    return ed * earth_dist


# ── hand (1 unit = 1 cm; the finger points up +z, its nail faces -y, toward the camera) ──
def _finger_r(z, L=9.0, r0=0.95, tip=0.85):
    """Half-width along the finger: knuckle bulges at the joints, a rounded tip."""
    r = r0 - 0.12 * z / L + 0.07 * np.exp(-((z - 0.3 * L) / 0.5) ** 2) + 0.06 * np.exp(-((z - 0.62 * L) / 0.45) ** 2)
    zt = L - tip
    cap = np.sqrt(np.clip(1 - ((z - zt) / tip) ** 2, 0, 1))
    return np.where(z > zt, r * cap, r)


SKIN = "#C08466"


def _finger_xy(Z, A, L, depth):
    """Cross-section: flatter on the nail (back, -y) side, a fuller pad on the palm (+y) side
    near the tip; joint creases on the back."""
    r = _finger_r(Z, L)
    pad = 1 + 0.16 * np.exp(-((Z - (L - 1.6)) / 1.1) ** 2) * np.clip(np.sin(A), 0, 1)
    back = 1 - 0.08 * np.clip(-np.sin(A), 0, 1)
    crease = 1 - 0.012 * np.clip(-np.sin(A), 0, 1) * sum(np.exp(-((Z - z) / 0.05) ** 2) for z in
                                                         (0.62 * L - 0.25, 0.62 * L, 0.62 * L + 0.22))
    rr = r * pad * back * crease
    return rr * np.cos(A), rr * np.sin(A) * depth


def finger(L=9.0, n=(260, 96), depth=0.84):
    zs = np.concatenate([np.linspace(0, L - 1.2, n[0] // 2, endpoint=False),
                         L - 1.2 + 1.2 * np.sin(np.linspace(0, 1, n[0] - n[0] // 2) * np.pi / 2)])
    zs[-1] = L - 1e-4
    a = np.linspace(0, 2 * np.pi, n[1] + 1)
    Z, A = np.meshgrid(zs, a, indexing="ij")
    Xp, Yp = _finger_xy(Z, A, L, depth)
    V = np.stack([Xp, Yp, Z], -1).reshape(-1, 3)
    base = rgb(SKIN)
    red = np.exp(-((Z - 0.62 * L) / 0.6) ** 2) * 0.5 + np.exp(-((Z - L) / 1.2) ** 2) * 0.6
    var = 0.06 * noise(Z * 3, A * 4, 0.6, seed=41)
    crease = sum(np.exp(-((Z - z) / 0.04) ** 2) for z in (0.62 * L - 0.25, 0.62 * L, 0.62 * L + 0.22)) * np.clip(-np.sin(A), 0, 1)
    c = base[None, None] * (1 + var[..., None]) + red[..., None] * np.array([0.06, -0.03, -0.03])
    c = c * (1 - 0.25 * crease[..., None])
    c = np.concatenate([np.clip(c, 0, 1).reshape(-1, 3), np.ones((V.shape[0], 1))], 1)
    F = NP.grid_faces(n[0], n[1] + 1)
    return NP.mesh(V, F, colors=c, material="satin", roughness=0.48, reflectance=0.35)


def nail(L=9.0, grow=0.0, depth=0.84, n=(90, 60)):
    """Nail plate: rounded outline (cuticle arc, curved sides), a shiny plate, and `grow` cm of white
    free edge past the fingertip, following the tip's curve."""
    bed_end = L - 0.6
    z0, z1 = L - 2.3, bed_end + grow + 0.12
    half = 0.9
    zs = np.linspace(z0 - 0.1, z1, n[0])
    a = np.linspace(-np.pi / 2 - half, -np.pi / 2 + half, n[1])
    Z, A = np.meshgrid(zs, a, indexing="ij")
    off = (A + np.pi / 2) / half  # -1..1 across the nail
    prox = z0 + 0.35 * off ** 2  # cuticle: an arc, lower in the middle
    dist = z1 - 0.28 * off ** 2  # free edge: rounded
    side = np.clip((1 - np.abs(off)) / 0.08, 0, 1)
    alpha = np.clip((Z - prox) / 0.05, 0, 1) * np.clip((dist - Z) / 0.04, 0, 1) * side
    zc = np.minimum(Z, bed_end)
    Xp, Yp = _finger_xy(zc, A, L, depth)
    lift = 1 + 0.035 / np.maximum(_finger_r(zc, L), 0.2)
    over = np.clip(Z - bed_end, 0, None)
    Xp, Yp = Xp * lift, Yp * lift + 0.02 * over
    V = np.stack([Xp, Yp, Z], -1).reshape(-1, 3)
    pink, white, lun = rgb("#DDA295"), rgb("#F2EBE1"), rgb("#EDD5CB")
    t = np.clip((Z - bed_end + 0.08) / 0.12, 0, 1)[..., None]
    lu = np.clip(1 - (Z - prox) / 0.45, 0, 1)[..., None] * 0.8
    c = (pink * (1 - t) + white * t) * (1 - lu) + lun * lu
    c = np.concatenate([c.reshape(-1, 3), alpha.reshape(-1, 1)], 1)
    F = NP.grid_faces(n[0], n[1])
    return NP.mesh(V, F, colors=c, material="satin", roughness=0.15, reflectance=0.7)


@lru_cache(None)
def _scan():
    d = np.load(MEDIA / "hand_scan.npz")
    return d["V"] / 10.0, d["F"]  # mm -> cm


# scan frame (after the plate cut): fingers toward +y, back of the hand +z. World for the shot:
# fingers up (+z), back of the hand toward the camera (-y).
SCAN_R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)
MIDDLE_TIP = np.array([-4.5, 75.7, 4.4]) / 10.0  # cm, scan frame


def hand_scan(color=SKIN, raw=False):
    """Artec 3D 'Top of hand' scan (CC BY 4.0, assets/media/CREDITS.md), in cm. Skin tone with
    slight variation: warmer at the knuckles and fingertips."""
    V, F = _scan()
    if not raw:
        V = V @ SCAN_R.T
    tip = MIDDLE_TIP @ SCAN_R.T if not raw else MIDDLE_TIP
    base = rgb(color)
    var = 0.05 * noise(V[:, 0], V[:, 2], 0.8, seed=51)
    c = base * (1 + var[:, None])
    c = np.concatenate([np.clip(c, 0, 1), np.ones((len(V), 1))], 1)
    return NP.mesh(V, F, colors=c, material="satin", roughness=0.45, reflectance=0.4)


def nail_growth(grow_mm=0.0):
    """The middle finger's nail growing past its tip: the scan's own nail faces at the tip, copied
    and slid `grow_mm` along the finger's axis, coloured as the white free edge (so the curvature
    is the real nail's)."""
    g = grow_mm / 10.0
    if g <= 1e-4:
        return m.Group()
    V, F = _scan()
    Wv = V @ SCAN_R.T
    tip = MIDDLE_TIP @ SCAN_R.T
    sel = np.linalg.norm(Wv - tip, axis=1) < 2.5
    c0 = Wv[sel].mean(0)
    ax = np.linalg.svd(Wv[sel] - c0)[2][0]
    ax = ax if ax @ (tip - c0) > 0 else -ax
    pr = (Wv - c0) @ ax
    tipS = pr[sel].max()
    fn = np.cross(Wv[F[:, 1]] - Wv[F[:, 0]], Wv[F[:, 2]] - Wv[F[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    fc = Wv[F].mean(1)
    toward = np.array([0, -1.0, 0])
    if np.median(fn[sel[F].all(1)] @ toward) < 0:
        fn = -fn
    band = (sel[F].all(1) & (np.abs(((fc - tip) @ np.cross(ax, toward))) < 0.42)
            & ((fc - c0) @ ax > tipS - min(g, 0.3) - 0.06) & ((fc - c0) @ ax < tipS - 0.02) & (fn @ toward > 0.25))
    Fb = F[band]
    used = np.unique(Fb)
    remap = -np.ones(len(Wv), int); remap[used] = np.arange(len(used))
    P = Wv[used] + ax * g + toward * 0.012
    col = rgb("#EDE4D8")
    return NP.mesh(P, remap[Fb], colors=np.r_[col, 1.0], material="satin", roughness=0.3, reflectance=0.5)


def hand_shot(scene, grow_mm=0.0, eye=(2.0, -12.0, 3.5), target=(-0.4, -0.6, 6.6)):
    """The hand raised to the night sky, back toward us; the Moon sits just above the middle
    fingertip. Moonlight rims the fingers; a weak warm fill from below-front."""
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = 1.35, 0.08, 0.5
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    scene.add(NP.sky_dome(4000, gain=0.5))
    tip = MIDDLE_TIP @ SCAN_R.T
    d = unit(tip + np.array([0.6, 0, 2.2]) - eye)  # the Moon just above-right of the fingertip
    mc = eye + d * 3000
    scene.add(NP.moon(radius=90.0, center=mc, relief=0.0, n=(96, 192), face=-d, lit=False, gain=1.15))
    scene.add(m.SpotLight(tip + d * 60, toward=tip - [0, 0, 3], color=B["key"], intensity=3.5 * 60 ** 2,
                          radius=400, angle=25 * DEG, softness=0.3),
              m.SpotLight(eye + np.array([-8.0, 2.0, -10.0]), toward=tip - [0, 0, 3], color="#FFC9A0",
                          intensity=1.0 * 16 ** 2, radius=200, angle=35 * DEG, softness=0.5, shadows=False),
              m.AmbientLight(color=B["fill"], intensity=0.3))
    scene.add(hand_scan(), nail_growth(grow_mm))
    return tip


# ── space (stylised: Earth R 1.6, Moon r 0.44 at 8.8; the orbit plane is x-z, spin axis +y) ──
# The Moon sits "up" (+z) on screen; it moves toward +x (forward). Earth spins the same way.
def space_rig(scene, target=(0, 0, 3.0), exposure=None, dist=40.0):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure or S["exposure"]
    cam.bloom, cam.ambient_occlusion = S["bloom"], S["ssao"]
    sun = unit(np.array([-0.9, -0.55, 0.25]))  # from the left and a little in front: a lit, readable Earth
    target = np.asarray(target, float)
    scene.add(m.EnvironmentLight(intensity=0.05),
              m.SpotLight(target + sun * dist, toward=target, color=S["sun_color"], intensity=S["sun_i"] * dist ** 2,
                          radius=10 * dist, angle=14 * DEG, softness=0.3, shadows=False),  # any mesh (even see-through water) casts a full shadow
              m.SunLight(np.array([0.6, -0.5, -0.3]), color=S["fill_color"], intensity=S["fill_i"], shadows=False))
    scene.add(NP.star_dome(220))
    return sun


def moon_pos(phi_deg=0.0, dist=None):
    """Moon on its orbit, phi measured from +z toward +x (forward)."""
    p = np.radians(phi_deg)
    return (dist or S["moon_dist"]) * np.array([np.sin(p), 0.0, np.cos(p)])


def _equirect_dirs(w, h):
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(h) + 0.5) / h * np.pi
    LON, LAT = np.meshgrid(lon, lat)
    return np.cos(LAT) * np.cos(LON), np.cos(LAT) * np.sin(LON), np.sin(LAT)


@lru_cache(None)
def _grid3(seed, n=96, blur=2.0):
    g = gaussian_filter(np.random.default_rng(seed).normal(size=(n, n, n)), blur, mode="wrap")
    return (g - g.mean()) / g.std()


def _noise3(x, y, z, scale, seed):
    """True 3D value noise (seamless on a sphere, no pole pinch). `scale` ~ feature size in units."""
    from scipy.ndimage import map_coordinates
    g = _grid3(seed)
    n = g.shape[0]
    f = 9.0 / scale
    P = [((np.asarray(c, float) + 2.0) * f).ravel() % n for c in (x, y, z)]
    return map_coordinates(g, P, order=1, mode="grid-wrap").reshape(np.shape(x))


@lru_cache(None)
def water_world_texture(w=2048, h=1024):
    """A drowned Earth: open ocean everywhere (the Blue Marble's own deep-ocean colour, with
    gentle large-scale variation), no coasts, islands or ice."""
    x, y, z = _equirect_dirs(w, h)
    v = _noise3(x, y, z, 0.8, 71)
    deep = np.array([0.02, 0.08, 0.22]); mid = np.array([0.04, 0.14, 0.33])
    t = np.clip(0.5 + 0.35 * v, 0, 1)[..., None]
    out = deep * (1 - t) + mid * t
    o = (np.concatenate([out, np.ones((h, w, 1))], -1) * 255).astype(np.uint8)
    o.setflags(write=False)
    return o


@lru_cache(None)
def cloud_texture(w=2048, h=1024, cover=0.62):
    """Cloud alpha generated on the sphere itself (no pole streaks, no seam)."""
    x, y, z = _equirect_dirs(w, h)
    # domain warp: swirls
    wx = x + 0.12 * _noise3(x, y, z, 0.3, 91); wy = y + 0.12 * _noise3(x, y, z, 0.3, 92); wz = z + 0.12 * _noise3(x, y, z, 0.3, 93)
    n = sum(_noise3(wx, wy, wz, sc, 81 + 3 * i) * amp for i, (sc, amp) in
            enumerate(((0.45, 1.0), (0.22, 0.5), (0.11, 0.25))))
    n = n / 1.4
    band = 0.15 * np.cos(3 * np.arcsin(np.clip(z, -1, 1)))  # a little more cloud in the storm belts
    a = np.clip((n + band - (1 - cover) * 0.9) / 1.2, 0, 1) ** 0.9  # soft, wispy edges
    o = np.ones((h, w, 4))
    o[..., 3] = gaussian_filter(a, 3.0, mode=("nearest", "wrap")) * 0.72
    o = (o * 255).astype(np.uint8)
    o.setflags(write=False)
    return o


def earth_body(R=None, spin=0.0, clouds=True, pole_y=False, water_world=False, tilt=0.8):
    """newton-moon's Earth (Blue Marble + clouds). The pole leans `tilt` rad off the orbit's
    normal, so the texture's pole pinch never faces the camera."""
    R = R or S["R"]
    if water_world:
        g = m.Group(NP.globe((0, 0, 0), R, water_world_texture(), lon0=-20 + spin,
                             material=dict(roughness=0.5, reflectance=0.4)))
        if clouds:
            g.add(NP.globe((0, 0, 0), R * 1.01, NP.cloud_alpha(), n=(120, 240), lon0=-20 + spin + 37,
                           material=dict(roughness=0.95, reflectance=0.2)))
    else:
        g = NP.earth(center=(0, 0, 0), R=R, lon0=-20 + spin, clouds=clouds)
    if pole_y:
        g.rotate(np.pi / 2 - tilt, axis=np.array([1.0, 0, 0]), about_point=np.zeros(3))
    return g


def atmosphere(toward_cam, R=None, opacity=1.0):
    """newton-moon's soft atmosphere: a camera-facing glow just behind the globe."""
    R = R or S["R"]
    t = unit(toward_cam)
    return NP.sprite(-t * 0.05, 2 * R / 0.8, NP.halo_texture(), t, opacity=opacity)


def tide_dir(moon_phi=0.0, lead_deg=0.0):
    p = np.radians(moon_phi + lead_deg)
    return np.array([np.sin(p), 0.0, np.cos(p)])


def water_shell(R=None, bulge=None, axis=(0, 0, 1), near_only=False, cover=1.0, opacity=None, n=(160, 320)):
    """The sea as one lit, see-through shell over the Earth. Two bulges along `axis` (+ near,
    - far), heights `bulge`*R (exaggerated). `cover` 0..1 raises the sea over the land."""
    R = R or S["R"]
    b = S["bulge"] if bulge is None else bulge
    D, UV, F = NP.sphere_grid(*n)
    ax = unit(axis)
    c = D @ ax
    shape = np.clip(c, 0, 1) ** 2 + (0 if near_only else 1) * np.clip(-c, 0, 1) ** 2  # 1 at each crest
    h = shape ** 1.6
    ripple = 0.0012 * _noise3(D[:, 0], D[:, 1], D[:, 2], 0.08, 61) + 0.0006 * _noise3(D[:, 0], D[:, 1], D[:, 2], 0.04, 62)
    r = R * 1.004 + b * R * h + R * ripple * np.clip(h / 0.15, 0, 1)
    V = D * r[:, None]
    deep, lit = np.array([0.03, 0.11, 0.28]), np.array([0.06, 0.22, 0.48])
    hi = np.clip(h / 0.6, 0, 1)[:, None]  # heaped water: the same sea, a touch lighter where it is deep
    cc = deep * (1 - hi) + lit * hi
    a0 = S["shell_opacity"] if opacity is None else opacity
    a = (np.clip(h / 0.25, 0, 1) ** 1.5 * 0.97)[:, None]  # clear over the planet, solid sea on the heaps
    return NP.mesh(V, F, colors=np.concatenate([cc, a], 1), material="satin", roughness=0.07, reflectance=0.75)


def crest(axis, R=None, bulge=None, far=False):
    R = R or S["R"]
    b = S["bulge"] if bulge is None else bulge
    d = unit(axis) * (-1 if far else 1)
    return d * R * (1.02 + b)


def glow_line(a, b, color, r=0.035, opacity=1.0):
    pts = np.array([a, b], float)
    V, F, U = NP.tube_blocks(pts, lambda t: r + 0 * t, 12, 100.0)
    mob = NP.mesh(V, F, colors=np.r_[rgb(color), opacity], lit=False)
    return mob


def glow_arrow(a, b, color, r=0.035, head=0.28, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    g = m.Group(glow_line(a, b - d * head * 0.9, color, r, opacity))
    g.add(NP.cone_head(b, d, head, r * 3.2, rgb(color), opacity=opacity))
    return g


def pull(on, toward, color, r=0.03, opacity=1.0, gap=0.5, head_at=1.5):
    """A pull acting ON `on` toward `toward`: a thin line between them, with the arrow head near
    `on` pointing at `toward` (the force on the body, drawn where it acts)."""
    on, toward = np.asarray(on, float), np.asarray(toward, float)
    d = unit(toward - on)
    g = m.Group(glow_line(on + d * gap, toward, color, r * 0.8, opacity * 0.8))
    g.add(NP.cone_head(on + d * head_at, d, 0.42, r * 3.6, rgb(color), opacity=opacity))
    return g


def orbit_path(dist=None, color=None, r=0.02, opacity=0.6, arc=(-180, 180)):
    a = np.radians(np.linspace(*arc, 361))
    dd = dist or S["moon_dist"]
    pts = np.stack([dd * np.sin(a), 0 * a, dd * np.cos(a)], 1)
    V, F, U = NP.tube_blocks(pts, lambda t: r + 0 * t, 8, 3.0)
    return NP.mesh(V, F, colors=np.r_[rgb(color or LOOK.q("path")), opacity], lit=False)


def space_moon(phi=0.0, dist=None):
    c = moon_pos(phi, dist)
    return NP.moon(radius=S["moon_r"], center=c, relief=3.0, n=(128, 256), face=-unit(c) + [0, -0.6, 0]), c


def _tide_r(D, axis, R, b):
    c = D @ unit(axis)
    return R * 1.03 + b * R * (c ** 2) ** 1.3  # smooth prolate envelope, crests on both ends


def water_envelope(axis=(0, 0, 1), R=None, bulge=None, n=(160, 320)):
    """Option 'glass': a smooth, clear water envelope: faint blue body, brighter toward its rim
    (where you look through more water), crisp specular. Earth stays fully visible inside."""
    R = R or S["R"]
    b = S["bulge"] if bulge is None else bulge
    D, UV, F = NP.sphere_grid(*n)
    r = _tide_r(D, axis, R, b)
    heap = np.clip((r - R * 1.03) / (b * R + 1e-9), 0, 1)
    col = np.tile([0.30, 0.62, 1.0], (len(D), 1))
    a = (0.30 * np.clip((heap - 0.08) / 0.92, 0, 1) ** 0.6)[:, None]  # clear where it hugs the Earth, water on the heaps
    return NP.mesh(D * r[:, None], F, colors=np.concatenate([col, a], 1), material="satin", roughness=0.06,
                   reflectance=0.85)


def tide_outline(axis=(0, 0, 1), view=(0, -1, 0), R=None, bulge=None, color="#5CB8FF", r_line=0.022):
    """Option 'line': the tide as one thin glowing outline: the envelope's cross-section in the
    orbit plane (x-z), drawn as a tube, plus a very faint fill."""
    R = R or S["R"]
    b = S["bulge"] if bulge is None else bulge
    t = np.linspace(0, 2 * np.pi, 400)
    D = np.stack([np.sin(t), 0 * t, np.cos(t)], 1)
    r = _tide_r(D, axis, R, b)
    pts = D * r[:, None] + np.array([0, -R * 0.0, 0])
    V, F, U = NP.tube_blocks(pts, lambda u: r_line + 0 * u, 10, 2.0)
    line = NP.mesh(V, F, colors=np.r_[rgb(color), 1.0], lit=False)
    # faint fill disc behind the Earth's outline, in the orbit plane
    Vd = np.vstack([[0, 0.02, 0], pts]); Fd = np.array([[0, k + 1, (k + 1) % len(pts) + 1] for k in range(len(pts))])
    fill = NP.mesh(Vd, Fd, colors=np.r_[rgb(color), 0.12], lit=False)
    return m.Group(fill, line)
