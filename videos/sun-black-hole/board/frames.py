"""The whole storyboard: clean diagrams plus two gags (old Newton, frozen friends).

python board/frames.py → board/f*.png and board/storyboard.png. The diagrams share explain.py's
layout, so Build can move from one to the next without a cut.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import explain as E  # noqa: E402
from explain import C0, ORBIT, EARTH_AT, SUN_R, RED, ORANGE, FAINT, BLUE, polar  # noqa: E402
from ink import INK, NOTO, Canvas, P, T, caption, ell, smooth  # noqa: E402
import cast as C  # noqa: E402
import props as R  # noqa: E402

KEYS = ("suck", "nope", "pull", "gravity", "tiny", "freeze")
PALE = (196, 212, 244)


def sun(c, r=SUN_R):
    c.glow(*C0, r * 1.35, (255, 196, 70), 0.4)
    c.shape(ell(*C0, r), ORANGE, 0.9, 6, jitter=0.5)
    c.glow(C0[0] - r * 0.27, C0[1] - r * 0.32, r * 0.38, (255, 230, 140), 0.7)


def black(c, r=27.0, halo=74.0):
    c.glow(*C0, halo, (110, 70, 170), 0.65)
    c.dot(*C0, r, (16, 10, 28))


def earth_label(c, color=INK):
    c.text("Earth", *polar(ORBIT + 80, EARTH_AT - 1), 42, color)


def turning(c):
    """Earth on its orbit, with where it has just been."""
    E.dashed(c, ell(*C0, ORBIT, n=240), 4.5)
    for k, back in enumerate((22, 14, 7)):
        c.flat(ell(*polar(ORBIT, EARTH_AT + back), 22 + 4 * k), BLUE, 0.16 + 0.1 * k)
    E.earth(c, polar(ORBIT, EARTH_AT))


def f01():
    c = Canvas(dy=0)
    sun(c)
    c.text("Sun", C0[0], C0[1], 62)
    turning(c)
    earth_label(c)
    return c, "Say the Sun turns into a black hole."


def f02():
    c = Canvas(dy=0)
    E.dashed(c, ell(*C0, SUN_R, n=110), 4, (206, 132, 30))
    sun(c, 74)
    c.glow(*C0, 44, (60, 20, 90), 0.9)
    c.dot(*C0, 24, (16, 10, 28))
    for k in range(10):  # squeezing in
        deg = 36 * k + 10
        E.arrow(c, polar(140, deg), polar(90, deg), INK, 7)
    turning(c)
    earth_label(c)
    return c, "Say the Sun turns into a black hole."


def f04():
    c = Canvas(dy=0)
    t = np.linspace(0, 1, 220)
    path = np.array([polar(a, b) for a, b in zip(ORBIT * (1 - t) ** 0.85 + 34 * t, EARTH_AT - 560 * t)])
    E.dashed(c, path[6:], 7, (186, 150, 150), 3, 2, 0.6)
    black(c)
    E.dashed(c, ell(*C0, ORBIT, n=240), 6, INK, 5, 1)
    E.earth(c, polar(ORBIT, EARTH_AT))
    earth_label(c)
    for a, b in (((250, 480), (800, 980)), ((820, 500), (270, 975))):  # crossed out
        c.line(smooth(P(a, ((a[0] + b[0]) / 2 + 14, (a[1] + b[1]) / 2 - 10), b)), 34, RED, jitter=2.2, passes=2)
    return c, "Nope."


def f05():
    c = Canvas(dy=0)
    black(c)
    turning(c)
    earth_label(c)
    E.arrow(c, polar(ORBIT - 44, EARTH_AT), polar(150, EARTH_AT), RED, 20)
    c.text("pull", *(polar(268, EARTH_AT) + (-66, -46)), 70, RED, EARTH_AT)
    return c, "Black holes don't suck. They just pull,"


def f06():
    """Gag one: plain OLD gravity."""
    c = Canvas(dy=0)
    c.line(smooth(P((-30, 1262), (300, 1240), (620, 1258), (1110, 1236))), 6)
    t = T(530, 600, 1.2)
    R.rocking_chair(c, t)
    C.newton_leg(c, t, (-46, 306), (-92, 392), (-96, 500), -1)
    C.newton_leg(c, t, (52, 306), (112, 384), (96, 496))
    C.newton_coat(c, t)
    C.sleeve(c, t, ((-80, 140), (-150, 214), (-96, 262)))
    C.newton_head(c, t, wigged=False, face="smug", look=(0.8, -0.3))
    C.sleeve(c, t, ((82, 142), (178, 150), (210, 70)), point=(262, -18))
    R.rocking_chair(c, t, front=True)
    C.wig(c, T(*t((285, -190)), 0.66, 38))
    R.speed(c, t((246, -345)), t((272, -285)), 3, 46)
    R.star(c, *t((10, -124)), 66, rot=12)
    apple = t((-150, -250))
    R.apple(c, *apple, 70, -28)
    R.speed(c, t((-14, -150)), t((-92, -205)), 3, 24, bend=-26)
    E.arrow(c, apple + (-6, 84), apple + (-6, 216), RED, 14)
    for x, s in ((-250, -1), (240, 1)):  # rocking
        x0, y0 = t((x, 428))
        c.line(smooth(P((x0, y0), (x0 + s * 30, y0 + 50), (x0, y0 + 100))), 6, alpha=0.75, passes=1)
    return c, "with plain old gravity."


def f09():
    c = Canvas(dy=0)
    E.field(c)
    black(c, 12, 44)
    E.dashed(c, ell(*C0, ORBIT, n=240), 4.5)
    for k in range(1, 11):  # one whole lap
        c.flat(ell(*polar(ORBIT, EARTH_AT + 30 * k), 24), BLUE, 0.62 - 0.045 * k)
    E.earth(c, polar(ORBIT, EARTH_AT))
    E.arrow(c, polar(ORBIT - 38, EARTH_AT), polar(ORBIT - 38 - E.pull(ORBIT), EARTH_AT), RED, 11)
    earth_label(c)
    c.text("one lap", 290, 1224, 44, FAINT)
    c.text("365 days", 620, 1224, 48)
    c.line(P((170, 1260), (910, 1260)), 2.5, FAINT, alpha=0.55, jitter=0.5, passes=1)
    E.tick(c, 900, 1220)
    return c, "So Earth keeps going around like nothing happened."


def night(c):
    c.tone((30, 44, 104), 0.9)


def f10():
    """Gag two: you and me, frozen."""
    c = Canvas(dy=-84)
    night(c)
    c.glow(540, 850, 560, (60, 110, 190), 0.4, 620)
    ground = smooth(P((-30, 1250), (300, 1226), (620, 1244), (1110, 1220)))
    c.wash(np.vstack([ground, (1110, 2000), (-30, 2000)]), (150, 190, 240), 0.5, edge=0.4)
    c.line(ground, 7)
    for x, y, k, hair, shirt in ((300, 900, 1.4, "tuft", (222, 66, 52)), (792, 945, 1.22, "cap", (238, 160, 20))):
        if hair == "tuft":
            C.person(c, T(x, y - 100, k), arms=(((-70, 40), (-92, 100)), ((78, 40), (60, -6))), face="scared", hair=hair, shirt=shirt)
            C.coffee_mug(c, x + 130, y - 108, 1.1, -28, steam=False)
            c.shape(smooth(P((x + 114, y - 148), (x + 74, y - 204), (x + 46, y - 180), (x + 62, y - 156), (x + 86, y - 156), (x + 106, y - 124)), True),
                    (150, 90, 50), 0.9, 4)
        else:
            C.person(c, T(x, y - 100, k), arms=(((-66, -4), (-104, -66)), ((66, -4), (104, -66))), face="o", hair=hair, shirt=shirt)
    c.tone((160, 196, 255), 0.35)
    R.ice(c, 300, 905, 245, 345, 2)
    R.ice(c, 792, 950, 220, 300, 6)
    for x, y, k in ((300, 800, 1.4), (792, 845, 1.22)):  # only the eyes still move
        for sd in (-1, 1):
            C.eye(c, x + sd * 19.5 * k, y - 53 * k, 14 * k, pupil=0.34, w=4)
    g = np.random.default_rng(6)
    for x, y in ((110, 300), (300, 220), (455, 420), (610, 300), (900, 250), (990, 520), (760, 480), (90, 480), (545, 640), (570, 1140), (200, 400), (860, 400)):
        R.flake(c, x, y, g.uniform(13, 26))
    return c, "It gets dark, and we freeze."


def f11():
    c = Canvas(dy=0)
    night(c)
    c.glow(*C0, 480, (60, 90, 180), 0.35)
    g = np.random.default_rng(3)
    for _ in range(34):
        c.dot(g.uniform(50, 1030), g.uniform(150, 1290), g.uniform(2.0, 5.5), (240, 244, 255), g.uniform(0.5, 1.0))
    c.glow(*C0, 96, (170, 120, 240), 0.8)
    c.dot(*C0, 12, (6, 2, 14))
    c.line(ell(*C0, 15), 3, (210, 180, 255), jitter=0.2, passes=1)
    E.dashed(c, ell(*C0, ORBIT, n=240), 5, PALE)
    for k, back in enumerate((22, 14, 7)):
        c.flat(ell(*polar(ORBIT, EARTH_AT + back), 22 + 4 * k), PALE, 0.14 + 0.1 * k)
    at = polar(ORBIT, EARTH_AT)
    E.earth(c, at, 40)
    c.flat(ell(*at, 40), (214, 236, 255), 0.55)
    c.line(ell(*at, 42), 5, (236, 248, 255), jitter=0.4, passes=1)
    for dx, ln in ((-24, 26), (0, 40), (22, 22)):
        c.shape(P(at + (dx - 9, 32), at + (dx, 36 + ln), at + (dx + 9, 32)), (214, 240, 255), 0.95, 3, (236, 248, 255), solid=False)
    earth_label(c, (236, 244, 255))
    return c, "But sucked in? Nah."


SHOTS = (("1  frame 0", f01), ("1  collapse", f02), ("2  the guess", E.x_belief), ("3  Nope", f04), ("4  only pulls", f05),
         ("4  gag: old Newton", f06), ("5  mass, distance", E.x_sun), ("6  same arrows", E.x_hole), ("7  same orbit", f09),
         ("8  gag: frozen", f10), ("9  nah", f11))


if __name__ == "__main__":
    cols, w, h = 6, 360, 640
    sheet = Image.new("RGB", (cols * (w + 16) + 16, 2 * (h + 60) + 16), (40, 36, 44))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(NOTO, 26)
    for i, (label, fn) in enumerate(SHOTS):
        c, text = fn()
        im = caption(c.finish(), text, KEYS)
        im.save(HERE / f"f{i + 1:02d}.png")
        x, y = 16 + (i % cols) * (w + 16), 16 + (i // cols) * (h + 60)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 4, y + h + 10), label, font=font, fill=(240, 236, 228))
        print(label, flush=True)
    sheet.save(HERE / "storyboard.png")
