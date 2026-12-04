"""The hangar around the two cabin mock-ups, the airstairs, the queue lanes and the gate signs.

World frame: metres, z up, hangar floor at z = FLOOR. The two cabins stand side by side along y
(their noses toward +y, where the big doors open onto a sunset apron), centred at x = -CABIN_DX
("back to front", left) and x = +CABIN_DX ("random", right). Each cabin's own frame is cabin.py's,
shifted by (cx, 0, 0): its floor is at z = 0, so the hangar floor sits FLOOR below it.

Lettering lives on airport wayfinding signs (yellow Bahnschrift on charcoal) hanging over each
cabin's front end; the race clock is a lit timer panel in the same sign."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cabin as K
import shapes as G
from look import LOOK

X = LOOK.extra
FLOOR = -1.35
CABIN_DX = 3.6
FONT = str(Path.home() / ".local/share/fonts/bahnschrift.ttf")
HALL = dict(x0=-16.0, x1=16.0, y0=-30.0, y1=16.0, h=14.0)   # hangar interior box


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(weight)
    return f


# ── textures ─────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def concrete_tex():
    h = w = 1024
    n = G.fbm(h, w, 64, 11, 5)[..., None]
    n2 = G.fbm(h, w, 6, 12, 2)[..., None]
    base = G.rgb("#8F8B84")
    col = base * (0.86 + 0.22 * n + 0.06 * n2)
    stains = G.fbm(h, w, 160, 13, 3)[..., None]
    col *= 0.9 + 0.16 * np.clip((stains - 0.45) * 3, -1, 1)
    for k in range(0, h, 205):  # slab joints every 5 m (the texture covers 24 m)
        col[k:k + 3, :] *= 0.6
        col[:, k:k + 3] *= 0.6
    rng = np.random.default_rng(5)
    for _ in range(40):  # oil drips and tyre scuffs
        y, x = rng.integers(0, h - 40), rng.integers(0, w - 120)
        col[y:y + rng.integers(4, 30), x:x + rng.integers(20, 120)] *= rng.uniform(0.82, 0.93)
    return G.rgba8(col)


@lru_cache(maxsize=None)
def concrete_dim():
    """The concrete as it looks in this light, for the unlit far apron."""
    a = np.asarray(concrete_tex(), float)[..., :3] / 255 * np.array([0.92, 0.80, 0.70])
    return G.rgba8(a)


@lru_cache(maxsize=None)
def wall_tex():
    h, w = 256, 512
    x = np.arange(w)[None, :, None]
    rib = 0.5 + 0.5 * np.cos(x / w * 2 * np.pi * 16)
    n = G.fbm(h, w, 32, 21, 3)[..., None]
    col = G.rgb("#B9C0C6") * (0.72 + 0.28 * rib) * (0.92 + 0.1 * n)
    return G.rgba8(col)


@lru_cache(maxsize=None)
def apron_tex():
    h = w = 512
    n = G.fbm(h, w, 32, 31, 4)[..., None]
    col = G.rgb("#6E6A64") * (0.85 + 0.25 * n)
    col[:, 250:262] = G.rgb("#E0B12C") * 0.85  # the yellow taxi line
    return G.rgba8(col)


# ── the hangar ───────────────────────────────────────────────────────────────────────────
def floor() -> m.Group:
    x0, x1, y0, y1 = -18.0, 14.0, -16.0, 34.0
    q = G.quad_parts([(x0, y1, FLOOR), (x1, y1, FLOOR), (x1, y0, FLOOR), (x0, y0, FLOOR)],
                     uv=((0, 0), ((x1 - x0) / 24, 0), ((x1 - x0) / 24, (y1 - y0) / 24), (0, (y1 - y0) / 24)))
    g = m.Group(G.quads([q], concrete_tex(), roughness=0.38, reflectance=0.55))
    # painted bays: yellow lines round each cabin
    lines = []
    for cx in (-CABIN_DX, CABIN_DX):
        for x in (cx - 2.45, cx + 2.45):
            lines.append(G.box((x, -0.4, FLOOR + 0.004), (0.1, 15.0, 0.006)))
        for y in (-7.9, 7.1):
            lines.append(G.box((cx, y, FLOOR + 0.004), (5.0, 0.1, 0.006)))
    for x0_ in (-16.5, 11.5):  # stand lead-in lines and red safety boxes on the apron beyond
        lines.append(G.box((x0_, 4.0, FLOOR + 0.004), (0.14, 40.0, 0.006)))
    g.add(G.solid(G.join(lines), "#E3B22A", roughness=0.5))
    red = [G.box((x_, 30.0, FLOOR + 0.004), (6.0, 0.12, 0.006)) for x_ in (-12.0, 4.0)]
    red += [G.box((x_ + sx * 3.0, 31.5, FLOOR + 0.004), (0.12, 3.0, 0.006)) for x_ in (-12.0, 4.0) for sx in (-1, 1)]
    g.add(G.solid(G.join(red), "#C8332B", roughness=0.5))
    # outside: the apron under the sunset, beyond the doors
    q = G.quad_parts([(-120, 160, FLOOR - 0.01), (120, 160, FLOOR - 0.01), (120, -120, FLOOR - 0.01), (-120, -120, FLOOR - 0.01)],
                     uv=((0, 0), (14, 0), (14, 16), (0, 16)))
    g.add(G.quads([q], concrete_dim(), lit=False))
    return g


def backdrop() -> m.Group:
    """A hangar behind the mock-ups (its doors open on a dark, lamp-lit inside) and its neighbours."""
    g = m.Group()
    y = 46.0
    z0, h, w = FLOOR, 15.0, 60.0
    quads = [G.quad_parts([(-w / 2, y, z0 + h), (w / 2, y, z0 + h), (w / 2, y, z0), (-w / 2, y, z0)],
                          uv=((0, 0), (w / 6, 0), (w / 6, 2.4), (0, 2.4)))]
    for sx in (-1, 1):  # side walls going back
        quads.append(G.quad_parts([(sx * w / 2, y + 30 * (sx < 0), z0 + h), (sx * w / 2, y + 30 * (sx > 0), z0 + h),
                                   (sx * w / 2, y + 30 * (sx > 0), z0), (sx * w / 2, y + 30 * (sx < 0), z0)],
                                  uv=((0, 0), (5, 0), (5, 2.4), (0, 2.4))))
    g.add(G.quads(quads, wall_tex(), lit=False))
    dark = [G.box((0, y - 0.05, z0 + 5.5), (40, 0.1, 11.0))]           # the open doorway
    g.add(G.solid(G.join(dark), "#8C867C", lit=False))
    trim = [G.box((0, y - 0.3, z0 + h - 0.6), (w + 0.6, 0.6, 1.2)), G.box((0, y - 0.4, z0 + 11.3), (41, 0.8, 0.6))]
    for x in (-20.6, 20.6):
        trim.append(G.box((x, y - 0.4, z0 + 5.5), (1.2, 0.8, 11.0)))
    g.add(G.solid(G.join(trim), "#5B6470", lit=False))
    return g


HORIZON, MID, TOP = "#FFB874", "#E9A08C", "#4A68A6"


@lru_cache(maxsize=None)
def sky(look_az: float = 90.0, spread: float = 85.0, radius: float = 140.0, seed: int = 4) -> m.MeshMobject:
    """A curved sunset sky wall behind the view (never a full dome: a dome would shade the sun)."""
    nu, nv = 200, 160
    az = np.radians(np.linspace(look_az - spread, look_az + spread, nu))
    z = np.linspace(FLOOR - 4, 160, nv)
    A, Z = np.meshgrid(az, z, indexing="ij")
    P = np.stack([radius * np.cos(A), radius * np.sin(A), Z], -1)
    el = np.degrees(np.arctan2(Z - FLOOR, radius))
    stops = [(-9, HORIZON), (0.5, HORIZON), (5, G.mix(HORIZON, MID, 0.6)), (12, MID), (26, TOP), (90, TOP)]
    col = np.stack([np.interp(el, [s_[0] for s_ in stops], [G.rgb(s_[1])[c] for s_ in stops]) for c in range(3)], -1)
    n1 = G.fbm(nv, nu, 15, seed, 5).T
    n2 = G.fbm(nv, nu, 5, seed + 9, 4).T
    k = np.clip((n1 * 0.74 + n2 * 0.26 - 0.54) * 3.4, 0, 1) * np.clip((el - 3.0) / 4, 0, 1) * 0.8
    col = col * (1 - k[..., None]) + G.rgb("#FFE3C8") * k[..., None]
    a = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    return m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(nu * nv)])


@lru_cache(maxsize=None)
def outside() -> m.Group:
    """What the doors frame: a parked airliner and a low terminal on the far apron."""
    g = m.Group()
    parts = []
    # far terminal block with a glass band
    parts.append((G.box((-60, 90, FLOOR + 5), (70, 12, 10)), "#B7AEA3"))
    parts.append((G.box((-60, 83.9, FLOOR + 6.0), (68, 0.2, 3.2)), "#6E7F96"))
    g.add(G.coloured(parts, lit=False))
    return g
    # a parked jet, side-on, nose to the right
    jet = []
    t = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    rings = []
    for x, r in ((-18, 0.3), (-16, 1.2), (-12, 1.9), (10, 1.9), (13, 1.6), (15, 0.8), (15.8, 0.2)):
        rings.append(np.c_[np.full(24, x), r * np.cos(t), r * np.sin(t)])
    V, F = G.loft(rings, caps=True)
    jet.append(((V + [6, 48, FLOOR + 3.2], F), "#F2F0EC"))
    jet.append((G.hexahedron([(-17, 47.8, FLOOR + 4), (-13, 47.8, FLOOR + 4), (-13, 48.2, FLOOR + 4), (-17, 48.2, FLOOR + 4),
                              (-19, 47.8, FLOOR + 11), (-16.5, 47.8, FLOOR + 11), (-16.5, 48.2, FLOOR + 11), (-19, 48.2, FLOOR + 11)]), "#1E4E9C"))
    jet.append((G.box((6, 48, FLOOR + 2.4), (6, 30, 0.35)), "#E6E3DD"))  # wings
    for y in (42, 54):
        jet.append((G.cyl((7, y, FLOOR + 1.6), 0.9, 3.4, axis="x", n=20), "#D9D6CF"))
    jet.append((G.box((6, 48, FLOOR + 0.6), (0.4, 0.4, 1.2)), "#2B2C30"))
    g.add(G.coloured(jet, lit=False))
    return g


# ── the jet bridge and the queue lane (in front of each cabin's nose) ─────────────────────
BRIDGE_L = 7.0       # corridor length from the doorway
STAIR_RUN = 2.4      # stair at its far end, down to the apron
BW, BH = 1.5, 2.3    # interior width, height


def jet_bridge(cx: float) -> m.Group:
    """A glass-sided jet bridge from the front doorway out toward +y on two leg pairs, with a stair
    down to the apron at its end (a mock-up's boarding bridge)."""
    y0, y1 = K.Y_FRONT, K.Y_FRONT + BRIDGE_L
    frame, glass, roof, floor_ = [], [], [], []
    floor_.append(G.box((cx, (y0 + y1) / 2, -0.06), (BW + 0.2, BRIDGE_L, 0.12)))
    roof.append(G.box((cx, (y0 + y1) / 2, BH + 0.08), (BW + 0.3, BRIDGE_L, 0.16)))
    for sx in (-1, 1):
        x = cx + sx * (BW / 2 + 0.05)
        glass.append(G.box((x, (y0 + y1) / 2, BH / 2 + 0.45), (0.03, BRIDGE_L, BH - 0.9)))
        frame.append(G.box((x, (y0 + y1) / 2, 0.22), (0.1, BRIDGE_L, 0.44)))       # solid lower wall
        frame.append(G.box((x, (y0 + y1) / 2, BH - 0.02), (0.1, BRIDGE_L, 0.12)))  # top rail
        for y in np.linspace(y0 + 0.1, y1 - 0.1, 8):
            frame.append(G.box((x, y, BH / 2), (0.1, 0.08, BH)))
        for y in (y0 + 1.6, y1 - 1.0):  # legs and wheels
            frame.append(G.beam((cx + sx * 0.55, y, FLOOR), (cx + sx * 0.55, y, -0.12), 0.18, 0.18))
            frame.append(G.cyl((cx + sx * 0.55, y, FLOOR + 0.22), 0.22, 0.16, axis="x", n=18))
    # the stair down at the end
    steps, rails = [], []
    n = 8
    for i in range(n):
        f = 1 - (i + 1) / (n + 1)
        steps.append(G.box((cx, y1 + STAIR_RUN * (i + 0.5) / n, FLOOR + f * -FLOOR - 0.03), (1.1, STAIR_RUN / n + 0.03, 0.06)))
    for sx in (-0.58, 0.58):
        rails.append(G.beam((cx + sx, y1, 1.0), (cx + sx, y1 + STAIR_RUN, FLOOR + 1.0), 0.05, 0.05))
        for k in range(4):
            f = k / 3
            yy, zz = y1 + STAIR_RUN * f, -FLOOR * (1 - f) + FLOOR
            rails.append(G.beam((cx + sx, yy, zz), (cx + sx, yy, zz + 1.0), 0.04, 0.04))
    return m.Group(G.solid(G.join(floor_ + roof), "#D8D6D0", roughness=0.45, metallic=0.2),
                   G.solid(G.join(frame), "#5A6270", roughness=0.4, metallic=0.6),
                   G.solid(G.join(glass), "#BFD6E6", roughness=0.08, metallic=0.3, reflectance=0.8, opacity=0.16),
                   G.solid(G.join(steps), "#C9CDD1", roughness=0.4, metallic=0.5),
                   G.solid(G.join(rails), "#F2C230", roughness=0.4, metallic=0.2))


def stairs(cx: float) -> m.Group:  # (kept name: the mock-up's way in)
    return jet_bridge(cx)


def stair_path(cx: float, n: int):
    """Spots for the line: (x, y, z, yaw): in the jet bridge, down its stair, then lanes on the
    apron that fold back and forth. Everyone faces the cabin (-y) except on return lanes."""
    pts = []
    y1 = K.Y_FRONT + BRIDGE_L
    for i in range(n):
        if i < 10:  # in the bridge
            pts.append((cx + (0.12 if i % 2 else -0.1), K.Y_FRONT + 0.4 + 0.66 * i, 0.0, -np.pi / 2))
        elif i < 13:  # the stair
            f = (i - 9.5) / 3.4
            pts.append((cx, y1 + STAIR_RUN * f, -FLOOR * (1 - f) + FLOOR, -np.pi / 2))
        else:
            k = i - 13
            pts.append((cx, y1 + STAIR_RUN + 0.6 + 0.7 * k, FLOOR, -np.pi / 2))
    return pts


def stanchions(cx: float, n: int = 26, lanes: int = 1) -> m.Group:
    y_start = K.Y_FRONT + BRIDGE_L + STAIR_RUN + 0.3
    posts, belts = [], []
    ys = y_start + np.arange(n) * 0.8
    for sx in [-0.55 + 1.1 * k for k in range(lanes + 1)]:
        for y in ys:
            posts.append(G.cyl((cx + sx, y, FLOOR + 0.48), 0.03, 0.96, n=10))
            posts.append(G.cyl((cx + sx, y, FLOOR + 0.01), 0.16, 0.02, n=18))
        for a, b in zip(ys[:-1], ys[1:]):
            belts.append(G.box((cx + sx, (a + b) / 2, FLOOR + 0.9), (0.01, b - a, 0.05)))
    return m.Group(G.solid(G.join(posts), "#B8BEC5", roughness=0.3, metallic=0.8),
                   G.solid(G.join(belts), "#1E3E7A", roughness=0.6))


# ── gate signs: name + race clock ────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def sign_face(name: str, clock: str | None, done: bool = False, accent: str | None = None) -> np.ndarray:
    W, H = 1200, 520 if clock is not None else 240
    im = Image.new("RGB", (W, H), tuple(int(v * 255) for v in G.rgb(X["sign"]["face"])))
    d = ImageDraw.Draw(im)
    ink = tuple(int(v * 255) for v in G.rgb(accent or X["sign"]["ink"]))
    d.text((60, 120), name, font=font(132), fill=ink, anchor="lm")
    if clock is not None:
        d.rectangle([40, 250, W - 40, H - 40], fill=(10, 10, 12))
        glow = Image.new("RGB", (W, H), (0, 0, 0))
        gd = ImageDraw.Draw(glow)
        amber = (255, 196, 60) if not done else (255, 228, 140)
        gd.text((W / 2, (250 + H - 40) / 2 + 6), clock, font=font(230, "Bold SemiCondensed"), fill=amber, anchor="mm")
        blur = glow.filter(ImageFilter.GaussianBlur(14))
        im = Image.composite(im, im, Image.new("L", (W, H), 255))
        arr = np.asarray(im, float) + np.asarray(blur, float) * 0.55 + np.asarray(glow, float)
        im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


def gate_sign(cx: float, name: str, clock: str | None = None, done: bool = False, y: float = 7.0, z: float = 4.3,
              width: float = 3.6, face_yaw: float = 0.0, accent: str | None = None) -> m.Group:
    """A hanging sign over a cabin's nose, its face toward -y (the race camera behind the cabins)."""
    tex = sign_face(name, clock, done, accent)
    h = width * tex.shape[0] / tex.shape[1]
    c, s = np.cos(face_yaw), np.sin(face_yaw)
    R = lambda v: np.array([cx + v[0] * c - v[1] * s, y + v[0] * s + v[1] * c, v[2]])
    corners = [R((-width / 2, -0.06, z + h / 2)), R((width / 2, -0.06, z + h / 2)),
               R((width / 2, -0.06, z - h / 2)), R((-width / 2, -0.06, z - h / 2))]
    face = G.quads([G.quad_parts(corners)], tex, lit=False)
    box = G.box((0, 0.0, z), (width + 0.12, 0.1, h + 0.12))
    V = np.array([R(v) for v in box[0]])
    frame = G.solid((V, box[1]), "#15171A", roughness=0.4, metallic=0.5)
    posts = [G.beam(R((sx * (width / 2 + 0.12), 0.0, FLOOR)), R((sx * (width / 2 + 0.12), 0.0, z + h / 2 + 0.1)), 0.12, 0.12)
             for sx in (-1, 1)]
    return m.Group(frame, face, G.solid(G.join(posts), "#2C3036", metallic=0.6, roughness=0.4))


@lru_cache(maxsize=None)
def board_face(rows: tuple) -> np.ndarray:
    """A departures-style results board: one line per method, name left, time right (lit amber)."""
    W_, H_ = 1400, 140 + 170 * len(rows)
    im = Image.new("RGB", (W_, H_), tuple(int(v * 255) for v in G.rgb(X["sign"]["face"])))
    d = ImageDraw.Draw(im)
    ink = tuple(int(v * 255) for v in G.rgb(X["sign"]["ink"]))
    d.text((60, 75), "BOARDING TIME", font=font(78), fill=(235, 232, 224), anchor="lm")
    glow = Image.new("RGB", (W_, H_), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for k, (name, t, lit) in enumerate(rows):
        y = 140 + 170 * k + 85
        d.rectangle([40, y - 75, W_ - 40, y + 75], fill=(14, 14, 16))
        d.text((80, y), name, font=font(96), fill=ink, anchor="lm")
        if t:
            gd.text((W_ - 80, y + 4), t, font=font(140, "Bold SemiCondensed"), fill=(255, 228, 140) if lit else (255, 196, 60),
                    anchor="rm")
    blur = glow.filter(ImageFilter.GaussianBlur(12))
    arr = np.asarray(im, float) + np.asarray(blur, float) * 0.55 + np.asarray(glow, float)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return G.frozen(np.dstack([np.asarray(im), np.full((H_, W_), 255, np.uint8)]))


def results_board(rows, x=0.0, y=12.0, z=4.2, width=6.0) -> m.Group:
    tex = board_face(tuple(rows))
    h = width * tex.shape[0] / tex.shape[1]
    corners = [(x - width / 2, y - 0.07, z + h / 2), (x + width / 2, y - 0.07, z + h / 2),
               (x + width / 2, y - 0.07, z - h / 2), (x - width / 2, y - 0.07, z - h / 2)]
    face = G.quads([G.quad_parts(corners)], tex, lit=False)
    frame = G.solid(G.box((x, y, z), (width + 0.16, 0.12, h + 0.16)), "#15171A", roughness=0.4, metallic=0.5)
    posts = G.solid(G.join([G.beam((x + sx * width * 0.36, y + 0.1, FLOOR), (x + sx * width * 0.36, y + 0.1, z), 0.16, 0.16)
                            for sx in (-1, 1)]), "#2C3036", metallic=0.6, roughness=0.4)
    return m.Group(frame, face, posts)


def hangar(look_az: float = 90.0) -> m.Group:
    return m.Group(sky(look_az), outside(), floor(), backdrop())
