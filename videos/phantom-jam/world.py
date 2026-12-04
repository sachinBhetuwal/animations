"""The stadium world (and the S07 highway): built once per shot, shared by stills, preview and scenes.

1 unit = 4 m. Ring centre (0, 0, 0), z up, lane centre radius R = 12.5 (314 m round), cars drive
counter-clockwise seen from above. Ring angle `a` (radians) is where a car stands; a car at angle
`a` faces a + pi/2.

Cars, shapes and dot-matrix faces come from videos/braess-paradox (same town, same cars).
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRAESS = HERE.parent / "braess-paradox"
if str(BRAESS) not in sys.path:
    sys.path.append(str(BRAESS))  # after our own folder: our look.py wins

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

import cars as C  # our copy of braess cars.py (mirrors remodelled)
import shapes as G  # braess
import signs as SG  # braess
from kit import layout, three
from look import LOOK

X, Q = LOOK.extra, LOOK.q
SG.FONT.update({  # letters braess never needed (5 x 7 dots)
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "V": "10001 10001 10001 10001 10001 01010 00100", "Y": "10001 10001 01010 00100 00100 00100 00100",
    "/": "00001 00010 00010 00100 01000 01000 10000", ":": "0 0 1 0 1 0 0", ".": "0 0 0 0 0 0 1",
    "-": "00000 00000 00000 11111 00000 00000 00000", "·": "000 000 000 010 000 000 000",
})
DEG = m.DEGREES
R = 12.5  # lane centre
HALF = 0.45  # lane half width (3.6 m lane)
CAR_L = 3.885 / X["M"]  # 0.97
TICK = 1.0 / X["M"]  # one metre
WALL_R = 17.5
GATE_A = np.radians(-118.0)  # where the vehicle gate is in the wall
BOARD_A = np.radians(78.0)  # the LED board, over the stands
BUILD = HERE / "build"


# ── camera ───────────────────────────────────────────────────────────────────────────────
def screen(px, py):
    x, y = layout.to_units(px, py)
    return np.array([x, y, 0.0])


def shot(eye, target, fov: float, at=(540, 960)) -> dict:
    """Camera at `eye` looking at `target`, `fov` degrees across the frame height, target drawn at pixel `at`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    half = layout.FRAME_H / 2
    return dict(phi=float(np.degrees(np.arccos(d[2] / f))), theta=float(np.degrees(np.arctan2(d[1], d[0]))),
                zoom=half / (f * np.tan(np.radians(fov) / 2)), focal=f, pin=tuple(target), at=tuple(at))


def aim(scene, view: dict, exposure=None):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure if exposure is not None else X["cam"]["exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=view["phi"] * DEG, theta=view["theta"] * DEG, zoom=view["zoom"],
                                 focal_distance=view["focal"])
    three.pin_to_screen(scene, np.asarray(view["pin"], float), screen(*view["at"]))
    return view


def ring_pt(a, r=R, z=0.0):
    return np.array([r * np.cos(a), r * np.sin(a), z])


def ahead(a):
    return np.array([-np.sin(a), np.cos(a), 0.0])


def chase(a, back=2.2, up=0.7, look=6.0, side=0.0, fov=40, at=(500, 980), r=R):
    """Behind the car at ring angle `a`, looking down the lane (the target is `look` units ahead on the ring)."""
    p = ring_pt(a, r)
    out = p / np.linalg.norm(p)
    da = look / R
    tgt = ring_pt(a + da, R, 0.12)
    eye = ring_pt(a - back / R, r + side, up)
    return shot(eye, tgt, fov, at)


# ── light ────────────────────────────────────────────────────────────────────────────────
def env_hdr(path: Path, kind: str = "stadium") -> str:
    """What paint and glass reflect: a bright lit roof, dark teal stands, grey floor."""
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    if kind == "stadium":
        stops = [(-1.0, (0.08, 0.08, 0.09)), (-0.05, (0.20, 0.21, 0.23)), (0.0, (0.06, 0.14, 0.17)),
                 (0.35, (0.10, 0.20, 0.24)), (0.45, (1.6, 1.65, 1.75)), (0.6, (0.55, 0.58, 0.62)), (1.0, (0.85, 0.88, 0.92))]
    else:
        stops = [(-1.0, (0.10, 0.12, 0.08)), (-0.1, (0.30, 0.30, 0.22)), (0.02, (0.95, 0.80, 0.62)),
                 (0.3, (0.50, 0.66, 0.90)), (1.0, (0.18, 0.32, 0.66))]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    if kind == "stadium":  # the floodlight banks: bright dashes round the roof rim
        row = int((1 - np.arcsin(0.42) / (np.pi / 2)) * h / 2)
        for k in range(0, w, 16):
            img[row - 2:row + 2, k:k + 9] += 6.0
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


def lights(scene, place="stadium", dim: float = 1.0):
    rig = X["light"][place]
    env = env_hdr(BUILD / f"env_{place}.hdr", place)
    out = [m.EnvironmentLight(env, intensity=rig["env"] * dim),
           m.SunLight(np.array(rig["key"], float), color=rig["key_color"], intensity=rig["key_i"] * dim, shadows=True)]
    if place == "stadium":
        # the gate tunnel's own work lights: the queue inside reads from the floor
        out.append(m.PointLight(gate_spot(2.6) + np.array([0.0, 0.0, 0.9]), color="#FFE0B0", intensity=14.0 * dim,
                                radius=7.0, shadows=False))
        out.append(m.SunLight(np.array(rig["key2"], float), color=rig["key2_color"], intensity=rig["key2_i"] * dim,
                              shadows=False))
    else:
        out.append(m.SunLight(np.array(rig["rim"], float), color=rig["rim_color"], intensity=rig["rim_i"], shadows=False))
    scene.add(*out)


# ── textures ─────────────────────────────────────────────────────────────────────────────
def _cached_png(name, make):
    p = BUILD / "tex" / f"{name}.png"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(make()).save(p)
    return G.frozen(np.asarray(Image.open(p).convert("RGBA")))


FLOOR_HALF = 34.0  # the floor texture covers [-34, 34]^2
FLOOR_PX = 4096


def _concrete():
    n = FLOOR_PX
    big = G.fbm(n, n, 512, 11, 5)
    mid = G.fbm(n, n, 64, 23, 4)
    fine = np.random.default_rng(5).random((n, n)).astype(np.float32)
    v = 0.32 + 0.24 * (big - 0.5) + 0.12 * (mid - 0.5) + 0.06 * (fine - 0.5)
    ys, xs = np.mgrid[0:n, 0:n]
    wx = (xs / n * 2 - 1) * FLOOR_HALF
    wy = (1 - ys / n * 2) * FLOOR_HALF
    r = np.hypot(wx, wy)
    th = np.arctan2(wy, wx)
    rng = np.random.default_rng(17)
    # pour patches: slabs a shade lighter or darker, cut along the joints
    slab = ((np.floor((wx + 2.5) / 5) * 31 + np.floor((wy + 2.5) / 5) * 17) % 7) / 7.0
    v += 0.06 * (slab - 0.5)
    # tyre scuffs: short dark arcs along the lane, and oil blots where cars stood
    scuff = np.zeros_like(v)
    for _ in range(260):
        a0, rr = rng.uniform(-np.pi, np.pi), R + rng.normal(0, 0.22)
        L = rng.uniform(0.05, 0.25)
        da = (th - a0 + np.pi) % (2 * np.pi) - np.pi
        scuff += np.exp(-((r - rr) / 0.03) ** 2) * (np.abs(da) < L) * rng.uniform(0.3, 1.0)
    for _ in range(90):
        a0, rr = rng.uniform(-np.pi, np.pi), R + rng.normal(0, 0.12)
        cx, cy = rr * np.cos(a0), rr * np.sin(a0)
        scuff += 0.8 * np.exp(-(((wx - cx) ** 2 + (wy - cy) ** 2) / rng.uniform(0.01, 0.05)))
    v -= 0.16 * np.clip(scuff, 0, 1.2)
    # tyre wear: a darker, smoother band along the two wheel tracks of the lane
    for off in (-0.2, 0.2):
        v -= 0.07 * np.exp(-((r - R - off) / 0.08) ** 2)
    v -= 0.025 * np.exp(-((r - R) / 0.45) ** 2) * (mid > 0.45)
    # saw-cut joints every 5 units (20 m), thin dark lines
    for g in (wx, wy):
        d = np.abs((g + 2.5) % 5.0 - 2.5)
        v -= 0.10 * (d < 0.012)
    # old base-path stains, faint warm arcs where the diamond was
    stain = np.exp(-((np.abs(wx) + np.abs(wy - 2) - 9.0) / 0.6) ** 2) * (wy > -7)
    v3 = np.stack([v + 0.012 * stain, v + 0.004 * stain, v - 0.01 * stain], -1)
    tint = np.array([0.98, 1.0, 1.03])
    return (np.clip(v3 * tint, 0, 1) * 255).astype(np.uint8)


def _seats(n=42, color=None):
    """One row-sector of seat backs: `n` seats with dark gaps, lit from above."""
    W, H = n * 24, 32
    im = Image.new("RGB", (W, H), (22, 26, 30))
    d = ImageDraw.Draw(im)
    base = np.array([int(c * 255) for c in G.rgb(color or X["seat"])])
    rng = np.random.default_rng(3)
    for i in range(n):
        k = 0.9 + 0.2 * rng.random()
        top = tuple(int(min(255, c * k * 1.25)) for c in base)
        body = tuple(int(c * k) for c in base)
        d.rounded_rectangle([i * 24 + 2, 3, i * 24 + 21, 30], 5, fill=body)
        d.rectangle([i * 24 + 4, 4, i * 24 + 19, 8], fill=top)
    return np.asarray(im)


# ── the floor and the ring ──────────────────────────────────────────────────────────────
def annulus(r0, r1, a0=0.0, a1=2 * np.pi, z=0.0, n=720):
    a = np.linspace(a0, a1, n)
    inner = np.c_[r0 * np.cos(a), r0 * np.sin(a), np.full(n, z)]
    outer = np.c_[r1 * np.cos(a), r1 * np.sin(a), np.full(n, z)]
    V = np.concatenate([inner, outer])
    i = np.arange(n - 1)
    F = np.concatenate([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)])
    return V, F


@lru_cache(maxsize=None)
def floor() -> m.MeshMobject:
    n = 2
    s = FLOOR_HALF
    V = np.array([(-s, -s, 0), (s, -s, 0), (s, s, 0), (-s, s, 0)], float)
    F = np.array([[0, 1, 2], [0, 2, 3]])
    uv = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float)
    mob = G.textured(V, F, uv, _cached_png("concrete", _concrete), roughness=0.26, reflectance=0.55)
    mob.set_opacity(0.86)
    return mob


@lru_cache(maxsize=None)
def paint() -> m.MeshMobject:
    """Both lane lines and the metre ticks on the inner line."""
    w = 0.03
    parts = [annulus(R - HALF - w / 2, R - HALF + w / 2, z=0.004, n=1440),
             annulus(R + HALF - w / 2, R + HALF + w / 2, z=0.004, n=1440)]
    r_in = R - HALF
    n = int(round(2 * np.pi * r_in / TICK))
    for k in range(n):
        a = 2 * np.pi * k / n
        long_ = k % 5 == 0
        L = 0.22 if long_ else 0.11
        c = ring_pt(a, r_in + w / 2 + L / 2 - 0.005, 0.004)
        parts.append(G.box(c, (L, 0.018, 0.002), yaw=a))
    return G.solid(parts, "#ECEDEA", roughness=0.6, reflectance=0.45)


# ── stands, wall, gate, dome ────────────────────────────────────────────────────────────
ROWS = 30
STAND_R0, STAND_R1, STAND_Z1 = WALL_R + 0.5, 31.0, 9.0
SECTOR = np.radians(10.0)
AISLE = 0.45


def _row(i):
    r = STAND_R0 + (STAND_R1 - STAND_R0) * i / ROWS
    z = 0.9 + (STAND_Z1 - 0.9) * (i / ROWS) ** 1.12
    if i >= RIBBON_ROW:  # the upper tier sits on a fascia wall that carries the LED ribbon
        z += 0.8
    return r, z


def _gate_gap(a):
    d = (a - GATE_A + np.pi) % (2 * np.pi) - np.pi
    return abs(d) < np.radians(5.6)


def _board_gap(a):
    d = (a - BOARD_A + np.pi) % (2 * np.pi) - np.pi
    return abs(d) < np.radians(12)


@lru_cache(maxsize=None)
def stands() -> m.Group:
    concrete, rails = [], []
    tiers = {0: ([], [], [], [0]), 1: ([], [], [], [0])}
    dr = (STAND_R1 - STAND_R0) / ROWS
    for i in range(ROWS):
        r, z = _row(i)
        r2, z2 = _row(i + 1)
        # tread then riser as one stepped annulus, all the way round
        Vt, Ft = annulus(r, r2, z=z, n=360)
        concrete.append((Vt, Ft))
        a = np.linspace(0, 2 * np.pi, 360)
        Vr = np.concatenate([np.c_[r2 * np.cos(a), r2 * np.sin(a), np.full(360, z)],
                             np.c_[r2 * np.cos(a), r2 * np.sin(a), np.full(360, z2)]])
        k = np.arange(359)
        concrete.append((Vr, np.concatenate([np.stack([k, k + 360, k + 361], 1), np.stack([k, k + 361, k + 1], 1)])))
        # seat backs: a slab per sector, front face textured, aisles left open
        for s in range(36):
            a0 = s * SECTOR + AISLE / r / 2
            a1 = (s + 1) * SECTOR - AISLE / r / 2
            mid = (a0 + a1) / 2
            if _gate_gap(mid) and i < 6:
                continue
            na = 24
            aa = np.linspace(a0, a1, na)
            rf = r + dr * 0.35
            h = 0.16
            front_lo = np.c_[rf * np.cos(aa), rf * np.sin(aa), np.full(na, z)]
            front_hi = np.c_[rf * np.cos(aa), rf * np.sin(aa), np.full(na, z + h)]
            back_hi = np.c_[(rf + 0.12) * np.cos(aa), (rf + 0.12) * np.sin(aa), np.full(na, z + h + 0.02)]
            V = np.concatenate([front_lo, front_hi, back_hi])
            u = np.linspace(0, 1, na)
            U = np.concatenate([np.c_[u, np.zeros(na)], np.c_[u, np.ones(na) * 0.95], np.c_[u, np.ones(na)]])
            k = np.arange(na - 1)
            F = np.concatenate([np.stack([k, k + na + 1, k + na], 1), np.stack([k, k + 1, k + na + 1], 1),
                                np.stack([k + na, k + 2 * na + 1, k + 2 * na], 1),
                                np.stack([k + na, k + na + 1, k + 2 * na + 1], 1)])
            sv, sf, su, off = tiers[int(i >= RIBBON_ROW)]
            sv.append(V)
            sf.append(F + off[0])
            su.append(U)
            off[0] += len(V)
        if i in (0, RIBBON_ROW):  # a steel rail along the front of each tier
            a = np.linspace(0, 2 * np.pi, 361)
            pts = np.c_[(r - 0.05) * np.cos(a), (r - 0.05) * np.sin(a), np.full(361, z + 0.32)]
            rails.append(G.tube(pts, 0.025, sides=6))
    Vc, Fc = G.join(concrete)
    conc = m.MeshMobject(Vc, Fc, vertex_colors=np.tile(np.r_[G.rgb("#8D9196"), 1.0], (len(Vc), 1)))
    conc.set_material(m.Material(roughness=0.85, reflectance=0.3))
    out = [conc, G.solid(rails, "#B8BEC4", roughness=0.3, metallic=0.8)]
    for t, (sv, sf, su, _) in tiers.items():
        col = X["seat"] if t == 0 else "#22406E"
        out.append(G.textured(np.concatenate(sv), np.concatenate(sf), np.concatenate(su),
                              _cached_png(f"seats{t}", lambda c=col: _seats(42, c)), roughness=0.45, reflectance=0.45))
    return m.Group(*out)


@lru_cache(maxsize=None)
def wall() -> m.Group:
    """The padded wall round the floor (navy, a yellow cap rail), open at the gate."""
    parts_pad, parts_cap = [], []
    n = 720
    a = np.linspace(0, 2 * np.pi, n)
    keep = ~np.array([_gate_gap(x) for x in a])
    for lo, hi, col in ((0.0, 0.85, parts_pad), (0.85, 0.9, parts_cap)):
        for r in (WALL_R, WALL_R + 0.12):
            seg = []
            for j in range(n - 1):
                if keep[j] and keep[j + 1]:
                    seg.append(j)
            V = np.concatenate([np.c_[r * np.cos(a), r * np.sin(a), np.full(n, lo)],
                                np.c_[r * np.cos(a), r * np.sin(a), np.full(n, hi)]])
            k = np.array(seg)
            col.append((V, np.concatenate([np.stack([k, k + 1, k + n + 1], 1), np.stack([k, k + n + 1, k + n], 1)])))
        # top
        V, F = annulus(WALL_R, WALL_R + 0.12, z=hi, n=n)
        k = np.array([j for j in range(n - 1) if keep[j] and keep[j + 1]])
        F = np.concatenate([np.stack([k, k + n, k + n + 1], 1), np.stack([k, k + n + 1, k + 1], 1)])
        col.append((V, F))
    pad = G.solid(parts_pad, "#1B2C4A", roughness=0.55, reflectance=0.4)
    seams, stripe = [], []
    for k in range(0, n - 1, 4):  # vertical seams between the 0.9 m pads
        if keep[k]:
            c = np.array([np.cos(a[k]), np.sin(a[k]), 0.0]) * (WALL_R - 0.004)
            seams.append(G.box(c + [0, 0, 0.42], (0.012, 0.012, 0.82), yaw=a[k]))
    for j in range(n - 1):
        if keep[j] and keep[j + 1]:
            p0 = np.array([np.cos(a[j]), np.sin(a[j]), 0.0]) * (WALL_R - 0.003)
            p1 = np.array([np.cos(a[j + 1]), np.sin(a[j + 1]), 0.0]) * (WALL_R - 0.003)
            stripe.append(G.beam(p0 + [0, 0, 0.6], p1 + [0, 0, 0.6], 0.004, 0.06))
    pad = m.Group(pad, G.solid(seams, "#0E1828", roughness=0.7), G.solid(stripe, "#3A7FB8", roughness=0.5))
    cap = G.solid(parts_cap, "#F2B81C", roughness=0.5)
    return m.Group(pad, cap)


def gate(lamps_on: bool = True, door: float = 1.0) -> m.Group:
    """The vehicle gate: a lit tunnel mouth in the wall, a steel frame, amber lamps, a roll-up door
    `door` open (1 = up)."""
    c, s = np.cos(GATE_A), np.sin(GATE_A)
    out_ = np.array([c, s, 0.0])
    side = np.array([-s, c, 0.0])
    o = out_ * WALL_R
    hw, h, depth = 1.55, 1.15, 5.0
    parts = []

    def P(u, v, w):  # u across, v up, w back into the tunnel
        return o + side * u + np.array([0, 0, v]) + out_ * w

    # tunnel: floor, walls, ceiling (dark concrete), back lit
    for corners in (
        [P(-hw, 0.001, 0), P(hw, 0.001, 0), P(hw, 0.001, depth), P(-hw, 0.001, depth)],
        [P(-hw, 0, 0), P(-hw, 0, depth), P(-hw, h, depth), P(-hw, h, 0)],
        [P(hw, 0, 0), P(hw, h, 0), P(hw, h, depth), P(hw, 0, depth)],
        [P(-hw, h, 0), P(-hw, h, depth), P(hw, h, depth), P(hw, h, 0)],
    ):
        V = np.array(corners)
        parts.append(((V, np.array([[0, 1, 2], [0, 2, 3]])), "#3A3E44"))
    # steel frame round the mouth
    for a_, b_ in ((P(-hw - 0.1, 0, -0.02), P(-hw - 0.1, h + 0.12, -0.02)), (P(hw + 0.1, 0, -0.02), P(hw + 0.1, h + 0.12, -0.02)),
                   (P(-hw - 0.1, h + 0.12, -0.02), P(hw + 0.1, h + 0.12, -0.02))):
        parts.append((G.beam(a_, b_, 0.2, 0.2), "#5A6068"))
    # the roll-up door: corrugated slats above the opening when up
    top = h - (h - 0.02) * (1 - door)
    for k in range(int((h - top) / 0.08) + 1):
        z = h - 0.04 - k * 0.08
        if z < top - 0.02:
            break
        parts.append((G.beam(P(-hw, z, 0.15), P(hw, z, 0.15), 0.07, 0.03), "#9AA0A6"))
    # the roll-up door's drum housing above the mouth, and side guide rails
    hous = [P(-hw - 0.22, h + 0.14, -0.3), P(hw + 0.22, h + 0.14, -0.3), P(hw + 0.22, h + 0.14, 0.1),
            P(-hw - 0.22, h + 0.14, 0.1), P(-hw - 0.22, h + 0.5, -0.3), P(hw + 0.22, h + 0.5, -0.3),
            P(hw + 0.22, h + 0.5, 0.1), P(-hw - 0.22, h + 0.5, 0.1)]
    parts.append((G.outward(*G.hexahedron(hous)), "#6E757D"))
    for u in (-hw - 0.02, hw + 0.02):
        parts.append((G.beam(P(u, 0, 0.12), P(u, h, 0.12), 0.06, 0.08), "#4A5058"))
    # black-and-yellow chevrons on the frame posts
    for u in (-hw - 0.1, hw + 0.1):
        for k in range(6):
            parts.append((G.beam(P(u, 0.1 + k * 0.17, -0.13), P(u, 0.18 + k * 0.17, -0.13), 0.21, 0.02),
                          "#F2B81C" if k % 2 == 0 else "#15171A"))
    solid = G.coloured(parts, roughness=0.7, metallic=0.2)
    glow = []
    back = np.array([P(-hw, 0, depth - 0.02), P(hw, 0, depth - 0.02), P(hw, h, depth - 0.02), P(-hw, h, depth - 0.02)])
    glow.append(G.solid([(back, np.array([[0, 2, 1], [0, 3, 2]]))], "#FFE3B0", lit=False))
    for u in (-hw - 0.1, hw + 0.1):  # amber rotating lamps on the frame
        base = G.cyl(P(u, h + 0.2, -0.05), 0.1, 0.06, n=20)
        dome_ = G.loft([np.c_[0.09 * np.cos(t) * np.cos(e), 0.09 * np.sin(t) * np.cos(e), np.full(20, 0)] * [1, 1, 1]
                        + P(u, h + 0.23 + 0.11 * np.sin(e), -0.05) for e in np.linspace(0, 1.5, 6)
                        for t in [np.linspace(0, 2 * np.pi, 20, endpoint=False)]])
        glow.append(G.solid([base], "#2A2E33", roughness=0.5))
        glow.append(G.solid([dome_], "#FFB21A" if lamps_on else "#6A4A10", lit=False))
    # ceiling strip lights inside the tunnel
    for w in np.linspace(0.6, depth - 0.6, 5):
        glow.append(G.solid([G.box(P(0, h - 0.02, w), (0.08, 1.4, 0.02))], "#FFF4DC", lit=False))
    # the entry lane: two white lines from the gate curving into the ring
    lane = []
    for u in (-0.5, 0.5):
        pts = []
        for t in np.linspace(0, 1, 60):
            w = -t * (WALL_R - R - HALF - 0.6)
            p = P(u * (1 - 0.3 * t), 0.004, w)
            pts.append(p)
        pts = np.array(pts)
        for j in range(len(pts) - 1):
            lane.append(G.beam(pts[j], pts[j + 1], 0.03, 0.002))
    glow.append(G.solid(lane, "#ECEDEA", roughness=0.6))
    plate_c = P(0, h + 0.32, -0.32)
    plate = SG.board(plate_c, 1.5, SG.dots((("GATE 3", "#F2F2F2", 1),)), phi=90, posts=1, ground=plate_c[2],
                     frame="#2A2F36", depth=0.22, glow=False, rim=0.03, yaw=GATE_A + np.pi + np.pi / 2)
    return m.Group(solid, *glow, plate)


def gate_spot(depth=1.0, u=0.0):
    """A point on the gate's centre line `depth` units into the tunnel (negative: out on the floor)."""
    c, s = np.cos(GATE_A), np.sin(GATE_A)
    return np.array([c, s, 0.0]) * (WALL_R + depth) + np.array([-s, c, 0.0]) * u


@lru_cache(maxsize=None)
def dome() -> m.Group:
    """A silver steel lattice roof over the bowl, its rim ringed by floodlight banks."""
    rim_r, rim_z, top_z = 32.6, 9.9, 16.5
    nu, nv = 96, 18
    a = np.linspace(0, 2 * np.pi, nu + 1)
    t = np.linspace(0, 1, nv)
    rr = rim_r * np.cos(t * np.pi / 2 * 0.98)
    zz = rim_z + (top_z - rim_z) * np.sin(t * np.pi / 2)
    A, T = np.meshgrid(a, np.arange(nv), indexing="ij")
    P = np.stack([rr[T] * np.cos(A), rr[T] * np.sin(A), zz[T]], -1)
    V = P.reshape(-1, 3)
    i = (np.arange(nu)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([i, i + 1, i + nv + 1], 1), np.stack([i, i + nv + 1, i + nv], 1)])
    shade = 0.75 + 0.25 * G.noise(nu + 1, nv, 2, 41)
    col = np.clip(G.rgb("#C9CED4")[None, None] * shade[..., None], 0, 1).reshape(-1, 3)
    panels = m.MeshMobject(V, F, vertex_colors=np.c_[col, np.ones(len(V))])
    panels.set_material(m.Material(metallic=0.4, roughness=0.5, reflectance=0.5))
    beams = []
    for k in range(0, nu, 2):
        for j in range(nv - 1):
            beams.append(G.beam(P[k, j] - [0, 0, 0.05], P[k, j + 1] - [0, 0, 0.05], 0.14, 0.14))
    for j in range(0, nv - 1, 2):
        for k in range(nu):
            beams.append(G.beam(P[k, j] - [0, 0, 0.05], P[k + 1, j] - [0, 0, 0.05], 0.12, 0.12))
    lattice = G.solid(beams, "#5B636C", roughness=0.4, metallic=0.6)
    housings, heads = [], []
    for k in range(48):
        b = 2 * np.pi * k / 48
        out_ = np.array([np.cos(b), np.sin(b), 0.0])
        side = np.array([-np.sin(b), np.cos(b), 0.0])
        c = out_ * 31.4 + [0, 0, 9.55]
        housings.append(G.box(c + out_ * 0.12, (1.75, 0.3, 0.72), yaw=b + np.pi / 2))
        for i in range(4):
            for j in range(2):
                p = c - out_ * 0.03 + side * (-0.6 + 0.4 * i) + [0, 0, -0.15 + 0.3 * j]
                heads.append(G.cyl(p, 0.13, 0.06, axis="x", n=14))
                V, F = heads[-1]
                # turn the lamp to face the floor's centre (cyl is built along x)
                rot = np.array([[np.cos(b), -np.sin(b), 0], [np.sin(b), np.cos(b), 0], [0, 0, 1]])
                heads[-1] = ((V - p) @ rot.T + p, F)
    banks = m.Group(G.solid(housings, "#262B31", roughness=0.5, metallic=0.5), G.solid(heads, "#FFFDF4", lit=False))
    fascia = G.solid([annulus(31.0, 32.7, z=9.3, n=360)], "#2A2F36", roughness=0.6)
    return m.Group(panels, lattice, banks, fascia)


# ── the LED board ────────────────────────────────────────────────────────────────────────
def led_face(lines) -> np.ndarray:
    return SG.dots(tuple(lines))


HUNG = np.array([0.0, 0.0, 7.6])  # the centre-hung board over the middle of the ring
HUNG_W = 4.6


def led_board(face: np.ndarray, width: float = HUNG_W, side_faces=None) -> m.Group:
    """A centre-hung video board (four faces, one per side) on cables from the dome. `face` shows on
    every side unless `side_faces` {angle_deg: face} gives some sides their own."""
    h = width * 0.62
    body = [G.box(HUNG, (width + 0.3, width + 0.3, h + 0.5)),
            G.box(HUNG + [0, 0, h / 2 + 0.45], (width * 0.8, width * 0.8, 0.4))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = HUNG + [sx * width * 0.35, sy * width * 0.35, h / 2 + 0.6]
            body.append(G.beam(p, p * [1, 1, 0], 0.14, 0.14))  # posts to the ground
    parts = [G.solid(body, "#1C2026", roughness=0.5, metallic=0.4)]
    trim = G.solid([G.box(HUNG + [0, 0, -h / 2 - 0.2], (width + 0.36, width + 0.36, 0.08)),
                    G.box(HUNG + [0, 0, h / 2 + 0.2], (width + 0.36, width + 0.36, 0.08))], "#F4F8FF", lit=False)
    parts.append(trim)
    for b in (-90, 0, 90, 180):
        f = (side_faces or {}).get(b, face)
        n = np.array([np.cos(np.radians(b)), np.sin(np.radians(b)), 0.0])
        c = HUNG + n * (width / 2 + 0.3)
        fw = width * 0.96
        fh = fw * f.shape[0] / f.shape[1]
        if fh > h * 1.15:
            fw *= h * 1.15 / fh
        parts.append(SG.board(c, fw, f, phi=90, ground=c[2], posts=1, frame="#1C2026", depth=0.22, glow=True,
                              rim=0.04, yaw=np.radians(b) + np.pi / 2))
    return m.Group(*parts)


def cars_face(n: int, run: int | None = None, rule: bool = False):
    lines = [("CARS", SG.AMBER, 1), (str(n), SG.AMBER, 2)]
    if run:
        lines.append((f"RUN {run}", SG.AMBER, 1))
    return led_face(lines)


# ── cars ─────────────────────────────────────────────────────────────────────────────────
def car_at(a, brake=0.0, color=None, r=R, dz=0.0, pitch=0.0):
    p = ring_pt(a, r)
    return C.Car(p[0], p[1], dz + 0.02, a + np.pi / 2, 1.05, color or X["pearl"], kind="sedan", brake=brake > 0.5,
                 pitch=pitch, girth=1.1)


def fleet(cars_):
    return C.fleet(list(cars_))


def mirrored(group: m.Group, k: float = 0.55) -> m.Group:
    """The polished floor's reflection: a copy of the cars flipped under the floor, darkened, seen
    through the floor's small transparency (the engine has no screen-space reflections)."""
    out = group.copy()
    for mob in out.get_family():
        if isinstance(mob, m.MeshMobject) and len(getattr(mob, "vertices", [])):
            pass
    out.apply_function(lambda p: np.array([p[0], p[1], -p[2] - 0.002]))
    out.set_opacity(k)
    return out


def even(n, a0=0.0):
    return [a0 + 2 * np.pi * k / n for k in range(n)]


def pools(cars_with_brake) -> m.Group:
    """A red glow on the floor behind each braking car: its lamps mirrored in the polished concrete."""
    out = []
    tex = _pool_tex()
    for car, b in cars_with_brake:
        if b <= 0.05:
            continue
        yaw = car.yaw
        d = np.array([np.cos(yaw), np.sin(yaw), 0.0])
        n_ = np.array([-d[1], d[0], 0.0])
        tail = np.array([car.x, car.y, 0.006]) - d * CAR_L * 0.47
        L, W = 1.5 * b + 0.3, 0.55
        corners = [tail + n_ * W / 2, tail - n_ * W / 2, tail - n_ * W / 2 - d * L, tail + n_ * W / 2 - d * L]
        V, F, U = G.quad_parts(corners)
        mob = G.textured(V, F, U, tex, lit=False)
        mob.set_opacity(min(1.0, 0.5 + 0.5 * b))
        out.append(mob)
    return m.Group(*out)


def contact(cars_) -> m.Group:
    """A soft dark patch under every car (the shadow map is too coarse for a 130 m dome)."""
    tex = _contact_tex()
    out = []
    for car in cars_:
        d = np.array([np.cos(car.yaw), np.sin(car.yaw), 0.0])
        n_ = np.array([-d[1], d[0], 0.0])
        c = np.array([car.x, car.y, 0.007])
        L, Wd = CAR_L * 1.08, 0.5
        corners = [c + d * L / 2 + n_ * Wd / 2, c + d * L / 2 - n_ * Wd / 2, c - d * L / 2 - n_ * Wd / 2,
                   c - d * L / 2 + n_ * Wd / 2]
        V, F, U = G.quad_parts(corners)
        out.append(G.textured(V, F, U, tex, lit=False))
    return m.Group(*out)


def cast(cars_) -> m.Group:
    """Each car's long shadow away from the low key light (the fitted shadow map is too coarse to
    draw it at this scale), a soft dark strip fading with distance."""
    tex = _cast_tex()
    k = np.array(X["light"]["stadium"]["key"], float)
    hz = np.hypot(k[0], k[1])
    s_ = -np.array([k[0], k[1], 0.0]) / hz
    p_ = np.array([-s_[1], s_[0], 0.0])
    Ls = 0.5 * hz / k[2]  # roof height / tan(elevation)
    out = []
    for car in cars_:
        d = np.array([np.cos(car.yaw), np.sin(car.yaw), 0.0])
        n_ = np.array([-d[1], d[0], 0.0])
        a0 = abs(d @ s_) * CAR_L / 2 + abs(n_ @ s_) * 0.25
        w = 2 * (abs(d @ p_) * CAR_L / 2 + abs(n_ @ p_) * 0.25) * 0.9
        c = np.array([car.x, car.y, 0.0065])
        corners = [c - s_ * a0 - p_ * w / 2, c - s_ * a0 + p_ * w / 2, c + s_ * (a0 + Ls) + p_ * w / 2,
                   c + s_ * (a0 + Ls) - p_ * w / 2]
        V, F, U = G.quad_parts(corners)
        out.append(G.textured(V, F, U, tex, lit=False))
    return m.Group(*out)


@lru_cache(maxsize=None)
def _cast_tex():
    h, w = 128, 64
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = 0.85 * np.clip(1 - y, 0, 1) ** 1.1 * np.clip((1 - np.abs(x) ** 3) * 1.6, 0, 1)
    return G.frozen(np.dstack([np.zeros((h, w, 3)), np.clip(a, 0, 1) * 255]).astype(np.uint8))


@lru_cache(maxsize=None)
def _contact_tex():
    h, w = 64, 128
    y = np.linspace(-1, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = np.clip((1 - (np.abs(x) ** 4 + np.abs(y) ** 4) ** 0.25) * 3.0, 0, 1) * 0.72
    for wx_ in (-0.6, 0.6):  # hard dark patches where the tyres touch
        for wy_ in (-0.66, 0.66):
            a += 0.9 * np.exp(-(((x - wx_) / 0.1) ** 2 + ((y - wy_) / 0.12) ** 2))
    return G.frozen(np.dstack([np.zeros((h, w, 3)), np.clip(a, 0, 1) * 255]).astype(np.uint8))


RIBBON_ROW = 13


def ribbon(text: str = "CARS 25", lit: bool = True) -> m.Group:
    """The LED ribbon along the front of the upper tier, all the way round: the count repeats."""
    r, z = _row(RIBBON_ROW)
    r -= 0.02
    z_lo = _row(RIBBON_ROW - 1)[1] + 0.22
    unit = SG.dots(((f"{text}   ", SG.AMBER, 1),))
    reps = 22
    tex = np.concatenate([unit] * reps, axis=1)
    if tex.shape[1] > 16000:  # the GPU's texture limit: keep the lamp pitch, squeeze the image
        tex = np.asarray(Image.fromarray(tex).resize((16000, max(8, tex.shape[0] * 16000 // tex.shape[1]))))
    h = z - 0.06 - z_lo
    n = 720
    a = np.linspace(np.pi * 0.5, np.pi * 0.5 - 2 * np.pi, n)  # reads left to right from inside
    lo = np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z_lo)]
    hi = np.c_[r * np.cos(a), r * np.sin(a), np.full(n, z - 0.06)]
    V = np.concatenate([hi, lo])
    u = np.linspace(0, 1, n)
    U = np.concatenate([np.c_[u, np.zeros(n)], np.c_[u, np.ones(n)]])
    k = np.arange(n - 1)
    F = np.concatenate([np.stack([k, k + n, k + n + 1], 1), np.stack([k, k + n + 1, k + 1], 1)])
    face = G.textured(V, F, U, G.frozen(tex), lit=not lit)
    rim = G.solid([annulus(r - 0.01, r + 0.5, z=z - 0.05, n=360), annulus(r - 0.01, r + 0.5, z=z_lo - 0.02, n=360)],
                  "#1A1E24", roughness=0.5)
    return m.Group(face, rim)


def halos(cars_with_brake, size=0.62) -> m.Group:
    """A soft red glow standing behind each braking car's tail lamps (the engine has no emissive
    bloom above white, so the glow is painted)."""
    out = []
    tex = _halo_tex()
    for car, b in cars_with_brake:
        if b <= 0.05:
            continue
        d = np.array([np.cos(car.yaw), np.sin(car.yaw), 0.0])
        n_ = np.array([-d[1], d[0], 0.0])
        c = np.array([car.x, car.y, 0.0]) - d * (CAR_L * 0.5 + 0.02) + [0, 0, 0.215]
        w, h = size * 1.15, size * 0.5
        corners = [c + n_ * w / 2 + [0, 0, h / 2], c - n_ * w / 2 + [0, 0, h / 2],
                   c - n_ * w / 2 - [0, 0, h / 2], c + n_ * w / 2 - [0, 0, h / 2]]
        V, F, U = G.quad_parts(corners)
        mob = G.textured(V, F, U, tex, lit=False)
        mob.set_opacity(min(1.0, b))
        out.append(mob)
    return m.Group(*out)


@lru_cache(maxsize=None)
def _halo_tex():
    h, w = 64, 128
    y = np.linspace(-1, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = np.zeros((h, w))
    for cx in (-0.52, 0.52):  # one glow per lamp, and a wide soft one round both
        a += np.exp(-(((x - cx) / 0.22) ** 2 + (y / 0.42) ** 2) * 2.2)
    a = 0.85 * a + 0.3 * np.exp(-((x / 0.9) ** 2 + (y / 0.8) ** 2) * 2.0)
    core = np.clip(a - 0.9, 0, 1)
    rgb = np.array(G.rgb("#FF2418"))[None, None] * 255 * np.ones((h, w, 1))
    rgb = rgb + (np.array([255, 200, 180]) - rgb) * core[..., None] * 0.8
    return G.frozen(np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8))


@lru_cache(maxsize=None)
def _pool_tex():
    h, w = 128, 64
    y = np.linspace(0, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = np.exp(-2.6 * y) * np.exp(-(x / 0.6) ** 2) * 1.0
    a += 0.35 * np.exp(-((np.abs(x) - 0.55) / 0.12) ** 2) * np.exp(-2.0 * y)  # two lamp streaks
    rgb = np.tile(np.array(G.rgb(Q("brake"))) * 255, (h, w, 1))
    return G.frozen(np.dstack([rgb, np.clip(a, 0, 1) * 255]).astype(np.uint8))


def slowdown_line(a_from, a_to, strength=(1.0, 0.2), r=R - 0.33) -> m.MeshMobject:
    """The red line on the floor, from the car that braked first (`a_from`) back to `a_to`."""
    n = max(8, int(abs(a_to - a_from) * R / 0.1))
    a = np.linspace(a_from, a_to, n)
    pts = np.c_[r * np.cos(a), r * np.sin(a), np.full(n, 0.012)]
    V, F = G.tube(pts, 0.018, sides=6)
    ang = np.unwrap(np.r_[a_from, np.arctan2(V[:, 1], V[:, 0])])[1:]
    t = np.clip((ang - a_from) / (a_to - a_from), 0, 1)
    kv = strength[0] + (strength[1] - strength[0]) * t
    col = np.tile(G.rgb(Q("brake")), (len(V), 1))
    return m.MeshMobject(V, F, vertex_colors=np.c_[col, np.clip(kv, 0, 1)])


def gap_strip(a_back, a_front, color=None, r=R, z=0.006, width=0.62, opacity=0.85) -> m.MeshMobject:
    z += 0.016  # above the asphalt and the red band
    """A glowing strip of floor between two ring angles (the room between two cars)."""
    V, F = annulus(r - width / 2, r + width / 2, a_back, a_front, z=z, n=max(4, int(abs(a_front - a_back) * R / 0.05)))
    mob = G.solid([(V, F)], color or Q("space"), lit=False, opacity=opacity)
    return mob


def stadium(gate_open=True, lamps=True, board=None, count: str | None = None) -> m.Group:
    parts = [floor(), paint(), stands(), wall(), gate(lamps, 1.0 if gate_open else 0.0), dome()]
    if count:
        parts.append(ribbon(count))
    if board is not None:
        parts.append(led_board(board))
    return m.Group(*parts)
