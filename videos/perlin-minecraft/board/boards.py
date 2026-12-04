"""Low-fi 9:16 boards, one per beat, drawn on the real layout grid (Gate C).

Schematic 2D: side views are columns of flat blocks; 3D shots are a flat isometric block field
(the real shots are lit 3D, see look-dev). Every number comes from world.py, so the S03 curve,
the S04 layers and the hook's cut profile are the same noise. The caption chunk is the real
caption style; UI zones are drawn over each board.

    python -m manimgx inspect videos/perlin-minecraft/board/boards.py Boards -o videos/perlin-minecraft/board/frames/boards.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import world as W
from kit import captions, layout, script
from look import LOOK

if m.config.pixel_width > m.config.pixel_height or m.config.pixel_width == 1920:  # not set by kit.short.configure
    m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background

S = script.parse(HERE.parent / "script" / "script.md")
X = LOOK.extra
U = X["block"]
FS = LOOK.type_scale
Q = LOOK.q
NOISE, SLOPE, OCT = Q("noise"), Q("slope"), [Q("oct1"), Q("oct2"), Q("oct3"), Q("oct4")]
MUTED, RED, CREAM = LOOK.muted, LOOK.accent, LOOK.highlight
HMAX = int(W.hero_heights().max())

# side view frame: 32 columns centred in STAGE_CORE, ground at 1200 px
CX = layout.STAGE_CORE.center[0]
X0 = CX - W.GRID * U / 2
BASE_Y = layout.to_units(0, 1200)[1]
ZERO_Y = BASE_Y + W.BASE * U  # noise = 0 line (the S03 axis)
TOP_Y0, TOP_Y1 = layout.TOP.units[1], layout.TOP.units[3]


def T(s, size="small", color=None, **kw):
    return m.Text(s, font=LOOK.font, font_size=FS.get(size, size) if isinstance(size, str) else size,
                  color=color or LOOK.text, **kw)


def sx(x_blocks):
    return X0 + x_blocks * U


def sy(h_blocks):
    return BASE_Y + h_blocks * U


# ── side view ────────────────────────────────────────────────────────────────────────────
def side_columns(hs, op=1.0, highlight=()):
    g = m.VGroup()
    for i, h in enumerate(hs):
        top = W.band_color(h / HMAX)
        col = m.Rectangle(width=U, height=h * U, fill_color=W.shade(top, X["side_lit"]), fill_opacity=op,
                          stroke_color=X["edge"], stroke_width=1.5, stroke_opacity=op)
        col.move_to([sx(i + 0.5), BASE_Y + h * U / 2, 0])
        soil = min(h, X["soil"])
        if h > soil:  # stone under the top `soil` blocks
            g.add(col)
            col = m.Rectangle(width=U, height=(h - soil) * U, fill_color=Q("stone"), fill_opacity=op,
                              stroke_color=X["edge"], stroke_width=1.5, stroke_opacity=op).move_to(
                [sx(i + 0.5), BASE_Y + (h - soil) * U / 2, 0])
        cap =m.Rectangle(width=U, height=U, fill_color=top, fill_opacity=op, stroke_color=X["edge"],
                          stroke_width=1.5, stroke_opacity=op).move_to([sx(i + 0.5), BASE_Y + (h - 0.5) * U, 0])
        g.add(col, cap)
        if i in highlight:
            g.add(m.Rectangle(width=U, height=h * U, stroke_color=CREAM, stroke_width=4).move_to(col))
    return g


def curve(octaves=(0,), color=NOISE, width=6, op=1.0, x_from=0.0, x_to=W.GRID, y0=None):
    xs, ys = W.profile(list(octaves))
    keep = (xs >= x_from) & (xs <= x_to)
    zero = ZERO_Y if y0 is None else y0
    pts = [[sx(x), zero + y * U, 0] for x, y in zip(xs[keep], ys[keep])]
    return m.VMobject(stroke_color=color, stroke_width=width, stroke_opacity=op).set_points_smoothly(pts)


# S03 lattice: points at blocks 4, 12, 20, 28 of the window (the window starts half a cell in)
LAT_X = [W.CELL // 2 + W.CELL * k for k in range(4)]
G = W.slopes((W.ORIGIN[1] + W.HERO_ROW) // W.CELL, (W.ORIGIN[0] + W.CELL // 2) // W.CELL, 3)
DYDX = W.AMP / W.CELL  # screen slope per unit gradient


def axis(op=1.0, ticks=True):
    g = m.VGroup(m.Line([sx(0), ZERO_Y, 0], [sx(W.GRID), ZERO_Y, 0], color=MUTED, stroke_width=3, stroke_opacity=op))
    if ticks:
        for x in LAT_X:
            g.add(m.Line([sx(x), ZERO_Y - 0.12, 0], [sx(x), ZERO_Y + 0.12, 0], color=MUTED, stroke_width=4,
                         stroke_opacity=op))
    return g


def arrows(op=1.0):
    g = m.VGroup()
    for x, s in zip(LAT_X, G):
        d = np.array([1.0, s * DYDX, 0])
        d = 0.45 * d / np.linalg.norm(d)
        p = np.array([sx(x), ZERO_Y, 0])
        g.add(m.Arrow(p - d * 0.2, p + d, buff=0, color=SLOPE, stroke_width=6, stroke_opacity=op,
                      max_tip_length_to_length_ratio=0.35))
    return g


def ramps(op=1.0, which=None):
    g = m.VGroup()
    for k, (x, s) in enumerate(zip(LAT_X, G)):
        if which is not None and k not in which:
            continue
        a = np.array([sx(x - W.CELL / 2), ZERO_Y - s * DYDX * W.CELL / 2 * U, 0])
        b = np.array([sx(x + W.CELL / 2), ZERO_Y + s * DYDX * W.CELL / 2 * U, 0])
        g.add(m.Line(a, b, color=SLOPE, stroke_width=3, stroke_opacity=0.7 * op))
    return g


def strip(k, op=1.0, row=None):
    """Octave k alone, as a thin strip in TOP (row 0 at the top)."""
    row = k if row is None else row
    h = (TOP_Y1 - TOP_Y0) / 4
    y0 = TOP_Y1 - h * (row + 0.5)
    xs, ys = W.profile([k])
    pts = [[sx(x), y0 + y * U * 0.35, 0] for x, y in zip(xs, ys)]  # strips: a schematic quarter scale
    line = m.VMobject(stroke_color=OCT[k], stroke_width=4, stroke_opacity=op).set_points_smoothly(pts)
    lab = T(f"{k + 1}", 30, OCT[k]).set_opacity(op).next_to([sx(0), y0, 0], m.LEFT, buff=0.15)
    return m.VGroup(line, lab)


# ── isometric block field (stand-in for the lit 3D terrain) ──────────────────────────────
A, B, Cz = 0.095, 0.052, 0.11


def iso(hs, op=1.0, cut_row=None):
    n = hs.shape[0]

    def P(i, j, k):
        return [(i - j) * A, -(i + j) * B + k * Cz, 0]

    g = m.VGroup()
    order = sorted(((i, j) for i in range(n) for j in range(n)), key=lambda t: t[0] + t[1])
    for i, j in order:
        h = int(hs[i, j])
        top = W.band_color(h / HMAX)
        kw = dict(stroke_color=X["edge"], stroke_width=0.6, stroke_opacity=op, fill_opacity=op)
        g.add(m.Polygon(P(i + 1, j, 0), P(i + 1, j + 1, 0), P(i + 1, j + 1, h), P(i + 1, j, h),
                        fill_color=W.shade(top, X["side_lit"]), **kw))
        g.add(m.Polygon(P(i, j + 1, 0), P(i + 1, j + 1, 0), P(i + 1, j + 1, h), P(i, j + 1, h),
                        fill_color=W.shade(top, X["side_shade"]), **kw))
        g.add(m.Polygon(P(i, j, h), P(i + 1, j, h), P(i + 1, j + 1, h), P(i, j + 1, h), fill_color=top, **kw))
    extra = m.VGroup()
    if cut_row is not None:
        r = cut_row
        extra.add(m.Polygon(P(0, r, 0), P(n, r, 0), P(n, r, HMAX + 3), P(0, r, HMAX + 3), fill_color=CREAM,
                            fill_opacity=0.10, stroke_color=CREAM, stroke_width=2, stroke_opacity=0.6))
        pts = []
        for i in range(n):
            h = int(hs[i, r])
            pts += [P(i, r, h), P(i + 1, r, h)]
        extra.add(m.VMobject(stroke_color=NOISE, stroke_width=6).set_points_as_corners(pts))
    whole = m.VGroup(g, extra)
    shift = layout.STAGE_CORE.center - g.get_center()
    whole.shift(shift)
    return whole


# ── images (maps, density) ───────────────────────────────────────────────────────────────
def rgb(h):
    return np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)


def image(arr, height, center, cell=8):
    """arr: (rows, cols, 3) floats 0–255, row 0 at the TOP. Nearest-neighbour upscaled."""
    a = np.repeat(np.repeat(arr, cell, 0), cell, 1)
    rgba = np.concatenate([a, np.full(a.shape[:2] + (1,), 255.0)], 2).clip(0, 255).astype(np.uint8)
    im = m.ImageMobject(rgba)
    im.scale(height / im.height)
    im.move_to(center)
    return im


def heat(field, hue, lo="#141B2E"):
    t = (field - field.min()) / (np.ptp(field) + 1e-9)
    return rgb(lo)[None, None] * (1 - t[..., None]) + rgb(hue)[None, None] * t[..., None]


def noise_map(octave_seed, hue, n=24, freq=0.12, octaves=4):
    ii = np.arange(n)
    Xg, Yg = np.meshgrid(ii, ii)
    f = sum(0.5 ** k * W.perlin2(Xg * freq * 2 ** k + 0.37, Yg * freq * 2 ** k + 0.61, octave_seed + k)
            for k in range(octaves))
    return heat(f, hue)


# slice: 24 × 32 cells of one block-size each, Y -64 at 1300 px, Y 320 at 520 px
SL_COLS, SL_ROWS = 24, 32
SL_X0 = layout.to_units(250, 0)[0]
SL_TOP, SL_BOT = layout.to_units(0, 520)[1], layout.to_units(0, 1300)[1]
SL_CELL = (SL_TOP - SL_BOT) / SL_ROWS
SL_C = np.array([SL_X0 + SL_COLS * SL_CELL / 2, (SL_TOP + SL_BOT) / 2, 0])


def y_of(Y):
    return SL_BOT + (Y - W.Y_MIN) / (W.Y_MAX - W.Y_MIN) * (SL_TOP - SL_BOT)


def slice_img(d, mode="field", op=1.0, water=False, water_below=W.SEA):
    d = d[::-1]  # top row first
    if mode == "field":
        t = np.clip(d / 0.9, -1, 1)[..., None]
        pos, neg, mid = rgb(Q("stone")), rgb("#2F4A7A"), rgb("#1A2236")
        arr = np.where(t > 0, mid * (1 - t) + pos * t, mid * (1 + t) + neg * (-t))
    else:
        solid = d > 0
        arr = np.where(solid[..., None], rgb(Q("stone"))[None, None], rgb(X["air"])[None, None])
        if water:
            Ys = (W.Y_MIN + (np.arange(SL_ROWS) + 0.5) / SL_ROWS * (W.Y_MAX - W.Y_MIN))[::-1]
            wet = (~solid) & (Ys[:, None] < water_below)
            arr = np.where(wet[..., None], rgb(X["water"])[None, None], arr)
    arr = arr * op + rgb(LOOK.background)[None, None] * (1 - op)
    return image(arr, SL_ROWS * SL_CELL, SL_C)


def slice_axis(ticks=(-64, 63, 320), extra=()):
    g = m.VGroup(m.Line([SL_X0 - 0.08, SL_BOT, 0], [SL_X0 - 0.08, SL_TOP, 0], color=MUTED, stroke_width=3))
    for Y in (*ticks, *extra):
        c = NOISE if Y in extra else MUTED
        g.add(m.Line([SL_X0 - 0.2, y_of(Y), 0], [SL_X0 - 0.08, y_of(Y), 0], color=c, stroke_width=3))
        g.add(T(f"Y {Y}", 28, c).next_to([SL_X0 - 0.2, y_of(Y), 0], m.LEFT, buff=0.08))
    return g


def contour(d, color=NOISE):
    """The zero line of the density grid, drawn as block edges between solid and air."""
    solid = d > 0
    g = m.VGroup()
    for r in range(SL_ROWS):
        for c in range(SL_COLS):
            x, y = SL_X0 + c * SL_CELL, SL_BOT + r * SL_CELL
            if solid[r, c] and (r + 1 == SL_ROWS or not solid[r + 1, c]):
                g.add(m.Line([x, y + SL_CELL, 0], [x + SL_CELL, y + SL_CELL, 0], color=color, stroke_width=4))
            if solid[r, c] and r > 0 and not solid[r - 1, c]:
                g.add(m.Line([x, y, 0], [x + SL_CELL, y, 0], color=RED, stroke_width=5))  # an overhang's underside
    return g


def overhang():
    """B06.1: a blocky cliff leaning out over air, built from columns with a gap."""
    g = m.VGroup()
    base = [10, 11, 12, 13, 14, 15, 16, 17, 18, 18, 17, 6, 5, 5, 4, 4, 4, 4]
    for i, h in enumerate(base):
        g.add(*[m.Square(U * 1.6, fill_color=W.shade(W.band_color(k / HMAX), X["side_lit"]), fill_opacity=1,
                         stroke_color=X["edge"], stroke_width=1.5).move_to([X0 + 0.6 + (i + 0.5) * U * 1.6, BASE_Y + (k + 0.5) * U * 1.6, 0])
                for k in range(h)])
    # the lip: blocks hanging over columns 11–13 at heights 14–17
    for i in (11, 12, 13):
        for k in range(14 if i < 13 else 15, 18 if i < 13 else 17):
            g.add(m.Square(U * 1.6, fill_color=W.shade(W.band_color(k / HMAX), X["side_lit"]), fill_opacity=1,
                           stroke_color=X["edge"], stroke_width=1.5).move_to([X0 + 0.6 + (i + 0.5) * U * 1.6, BASE_Y + (k + 0.5) * U * 1.6, 0]))
    col = 12
    cx = X0 + 0.6 + (col + 0.5) * U * 1.6
    hl = m.Rectangle(width=U * 1.6, height=18 * U * 1.6, stroke_color=CREAM, stroke_width=4).move_to(
        [cx, BASE_Y + 9 * U * 1.6, 0])
    tops = m.VGroup(*[m.Dot([cx, BASE_Y + k * U * 1.6, 0], radius=0.07, color=NOISE) for k in (5, 18)])
    x = cross().move_to([cx, BASE_Y + 11 * U * 1.6, 0])
    return g, m.VGroup(hl, tops, x)


def cross(size=0.6):
    return m.VGroup(m.Line([-size / 2, -size / 2, 0], [size / 2, size / 2, 0], color=RED, stroke_width=10),
                    m.Line([-size / 2, size / 2, 0], [size / 2, -size / 2, 0], color=RED, stroke_width=10))


def spline_plot(hue, shape, center, w=1.5, h=1.0):
    box = m.Rectangle(width=w, height=h, stroke_color=MUTED, stroke_width=2).move_to(center)
    xs = np.linspace(0, 1, 40)
    ys = shape(xs)
    pts = [center + np.array([(x - 0.5) * w * 0.9, (y - 0.5) * h * 0.85, 0]) for x, y in zip(xs, ys)]
    return m.VGroup(box, m.VMobject(stroke_color=hue, stroke_width=4).set_points_smoothly(pts))


def dial(label, frac, center, color=CREAM):
    arc = m.Arc(radius=0.42, start_angle=np.pi, angle=-np.pi, color=MUTED, stroke_width=6).move_arc_center_to(center)
    a = np.pi * (1 - frac)
    needle = m.Line(center, center + 0.38 * np.array([np.cos(a), np.sin(a), 0]), color=color, stroke_width=5)
    return m.VGroup(arc, needle, T(label, 26, MUTED).next_to(center, m.DOWN, buff=0.08))


def caption(beat_id, k=0):
    words = S.beats[beat_id].text.split()
    chunk = list(captions.chunks([type("W", (), {"text": t}) for t in words], LOOK.captions))[k]
    return captions.chunk_mobject([w.text for w in chunk], 0, LOOK.captions)


def tag(beat_id, note):
    t = T(f"{beat_id}  {note}", 26, "#9AA4B2")
    t.to_edge(m.UP, buff=0.3)
    if t.width > 7.6:
        t.scale_to_fit_width(7.6)
    return t


def top_text(s, color=CREAM, size="label"):
    return layout.place(T(s, size, color), "TOP")


class Boards(m.Scene):
    def board(self, beat, note, *mobs):
        self.clear()
        self.add(*mobs, caption(beat), tag(beat, note), layout.overlay(regions=False))
        self.wait(0.5)

    def construct(self) -> None:
        hero = W.hero_heights()
        R = W.HERO_ROW

        # S01 hook (3D)
        pulses = m.VGroup(*[m.Dot(radius=0.09, color=OCT[k]) for k in range(4)]).arrange(m.RIGHT, buff=0.35)
        layout.place(pulses, "TOP")
        self.board("B01.1", "frame 0 = plain 35 % risen; 4 pulses, one per octave", iso(W.hero_heights(grow=0.35)), pulses)
        self.board("B01.2", "camera eases round; on the question a cut plane + yellow profile",
                   iso(hero, cut_row=R))

        # S02 random columns (side view along the cut)
        rnd = W.random_columns()
        self.board("B02.1", "flatten to side view; columns jump to random heights", side_columns(rnd),
                   m.Arrow([sx(2), sy(2), 0], [sx(2), sy(9), 0], color=CREAM, buff=0, stroke_width=6))
        self.board("B02.2", "jagged comb; red X", side_columns(rnd), cross(1.0).move_to([CX, sy(18), 0]))
        self.board("B02.3", "two neighbours highlight; smooth preview line", side_columns(rnd, highlight=(14, 15)),
                   curve(range(4), op=0.5, y0=BASE_Y + W.BASE * U))

        # S03 gradient noise
        card = layout.place(m.VGroup(T("Ken Perlin", "label", CREAM), T("1983", "small", MUTED)).arrange(m.DOWN, buff=0.1), "TOP")
        self.board("B03.1", "columns fade; name card (text only)", side_columns(rnd, op=0.2), card)
        self.board("B03.2", "grid ticks on the zero line; a random slope at each", axis(), arrows())
        self.board("B03.3", "each arrow grows into a ramp through zero", axis(), arrows(), ramps())
        c0, c1 = LAT_X[1], LAT_X[2]
        zoom = m.DashedRectangle(width=(c1 - c0 + 3) * U, height=4.2, color=CREAM, stroke_width=2).move_to(
            [sx((c0 + c1) / 2), ZERO_Y + 0.4, 0]) if hasattr(m, "DashedRectangle") else m.Rectangle(
            width=(c1 - c0 + 3) * U * 1.0, height=4.2, stroke_color=CREAM, stroke_width=2).move_to([sx((c0 + c1) / 2), ZERO_Y + 0.4, 0])
        inset_box = m.Rectangle(width=1.5, height=1.2, stroke_color=MUTED, stroke_width=2)
        ts = np.linspace(0, 1, 30)
        sc = m.VMobject(stroke_color=CREAM, stroke_width=4).set_points_smoothly(
            [[(t - 0.5) * 1.3, (W.fade(t) - 0.5) * 1.0, 0] for t in ts])
        inset = m.VGroup(inset_box, sc)
        layout.place(inset, "TOP")
        inset.shift(m.RIGHT * 2.4)
        self.board("B03.4", "camera zooms to one cell (dashed); ramps cross-fade into the curve; S-curve inset",
                   axis(), ramps(which=(1, 2)), curve(x_from=c0, x_to=c1), zoom, inset)
        self.board("B03.5", "pull back; curve completes, ramps fade", axis(), ramps(op=0.3), curve())
        dots = m.VGroup(*[m.Dot([sx(x), ZERO_Y, 0], radius=0.08, color=CREAM) for x in LAT_X])
        self.board("B03.6", "dots: zero at each grid point; hills between; ticks fade",
                   axis(op=0.4), curve(), dots)
        plaque = m.VGroup(m.RoundedRectangle(corner_radius=0.08, width=0.7, height=0.9, stroke_color=CREAM,
                                             stroke_width=3), m.Star(5, outer_radius=0.2, color=NOISE, fill_opacity=1))
        title = m.VGroup(T("Perlin noise", "title", NOISE), plaque).arrange(m.RIGHT, buff=0.4)
        layout.place(title, "TOP")
        self.board("B03.7", "title in TOP; generic plaque icon", axis(op=0.4), curve(), title)

        # S04 four layers
        self.board("B04.1", "curve recolours to layer 1; blocks fill under it", side_columns(W.columns([0])),
                   curve([0], OCT[0]), strip(0))
        tagx = T("×2 detail, ½ height", 30, OCT[1]).move_to([CX + 1.6, TOP_Y0 - 0.35, 0])
        self.board("B04.2", "layer 2 strip, then drops on; sum line (yellow) bumpier", side_columns(W.columns([0, 1])),
                   curve([0, 1]), strip(0, 0.5), strip(1), tagx)
        self.board("B04.3", "layer 3 strip, then drops on", side_columns(W.columns([0, 1, 2])), curve([0, 1, 2]),
                   strip(0, 0.5), strip(1, 0.5), strip(2))
        self.board("B04.4", "layer 4 drops on; profile = the hook's cut", side_columns(W.columns()), curve(range(4)),
                   *[strip(k, 0.5) for k in range(3)], strip(3))
        x2 = m.VGroup(*[T("×2", 30, CREAM).next_to([sx(W.GRID), TOP_Y1 - (TOP_Y1 - TOP_Y0) / 4 * (k + 1), 0], m.RIGHT, buff=0.1)
                        for k in range(3)])
        self.board("B04.5", "strips read as a staff; ×2 between each", side_columns(W.columns(), op=0.35),
                   curve(range(4), op=0.4), *[strip(k) for k in range(4)], x2)
        self.board("B04.6", "layer 1 lights under the big shape, then layer 4 on the bumps",
                   side_columns(W.columns(), op=0.6), curve([0], OCT[0], 8), curve(range(4), width=4),
                   strip(0), strip(1, 0.3), strip(2, 0.3), strip(3))
        unit = 2.6
        bars = m.VGroup()
        x = sx(0)
        by = (TOP_Y0 + TOP_Y1) / 2 + 0.25
        for k in range(4):
            w = unit / 2 ** k
            bars.add(m.Rectangle(width=w, height=0.5, fill_color=OCT[k], fill_opacity=0.9, stroke_color=LOOK.background,
                                 stroke_width=2).move_to([x + w / 2, by, 0]))
            x += w
        two = m.DashedLine([sx(0) + 2 * unit, by - 0.45, 0], [sx(0) + 2 * unit, by + 0.45, 0], color=CREAM)
        two_l = T("2", 40, CREAM).next_to(two, m.RIGHT, buff=0.1)
        fr = m.VGroup(*[T(s, 36, OCT[k]) for k, s in enumerate(["1", "½", "¼", "⅛"])])
        for k, f in enumerate(fr):  # labels under each bar, the tiny ones staggered so they don't touch
            f.next_to(bars[k], m.DOWN, buff=0.08 + 0.32 * (k == 3))
        self.board("B04.7", "strips collapse into bars 1, ½, ¼, ⅛; stop short of 2",
                   side_columns(W.columns(), op=0.6), curve(range(4), op=0.5), bars, two, two_l, fr)

        # S05 height map
        hm = (hero - hero.min()) / np.ptp(hero)
        hm_img = image(np.repeat(hm[..., None] * 255, 3, 2)[:, ::-1].transpose(1, 0, 2), 1.4,
                       [sx(0) + 0.7, (TOP_Y0 + TOP_Y1) / 2, 0], cell=4)
        arr = m.Arrow([sx(0) + 1.6, (TOP_Y0 + TOP_Y1) / 2, 0], [sx(0) + 2.6, (TOP_Y0 + TOP_Y1) / 2 - 0.4, 0],
                      color=CREAM, buff=0)
        self.board("B05.1", "tilt up to 3D: grey map -> columns rise to its heights", iso(hero), hm_img, arr)
        self.board("B05.2", "label; rolling landscape fills frame", iso(hero), top_text("height map"))

        # S06 modern
        g_over, mark = overhang()
        self.board("B06.1", "overhang; one column has two tops -> X", g_over, mark)
        d_noise = W.slice_density(tilt=0.0)
        self.board("B06.2", "vertical slice, Y -64…320; 3D noise shades it", slice_img(d_noise), slice_axis())
        self.board("B06.3", "positive -> stone, the rest air (water pools in the deepest pockets)",
                   slice_img(d_noise, "solid", water=True, water_below=-20), slice_axis())
        d_tilt = W.slice_density(noise=0.0)
        self.board("B06.4", "a tilt: bottom solid, top air; zero line = ground", slice_img(d_tilt, "solid"),
                   slice_axis(), contour(d_tilt))
        d_full = W.slice_density()
        self.board("B06.5", "noise bends the ground: cliffs + overhang (red = underside)",
                   slice_img(d_full, "solid", water=True), slice_axis(), contour(d_full))
        # the three maps: one row each in the top half (tile -> name / spline -> dial), over the dimmed slice
        names = [("Continentalness", Q("cont")), ("Erosion", Q("erosion")), ("Peaks & valleys", Q("pv"))]
        row_y = [layout.to_units(0, 330 + 235 * k)[1] for k in range(3)]
        tile_x = sx(0) + 0.6

        def tiles(hues):
            return m.VGroup(*[image(noise_map(20 + 5 * k, hue), 1.1, [tile_x, row_y[k], 0], cell=4)
                              for k, hue in enumerate(hues)])

        tiles_g = tiles(["#C8CED8"] * 3)
        self.board("B06.6", "three slow maps appear (grey) as rows; slice dims", slice_img(d_full, "solid", 0.3), tiles_g)
        tiles_c = tiles([h for _, h in names])
        labs = m.VGroup(*[T(n, 36, h).next_to([tile_x + 0.7, row_y[k] + 0.3, 0], m.RIGHT, buff=0)
                          for k, (n, h) in enumerate(names)])
        icons = m.VGroup(*[T(s, 30, MUTED).next_to(labs[k], m.DOWN, aligned_edge=m.LEFT, buff=0.12)
                           for k, s in enumerate(["coast → inland", "rugged → flat", "rivers → ridges"])])
        self.board("B06.7", "each map tints as named; small icon/hint beside each", slice_img(d_full, "solid", 0.3),
                   tiles_c, labs, icons)
        shapes = [lambda x: 1 / (1 + np.exp(-12 * (x - 0.45))), lambda x: 1 - x ** 0.6,
                  lambda x: np.abs(np.sin(np.pi * x * 1.5)) * x]
        sp_x, dial_x = -0.75, 1.55
        small_labs = m.VGroup(*[T(n, 30, h).next_to([tile_x + 0.7, row_y[k] + 0.42, 0], m.RIGHT, buff=0)
                                for k, (n, h) in enumerate(names)])
        splines = m.VGroup(*[spline_plot(h, shapes[k], np.array([sp_x, row_y[k] - 0.15, 0]), w=1.6, h=0.6)
                             for k, (_, h) in enumerate(names)])
        flows = m.VGroup(*[m.Arrow([sp_x + 0.85, row_y[k] - 0.15, 0], [dial_x - 0.75, row_y[k] - 0.05, 0], buff=0,
                                   color=MUTED, stroke_width=4) for k in range(3)])
        dl = ["height", "steepness", "jaggedness"]
        dials = m.VGroup(*[dial(lbl, 0.5, np.array([dial_x, row_y[k] - 0.15, 0])) for k, lbl in enumerate(dl)])
        self.board("B06.8", "values flow through three spline curves into three dials",
                   slice_img(d_full, "solid", 0.25), tiles_c, small_labs, splines, flows, dials)
        d_peak = W.slice_density(peak=1.0)
        ty = (TOP_Y0 + TOP_Y1) / 2 + 0.15
        dials_hi = m.VGroup(*[dial(lbl, 0.92, np.array([CX - 2.0 + 2.0 * k, ty, 0])) for k, lbl in enumerate(dl)])
        self.board("B06.9", "rows collapse into the 3 dials (TOP), turned high; slice rises to a peak; Y 256 tick",
                   slice_img(d_peak, "solid", water=True), slice_axis(extra=(256,)), contour(d_peak), dials_hi)
        peel = m.VGroup(*[strip(k) for k in range(4)])
        cont = image(noise_map(20, Q("cont")), 1.4, [CX, (TOP_Y0 + TOP_Y1) / 2, 0], cell=4).set_opacity(0.25)
        self.board("B06.10", "dials fade; continentalness map returns in TOP and peels into S04's strips",
                   slice_img(d_peak, "solid", 0.35), cont, peel)

        # S07 sting
        seed = top_text("seed 1983", NOISE)
        self.board("B07.1", "seed types, plain flattens + regrows; seed fades; last frame = frame 0",
                   iso(hero), seed)
