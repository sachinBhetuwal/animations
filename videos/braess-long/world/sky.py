"""The textured sky wall (from board/heroes.py, shared with the scenes)."""

import numpy as np

import shapes as G

SKY = {"morning": ("#F2D9B8", "#A9CDEB", "#5A8FD0"), "golden": ("#FFD3A0", "#F2C9A8", "#7E9CC8"),
       "late": ("#FFB27A", "#F09A86", "#5A6FA8")}


def _sky_texture(kind, skyline, seed=7):
    """Sky gradient + clouds, with an optional hazy painted skyline along the bottom (the far city,
    so the lit scene can stay small and its sun shadows crisp)."""
    from PIL import Image, ImageDraw
    horizon, mid, top = SKY[kind]
    W_, H_ = 2048, 1024
    el = np.degrees(np.arctan(np.linspace(2.2, -0.16, H_)))[:, None]  # elevation of each row (wall z / radius)
    stops = [(-9, horizon), (0.4, horizon), (5, G.mix(horizon, mid, 0.65)), (12, mid), (30, top), (90, top)]
    col = np.stack([np.interp(el, [q[0] for q in stops], [G.rgb(q[1])[c] for q in stops]) for c in range(3)], -1)
    col = np.repeat(col, W_, 1)
    n = G.fbm(H_, W_, 60, seed, 5) * 0.74 + G.fbm(H_, W_, 20, seed + 9, 4) * 0.26
    k = np.clip((n - 0.52) * 3.6, 0, 1) * np.clip((el - 6.0) / 6, 0, 1)
    col = col * (1 - k[..., None]) + G.rgb("#FFF6EA") * k[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    if skyline:
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(seed)
        base = int(H_ * 2.2 / 2.36)  # the horizon row
        haze = [tuple(int(v * 255) for v in G.rgb(G.mix(horizon, c, 0.45))) for c in ("#B9C9D8", "#CFC3B8", "#D7CFC4")]
        for layer, (hmin, hmax, wmin, wmax) in enumerate(((60, 200, 30, 70), (20, 80, 20, 50))):
            x = int(rng.integers(0, 30))
            while x < W_:
                w, h = int(rng.integers(wmin, wmax)), int(rng.integers(hmin, hmax))
                c = haze[layer + (1 if rng.random() < 0.3 else 0)]
                d.rectangle([x, base - h, x + w, base + 4], fill=c)
                for wy in range(base - h + 8, base - 4, 12):
                    d.line([(x + 4, wy), (x + w - 4, wy)], fill=tuple(min(255, v + 10) for v in c), width=2)
                x += w + int(rng.integers(2, 12))
    return G.rgba8(np.asarray(im, np.float32) / 255)


def sky_wall(look_az, kind="morning", radius=40.0, centre=(0.0, 0.0), spread=85.0, skyline=False):
    """A curved, textured sky only on the side the camera faces (a full dome would shade the
    whole city: every mobject casts, and the sun's shadow map is fitted to everything)."""
    nu = 120
    az = np.radians(np.linspace(look_az - spread, look_az + spread, nu))
    z0, z1 = -0.04 * radius * 4, radius * 2.2
    V, F, U = [], [], []
    for i in range(nu):
        for z in (z1, z0):
            V.append((centre[0] + radius * np.cos(az[i]), centre[1] + radius * np.sin(az[i]), z))
            U.append((i / (nu - 1), 0.0 if z == z1 else 1.0))
    a = np.arange(nu - 1) * 2
    F = np.concatenate([np.stack([a, a + 2, a + 1], 1), np.stack([a + 1, a + 2, a + 3], 1)])
    return G.textured(np.array(V), F, np.array(U), _sky_texture(kind, skyline), lit=False)
