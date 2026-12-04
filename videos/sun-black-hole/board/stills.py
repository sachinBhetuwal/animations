"""Gag stills, one per beat: python board/stills.py [names...] → board/*.png + sheet.png."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from ink import INK, NOTO, Canvas, P, T, caption, ell, rrect, smooth, blob  # noqa: E402
import cast as C  # noqa: E402
import props as R  # noqa: E402

KEYS = ("suck", "nope", "pull", "gravity", "tiny", "freeze")


def ground(c, y, color=(240, 200, 120), x0=-40, x1=1120):
    top = smooth(P((x0, y + 20), (260, y - 14), (560, y + 8), (860, y - 20), (x1, y + 4)))
    c.wash(np.vstack([top, (x1, 2200), (x0, 2200)]), color, 0.55, edge=0.5)
    c.line(top, 7)


def s01a():
    c = Canvas()
    c.wash(blob(540, 560, 640, 0.12, 12, 7, 520), (130, 200, 240), 0.3, edge=0.5)
    ground(c, 1260)
    R.beach_chair(c, T(590, 970, 1.1))
    C.sun(c, 420, 720, 235, "smile", shades=True, skip=(15, 125))
    for l in (((560, 900), (720, 960), (850, 1100)), ((470, 945), (620, 1070), (760, 1120))):
        C.limb(c, l, 30, (236, 120, 20))
        c.shape(ell(l[-1][0] + 22, l[-1][1] + 2, 50, 25, rot=25), C.SUN_D, 0.95, 5)
    C.limb(c, ((615, 790), (735, 830), (808, 760)), 28, (236, 120, 20), hand=30, hand_color=C.SUN)
    c.shape(P((766, 636), (880, 636), (858, 754), (788, 754)), (250, 130, 150), 0.9, 6)
    c.line(P((835, 646), (882, 556), (928, 550)), 9, (22, 150, 130))
    c.shape(ell(874, 636, 34, 34, 180, 360), (255, 214, 60), 0.95, 5)
    C.limb(c, ((255, 850), (195, 960), (262, 1040)), 28, (236, 120, 20), hand=30, hand_color=C.SUN)
    R.pencil(c, 780, 385, -34, 0.85)
    R.speed(c, (765, 432), (680, 485), 3, 22)
    return c, "Say the Sun turns into a black hole."


def s01b():
    c = Canvas()
    c.wash(blob(540, 700, 620, 0.12, 12, 7, 560), (150, 140, 214), 0.26, edge=0.5)
    g = np.random.default_rng(31)
    for k in range(34):  # the scribble that ate the Sun
        a = g.uniform(0, 6.28)
        rr = g.uniform(190, 330)
        b = a + g.uniform(2.2, 3.4)
        p = smooth(P((540 + rr * np.cos(a), 760 + rr * np.sin(a)), (540 + g.uniform(-190, 190), 760 + g.uniform(-190, 190)),
                     (540 + rr * np.cos(b), 760 + rr * np.sin(b))))
        c.line(p, g.uniform(4, 8), (46, 36, 70), alpha=0.75, passes=1, jitter=3)
    C.hole(c, 540, 760, 200, "confused", look=(0.5, -0.4))
    R.pencil(c, 745, 575, -42, 0.8)
    c.shape(rrect(150, 1130, 262, 1160, 12), (36, 32, 52), 1.0, 5)  # the shades, dropped
    c.shape(rrect(292, 1148, 404, 1180, 12), (36, 32, 52), 1.0, 5)
    c.line(P((262, 1142), (292, 1158)), 8)
    R.speed(c, (230, 1040), (250, 1105), 3, 40)
    for x, y, s in ((210, 460, 1.0), (880, 1020, 0.8), (190, 800, 0.7)):
        c.text("?", x, y, int(150 * s), INK, -14 if x < 500 else 14)
    return c, "Say the Sun turns into a black hole."


def s02():
    c = Canvas()
    c.wash(blob(600, 900, 640, 0.14, 12, 9, 700), (150, 130, 200), 0.3, edge=0.5)
    R.socket(c, 150, 1300, 0.9)
    R.cord(c, ((196, 1270), (330, 1180), (330, 1380), (520, 1370), (700, 1290), (760, 1200)))
    R.plug(c, 190, 1270, -22, 0.75, prongs=False)
    R.tube(c, ((700, 1010), (560, 1090), (470, 990), (520, 860), (610, 800)), 96, (122, 112, 140))
    R.nozzle(c, 612, 798, -52, 1.15)
    for k, (a, b) in enumerate((((330, 520), (590, 690)), ((560, 380), (690, 600)), ((930, 470), (790, 610)), ((240, 760), (560, 760)))):
        R.speed(c, a, b, 3, 38, (86, 64, 120), 6, 50 if k % 2 else -50)
    C.hole(c, 760, 1090, 210, "slurp", look=(-0.5, -0.7))
    C.planet(c, 768, 606, 62, (186, 180, 190), "o", squash=1.4, rot=-52)
    C.planet(c, 560, 560, 76, (246, 196, 96), "o", bands=True, squash=1.3, rot=35)
    # Earth hangs on to the left edge of the page
    C.earth(c, 250, 480, 145, "scared",
            legs=[((0.45, 0.8), (1.2, 1.1), (1.75, 0.72)), ((0.05, 0.98), (0.55, 1.75), (1.35, 1.65))],
            arms=[((-0.9, -0.25), (-1.35, -0.75), (-1.68, -0.35)), ((-0.92, 0.2), (-1.4, 0.15), (-1.7, 0.45))])
    for y in (430, 545):
        for dy in (-16, 6, 28):
            c.shape(rrect(-30, y + dy, 34, y + dy + 20, 10), C.WHITE, 0.97, 4)
    C.person(c, T(535, 300, 0.95, -62), arms=(((-40, -30), (-60, -78)), ((70, 40), (116, 6))),
             legs=(((-20, 150), (-62, 196)), ((46, 134), (30, 206))), face="scared", look=(0.4, 0.6))
    C.limb(c, ((462, 274), (410, 310), (345, 346)), 11, C.INK)
    C.coffee_mug(c, 760, 330, 1.0, 62, steam=False, spill=True)
    return c, "...and then us, right?"


def s03():
    c = Canvas()
    c.wash(blob(540, 760, 640, 0.14, 12, 4, 640), (250, 210, 110), 0.28, edge=0.5)
    R.socket(c, 150, 1090, 1.05)
    R.cord(c, ((430, 1245), (520, 1330), (700, 1390), (880, 1290), (850, 1060)))
    R.burst(c, 205, 1090, 40, 120, 8, C.ORANGE, 8, a0=-80, a1=100)
    R.tube(c, ((790, 950), (660, 960), (600, 840), (500, 790)), 84, (122, 112, 140), end_width=70)
    R.nozzle(c, 500, 790, 196, 0.8)
    C.hole(c, 810, 880, 190, "wheeze")
    for x, y, r in ((850, 590, 46), (940, 640, 30), (780, 550, 26)):
        c.shape(blob(x, y, r, 0.22, 9, int(x)), (214, 208, 220), 0.7, 5)
    R.speed(c, (460, 760), (330, 620), 3, 34)
    C.planet(c, 240, 540, 88, (246, 196, 96), "o", bands=True)
    R.tube(c, ((150, 640), (230, 624), (330, 600), (385, 505), (440, 480), (470, 540)), 40, (122, 112, 140), ribs=14, edge=5)
    C.planet(c, 590, 360, 56, (186, 180, 190), "wavy")
    R.speed(c, (570, 560), (590, 440), 3, 30)
    C.earth(c, 340, 330, 100, "scared", legs=[((-0.4, 0.9), (-1.0, 1.4), (-0.5, 1.8))], arms=[((-0.95, -0.2), (-1.5, -0.7), (-1.85, -0.4))])
    R.speed(c, (500, 470), (430, 400), 3, 30)
    R.plug(c, 330, 1180, 28, 1.15)
    R.fist(c, 410, 1250, -24, 1.15)
    R.speed(c, (300, 1030), (420, 1100), 3, 34, bend=-30)
    return c, "Nope."


def s04():
    c = Canvas()
    c.wash(blob(560, 900, 620, 0.14, 12, 5, 640), (150, 200, 150), 0.3, edge=0.5)
    ground(c, 1400, (160, 190, 110))
    C.hole(c, 210, 450, 135, "offended")
    R.tube(c, ((300, 580), (400, 720), (300, 820), (200, 760)), 50, (122, 112, 140), ribs=18)
    R.nozzle(c, 200, 760, 200, 0.45)
    R.speed(c, (380, 560), (410, 650), 2, 30)
    t = T(580, 760, 1.12)
    R.rocking_chair(c, t)
    C.newton_leg(c, t, (-46, 306), (-92, 392), (-96, 500), -1)
    C.newton_leg(c, t, (52, 306), (112, 384), (96, 496))
    C.newton_coat(c, t)
    C.sleeve(c, t, ((-80, 140), (-150, 214), (-96, 262)))
    C.newton_head(c, t, wigged=False, face="smug", look=(0.8, -0.3))
    C.sleeve(c, t, ((82, 142), (178, 150), (210, 70)), point=(262, -18))
    R.rocking_chair(c, t, front=True)
    # the wig, falling
    C.wig(c, T(895, 560, 0.6, 38))
    R.speed(c, (850, 390), (880, 460), 3, 46)
    # the apple, bouncing off
    R.star(c, 596, 618, 62, rot=12)
    R.apple(c, 455, 520, 62, -28)
    R.speed(c, (585, 590), (505, 545), 3, 24, bend=-26)
    for x0, y0 in ((275, 1255), (895, 1255)):
        c.line(smooth(P((x0, y0), (x0 + (-26 if x0 < 500 else 26), y0 + 46), (x0, y0 + 92))), 6, alpha=0.75, passes=1)
    return c, "They just pull, with plain old gravity."


def measure_scene(c, squashed=False):
    c.wash(blob(560, 760, 660, 0.12, 12, 12, 700), (150, 200, 240), 0.24, edge=0.5)
    ground(c, 1330, (214, 190, 170))
    sx, sy = 340, 940
    R.scale(c, sx, 1225, 1.0)
    return sx, sy


def tape_and_earth(c, reach=False):
    a, centre = np.array((340.0, 940.0)), np.array((885.0, 480.0))
    b = centre - (centre - a) / np.linalg.norm(centre - a) * 112
    C.earth(c, *centre, 100, "smile", legs=[((0.1, 0.95), (0.4, 1.55), (0.1, 1.95))], arms=[((0.9, 0.2), (1.35, 0.0), (1.4, -0.5))])
    R.tape(c, a, b, "93,000,000 miles")
    c.shape(ell(b[0] + 14, b[1] + 6, 46), C.RED, 0.95, 6)
    c.dot(b[0] + 14, b[1] + 6, 14, (250, 220, 90))
    return b


def s05():
    c = Canvas()
    sx, sy = measure_scene(c)
    C.sun(c, sx, sy, 225, "shy", shift=(-0.36, -0.08))
    for s in (-1, 1):
        C.limb(c, ((sx + s * 110, 1120), (sx + s * 80, 1195)), 30, (236, 120, 20))
        c.shape(ell(sx + s * 92, 1196, 56, 24), C.SUN_D, 0.95, 5)
    for pts in (((135, 985), (96, 1090), (170, 1035)), ((500, 1075), (470, 1135), (330, 1070))):
        C.limb(c, pts, 28, (236, 120, 20), hand=32, hand_color=C.SUN)
    b = tape_and_earth(c)
    # Newton holds the tape case under Earth
    t = T(790, 815, 0.8)
    C.newton_leg(c, t, (-46, 306), (-60, 440), (-70, 580), -1)
    C.newton_leg(c, t, (48, 306), (62, 440), (72, 580))
    C.newton_coat(c, t)
    C.newton_head(c, t, face="strain", look=(-0.8, -0.4))
    hand = (b + (22, 44) - (790, 815)) / 0.8
    C.sleeve(c, t, ((82, 142), (170, 40), tuple(hand)))
    C.sleeve(c, t, ((-80, 140), (-168, 150), (-196, 40)))
    R.speed(c, (645, 600), (715, 545), 2, 30)
    return c, "How heavy it is, and how far away you are."


def s06a():
    c = Canvas()
    sx, sy = measure_scene(c)
    body = ell(sx, 1085, 270, 120)
    c.glow(sx, 1060, 330, (255, 196, 70), 0.4, 220)
    for k in range(11):
        a = np.radians(180 + k * 18)
        tri = P((sx + 290 * np.cos(a - 0.1), 1085 + 140 * np.sin(a - 0.1)), (sx + 400 * np.cos(a), 1085 + 215 * np.sin(a)),
                (sx + 290 * np.cos(a + 0.1), 1085 + 140 * np.sin(a + 0.1)))
        c.shape(tri, C.SUN_D, 0.8, 4.5)
    c.shape(body, C.SUN, 0.95, 8)
    for s in (-1, 1):
        C.eye(c, sx + s * 112, 1070, 40, pupil=0.3)
    C.mouth(c, sx, 1150, 56, "wavy", lw=8)
    t = T(sx + 20, 650, 0.9)
    C.newton_coat(c, t)
    C.newton_leg(c, t, (-60, 300), (-215, 300), (-250, 440), -1)
    C.newton_leg(c, t, (64, 300), (218, 296), (250, 436))
    C.newton_head(c, t, face="strain")
    C.sleeve(c, t, ((-82, 140), (-190, 70), (-216, -40)))
    C.sleeve(c, t, ((82, 140), (190, 66), (214, -46)))
    for x in (sx - 180, sx + 220):
        R.speed(c, (x, 850), (x, 960), 3, 34, C.INK, 7)
    for x, y, a in ((65, 940, 200), (640, 930, -20)):
        R.burst(c, x, y, 20, 90, 4, C.INK, 7, a0=a - 50, a1=a + 50)
    C.earth(c, 885, 480, 100, "smile", legs=[((0.1, 0.95), (0.4, 1.55), (0.1, 1.95))], arms=[((0.9, 0.2), (1.35, 0.0), (1.4, -0.5))])
    return c, "Neither one changed."


def s06b():
    c = Canvas()
    sx, sy = measure_scene(c)
    R.pedestal(c, 268, 1012, 1190)
    R.city(c, 178, 1018, 142)
    tape_and_earth(c)
    C.hole(c, sx, sy, 72, "sup", ring=False, look=(0.6, -0.5))
    c.dot(sx + 44, sy + 44, 12, C.RED)
    for x, y, r in ((sx - 96, sy - 100, 24), (sx + 130, sy + 62, 18), (82, 868, 15)):
        R.sparkle(c, x, y, r)
    t = T(820, 835, 0.78)
    C.newton_leg(c, t, (-46, 306), (-60, 440), (-70, 580), -1)
    C.newton_leg(c, t, (48, 306), (62, 440), (72, 580))
    C.newton_coat(c, t)
    C.sleeve(c, t, ((82, 142), (150, 220), (92, 268)))
    C.newton_head(c, t, face="smug", look=(-0.8, 0.2))
    C.sleeve(c, t, ((-80, 140), (-196, 205), (-250, 170)), point=(-320, 158))
    return c, "The Sun just got tiny."


def s07():
    c = Canvas()
    c.wash(blob(540, 780, 700, 0.1, 12, 15, 680), (110, 120, 200), 0.34, edge=0.5)
    g = np.random.default_rng(2)
    for _ in range(26):
        R.sparkle(c, g.uniform(60, 1020), g.uniform(220, 1380), g.uniform(8, 18), (250, 248, 236))
    cx, cy, rx, ry = 540, 800, 430, 320
    t = np.linspace(0, 360, 49)
    for a, b in zip(t[:-1:2], t[1::2]):
        c.line(ell(cx, cy, rx, ry, a, b, n=10), 7, (60, 50, 100), passes=1)
    C.hole(c, cx, cy, 78, "sup", look=(0.3, 0.9))
    ex, ey = 600, 1115
    C.earth(c, ex, ey, 165, "chill", legs=[((-0.35, 0.9), (-0.75, 1.35), (-1.05, 1.7)), ((0.35, 0.9), (0.8, 1.15), (0.95, 1.65))],
            arms=[((-0.95, -0.05), (-1.4, -0.35), (-1.15, -0.8)), ((0.95, 0.15), (1.35, 0.5), (1.55, 0.1))])
    ph = T(862, 1085, 1.0, 14)
    c.shape(ph(rrect(-34, -62, 34, 62, 12)), (44, 38, 60), 1.0, 6)
    c.shape(ph(rrect(-24, -48, 24, 46, 5)), (150, 220, 240), 0.95, 3)
    for dy in (-28, -6, 16):
        c.line(ph(P((-14, dy), (14, dy))), 5, C.WHITE, passes=1)
    R.note(c, 842, 900, 0.9)
    R.note(c, 905, 800, 0.65)
    R.speed(c, (300, 1130), (390, 1140), 3, 44, (60, 50, 100), 7)
    return c, "So Earth keeps going around like nothing happened."


def frozen_pair(c):
    for x, y, k, hair, shirt in ((290, 990, 1.35, "tuft", (222, 66, 52)), (790, 1030, 1.2, "cap", (238, 160, 20))):
        if hair == "tuft":
            C.person(c, T(x, y - 100, k), arms=(((-70, 40), (-92, 100)), ((78, 40), (60, -6))), face="scared", hair=hair, shirt=shirt)
            C.coffee_mug(c, x + 108, y - 118, 1.05, -28, steam=False)
            brown = smooth(P((x + 92, y - 156), (x + 52, y - 204), (x + 26, y - 178), (x + 42, y - 156), (x + 66, y - 162), (x + 84, y - 132)), True)
            c.shape(brown, (150, 90, 50), 0.9, 4)
        else:
            C.person(c, T(x, y - 100, k), arms=(((-66, -4), (-104, -66)), ((66, -4), (104, -66))), face="o", hair=hair, shirt=shirt)


def night(c):
    c.tone((30, 44, 104), 0.9)


def s08():
    c = Canvas()
    night(c)
    c.glow(540, 920, 560, (60, 110, 190), 0.4, 620)
    ground(c, 1280, (150, 190, 240))
    frozen_pair(c)
    c.tone((160, 196, 255), 0.35)
    R.ice(c, 290, 990, 240, 330, 2)
    R.ice(c, 790, 1030, 215, 290, 6)
    for x, y, k in ((290, 890, 1.35), (790, 930, 1.2)):  # the eyes stay bright
        for sd in (-1, 1):
            C.eye(c, x + sd * 19.5 * k, y - 53 * k, 14 * k, pupil=0.34, w=4)
    R.switch(c, 560, 400, 1.05, on=False)
    R.fist(c, 668, 452, -74, 0.7, (230, 150, 40))
    R.burst(c, 560, 400, 124, 178, 6, (226, 246, 255), 7, a0=130, a1=250)
    g = np.random.default_rng(6)
    for x, y in ((110, 260), (300, 200), (210, 480), (390, 560), (900, 220), (985, 640), (790, 560), (80, 560), (480, 700), (590, 800), (870, 170), (560, 1180)):
        R.flake(c, x, y, g.uniform(12, 24))
    return c, "It gets dark, and we freeze."


def s09():
    c = Canvas()
    night(c)
    c.glow(300, 900, 520, (60, 110, 190), 0.4, 600)
    ground(c, 1340, (150, 190, 240))
    C.person(c, T(360, 880, 1.7), arms=(((-58, 50), (-30, 112)), ((58, 50), (30, 112))), face="flat", look=(0.6, 0.0))
    c.tone((160, 196, 255), 0.3)
    R.ice(c, 360, 960, 275, 400, 4)
    for sd in (-1, 1):
        C.eye(c, 360 + sd * 33, 790, 23, look=(0.6, 0.0), lid=0.45, lid_color=(120, 150, 200), w=5)
    for s in (-1, 1):  # head shaking: nah
        for k, rr in enumerate((130, 168)):
            c.line(ell(360, 790, rr, rr * 0.86, -26 if s > 0 else 154, 26 if s > 0 else 206), 9 - k * 2, C.INK, passes=1)
    hx, hy = 830, 720
    c.glow(hx, hy, 190, (200, 170, 255), 0.55)
    C.hole(c, hx, hy, 82, "sup", look=(-0.7, 0.2))
    for s in (-1, 1):  # the shrug
        C.limb(c, ((hx + s * 78, hy + 30), (hx + s * 140, hy + 72), (hx + s * 165, hy + 4)), 15, (226, 218, 250))
        c.shape(ell(hx + s * 168, hy - 12, 32, 17, rot=s * -14), (226, 218, 250), 0.97, 5)
    R.switch(c, 850, 1100, 0.9, on=False)
    R.fist(c, 905, 1205, -38, 0.75, (230, 150, 40))
    c.glow(850, 1085, 130, (255, 214, 120), 0.35)
    g = np.random.default_rng(9)
    for x, y in ((700, 260), (905, 220), (990, 440), (760, 470), (610, 380), (180, 340), (420, 250), (90, 470), (660, 960), (985, 880)):
        R.flake(c, x, y, g.uniform(11, 22))
    return c, "But sucked in? Nah."


SHOTS = {"s01a": ("1  frame 0", s01a), "s01b": ("1  becomes a black hole", s01b), "s02": ("2  slurp, right?", s02),
         "s03": ("3  Nope", s03), "s04": ("4  plain old gravity", s04), "s05": ("5  how heavy, how far", s05),
         "s06a": ("6  squash", s06a), "s06b": ("6  same reading, same tape", s06b), "s07": ("7  nothing happened", s07),
         "s08": ("8  we freeze", s08), "s09": ("9  nah", s09)}


def render(name):
    c, text = SHOTS[name][1]()
    caption(c.finish(), text, KEYS).save(HERE / f"{name}.png")


def sheet():
    names = [n for n in SHOTS if (HERE / f"{n}.png").exists()]
    cols, w, h = 6, 360, 640
    rows = (len(names) + cols - 1) // cols
    out = Image.new("RGB", (cols * (w + 16) + 16, rows * (h + 60) + 16), (40, 36, 44))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype(NOTO, 26)
    for i, n in enumerate(names):
        x, y = 16 + (i % cols) * (w + 16), 16 + (i // cols) * (h + 60)
        out.paste(Image.open(HERE / f"{n}.png").resize((w, h), Image.LANCZOS), (x, y))
        d.text((x + 4, y + h + 10), SHOTS[n][0], font=f, fill=(240, 236, 228))
    out.save(HERE / "sheet.png")


if __name__ == "__main__":
    for n in sys.argv[1:] or SHOTS:
        render(n)
        print(n, flush=True)
    sheet()
