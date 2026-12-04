"""The Sun as one painted billboard: photosphere with limb darkening, convection, spots, a ragged
corona and loops on the limb. k=0 today's Sun, k=1 the red giant (user 2026-11-30: the plain
spheres looked ugly). Noise fields are built once; each k only recolours them."""

from functools import lru_cache

import numpy as np
from scipy.ndimage import map_coordinates

EXTENT = 2.0  # sprite side = EXTENT x disc diameter (room for the corona)


def _grid(seed, n=64):
    return np.random.default_rng(seed).random((n, n, n)).astype(np.float32)


def _noise(P, freq, seed):
    """Value noise in -1..1 at points P (3, ...), `freq` features per unit."""
    q = (P * freq + 17.3 + seed) % 64
    return 2 * map_coordinates(_grid(seed), q.reshape(3, -1), order=3, mode="grid-wrap").reshape(P.shape[1:]) - 1


def _fbm(P, freq, seed, octaves=4, gain=0.55):
    out, amp, tot = 0.0, 1.0, 0.0
    for i in range(octaves):
        out = out + amp * _noise(P, freq * 2.07 ** i, seed + i)
        tot += amp
        amp *= gain
    return out / tot


def _unit_std(a, mask):
    return (a - a[mask].mean()) / (a[mask].std() + 1e-9)


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@lru_cache(None)
def _fields(n):
    h = np.linspace(-EXTENT, EXTENT, n, dtype=np.float32)
    x, y = np.meshgrid(h, -h)
    r = np.hypot(x, y)
    z = np.sqrt(np.clip(1 - r ** 2, 0, 1))
    s = np.maximum(r, 1.0)
    P = np.stack([x / s, y / s, z])  # on the sphere inside the disc, on the limb outside
    disc = r < 1
    warp = np.stack([_fbm(P, 3.0, 40 + i, 3) for i in range(3)])
    cells = _unit_std(_fbm(P + 0.28 * warp, 2.3, 3, 5), disc)  # giant convection cells
    grain = _unit_std(_fbm(P + 0.03 * warp, 17.0, 11, 3, 0.7), disc)  # fine granulation
    mottle = _unit_std(_fbm(P + 0.10 * warp, 6.0, 21, 4), disc)
    ang = np.stack([x / np.maximum(r, 1e-3), y / np.maximum(r, 1e-3), r * 0.22])
    rays = _fbm(ang, 5.0, 31, 4)  # streaks that run outward
    ragged = _fbm(ang, 9.0, 51, 3)  # the red giant's uneven edge
    tufts = _fbm(np.stack([x, y, 0 * r]) + 0.12 * warp, 7.0, 61, 4)
    return x, y, r, z, cells, grain, mottle, rays, ragged, tufts


def _ramp(t, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][i] for s in stops]) for i in range(3)], -1)


def sun_texture(k, n=1024):
    x, y, r, z, cells, grain, mottle, rays, ragged, tufts = _fields(n)
    px = 2 * EXTENT / n
    k = float(np.clip(k, 0, 1))
    g = float(_smooth(0.05, 0.85, k))  # how far toward the giant

    # ── today's Sun: white-gold centre, amber limb, grain, two spot groups ──
    ty = 0.30 + 0.66 * z ** 0.55 + 0.035 * grain + 0.03 * mottle
    tr = (0.50 + 0.17 * cells + 0.07 * mottle + 0.02 * grain) * (0.34 + 0.66 * z ** 0.55)
    t = ty + (tr - ty) * g  # one brightness field morphs, then takes the colour (no muddy mixes)
    yellow = _ramp(t, [(0.2, (0.78, 0.24, 0.01)), (0.45, (0.97, 0.45, 0.03)), (0.66, (1.0, 0.68, 0.14)),
                       (0.84, (1.0, 0.86, 0.38)), (1.02, (1.0, 0.97, 0.76))])
    spots = np.ones_like(yellow)
    for sx, sy, sr in ((-0.34, 0.22, 0.060), (-0.20, 0.17, 0.028), (0.46, -0.30, 0.040)):
        d = np.hypot(x - sx, (y - sy) * 1.15) / sr + 0.18 * grain
        pen, umb = 1 - _smooth(0.8, 1.35, d), 1 - _smooth(0.35, 0.65, d)
        spots *= 1 - 0.40 * pen[..., None] * np.array([0.5, 1.0, 1.0])
        spots *= 1 - 0.62 * umb[..., None]

    # ── the red giant: huge churning cells, dark lanes, deep red limb ──
    red = _ramp(t, [(0.0, (0.16, 0.0, 0.0)), (0.2, (0.42, 0.015, 0.0)), (0.38, (0.78, 0.09, 0.0)),
                    (0.55, (0.98, 0.26, 0.01)), (0.72, (1.0, 0.50, 0.07)), (0.95, (1.0, 0.80, 0.34))])
    col = (yellow + (red - yellow) * g) * (1 + (spots - 1) * (1 - g) ** 2)

    # the edge: crisp today, soft and uneven as a giant
    edge = 1.0 + g * 0.028 * ragged
    soft = 1.5 * px + 0.05 * g
    body = 1 - _smooth(edge - soft, edge + soft * 0.6, r)

    # ── corona / envelope ──
    out = np.maximum(r - edge, 0)
    stream = np.clip(1 + 1.3 * rays, 0.15, 2.2)
    glow = (0.62 * np.exp(-out / (0.045 + 0.03 * g)) + 0.30 * np.exp(-out / (0.20 + 0.02 * g)) * stream
            + 0.10 * np.exp(-out / 0.55) * stream ** 1.5)
    glow += g * 0.34 * np.exp(-out / 0.17) * np.clip(tufts + 0.25, 0, 1)  # wisps of lost gas
    # loops standing on the limb (today's Sun only)
    for a, rad, bright in ((0.55, 0.15, 0.6), (3.55, 0.10, 0.5)):
        cx, cy = 1.0 * np.cos(a), 1.0 * np.sin(a)
        d = np.hypot(x - cx, y - cy) + 0.012 * tufts
        glow += (1 - g) * bright * np.exp(-((d - rad) / 0.022) ** 2) * np.clip(0.65 + tufts, 0.15, 1) * (r > 1)
    glow *= 1 - _smooth(EXTENT * 0.68, EXTENT * 0.98, r)
    near = np.exp(-out / 0.12)[..., None]
    hot = np.array([1.0, 0.72, 0.28]) + (np.array([1.0, 0.27, 0.03]) - np.array([1.0, 0.72, 0.28])) * g
    far = np.array([0.98, 0.42, 0.06]) + (np.array([0.66, 0.05, 0.0]) - np.array([0.98, 0.42, 0.06])) * g
    gcol = far + (hot - far) * near
    ga = np.clip(glow, 0, 1)

    # body over corona
    a = body + ga * (1 - body)
    c = (col * body[..., None] + gcol * (ga * (1 - body))[..., None]) / np.maximum(a, 1e-4)[..., None]
    o = (np.clip(np.concatenate([c, a[..., None]], -1), 0, 1) * 255 + 0.5).astype(np.uint8)
    o.setflags(write=False)
    return o
