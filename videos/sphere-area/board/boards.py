"""Low-fi 9:16 boards, one per beat, drawn on the real layout grid (Gate C).
Schematic 2D: the can as a rectangle with elliptical rims, the ball as a circle, bands as
strips. The caption chunk is the real caption style; UI zones are drawn over each board.

    python -m manimgx inspect videos/sphere-area/board/boards.py Boards -o videos/sphere-area/board/frames/boards.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

from kit import captions, layout, script
from look import LOOK

if m.config.pixel_width > m.config.pixel_height or m.config.pixel_width == 1920:  # not set by kit.short.configure
    m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background

S = script.parse(HERE.parent / "script" / "script.md")
C = layout.STAGE_CORE.center
R = 1.75  # schematic radius
GOLD, TEAL, CORAL, CREAM, MUTED = LOOK.q("ball_area"), LOOK.q("can_area"), LOOK.q("factor"), LOOK.highlight, LOOK.muted
FS = LOOK.type_scale


def can(dim=False, side=False):
    op = 0.35 if dim else 1
    w, h = 2 * R * 1.03, 2 * R
    body = m.Rectangle(width=w, height=h, stroke_color="#BDEFF5", stroke_width=3, stroke_opacity=0.7 * op,
                       fill_color=TEAL if side else "#BDEFF5", fill_opacity=(0.35 if side else 0.06) * op)
    top = m.Ellipse(width=w, height=0.5, stroke_color="#D7FBFF", stroke_width=3, stroke_opacity=op).move_to(body.get_top())
    bot = m.Ellipse(width=w, height=0.5, stroke_color="#D7FBFF", stroke_width=2, stroke_opacity=0.6 * op).move_to(body.get_bottom())
    return m.VGroup(body, top, bot).move_to(C)


def ball(dim=False, y=0.0):
    op = 0.35 if dim else 1
    return m.Circle(radius=R, fill_color=LOOK.extra["gold"]["color"], fill_opacity=0.9 * op,
                    stroke_color=GOLD, stroke_width=2, stroke_opacity=op).move_to(C + y * m.UP)


def bands(z0, z1, can_on=True, ball_on=True):
    g = m.VGroup()
    if ball_on:
        def x(z):
            return R * np.sqrt(max(1 - (z / R) ** 2, 0))
        pts = [C + [-x(z0), z0, 0], C + [x(z0), z0, 0], C + [x(z1), z1, 0], C + [-x(z1), z1, 0]]
        g.add(m.Polygon(*pts, fill_color="#FFD45C", fill_opacity=1, stroke_width=0))
    if can_on:
        w = 2 * R * 1.03
        g.add(m.Rectangle(width=w, height=z1 - z0, fill_color=TEAL, fill_opacity=0.25, stroke_color=TEAL,
                          stroke_width=4).move_to(C + [0, (z0 + z1) / 2, 0]))
    return g


def planes(z0, z1):
    return m.VGroup(*[m.Line(C + [-R * 1.6, z, 0], C + [R * 1.6, z, 0], color="#E6EDF3", stroke_width=3,
                             stroke_opacity=0.8) for z in (z0, z1)])


def formula(tex=r"4\pi r^2", color=CREAM, dim=False):
    f = m.MathTex(tex, font_size=FS["formula"], color=color)
    if dim:
        f.set_opacity(0.4)
    return layout.place(f, "TOP")


def counters(a=r"2\pi r h", b=r"2\pi r h"):
    g = m.MathTex(a, "=", b, font_size=FS["label"], color=CREAM)
    g[0].set_color(GOLD)
    g[2].set_color(TEAL)
    x0, y0, x1, y1 = layout.STAGE.units
    return g.move_to([C[0], y0 + 0.42, 0])


def arrow(a, b, color=CREAM):
    return m.Arrow(a, b, color=color, stroke_width=6, buff=0, max_tip_length_to_length_ratio=0.25)


def caption(beat_id, k=0):
    words = S.beats[beat_id].text.split()
    chunk = [w for w in captions.chunks([type("W", (), {"text": t}) for t in words], LOOK.captions)][k]
    return captions.chunk_mobject([w.text for w in chunk], 0, LOOK.captions)


def tag(beat_id, note):
    t = m.Text(f"{beat_id}  {note}", font=LOOK.font, font_size=30, color="#9AA4B2")
    t.to_edge(m.UP, buff=0.3)
    if t.width > 7.6:
        t.scale_to_fit_width(7.6)
    return t


def cross_section(theta=58):
    """Side view: circle in its square, a band at latitude theta (degrees)."""
    th = np.radians(theta)
    dth = np.radians(7)
    g = m.VGroup()
    g.add(m.Circle(radius=R, stroke_color=GOLD, stroke_width=4).move_to(C))
    g.add(m.Rectangle(width=2 * R, height=2 * R, stroke_color="#BDEFF5", stroke_width=3).move_to(C))
    a = m.Arc(radius=R, start_angle=th - dth, angle=2 * dth, color="#FFD45C", stroke_width=12).shift(C)
    a2 = m.Arc(radius=R, start_angle=np.pi - th - dth, angle=2 * dth, color="#FFD45C", stroke_width=12).shift(C)
    zlo, zhi = R * np.sin(th - dth), R * np.sin(th + dth)
    s1 = m.Line(C + [R, zlo, 0], C + [R, zhi, 0], color=TEAL, stroke_width=12)
    s2 = m.Line(C + [-R, zlo, 0], C + [-R, zhi, 0], color=TEAL, stroke_width=12)
    g.add(a, a2, s1, s2)
    zm = R * np.sin(th)
    rad = arrow(C + [0, zm, 0], C + [R * np.cos(th), zm, 0], CORAL)
    full = m.DashedLine(C + [0, zm, 0], C + [R, zm, 0], color=MUTED, stroke_width=3)
    g.add(full, rad)
    return g, th


class Boards(m.Scene):
    def board(self, beat, note, *mobs):
        self.clear()
        self.add(*mobs, caption(beat), tag(beat, note), layout.overlay(regions=False))
        self.wait(0.5)

    def construct(self) -> None:
        f = formula()
        self.board("B01.1", "ball already falling at frame 0; can side tints",
                   can(side=True), ball(y=R * 1.25), arrow(C + [R * 1.35, R * 1.9, 0], C + [R * 1.35, R * 0.7, 0]))
        self.board("B01.2", "'Exactly': skin + side flash together; formula writes",
                   can(side=True), ball(), f)
        self.board("B01.3", "focus: ball, then can (other dims)", can(dim=True), ball(), formula())
        self.board("B02.1", "two cut planes slide in from the left",
                   can(), ball(), planes(0.15 * R, 0.45 * R), formula(dim=True),
                   arrow(C + [-R * 1.95, 0.3 * R, 0], C + [-R * 1.6, 0.3 * R, 0]))
        self.board("B02.2", "bands light together; counters tick equal",
                   can(), ball(), bands(0.15 * R, 0.45 * R), planes(0.15 * R, 0.45 * R), counters())
        self.board("B02.3", "planes glide down; still equal",
                   can(), ball(), bands(-0.6 * R, -0.3 * R), planes(-0.6 * R, -0.3 * R), counters())
        self.board("B02.4", "near the top: thin ring vs full band",
                   can(), ball(), bands(0.7 * R, 0.95 * R), planes(0.7 * R, 0.95 * R), counters())
        cs, th = cross_section()
        notes = m.VGroup(m.Text("circle: shorter", font=LOOK.font, font_size=FS["small"], color=CORAL),
                         m.Text("band: tilted, so wider", font=LOOK.font, font_size=FS["small"], color=CORAL)
                         ).arrange(m.DOWN, buff=0.15).next_to(cs, m.DOWN, buff=0.3)
        self.board("B03.1", "camera turns side-on; cross-section", cs, notes)
        cs2, _ = cross_section()
        lab1 = m.MathTex(r"\times\cos\theta", font_size=FS["label"], color=CORAL)
        lab2 = m.MathTex(r"\div\cos\theta", font_size=FS["label"], color=CORAL)
        labs = m.VGroup(lab1, lab2).arrange(m.RIGHT, buff=0.6).next_to(cs2, m.DOWN, buff=0.3)
        self.board("B03.2", "labels slide together and cancel", cs2, labs)
        stack = m.VGroup(*[bands(z, z + 0.18 * R, ball_on=True) for z in np.arange(-R, R - 0.1, 0.25 * R)])
        self.board("B04.1", "bands sweep bottom to top; side fills teal", can(side=True), ball(), stack, formula())
        w = 4.8
        rect = m.Rectangle(width=w, height=w / np.pi, fill_color=TEAL, fill_opacity=0.45, stroke_color=TEAL,
                           stroke_width=4).move_to(C + 0.6 * m.RIGHT)
        b1 = m.Brace(rect, m.DOWN, color=CREAM)
        b2 = m.Brace(rect, m.LEFT, color=CREAM)
        l1 = m.MathTex(r"2\pi r", font_size=FS["label"], color=CREAM).next_to(b1, m.DOWN)
        l2 = m.MathTex(r"2r", font_size=FS["label"], color=CREAM).next_to(b2, m.LEFT)
        self.board("B04.2", "side unrolls into a rectangle; braces", ball(dim=True).scale(0.5).move_to(C + [0, 2.3, 0]),
                   rect, b1, b2, l1, l2)
        eq = m.MathTex(r"2\pi r \times 2r = 4\pi r^2", font_size=FS["label"] * 1.25, color=CREAM)
        eq.next_to(rect, m.DOWN, buff=0.5)
        self.board("B04.3", "labels fly into the product; morphs to 4πr²", rect.copy(), formula(), eq)
        self.board("B05.1", "side rolls back; ball drops in = frame 0 (loop)",
                   can(), ball(y=R * 1.25), arrow(C + [R * 1.35, R * 1.9, 0], C + [R * 1.35, R * 0.7, 0]))
