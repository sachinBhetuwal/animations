"""Low-fi 9:16 boards, one per beat, on the real layout grid (Gate C). Schematic 2D from the
real Natural Earth coastlines: flat maps through world.py's projections, the globe as an
orthographic outline, the tube as a rectangle. Real caption chunks, safe zones on top.
The look itself is in the hero stills (lookdev.py); these check layout, focus and timing.

    python -m manimgx inspect videos/honest-map/board/boards.py Boards -o videos/honest-map/board/frames/boards.png
"""

import sys
from functools import lru_cache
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
m.config.background_color = "#120D0A"  # desk-dark (boards only; the video never has a flat bg)

S = script.parse(HERE.parent / "script" / "script.md")
C = layout.STAGE_CORE.center
Q = LOOK.q
SEA, LAND, CREAM, MUTED = "#1F5468", "#D8BE8A", LOOK.highlight, LOOK.muted
FS = LOOK.type_scale
R = W.R


# ── geometry ─────────────────────────────────────────────────────────────────────────────
@lru_cache(None)
def _rings(pred_name="all", min_pts=40, every=3):
    pred = {"all": lambda p: True, "africa": W.is_africa, "greenland": W.is_greenland}[pred_name]
    return tuple(r[::every] for r in W.rings(pred, min_pts=min_pts) if len(r[::every]) >= 6)


def flat2d(kind, center, scale, pred_name="all", fill=LAND, opacity=1.0, stroke=None, min_pts=40):
    """Coastlines through a flat projection, scaled `scale` × true size, centred at `center`
    (the map's (0, 0))."""
    g = m.VGroup()
    for r in _rings(pred_name, min_pts):
        x, y = W.FLAT[kind](r[:, 0], r[:, 1])
        if np.abs(np.diff(x)).max() > np.pi * R:  # crosses the map edge: outline only
            continue
        pts = np.c_[x * scale + center[0], y * scale + center[1], np.zeros_like(x)]
        g.add(m.Polygon(*pts, fill_color=fill, fill_opacity=opacity, stroke_color=stroke or fill, stroke_width=1.2,
                        stroke_opacity=opacity))
    return g


def sheet2d(kind, center, scale, color=SEA, edge=None):
    lat = (-W.MERC_LAT, W.MERC_LAT) if kind == "mercator" else (-90, 90)
    la = np.linspace(*lat, 61)
    e, w = W.LON0 + 180, W.LON0 - 180
    ring = np.r_[np.c_[np.full_like(la, e), la], np.c_[np.full_like(la, w), la[::-1]]]
    x, y = W.FLAT[kind](ring[:, 0], ring[:, 1])
    pts = np.c_[x * scale + center[0], y * scale + center[1], np.zeros_like(x)]
    return m.Polygon(*pts, fill_color=color, fill_opacity=1, stroke_color=edge or "#3A6E80",
                     stroke_width=4 if edge else 1.5)


def map2d(kind, center, scale, hi=(), edge=None, dim=False):
    g = m.VGroup(sheet2d(kind, center, scale, edge=edge), flat2d(kind, center, scale, opacity=0.45 if dim else 1))
    for name in hi:
        g.add(flat2d(kind, center, scale, name, fill=Q(name), min_pts=10))
    return g


def to2d(kind, lonlat, center, scale):
    x, y = W.FLAT[kind](np.atleast_1d(lonlat[0]), np.atleast_1d(lonlat[1]))
    return np.array([x[0] * scale + center[0], y[0] * scale + center[1], 0.0])


def globe2d(center, radius, lon_c=W.LON0, lat_c=15.0, hi=(), lines=CREAM):
    g = m.VGroup(m.Circle(radius=radius, fill_color=SEA, fill_opacity=1, stroke_color="#BFD8DE",
                          stroke_width=2).move_to(center))
    pc, lc = np.radians(lat_c), np.radians(lon_c)

    def ortho(r):
        lo, la = np.radians(r[:, 0]), np.radians(r[:, 1])
        cosc = np.sin(pc) * np.sin(la) + np.cos(pc) * np.cos(la) * np.cos(lo - lc)
        x = np.cos(la) * np.sin(lo - lc)
        y = np.cos(pc) * np.sin(la) - np.sin(pc) * np.cos(la) * np.cos(lo - lc)
        return np.c_[x * radius + center[0], y * radius + center[1], np.zeros_like(x)], cosc > 0

    for name, col, wdt in [("all", LAND, 2.2)] + [(h, Q(h), 3.5) for h in hi]:
        for r in _rings(name, 40 if name == "all" else 10):
            p, vis = ortho(r)
            if vis.mean() > 0.98:
                g.add(m.Polygon(*p, fill_color=col, fill_opacity=0.95, stroke_color=col, stroke_width=1))
            elif vis.any():
                idx = np.nonzero(vis)[0]
                runs = np.split(idx, np.nonzero(np.diff(idx) > 1)[0] + 1)
                for run in runs:
                    if len(run) > 2:
                        g.add(m.VMobject(stroke_color=col, stroke_width=wdt).set_points_as_corners(p[run]))
    return g


def tube2d(center, radius, height, opacity=0.18):
    w = 2 * radius
    body = m.Rectangle(width=w, height=height, fill_color=Q("area"), fill_opacity=opacity, stroke_color=Q("area"),
                       stroke_width=3).move_to(center)
    top = m.Ellipse(width=w, height=0.35, stroke_color=Q("area"), stroke_width=3).move_to(body.get_top())
    bot = m.Ellipse(width=w, height=0.35, stroke_color=Q("area"), stroke_width=2, stroke_opacity=0.7).move_to(body.get_bottom())
    return m.VGroup(body, top, bot)


def arrow(a, b, color=CREAM, w=6):
    return m.Arrow(a, b, color=color, stroke_width=w, buff=0, max_tip_length_to_length_ratio=0.25)


def tag(text, color, size=34):
    """Map lettering (italic serif + soft halo), as in lookdev.py: never pills."""
    L = LOOK.extra["lettering"]
    t = m.Text(text, font=L["font"], slant=m.ITALIC, weight=m.BOLD, font_size=size, color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


def strip():
    x0, y0, x1, y1 = layout.TOP.units
    bar = m.Rectangle(width=x1 - x0, height=0.62, fill_color="#0B1730", fill_opacity=0.95, stroke_width=0)
    bar.move_to([0, y1 - 0.39, 0])
    tg = m.Rectangle(width=1.55, height=0.62, fill_color=Q("lie"), fill_opacity=1, stroke_width=0)
    tg.move_to([x0 + 0.775, bar.get_center()[1], 0])
    t = m.Text("UN GENERAL ASSEMBLY VOTES TO RETIRE MERCATOR", font=LOOK.font, weight=m.BOLD, font_size=22,
               color="#FFFFFF").next_to(tg, m.RIGHT, buff=0.15)
    if t.get_right()[0] > x1 - 0.1:
        t.scale_to_fit_width(x1 - 0.1 - t.get_left()[0]).next_to(tg, m.RIGHT, buff=0.15)
    rule = m.Rectangle(width=x1 - x0, height=0.05, fill_color=Q("area"), fill_opacity=1, stroke_width=0).next_to(bar, m.DOWN, buff=0)
    return m.VGroup(bar, rule, tg, m.Text("WORLD", font=LOOK.font, weight=m.HEAVY, font_size=28).move_to(tg), t)


def votes():
    v = m.Text("164 – 1", font=LOOK.font, weight=m.HEAVY, font_size=80, color=Q("area"))
    x0, y0, x1, y1 = layout.TOP.units
    return v.move_to([x0 + v.width / 2 + 0.1, y0 - 0.25, 0])


def card(text, sub):
    """A portrait card placeholder (real engraving in the video, assets/media)."""
    frame = m.Rectangle(width=1.7, height=2.2, fill_color="#3A2E22", fill_opacity=1, stroke_color=CREAM, stroke_width=3)
    t = m.Text(text, font=LOOK.font, weight=m.BOLD, font_size=26, color=CREAM).next_to(frame, m.DOWN, buff=0.1)
    s = m.Text(sub, font=LOOK.font, font_size=18, color=MUTED).move_to(frame)
    x0, y0, x1, y1 = layout.STAGE_CORE.units
    return m.VGroup(frame, s, t).move_to([x0 + 1.25, y1 - 1.4, 0])


def peel2d(center, rp, t, petals=8):
    g = m.VGroup()
    w = 2 * np.pi / petals
    for p in range(petals):
        ak = (p + 0.5) * w
        a = np.linspace(p * w, (p + 1) * w, 9)
        s = np.linspace(0.01, np.pi / 2, 10)
        edge = []
        for ss in s:  # left edge going out
            ang = ak + (a[0] - ak) * (np.sin(ss) / ss * t + (1 - t))
            edge.append([np.cos(ang), np.sin(ang)])
        rad = [rp * ss * t + rp * np.sin(ss) * (1 - t) for ss in s]
        left = [np.array([rr * e[0], rr * e[1]]) for rr, e in zip(rad, edge)]
        right = [np.array([rr * np.cos(2 * ak - np.arctan2(e[1], e[0])), rr * np.sin(2 * ak - np.arctan2(e[1], e[0]))])
                 for rr, e in zip(rad, edge)]
        pts = [np.r_[q, 0] + center for q in left + right[::-1]]
        g.add(m.Polygon(*pts, fill_color="#F2780C", fill_opacity=0.95, stroke_color="#F6E7C8", stroke_width=2))
    return g


def caption(beat_id, k=0):
    words = S.beats[beat_id].text.split()
    chunk = [w for w in captions.chunks([type("W", (), {"text": t}) for t in words], LOOK.captions)][k]
    return captions.chunk_mobject([w.text for w in chunk], 0, LOOK.captions)


def note(beat_id, txt):
    t = m.Text(f"{beat_id}  {txt}", font=LOOK.font, font_size=26, color="#9AA4B2")
    t.to_edge(m.UP, buff=0.25)
    if t.width > 7.6:
        t.scale_to_fit_width(7.6)
    return t


# ── the boards ───────────────────────────────────────────────────────────────────────────
MS = 1.0  # flat maps at true size (2πR = 7.54 wide): boards crop like the camera does


class Boards(m.Scene):
    def board(self, beat, txt, *mobs, k=0):
        self.clear()
        self.add(*mobs, caption(beat, k), note(beat, txt), layout.overlay(regions=False))
        self.wait(0.5)

    def construct(self) -> None:
        mc = C + np.array([0.2, -1.2, 0])  # Mercator map origin: the Greenland→Africa column centred
        merc = lambda hi=(), dim=False: map2d("mercator", mc, MS, hi, dim=dim)
        # S01
        self.board("B01.1", "top-down Mercator on the desk; strip slides in; 164–1 slams on '164'; Africa lights",
                   merc(("africa",)), strip(), votes(), k=1)
        gl = to2d("mercator", (-41.5, 72.5), mc, MS)
        af = to2d("mercator", (20.0, 5.0), mc, MS)
        g_copy = flat2d("mercator", mc, MS, "greenland", fill=Q("greenland"), min_pts=10).copy()
        small = g_copy.copy().scale(0.32).move_to(af + [0.15, 0.25, 0])
        self.board("B01.2", "Greenland lights, then Africa; a true-size copy slides south and shrinks onto Africa",
                   merc(("greenland", "africa")), small, arrow(gl + [0.3, -0.5, 0], af + [0.25, 0.6, 0], Q("greenland")),
                   tag("14×", CREAM).move_to(to2d("mercator", (-30, -20), mc, MS)), k=2)
        self.board("B01.3", "big Mercator Greenland pulses beside the tiny true copy ('this wrong')",
                   merc(("greenland",), dim=True), small, tag("this wrong?", Q("lie")).move_to(to2d("mercator", (-38, 45), mc, MS)))
        # S02
        gc = C + np.array([0.0, 1.0, 0])
        self.board("B02.1", "the map lifts and curls into the globe (crane to 3/4); an orange peel presses flat and tears",
                   globe2d(gc, 1.5), peel2d(C + np.array([0.0, -2.4, 0]), 0.9, 0.85), k=1)
        self.board("B02.2", "the petals' gaps stretch closed: rose grid on the peel shears; hold on 'what?'",
                   globe2d(gc, 1.5, lines=MUTED), peel2d(C + np.array([0.0, -2.4, 0]), 0.9, 1.0),
                   tag("what?", Q("stretch")).move_to(C + np.array([1.8, -1.0, 0])), k=1)
        # S03
        self.board("B03.1", "globe unwraps back onto the desk as Mercator; portrait card; a straight course + compass",
                   merc(), card("Gerardus Mercator", "engraving 1574"),
                   m.Line(to2d("mercator", (-75, 38), mc, MS), to2d("mercator", (-8, 50), mc, MS), color=CREAM, stroke_width=5),
                   k=1)
        circ = m.VGroup()
        for lon in (-20.0, 30.0, 80.0):
            for lat in (0.0, 30.0, 60.0):
                ring = W.small_circle((lon, lat), 9.0, 48)
                x, y = W.mercator(ring[:, 0], ring[:, 1])
                pts = np.c_[x * MS + mc[0], y * MS + mc[1], np.zeros_like(x)]
                circ.add(m.Polygon(*pts, fill_color=Q("stretch"), fill_opacity=0.3, stroke_color=Q("stretch"), stroke_width=3))
        t4 = tag("4×", Q("lie"), 44).move_to(to2d("mercator", (-52, 60), mc, MS))
        self.board("B03.2", "equal circles at 0°, 30°, 60° grow toward the pole; '4×' at 60°N",
                   merc(dim=True), circ, t4, k=1)
        self.board("B03.3", "Greenland's true shape inflates into its Mercator outline; Africa barely moves",
                   merc(("greenland", "africa")), small.copy().move_to(gl), k=0)
        self.board("B03.4", "the map curls back up into the globe, centred (3/4 view)", globe2d(C, 2.0))
        # S04
        self.board("B04.1", "gold paper wraps into a tube at the equator; push arrows; then it unrolls (pull back)",
                   globe2d(C, 1.6), tube2d(C, 1.6, 3.2),
                   *[arrow(C + [1.6 * np.cos(np.arcsin(z)) * 0.98, 1.6 * z, 0], C + [1.6, 1.6 * z, 0], Q("area"), 4)
                     for z in (-0.8, -0.4, 0.4, 0.8)], k=1)
        lc = C + np.array([0.6, 0.0, 0])
        lam = lambda hi=(), dim=False, sc=MS: map2d("lambert", lc, sc, hi, edge=Q("area"), dim=dim)
        self.board("B04.2", "the Lambert sheet on the desk (top-down): Greenland small and flat, Africa huge",
                   lam(("greenland", "africa")), k=2)
        # S05
        self.board("B05.1", "the sheet re-rolls into the tube; Greenland patch pushed out: '3× wider'",
                   globe2d(C, 1.6, lon_c=-30, lat_c=35, hi=("greenland",)), tube2d(C, 1.6, 3.2),
                   arrow(C + [-0.2, 1.35, 0], C + [1.2, 1.35, 0], Q("stretch")), tag("3× wider", Q("stretch")).move_to(C + [0.6, 2.2, 0]),
                   k=2)
        side_c = C + np.array([-0.6, -0.6, 0])
        rr = 2.4
        sidev = m.VGroup(m.Circle(radius=rr, stroke_color="#E9EEF5", stroke_width=3).move_to(side_c),
                         m.Line(side_c + [rr, -rr, 0], side_c + [rr, rr, 0], color=Q("area"), stroke_width=5),
                         m.Line(side_c + [-rr, -rr, 0], side_c + [-rr, rr, 0], color=Q("area"), stroke_width=5))
        self.board("B05.2", "one camera move to exactly side-on: a circle and two lines", sidev.copy(), k=1)
        a0, a1 = np.radians(65), np.radians(75)
        arc = m.Arc(radius=rr, start_angle=a0, angle=a1 - a0, color=Q("area"), stroke_width=12).shift(side_c)
        hb = m.Line(side_c + [rr, rr * np.sin(a0), 0], side_c + [rr, rr * np.sin(a1), 0], color=Q("squash"), stroke_width=14)
        tan = m.Line(side_c + rr * np.array([np.cos(1.22), np.sin(1.22), 0]) + 0.9 * np.array([-np.sin(1.22), np.cos(1.22), 0]),
                     side_c + rr * np.array([np.cos(1.22), np.sin(1.22), 0]) - 0.9 * np.array([-np.sin(1.22), np.cos(1.22), 0]),
                     color="#E9EEF5", stroke_width=3)
        self.board("B05.3", "push-in on the limb: tangent shows the tilt; long gold arc; short violet height",
                   sidev.copy(), tan, arc, hb, k=1)
        pushes = m.VGroup(*[arrow(side_c + rr * np.array([np.cos(a), np.sin(a), 0]), side_c + [rr, rr * np.sin(a), 0], Q("area"), 4)
                            for a in (a0, a1)])
        self.board("B05.4", "push arrows carry only the height onto the tube: '3× flatter'",
                   sidev.copy(), arc.copy(), hb.copy(), pushes, tag("3× flatter", Q("squash")).move_to(side_c + [0.6, rr + 0.9, 0]), k=1)
        cnt = m.VGroup(*[m.Text(f"{v}°  1.00 = 1.00", font=LOOK.font, weight=m.BOLD, font_size=26, color=Q("area"))
                         for v in (75, 60, 30, 0)]).arrange(m.DOWN, buff=0.12, aligned_edge=m.LEFT)
        cnt.move_to(C + [1.2, -2.3, 0])
        self.board("B05.5", "tags meet: 'same area'; back to 3/4: patches at 0/30/60/75° push out, counters equal",
                   globe2d(C + [0, 0.6, 0], 1.4, lat_c=25), tube2d(C + [0, 0.6, 0], 1.4, 2.8), cnt,
                   tag("same area", Q("area")).move_to(C + [0, 2.6, 0]), k=2)
        # S06
        lc6 = C + np.array([-0.9, 0.0, 0])
        gs = m.VGroup()
        for lat, lons in ((25.0, (66, 81, 96, 111, 126)), (0.0, (66, 81, 96, 111, 126)), (-25.0, (73.5, 88.5, 103.5, 118.5))):
            for lon in lons:
                for r in _rings("greenland", 10):
                    q = W.rotate_to(r, W.GREENLAND_C, (float(lon), lat))
                    x, y = W.lambert(q[:, 0], q[:, 1])
                    gs.add(m.Polygon(*np.c_[x + lc6[0], y + lc6[1], np.zeros_like(x)], fill_color=Q("greenland"),
                                     fill_opacity=0.9, stroke_width=1, stroke_color="#E8FBFF"))
        self.board("B06.1", "Lambert top-down: Africa beside 14 true-size Greenlands (count ticks); then pan north: shapes squashed",
                   map2d("lambert", lc6, MS, ("africa",), edge=Q("area"), dim=True), gs,
                   tag("14", Q("greenland"), 40).move_to(C + [1.9, 1.6, 0]))
        self.board("B06.2", "pull back: a Mercator sheet slides in above; both small, side by side (stacked)",
                   map2d("mercator", C + [0, 1.6, 0], 0.55, edge=Q("stretch")),
                   map2d("lambert", C + [0, -1.6, 0], 0.55, edge=Q("area")), k=1)
        # S07
        ball = m.Circle(radius=1.3, fill_color="#D9D2C3", fill_opacity=1, stroke_width=0).move_to(C + [0.4, -0.4, 0])
        can = tube2d(C + [0.4, -0.4, 0], 1.3, 2.6, 0.08)
        can[0].set_stroke("#C8A04A")
        bands = m.VGroup(m.Rectangle(width=2.6, height=0.35, fill_color=Q("area"), fill_opacity=0.45, stroke_color=Q("area"),
                                     stroke_width=3).move_to(C + [0.4, 0.2, 0]))
        self.board("B07.1", "tube → brass can, globe → plain ball; Fetti's Archimedes; bands match; Lambert card; can unrolls",
                   ball, can, bands, card("Archimedes", "Fetti, 1620"), k=1)
        self.board("B07.2", "Lambert's straight edges bend into Equal Earth's curves; Africa + Greenland pulse",
                   map2d("equal_earth", C + [0.2, -0.2, 0], 1.0, ("africa", "greenland"), edge=Q("area")), k=2)
        self.board("B07.3", "headline strip returns over Equal Earth; last 0.5 s morphs toward Mercator (loop to frame 0)",
                   map2d("equal_earth", C + [0.2, -0.2, 0], 1.0, ("africa", "greenland"), edge=Q("area")), strip(), k=1)
