"""Low-fi 9:16 boards, one per beat, on the real layout grid (Gate C). Schematic 2D in the look's
colours: the orchard (sky, hills, tree, apple, Moon disc), space (Earth, mountain, orbit, Moon) and
the S04 split. Real caption chunks, safe zones on top. The look itself is in the hero stills
(lookdev.py); these check layout, focus and timing. `HOLDS` reads the script's NOTE: HOLD marks.

    python -m manimgx inspect videos/newton-moon/board/boards.py Boards -o videos/newton-moon/board/frames/boards.png
"""

import re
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

SCRIPT_MD = HERE.parent / "script" / "script.md"
S = script.parse(SCRIPT_MD)
C = layout.STAGE_CORE.center
Q = LOOK.q
O = LOOK.extra["orchard"]
FW, FH = 8.0, 14.22


def _holds():
    out, cur = {}, None
    for line in SCRIPT_MD.read_text(encoding="utf-8").splitlines():
        if mt := re.match(r"###\s+(B\d+\.\d+)", line):
            cur = mt.group(1)
        elif cur and (mt := re.match(r"NOTE:\s*HOLD\s+([\d.]+)", line.strip())):
            out[cur] = float(mt.group(1))
    return out


HOLDS = _holds()


# ── pieces ───────────────────────────────────────────────────────────────────────────────
def sky(top=O["sky"]["zenith"], bottom=O["sky"]["horizon"], horizon=-1.0):
    r = m.Rectangle(width=FW, height=FH / 2 - horizon, stroke_width=0, fill_opacity=1)
    r.set_fill(color=[bottom, top]).align_to(m.UP * FH / 2, m.UP)
    return r


def ground(horizon=-1.0):
    g = m.Rectangle(width=FW, height=FH / 2 + horizon, stroke_width=0, fill_color=O["grass"], fill_opacity=1)
    hill = m.VMobject(stroke_width=0, fill_color=O["hills"], fill_opacity=1)
    xs = np.linspace(-FW / 2, FW / 2, 40)
    pts = [[x, horizon + 0.35 + 0.25 * np.sin(1.3 * x + 0.5), 0] for x in xs] + [[FW / 2, horizon, 0], [-FW / 2, horizon, 0]]
    hill.set_points_as_corners(pts + [pts[0]])
    return m.VGroup(g.align_to(m.DOWN * FH / 2, m.DOWN), hill)


def moon(center, r=0.55, color=Q("moon")):
    return m.VGroup(m.Circle(radius=r * 1.9, stroke_width=0, fill_color=O["sky"]["moonglow"], fill_opacity=0.18),
                    m.Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=1)).move_to(center)


def tree(base, s=1.0):
    trunk = m.Polygon(base + [-0.12 * s, 0, 0], base + [0.12 * s, 0, 0], base + [0.07 * s, 1.5 * s, 0], base + [-0.07 * s, 1.5 * s, 0],
                      stroke_width=0, fill_color=O["bark"], fill_opacity=1)
    blobs = m.VGroup()
    rng = np.random.default_rng(3)
    for k in range(9):
        off = np.array([rng.uniform(-1.0, 1.0) * s, (1.9 + rng.uniform(-0.4, 0.6)) * s, 0])
        blobs.add(m.Circle(radius=rng.uniform(0.45, 0.65) * s, stroke_width=0, fill_color=O["leaf"] if k % 2 else O["leaf_lit"],
                           fill_opacity=1).move_to(base + off))
    return m.VGroup(trunk, blobs)


def apple(center, r=0.09):
    return m.Circle(radius=r, stroke_width=0, fill_color=Q("apple"), fill_opacity=1).move_to(center)


def line(a, b, color, w=6, dashed=False, opacity=1.0):
    ln = m.Line(np.array(a, float), np.array(b, float), color=color, stroke_width=w, stroke_opacity=opacity)
    return m.DashedLine(np.array(a, float), np.array(b, float), color=color, stroke_width=w, dash_length=0.18) if dashed else ln


def arrow(a, b, color, w=7):
    return m.Arrow(np.array(a, float), np.array(b, float), color=color, stroke_width=w, buff=0, max_tip_length_to_length_ratio=0.25)


def stars(n=60, seed=1, ymin=-1.0):
    rng = np.random.default_rng(seed)
    return m.VGroup(*[m.Dot(radius=rng.uniform(0.01, 0.025), color="#DDE6FF").move_to(
        [rng.uniform(-3.9, 3.9), rng.uniform(ymin, 7.0), 0]) for _ in range(n)])


def space_bg():
    return m.VGroup(m.Rectangle(width=FW, height=FH, stroke_width=0, fill_color="#03050C", fill_opacity=1),
                    stars(110, 5, -7.0))


def earth(center, r):
    c = np.array(center, float)
    g = m.VGroup(m.Circle(radius=r * 1.04, stroke_width=0, fill_color="#6FB7FF", fill_opacity=0.25).move_to(c),
                 m.Circle(radius=r, stroke_width=0, fill_color="#0E3B73", fill_opacity=1).move_to(c))
    for a, s in ((0.6, 0.45), (2.2, 0.35), (4.0, 0.5)):
        g.add(m.Ellipse(width=s * r, height=s * r * 0.7, stroke_width=0, fill_color="#5E8C4A", fill_opacity=1)
              .move_to(c + 0.55 * r * np.array([np.cos(a), np.sin(a), 0])))
    return g


def mountain(center, r, h=0.5):
    top = np.array(center) + [0, r + h, 0]
    return m.Polygon(np.array(center) + [-0.35, r - 0.05, 0], np.array(center) + [0.35, r - 0.05, 0], top,
                     stroke_width=0, fill_color="#9A8E7E", fill_opacity=1), top


def throw(center, r, h, v):
    """2D version of world.throw_path (same physics), screen plane."""
    p = np.array([0.0, r + h]); GM = 1.0
    vel = np.array([v * np.sqrt(GM / (r + h)), 0.0])
    T = 2 * np.pi * np.sqrt((r + h) ** 3 / GM); dt = T / 700
    pts = [p.copy()]; ang = 0
    for _ in range(700):
        a = -GM * p / np.linalg.norm(p) ** 3
        vel = vel + a * dt; pn = p + vel * dt
        ang += abs(np.arctan2(pn[0], pn[1]) - np.arctan2(p[0], p[1])) % (2 * np.pi)
        p = pn; pts.append(p.copy())
        if np.linalg.norm(p) < r or ang > 2 * np.pi:
            break
    P = np.c_[np.array(pts), np.zeros(len(pts))] + np.array(center)
    return m.VMobject(stroke_color=Q("path"), stroke_width=6).set_points_smoothly(P[::6])


def letter(text, color, size=48):
    L = LOOK.extra["lettering"]
    t = m.Text(text, font=L["font"], weight=m.BOLD, font_size=size, color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


def caption(beat_id, k=0):
    words = [type("W", (), {"text": t}) for t in S.beats[beat_id].text.split()]
    chunks = captions.chunks(words, LOOK.captions)
    return captions.chunk_mobject([w.text for w in chunks[min(k, len(chunks) - 1)]], None, LOOK.captions)


def note(beat_id, txt):
    hold = f"  [HOLD {HOLDS[beat_id]}s]" if beat_id in HOLDS else ""
    t = m.Text(f"{beat_id}{hold}  {txt}", font="Bahnschrift", font_size=24, color="#9AA4B2")
    t.to_edge(m.UP, buff=0.25)
    if t.width > 7.6:
        t.scale_to_fit_width(7.6)
    return t


# ── the boards ───────────────────────────────────────────────────────────────────────────
class Boards(m.Scene):
    def board(self, beat, txt, *mobs, k=0):
        self.clear()
        self.add(*mobs, caption(beat, k), note(beat, txt), layout.overlay(regions=False))
        self.wait(0.5)

    def construct(self) -> None:
        hz = -1.0
        orch = lambda: m.VGroup(sky(horizon=hz), stars(50, 2, hz + 0.5), ground(hz))
        tb = C + np.array([-0.6, hz - 0.6, 0])  # tree base
        ap = tb + np.array([0.75, 1.55, 0])  # hero apple on its branch
        grass = np.array([ap[0], tb[1] + 0.05, 0])
        mo = C + np.array([-0.3, 4.6, 0])
        # S01
        self.board("B01.1", "frame 0: night orchard, apple already mid-fall, lands on 'century'",
                   orch(), moon(mo), tree(tb), apple(ap + [0, -0.8, 0]), line(ap, ap + [0, -0.7, 0], Q("path"), 4, opacity=0.6))
        self.board("B01.2", "fall line glows; camera tilts/rises from apple to the Moon (HOLD: settles on Moon)",
                   orch(), moon(mo), tree(tb), apple(grass), line(ap, grass, Q("path"), 5),
                   arrow(grass + [0, 2.6, 0], mo + [0, -0.8, 0], LOOK.highlight, 4), k=1)
        # S02
        pic = m.ImageMobject(str(HERE.parent / "assets" / "media" / "portrait" / "kneller_newton_1689.jpg"))
        pic.height = 2.4
        frame = m.Rectangle(width=pic.width + 0.12, height=pic.height + 0.12, stroke_color="#C9A96E", stroke_width=6)
        portrait = m.Group(pic, frame).move_to(C + np.array([1.4, 2.5, 0]))
        self.board("B02.1", "dusk farm; framed Kneller portrait fades in; cut to an apple dropping",
                   orch(), moon(mo), tree(tb), apple(ap + [0, -0.6, 0]), portrait, k=0)
        head = m.VGroup(m.Circle(radius=0.55, stroke_width=0, fill_color="#C9B8A6", fill_opacity=1).move_to(C + [0, 0.2, 0]),
                        apple(C + [0.1, 0.95, 0], 0.2))
        strike = line(C + [-1.0, -0.6, 0], C + [1.0, 1.4, 0], Q("whatif"), 10)
        self.board("B02.2", "cartoon apple bonks a head; freeze; magenta strike-through", orch(), tree(tb), head, strike)
        tb2 = C + np.array([0.0, -4.3, 0])
        ap2 = tb2 + np.array([0.75, 1.55, 0])
        mo2 = C + np.array([-0.5, 4.2, 0])
        self.board("B02.3", "pull arrow on the apple; camera climbs: treetop? clouds? Moon? (HOLD: Moon fills frame)",
                   sky(horizon=-6), stars(70, 3, -4), tree(tb2), apple(ap2), line(ap2, tb2 + [0.4, 3.0, 0], Q("pull"), 6),
                   line(tb2 + [0.4, 3.0, 0], mo2 + [0, -0.6, 0], Q("pull"), 6, dashed=True), moon(mo2, 0.75), k=2)
        # S03
        ec, er = C + np.array([0.1, -2.4, 0]), 1.6
        mt, top = mountain(ec, er)
        mo3 = C + np.array([-2.2, 4.8, 0])
        self.board("B03.1", "pull back from the Moon: Earth below, Moon above; Moon twitches down, stops (HOLD)",
                   space_bg(), earth(ec, er), moon(mo3, 0.4), arrow(mo3 + [0, -0.5, 0], mo3 + [0, -1.3, 0], Q("pull"), 5))
        gun = m.VGroup(m.Rectangle(width=0.55, height=0.13, stroke_width=0, fill_color="#3A3D42", fill_opacity=1).move_to(top + [0.05, 0.16, 0]),
                       m.Rectangle(width=0.36, height=0.1, stroke_width=0, fill_color="#6B4A2F", fill_opacity=1).move_to(top + [-0.05, 0.05, 0]))
        muz = top + [0.33, 0.16, 0]
        flash = m.VGroup(*[line(muz, muz + 0.35 * np.array([np.cos(a), np.sin(a), 0]), "#FF8A2D", 6) for a in np.linspace(-0.7, 0.7, 5)],
                         m.Dot(muz, radius=0.08, color="#FFF2C2"))
        puff = m.VGroup(*[m.Circle(radius=r, stroke_width=0, fill_color="#8A8E96", fill_opacity=0.6).move_to(muz + d)
                          for r, d in ((0.12, [0.1, 0.2, 0]), (0.15, [0.3, 0.3, 0]), (0.1, [0.45, 0.15, 0]))])
        sc = lambda: (space_bg(), earth(ec, er), mt, gun)
        self.board("B03.2", "mountain grows out of the Earth's top; an iron cannon rolls onto the summit, barrel level",
                   *sc(), moon(mo3, 0.4))
        self.board("B03.3", "'Fire.' BOOM: flash, smoke, recoil (HOLD 1.8: silent, ball arcs down and lands, thud)",
                   *sc(), flash, puff, throw(ec, er, 0.5, 0.45))
        self.board("B03.4", "landing mark pulses; first arc stays, dimmed", *sc(), throw(ec, er, 0.5, 0.45).set_stroke(opacity=0.5),
                   m.Dot(throw(ec, er, 0.5, 0.45).get_end(), radius=0.09, color=Q("path")))
        self.board("B03.5", "'Fire it faster.' bigger flash (HOLD 1.8: silent, longer arc lands farther, thud)",
                   *sc(), flash.copy().scale(1.4, about_point=muz), puff, throw(ec, er, 0.5, 0.45).set_stroke(opacity=0.5),
                   throw(ec, er, 0.5, 0.72))
        self.board("B03.6", "second landing mark pulses beyond the first", *sc(), throw(ec, er, 0.5, 0.45).set_stroke(opacity=0.5),
                   throw(ec, er, 0.5, 0.72).set_stroke(opacity=0.6), m.Dot(throw(ec, er, 0.5, 0.72).get_end(), radius=0.09, color=Q("path")))
        self.board("B03.7", "pull back; biggest flash (HOLD 2.5: silent, the ball flies on, rounds the far side, keeps going)",
                   *sc(), flash.copy().scale(1.8, about_point=muz), throw(ec, er, 0.5, 0.45).set_stroke(opacity=0.4),
                   throw(ec, er, 0.5, 0.72).set_stroke(opacity=0.4), throw(ec, er, 0.5, 1.0).set_stroke(opacity=0.9))
        self.board("B03.8", "ground curve glows under the path; the circle closes on 'around'; ball whips past the cannon",
                   *sc(), m.Circle(radius=er + 0.5, color=Q("path"), stroke_width=8).move_to(ec), moon(mo3, 0.4), k=1)
        ec5, er5 = C + np.array([0.0, -2.8, 0]), 0.9
        orb = m.Circle(radius=5.2, color=Q("path"), stroke_width=6).move_to(ec5)
        mo5 = ec5 + 5.2 * np.array([np.cos(1.9), np.sin(1.9), 0])
        tng = np.array([np.sin(1.9), -np.cos(1.9), 0])
        self.board("B03.9", "the circle widens into the Moon's orbit; gold arrow toward Earth, then mint sideways arrow",
                   space_bg(), earth(ec5, er5), orb, moon(mo5, 0.4), arrow(mo5, mo5 + (ec5 - mo5) / 5.2 * 1.2, Q("pull")),
                   arrow(mo5, mo5 - tng * 1.6, Q("sideways")), k=2)
        ghost = moon(ec5 + [0.6, 1.6, 0], 0.4, Q("whatif")).set_opacity(0.6)
        self.board("B03.10", "sideways arrow vanishes; magenta ghost Moon drops straight down and flashes (HOLD: rewind)",
                   space_bg(), earth(ec5, er5), orb, moon(mo5, 0.4), ghost, line(mo5, ghost.get_center(), Q("whatif"), 5, dashed=True), k=1)
        steps = m.VGroup()
        a = 1.9
        for _ in range(3):  # the Moon moves clockwise (toward smaller angles): forward, then down onto the circle
            p = ec5 + 5.2 * np.array([np.cos(a), np.sin(a), 0])
            t = np.array([np.sin(a), -np.cos(a), 0])
            q = p + t * 0.9
            steps.add(line(p, q, Q("sideways"), 6, dashed=True))
            a2 = a - 0.9 / 5.2
            r2 = ec5 + 5.2 * np.array([np.cos(a2), np.sin(a2), 0])
            steps.add(line(q, r2, Q("pull"), 6))
            a = a2
        self.board("B03.11", "forward (dashed mint) then down (gold) onto the circle, x2; 'a circle' (HOLD: steps blur)",
                   space_bg(), earth(ec5, er5), orb.copy().set_stroke(opacity=0.5), moon(mo5, 0.4), steps, k=2)
        self.board("B03.12", "the Moon glides round the full orbit once; arrows fade",
                   space_bg(), earth(ec5, er5), orb, moon(ec5 + 5.2 * np.array([np.cos(1.2), np.sin(1.2), 0]), 0.4), k=0)
        # S04
        self.board("B04.1", "apple (bottom inset) and Moon (top) both glow; a gold pull line joins them (HOLD)",
                   space_bg(), earth(ec5, er5), orb.copy().set_stroke(opacity=0.4), moon(mo5, 0.45),
                   apple(ec5 + [0.0, er5 + 0.12, 0], 0.12), line(ec5 + [0, er5 + 0.2, 0], mo5, Q("pull"), 5, dashed=True))
        self.board("B04.2", "fat gold pull arrow at the apple; the same arrow at the Moon shrinks to a thread",
                   space_bg(), earth(ec5, er5), moon(mo5, 0.45), apple(ec5 + [0.0, er5 + 0.12, 0], 0.12),
                   arrow(ec5 + [0.4, er5 + 1.4, 0], ec5 + [0.4, er5 + 0.2, 0], Q("pull"), 14),
                   arrow(mo5 + [0.5, -0.2, 0], mo5 + (ec5 - mo5) / 5.2 * 0.5 + [0.5, -0.2, 0], Q("pull"), 2), k=1)
        div = line([0, 7.2, 0], [0, -7.2, 0], LOOK.highlight, 3, opacity=0.5)
        lpan = m.VGroup(m.Rectangle(width=4, height=FH, stroke_width=0, fill_color="#1B2A55", fill_opacity=1).move_to([-2, 0, 0]),
                        m.Rectangle(width=4, height=FH / 2 - 1.2, stroke_width=0, fill_color=O["grass"], fill_opacity=1).align_to([0, -FH / 2, 0], m.DOWN).set_x(-2),
                        tree(np.array([-3.2, -1.25, 0]), 0.9))
        rpan = m.Rectangle(width=4, height=FH, stroke_width=0, fill_color="#03050C", fill_opacity=1).move_to([2, 0, 0])
        ruler = m.VGroup(line([-1.2, 2.7, 0], [-1.2, -2.2, 0], Q("pull"), 8), letter("5 m", Q("pull"), 44).move_to([-0.55, 0.3, 0]))
        clock1 = letter("1 second", LOOK.text, 40).move_to([-2, 4.5, 0])
        clock2 = letter("1 minute", LOOK.text, 40).move_to([2, 4.5, 0])
        self.board("B04.3", "split frame; left: apple + 1-second clock (HOLD: silent fall, one tick)",
                   lpan, rpan, div, clock1, apple([-1.6, 2.7, 0], 0.11), line([-1.6, 2.7, 0], [-1.6, -2.2, 0], Q("path"), 3, opacity=0.5))
        self.board("B04.4", "5 m gold bracket draws beside the landed apple",
                   lpan, rpan, div, clock1, apple([-1.6, -2.15, 0], 0.11), ruler)
        mline = line([1.1, 2.7, 0], [3.9, 2.7, 0], Q("sideways"), 6, dashed=True)
        self.board("B04.5", "right: Moon + 1-minute clock beside its straight line (HOLD 2s: clock races, Moon peels off)",
                   lpan, rpan, div, clock1, clock2, apple([-1.6, -2.15, 0], 0.11), ruler, mline, moon([1.1, 2.7, 0], 0.4))
        xs = np.linspace(1.1, 3.35, 30)
        mpath = m.VMobject(stroke_color=Q("path"), stroke_width=6).set_points_smoothly(np.c_[xs, 2.7 - 0.97 * (xs - 1.1) ** 2, 0 * xs])
        rb = m.VGroup(line([3.25, 2.7, 0], [3.25, -2.2, 0], Q("pull"), 8), letter("5 m", Q("pull"), 44).move_to([1.85, -0.9, 0]))
        self.board("B04.6", "the Moon's drop marks 5 m, level with the apple's",
                   lpan, rpan, div, clock1, clock2, apple([-1.6, -2.15, 0], 0.11), ruler, mline, mpath, moon([1.1, 2.7, 0], 0.4), rb)
        join = line([-1.2, 0.25, 0], [3.25, 0.25, 0], LOOK.highlight, 8)
        self.board("B04.7", "the two marks join into one line; panels merge back: apple to Moon (HOLD: held breath)",
                   lpan, rpan, div, apple([-1.6, -2.15, 0], 0.11), ruler, mpath, moon([1.1, 2.7, 0], 0.4), rb, join, k=1)
        # S05
        self.board("B05.1", "orchard at night; apple back on its branch, Moon high; last frame = frame 0 (loop)",
                   orch(), moon(mo), tree(tb), apple(ap), k=3)
