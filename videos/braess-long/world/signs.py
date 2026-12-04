"""Everything the video says in type is a thing a road would carry, standing in the model:

- numbers that change (trip time, cars on a bridge, before / now): amber dot-matrix road signs
- names (the street, home, work, the paradox): green street signs on posts
- the question: paint on the asphalt

No lettering floats over the picture. Boards lean back to face the camera of the view they were
made for, stand on posts and cast shadows like everything else."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import shapes as G

FONT = {  # 5 x 7 dots
    "0": "01110 10001 10011 10101 11001 10001 01110", "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00010 00100 01000 11111", "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010", "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110", "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110", "9": "01110 10001 10001 01111 00001 00010 01100",
    "A": "01110 10001 10001 11111 10001 10001 10001", "B": "11110 10001 10001 11110 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111", "F": "11111 10000 10000 11110 10000 10000 10000",
    "I": "01110 00100 00100 00100 00100 00100 01110", "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 11001 10101 10011 10011 10001", "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000", "R": "11110 10001 10001 11110 10100 10010 10001",
    "T": "11111 00100 00100 00100 00100 00100 00100", "W": "10001 10001 10001 10101 10101 11011 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "U": "10001 10001 10001 10001 10001 10001 01110",
    "+": "00000 00100 00100 11111 00100 00100 00000", "=": "00000 00000 11111 00000 11111 00000 00000",
    "C": "01110 10001 10000 10000 10000 10001 01110", "D": "11110 10001 10001 10001 10001 10001 11110",
    "G": "01110 10001 10000 10111 10001 10001 01111", "H": "10001 10001 10001 11111 10001 10001 10001",
    "K": "10001 10010 10100 11000 10100 10010 10001", "L": "10000 10000 10000 10000 10000 10000 11111",
    "V": "10001 10001 10001 10001 10001 01010 00100", "Y": "10001 10001 01010 00100 00100 00100 00100",
    "X": "10001 10001 01010 00100 01010 10001 10001", "Z": "11111 00001 00010 00100 01000 10000 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100", "Q": "01110 10001 10001 10001 10101 10010 01101",
    "?": "01110 10001 00001 00010 00100 00000 00100", "-": "00000 00000 00000 11111 00000 00000 00000",
    ":": "0 0 1 0 1 0 0", ".": "0 0 0 0 0 0 1", "!": "1 1 1 1 1 0 1",
    " ": "000 000 000 000 000 000 000",
}
AMBER = "#FFB21A"


@lru_cache(maxsize=None)
def dots(lines: tuple) -> np.ndarray:
    """A dot-matrix face. `lines` = ((text, colour, dot scale), …), centred, one under another."""
    cell = 12
    rows = []
    for text, color, k in lines:
        grids = [np.array([[c == "1" for c in row] for row in FONT[ch].split()]) for ch in text]
        gap = np.zeros((7, 1), bool)
        g = np.concatenate([p for gr in grids for p in (gr, gap)][:-1], axis=1)
        rows.append((np.kron(g, np.ones((k, k), bool)), color, k))
    W = max(r[0].shape[1] for r in rows) + 4
    H = sum(r[0].shape[0] for r in rows) + 2 * (len(rows) + 1)
    im = Image.new("RGB", (W * cell, H * cell), (9, 9, 11))
    d = ImageDraw.Draw(im)
    for j in range(H):  # the unlit lamps
        for i in range(W):
            d.ellipse([i * cell + 3, j * cell + 3, i * cell + 8, j * cell + 8], fill=(34, 29, 24))
    y = 2
    for g, color, k in rows:
        x = (W - g.shape[1]) // 2
        tone = tuple(int(v * 255) for v in G.rgb(color))
        # one lamp per font dot, as big as the dot's block
        for j in range(0, g.shape[0], k):
            for i in range(0, g.shape[1], k):
                if g[j, i]:
                    x0, y0, s = (x + i) * cell, (y + j) * cell, k * cell
                    d.ellipse([x0 + s * 0.04, y0 + s * 0.04, x0 + s * 0.96, y0 + s * 0.96], fill=tone)
        y += g.shape[0] + 2
    return G.frozen(np.dstack([np.asarray(im), np.full((H * cell, W * cell), 255, np.uint8)]))


@lru_cache(maxsize=None)
def green(lines: tuple) -> np.ndarray:
    """A green street-sign face. `lines` = ((text, pixel size), …)."""
    fonts = []
    for text, size in lines:
        f = ImageFont.truetype(G.font_file(), size)
        f.set_variation_by_name("Bold")
        fonts.append(f)
    W = int(max(f.getlength(t) for (t, _), f in zip(lines, fonts)) + 130)
    H = int(sum(s * 1.18 for _, s in lines) + 66)
    im = Image.new("RGB", (W, H), (9, 106, 70))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, W - 13, H - 13], radius=14, outline=(244, 248, 244), width=9)
    y = 32
    for (text, size), f in zip(lines, fonts):
        d.text((W / 2, y + size * 0.59), text, font=f, fill=(250, 253, 250), anchor="mm")
        y += size * 1.18
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


# ── the times (draft 4) ──────────────────────────────────────────────────────────────────
# A time that never changes is painted on its road (long road 45, shortcut 0); a time that changes
# is lamps (a bridge's sign beside it); a trip is an addition on the big sign, each part in the
# colour of the place it comes from.
CAR_ICON = "0011100 0100010 1111111 1111111 0100010"


def _grid(text: str) -> np.ndarray:
    grids = [np.array([[c == "1" for c in row] for row in FONT[ch].split()]) for ch in text]
    gap = np.zeros((7, 1), bool)
    return np.concatenate([p for gr in grids for p in (gr, gap)][:-1], axis=1)


def _lamps(W: int, H: int, items) -> np.ndarray:
    """A W x H lamp field with `items` = ((grid, colour, scale, column, row), …) lit on it."""
    cell = 12
    im = Image.new("RGB", (W * cell, H * cell), (9, 9, 11))
    d = ImageDraw.Draw(im)
    for j in range(H):
        for i in range(W):
            d.ellipse([i * cell + 3, j * cell + 3, i * cell + 8, j * cell + 8], fill=(34, 29, 24))
    for g, color, k, x, y in items:
        tone = tuple(int(v * 255) for v in G.rgb(color))
        for j in range(g.shape[0]):
            for i in range(g.shape[1]):
                if g[j, i]:
                    x0, y0, s = (x + i * k) * cell, (y + j * k) * cell, k * cell
                    d.ellipse([x0 + s * 0.04, y0 + s * 0.04, x0 + s * 0.96, y0 + s * 0.96], fill=tone)
    return G.frozen(np.dstack([np.asarray(im), np.full((H * cell, W * cell), 255, np.uint8)]))


@lru_cache(maxsize=None)
def bridge_face(minutes: int, cars: int, color: str = AMBER, empty: str = "#7A6136") -> np.ndarray:
    """A bridge's sign: its minutes now, and six places for cars, one lit for each car on it."""
    W = 31
    number, unit = _grid(str(minutes)), _grid("MIN")
    items = [(number, color, 2, (W - 2 * number.shape[1]) // 2, 2),
             (unit, color, 1, (W - unit.shape[1]) // 2, 18)]
    icon = np.array([[c == "1" for c in row] for row in CAR_ICON.split()])
    for i in range(6):
        items.append((icon, color if i < cars else empty, 1, 3 + 9 * (i % 3), 28 + 7 * (i // 3)))
    return _lamps(W, 42, tuple(items))


@lru_cache(maxsize=None)
def sum_face(rows: tuple, title: str = "TRIP MINUTES", title_scale: int = 1) -> np.ndarray:
    """The trip sign. `rows` = (((text, colour), …), …): each row one addition, its parts side by
    side. A part whose colour is None is not lit yet but keeps its place."""
    def width(row):
        return sum(2 * _grid(t).shape[1] for t, _ in row) + 5 * (len(row) - 1)

    head = _grid(title)
    W = max(max(width(r) for r in rows), head.shape[1] * title_scale) + 8
    items = [(head, AMBER, title_scale, (W - head.shape[1] * title_scale) // 2, 3)]
    y = 8 + 7 * title_scale + 4
    for row in rows:
        x = (W - width(row)) // 2
        for text, color in row:
            g = _grid(text)
            if color:
                items.append((g, color, 2, x, y))
            x += 2 * g.shape[1] + 5
        y += 19
    return _lamps(W, y - 2, tuple(items))


# a sum's colours: the bridge's minutes amber (red when jammed), the long road's blue
BRIDGE_INK, ROAD_INK, TOTAL_INK = AMBER, "#5CC4FF", "#FFF3DC"


def trip_row(a: str, b: str, c: str, ca=None, cb=None, cc=None, op: str = TOTAL_INK) -> tuple:
    """a + b = c; a colour of None leaves that part (and the sign before it) dark."""
    return ((a, ca), ("+", op if cb else None), (b, cb), ("=", op if cc else None), (c, cc))


def road_paint(name: str, s: float, text: str, length: float, height: float, color: str, unit: str = "MIN",
               cover: bool = True, flip: bool = False) -> m.Group:
    """A time painted along a road, bending with it, read left to right on the north-up map.
    `s` is the middle of the lettering as a distance along the road. `cover` lays plain asphalt
    under it, so the lane dashes do not run through the figures."""
    import town

    big = ImageFont.truetype(G.font_file(), 400)
    big.set_variation_by_name("Bold")
    small = ImageFont.truetype(G.font_file(), 250)
    small.set_variation_by_name("Bold")
    gap = 90 if unit else 0
    wn, wu = big.getlength(text), small.getlength(unit) if unit else 0
    W, H = int(wn + gap + wu + 40), 330
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.text((20, 308), text, font=big, fill=255, anchor="ls")
    if unit:
        d.text((20 + wn + gap, 308), unit, font=small, fill=255, anchor="ls")
    wear = np.clip((G.fbm(H, W, 7, 117, 3) - 0.2) * 6.0, 0.72, 1)
    tex = np.dstack([np.tile(G.rgb(color) * 255, (H, W, 1)), np.asarray(mask, float) * wear]).astype(np.uint8)
    length = length or height * W / H
    path = town.ROADS[name]
    eastward = (np.cos(path.at(s)[1]) >= 0) != flip  # flip: to be read from the other side
    a, b = s - length / 2, s + length / 2
    n = 60
    parts = []
    if cover:
        L, R = town.ribbon(name, a - 0.12, b + 0.12, 0.12 if name == "short" else 0.17, lift=0.002, n=n)
        V, F = town._strip(L, R)
        v = np.linspace(0, 1, n)
        uv = np.c_[np.r_[np.full(n, 0.2), np.full(n, 0.4)], np.r_[v, v]]
        parts.append(G.textured(V, F, uv, town.asphalt("plain_open"), roughness=0.9, reflectance=0.25))
    L, R = town.ribbon(name, a, b, height / 2, lift=0.013, n=n)  # L is left of travel
    u = np.linspace(0, 1, n)
    if eastward:
        top, bottom = L, R
    else:  # travel heads west: the picture starts at the far end and its top is right of travel
        top, bottom = R[::-1], L[::-1]
    V, F = town._strip(top, bottom)
    uv = np.concatenate([np.c_[u, np.zeros(n)], np.c_[u, np.ones(n)]])
    if np.cross(V[F[0, 1]] - V[F[0, 0]], V[F[0, 2]] - V[F[0, 0]])[2] < 0:
        F = F[:, ::-1]
    parts.append(G.textured(V, F, uv, G.frozen(tex), roughness=0.85))
    return m.Group(*parts)


def board(center, width: float, texture: np.ndarray, phi: float, ground: float = 0.0, posts: int = 2,
          frame: str = "#2B2F34", depth: float = 0.09, glow: bool = True, rim: float = 0.07,
          yaw: float = 0.0) -> m.Group:
    """A sign: a box with the face on it, leaning back by `phi` degrees, on posts down to `ground`."""
    c = np.asarray(center, float)
    p = np.radians(phi)
    cy, sy = np.cos(yaw), np.sin(yaw)  # 0 faces a camera to the south
    right = np.array([cy, sy, 0.0])
    ahead = np.array([-sy, cy, 0.0])
    up = ahead * np.cos(p) + np.array([0.0, 0.0, np.sin(p)])
    near = -ahead * np.sin(p) + np.array([0.0, 0.0, np.cos(p)])  # toward the camera
    height = width * texture.shape[0] / texture.shape[1]
    hw, hh = width / 2, height / 2

    def corner(u, v, w):
        return c + right * u + up * v + near * w

    face = G.quad_parts([corner(-hw, hh, 0.006), corner(hw, hh, 0.006), corner(hw, -hh, 0.006), corner(-hw, -hh, 0.006)])
    o = rim
    ring = [(-hw - o, -hh - o), (hw + o, -hh - o), (hw + o, hh + o), (-hw - o, hh + o)]
    case = G.hexahedron([corner(u, v, -depth) for u, v in ring] + [corner(u, v, 0.0) for u, v in ring])
    parts = [(case, frame)]
    xs = {1: (0.0,), 2: (-0.72, 0.72)}[posts]
    for k in xs:
        top = corner(k * hw, -hh * 0.6, -depth - 0.04)
        parts.append((G.beam((top[0], top[1], ground), top, 0.075, 0.075), "#8A9096"))
        parts.append((G.box((top[0], top[1], ground + 0.04), (0.2, 0.2, 0.08)), "#6E6A62"))
    return m.Group(G.coloured(parts, roughness=0.45, metallic=0.35), G.quads([face], texture, lit=not glow,
                                                                           roughness=0.7))


def paint(center, width: float, text: str, color: str = "#FFB300", size: int = 640) -> m.MeshMobject:
    """Letters painted flat on the road, worn at the edges."""
    f = ImageFont.truetype(G.font_file(), size)
    f.set_variation_by_name("Bold")
    W, H = int(f.getlength(text) + 80), int(size * 1.15)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((W / 2, H / 2), text, font=f, fill=255, anchor="mm")
    wear = np.clip((G.fbm(H, W, 7, 111, 3) - 0.24) * 5.0, 0.55, 1)
    a = np.asarray(mask, float) * wear
    tex = np.dstack([np.tile(G.rgb(color) * 255, (H, W, 1)), a]).astype(np.uint8)
    h = width * H / W
    x, y, z = center
    v, fc, uv = G.quad_parts([(x - width / 2, y + h / 2, z), (x + width / 2, y + h / 2, z), (x + width / 2, y - h / 2, z),
                              (x - width / 2, y - h / 2, z)])
    return G.textured(v, fc, uv, G.frozen(tex), roughness=0.85)
