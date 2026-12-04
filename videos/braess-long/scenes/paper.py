"""The 2D layer (look A, paper), drawn in 'paper units' = world x K, so the straight-down 3D view
(eye (0, -0.01, 50), fov 27) and the map line up pixel for pixel (board/paper_map.py, approved).
Everything here is pinned to the frame; a View moves the whole sheet like a camera would."""

import manimgx as m
import numpy as np

import toy
from look import LOOK

PA = LOOK.extra["paper"]
K = 8.0 / (2 * 50.0 * np.tan(np.radians(13.5)))  # paper units per world unit
FONT = "Noto Sans"


def P(p):
    return np.array([p[0] * K, p[1] * K, 0.0])


def T(s, c, fs, bold=True):
    return m.Text(s, font=FONT, font_size=fs, color=c, weight=m.BOLD if bold else m.NORMAL)


def sheet(w=34.0, h=16.5, cx=2.0):
    """Warm paper with 2 % grain and a soft vignette, bigger than the frame so pulls never show
    an edge."""
    rng = np.random.default_rng(1)
    H, W = 560, int(560 * w / h)
    img = np.ones((H, W, 4))
    img[..., :3] = np.array([244, 239, 228]) / 255
    img[..., :3] = np.clip(img[..., :3] + rng.normal(0, 0.018, (H, W))[..., None], 0, 1)
    yy, xx = np.mgrid[0:H, 0:W]
    img[..., :3] *= (1 - 0.06 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2))[..., None]
    im = m.ImageMobject((img * 255).astype(np.uint8))
    im.scale_to_fit_width(w)
    return im.move_to([cx, 0.0, 0.0])


def blocks(x0=-13.0, x1=17.0, yr=7.6):
    g = m.VGroup()
    hb = (toy.P - 2 * toy.HALF["minor"]) / 2
    for cx in np.arange(-80 + toy.P / 2, 120, toy.P):
        for cy in np.arange(-50 + toy.P / 2, 50, toy.P):
            c = P((cx, cy))
            if not x0 < c[0] < x1 or abs(c[1]) > yr:
                continue
            g.add(m.Rectangle(width=2 * hb * K, height=2 * hb * K).move_to(c)
                  .set_fill(PA["block"], 1).set_stroke(PA["block_edge"], 1.2))
    return g


def road_line(name, width=None, color=None):
    col = color or {"narrow": PA["narrow"], "express": PA["express"], "shortcut": PA["shortcut"]}[toy.ROADS[name].kind]
    w = width or {"narrow": 6, "express": 15, "shortcut": 10}[toy.ROADS[name].kind]
    v = m.VMobject()
    pts = toy.ROADS[name].p
    v.set_points_as_corners([P(p) for p in pts[::3]] + [P(pts[-1])])
    v.set_stroke(col, w)
    return v


def mid(name, f=0.5, off=(0.0, 0.0)):
    r = toy.ROADS[name]
    return P(r.at(r.length * f)[:2]) + np.array([off[0], off[1], 0.0])


NUM_AT = {"narrow_top": ("narrow_top", 0.5, (0, 0.42)), "narrow_bot": ("narrow_bot", 0.5, (0, -0.42)),
          "express_top": ("express_top", 0.45, (0, 0.5)), "express_bot": ("express_bot", 0.55, (0, -0.5))}


def number(name, value):
    n, f, off = NUM_AT[name]
    col = PA["narrow"] if "narrow" in name else PA["express"]
    return T(str(value), col, 44).move_to(mid(n, f, off))


def town(x1=17.0):
    """The static map of the town before the shortcut, without its printed numbers."""
    g = m.VGroup(blocks(x1=x1))
    for n in ("express_top", "express_bot", "narrow_top", "narrow_bot"):
        g.add(road_line(n))
    for p in (toy.H, toy.W):
        g.add(m.Dot(P(p), radius=0.17, color=PA["ink"]))
    for p in (toy.A, toy.B):
        g.add(m.Dot(P(p), radius=0.08, color=PA["ink"]))
    g.add(T("home", PA["ink"], 34).next_to(P(toy.H), m.UP, buff=0.25),
          T("work", PA["ink"], 34).next_to(P(toy.W), m.DOWN, buff=0.25))
    return g


# ── printed glyphs on the narrow line (B02.5) ─────────────────────────────────────────
def bridge(at):
    ink = PA["ink"]
    deck = m.Line(at + [-0.45, 0.06, 0], at + [0.45, 0.06, 0]).set_stroke(ink, 4)
    arch = m.ArcBetweenPoints(at + [-0.42, -0.02, 0], at + [0.42, -0.02, 0], angle=-np.pi * 0.8).set_stroke(ink, 4)
    arch.shift([0, -0.02, 0])
    legs = m.VGroup(*[m.Line(at + [x, 0.06, 0], at + [x, -0.3, 0]).set_stroke(ink, 2.5) for x in (-0.2, 0.0, 0.2)])
    water = m.VGroup(*[m.Line(at + [x - 0.12, -0.42, 0], at + [x + 0.12, -0.42, 0]).set_stroke("#6F93B8", 3)
                       for x in (-0.3, 0.05, 0.38)])
    return m.VGroup(water, arch, legs, deck)


def tunnel(at):
    ink = PA["ink"]
    hill = m.ArcBetweenPoints(at + [-0.6, -0.05, 0], at + [0.6, -0.05, 0], angle=-np.pi * 0.85)
    hill.set_fill("#B9C79A", 1).set_stroke(ink, 3)
    mouth = m.ArcBetweenPoints(at + [-0.2, 0.0, 0], at + [0.2, 0.0, 0], angle=-np.pi)
    mouth.add_line_to(at + [-0.2, 0.0, 0])
    mouth.set_fill(PA["ink"], 1).set_stroke(ink, 2)
    return m.VGroup(hill, mouth)


def lights(at, red=True):
    ink = PA["ink"]
    box = m.RoundedRectangle(width=0.22, height=0.56, corner_radius=0.06).move_to(at + [0, 0.42, 0])
    box.set_fill(ink, 1).set_stroke(ink, 2)
    pole = m.Line(at + [0, 0.14, 0], at + [0, -0.02, 0]).set_stroke(ink, 3)
    cross_st = m.Line(at + [0.0, -0.45, 0], at + [0.0, 0.0, 0]).set_stroke(PA["muted"], 5)
    lamps = m.VGroup(*[m.Dot(at + [0, 0.42 + dy, 0], radius=0.065,
                             color=(c if (i == 0 and red) or (i == 2 and not red) else "#4A4640"))
                       for i, (dy, c) in enumerate(((0.16, "#E0473A"), (0.0, "#E8B53A"), (-0.16, "#3FB36A")))])
    return m.VGroup(cross_st, pole, box, lamps)


class View:
    """The 2D camera: screen = paper x z + off. Static groups are re-scaled in place by the
    change each frame; placed items are moved to their paper spot."""

    def __init__(self):
        self.z, self.off = 1.0, np.zeros(3)
        self.static = []

    def watch(self, *mobs):
        self.static.extend(mobs)

    def set(self, z, off):
        off = np.array([off[0], off[1], 0.0])
        if abs(z - self.z) < 1e-9 and np.allclose(off, self.off):
            return
        for mob in self.static:
            mob.shift(-self.off).scale(z / self.z, about_point=m.ORIGIN).shift(off)
        self.z, self.off = z, off

    def to(self, p):
        return np.asarray(p, float) * self.z + self.off

    def put(self, mob, p, k=1.0):
        """Place a cached mob (built at scale 1) at paper point p, sized k x the view's zoom."""
        want = self.z * k
        have = getattr(mob, "_vz", 1.0)
        if abs(want - have) > 1e-6:
            mob.scale(want / have)
            mob._vz = want
        mob.move_to(self.to(p))
        return mob
