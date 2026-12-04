"""Poster cover: COME BACK carved into the wet sand, moonlit water pooled in the letters, a small
Moon far out over the sea. The words belong to someone on the beach (user 2026-11-30: no big
headline pasted on; nothing may show what pushes the Moon).
    python board/thumb.py [width]      -> build/thumb/plate_sand.png
thumb_letter.py grades it -> thumb_test.png.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from scipy.spatial import cKDTree

import world as W
from common import B, NP, Cam
from kit.stills import grab

DEG = m.DEGREES
EYE = np.array([0.0, -11.0, 2.6])
PITCH = np.radians(16.4)
F = 1158.0  # focal length in px of the 1080-wide frame
FWD = np.array([0.0, np.cos(PITCH), -np.sin(PITCH)])
RIGHT = np.array([1.0, 0.0, 0.0])
UP = np.array([0.0, np.sin(PITCH), np.cos(PITCH)])
MOON_PX, MOON_R = (752, 405), 112


def ray(px, py):
    return W.unit(FWD + RIGHT * (px - 540) / F + UP * (960 - py) / F)


def on_sand(px, py):
    d = ray(px, py)
    t = (-W.SLOPE * EYE[1] - EYE[2]) / (d[2] + W.SLOPE * d[1])
    return (EYE + d * t)[:2]


# ── the handwriting: strokes in a unit box (x right, y down), written with a stick ─────────
def arc(cx, cy, rx, ry, a0, a1, n=30):
    a = np.radians(np.linspace(a0, a1, n))
    return list(zip(cx + rx * np.cos(a), cy + ry * np.sin(a)))


GLYPHS = {
    "C": [arc(0.55, 0.5, 0.53, 0.5, -42, -318)],
    "O": [arc(0.5, 0.5, 0.5, 0.5, -100, 275, 50)],
    "M": [[(0.0, 1.0), (0.09, 0.0), (0.5, 0.66), (0.91, 0.02), (1.0, 1.0)]],
    "E": [[(0.95, 0.02), (0.06, 0.0), (0.02, 0.99), (0.98, 0.97)], [(0.05, 0.5), (0.74, 0.47)]],
    "B": [[(0.04, 0.0), (0.0, 1.0)],
          [(0.02, 0.02), (0.55, 0.0), (0.82, 0.1), (0.84, 0.32), (0.62, 0.46), (0.05, 0.5), (0.66, 0.52),
           (0.95, 0.65), (0.97, 0.84), (0.7, 0.98), (0.01, 0.99)]],
    "A": [[(0.0, 1.0), (0.5, 0.0), (1.0, 1.0)], [(0.19, 0.66), (0.82, 0.64)]],
    "K": [[(0.06, 0.0), (0.02, 1.0)], [(0.93, 0.02), (0.07, 0.6)], [(0.34, 0.42), (1.0, 1.0)]],
}
# word, left px, right px, top px, bottom px, groove half-width (m)
LINES = [("COME", 140, 940, 1100, 1268, 0.082), ("BACK", 105, 975, 1352, 1610, 0.082)]


def strokes():
    """World points along every stroke, with the groove half-width at each."""
    rng = np.random.default_rng(12)
    pts, wid = [], []
    for word, l, r, t, b, half in LINES:
        gap = (r - l) * 0.062
        gw = (r - l - gap * (len(word) - 1)) / len(word)
        for i, ch in enumerate(word):
            x0 = l + i * (gw + gap)
            tilt, drop = rng.uniform(-0.04, 0.04), rng.uniform(-6, 6)
            for s in GLYPHS[ch]:
                s = np.asarray(s, float)
                P = np.stack([x0 + (s[:, 0] + tilt * (0.5 - s[:, 1])) * gw, t + drop + s[:, 1] * (b - t)], 1)
                seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
                cum = np.r_[0, np.cumsum(seg)]
                q = np.linspace(0, cum[-1], int(cum[-1] / 1.5) + 2)
                Q = np.stack([np.interp(q, cum, P[:, 0]), np.interp(q, cum, P[:, 1])], 1)
                ph = rng.uniform(0, 6.28, 2)
                Q += 3.0 * np.stack([np.sin(q / 43 + ph[0]), np.sin(q / 57 + ph[1])], 1)
                u = q / cum[-1]
                press = 0.86 + 0.2 * np.sin(np.pi * u) ** 0.5  # the stick bites deeper mid-stroke
                for (px, py), p in zip(Q, press):
                    pts.append(on_sand(px, py))
                    wid.append(half * p)
    return np.array(pts), np.array(wid)


def sand(n=(1300, 1500)):
    """-> (the carved sand mesh, the water pooled in the grooves)."""
    s = np.linspace(-1, 1, n[0])
    xs = 40 * np.sinh(4.0 * s) / np.sinh(4.0)
    ys = -10.6 + 11.2 * np.linspace(0, 1, n[1]) ** 1.5
    X, Y = np.meshgrid(xs, ys)
    pts, wid = strokes()
    d, i = cKDTree(pts).query(np.stack([X.ravel(), Y.ravel()], 1), k=1, workers=-1)
    d, w = d.reshape(X.shape), wid[i].reshape(X.shape)
    crumb = W.noise(X, Y, 0.09, seed=31)
    u = d / w * (1 + 0.09 * crumb)
    groove = np.clip(1 - u ** 2, 0, 1)
    rim = np.exp(-((u - 1.32) / 0.3) ** 2)
    disp = W.hmap("textures/damp_beach_sand_disp_2k.jpg")
    grain = W.sample(disp, np.mod(X / 1.3, 1), np.mod(Y / 1.3, 1)) - 0.5
    Z = W.sand_z(X, Y) + 0.045 * grain - 0.045 * groove + rim * (0.016 + 0.011 * crumb)
    tex = W.tex("textures/damp_beach_sand_diff_2k.jpg", gain=0.7, gamma=1.35, sat=0.5, tint=(0.8, 0.9, 1.08))
    c = W.sample(tex, np.mod(X / 1.3, 1), np.mod(Y / 1.3, 1))[..., :3] / 255.0
    wet = np.clip((Y + 4.2) / 2.5, 0, 1)[..., None]
    c = c * (1 - 0.4 * wet)
    # the trench: damp darker sand, the wall facing the Moon (our side of each cut) catching light
    wall = np.clip((1.1 - u) / 0.35, 0, 1)[..., None]
    c = c * (1 - wall) + c * np.array([0.72, 0.73, 0.78]) * wall
    far = np.clip(W.sand_z(X, Y + 0.02) * 0 + np.gradient(groove, axis=0) * 9.0, -1, 1)[..., None]
    c = c * (1 + wall * np.where(far > 0, 1.5 * far, 0.3 * far))
    c = c * (1 + 0.45 * rim[..., None] * np.clip(0.8 + 0.6 * crumb, 0.2, 1.5)[..., None])
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    cols = np.concatenate([np.clip(c, 0, 1).reshape(-1, 3), np.ones((X.size, 1))], 1)
    ground = NP.mesh(V, NP.grid_faces(n[1], n[0])[:, ::-1], colors=cols, material="satin", roughness=0.62,
                     reflectance=0.25)
    # moonlit water lying in the letters
    ripple = np.clip(0.52 + 0.17 * W.noise(X * 0.5, Y * 1.8, 0.42, seed=57) + 0.06 * W.noise(X, Y * 3, 0.09, seed=58), 0, 1)
    pts_m = EYE + ray(*MOON_PX) * 300
    path = EYE[0] + (pts_m[0] - EYE[0]) * (Y - EYE[1]) / (pts_m[1] - EYE[1])  # under the Moon
    gleam = np.exp(-((X - path * 2.5) / 2.2) ** 2)
    deep, mid, bright = W.rgb("#1E4A80"), W.rgb("#6FA6DA"), W.rgb("#F4FAFF")
    wc = deep + (mid - deep) * np.clip(ripple * 1.25, 0, 1)[..., None]
    wc = wc + (bright - wc) * np.clip((ripple - 0.42) * 1.9 + 0.55 * gleam - 0.15, 0, 1)[..., None]
    alpha = np.clip((0.70 - u + 0.10 * crumb) / 0.20, 0, 1) * 0.96
    Zw = W.sand_z(X, Y) + 0.045 * grain * (1 - groove) - 0.02
    keep = alpha.ravel() > 0
    faces = NP.grid_faces(n[1], n[0])[:, ::-1]
    faces = faces[keep[faces].any(1)]
    used = np.unique(faces)
    remap = np.zeros(X.size, int)
    remap[used] = np.arange(len(used))
    Vw = np.stack([X, Y, np.maximum(Zw, Z + 0.004)], -1).reshape(-1, 3)[used]
    Cw = np.concatenate([wc.reshape(-1, 3), alpha.reshape(-1, 1)], 1)[used]
    water = NP.mesh(Vw, remap[faces], colors=Cw, lit=False)
    return ground, water


def foam(n=(700, 130)):
    """A thin tongue of surf creeping up toward the writing."""
    xs = np.linspace(-9, 9, n[0])
    s = np.linspace(0, 1, n[1])
    X, S = np.meshgrid(xs, s)
    edge = -3.1 - 0.35 * np.sin(0.9 * X + 2.2) - 0.18 * np.sin(2.6 * X + 0.4) + 0.12 * W.noise(X, S, 0.5, seed=71)
    Y = 0.35 + (edge - 0.35) * S
    Z = W.sand_z(X, Y) + 0.03 + 0.02 * (1 - S)
    lace = np.clip(1 - np.abs(W.noise(X, Y, 0.3, seed=73) + 0.5 * W.noise(X, Y, 0.11, seed=74)) * 2.6, 0, 1)
    lip = np.exp(-((S - 0.955) / 0.028) ** 2)
    white = np.clip(lip + lace * np.clip((S - 0.35) * 1.5, 0, 1) * 0.7, 0, 1)
    col = W.rgb("#16385E") + (W.rgb("#E8F3FF") - W.rgb("#16385E")) * white[..., None]
    alpha = np.clip(0.55 * (1 - S) + white * 0.95, 0, 1) * np.clip((1 - S) / 0.02, 0, 1)
    c = np.concatenate([col, alpha[..., None]], -1).reshape(-1, 4)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3)
    return NP.mesh(V, NP.grid_faces(n[1], n[0])[:, ::-1], colors=c, material="satin", roughness=0.3, reflectance=0.2)


def stick():
    """The stick it was written with, dropped at the end of the K."""
    a, b = on_sand(668, 1752), on_sand(1022, 1700)

    def twig(a, b, r, wig, ph):
        t = np.linspace(0, 1, 90)
        side = W.unit(np.r_[-(b - a)[1], (b - a)[0]])
        P = a + (b - a) * t[:, None] + side * (wig * np.sin(7 * t + ph) + 0.3 * wig * np.sin(23 * t))[:, None]
        P = np.c_[P, W.sand_z(P[:, 0], P[:, 1]) + 0.05]
        V, Fc, U = NP.tube_blocks(P, lambda u: r * (1 - 0.45 * u) * np.clip(np.minimum(u, 1 - u) * 14, 0.03, 1) ** 0.5,
                                  12, 2.0)
        bark = np.clip(1 + 0.22 * W.noise(V[:, 0] * 3, V[:, 1] + V[:, 2] * 4, 0.12, seed=91), 0.5, 1.5)
        c = np.concatenate([np.clip(W.rgb("#8F7356") * bark[:, None], 0, 1), np.ones((len(V), 1))], 1)
        # rounded, moonlit from behind: light along the top and far edge, shadow underneath
        near = cKDTree(P).query(V)[1]
        off = (V - P[near]) / r
        lit = np.clip(0.50 + 0.75 * off[:, 2] + 0.35 * off[:, 1], 0.22, 1.35)
        c[:, :3] = np.clip(c[:, :3] * lit[:, None], 0, 1)
        return NP.mesh(V, Fc, colors=c, lit=False)

    fork = a + (b - a) * 0.62
    return m.Group(twig(a, b, 0.036, 0.022, 0.0), twig(fork, fork + np.array([0.2, 0.17]), 0.018, 0.008, 2.0))


class Poster(m.ThreeDScene):
    def construct(self):
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = 1.25, 0.05, 0.15
        Cam(self, EYE, EYE + FWD * 9.0, F * 8 / (1080 * 9.0))
        d = ray(*MOON_PX)
        ground, water = sand()
        self.add(
            NP.sky_dome(450, gain=0.5), NP.star_dome(220), W.headland(), ground, water, foam(), stick(),
            W.sea(1.6, n=(900, 760), breaker=-1.0),
            m.SpotLight(EYE + d * 120, toward=EYE + np.array([0, 4.0, -1.0]), color=B["key"],
                        intensity=B["key_i"] * 120 ** 2, radius=2000, angle=35 * DEG, softness=0.4),
            m.SunLight(np.array([-0.75, 0.3, -0.42]), color="#BFD4FF", intensity=1.05, shadows=False),
            m.AmbientLight(color=B["fill"], intensity=B["env"] * 1.4),
        )
        self.wait(0.1)


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(Poster, [0.0])[0.0].convert("RGB").save(out / "plate_sand.png")
    print(out / "plate_sand.png")
