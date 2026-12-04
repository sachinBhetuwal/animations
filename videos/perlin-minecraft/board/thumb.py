"""Poster thumbnail: a huge voxel mountain, half of it still raw black/white static.
    python board/thumb.py <variant> [width]      -> build/thumb/plate_<variant>.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import blocks as B
import world as W
from kit import three
from kit.stills import grab

DEG = m.DEGREES
# daylight palette for the cover (same strata recipe as the video, pushed for card size)
_COL = {B.MEADOW: "#48B02A", B.SOIL_M: "#2C821C", B.ROCK: "#626878", B.SOIL_R: "#525766", B.SNOW: "#FFFFFF",
        B.STONE: "#8A5A33", B.WATER: "#2F86E0"}
B.kind_colors = lambda: {k: B._rgb(v) for k, v in _COL.items()}
b = 0.18
N, D, PEAK = 72, 56, 40  # columns (x), rows (y), peak height in blocks
CUT = 1.0  # block x (from centre) where the mountain breaks into static

# phi, theta, zoom, focal, peak screen (x, y)
V = {"h": (96, -104, 1.05, 14, (-0.35, 1.9)),
     "j": (97, -115, 1.08, 13, (-0.2, 1.4)),
     "i": (99, -100, 1.1, 12, (-0.4, 1.9)),
}


def heights():
    x = np.arange(N) - N / 2 + 0.5
    y = np.arange(D) - D / 2 + 0.5
    X, Y = np.meshgrid(x, y, indexing="ij")
    n = W.fbm(X + 211.3, Y + 97.7, 4)
    n2 = W.fbm(X * 1.7 + 40, Y * 1.7 + 11, 3)

    def cone(cx, cy, r, h, p):
        return h * np.clip(1 - np.hypot(X - cx, (Y - cy) * 1.15) / r, 0, 1) ** p

    main = cone(-2, 2, 31, PEAK, 1.18)
    side = np.maximum(cone(-22, 6, 18, 19, 1.2), cone(19, 8, 20, 23, 1.2))
    base = np.maximum(main, side)
    h = 3 + base + n * (0.25 + base / PEAK * 0.55) + n2 * 0.25
    return np.maximum(1, np.round(h)).astype(int), X, Y


def terrain():
    hs, X, Y = heights()
    H = int(hs.max())
    k = np.arange(H)[None, None, :]
    h = hs[..., None]
    jag = (W.perlin2(X / 3.1 + 5, Y / 3.1 + 9, 5) * 7)[..., None]
    snow = k + jag * 1.5 > H * 0.60
    rock = k + jag > H * 0.37
    top = k == h - 1
    kind = np.where(rock, B.ROCK, np.where(k >= h - 3, B.SOIL_M, B.STONE))
    kind = np.where(top & ~rock, B.MEADOW, kind)
    # snow lies on the upper faces: the top few blocks of each high column
    kind = np.where(snow & (k >= h - 3), B.SNOW, kind)
    kind = np.where(k < h, kind, B.AIR).astype(np.int8)
    return kind, hs, H


def cubes(centres, sizes, shade):
    """Unlit cubes with a fixed per-face shade (so static keeps true black and white)."""
    corners = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
    faces = [((0, 1, 3, 2), .72), ((4, 6, 7, 5), .72), ((0, 4, 5, 1), .9), ((2, 3, 7, 6), .9),
             ((0, 2, 6, 4), .55), ((1, 5, 7, 3), 1.0)]
    Vs, Cs = [], []
    for idx, f in faces:
        Vs.append(centres[:, None] + corners[list(idx)][None] * sizes[:, None, None])
        Cs.append(np.repeat(np.clip(shade * f, 0, 1)[:, None], 4, 1))
    Vq = np.concatenate(Vs).reshape(-1, 3)
    Cq = np.concatenate(Cs).reshape(-1, 3)
    s = np.arange(len(Vq) // 4) * 4
    F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1)])
    return m.MeshMobject(Vq, F, vertex_colors=np.c_[Cq, np.ones(len(Vq))])


def mountain():
    kind, hs, H = terrain()
    rng = np.random.default_rng(4)
    i, j, k = np.indices(kind.shape)
    x = i - N / 2 + 0.5
    # ragged front between solid blocks and static
    edge = CUT + (k - H / 2) * 0.22 + 3.5 * W.perlin2(k / 6.3, j / 7.1, 6)
    d = x - edge
    p_static = np.clip((d + 4) / 8, 0, 1)
    noisy = (kind != B.AIR) & (rng.random(kind.shape) < p_static)
    solid = np.where(noisy, B.AIR, kind).astype(np.int8)
    org = np.array([-N * b / 2, -D * b / 2, 0.0])
    parts = list(B.voxels(solid, b, org, bevel=0.0).values())

    # static: the surface of the missing part, in half-size grains; it flies apart further right
    full = kind != B.AIR
    pad = np.pad(full, 1)
    inner = full.copy()
    for ax in range(3):
        for s in (1, -1):
            inner &= np.roll(pad, s, ax)[1:-1, 1:-1, 1:-1]
    sel = noisy & ~inner
    sel |= noisy & (d < 7)  # the broken face has depth
    idx = np.argwhere(sel)
    sub = np.array([[a, c, e] for a in (0, 1) for c in (0, 1) for e in (0, 1)])
    cen = (idx[:, None] + 0.25 + 0.5 * sub[None]).reshape(-1, 3)
    dd = np.repeat(d[tuple(idx.T)], 8)
    far = np.clip((dd - 2) / 22, 0, 1)
    keep = rng.random(len(cen)) < 0.94 - 0.35 * far
    cen, far = cen[keep], far[keep]
    cen += rng.normal(0, 1, cen.shape) * (far ** 1.6 * 2.6)[:, None]
    size = np.full(len(cen), 0.5) * np.where(rng.random(len(cen)) < far, rng.uniform(.5, 1.1, len(cen)), 1.0)
    g = rng.choice([0.015, 0.09, 0.45, 0.85, 1.0], len(cen), p=[.28, .17, .15, .18, .22])
    parts.append(cubes(org + cen * b, size * b, np.repeat(g[:, None], 3, 1)))

    # loose grains drifting up and away
    n = 520
    lc = np.c_[rng.uniform(3, N / 2 + 6, n) + N / 2, rng.uniform(4, D * 0.7, n), rng.uniform(5, H * 1.12, n)]
    xr = lc[:, 0] - N / 2
    zr = lc[:, 2]
    ok = zr < H * 1.15 - np.maximum(0, 12 - xr) * 1.2
    lc = lc[ok]
    g = rng.choice([0.02, 0.1, 0.8, 1.0], len(lc))
    parts.append(cubes(org + lc * b, rng.uniform(.3, .95, len(lc)) ** 1.0 * b, np.repeat(g[:, None], 3, 1)))
    return parts, H, org, hs


def surroundings():
    """A voxel meadow around the foot, hazed into the horizon."""
    c = 0.54
    n = 150
    ii = (np.arange(n) + 0.5) * c - n * c / 2
    X, Y = np.meshgrid(ii, ii, indexing="ij")
    f = W.fbm(X / c + 700, Y / c + 300, 3)
    hs = np.clip(np.round(1.5 + f * 0.12), 1, 4).astype(int)
    hs[(np.abs(X) < N * b / 2 - c) & (np.abs(Y) < D * b / 2 - c)] = 0
    kind = np.where(np.arange(4)[None, None] < hs[..., None], B.MEADOW, B.AIR).astype(np.int8)
    hz = np.array([0.62, 0.80, 0.93])
    return list(B.voxels(kind, c, (-n * c / 2, -n * c / 2, -1.1), haze=(9, 38, hz, 0.0, 0.92), bevel=0.0).values())


def sky(sun, radius=170.0):
    stops = [(-90, "#9CC6E8"), (0, "#D4EFFF"), (6, "#9AD6FF"), (16, "#46A8F5"), (32, "#1673DD"), (60, "#0844A8"),
             (90, "#052C7A")]
    nu, nv = 96, 90
    us = np.linspace(0, 2 * np.pi, nu + 1)
    vs = np.radians(np.linspace(-89, 89, nv))
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    P = np.stack([np.cos(Vv) * np.cos(U), np.cos(Vv) * np.sin(U), np.sin(Vv)], -1) * radius
    el = [s[0] for s in stops]
    cs = np.array([B._rgb(s[1]) for s in stops])
    col = np.stack([np.interp(np.degrees(Vv), el, cs[:, c]) for c in range(3)], -1)
    a = (np.arange(nu)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    # a hole behind the camera lets the sunlight in (the dome would shadow everything)
    mid = P.reshape(-1, 3)[F].mean(1)
    mid /= np.linalg.norm(mid, axis=1, keepdims=True)
    F = F[mid @ (sun / np.linalg.norm(sun)) < np.cos(np.radians(32))]
    return m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[col.reshape(-1, 3), np.ones(nu * nv + nv)])


def scene_for(key):
    phi, theta, zoom, focal, scr = V[key]

    class Poster(m.ThreeDScene):
        def construct(self):
            cam = self.camera
            cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "neutral", 1.25, 0.02, 0.8
            self.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
            parts, H, org, hs = mountain()
            i, j = np.unravel_index(np.argmax(hs), hs.shape)
            peak = org + np.array([i + 0.5, j + 0.5, H]) * b
            three.pin_to_screen(self, peak, np.array([scr[0], scr[1], 0.0]))
            t = (theta + 90) * DEG
            sun = np.array([-9.0, -5.2, 6.5])
            sun[:2] = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]) @ sun[:2]
            self.add(m.EnvironmentLight(intensity=0.38),
                     m.SunLight(sun, color="#FFEBC4", intensity=1.95),
                     m.SunLight(np.array([8.0, 2.0, 3.0]), color="#9CC8FF", intensity=0.7, shadows=False))
            self.add(sky(sun), *surroundings(), *parts)
            self.wait(0.1)

    return Poster


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(scene_for(key), [0.0])[0.0].convert("RGB").save(out / f"plate_{key}.png")
    print(out / f"plate_{key}.png")
