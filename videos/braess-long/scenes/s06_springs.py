"""S06 · Not even about cars (B06.1-B06.8): a weight on two springs in the workshop; drawn out on
paper; the guess on the real rig; snip, it rises; why (two paths, each spring carries half); the
same shape as our town; and it keeps turning up (circuits, power grids, water channels).
Starts on S05's last frame (the Braess face card and the paper on the sheet). Calm camera
(memory calm-camera): one slow move per idea, plain dissolves between paper and 3D.
"""

import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np
from manimgx.rendering import feed as _FEED

import common as K
import layer as LY
import paper as PP
import prints
import shapes as G
import workshop as WS
from common import AMB, ease, lerp
from layer import HERO, Item, Keys, fade, stamp
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]
STEEL, BLUE_S, RED_S, GREEN_S, BRASS = "#4E555E", "#3E7BD8", "#E0473A", "#2E9C6A", "#C99A3A"
CHALK = "#F4F1EA"

WS_OFF = np.array([0.0, 300.0, 0.0])  # the workshop stands far from the city (as in S01)
ZC = WS.HOOK - (WS.REST + WS.STRETCH) - WS.SHORT / 2  # the short string's middle
CZ = WS.weight_bottom(0.0)  # the chalk line: level with the weight's bottom before the cut


def pose(e, t, f):
    return (np.asarray(e, float) + WS_OFF, np.asarray(t, float) + WS_OFF, float(f))


def mix(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + (b[2] - a[2]) * k)


# ── 3D props ─────────────────────────────────────────────────────────────────────────────────
def scissors(x, open_deg):
    """Workshop scissors (S01's), pivot at (x, -0.05, ZC), blades toward -x in a horizontal plane."""
    piv = np.array([x, -0.05, ZC])
    parts = []
    for sg in (-1, 1):
        a = np.pi + sg * np.radians(open_deg / 2)
        d = np.array([np.cos(a), np.sin(a), 0.0])
        tip = piv + d * 0.42
        parts.append((G.beam(piv + np.array([0, 0, 0.006 * sg]), tip + np.array([0, 0, 0.006 * sg]), 0.05, 0.012), "#D7DCE2"))
        h = piv - d * 0.12
        ring = [h + 0.08 * np.array([np.cos(q), np.sin(q), 0]) - d * 0.08 for q in np.linspace(0, 2 * np.pi, 15)]
        parts.append((G.tube(np.array(ring), 0.022, 6), "#E3672F"))
        parts.append((G.beam(piv, h, 0.04, 0.02), "#E3672F"))
    parts.append((G.cyl(piv, 0.025, 0.04, n=10), "#8A9096"))
    return G.coloured(parts, roughness=0.3, metallic=0.6).shift(WS_OFF)


def _stroke(pts, f=1.0, r=0.022):
    p = cut(np.asarray(pts, float), f)
    return G.tube(p, r, 6) if p is not None else None


def chalk_line(f):
    """The chalk line on the slate board, drawn left to right."""
    x0, L = -0.72, 1.44
    return G.solid(G.box((x0 + L * f / 2, 0.585, CZ), (max(L * f, 0.01), 0.01, 0.035)), CHALK, lit=False).shift(WS_OFF)


OPT_X = {"drop": 1.15, "stay": 1.75, "rise": 2.35}
WALL_Y = 1.04


def chalk_glyph(kind, f, strike, bold):
    """A chalk option on the wainscot beside the board: an arrow down, a level dash, an arrow up."""
    x, z, y = OPT_X[kind], CZ, WALL_Y
    r = 0.03 if bold else 0.02
    if kind == "drop":
        strokes = [[(x, y, z + 0.32), (x, y, z - 0.30)], [(x - 0.13, y, z - 0.15), (x, y, z - 0.30), (x + 0.13, y, z - 0.15)]]
    elif kind == "rise":
        strokes = [[(x, y, z - 0.30), (x, y, z + 0.32)], [(x - 0.13, y, z + 0.17), (x, y, z + 0.32), (x + 0.13, y, z + 0.17)]]
    else:
        strokes = [[(x - 0.22, y, z), (x + 0.22, y, z)]]
    parts = []
    n = len(strokes)
    for i, s in enumerate(strokes):
        fi = min(1.0, max(0.0, f * n - i))
        if fi > 0:
            p = _stroke(s, fi, r)
            if p is not None:
                parts.append(p)
    if strike > 0:
        p = _stroke([(x - 0.26, y - 0.01, z + 0.26), (x + 0.26, y - 0.01, z - 0.26)], strike, 0.022)
        if p is not None:
            parts.append(p)
    if not parts:
        parts = [G.box((x, y, z), (0.001, 0.001, 0.001))]
    return G.solid(parts, CHALK, lit=False).shift(WS_OFF)


def step_k(tau):
    """The weight's lift after the cut: an underdamped step (no dip, a small overshoot, settles)."""
    if tau <= 0:
        return 0.0
    w, z = 2 * np.pi * 1.2, 0.45
    a, wd = z * w, w * np.sqrt(1 - z * z)
    return float(1 - np.exp(-a * tau) * (np.cos(wd * tau) + a / wd * np.sin(wd * tau)))


# ── the paper drawing ────────────────────────────────────────────────────────────────────────
DS, HY, DX = 1.15, 3.1, 0.45  # diagram units per rig unit, the hook bar's height, the eyes' half spacing
WW, WH = 1.2, 0.9  # the drawn weight


def geo(k):
    """Key points of the drawn rig for k 0 (before) .. 1 (after), with the rig's own lengths."""
    sl = (WS.REST + WS.STRETCH * (1 - 0.5 * k)) * DS
    short, safe = WS.SHORT * DS, WS.SAFE * DS
    wt_b = HY - 2 * (WS.REST + WS.STRETCH) * DS - short
    wt_a = HY - (WS.REST + WS.STRETCH / 2) * DS - safe
    wt = wt_b + (wt_a - wt_b) * k
    # as the real rig: spring 1 always hangs from the bar's left point, spring 2 always holds the
    # weight's right eye; before, the whole chain hangs under the left point (the weight sits left)
    x1, x2 = -DX, -DX + 2 * DX * k
    return {"wx": x2 - DX, "s1t": (x1, HY), "s1b": (x1, HY - sl), "s2t": (x2, wt + sl), "s2b": (x2, wt), "wt": wt,
            "safe": safe, "short": short, "wt_b": wt_b, "wt_a": wt_a, "sl": sl}


def cut(p, f):
    """The first f of a polyline, by length (None if nothing)."""
    p = np.asarray(p, float)
    if f <= 0.001:
        return None
    if f >= 0.999:
        return p
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    L = seg[-1] * f
    i = int(np.clip(np.searchsorted(seg, L), 1, len(p) - 1))
    r = (L - seg[i - 1]) / max(seg[i] - seg[i - 1], 1e-9)
    return np.vstack([p[:i], p[i - 1] + (p[i] - p[i - 1]) * r])


def pl(p, color, w, a=1.0, f=1.0):
    q = cut(p, f)
    if q is None or len(q) < 2:
        return None
    q3 = np.c_[q[:, :2], np.zeros(len(q))]
    v = m.VMobject()
    v.set_points_as_corners(q3)
    return v.set_stroke(color, w, opacity=a).set_fill(opacity=0)


def cord_pts(a, b, L, side):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = np.linalg.norm(b - a)
    t = np.linspace(0, 1, 40)
    p = a[None] + (b - a)[None] * t[:, None]
    if L > d + 1e-3:
        p[:, 0] += side * np.sqrt(L * L - d * d) * 0.42 * np.sin(np.pi * t)
    return p


def spring_pts(top, bot, n=11, hw=0.17):
    (x, y0), (_, y1) = top, bot
    lead = min(0.1, abs(y0 - y1) * 0.12)
    ys = np.linspace(y0 - lead, y1 + lead, 2 * n + 1)
    xs = [x + (0.0 if i in (0, 2 * n) else (hw if i % 2 else -hw)) for i in range(2 * n + 1)]
    return np.vstack([[x, y0], np.c_[xs, ys], [x, y1]])


def arrow(x, y0, y1, color, w, a, f=1.0, head=0.2):
    """A thin force arrow from y0 up toward y1 (drawn to f)."""
    if f <= 0.001:
        return []
    ye = y0 + (y1 - y0) * f
    out = [pl([[x, y0], [x, ye]], color, w, a)]
    d = np.sign(y1 - y0)
    tri = m.Polygon([x, ye + d * 0.02, 0], [x - head * 0.55, ye - d * head, 0], [x + head * 0.55, ye - d * head, 0])
    out.append(tri.set_fill(color, a).set_stroke(width=0))
    return out


def bracket(x, y0, y1, color, a, w=3, side=1.0):
    t = 0.12 * side
    return pl([[x - t, y0], [x, y0], [x, y1], [x - t, y1]], color, w, a)


def diagram(d, ox, oy=0.0):
    """The drawn rig from the state dict d (alphas, draw progress, cut state, colours)."""
    a = d["a"]
    if a < 0.01:
        return []
    k = d["k"]
    g = geo(k)
    cm = d.get("cm", (0.0, 0.0, 0.0))  # recolour to the road code: springs, short string, safety strings
    c_spr = G.mix(STEEL, NAR, cm[0])
    c_short = G.mix(BLUE_S, SC, cm[1])
    c_red, c_green = G.mix(RED_S, EXP, cm[2]), G.mix(GREEN_S, EXP, cm[2])
    sh = np.array([ox, oy])
    S = lambda p: np.asarray(p, float) + sh
    out = []
    # the hook bar and the ceiling hatch
    hb = d.get("hook", 1.0)
    out.append(pl([S((-0.95, HY)), S((0.95, HY))], INK, 6, a, hb))
    for i in range(8):
        x0 = -0.9 + i * 0.25
        out.append(pl([S((x0, HY)), S((x0 + 0.18, HY + 0.2))], INK, 2, a * 0.8, hb))
    # springs
    pulse = d.get("pulse", (0.0, 0.0))
    for name, top, bot, pu in (("s1", g["s1t"], g["s1b"], pulse[0]), ("s2", g["s2t"], g["s2b"], pulse[1])):
        f = d.get(name, 1.0)
        hl = d.get("hl_" + name, 0.0)
        if hl > 0.01:
            out.append(pl(S(spring_pts(top, bot)), G.mix(c_spr, "#FFFFFF", 0.0), 14, a * 0.18 * hl, f))
        out.append(pl(S(spring_pts(top, bot)), c_spr, 4 + 3 * pu, a, f))
    # the short string, or its two cut ends
    if d.get("snipped", 0.0) <= 0:
        out.append(pl([S(g["s1b"]), S(g["s2t"])], c_short, 6, a, d.get("short", 1.0)))
    else:
        dr = d["snipped"]
        e1 = np.array(g["s1b"]); e2 = np.array(g["s2t"])
        out.append(pl([S(e1), S(e1 + [0.05 * dr, -0.13])], c_short, 6, a))
        out.append(pl([S(e2), S(e2 + [-0.05 * dr, 0.13])], c_short, 6, a))
    # the weight
    pw = d.get("weight", 1.0)
    if pw > 0:
        s = pw
        c = S((g["wx"], g["wt"] - WH / 2))
        box = m.RoundedRectangle(width=WW * s, height=WH * s, corner_radius=0.08).move_to([c[0], c[1], 0])
        out.append(box.set_fill(BRASS, a).set_stroke(INK, 3, a))
        for fy in (0.32, 0.68):
            y = g["wt"] - WH * fy
            out.append(pl([S((g["wx"] - WW / 2 * s, y)), S((g["wx"] + WW / 2 * s, y))], "#8E6A26", 3, a))
        for ex in (-DX, DX):
            out.append(m.Circle(radius=0.05).move_to([*S((g["wx"] + ex, g["wt"] + 0.04)), 0]).set_stroke(INK, 2, a).set_fill(opacity=0))
    # the safety strings
    for name, p0, p1, side, col in (("red", (DX, HY), g["s2t"], 1.0, c_red), ("green", g["s1b"], (g["wx"] - DX, g["wt"]), -1.0, c_green)):
        f = d.get(name, 1.0)
        hl = d.get("hl_" + name, 0.0)
        pts = S(cord_pts(p0, p1, g["safe"], side))
        if hl > 0.01:
            out.append(pl(pts, col, 14, a * 0.18 * hl, f))
        out.append(pl(pts, col, 4, a, f))
    # force arrows: one through both springs (before), or two half arrows (after)
    fa = d.get("arrow", 0.0)
    if fa > 0:
        out += arrow(ox + 1.25, oy + g["wt"] - WH / 2, oy + HY - 0.1, JAM, 6, a * d.get("arrow_a", 1.0), fa, 0.22)
    f2 = d.get("arrow2", 0.0)
    if f2 > 0:
        for x in (-1.25, 1.25):
            out += arrow(ox + x, oy + g["wt"] - WH / 2, oy + HY - 0.1, JAM, 3, a, f2, 0.16)
    # brackets: each spring's length beside it
    br = d.get("brk", 0.0)
    if br > 0:
        for top, bot, x in ((g["s1t"], g["s1b"], g["s1t"][0] - 0.42), (g["s2t"], g["s2b"], g["s2t"][0] - 0.42)):
            out.append(bracket(ox + x, oy + top[1] - 0.02, oy + bot[1] + 0.02, INK, a * br, 3, side=-1.0))
    gh = d.get("ghost", 0.0)  # the old spring length, muted, beside the new one (left path)
    if gh > 0:
        g0 = geo(0.0)
        x = ox + g["s1t"][0] - 0.75
        out.append(bracket(x, oy + HY - 0.02, oy + HY - g0["sl"] + 0.02, MUTED, a * gh, 3, side=-1.0))
        out.append(bracket(x + 0.3, oy + HY - 0.02, oy + HY - g["sl"] + 0.02, INK, a * gh, 4, side=-1.0))
    gd = d.get("guides", 0.0)  # the old and new weight bottoms, and the gap between them
    if gd > 0:
        yb, ya = oy + geo(0.0)["wt"] - WH, oy + geo(1.0)["wt"] - WH
        for y, col in ((yb, MUTED), (ya, INK)):
            ln = m.DashedLine([ox - 2.6, y, 0], [ox - 2.6 + 5.2 * gd, y, 0], dash_length=0.12).set_stroke(col, 3, a)
            out.append(ln)
        if gd > 0.5:
            q = (gd - 0.5) * 2
            out.append(m.Rectangle(width=4.8, height=ya - yb).move_to([ox, (ya + yb) / 2, 0]).set_fill(AMB, 0.22 * q * a).set_stroke(width=0))
            out += arrow(ox + 2.25, yb, ya, INK, 3, a * q, 1.0, 0.13)
            out += arrow(ox + 2.25, ya, yb, INK, 3, a * q, 1.0, 0.13)
    return [o for o in out if o is not None]


# ── the town inset (B06.7) ───────────────────────────────────────────────────────────────────
IN_S, IN_C = 0.42, np.array([3.4, 0.3, 0.0])


def inset_xy(p):
    """A paper point of the map, on the inset: H on top, the top way on the left (a mirror copy)."""
    p = np.asarray(p, float)
    return IN_C + IN_S * np.array([-p[1], -p[0], 0.0])


def inset_world(xy):
    return inset_xy(PP.P(xy))


def inset_map():
    g = m.VGroup()
    for n in ("narrow_top", "express_top", "express_bot", "narrow_bot"):
        g.add(PP.road_line(n))
    g.apply_function(lambda p: inset_xy(p))
    for mob in g:
        mob.set_stroke(width=mob.get_stroke_width() * 0.8)
    for p in (PP.toy.H, PP.toy.W):
        g.add(m.Dot(inset_world(p), radius=0.1, color=INK))
    for p in (PP.toy.A, PP.toy.B):
        g.add(m.Dot(inset_world(p), radius=0.06, color=INK))
    g.add(PP.T("home", INK, 26).next_to(inset_world(PP.toy.H), m.UP, buff=0.15))
    g.add(PP.T("work", INK, 26).next_to(inset_world(PP.toy.W), m.DOWN, buff=0.15))
    return g


def inset_sc(color, dashed=False):
    v = PP.road_line("shortcut", 8, color)
    v.apply_function(lambda p: inset_xy(p))
    if dashed:
        return m.DashedVMobject(v, num_dashes=9).set_stroke(color, 6)
    return v


def route_span(name):
    r = K.RT[name]
    near = lambda q: float(r.s[np.argmin(np.hypot(*(r.P - np.asarray(q)).T))])
    return near(PP.toy.H), near(PP.toy.W)


# ── the B06.8 sketches ───────────────────────────────────────────────────────────────────────
PX = 3.5  # the right panel's centre x


def circuit(f, a):
    """Our own sketch: a battery, two paths (resistor + wire / wire + resistor) and a link wire."""
    out = []
    xl, xr, yt, yb = PX - 1.3, PX + 1.3, 2.0, -1.4
    xm, ym = PX, (yt + yb) / 2
    ft = lambda i, n=6: min(1.0, max(0.0, f * n - i))
    # the battery on the left side, the two paths in the middle
    out.append(pl([[xl - 0.9, ym + 0.2], [xl - 0.9, yt], [PX, yt]], INK, 4, a, ft(0)))
    out.append(pl([[xl - 0.9, ym - 0.2], [xl - 0.9, yb], [PX, yb]], INK, 4, a, ft(0)))
    if ft(0) > 0.99:
        out.append(pl([[xl - 1.2, ym + 0.2], [xl - 0.6, ym + 0.2]], INK, 5, a))
        out.append(pl([[xl - 1.05, ym - 0.2], [xl - 0.75, ym - 0.2]], INK, 8, a))
    # left path: resistor then wire; right path: wire then resistor (as the springs and strings)
    zig = lambda x, y0, y1: np.c_[x + 0.14 * np.array([0, -1, 1, -1, 1, -1, 1, 0]), np.linspace(y0, y1, 8)]
    out.append(pl([[PX, yt], [xm - 0.8, yt], [xm - 0.8, yt - 0.25]], INK, 4, a, ft(1)))
    out.append(pl(zig(xm - 0.8, yt - 0.25, ym + 0.15), NAR, 5, a, ft(2)))
    out.append(pl([[xm - 0.8, ym + 0.15], [xm - 0.8, yb], [PX, yb]], EXP, 4, a, ft(3)))
    out.append(pl([[PX, yt], [xm + 0.8, yt], [xm + 0.8, ym - 0.15]], EXP, 4, a, ft(2)))
    out.append(pl(zig(xm + 0.8, ym - 0.15, yb + 0.25), NAR, 5, a, ft(3)))
    out.append(pl([[xm + 0.8, yb + 0.25], [xm + 0.8, yb]], INK, 4, a, ft(4)))
    out.append(pl([[xm - 0.8, ym + 0.15], [xm + 0.8, ym - 0.15]], SC, 6, a, ft(5)))
    for p in ((PX, yt), (PX, yb)):
        if ft(4) > 0.5:
            out.append(m.Dot([p[0], p[1], 0], radius=0.06, color=INK).set_opacity(a))
    return out


def sag(p, q, depth, n=24):
    t = np.linspace(0, 1, n)
    p, q = np.asarray(p, float), np.asarray(q, float)
    pts = p[None] + (q - p)[None] * t[:, None]
    pts[:, 1] -= depth * 4 * t * (1 - t)
    return pts


GY = -1.6  # the grid sketch's ground line
PYL = (PX - 0.9, PX + 0.9)


def pylon(x, a, f=1.0):
    """A lattice pylon: two legs, two cross-arms, bracing."""
    y0, h = GY, 2.5
    out = [pl([[x - 0.38, y0], [x - 0.1, y0 + h], [x + 0.1, y0 + h], [x + 0.38, y0]], INK, 3, a, f)]
    if f > 0.99:
        for yy, w in ((y0 + h - 0.35, 0.6), (y0 + h - 0.95, 0.45)):
            out.append(pl([[x - w, yy], [x + w, yy]], INK, 3, a))
            out.append(pl([[x - w, yy], [x - w + 0.08, yy - 0.12]], INK, 2, a))
            out.append(pl([[x + w, yy], [x + w - 0.08, yy - 0.12]], INK, 2, a))
        for k in range(3):
            ya, yb = y0 + k * 0.5, y0 + (k + 1) * 0.5
            wa, wb = 0.38 - 0.28 * k * 0.5 / h * 2.5 / 2.5 * 1.0, 0.38 - 0.28 * (k + 1) * 0.5 / h
            out.append(pl([[x - wa, ya], [x + wb, yb]], INK, 2, a * 0.8))
            out.append(pl([[x + wa, ya], [x - wb, yb]], INK, 2, a * 0.8))
    return out


def station(cx, a, f=1.0):
    """A small power station: a hall, a roof and a chimney."""
    y0 = GY
    out = [pl([[cx - 0.55, y0], [cx - 0.55, y0 + 0.7], [cx + 0.55, y0 + 0.7], [cx + 0.55, y0]], INK, 4, a, f)]
    if f > 0.99:
        out.append(pl([[cx - 0.55, y0 + 0.7], [cx - 0.2, y0 + 0.95], [cx + 0.15, y0 + 0.7]], INK, 3, a))
        out.append(pl([[cx + 0.25, y0 + 0.7], [cx + 0.25, y0 + 1.35], [cx + 0.42, y0 + 1.35], [cx + 0.42, y0 + 0.7]], INK, 3, a))
        sx = np.linspace(-0.22, 0.22, 24)
        out.append(pl(np.c_[cx - 0.18 + sx, y0 + 0.33 + 0.1 * np.sin(sx / 0.22 * np.pi)], EXP, 4, a))
    return out


def dial(cx, cy, ph, col, a):
    """A little scope over a station: its swing as a wave."""
    out = [m.RoundedRectangle(width=1.5, height=0.8, corner_radius=0.1).move_to([cx, cy, 0])
           .set_fill("#FBF8F0", a).set_stroke(INK, 2, a)]
    sx = np.linspace(-0.62, 0.62, 48)
    out.append(pl(np.c_[cx + sx, cy + 0.24 * np.sin(sx * 7.5 - ph)], col, 4, a))
    return out


def grid(t, f, a, link, drift, t0):
    """Our own sketch of a power grid: two stations joined by a line on two pylons; each station's
    swing on a little scope, in step; the added line knocks them out of step."""
    out = []
    xs = (PX - 2.5, PX + 2.5)
    out.append(pl([[PX - 3.3, GY], [PX + 3.3, GY]], MUTED, 2, a, f))
    for x in xs:
        out += station(x, a, min(1.0, f * 2))
    for x in PYL:
        out += pylon(x, a, min(1.0, max(0.0, f * 2 - 0.5)))
    top = GY + 2.15  # the upper cross-arm
    if f > 0.6:
        k = min(1.0, (f - 0.6) / 0.4)
        line = np.vstack([sag([xs[0] + 0.25, GY + 1.35], [PYL[0] - 0.6, top], 0.1),
                          sag([PYL[0] - 0.6, top], [PYL[1] - 0.6, top], 0.28)[1:],
                          sag([PYL[1] - 0.6, top], [PYL[1] + 0.6, top], 0.06)[1:],
                          sag([PYL[1] + 0.6, top], [xs[1] + 0.42, GY + 1.35], 0.1)[1:]])
        out.append(pl(line, EXP, 4, a, k))
    if link > 0:  # the new line on the lower cross-arm
        low = GY + 1.55
        line = np.vstack([sag([xs[0] + 0.55, GY + 0.6], [PYL[0] + 0.45, low], 0.08),
                          sag([PYL[0] + 0.45, low], [PYL[1] - 0.45, low], 0.2)[1:],
                          sag([PYL[1] - 0.45, low], [xs[1] - 0.55, GY + 0.6], 0.08)[1:]])
        out.append(pl(line, SC, 5, a, link))
    if f > 0.6:
        k = min(1.0, (f - 0.6) / 0.4)
        ph = 2 * np.pi * 0.7 * (t - t0)
        out += dial(xs[0], 2.0, ph, INK, a * k)
        out += dial(xs[1], 2.0, ph + drift * np.pi * 0.8, G.mix(INK, JAM, drift), a * k)
    return out


# the chip: the same shape as the town (two ways and a cross channel), narrow parts drawn thin
CS, CA, CB, CE = (PX - 1.9, 0.2), (PX - 0.5, 1.4), (PX + 0.5, -1.0), (PX + 1.9, 0.2)
CIN, COUT = (PX - 2.7, 0.2), (PX + 2.7, 0.2)
C_TOP = [CS, (CS[0], CA[1]), CA, (CE[0], CA[1]), CE]
C_BOT = [CS, (CS[0], CB[1]), CB, (CE[0], CB[1]), CE]
C_SEG = [([CIN, CS], 1.0), ([CS, (CS[0], CA[1]), CA], 0.55), ([CA, (CE[0], CA[1]), CE], 1.0),
         ([CS, (CS[0], CB[1]), CB], 1.0), ([CB, (CE[0], CB[1]), CE], 0.55), ([CA, CB], 0.55), ([CE, COUT], 1.0)]


def fillet(pts, r=0.32, n=10):
    """A polyline with its corners rounded (thick strokes then join without gaps)."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return p
    out = [p[0]]
    for i in range(1, len(p) - 1):
        a_, b_, c_ = p[i - 1], p[i], p[i + 1]
        u, v = (a_ - b_) / np.linalg.norm(a_ - b_), (c_ - b_) / np.linalg.norm(c_ - b_)
        rr = min(r, np.linalg.norm(a_ - b_) / 2, np.linalg.norm(c_ - b_) / 2)
        p0, p1 = b_ + u * rr, b_ + v * rr
        for t in np.linspace(0, 1, n):  # a quadratic curve through the corner
            out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b_ + t * t * p1)
    out.append(p[-1])
    return np.array(out)


def channels(t, f, a, clamp, fast, t0, state):
    """Our own sketch of a little glass chip: water in on the left, two ways and a cross channel,
    out on the right into a growing drop. Closing the cross channel speeds the outflow."""
    out = []
    chip = m.RoundedRectangle(width=6.0, height=3.6, corner_radius=0.25).move_to([PX, 0.2, 0])
    out.append(chip.set_fill("#E3EEF2", 0.8 * a * min(1, f * 3)).set_stroke("#9DB8C6", 3, a * min(1, f * 3)))
    for i, (pts, wid) in enumerate(C_SEG):
        fi = min(1.0, max(0.0, f * len(C_SEG) - i))
        if fi <= 0:
            continue
        fp = fillet(pts)
        out.append(pl(fp, "#6F98AE", 30 * wid + 6, a, fi))
        for end in (fp[0], fp[-1]):  # round caps so the joins between pieces close
            if fi > 0.99:
                out.append(m.Dot([end[0], end[1], 0], radius=0.0105 * (30 * wid + 6) / 2, color="#6F98AE").set_opacity(a))
    for i, (pts, wid) in enumerate(C_SEG):
        fi = min(1.0, max(0.0, f * len(C_SEG) - i))
        if fi <= 0:
            continue
        fp = fillet(pts)
        out.append(pl(fp, "#CFE8F5", 30 * wid, a, fi))
        for end in (fp[0], fp[-1]):
            if fi > 0.99:
                out.append(m.Dot([end[0], end[1], 0], radius=0.0105 * 30 * wid / 2, color="#CFE8F5").set_opacity(a))
    if f < 0.99:
        return out
    routes = [[CIN] + C_TOP + [COUT], [CIN] + C_BOT + [COUT]]
    if clamp < 0.5:
        routes.append([CIN, CS, (CS[0], CA[1]), CA, CB, (CE[0], CB[1]), CE, COUT])
    state["s"] = state.get("s", 0.0) + 0.6 * (1.0 + 0.6 * fast) * state.get("dt", 0.0)
    for ri, r in enumerate(routes):
        pts = fillet(r)
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        n = 9
        for j in range(n):
            s = (state["s"] + j * seg[-1] / n + ri * 0.37) % seg[-1]
            xy = np.array([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])])
            out.append(m.Dot([xy[0], xy[1], 0], radius=0.065, color="#3B3F9E").set_opacity(a))
    if clamp > 0:
        c = (np.array(CA) + np.array(CB)) / 2
        d = np.array(CB) - np.array(CA)
        ang = np.arctan2(d[1], d[0]) + np.pi / 2
        bar = m.RoundedRectangle(width=0.9 * clamp, height=0.2, corner_radius=0.05).rotate(ang).move_to([c[0], c[1], 0])
        out.append(bar.set_fill("#5C6168", a).set_stroke(INK, 2, a))
    state["drop"] = (state.get("drop", 0.0) + state.get("dt", 0.0) * (0.5 + 1.2 * fast)) % 2.4
    r = 0.1 + 0.08 * state["drop"]
    out.append(m.Circle(radius=r).move_to([COUT[0] + r, COUT[1], 0]).set_fill("#3B3F9E", 0.75 * a).set_stroke(width=0))
    return out


class S06Springs(ks.Short3D):
    def construct(self):
        self.load_state("S05Close")
        K.setup_camera(self)
        hdr = WS.env_hdr(K.VD / "build" / "env_workshop.hdr")
        self.add(m.EnvironmentLight(hdr, intensity=0.5),
                 m.SunLight(np.array([4.0, -5.0, 3.0]), color="#FFE3BE", intensity=1.15, shadows=True),
                 m.SunLight(np.array([-3.0, -2.0, 4.0]), color="#9FC0FF", intensity=0.22, shadows=False))
        self.add(WS.room(chalk_z=None).shift(WS_OFF))
        rig = WS.rig(0.0).shift(WS_OFF)
        self.add(rig)
        live = m.Group()
        self.add(live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "pose": None, "segs": {}, "a_paper": None, "rig_a": 0.0, "rig_k": None, "ch": {}}
        paper_a = Keys(1.0)

        # ── paper: S05's last frame, then the drawing ──────────────────────────────────────
        pv = PP.View()
        sheet = PP.sheet(w=52.0, h=17.0, cx=4.0)
        self.pin(sheet)
        pv.watch(sheet)
        pv.set(HERO[0], (HERO[1], HERO[2]))
        items = []

        def I(mob):
            it = Item(mob)
            items.append(it)
            return it

        # S05's end layout (B05.3 at its full push), rebuilt still
        C, gp = np.array([0.0, 0.45, 0.0]), 1.06
        Z = lambda q: C + (np.asarray(q, float) - C) * gp
        fc, fimg = prints.face_card()
        prt, key_word, _ = prints.title_print()
        UL_AT = key_word.get_bottom() + np.array([0.0, -0.07, 0.0])
        WASH_AT = key_word.get_center()
        underline = m.Line(key_word.get_corner(m.DL) + [0, -0.07, 0], key_word.get_corner(m.DR) + [0, -0.07, 0]).set_stroke(INK, 3)
        wash = m.Rectangle(width=key_word.width + 0.2, height=key_word.height + 0.16).set_fill(AMB, 0.45).set_stroke(width=0)
        name_m = PP.T("Dietrich Braess", INK, 44)
        note_m = PP.T("mathematician, born 1938", "#5A544A", 26, bold=False)
        push = 0.98 * gp
        at = Z([2.75, 0.45, 0.0])
        old = [(I(fc), Z([-4.15, 0.75, 0.0]), gp), (I(fimg), Z([-4.15, 0.75, 0.0]), gp),
               (I(name_m), Z([-4.15, -1.95, 0.0]), 0.85 * gp), (I(note_m), Z([-4.15, -2.55, 0.0]), 0.9 * gp),
               (I(prt), at, push), (I(wash), at + WASH_AT * push, push), (I(underline), at + UL_AT * push, push)]
        # the drawing's words
        slack_r = I(PP.T("slack", MUTED, 30, bold=False))
        slack_g = I(PP.T("slack", MUTED, 30, bold=False))
        credit = I(m.VGroup(
            m.VGroup(PP.T("Joel E. Cohen", INK, 34), PP.T("mathematician", MUTED, 24, bold=False)).arrange(m.DOWN, buff=0.08),
            m.VGroup(PP.T("Paul Horowitz", INK, 34), PP.T("physicist", MUTED, 24, bold=False)).arrange(m.DOWN, buff=0.08),
        ).arrange(m.RIGHT, buff=1.0))
        imap = I(inset_map())
        isc = I(inset_sc(SC))
        isc_x = I(inset_sc("#B9B2A5", dashed=True))
        bars = []
        for name in ("A", "B"):
            p = np.array(getattr(PP.toy, name), float)
            q = p + (np.array(PP.toy.B if name == "A" else PP.toy.A, float) - p) * 0.12
            bar = m.VGroup(*[m.Line([-0.18 + 0.12 * i, 0, 0], [-0.06 + 0.12 * i, 0, 0]).set_stroke(JAM if i % 2 == 0 else "#FFFFFF", 7) for i in range(3)])
            bars.append((I(bar), inset_world(q)))
        dots = [I(m.Dot(radius=0.07, color=INK)) for _ in range(8)]
        self.pin(*[it.mob for it in items])
        draw = m.VGroup()
        self.pin(draw)
        paper_static = [sheet]

        # the drawing's state, keyed per beat
        D = {"a": 0.0, "k": 0.0}
        keys = {}

        def K_(name, v0):
            keys[name] = Keys(v0)
            return keys[name]

        for nm in ("hook", "s1", "short", "s2", "weight", "red", "green", "arrow", "arrow2", "brk", "ghost", "guides",
                   "hl_s1", "hl_s2", "hl_red", "hl_green", "snipped", "k", "dia_a", "ox", "cm0", "cm1", "cm2",
                   "pulse", "inset", "circ", "gridf", "link", "drift", "chf", "clamp", "fast", "panel_a"):
            K_(nm, 0.0)

        # ── camera ────────────────────────────────────────────────────────────────────
        segs = []

        def seg(t0, fn):
            segs.append((t0, fn))

        def ease_from(key, t0, dur, goal):
            def f_(t):
                a = st["segs"].setdefault(key, st["pose"])
                return mix(a, goal, ease((t - t0) / dur))
            return f_

        def camera(t):
            fn = None
            for t0, f_ in segs:
                if t >= t0:
                    fn = f_
            p = fn(t) if fn else pose((1.8, -9.4, 3.1), (0.0, 0.0, 2.55), 38)
            st["pose"] = p
            K.place(self, *p)

        # ── per frame ───────────────────────────────────────────────────────────────────
        def paper(t, dt):
            a = float(paper_a(t)[0])
            if st["a_paper"] != round(a, 3):
                st["a_paper"] = round(a, 3)
                fade(paper_static, a)
            # S05's layout: fades with the first dissolve, then parks for good
            oa = a if t < E("b2") else 0.0
            for it, p, k in old:
                if oa > 0.01:
                    it.show(p, k)
                    if st.get("oa") != round(oa, 2):
                        fade([it.mob], oa)
                else:
                    it.show(None)
            st["oa"] = round(oa, 2)
            v = {n: float(f(t)[0]) for n, f in keys.items()}
            da = a * v["dia_a"]
            D.update({n: v[n] for n in ("hook", "s1", "short", "s2", "weight", "red", "green", "arrow", "arrow2", "brk",
                                        "ghost", "guides", "hl_s1", "hl_s2", "hl_red", "hl_green", "snipped")})
            D["k"] = v["k"]
            D["a"] = da
            D["cm"] = (v["cm0"], v["cm1"], v["cm2"])
            pz = v["pulse"]
            D["pulse"] = (pz, pz)
            ox = v["ox"]
            kids = diagram(D, ox) if da > 0.01 else []
            # slack words beside the sags (B06.3, until the cut)
            g = geo(D["k"])
            sl_a = da * max(0.0, min(1.0, (t - E("slack")) / 0.5)) * (1.0 - min(1.0, v["snipped"]))
            if sl_a > 0.01 and t < E("b7"):
                slack_r.show([ox + 1.05, (HY + g["s2t"][1]) / 2, 0.0])
                slack_g.show([ox - 1.85, (g["s1b"][1] + g["wt"]) / 2, 0.0])
                if st.get("sl_a") != round(sl_a, 2):
                    st["sl_a"] = round(sl_a, 2)
                    fade([slack_r.mob, slack_g.mob], sl_a)
            else:
                slack_r.show(None)
                slack_g.show(None)
            # the town inset (B06.7)
            ia = a * v["inset"]
            if ia > 0.01:
                imap.show(imap.home)
                if st.get("ia") != round(ia, 2):
                    st["ia"] = round(ia, 2)
                    fade([imap.mob], ia)
                closed = t >= E("cut7")
                isc.show(None if closed else isc.home)
                isc_x.show(isc_x.home if closed else None)
                if not closed:
                    pw = 8 + 6 * max(0.0, np.sin(np.pi * min(1.0, max(0.0, (t - E("sc7")) / 0.8)) * 2))
                    isc.mob.set_stroke(width=pw, opacity=ia)
                else:
                    isc_x.mob.set_stroke(opacity=ia)
                for (it, p) in bars:
                    kb = stamp(t, E("closed7"), 0.16, 0.3)
                    it.show(p if kb else None, kb if kb else 0)
                # dots: on the shortcut route before the cut, split onto both ways after
                split = t >= E("split7")
                for j, it in enumerate(dots):
                    rn = ("top" if j % 2 else "bot") if split else "cut"
                    s0, s1 = route_span(rn)
                    L = s1 - s0
                    sp = 0.9 if not split else 1.6
                    s = s0 + ((t - E("b7")) * sp * 3.0 + j * L / len(dots)) % L
                    it.show(inset_world(K.RT[rn].xy(s)))
                    it.mob.set_opacity(ia)
            else:
                for it in [imap, isc, isc_x] + [b for b, _ in bars] + dots:
                    it.show(None)
            # B06.8: the credit and the right-hand sketches
            pa = a * v["panel_a"]
            ca = a * max(0.0, min(1.0, (t - E("credit")) / 0.4)) * (1.0 - min(1.0, max(0.0, (t - E("grid_in")) / 0.5)))
            if ca > 0.01:
                credit.show([PX, 3.1, 0.0])
                if st.get("ca") != round(ca, 2):
                    st["ca"] = round(ca, 2)
                    fade([credit.mob], ca)
            else:
                credit.show(None)
            ch = []
            if v["circ"] > 0:
                ca2 = pa * (1.0 - min(1.0, max(0.0, (t - E("grid_in")) / 0.5)))
                if ca2 > 0.01:
                    ch += circuit(v["circ"], ca2)
            if v["gridf"] > 0:
                ga = pa * (1.0 - min(1.0, max(0.0, (t - E("chip_in")) / 0.5)))
                if ga > 0.01:
                    ch += grid(t, v["gridf"], ga, v["link"], v["drift"], E("grid_in"))
            if v["chf"] > 0:
                st["ch"]["dt"] = dt
                ch += channels(t, v["chf"], pa, v["clamp"], v["fast"], E("chip_in"), st["ch"])
            kids += [c for c in ch if c is not None]
            draw.remove(*draw.submobjects)
            if kids:
                draw.add(*kids)

        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            covered = float(paper_a(t)[0]) > 0.999
            if not covered:
                # the rig: a slow sway before the cut, then the lift
                if t >= E("snip"):
                    k = round(step_k(t - E("snip")), 3)
                    if st["rig_k"] != k and t - E("snip") < 4.5:
                        st["rig_k"] = k
                        rig.become(WS.rig(k, cut=True).shift(WS_OFF))
                        st["rig_a"] = 0.0
                else:
                    amp = 2.0 if t < E("q4") else 1.2
                    a_ = np.radians(amp) * np.sin(2 * np.pi * 0.45 * t)
                    rig.rotate(a_ - st["rig_a"], axis=m.UP, about_point=WS_OFF + np.array([0, 0, WS.HOOK]))
                    st["rig_a"] = a_
                kids = []
                # scissors: in on 'If I cut it', close on the snip, then away
                if t >= E("sc_in"):
                    kx = ease((t - E("sc_in")) / 0.9)
                    x = 1.4 - 1.1 * kx
                    opn = 34.0
                    if t >= E("flex") and t < E("snip"):
                        opn += 3.0 * np.sin(np.pi * min(1.0, (t - E("flex")) / 0.5))
                    if t >= E("snip"):
                        opn = 34.0 * (1 - ease((t - E("snip")) / 0.12))
                        x = 0.3 + 1.5 * ease((t - E("snip") - 0.6) / 0.8)
                    if x < 1.85:
                        kids.append(memo(scissors, round(x, 2), round(opn, 0)))
                # chalk: the line, the three options, the answer
                if t >= E("chalk"):
                    kids.append(memo(chalk_line, round(min(1.0, (t - E("chalk")) / 0.6), 2)))
                for kind, key in (("drop", "o_drop"), ("stay", "o_stay"), ("rise", "o_rise")):
                    if t >= E(key):
                        f = round(min(1.0, (t - E(key)) / 0.4), 2)
                        strike = round(min(1.0, max(0.0, (t - E("goesup")) / 0.3)), 2) if kind != "rise" else 0.0
                        bold = kind == "rise" and t >= E("goesup")
                        kids.append(memo(chalk_glyph, kind, f, strike, bold))
                stage.show(kids)
                camera(t)
            else:
                K.place(self, WS_OFF + np.array([0.0, -6.0, 2.0]), WS_OFF + np.array([0.0, -6.0, 100.0]), 27)
            paper(t, step)
            st["last"] = t

        # ── B06.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B06.1")
        paper_a.to(w[0] + 0.3, 1.2, 0.0)
        seg(0.0, lambda t: pose(lerp((1.8, -9.4, 3.1), (1.0, -7.8, 2.75), ease(t / (w[-1] + 1.0))), (0.0, 0.0, 2.55), 38))
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B06.1")

        # ── B06.2: drawn out on paper ───────────────────────────────────────────────────
        w = self._words("B06.2")
        ev["b2"] = w[0]
        paper_a.to(w[0] - 0.1, 1.0, 1.0)
        keys["dia_a"].to(w[0] - 0.1, 0.01, 1.0)
        keys["hook"].to(w[2], 0.6, 1.0)
        keys["s1"].to(w[10], 0.7, 1.0)
        keys["short"].to(w[15], 0.4, 1.0)
        keys["s2"].to(w[21], 0.7, 1.0)
        keys["weight"].to(w[24], 0.25, 1.0)
        keys["arrow"].to(w[32], 0.9, 1.0)
        keys["pulse"].to(w[33], 0.3, 1.0)
        keys["pulse"].to(w[34] + 0.2, 0.5, 0.0)
        keys["brk"].to(w[42], 0.6, 1.0)
        keys["pulse"].to(w[42], 0.3, 1.0)
        keys["pulse"].to(w[44], 0.6, 0.0)
        self.beat("B06.2")

        # ── B06.3: the safety strings ───────────────────────────────────────────────────
        w = self._words("B06.3")
        keys["arrow"].to(w[0], 0.5, 0.0)
        keys["brk"].to(w[0], 0.5, 0.0)
        keys["hl_red"].to(w[4], 0.3, 1.0)
        keys["hl_green"].to(w[4], 0.3, 1.0)
        keys["hl_red"].to(w[6] + 0.1, 0.4, 0.0)
        keys["hl_green"].to(w[6] + 0.1, 0.4, 0.0)
        keys["red"].to(w[8], 1.6, 1.0)
        keys["green"].to(w[21], 1.6, 1.0)
        ev["slack"] = w[37]
        keys["arrow"].to(w[39], 0.6, 1.0)
        self.beat("B06.3")

        # ── B06.4: the guess, on the real rig ──────────────────────────────────────────
        w = self._words("B06.4")
        paper_a.to(w[0] - 0.2, 1.0, 0.0)
        seg(w[0] - 0.2, lambda t: pose(lerp((1.2, -8.2, 2.8), (1.0, -7.6, 2.7), ease((t - w[0]) / 4.0)), (0.0, 0.0, 2.55), 38))
        seg(w[4], ease_from("string", w[4], 2.5, pose((0.55, -3.3, ZC + 0.35), (0.0, 0.0, ZC), 34)))
        seg(w[22], ease_from("chalk", w[22], 2.8, pose((1.5, -7.2, 1.9), (0.9, 0.0, 1.35), 38)))
        ev.update(q4=w[0], sc_in=w[18], chalk=w[24], o_drop=w[50], o_stay=w[51], o_rise=w[54], flex=w[41])
        self.beat("B06.4")

        # ── B06.5: it rises ────────────────────────────────────────────────────────────
        w = self._words("B06.5")
        ev.update(snip=w[0] + 0.05, goesup=w[13])
        self.beat("B06.5")

        # ── B06.6: why, on the drawing ─────────────────────────────────────────────────
        w = self._words("B06.6")
        paper_a.to(w[2] - 0.1, 0.9, 1.0)
        keys["arrow"].to(w[2], 0.3, 0.0)
        keys["snipped"].to(w[4], 0.3, 1.0)
        keys["k"].to(w[5] + 0.1, 1.3, 1.0)
        keys["hl_s1"].to(w[11], 0.4, 1.0)
        keys["hl_green"].to(w[11], 0.4, 1.0)
        keys["hl_s2"].to(w[13], 0.4, 1.0)
        keys["hl_red"].to(w[13], 0.4, 1.0)
        for n in ("hl_s1", "hl_green", "hl_s2", "hl_red"):
            keys[n].to(w[24], 0.5, 0.0)
        keys["arrow2"].to(w[28], 0.8, 1.0)
        keys["ghost"].to(w[33], 0.6, 1.0)
        keys["arrow2"].to(w[38], 0.4, 0.35)
        keys["ghost"].to(w[49], 0.4, 1.0)
        keys["guides"].to(w[54], 1.0, 1.0)
        self.beat("B06.6")

        # ── B06.7: the same shape as our town ───────────────────────────────────────────
        w = self._words("B06.7")
        ev.update(b7=w[0], sc7=w[8], cut7=w[30], split7=w[35], closed7=w[48])
        # a fresh copy of the before-drawing on the left, the town inset on the right
        keys["dia_a"].to(w[0] - 0.1, 0.4, 0.0)
        for n, v_ in (("ox", -3.4), ("k", 0.0), ("snipped", 0.0), ("arrow2", 0.0), ("ghost", 0.0), ("guides", 0.0)):
            keys[n].to(w[0] + 0.3, 0.01, v_)
        keys["dia_a"].to(w[0] + 0.4, 0.5, 1.0)
        keys["inset"].to(w[2], 0.6, 1.0)
        keys["cm1"].to(w[8], 0.5, 1.0)
        keys["hl_s1"].to(w[18], 0.3, 1.0)
        keys["hl_s2"].to(w[18], 0.3, 1.0)
        keys["cm0"].to(w[18], 0.5, 1.0)
        keys["arrow"].to(w[12], 0.8, 1.0)
        keys["hl_s1"].to(w[29] + 0.2, 0.4, 0.0)
        keys["hl_s2"].to(w[29] + 0.2, 0.4, 0.0)
        keys["snipped"].to(w[30], 0.3, 1.0)
        keys["arrow"].to(w[33], 0.3, 0.0)
        keys["k"].to(w[34], 1.3, 1.0)
        keys["arrow2"].to(w[35], 0.7, 1.0)
        keys["cm2"].to(w[35], 0.6, 1.0)
        keys["hl_red"].to(w[36], 0.3, 1.0)
        keys["hl_green"].to(w[36], 0.3, 1.0)
        keys["hl_red"].to(w[42], 0.6, 0.0)
        keys["hl_green"].to(w[42], 0.6, 0.0)
        self.beat("B06.7")

        # ── B06.8: it keeps turning up ─────────────────────────────────────────────────
        w = self._words("B06.8")
        keys["inset"].to(w[1], 0.6, 0.0)
        keys["arrow2"].to(w[1], 0.5, 0.0)
        keys["panel_a"].to(w[5], 0.01, 1.0)
        ev.update(credit=w[7], grid_in=w[20], chip_in=w[41])
        keys["circ"].to(w[15], 1.6, 1.0)
        keys["gridf"].to(w[24], 1.2, 1.0)
        keys["link"].to(w[30], 0.8, 1.0)
        keys["drift"].to(w[38], 1.0, 1.0)
        keys["chf"].to(w[43], 1.0, 1.0)
        keys["clamp"].to(w[48], 0.3, 1.0)
        keys["fast"].to(w[51], 0.6, 1.0)
        self.beat("B06.8")
        live.clear_updaters()
        self.save_state(light="workshop")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
