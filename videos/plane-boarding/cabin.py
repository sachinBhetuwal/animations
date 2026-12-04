"""The cabin mock-up: a 12-row, 6-abreast fuselage section with one aisle (the 2012 test's mock 757:
72 seats), built at true size in metres. Its own frame: x across (A..C left, D..F right), y along
the cabin (front = +y, row 1 at y = 4.4, row 12 at y = -4.4), z up, cabin floor at z = 0.

The shell has real window holes (the low sun throws window patches across the seats), a door at the
front left, and a crown ("lid") that can be on (inside a plane) or off (the mock-up seen from above).
Bins along both walls: an open shell per side with one door per row; a door can stand open, a
row's stow light (gold) can glow, and the bin lip carries the row number.

`Cabin(...)` -> m.Group. Everything that varies per shot is a parameter; the meshes are cached."""

from __future__ import annotations

from dataclasses import dataclass, field
from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import shapes as G
from look import LOOK

X = LOOK.extra
ROWS = 12
PITCH = 0.8
RI, RO = 1.9, 2.0         # shell inner / outer radius
ZC = 1.0                  # tube centre height (floor chord at z = 0)
Y_FRONT, Y_BACK = 6.3, -5.5
SEAT_X = {"A": -1.40, "B": -0.95, "C": -0.50, "D": 0.50, "E": 0.95, "F": 1.40}
AISLE = 0.27              # half width
CUT_Z = 2.06              # where the shell is cut when the lid is off
DOOR = None              # (the entrance is the doorway in the front bulkhead)
ENTRY_Y = Y_FRONT - 0.35  # where a passenger stands just inside
WIN_Z, WIN_H, WIN_W = 1.22, 0.36, 0.25


def row_y(r: int) -> float:
    return 4.4 - PITCH * (r - 1)


def seat_pos(row: int, seat: str) -> np.ndarray:
    return np.array([SEAT_X[seat], row_y(row) - 0.05, 0.0])


def _phi(z, r=RI):
    return float(np.arccos(np.clip((ZC - z) / r, -1, 1)))


def _pt(side, y, phi, r):
    return np.array([side * r * np.sin(phi), y, ZC - r * np.cos(phi)])


# ── shell ────────────────────────────────────────────────────────────────────────────────
def _grid(ys, phis, side, r, keep=None):
    ys, phis = np.asarray(ys), np.asarray(phis)
    V = np.array([_pt(side, y, p, r) for y in ys for p in phis])
    n = len(phis)
    F = []
    for i in range(len(ys) - 1):
        for j in range(n - 1):
            if keep is not None and not keep((ys[i] + ys[i + 1]) / 2, (phis[j] + phis[j + 1]) / 2):
                continue
            a, b = i * n + j, (i + 1) * n + j
            F += [[a, b, b + 1], [a, b + 1, a + 1]] if side < 0 else [[a, b + 1, b], [a, a + 1, b + 1]]
    F = np.array(F, np.int64)
    if r < (RI + RO) / 2:  # the inner layer faces the inside
        F = F[:, ::-1]
    return V, F


def _window_panel(y0, y1, p0, p1, yc, side, r, M=8, K=5):
    """One wall panel between y0..y1 and angles p0..p1 with a rounded window hole, as rings
    lofted from the window outline out to the panel border (matching edge samples)."""
    # border samples: M per side, counter-clockwise in (y, phi) starting bottom-left
    ys, ps = np.linspace(y0, y1, M + 1), np.linspace(p0, p1, M + 1)
    border = ([(y, p0) for y in ys[:-1]] + [(y1, p) for p in ps[:-1]] +
              [(y, p1) for y in ys[::-1][:-1]] + [(y0, p) for p in ps[::-1][:-1]])
    border = np.array(border)
    pc = (_phi(WIN_Z, r))
    hw, hh = WIN_W / 2, WIN_H / 2 / r  # half sizes in y and in angle
    d = border - [yc, pc]
    ang = np.arctan2(d[:, 1] / hh, d[:, 0] / hw)
    c, s = np.cos(ang), np.sin(ang)
    pw = 3.2
    outline = np.c_[yc + hw * np.sign(c) * np.abs(c) ** (2 / pw), pc + hh * np.sign(s) * np.abs(s) ** (2 / pw)]
    rings = [outline + (border - outline) * (k / K) ** 1.3 for k in range(K + 1)]
    n = len(border)
    V = np.array([_pt(side, y, p, r) for ring in rings for y, p in ring])
    F = []
    for k in range(K):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
    F = np.array(F, np.int64)
    if (side < 0) != (r < (RI + RO) / 2):
        F = F[:, ::-1]
    return (V, F), outline


@lru_cache(maxsize=None)
def shell_parts(lid: bool, cut: float = CUT_Z):
    """{'skin': (V,F) outer white, 'wall': (V,F) inner panels, 'trim': window tunnels + cut edges}."""
    skin, wall, trim, belly = [], [], [], []
    M = 8
    pw0, pw1 = _phi(0.86), _phi(min(1.62, cut - 0.02))  # the window band (same angles on both layers)
    p_floor = _phi(0.0)
    p_top = _phi(cut) if not lid else np.pi
    rows_edges = [row_y(r) + PITCH / 2 for r in range(1, ROWS + 1)] + [row_y(ROWS) - PITCH / 2]
    for side in (-1, 1):
        for layer, r in (("wall", RI), ("skin", RO)):
            dest = wall if layer == "wall" else skin
            for i in range(ROWS):
                y1, y0 = rows_edges[i], rows_edges[i + 1]
                yc = (y0 + y1) / 2 + 0.05
                panel, _ = _window_panel(y0, y1, pw0, pw1, yc, side, r, M=M)
                dest.append(panel)
            ys_rows = np.unique(np.concatenate([np.linspace(rows_edges[i + 1], rows_edges[i], M + 1) for i in range(ROWS)]))
            lo = p_floor if layer == "wall" else 0.0
            dest.append(_grid(ys_rows, np.linspace(lo, pw0, 9 if layer == "wall" else 16), side, r))
            dest.append(_grid(ys_rows, np.linspace(pw1, p_top, 7 if not lid else 22), side, r))
            # the ends (front with the door on the left, back galley), no windows
            for ya, yb in ((rows_edges[0], Y_FRONT), (Y_BACK, rows_edges[-1])):
                ys = np.linspace(ya, yb, 13)
                keep = None

                dest.append(_grid(ys, np.linspace(lo, p_top, 40 if lid else 28), side, r, keep))
        # window tunnels: inner outline to outer outline
        for i in range(ROWS):
            y1, y0 = rows_edges[i], rows_edges[i + 1]
            yc = (y0 + y1) / 2 + 0.05
            _, oi = _window_panel(y0, y1, pw0, pw1, yc, side, RI, M=M)
            _, oo = _window_panel(y0, y1, pw0, pw1, yc, side, RO, M=M)
            ri = np.array([_pt(side, y, p, RI) for y, p in oi])
            ro = np.array([_pt(side, y, p, RO) for y, p in oo])
            n = len(ri)
            V = np.vstack([ri, ro])
            F = np.array([[i_, (i_ + 1) % n, (i_ + 1) % n + n] for i_ in range(n)] + [[i_, (i_ + 1) % n + n, i_ + n] for i_ in range(n)])
            trim.append((V, F if side > 0 else F[:, ::-1]))
        if not lid:  # the cut edge: a thick white rim along both sides
            ys = np.linspace(Y_BACK, Y_FRONT, 60)
            a = np.array([_pt(side, y, p_top, RI) for y in ys])
            b = np.array([_pt(side, y, p_top, RO) for y in ys])
            trim.append(G.loft([a, b], caps=False))
    # end rings (the section's cut ends) and bulkheads
    for y in (Y_BACK, Y_FRONT):
        top = p_top
        ph = np.linspace(-top, top, 90)
        a = np.array([[RI * np.sin(p), y, ZC - RI * np.cos(p)] for p in ph])
        b = np.array([[RO * np.sin(p), y, ZC - RO * np.cos(p)] for p in ph])
        trim.append(G.loft([a, b], caps=False))
        pf = _phi(0.0, RO)
        b2 = np.array([[RO * np.sin(p), y, ZC - RO * np.cos(p)] for p in np.linspace(-pf, pf, 40)])
        b3 = np.array([[RO * np.sin(pf) * k, y, 0.0] for k in np.linspace(-1, 1, 40)])
        belly.append(G.loft([b2, b3], caps=False))
        belly.append(G.loft([b3, b2], caps=False))
    return {"skin": G.join(skin), "wall": G.join(wall), "trim": G.join(trim), "belly": G.join(belly)}


@lru_cache(maxsize=None)
def crown():
    """The shell above CUT_Z on both layers, its cut edges and end caps: the removable roof."""
    p0 = _phi(CUT_Z)
    out = {"skin": [], "wall": [], "trim": []}
    ys = np.linspace(Y_BACK, Y_FRONT, 60)
    for side in (-1, 1):
        out["wall"].append(_grid(ys, np.linspace(p0, np.pi, 16), side, RI))
        out["skin"].append(_grid(ys, np.linspace(p0, np.pi, 16), side, RO))
        a = np.array([_pt(side, y, p0, RI) for y in ys])
        b = np.array([_pt(side, y, p0, RO) for y in ys])
        out["trim"].append(G.loft([a, b], caps=False))
    for y in (Y_BACK, Y_FRONT):
        ph = np.linspace(-np.pi, -p0, 30)
        for rng in (ph, -ph[::-1]):
            a = np.array([[RI * np.sin(p), y, ZC - RI * np.cos(p)] for p in rng])
            b = np.array([[RO * np.sin(p), y, ZC - RO * np.cos(p)] for p in rng])
            out["trim"].append(G.loft([a, b], caps=False))
        zs = np.linspace(CUT_Z, ZC + RI, 10)
        L_ = np.array([(-np.sqrt(max(RI**2 - (z - ZC) ** 2, 0)), y, z) for z in zs])
        R_ = np.array([(np.sqrt(max(RI**2 - (z - ZC) ** 2, 0)), y, z) for z in zs])
        out["wall"].append(G.loft([L_, R_], caps=False))
        out["wall"].append(G.loft([R_, L_], caps=False))
    return {k: G.join(v) for k, v in out.items()}, None


# ── seats ────────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def seat_model():
    """One seat facing +y, centred on x = 0, y = 0: {'fabric', 'cover', 'frame'} (V, F)."""
    from people import rounded_block

    fabric, cover, frame = [], [], []
    fabric.append(rounded_block((0, 0.03, 0.46), (0.42, 0.46, 0.11), power=3.0, n=24, rings=10))
    # backrest: tilted back 12 degrees about its foot
    V, F = rounded_block((0, 0, 0), (0.42, 0.11, 0.64), power=3.4, n=26, rings=14)
    a = np.radians(12)
    R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
    back = V @ R.T + [0, -0.20, 0.86]
    fabric.append((back, F))
    Vc, Fc = rounded_block((0, 0, 0), (0.40, 0.03, 0.17), power=3.0, n=20, rings=8)
    cover.append((Vc @ R.T + [0, -0.20, 0.86] + R @ [0, 0.06, 0.205], Fc))
    frame.append(G.box((0, -0.25, 0.47), (0.36, 0.03, 0.06)))
    return {"fabric": G.join(fabric), "cover": G.join(cover), "frame": G.join(frame)}


@lru_cache(maxsize=None)
def row_frame():
    """Armrests and legs for one 3-seat block centred at x = 0 (seats at -0.45, 0, 0.45)."""
    parts = []
    for x in (-0.675, -0.225, 0.225, 0.675):
        parts.append(G.box((x, -0.02, 0.64), (0.05, 0.42, 0.04)))
        parts.append(G.beam((x, -0.18, 0.52), (x, -0.16, 0.64), 0.04, 0.03))
    for x in (-0.45, 0.45):
        parts.append(G.beam((x, 0.12, 0.0), (x, 0.08, 0.42), 0.035, 0.035))
        parts.append(G.beam((x, -0.2, 0.0), (x, -0.16, 0.42), 0.035, 0.035))
    parts.append(G.box((0, 0.1, 0.40), (1.3, 0.04, 0.04)))
    parts.append(G.box((0, -0.18, 0.40), (1.3, 0.04, 0.04)))
    return G.join(parts)


# ── bins ─────────────────────────────────────────────────────────────────────────────────
BIN_PROFILE = [(-1.66, 1.64), (-1.30, 1.60), (-0.86, 1.58)]    # shelf, from the wall to the lip
BIN_TOP = [(-0.98, 2.10), (-1.35, 2.13), (-1.62, 2.06)]        # roof, lip to wall
HINGE = (-0.98, 2.10)


def _door_curve(open_deg=0.0, n=9):
    """The door's section (left side), from the lip up to the hinge, rotated open about the hinge."""
    t = np.linspace(0, 1, n)
    x = -0.86 + 0.10 * np.sin(t * np.pi) * 0.6 - 0.12 * t
    z = 1.58 + 0.52 * t
    pts = np.c_[x, z]
    a = np.radians(open_deg)
    c, s = np.cos(a), np.sin(a)
    d = pts - HINGE
    return np.c_[HINGE[0] + d[:, 0] * c - d[:, 1] * s, HINGE[1] + d[:, 0] * s + d[:, 1] * c]


@lru_cache(maxsize=None)
def bin_shell():
    """Both sides' bin bodies (shelf, roof, back), open toward the aisle, plus row dividers."""
    parts = []
    y0, y1 = row_y(ROWS) - PITCH / 2, row_y(1) + PITCH / 2
    prof = BIN_PROFILE + [(-0.86, 1.63), (-0.92, 1.63), (-1.26, 1.65), (-1.6, 1.69), (-1.6, 2.02), (-1.32, 2.08)] + BIN_TOP[::-1][:0]
    shelf = [(-1.70, 1.62), (-1.30, 1.58), (-0.86, 1.56), (-0.86, 1.63), (-1.30, 1.65), (-1.66, 1.69)]
    roof = [(-1.66, 2.02), (-1.35, 2.16), (-0.98, 2.13), (-0.98, 2.08), (-1.35, 2.10), (-1.62, 1.97)]
    backw = [(-1.72, 1.6), (-1.66, 1.6), (-1.66, 2.05), (-1.72, 2.05)]
    for side in (-1, 1):
        for poly in (shelf, roof, backw):
            P = np.array(poly)
            rings = [np.c_[side * P[:, 0], np.full(len(P), y), P[:, 1]] for y in (y0, y1)]
            parts.append(G.loft(rings, caps=True, hard_caps=True))
        for r in range(ROWS + 1):
            y = row_y(1) + PITCH / 2 - r * PITCH
            P = np.array([(-1.66, 1.6), (-0.88, 1.6), (-0.98, 2.1), (-1.62, 2.03)])
            rings = [np.c_[side * P[:, 0], np.full(4, y + d), P[:, 1]] for d in (-0.012, 0.012)]
            parts.append(G.loft(rings, caps=True, hard_caps=True))
    return G.join(parts)


@lru_cache(maxsize=None)
def bin_open():
    """Mock-up bins: a back panel up the wall; the shelves are drawn per row."""
    parts = []
    y0, y1 = row_y(ROWS) - PITCH / 2, row_y(1) + PITCH / 2
    for side in (-1, 1):
        parts.append(G.box((side * 1.69, (y0 + y1) / 2, 1.78), (0.04, y1 - y0, 0.36)))
        # no per-row dividers: seen from above they read as pale scratches (review c3 #5)
    return G.join(parts)


@lru_cache(maxsize=None)
def bin_rail():
    """Mock-up views: no bins, only a slim rail on posts along each side carrying the stow lights."""
    parts = []
    y0, y1 = row_y(ROWS) - PITCH / 2, row_y(1) + PITCH / 2
    for side in (-1, 1):
        parts.append(G.box((side * 0.89, (y0 + y1) / 2, 1.585), (0.05, y1 - y0, 0.05)))
    return G.join(parts)


@lru_cache(maxsize=None)
def bin_shelf():
    """Only the bins' floors (mock-up views): thin glassy shelves with a lip."""
    parts = []
    y0, y1 = row_y(ROWS) - PITCH / 2, row_y(1) + PITCH / 2
    shelf = [(-1.70, 1.60), (-0.86, 1.56), (-0.86, 1.60), (-1.70, 1.64)]
    for side in (-1, 1):
        P_ = np.array(shelf)
        rings = [np.c_[side * P_[:, 0], np.full(len(P_), y), P_[:, 1]] for y in (y0, y1)]
        parts.append(G.loft(rings, caps=True, hard_caps=True))
    return G.join(parts)


@lru_cache(maxsize=None)
def bulkheads(lid: bool, cut: float):
    """Front and back walls inside the tube: a galley wall with a door at the back, a plain
    wall with a curtain gap at the front. Returns (walls, details)."""
    walls, dark = [], []
    top = 2.9 if lid else cut
    for y, sgn in ((Y_BACK + 0.04, 1), (Y_FRONT - 0.04, -1)):
        zs = np.linspace(0.0, top, 24)
        for xa, xb in (((-9, -0.45), (0.45, 9)) if sgn < 0 else ((-9, 9),)):
            L, R = [], []
            for z in zs:
                hw = np.sqrt(max(RI**2 - (z - ZC) ** 2, 0.0))
                L.append((max(-hw, xa), y, z))
                R.append((min(hw, xb), y, z))
            rings = [np.array(L), np.array(R)]
            walls.append(G.loft(rings, caps=False))
            walls.append(G.loft(rings[::-1], caps=False))
        if sgn < 0:  # the header over the doorway
            walls.append(G.box((0.0, y, (1.98 + top) / 2), (0.9, 0.04, top - 1.98)))
            for x in (-0.47, 0.47):
                dark.append(G.box((x, y, 0.99), (0.05, 0.08, 1.98)))
            dark.append(G.box((0.0, y, 1.99), (0.99, 0.08, 0.05)))
        else:  # the galley door at the back
            dark.append(G.box((0.0, y + sgn * 0.02, 0.98), (0.62, 0.02, 1.96)))
            dark.append(G.box((0.22, y + sgn * 0.035, 0.98), (0.04, 0.02, 0.14)))
    return G.join(walls), G.join(dark)


def bin_door(side, row, open_deg):
    c = _door_curve(open_deg)
    y = row_y(row)
    rings = []
    for d in (-PITCH / 2 + 0.015, PITCH / 2 - 0.015):
        rings.append(np.c_[side * c[:, 0], np.full(len(c), y + d), c[:, 1]])
    # thickness: offset inwards
    inner = [r + np.array([side * -0.02, 0, 0]) for r in rings]
    V = np.vstack(rings + inner)
    n = len(c)
    F = []
    for a0, b0 in ((0, n), (2 * n, 3 * n)):
        for i in range(n - 1):
            F += [[a0 + i, b0 + i, b0 + i + 1], [a0 + i, b0 + i + 1, a0 + i + 1]]
    F = np.array(F, np.int64)
    return G.outward(V, F) if side > 0 else (V, F[:, ::-1])


# ── lettering on the bins (row numbers) ──────────────────────────────────────────────────
@lru_cache(maxsize=None)
def number_tex(text: str) -> np.ndarray:
    f = ImageFont.truetype(str(__import__("pathlib").Path.home() / ".local/share/fonts/bahnschrift.ttf"), 120)
    f.set_variation_by_name("Bold")
    W, H = 200, 140
    im = Image.new("RGB", (W, H), (36, 38, 43))
    d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 + 4), text, font=f, fill=(255, 210, 63), anchor="mm")
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


def row_number(side, row):
    """The row number on the bin lip, facing the aisle."""
    y = row_y(row) + 0.22
    x = side * 0.84
    w, h = 0.16, 0.11
    z = 1.505
    if side > 0:
        corners = [(x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2), (x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2)]
    else:
        corners = [(x, y - w / 2, z + h / 2), (x, y + w / 2, z + h / 2), (x, y + w / 2, z - h / 2), (x, y - w / 2, z - h / 2)]
    return G.quads([G.quad_parts(corners)], number_tex(str(row)), roughness=0.4)


# ── floor ────────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def carpet_tex():
    h, w = 512, 128
    base = G.rgb(X["carpet"])
    n = G.fbm(h, w, 8, 3, 3)[..., None]
    col = base * (0.85 + 0.3 * n)
    yy, xx = np.mgrid[0:h, 0:w]
    dots = ((xx % 16 < 2) & (yy % 16 < 2))[..., None]
    col = np.where(dots, col * 1.25, col)
    return G.rgba8(col)


# ── the whole mock-up ────────────────────────────────────────────────────────────────────
@dataclass
class Look:
    lid: bool = False
    lid_lift: float = 0.0                              # metres the crown has risen (B01.2)
    crown_apart: bool = False                          # lid on, but the crown + full bins drawn by crown_group()
    open_bins: dict = field(default_factory=dict)      # {(side, row): degrees}
    stow: dict = field(default_factory=dict)           # {(side, row): 0..1 glow}
    path: dict = field(default_factory=dict)           # {row: "wait" | "go"}: aisle floor lights
    seat_glow: dict = field(default_factory=dict)      # {(row, seat): colour}
    bins: str = "full"                                 # "full" (crown on) | "open" (mock-ups: open bin shelves)
    cut: float = CUT_Z                                 # shell cut height when the lid is off
    bags: tuple = ()                                   # ((side, row, slot 0..1), …) bags lying in the bins


def crown_group(cx: float, open_bins: dict | None = None) -> m.Group:
    """The removable roof of a lid-on cabin with its full bins, doors and row numbers (B01.2 lifts it)."""
    T = np.array([cx, 0.0, 0.0])
    g = m.Group()
    cv, _ = crown()
    g.add(G.solid((cv["skin"][0] + T, cv["skin"][1]), "#F3F1EC", roughness=0.35, reflectance=0.5))
    g.add(G.solid((cv["wall"][0] + T, cv["wall"][1]), X["wall"], roughness=0.6))
    g.add(G.solid((cv["trim"][0] + T, cv["trim"][1]), "#D9D6CF", roughness=0.5))
    g.add(G.solid((G.box((cx, -0.2, 2.86), (0.22, 10.6, 0.02))), "#FFE9C8", lit=False))
    V, F = bin_shell()
    g.add(G.solid((V + T, F), X["bin"], roughness=0.45))
    doors = []
    for side in (-1, 1):
        for r in range(1, ROWS + 1):
            V, F = bin_door(side, r, (open_bins or {}).get((side, r), 0.0))
            doors.append(((V + T, F), "#F1EFEA"))
    g.add(G.coloured(doors, roughness=0.35, reflectance=0.5))
    for side in (-1, 1):
        for r in range(1, ROWS + 1):
            g.add(row_number(side, r).shift(T))
    return g


def build(cx: float = 0.0, cy: float = 0.0, look: Look | None = None) -> m.Group:
    lk = look or Look()
    T = np.array([cx, cy, 0.0])
    g = m.Group()
    apart = lk.lid and lk.crown_apart
    if apart:  # the base under a separate crown: open bins stay when the crown (with its full bins) leaves
        lk = Look(**{**lk.__dict__, "lid": False, "bins": "open", "cut": CUT_Z})
    sp = shell_parts(False, CUT_Z if lk.lid else lk.cut)
    V, F = sp["skin"]
    g.add(G.solid((V + T, F), "#F3F1EC", roughness=0.35, reflectance=0.5))
    V, F = sp["wall"]
    g.add(G.solid((V + T, F), X["wall"], roughness=0.6))
    V, F = sp["trim"]
    g.add(G.solid((V + T, F), "#D9D6CF", roughness=0.5))
    # a blue belly stripe on the skin (the livery), under the windows
    stripe = []
    for side in (-1, 1):
        ys = np.linspace(Y_BACK, Y_FRONT, 40)
        for p0, p1, col in ((_phi(0.52, RO), _phi(0.62, RO), "#1E4E9C"), (_phi(0.66, RO), _phi(0.69, RO), "#E2A23B")):
            a = np.array([_pt(side, y, p0, RO + 0.004) for y in ys])
            b = np.array([_pt(side, y, p1, RO + 0.004) for y in ys])
            keep = [(G.loft([a, b], caps=False), col)]
            stripe += keep
    g.add(G.coloured([((V + T, F), c) for (V, F), c in stripe], roughness=0.35, reflectance=0.5))
    seams = []
    top = np.pi if lk.lid else _phi(lk.cut, RO)
    for y in (np.arange(Y_BACK + 0.9, Y_FRONT - 0.5, 1.6) if not lk.lid else []):
        ph = np.linspace(0.05, top - 0.02, 40)
        for side in (-1, 1):
            a_ = np.array([_pt(side, y - 0.006, p_, RO + 0.003) for p_ in ph])
            b_ = np.array([_pt(side, y + 0.006, p_, RO + 0.003) for p_ in ph])
            seams.append(G.loft([a_, b_], caps=False) if side > 0 else G.loft([b_, a_], caps=False))
    for side in (-1, 1):  # a lap joint along the side above the windows
        ys = np.linspace(Y_BACK, Y_FRONT, 30)
        pz = min(_phi(1.74, RO), top - 0.01)
        a_ = np.array([_pt(side, y, pz, RO + 0.003) for y in ys])
        b_ = np.array([_pt(side, y, pz + 0.006, RO + 0.003) for y in ys])
        seams.append(G.loft([a_, b_], caps=False) if side < 0 else G.loft([b_, a_], caps=False))
    if seams and not lk.lid:
        g.add(G.solid((G.join(seams)[0] + T, G.join(seams)[1]), "#C9C6BF", roughness=0.4))
    # floor + carpet
    fl = G.box((0, (Y_FRONT + Y_BACK) / 2, -0.03), (2 * 1.62, Y_FRONT - Y_BACK, 0.06))
    g.add(G.solid((fl[0] + T, fl[1]), "#2E3442", roughness=0.9))
    q = G.quad_parts([(-1.6 + cx, Y_FRONT + cy, 0.002), (1.6 + cx, Y_FRONT + cy, 0.002), (1.6 + cx, Y_BACK + cy, 0.002),
                      (-1.6 + cx, Y_BACK + cy, 0.002)], uv=((0, 0), (3, 0), (3, 12), (0, 12)))
    g.add(G.quads([q], carpet_tex(), roughness=0.95, reflectance=0.2))
    Vw, Fw = bulkheads(False, CUT_Z if lk.lid else lk.cut)[0]
    g.add(G.solid((Vw + T, Fw), "#E4DED3", roughness=0.6))
    Vd, Fd = bulkheads(False, CUT_Z if lk.lid else lk.cut)[1]
    g.add(G.solid((Vd + T, Fd), "#9C8F7C", roughness=0.5))
    if lk.lid:  # the crown (ceiling + roof skin) with a warm light strip, liftable
        cv, cf = crown()
        up = np.array([0, 0, lk.lid_lift])
        g.add(G.solid((cv["skin"][0] + T + up, cv["skin"][1]), "#F3F1EC", roughness=0.35, reflectance=0.5))
        g.add(G.solid((cv["wall"][0] + T + up, cv["wall"][1]), X["wall"], roughness=0.6))
        g.add(G.solid((cv["trim"][0] + T + up, cv["trim"][1]), "#D9D6CF", roughness=0.5))
        g.add(G.solid((G.box((cx, cy - 0.2, 2.86 + lk.lid_lift), (0.22, 10.6, 0.02))), "#FFE9C8", lit=False))
    # aisle path lights (one strip per row each side)
    lights = []
    for r in range(1, ROWS + 1):
        state = lk.path.get(r)
        col = {"wait": LOOK.q("wait"), "go": "#E8F2FF"}.get(state, "#3E4350")
        for sx in (-1, 1):
            lights.append((G.box((sx * (AISLE + 0.02), row_y(r), 0.012), (0.03, 0.5, 0.02)), col))
    g.add(G.coloured([((V + T, F), c) for (V, F), c in lights], lit=False))
    # seats
    sm = seat_model()
    fab, cov, frm = [], [], []
    for r in range(1, ROWS + 1):
        for s, x in SEAT_X.items():
            off = np.array([x, row_y(r), 0.0]) + T
            glow = lk.seat_glow.get((r, s))
            j = ((r * 37 + ord(s) * 11) % 7 - 3) * 0.012
            base = G.hexa(np.clip(G.rgb(X["seat"]) * (1 + j), 0, 1))
            fab.append(((sm["fabric"][0] + off, sm["fabric"][1]), G.mix(base, glow, 0.75) if glow else base))
            cov.append(((sm["cover"][0] + off, sm["cover"][1]), glow or X["cover"]))
        for bx in (-0.95, 0.95):
            V, F = row_frame()
            frm.append(((V + [bx, row_y(r), 0] + T, F), X["seat_dark"]))
    g.add(G.coloured(fab, roughness=0.85, reflectance=0.3))
    lit_cov = [c for c in cov if c[1] != X["cover"]]
    g.add(G.coloured([c for c in cov if c[1] == X["cover"]], roughness=0.8))
    if lit_cov:
        g.add(G.coloured(lit_cov, lit=False))
    g.add(G.coloured(frm, roughness=0.4, metallic=0.5))
    # bins
    if lk.bins == "full":
        V, F = bin_shell()
        g.add(G.solid((V + T, F), X["bin"], roughness=0.45))
    else:  # open bins: a shelf per row each side, a back panel, a lip; stowing rows glow gold
        V, F = bin_open()
        g.add(G.solid((V + T, F), X["bin"], roughness=0.45))
    doors, stows, glow = [], [], []
    for side in (-1, 1):
        for r in range(1, ROWS + 1):
            k = lk.stow.get((side, r), 0.0)
            if lk.bins == "full":
                V, F = bin_door(side, r, lk.open_bins.get((side, r), 0.0))
                doors.append(((V + T, F), "#F1EFEA"))
                col = G.mix("#6C6A64", LOOK.q("stow"), k) if k else "#6C6A64"
                stows.append((G.box((side * 0.865 + cx, row_y(r) - 0.06 + cy, 1.575), (0.02, 0.5, 0.025)), col))
            else:
                shelf = G.box((side * 1.43 + cx, row_y(r) + cy, 1.60), (0.56, PITCH - 0.03, 0.04))
                (glow if k else stows).append((shelf, LOOK.q("stow") if k else X["bin"]))
                lip = G.box((side * 1.14 + cx, row_y(r) + cy, 1.635), (0.03, PITCH - 0.03, 0.07))
                (glow if k else stows).append((lip, "#FFE7A0" if k else "#B9BCC0"))
    if doors:
        g.add(G.coloured(doors, roughness=0.35, reflectance=0.5))
    if stows:
        g.add(G.coloured(stows, lit=lk.bins != "full", roughness=0.45))
    if glow:
        g.add(G.coloured(glow, lit=False))
    if lk.bags:
        import people as P
        bags = []
        for side, r, slot in lk.bags:
            yb = row_y(r) + 0.26 - slot * 0.52
            bags.append((np.array([side * 1.68 + cx, yb + cy, 1.62 + 0.19]), side,
                         X["bags"][(r * 7 + int(slot * 3) + (side > 0) * 3) % len(X["bags"])]))
        g.add(P.stowed(bags))
    if lk.bins == "full":
        for side in (-1, 1):
            for r in range(1, ROWS + 1):
                g.add(row_number(side, r).shift(T))
    return g
