"""The 2D layer (look A, paper): the grid city redrawn as a printed street map, from the SAME road
geometry as the 3D city (world/grid.py), so the top-down 3D view dissolves straight into it.

    cd videos/braess-long && PYTHONPATH=../.. <manimgx python> board/paper_map.py [names...]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD / "world"), str(VD), str(VD.parents[1])]

import manimgx as m
import numpy as np

import toy as grid
grid.HOME, grid.WORK, grid.PITCH, grid.STREET = grid.H, grid.W, grid.P, 2 * grid.HALF["minor"]
from kit import stills
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1280, 720
m.config.frame_height = 8.0
PA = LOOK.extra["paper"]
K = 8.0 / (2 * 50.0 * np.tan(np.radians(13.5)))  # screen units per world unit in lookdev's ld_topdown
FONT = "Noto Sans"


def to_screen(p, k=K, at=(0.0, 0.0)):
    return np.array([p[0] * k + at[0], p[1] * k + at[1], 0.0])


def paper():
    rng = np.random.default_rng(1)
    h, w = 360, 640
    img = np.ones((h, w, 4))
    img[..., :3] = np.array([244, 239, 228]) / 255
    img[..., :3] = np.clip(img[..., :3] + rng.normal(0, 0.018, (h, w))[..., None], 0, 1)
    yy, xx = np.mgrid[0:h, 0:w]
    img[..., :3] *= (1 - 0.10 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2))[..., None]
    im = m.ImageMobject((img * 255).astype(np.uint8))
    im.scale_to_fit_width(8.0 * 16 / 9 + 0.05)
    return im


def city_map(k=K, at=(0.0, 0.0), shortcut=True, dots="before"):
    g = m.VGroup()
    hb = (grid.PITCH - grid.STREET) / 2
    x0, x1, y0, y1 = -80, 80, -50, 50
    for cx in np.arange(x0 + grid.PITCH / 2 - 0.0, x1, grid.PITCH):
        for cy in np.arange(y0 + grid.PITCH / 2, y1, grid.PITCH):
            c = to_screen((cx + 0.0, cy + 0.0), k, at)
            if abs(c[0]) > 7.4 or abs(c[1]) > 4.3:
                continue
            g.add(m.Rectangle(width=2 * hb * k, height=2 * hb * k).move_to(c)
                  .set_fill(PA["block"], 1).set_stroke(PA["block_edge"], 1.2))
    lines = {}
    for name, col, w in (("express_top", PA["express"], 15), ("express_bot", PA["express"], 15),
                         ("narrow_top", PA["narrow"], 6), ("narrow_bot", PA["narrow"], 6), ("shortcut", PA["shortcut"], 10)):
        if name == "shortcut" and not shortcut:
            continue
        v = m.VMobject()
        v.set_points_as_corners([to_screen(p, k, at) for p in grid.ROADS[name].p[::3]] + [to_screen(grid.ROADS[name].p[-1], k, at)])
        v.set_stroke(col, w * k / K)
        lines[name] = v
        g.add(v)
    for p in (grid.HOME, grid.WORK):
        g.add(m.Dot(to_screen(p, k, at), radius=0.17 * k / K, color=PA["ink"]))
    for p in (grid.A, grid.B):
        g.add(m.Dot(to_screen(p, k, at), radius=0.08 * k / K, color=PA["ink"]))
    T = lambda s, c, fs: m.Text(s, font=FONT, font_size=fs * k / K, color=c, weight=m.BOLD)
    mid = lambda n, f=0.5: to_screen(grid.ROADS[n].at(grid.ROADS[n].length * f)[:2], k, at)
    num = "20" if dots == "before" else "40"
    g.add(T(num, PA["narrow"], 44).move_to(mid("narrow_top") + [0, 0.42 * k / K, 0]),
          T(num, PA["narrow"], 44).move_to(mid("narrow_bot") + [0, -0.42 * k / K, 0]),
          T("45", PA["express"], 44).move_to(mid("express_top", 0.45) + [0, 0.5 * k / K, 0]),
          T("45", PA["express"], 44).move_to(mid("express_bot", 0.55) + [0, -0.5 * k / K, 0]))
    if shortcut:
        g.add(T("0", PA["shortcut"], 38).move_to(mid("shortcut") + [0.42 * k / K, 0.12 * k / K, 0]))
    g.add(m.Text("home", font=FONT, font_size=max(28 * k / K, 34), color=PA["ink"], weight=m.BOLD).next_to(to_screen(grid.HOME, k, at), m.UP, buff=0.25 * k / K),
          m.Text("work", font=FONT, font_size=max(28 * k / K, 34), color=PA["ink"], weight=m.BOLD).next_to(to_screen(grid.WORK, k, at), m.DOWN, buff=0.25 * k / K))
    ink = PA["ink"]
    if dots == "before":
        for n, cnt in (("narrow_top", 7), ("narrow_bot", 7), ("express_top", 7), ("express_bot", 7)):
            for f in np.linspace(0.12, 0.88, cnt):
                g.add(m.Dot(mid(n, f), radius=0.06 * k / K, color=ink))
    else:
        for n, cnt in (("narrow_top", 13), ("narrow_bot", 13), ("shortcut", 3)):
            for f in np.linspace(0.08, 0.92, cnt):
                g.add(m.Dot(mid(n, f), radius=0.06 * k / K, color=ink))
    return g


def sums(rows, x0=4.2):
    T = lambda s, c, fs: m.Text(s, font=FONT, font_size=fs, color=c, weight=m.BOLD)
    out = m.VGroup()
    y = 1.0
    for label, parts, total in rows:
        row = m.VGroup(*[T(s, c, 46) for s, c in parts], T("=", PA["muted"], 46), T(total, PA["ink"], 54)).arrange(m.RIGHT, buff=0.18)
        row.move_to([x0, y, 0])
        out.add(row, m.Text(label, font=FONT, font_size=30, color="#5A544A").next_to(row, m.UP, buff=0.2).align_to(row, m.LEFT))
        y -= 1.9
    out.add(m.Line([x0 - 2.0, 0.05, 0], [x0 + 2.0, 0.05, 0]).set_stroke(PA["muted"], 2, opacity=0.6))
    return out


def handover(scene):  # B02.5: the same frame as the 3D top-down, now printed
    scene.add(paper(), city_map())


def sums_after(scene):  # B03.7: map pulled back to the left, the two sums at right
    scene.add(paper(), city_map(k=K * 0.6, at=(-2.75, 0.0), dots="after"),
              sums([("before", [("20", PA["narrow"]), ("+", PA["muted"]), ("45", PA["express"])], "65"),
                    ("with the shortcut", [("40", PA["narrow"]), ("+", PA["muted"]), ("0", PA["shortcut"]), ("+", PA["muted"]),
                                           ("40", PA["narrow"])], "80")]))


SHOTS = {"pm_handover": handover, "pm_sums_after": sums_after}



# ── Gate C hero stills on paper ──────────────────────────────────────────────────────────
def hero_s02(scene):  # B02.6: split evenly, 20 + 45 = 65 for both ways
    scene.add(paper(), city_map(k=K * 0.6, at=(-2.75, 0.0), shortcut=False, dots="before"),
              sums([("top way", [("20", PA["narrow"]), ("+", PA["muted"]), ("45", PA["express"])], "65"),
                    ("bottom way", [("45", PA["express"]), ("+", PA["muted"]), ("20", PA["narrow"])], "65")]))


def hero_s04(scene):  # B04.2: you go back alone: 40 + 45 = 85, worse than everyone's 80
    k, at = K * 0.6, (-2.75, 0.0)
    g = city_map(k=k, at=at, dots="after")
    r = grid.ROADS["express_top"]
    you = to_screen(r.at(r.length * 0.62)[:2], k, at)
    ring = m.Circle(radius=0.2).move_to(you).set_stroke(PA["jam"], 4)
    dot = m.Dot(you, radius=0.11, color="#FFFFFF").set_stroke(PA["ink"], 2.5)
    s = sums([("everyone", [("40", PA["narrow"]), ("+", PA["muted"]), ("0", PA["shortcut"]), ("+", PA["muted"]), ("40", PA["narrow"])], "80"),
              ("you, going back", [("40", PA["narrow"]), ("+", PA["muted"]), ("45", PA["express"])], "85")])
    s[2][-1].set_color(PA["jam"])  # the 85 in red
    scene.add(paper(), g, ring, dot, s)


def hero_s08(scene):  # B08.3: how bad can it get: never more than a third slower; we are at 80
    T = lambda s_, c, fs: m.Text(s_, font=FONT, font_size=fs, color=c, weight=m.BOLD)
    x0, x1, y = -5.6, 5.6, -0.3
    lo, hi = 60.0, 90.0
    X_ = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)
    g = m.VGroup(m.Line([x0, y, 0], [x1, y, 0]).set_stroke(PA["ink"], 3))
    for v in range(60, 91, 5):
        g.add(m.Line([X_(v), y - 0.12, 0], [X_(v), y + 0.12, 0]).set_stroke(PA["ink"], 2),
              m.Text(str(v), font=FONT, font_size=24, color=PA["muted"]).move_to([X_(v), y - 0.45, 0]))
    cap = 65 * 4 / 3
    band = m.Rectangle(width=X_(cap) - X_(65), height=0.5).move_to([(X_(65) + X_(cap)) / 2, y + 0.42, 0])
    band.set_fill(PA["jam"], 0.16).set_stroke(PA["jam"], 2)
    g.add(band, m.Line([X_(cap), y - 0.2, 0], [X_(cap), y + 2.5, 0]).set_stroke(PA["jam"], 4),
          T("65", PA["ink"], 52).move_to([X_(65), y + 1.0, 0]),
          m.Text("never past here: a third slower", font=FONT, font_size=26, color=PA["jam"]).move_to([X_(cap), y + 2.8, 0], aligned_edge=m.RIGHT),
          m.Triangle().scale(0.16).rotate(np.pi).move_to([X_(80), y + 0.85, 0]).set_fill(PA["narrow"], 1).set_stroke(width=0),
          T("80", PA["narrow"], 52).move_to([X_(80), y + 1.4, 0]),
          m.Text("our town", font=FONT, font_size=24, color=PA["muted"]).move_to([X_(80), y + 1.95, 0]),
          m.Text("trip minutes, drivers choosing for themselves", font=FONT, font_size=24, color=PA["muted"]).move_to([0, y - 1.1, 0]))
    scene.add(paper(), g)


SHOTS.update({"hero_s02": hero_s02, "hero_s04": hero_s04, "hero_s08": hero_s08})


def _car_glyph(color):
    """A little inked car seen from the side, as a map symbol."""
    return m.VGroup(m.RoundedRectangle(width=0.46, height=0.17, corner_radius=0.06).set_fill(color, 1).set_stroke(width=0),
                    m.RoundedRectangle(width=0.26, height=0.13, corner_radius=0.05).set_fill(color, 1).set_stroke(width=0).shift(m.UP * 0.12),
                    m.Dot(radius=0.05, color=color).shift(m.LEFT * 0.14 + m.DOWN * 0.1),
                    m.Dot(radius=0.05, color=color).shift(m.RIGHT * 0.14 + m.DOWN * 0.1))


def hero_s04b(scene):  # B04.4: Nash equilibrium on the paper: 20 inked drivers at 80, one tries the top way (85)
    T = lambda s_, c, fs: m.Text(s_, font=FONT, font_size=fs, color=c, weight=m.BOLD)
    k, at = K * 0.5, (3.0, -0.4)
    g = m.VGroup(city_map(k=k, at=at, dots="after"))
    head = T("NASH EQUILIBRIUM", PA["ink"], 40)
    head.move_to([-3.7, 3.15, 0])
    g.add(head, m.Line(head.get_corner(m.DL) + m.DOWN * 0.12, head.get_corner(m.DR) + m.DOWN * 0.12).set_stroke(PA["ink"], 2.5),
          m.Text("nobody gains by changing alone", font=FONT, font_size=26, color="#5A544A").next_to(head, m.DOWN, buff=0.35))
    trying = 4
    slot = None
    for i in range(20):
        r, c = divmod(i, 5)
        x, y = -6.1 + c * 1.2, 1.25 - r * 1.05
        if i == trying:
            slot = np.array([x, y, 0])
            g.add(m.DashedVMobject(_car_glyph(PA["muted"])[0].copy().move_to([x, y + 0.08, 0]), num_dashes=10).set_stroke(PA["muted"], 1.5))
            continue
        g.add(_car_glyph(PA["ink"]).move_to([x, y + 0.08, 0]),
              m.Text("80", font=FONT, font_size=26, color=PA["ink"], weight=m.BOLD).move_to([x, y - 0.3, 0]))
    r = grid.ROADS["express_top"]
    you = to_screen(r.at(r.length * 0.3)[:2], k, at)
    g.add(_car_glyph(PA["jam"]).move_to(you + [0, 0.35, 0]),
          T("85", PA["jam"], 38).move_to(you + [0, 0.85, 0]))
    path = m.ArcBetweenPoints(slot + [0.15, 0.4, 0], you + [-0.35, 0.45, 0], angle=-0.5).set_stroke(PA["ink"], 2.5)
    g.add(m.DashedVMobject(path, num_dashes=22), m.ArrowTriangleFilledTip(color=PA["ink"]).scale(0.6).rotate(-0.25).move_to(you + [-0.38, 0.45, 0]))
    scene.add(paper(), g)


SHOTS.update({"hero_s04b": hero_s04b})


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHOTS):
        class Still(m.Scene):
            def construct(self, n=n):
                SHOTS[n](self)
                self.wait(0.1)
        stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{n}.png")
        print(n)
