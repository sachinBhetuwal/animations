"""Toy-world look test (2026-11-30): the ring as a bright miniature open-air ballpark, in the
braess-paradox "model town morning" style. `still <names>` renders 1080x1920 stills; the Clip
scene is the render-speed test.

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/toy/toy.py hook close gap
"""
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import world as W  # puts braess on the path
import kit.short as ks

ks.configure(str(HERE / "x.py"), "final" if __name__ == "__main__" else None)
import manimgx as m  # noqa: E402
import cars as C
import shapes as G
import signs as SG
import highway as Hw
import stage as BS  # braess
from common import brake_lines, live
from kit import stills

R, X = W.R, W.X
A0 = np.radians(-90)  # the near side of the ring


def ring_pt(a, r=R, z=0.0):
    return np.array([r * np.cos(a), r * np.sin(a), z])


SUN = np.array((-4.6, -5.6, 4.6))  # a low golden sun from the front left: long shadows to the back right
SDIR = -SUN[:2] / SUN[2]  # ground offset of a shadow per unit of height
YOU = "#FF7A00"
ROWS, ROW_R, ROW_D, ROW_H = 7, 17.6, 0.62, 0.36
SEATS = ["#F0402A", "#1E8FE8", "#FFC21F", "#1E8FE8"]
GAP = np.radians(5.6)


def _hull(pts):
    pts = sorted(set(map(tuple, np.round(pts, 4))))
    def half(seq):
        out = []
        for p in seq:
            while len(out) > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def sectors():
    for s in range(24):
        a0, a1 = 2 * np.pi * s / 24 + 0.012, 2 * np.pi * (s + 1) / 24 - 0.012
        if not W._gate_gap((a0 + a1) / 2):
            yield s, a0, a1


MASTS = [2 * np.pi * (k + 0.5) / 8 for k in range(8)]


@lru_cache(maxsize=None)
def ground():
    """Painted ground with its light baked in: mown infield, raked clay, meadow, and the long soft
    shadows of the stands, masts and trees (the engine's one shadow map is too coarse for them)."""
    n, E = 4096, 80.0
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xs / n * 2 - 1) * E, (1 - ys / n * 2) * E
    r = np.hypot(x, y)
    th = np.arctan2(y, x)
    noise = G.fbm(n, n, 120, 3, 4)
    fine = G.noise(n, n, 4, 9)
    meadow = G.rgb("#58A62C") * (0.82 + 0.36 * noise)[..., None]
    mow = 0.5 + 0.5 * np.tanh(np.sin((x * 0.8 + y * 0.6) * 2 * np.pi / 3.2) * 5)
    check = 0.5 + 0.5 * np.tanh(np.sin(th * 24) * np.sin(r * 2 * np.pi / 4.4) * 7)
    infield = G.rgb("#4DB031") * (0.86 + 0.2 * check + 0.1 * (noise - 0.5))[..., None]
    meadow *= (0.93 + 0.12 * mow)[..., None]
    rake = 0.5 + 0.5 * np.sin(r * 2 * np.pi / 0.34)
    clay = G.rgb("#E8934A") * (0.9 + 0.16 * noise + 0.05 * rake + 0.08 * (fine - 0.5))[..., None]
    col = np.where((r < 10.9)[..., None], infield, meadow)
    col = np.where(((r >= 10.9) & (r < 17.4))[..., None], clay, col)
    col = np.where(((np.abs(r - 10.9) < 0.12) | (np.abs(r - 17.4) < 0.12))[..., None], G.rgb("#FFF4D8"), col)
    # a warm pool of light over the ring, falling off toward the edges
    col = col * (1.08 - 0.30 * np.clip((r - 12) / 40, 0, 1))[..., None]
    mask = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(mask)
    px = lambda p: [((u / E + 1) / 2 * n, (1 - v / E) / 2 * n) for u, v in p]
    for _, a0, a1 in sectors():
        for i in range(ROWS):
            r0, h = ROW_R + ROW_D * i, 0.35 + ROW_H * i
            aa = np.linspace(a0, a1, 5)
            foot = np.array([(q * np.cos(a), q * np.sin(a)) for q in (r0, r0 + ROW_D) for a in aa])
            d.polygon(px(_hull(np.r_[foot, foot + SDIR * h])), fill=255)
    for a in MASTS:
        p = ring_pt(a, 22.6)[:2]
        tip = p + SDIR * 7.2
        d.line(px([p, tip]), fill=255, width=int(0.24 / (2 * E) * n))
        d.ellipse(px([tip + (-0.8, 0.6), tip + (0.8, -0.6)]), fill=255)
    for kind, tx, ty, yaw, size in trees():
        c = np.array([tx, ty]) + SDIR * size * 0.35
        d.ellipse(px([c + (-size * 0.3, size * 0.24), c + (size * 0.3, -size * 0.24)]), fill=230)
    sh = np.asarray(mask.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    col = col * (1 - sh[..., None] * np.array([0.50, 0.40, 0.24]))  # cool shadows
    tex = G.frozen(np.dstack([np.clip(col, 0, 1) * 255, np.full((n, n), 255)]).astype(np.uint8))
    q = G.quad_parts([(-E, E, -0.01), (E, E, -0.01), (E, -E, -0.01), (-E, -E, -0.01)])
    return G.textured(*q, tex, roughness=0.95, reflectance=0.1)


@lru_cache(maxsize=None)
def road():
    def ann(r0, r1, z):
        return W.annulus(r0, r1, z=z, n=360)
    lines = [ann(R - 0.62, R - 0.55, 0.006), ann(R + 0.55, R + 0.62, 0.006)]
    ticks = [G.box(ring_pt(a, R - 0.43, 0.007), (0.2, 0.05, 0.003), yaw=a) for a in np.linspace(0, 2 * np.pi, 126, endpoint=False)]
    return m.Group(G.solid([ann(R - 0.72, R + 0.72, 0.001)], "#3D4A66", roughness=0.85),
                   G.solid([ann(R - 0.85, R - 0.72, 0.004), ann(R + 0.72, R + 0.85, 0.004)], "#E9DFC4"),
                   G.solid(lines + ticks, "#FFFFFF", roughness=0.6))


@lru_cache(maxsize=None)
def stands():
    parts, glow = [], []

    def block(p, q, r0, r1, z0, z1, color):
        c = [ring_pt(p, r0, z0), ring_pt(p, r1, z0), ring_pt(q, r1, z0), ring_pt(q, r0, z0),
             ring_pt(p, r0, z1), ring_pt(p, r1, z1), ring_pt(q, r1, z1), ring_pt(q, r0, z1)]
        parts.append((G.outward(*G.hexahedron(c)), color))

    rng = np.random.default_rng(2)
    for s_, a0, a1 in sectors():
        for i in range(ROWS):
            r, z = ROW_R + ROW_D * i, 0.35 + ROW_H * i
            aa = np.linspace(a0, a1, 9)
            for p, q in zip(aa, aa[1:]):
                block(p, q, r, r + ROW_D, 0.0, z, "#FFF1D4")
            seats = np.linspace(a0 + 0.006, a1 - 0.006, 17)
            for p, q in zip(seats, seats[1:]):  # separate seat backs
                block(p + 0.0022, q - 0.0022, r + 0.25, r + 0.5, z, z + 0.2, G.mix(SEATS[s_ % 4], "#FFFFFF", rng.uniform(0, 0.12)))
        top = 0.35 + ROW_H * ROWS
        aa = np.linspace(a0, a1, 9)
        for p, q in zip(aa, aa[1:]):
            block(p, q, ROW_R + ROW_D * ROWS, ROW_R + ROW_D * ROWS + 0.25, 0.0, top + 0.5, SEATS[s_ % 4])
            block(p, q, ROW_R - 0.14, ROW_R, 0.0, 0.55, "#17406E")
            block(p, q, ROW_R - 0.16, ROW_R + 0.02, 0.55, 0.64, "#FFC21F")
    for k, a in enumerate(MASTS):  # floodlight masts with lit lamp banks and pennants
        p = ring_pt(a, 22.6)
        parts.append((G.beam(p, p + [0, 0, 6.4], 0.2, 0.2), "#DDE3EA"))
        parts.append((G.box(p + [0, 0, 6.75], (0.3, 2.0, 0.9), yaw=a), "#28303E"))
        side = np.array([-np.sin(a), np.cos(a), 0.0])
        inward = -ring_pt(a, 1.0)
        for i in range(5):
            for j in range(2):
                c = p + inward * 0.19 + side * (-0.72 + 0.36 * i) + [0, 0, 6.55 + 0.4 * j]
                glow.append(G.box(c, (0.06, 0.26, 0.28), yaw=a))
    colors = ["#F0402A", "#FFC21F", "#1E8FE8", "#FF5FA8", "#2FC46A"]
    flags = [[] for _ in colors]
    for k in range(8):  # strings of bunting between the masts
        a0, a1 = MASTS[k], MASTS[k] + 2 * np.pi / 8
        for j in range(1, 22):
            u = j / 22
            a = a0 + (a1 - a0) * u
            c = ring_pt(a, 22.4, 6.1 - 1.5 * 4 * u * (1 - u))
            t = np.array([-np.sin(a), np.cos(a), 0.0])
            V = np.array([c - t * 0.2, c + t * 0.2, c - [0, 0, 0.48]])
            flags[(j + k) % 5].append((V, np.array([[0, 1, 2], [0, 2, 1]])))
    return m.Group(G.coloured(parts, roughness=0.6), G.solid(glow, "#FFF6D0", lit=False),
                   *[G.solid(f, c, lit=False) for f, c in zip(flags, colors)])


@lru_cache(maxsize=None)
def trees():
    rng = np.random.default_rng(5)
    out = []
    while len(out) < 330:
        a, r = rng.uniform(0, 2 * np.pi), 24.5 + 40 * rng.random() ** 1.3
        kind = "tree_large" if rng.random() < 0.55 else "tree_small" if rng.random() < 0.8 else "house"
        out.append((kind, r * np.cos(a), r * np.sin(a), rng.uniform(0, 6), rng.uniform(2.2, 3.6)))
    return tuple(out)


@lru_cache(maxsize=None)
def scenery():
    rng = np.random.default_rng(8)
    things = []
    for kind, x, y, yaw, size in trees():
        if kind == "house":
            k = int(rng.integers(1, 22))
            things.append(Hw.prop("suburban", f"house_type{k:02d}", x, y, np.arctan2(y, x) - np.pi / 2, 2.4,
                                  paint={"_defaultMat": "#FFE9C0", "roof": ["#E0482E", "#2C6FC0", "#F08A1C"][k % 3],
                                         "window": "#2E6A8C"}))
        else:
            leaves = ["#2F8F2A", "#5DB52C", "#8CC62E", "#E8A21E"][int(rng.choice(4, p=[0.35, 0.35, 0.2, 0.1]))]
            things.append(Hw.prop("suburban", kind, x, y, yaw, size, paint={"leaves": leaves}))
    hills = []
    for k in range(40):  # soft blue-green hills closing the horizon
        a = 2 * np.pi * k / 40 + rng.uniform(-0.05, 0.05)
        c = ring_pt(a, 76)
        w, h = rng.uniform(9, 15), rng.uniform(3.5, 8)
        rings = [np.c_[c[0] + w * f * np.cos(t), c[1] + w * f * np.sin(t), np.full(24, h * (1 - f * f) - 0.1)]
                 for f in (1.0, 0.8, 0.55, 0.28, 0.02) for t in [np.linspace(0, 2 * np.pi, 24, endpoint=False)]]
        hills.append((G.loft(rings), G.mix("#6FA08C", "#9CC0C4", rng.random())))
    return m.Group(*things, G.coloured(hills, roughness=1.0, reflectance=0.1),
                   G.sky_dome(radius=95.0, horizon="#FFE3B8", mid="#86C4F4", top="#2F7FD6", clouds=0.9))


def sign(n):
    face = SG.dots((("CARS", SG.AMBER, 1), (str(n), SG.AMBER, 2)))
    return SG.board((0.0, 5.5, 3.4), 4.2, face, phi=90, posts=2, ground=0.0, frame="#242A33", depth=0.25, glow=True,
                    rim=0.18)


def car(a, brake=0.0, you=False):
    p = ring_pt(a)
    return C.Car(p[0], p[1], 0.01, a + np.pi / 2, 1.08, YOU if you else "#F7F3E8", kind="hatch",
                 brake=brake > 0.4, girth=1.12)


@lru_cache(maxsize=None)
def _soft_tex():
    h, w = 64, 128
    y = np.linspace(-1, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = np.clip((1 - (np.abs(x) ** 4 + np.abs(y) ** 4) ** 0.25) * 2.4, 0, 1) * 0.6
    rgb = np.ones((h, w, 3)) * np.array([14, 22, 44])
    return G.frozen(np.dstack([rgb, a * 255]).astype(np.uint8))


def car_shadows(cs):
    """Each car's soft shadow, thrown away from the low sun, and a dark patch under it."""
    out = []
    for c in cs:
        d = np.array([np.cos(c.yaw), np.sin(c.yaw), 0.0])
        n_ = np.array([-d[1], d[0], 0.0])
        for off, L, Wd in ((np.r_[SDIR * 0.24, 0.0], 1.35, 0.78), (np.zeros(3), 1.16, 0.6)):
            o = np.array([c.x, c.y, 0.012 + (0.001 if not off.any() else 0)]) + off
            q = G.quad_parts([o + d * L / 2 + n_ * Wd / 2, o + d * L / 2 - n_ * Wd / 2,
                              o - d * L / 2 - n_ * Wd / 2, o - d * L / 2 + n_ * Wd / 2])
            out.append(G.textured(*q, _soft_tex(), lit=False))
    return m.Group(*out)


def vivid(c):
    """Your car: its orange painted flat with its own soft shading, so no light or tone curve can
    dull it. Glass, wheels and lamps are lit like everyone's."""
    group = C.fleet([c])
    body = group.submobjects[0]
    V = np.asarray(body.vertices, float)
    F = np.asarray(body.faces)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    nrm = np.zeros_like(V)
    for k in range(3):
        np.add.at(nrm, F[:, k], fn)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    mid = V.mean(0)
    flip = np.sign(np.sum(nrm * (V - mid), 1, keepdims=True))
    nrm *= np.where(flip == 0, 1, flip)
    sun = SUN / np.linalg.norm(SUN)
    lit = np.clip(nrm @ sun, 0, 1)
    up = np.clip(nrm[:, 2], 0, 1)
    base = np.array(G.rgb("#F26A00"))
    col = base * (0.80 + 0.28 * lit)[:, None] + np.array([0.10, 0.22, 0.10]) * (up ** 3)[:, None]
    flat = m.MeshMobject(V, F, vertex_colors=np.c_[np.clip(col, 0, 1), np.ones(len(V))])
    return m.Group(flat, *group.submobjects[1:])


def painted(cs, **mat):
    """The fleet with glossy toy paint (no metal in it, so colours stay clean)."""
    group = C.fleet(cs)
    paint = group.submobjects[0]
    paint.set_material(m.Material(metallic=0.0, roughness=0.32, reflectance=0.55))
    return group


def cars_layer(angles, brakes, you=None):
    cs = [car(a, b, i == you) for i, (a, b) in enumerate(zip(angles, brakes))]
    others = [c for i, c in enumerate(cs) if i != you]
    parts = [car_shadows(cs), painted(others)] + ([vivid(cs[you])] if you is not None else []) + [W.halos(list(zip(cs, brakes)), size=0.8)]
    for a, b in zip(angles, brakes):  # the jammed stretch of road turns red
        if b > 0.2:
            parts.append(G.solid([W.annulus(R - 0.53, R + 0.53, a - 0.052, a + 0.052, z=0.0065, n=8)], "#FF2A20",
                                 lit=False, opacity=0.92 * float(b)))
    if you is not None:  # a white ring on the road under your car
        c = ring_pt(angles[you], R, 0.017)
        t = np.linspace(0, 2 * np.pi, 80)
        pts = c + np.c_[np.cos(t) * 0.82, np.sin(t) * 0.82, np.zeros(80)]
        parts.append(G.solid([G.tube(pts, 0.028, sides=8)], "#FFFFFF", lit=False))
    return m.Group(*parts)


def build(scene, count=30):
    env = BS.env_hdr(HERE / "env.hdr", ground=((0.18, 0.14, 0.08), (0.55, 0.40, 0.22)))
    scene.add(m.EnvironmentLight(env, intensity=0.62),
              m.SunLight(SUN, color="#FFD08A", intensity=3.9, shadows=True),
              m.SunLight(np.array((6.0, 3.0, 3.0)), color="#7FB4FF", intensity=1.1, shadows=False))
    scene.add(ground(), road(), stands(), scenery(), sign(count))


def look(cam):
    cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "neutral", 1.0, 0.0, 0.7


def jam_set():
    knot = [A0 - 0.35 + 0.112 * k for k in range(7)]
    rest = np.linspace(knot[-1] + 0.24, knot[0] - 0.24 + 2 * np.pi, 23)
    return np.r_[knot, rest], np.r_[np.ones(7), np.zeros(23)]


def view(name):
    if name == "hook":  # B: the whole ring from high up, tilted
        return W.shot((0.0, -28.0, 29.0), (0.0, -2.4, 0.0), 61, (540, 900)), jam_set(), 3
    if name == "close":  # C: side-on at car height, brake lamps in a row
        a = A0 - 0.02
        return W.shot(ring_pt(a - 0.16, R + 3.6, 1.15), ring_pt(a + 0.07, R - 0.1, 0.35), 46, (540, 1040)), jam_set(), 3
    if name == "gap":  # C: your car, the gap, the car ahead
        step = 2 * np.pi / 30
        ang = A0 - step + step * np.arange(30)
        br = np.zeros(30)
        br[2] = 0.9
        return W.shot(ring_pt(A0 - step * 2.4, R + 1.7, 1.35), ring_pt(A0 - step * 0.35, R, 0.3), 54, (520, 980)), (ang, br), 1
    raise KeyError(name)


def still(name):
    v, (ang, br), you = view(name)

    class S(m.ThreeDScene):
        def construct(self):
            build(self)
            self.add(cars_layer(ang, br, you), *brake_lines(ang, br))
            W.aim(self, v, 1.0)
            look(self.camera)
            self.wait(0.1)

    stills.grab(S, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")


class Clip(m.ThreeDScene):
    """5 s of the ring driving, for timing."""

    def construct(self):
        build(self)
        ang, br = jam_set()
        t0 = self.time
        self.add(live(lambda: cars_layer(ang + 0.25 * (self.time - t0), br, 3)))
        W.aim(self, view("hook")[0], 1.0)
        look(self.camera)
        self.wait(5.0)


if __name__ == "__main__":
    import time
    for n in sys.argv[1:]:
        t = time.time()
        still(n)
        print(n, round(time.time() - t, 1), "s", flush=True)
