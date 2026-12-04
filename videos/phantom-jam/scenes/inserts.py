"""2D graphic inserts: full-frame designed cards drawn with PIL on a 1080×1920 sheet and shown
over the 3D as a screen-pinned image. A card is a pure function of a small, rounded state, so
held moments reuse one texture.

`Card(scene, clock, draw, state, y)`: `state(t)` -> hashable tuple, `draw(state)` -> RGB image,
`y(t)` -> how far the sheet is slid down, 0 (covering) .. 1 (gone below the frame)."""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import manimgx as m
import world as W

PW, PH = 1080, 1920
S = 2  # drawn this many times larger, then reduced (smooth edges)
INK, PAPER, CARD = "#1F2430", "#F5EFE1", "#FFFDF7"
AMBER, RED, GREEN, GREY = "#FFA928", "#E8403A", "#52B56A", "#8B8F99"
FONTS = "/usr/share/fonts/rsms-inter-fonts/"


@lru_cache(maxsize=None)
def font(size, weight="Black"):
    return ImageFont.truetype(f"{FONTS}InterDisplay-{weight}.ttf", int(size * S))


class Sheet:
    """Drawing in 1080×1920 reference pixels."""

    def __init__(self, color=PAPER):
        """color=None: a clear sheet, for graphics laid over the 3D."""
        if color is None:
            self.im = Image.new("RGBA", (PW * S, PH * S), (0, 0, 0, 0))
        else:
            self.im = Image.new("RGB", (PW * S, PH * S), color)
        self.d = ImageDraw.Draw(self.im)
        if color == PAPER:
            for y in range(40, PH, 56):  # a faint dot grid, like a plotting pad
                for x in range(40, PW, 56):
                    self.d.ellipse(self.box(x - 3, y - 3, x + 3, y + 3), fill="#E4DCC8")

    @staticmethod
    def box(*v):
        return [c * S for c in v]

    def text(self, xy, s, size, color=INK, weight="Black", anchor="mm"):
        self.d.text((xy[0] * S, xy[1] * S), s, font=font(size, weight), fill=color, anchor=anchor)

    def rect(self, x0, y0, x1, y1, r=0, fill=None, outline=None, width=0):
        self.d.rounded_rectangle(self.box(x0, y0, x1, y1), r * S, fill=fill, outline=outline, width=int(width * S))

    def line(self, pts, color, width):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=color, width=int(width * S), joint="curve")
        r = width / 2
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse(self.box(x - r, y - r, x + r, y + r), fill=color)

    def poly(self, pts, fill):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)

    def circle(self, c, r, fill=None, outline=None, width=0):
        self.d.ellipse(self.box(c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=fill, outline=outline,
                       width=int(width * S))

    def car(self, x, y, w=76, body=CARD):
        """A side-view sedan standing on (x centre, y wheels' bottom)."""
        h = w * 0.5
        roof = [(x - w * 0.27, y - h * 0.52), (x - w * 0.15, y - h * 0.97), (x + w * 0.13, y - h * 0.97),
                (x + w * 0.31, y - h * 0.52)]
        self.poly(roof, body)
        self.line(roof, INK, w * 0.055)
        self.poly([(x - w * 0.17, y - h * 0.56), (x - w * 0.1, y - h * 0.84), (x + w * 0.08, y - h * 0.84),
                   (x + w * 0.19, y - h * 0.56)], "#7FA7D9")
        self.rect(x - w / 2, y - h * 0.62, x + w / 2, y - h * 0.16, w * 0.11, body, INK, w * 0.055)
        for dx in (-0.28, 0.28):
            self.circle((x + dx * w, y - h * 0.17), w * 0.125, INK)
            self.circle((x + dx * w, y - h * 0.17), w * 0.045, "#C9CCD3")

    def out(self, size):
        return self.im.resize(size, Image.LANCZOS)


def _stamp(sh, word, at, k):
    """A red rubber stamp landing at `at` (k 0..1: it shrinks onto the sheet)."""
    size = 1.0 + 1.1 * (1 - k) ** 2
    im = Image.new("RGBA", (760 * S, 230 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14 * S, 14 * S, 746 * S, 216 * S], 34 * S, fill=RED)
    d.rounded_rectangle([34 * S, 34 * S, 726 * S, 196 * S], 22 * S, outline="#FFFFFF", width=7 * S)
    d.text((380 * S, 116 * S), word, font=font(122), fill="#FFFFFF", anchor="mm")
    im = im.rotate(6, Image.BICUBIC, expand=True)
    im = im.resize((int(im.width * size), int(im.height * size)), Image.BICUBIC)
    pos = (int(at[0] * S - im.width / 2), int(at[1] * S - im.height / 2))
    if sh.im.mode == "RGBA":
        sh.im.alpha_composite(im, (max(0, pos[0]), max(0, pos[1])))
    else:
        sh.im.paste(im, pos, im)


# ── S01: what you'd expect, and what happened ────────────────────────────────────────────
G_C, G_R = (540, 1215), 400  # the gauge's hub and radius


def _pt(speed, r):
    a = np.pi * (1 - speed)
    return G_C[0] + r * np.cos(a), G_C[1] - r * np.sin(a)


def _wedge(sh, s0, s1, r0, r1, fill):
    ss = np.linspace(s0, s1, 48)
    sh.poly([_pt(s, r1) for s in ss] + [_pt(s, r0) for s in ss[::-1]], fill)


def expect_card(state):
    """state = (new cars 0..5, needle 0..1, expected 0..1, stopped 0..1, struck 0..1, shake px)."""
    new, needle, expected, stopped, struck, shake = state
    sh = Sheet()
    dx = shake
    sh.text((540 + dx, 268), "+5 CARS", 138)
    # thirty places in three rows: 25 white cars, the five newcomers amber, dropping in
    for i in range(30):
        x, y = 81 + (i % 10) * 102 + dx, 442 + (i // 10) * 100
        if i < 25:
            sh.car(x, y, 94)
        else:
            k = float(np.clip(new - (i - 25), 0, 1))
            if k <= 0:
                sh.rect(x - 44, y - 46, x + 44, y - 4, 12, None, "#CFC6AF", 4)
            else:
                k = 1 - (1 - k) ** 3
                sh.car(x, y - (1 - k) * 110, 94, AMBER)
    # the gauge
    cx, cy = G_C
    face = "#FFE3DF" if stopped > 0.5 else CARD
    ss = np.linspace(0, 1, 90)
    sh.poly([(x + dx, y) for x, y in [_pt(s, G_R + 44) for s in ss]] + [(cx + G_R + 44 + dx, cy + 70),
            (cx - G_R - 44 + dx, cy + 70)], face)
    for s0, s1, col in ((0.0, 0.22, RED), (0.22, 0.5, AMBER), (0.5, 1.0, GREEN)):
        ss = np.linspace(s0 + 0.004, s1 - 0.004, 48)
        sh.poly([(x + dx, y) for x, y in [_pt(s, G_R) for s in ss] + [_pt(s, G_R - 62) for s in ss[::-1]]], col)
    for k in range(21):
        s = k / 20
        a, b = _pt(s, G_R - 84), _pt(s, G_R - (118 if k % 5 == 0 else 100))
        sh.line([(a[0] + dx, a[1]), (b[0] + dx, b[1])], INK, 8 if k % 5 == 0 else 4)
    sh.text((cx + dx, cy - 140), "TRAFFIC SPEED", 46, GREY, "Bold")
    if expected > 0:  # the guess: a little below where the needle began
        s0, s1 = 0.62, 0.74
        for j in range(6):
            a = s0 + (s1 - s0) * j / 6
            if j / 6 < expected:
                sh.line([(p[0] + dx, p[1]) for p in (_pt(a, G_R + 74), _pt(a + (s1 - s0) / 9, G_R + 74))], INK, 14)
        mid = _pt((s0 + s1) / 2, G_R + 74)
        if expected >= 1:
            sh.line([(mid[0] + dx + 6, mid[1] - 18), (mid[0] + dx + 20, mid[1] - 52)], INK, 6)
            sh.text((820 + dx, mid[1] - 92), "a bit slower?", 58, INK, "ExtraBold")
    # needle
    tip = _pt(needle, G_R - 30)
    ang = np.pi * (1 - needle)
    nx, ny = np.sin(ang) * 22, np.cos(ang) * 22
    sh.poly([(cx + nx + dx, cy + ny), (tip[0] + dx, tip[1]), (cx - nx + dx, cy - ny)], INK)
    sh.circle((cx + dx, cy), 46, INK)
    sh.circle((cx + dx, cy), 18, RED if stopped > 0.5 else "#C9CCD3")
    if struck > 0:  # the guess, crossed out
        x0, y0, x1, y1 = 632 + dx, 770, 1015 + dx, 724
        sh.line([(x0, y0), (x0 + (x1 - x0) * struck, y0 + (y1 - y0) * struck)], RED, 16)
    if stopped > 0:  # a rubber stamp slammed on the dial
        _stamp(sh, "STOPPED", (540 + dx, 975), min(1.0, stopped))
    return sh


# ── S02: one lap, in football fields ─────────────────────────────────────────────────────
def _ease(k):
    k = float(np.clip(k, 0, 1))
    return k * k * (3 - 2 * k)


def _pop(k):
    """0 -> 1 with a small overshoot."""
    k = float(np.clip(k, 0, 1))
    return 1 + 2.4 * (k - 1) ** 3 + 1.4 * (k - 1) ** 2


def field_card(state):
    """state = (unroll 0..1, field 1, field 2, field 3 each 0..1)."""
    unroll, *fields = state
    sh = Sheet()
    sh.text((540, 268), "ONE LAP", 138)
    k = _ease(unroll)
    u = np.linspace(0, 1, 240)
    a = 2 * np.pi * u
    ring = np.stack([540 + 330 * np.sin(a), 850 - 330 * np.cos(a)], 1)
    line = np.stack([np.full_like(u, 250.0), 430 + 860 * u], 1)
    pts = [tuple(p) for p in ring * (1 - k) + line * k]
    sh.line(pts, "#4C5160", 62)
    for i in range(0, 236, 10):
        sh.line(pts[i:i + 5], "#FFFFFF", 7)
    length, w = 860 * (91.4 / 314.2), 160
    for i, f in enumerate(fields):
        if f <= 0:
            continue
        y0 = 430 + i * length
        x0 = 440 + (1 - _pop(f)) * 700
        sh.rect(x0, y0 + 5, x0 + w, y0 + length - 5, 14, "#4E9C46", INK, 7)
        for z0, z1 in ((9, 36), (length - 36, length - 9)):  # end zones
            sh.rect(x0 + 10, y0 + z0, x0 + w - 10, y0 + z1, 4, "#2F6F36")
        for j in range(1, 8):
            yy = y0 + 36 + j * (length - 72) / 8
            sh.line([(x0 + 18, yy), (x0 + w - 18, yy)], "#FFFFFF", 6 if j == 4 else 3)
        sh.text((x0 + w + 130, y0 + length / 2), str(i + 1), 170 * max(0.2, _pop(f)), INK)
    return sh


# ── S02: what is not on the circle ───────────────────────────────────────────────────────
def signs_overlay(state):
    """state = three (shown 0..1, struck 0..1) pairs: a traffic light, a corner, something in the way."""
    sh = Sheet(None)
    words = ("no lights", "no corners", "nothing in the way")
    for i in range(3):
        k, cut = state[2 * i], state[2 * i + 1]
        if k <= 0:
            continue
        z = _pop(k)
        cx, cy = 215 + 325 * i, 430
        r = 140 * z
        sh.circle((cx, cy + 12), r, "#1F2430")
        sh.circle((cx, cy), r, CARD, INK, 12)

        def P(x, y):
            return (cx + x * z, cy + y * z)

        if i == 0:  # a traffic light
            sh.rect(*P(-38, -86), *P(38, 86), 24 * z, INK)
            for j, col in enumerate((RED, AMBER, GREEN)):
                sh.circle(P(0, -52 + 52 * j), 21 * z, col)
        elif i == 1:  # a road with a sharp corner
            road = [P(-30, 88), P(-30, -28), P(86, -28)]
            sh.line(road, "#4C5160", 58 * z)
            for seg in ((P(-30, 78), P(-30, 48)), (P(-30, 24), P(-30, -6)), (P(0, -28), P(30, -28)),
                        (P(54, -28), P(80, -28))):
                sh.line(list(seg), "#FFFFFF", 7 * z)
        else:  # a cone
            sh.poly([P(-18, -80), P(18, -80), P(56, 52), P(-56, 52)], "#FF7A1A")
            sh.poly([P(-31, -34), P(31, -34), P(42, 4), P(-42, 4)], "#FFFFFF")
            sh.rect(*P(-78, 50), *P(78, 78), 10 * z, "#FF7A1A")
        if cut > 0:
            a, b = np.array(P(-100, -100)), np.array(P(100, 100))
            sh.line([tuple(a), tuple(a + (b - a) * _ease(cut))], RED, 26 * z)
        if cut >= 1:
            label = words[i] if i < 2 else "clear road"
            w = font(46, "ExtraBold").getlength(label) / S + 52
            sh.rect(cx - w / 2, cy + r + 30, cx + w / 2, cy + r + 106, 20, INK)
            sh.text((cx, cy + r + 67), label, 46, "#FFFFFF", "ExtraBold")
    return sh


# ── S02: the drivers' rule, as a checklist ───────────────────────────────────────────────
def _tick(sh, x, y, k):
    """A green marker tick drawn stroke by stroke in the box whose corner is (x, y)."""
    sh.rect(x, y, x + 120, y + 120, 24, CARD, INK, 10)
    if k <= 0:
        return
    a, b, c = np.array((x + 24.0, y + 58)), np.array((x + 54.0, y + 94)), np.array((x + 142.0, y - 22))
    pts = [tuple(a), tuple(a + (b - a) * min(1, k / 0.35))]
    if k > 0.35:
        pts.append(tuple(b + (c - b) * min(1, (k - 0.35) / 0.65)))
    sh.line(pts, "#25A244", 30)


def rules_card(state):
    """state = (row 1 written 0..1, tick 1, row 2 written 0..1, tick 2)."""
    r1, t1, r2, t2 = state
    sh = Sheet("#2F6F68")
    sh.rect(66, 250, 1014, 1340, 60, "#255A54")
    sh.rect(70, 232, 1010, 1318, 56, "#C08A55")
    sh.rect(112, 330, 968, 1272, 22, CARD)
    sh.rect(400, 190, 680, 300, 30, "#AEB4BF", INK, 8)  # the clip
    sh.rect(340, 276, 740, 366, 22, "#C9CED8", INK, 8)
    sh.circle((540, 236), 20, INK)
    sh.text((540, 462), "DRIVER'S RULE", 92)
    sh.text((540, 548), "same for all 25", 50, GREY, "Bold")
    sh.line([(180, 616), (900, 616)], "#D9D2C0", 6)
    for y in (850, 1090):
        sh.line([(180, y + 120), (900, y + 120)], "#D9D2C0", 6)
    rows = ((690, r1, t1, ("Drive slow", "and steady")), (950, r2, t2, ("Drive safely",)))
    for y, wr, tk, lines in rows:
        _tick(sh, 170, y, tk)
        if wr > 0:
            dx = (1 - _ease(wr)) * 120
            for j, ln in enumerate(lines):
                yy = y + 60 + (j - (len(lines) - 1) / 2) * 86
                sh.text((345 + dx, yy), ln, 74, INK, "ExtraBold", "lm")
    if r1 > 0.6:  # a speed roundel
        z = _pop((r1 - 0.6) / 0.4)
        sh.circle((850, 750), 70 * z, CARD, RED, 17 * z)
        sh.text((850, 750), "30", 62 * z)
        sh.text((850, 850), "km/h", 34, GREY, "Bold")
    if r2 > 0.6:  # two cars and the room between them
        sh.car(400, 1190, 130, AMBER)
        sh.car(760, 1190, 130)
        sh.line([(490, 1158), (670, 1158)], INK, 9)
        for x, d in ((490, 1), (670, -1)):
            sh.line([(x + d * 28, 1136), (x, 1158), (x + d * 28, 1180)], INK, 9)
    return sh


# ── S02: how far one brake tap travels ───────────────────────────────────────────────────
def ripple_overlay(state):
    """state = (hardest braking so far of five cars, the one that eased off first; faded 0..1)."""
    b, done = state[:-1], state[-1]
    sh = Sheet(None)
    sh.rect(70, 196, 1010, 600, 44, "#1F2430")
    sh.rect(70, 184, 1010, 588, 44, CARD)
    sh.text((540, 248), "HOW HARD EACH CAR BRAKED", 48, INK, "ExtraBold")
    tops = []
    for i in range(5):  # the traffic drives to the right: the first to brake is rightmost
        x = 884 - 172 * i
        h = 190 * float(np.clip(b[i], 0, 1))
        sh.rect(x - 52, 300, x + 52, 490, 18, "#EFE9DA")
        if h > 8:
            sh.rect(x - 52, 490 - h, x + 52, 490, min(18, h / 2), RED)
        tops.append((x, 490 - h - 22))
        sh.car(x, 566, 108, AMBER if i == 0 else CARD)
    if done > 0:  # the falling line over the bars, and its verdict
        n = max(2, int(done * 40))
        xs = np.linspace(tops[0][0], tops[-1][0], 40)[:n]
        ys = np.interp(xs, [p[0] for p in tops][::-1], [p[1] for p in tops][::-1])
        if len(xs) > 1:
            sh.line(list(zip(xs, ys)), "#25A244", 14)
        if done >= 1:
            sh.rect(250, 618, 830, 718, 50, "#25A244")
            sh.text((540, 668), "it fades out", 58, "#FFFFFF", "ExtraBold")
    return sh


# ── S03: the second run ──────────────────────────────────────────────────────────────────
BLUE = "#2D62E8"


def clapper_card(state):
    """state = (arm closed 0..1, bounce px). A film clapper: take two."""
    k, jolt = state
    sh = Sheet("#26304A")
    for i, y in enumerate(range(180, 1760, 130)):  # slow studio stripes
        sh.rect(60, y, 1020, y + 62, 31, "#2C3857")
    y = 640 + jolt
    sh.rect(150, y + 24, 950, y + 604, 40, "#131826")
    sh.rect(140, y, 940, y + 580, 40, "#222733", "#F5EFE1", 8)
    sh.text((540, y + 245), "RUN 2", 210, "#F5EFE1")
    sh.line([(200, y + 400), (880, y + 400)], "#F5EFE1", 5)
    sh.text((540, y + 487), "same circle, same rule", 58, "#C9CEDB", "Bold")

    def bar(angle):
        """A striped clapper arm hinged at its left end."""
        a = np.radians(angle)
        u, v = np.array([np.cos(a), -np.sin(a)]), np.array([np.sin(a), np.cos(a)])
        o = np.array([140.0, y - 4])

        def P(s, t):
            return tuple(o + u * s - v * t)

        sh.poly([P(0, 0), P(800, 0), P(800, 104), P(0, 104)], "#F5EFE1")
        for j in range(6):
            s0 = 30 + 135 * j
            sh.poly([P(s0, 6), P(s0 + 66, 6), P(s0 + 126, 98), P(s0 + 60, 98)], "#131826")

    sh.rect(140, y - 4, 940, y + 14, 6, "#F5EFE1")
    bar(30 * (1 - float(np.clip(k, 0, 1)) ** 2))
    sh.circle((176, y - 40), 26, "#AEB4BF", "#131826", 8)
    return sh


# ── S03: where "you" are ─────────────────────────────────────────────────────────────────
def you_tag(state):
    """state = (shown 0..1, x, y of the point under the arrow)."""
    k, x, y = state
    sh = Sheet(None)
    if k > 0:
        z = _pop(k)
        sh.poly([(x, y), (x - 52 * z, y - 74 * z), (x + 52 * z, y - 74 * z)], BLUE)
        sh.rect(x - 150 * z, y - 226 * z, x + 150 * z, y - 70 * z, 54 * z, BLUE, "#FFFFFF", 9 * z)
        sh.text((x, y - 148 * z), "YOU", 108 * max(0.2, z), "#FFFFFF")
    return sh


# ── S03: less room for everyone ──────────────────────────────────────────────────────────
def room_overlay(state):
    """state = (shown 0..1, squeeze 0..1): the same three drivers with 25 and with 30 on the circle
    (gaps in true proportion to the car, no figures)."""
    k, sq = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = 180 - (1 - _ease(k)) * 700
    sh.rect(60, top + 12, 1020, top + 612, 46, "#1F2430")
    sh.rect(60, top, 1020, top + 600, 46, CARD)
    car, g25, g30 = 124, 272, 207
    for row, (label, gap, col) in enumerate((("25 cars", g25, GREY),
                                             ("30 cars", g25 + (g30 - g25) * _ease(sq), "#E8403A"))):
        y = top + 242 + row * 270
        sh.text((102, y - 162), label, 60, INK, "ExtraBold", "lm")
        sh.rect(90, y - 2, 990, y + 20, 11, "#4C5160")
        xs = [540 - (car + gap), 540, 540 + (car + gap)]
        for x in xs:
            sh.car(x, y, car, BLUE if x == 540 else CARD)
        x0, x1, ya = xs[1] + car / 2 + 10, xs[2] - car / 2 - 10, y - 46
        sh.rect(x0, ya - 30, x1, ya + 30, 16, "#FFE1A8" if row == 0 else "#FFD2CF")
        sh.line([(x0 + 8, ya), (x1 - 8, ya)], col, 9)
        for x, d in ((x0 + 8, 1), (x1 - 8, -1)):
            sh.line([(x + d * 28, ya - 22), (x, ya), (x + d * 28, ya + 22)], col, 9)
    return sh


# ── S03: the guess ───────────────────────────────────────────────────────────────────────
OPTIONS = (("A", "a little", "slower", 0.45), ("B", "stays the", "same", 1.0), ("C", "the whole", "circle stops", 0.0))


def quiz_overlay(state):
    """state = (title 0..1, A, B, C shown 0..1, lane clock s, which one pulses or -1
    [, verdict 0..1: A and B leave, C takes the middle and is stamped IT JAMS])."""
    title, *shown, clock, pulse = state[:6]
    verdict = state[6] if len(state) > 6 else 0.0
    sh = Sheet(None)
    if title > 0:
        z = _pop(title)
        sh.rect(540 - 440 * z, 232 - 82 * z + 10, 540 + 440 * z, 232 + 62 * z + 10, 70 * z, "#11141C")
        sh.rect(540 - 440 * z, 232 - 82 * z, 540 + 440 * z, 232 + 62 * z, 70 * z, INK)
        sh.text((540, 222), "WHAT HAPPENS?", 82 * max(0.2, z), "#FFFFFF")
    for i, (letter, l1, l2, speed) in enumerate(OPTIONS):
        k = shown[i]
        if k <= 0:
            continue
        x = (1 - _pop(k)) * 1100
        y = 350 + i * 260
        if verdict > 0:
            v = _ease(min(1.0, verdict * 1.6))
            if i < 2:
                x -= v * 1200
            else:
                y -= v * 400
        sh.rect(60 + x, y + 12, 1020 + x, y + 236, 40, "#1F2430")
        edge = RED if verdict > 0.4 and i == 2 else AMBER if pulse == i else None
        sh.rect(60 + x, y, 1020 + x, y + 224, 40, CARD, edge, 18 if edge else 0)
        sh.circle((144 + x, y + 112), 56, AMBER if pulse == i else INK)
        sh.text((144 + x, y + 112), letter, 66, "#FFFFFF")
        # a strip of road whose cars move at this future's speed
        road = Image.new("RGB", (420 * S, 150 * S), "#4C5160")
        d = ImageDraw.Draw(road)
        run = clock * 260 * speed
        for j in range(8):
            xx = (j * 90 + run) % 720 - 120
            d.rectangle([xx * S, 128 * S, (xx + 46) * S, 136 * S], fill="#FFFFFF")
        mini = Sheet.__new__(Sheet)
        mini.im, mini.d = road, d
        for j in range(3):
            if speed:
                xx = (j * 175 + run) % 525 - 55
            else:
                xx = 90 + 118 * j
            mini.car(xx, 112, 112, BLUE if j == 1 else CARD)
            if not speed:  # brake lamps, glowing
                d.ellipse([(xx - 74) * S, 56 * S, (xx - 44) * S, 86 * S], fill="#FF9A94")
                d.ellipse([(xx - 68) * S, 62 * S, (xx - 50) * S, 80 * S], fill=RED)
        mask = Image.new("L", road.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, road.width - 1, road.height - 1], 26 * S, fill=255)
        sh.im.paste(road, (int((232 + x) * S), int((y + 37) * S)), mask)
        sh.text((686 + x, y + 80), l1, 50, INK, "ExtraBold", "lm")
        sh.text((686 + x, y + 146), l2, 50, RED if i == 2 else INK, "Black", "lm")
    return sh


def verdict_overlay(state):
    """The quiz's answer: the quiz sheet, then the rubber stamp."""
    sh = quiz_overlay((*state[:6], state[6]))
    k = float(np.clip((state[6] - 0.45) / 0.35, 0, 1))
    if k > 0:
        _stamp(sh, "IT JAMS", (540, 830), k)
    return sh


# ── S04: your own speed, stop and go ─────────────────────────────────────────────────────
def trace_overlay(state):
    """state = (shown 0..1, speeds km/h so far (tuple, one per step), steps in the whole trace,
    stops marked: tuple of step indices)."""
    k, trace, total, stops = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = 184 - (1 - _ease(k)) * 700
    sh.rect(60, top + 12, 1020, top + 542, 46, "#11141C")
    sh.rect(60, top, 1020, top + 530, 46, INK)
    sh.text((108, top + 66), "YOUR SPEED", 56, "#FFFFFF", "ExtraBold", "lm")
    x0, x1, y0, y1 = 150, 962, top + 430, top + 160
    for kmh in (0, 10, 20):
        y = y0 + (y1 - y0) * kmh / 24
        sh.line([(x0, y), (x1, y)], RED if kmh == 0 else "#3A4152", 9 if kmh == 0 else 4)
        sh.text((x0 - 22, y), str(kmh), 40, RED if kmh == 0 else "#8B93A6", "Bold", "rm")
    sh.text((962, top + 66), "km/h", 40, "#8B93A6", "Bold", "rm")
    if len(trace) > 1:
        pts = [(x0 + (x1 - x0) * i / (total - 1), y0 + (y1 - y0) * min(v, 24) / 24) for i, v in enumerate(trace)]
        sh.line(pts, "#6EA2FF", 16)
        for i in stops:
            if i < len(pts):
                x, y = pts[i]
                sh.rect(x - 88, y + 22, x + 88, y + 92, 22, RED)
                sh.text((x, y + 56), "STOP", 46, "#FFFFFF")
        x, y = pts[-1]
        sh.circle((x, y), 26, "#FFFFFF")
        sh.circle((x, y), 17, BLUE)
    return sh


# ── S04: cars one way, the jam the other ─────────────────────────────────────────────────
def ring_card(state):
    """state = (angles rad, brake flags, index of you, jam angle at first and now (unwrapped),
    cars arrow 0..1, jam arrow 0..1)."""
    angles, braking, me, k0, k1, cars_k, jam_k = state
    sh = Sheet()
    cx, cy, r = 540, 860, 340

    def P(a, rr=r):
        return cx + rr * np.cos(a), cy - rr * np.sin(a)

    sh.circle((cx, cy), r + 52, "#4C5160")
    sh.circle((cx, cy), r - 52, PAPER)
    if jam_k > 0 and k0 - k1 > 0.03:  # where the jam has been
        n = max(2, int((k0 - k1) / 0.03))
        sh.line([P(a, r - 92) for a in np.linspace(k0, k1, n)], "#F5B7B2", 26)
    for i, (a, b) in enumerate(zip(angles, braking)):
        x, y = P(a)
        col = RED if b else BLUE if i == me else CARD
        if b:
            sh.circle((x, y), 37, "#FF9A94")
        sh.circle((x, y), 28, col, INK, 7)
        if i == me:
            sh.circle((x, y), 44, None, BLUE, 12)

    def arrow(a_from, a_to, rr, col, width):
        aa = np.linspace(a_from, a_to, 40)
        sh.line([P(a, rr) for a in aa], col, width)
        d = np.sign(a_to - a_from)
        tip = P(a_to + d * 0.16, rr)
        sh.poly([tip, P(a_to, rr + width * 1.5), P(a_to, rr - width * 1.5)], col)

    if cars_k > 0:
        sh.text((540, 262), "cars go this way", 70, INK, "ExtraBold")
        for base in (np.radians(14), np.radians(142)):
            arrow(base, base + np.radians(58) * _ease(cars_k), r + 112, INK, 24)
    if jam_k > 0:
        z = _pop(jam_k)
        sh.text((540, 1306), "the jam goes back", 78 * max(0.2, z), RED)
        arrow(k1 - 0.08, k1 - 0.08 - 0.85 * _ease(jam_k), r - 150, RED, 34)
    sh.text((cx, cy), "30", 150, "#B8AE96")
    return sh


# ── S05: the room each driver lost ───────────────────────────────────────────────────────
def _top_car(sh, cx, y0, length, body, lamps=False):
    """A car seen from above, nose up, from y0 (nose) down."""
    w = length * 0.46
    sh.rect(cx - w / 2 + 8, y0 + 12, cx + w / 2 + 8, y0 + length + 12, w * 0.3, "#3B3F4C")
    for dy in (0.17, 0.72):
        for sx in (-1, 1):
            sh.rect(cx + sx * w * 0.52 - 12, y0 + length * dy, cx + sx * w * 0.52 + 12, y0 + length * (dy + 0.15), 8,
                    "#14171F")
    sh.rect(cx - w / 2, y0, cx + w / 2, y0 + length, w * 0.3, body, INK, 7)
    sh.rect(cx - w * 0.37, y0 + length * 0.27, cx + w * 0.37, y0 + length * 0.42, 16, "#7FA7D9", INK, 4)
    sh.rect(cx - w * 0.34, y0 + length * 0.73, cx + w * 0.34, y0 + length * 0.83, 12, "#7FA7D9", INK, 4)
    for sx in (-1, 1):
        sh.rect(cx + sx * w * 0.3 - 17, y0 + length - 17, cx + sx * w * 0.3 + 17, y0 + length - 5, 5,
                RED if lamps else "#8E3A36")


def measure_card(state):
    """state = (the gap closes from 25 cars' to 30 cars' 0..1, '2 m' 0..1, half a car 0..1,
    swell px of the lost stretch)."""
    shrink, two, half, swell = state
    sh = Sheet()
    m_px, car = 62.0, 3.9 * 62.0
    you_nose = 1010.0
    rear25, rear30 = you_nose - 8.7 * m_px, you_nose - 6.6 * m_px
    rear = rear25 + (rear30 - rear25) * _ease(shrink)
    sh.rect(110, 0, 440, PH, 0, "#4C5160")
    for y in range(30, PH, 130):
        sh.rect(130, y, 142, y + 70, 6, "#FFFFFF")
        sh.rect(408, y, 420, y + 70, 6, "#FFFFFF")
    _top_car(sh, 275, rear - car, car, CARD)
    _top_car(sh, 275, you_nose, car, BLUE)
    if shrink > 0:  # where the car ahead used to end, and the stretch that has gone, set beside the road
        for x in range(150, 400, 44):
            sh.line([(x, rear25), (x + 20, rear25)], "#FFC93C", 9)
        sh.rect(500 - swell, rear25 - swell, 700 + swell, rear + swell, 8 + swell, "#FFC93C")
        sh.line([(440, rear25), (500, rear25)], "#E0A100", 8)
        sh.line([(440, rear), (500, rear)], "#E0A100", 8)
    # the tape: the gap in front of you
    x = 540
    sh.line([(x, rear + 22), (x, you_nose - 8)], INK, 12)
    for y in (rear + 14, you_nose):
        sh.line([(x - 40, y), (x + 40, y)], INK, 10)
    later = shrink > 0.5
    sh.text((800, (rear + you_nose) / 2 + 50), "30 cars" if later else "25 cars", 92, RED if later else INK)
    sh.text((800, (rear + you_nose) / 2 + 142), "your gap", 50, GREY, "Bold")
    if two > 0:
        z = _pop(two)
        ym = (rear25 + rear30) / 2
        sh.text((870, ym), "2 m", 150 * max(0.2, z), INK)
    if half > 0:  # half a car slid into the stretch
        k = _ease(half)
        x0 = 600
        top, bot = rear25 + 4, rear30 - 4
        piece = Sheet(None)
        _top_car(piece, x0, bot - car / 2, car, "#FFFDF7")
        right = int((500 + 200 * k) * S)  # wiped in from the road's side
        crop = piece.im.crop((0, int(top * S), right, int(bot * S)))
        sh.im.paste(crop, (0, int(top * S)), crop)
        if half >= 1:
            sh.rect(480, rear25 - 190, 930, rear25 - 60, 60, INK)
            sh.text((705, rear25 - 125), "half a car", 78, "#FFFFFF")
    return sh


# ── S05: the pedals, one moment apart ────────────────────────────────────────────────────
def _panel(sh, title, shown):
    top = 184 - (1 - _ease(shown)) * 700
    sh.rect(60, top + 12, 1020, top + 470, 46, "#11141C")
    sh.rect(60, top, 1020, top + 458, 46, CARD)
    sh.text((540, top + 62), title, 50, INK, "ExtraBold")
    return top


def late_overlay(state):
    """state = (shown, car-ahead pedal so far (tuple 0..1), your pedal so far, steps in all,
    index the car ahead starts, index you start, bracket 0..1)."""
    k, ahead, you, total, i0, i1, br = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = _panel(sh, "FOOT ON THE BRAKE", k)
    x0, x1 = 370, 970
    for row, (label, data, col) in enumerate((("car ahead", ahead, AMBER), ("you", you, BLUE))):
        base = top + 235 + row * 170
        sh.text((100, base - 36), label, 48, col if row else "#B97400", "ExtraBold", "lm")
        sh.line([(x0, base), (x1, base)], "#D9D2C0", 8)
        if len(data) > 1:
            pts = [(x0 + (x1 - x0) * i / (total - 1), base - 105 * v) for i, v in enumerate(data)]
            sh.poly(pts + [(pts[-1][0], base), (pts[0][0], base)], "#FFD9D5")
            sh.line(pts, RED, 12)
    if br > 0:
        xa, xb = (x0 + (x1 - x0) * i / (total - 1) for i in (i0, i1))
        y = top + 458 + 56
        z = _ease(br)
        for x, y0 in ((xa, top + 235), (xb, top + 405)):
            for yy in range(int(y0), int(y - 20), 34):
                sh.line([(x, yy), (x, yy + 14)], INK, 6)
        sh.rect(xa - 150, y - 6, xa + 300 + (xb - xa), y + 92, 46, RED)
        sh.text(((xa - 150 + xa + 300 + xb - xa) / 2, y + 43), "a moment late", 56 * max(0.4, z), "#FFFFFF")
    return sh


# ── S05: the room in front ───────────────────────────────────────────────────────────────
def room_bars(state):
    """state = (shown, metres in front with 25 cars, with 30 cars or -1, word under them or '')."""
    k, g25, g30, word = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = _panel(sh, "ROOM IN FRONT OF YOU", k)
    rows = [("25 cars", g25, "#25A244")]
    if g30 >= 0:
        rows.append(("30 cars", g30, RED))
    for row, (label, g, col) in enumerate(rows):
        y = top + 190 + row * 150 + (60 if len(rows) == 1 else 0)
        sh.text((100, y), label, 48, INK, "ExtraBold", "lm")
        sh.rect(310, y - 40, 970, y + 40, 22, "#EFE9DA")
        end = 310 + 660 * float(np.clip(g / 10.0, 0.05, 1))
        sh.rect(310, y - 40, end, y + 40, 22, col)
        sh.car(end - 66, y + 30, 100, CARD)
    if word:
        w = font(58, "ExtraBold").getlength(word) / S + 90
        sh.rect(540 - w / 2, top + 490, 540 + w / 2, top + 590, 50, "#25A244" if len(rows) == 1 else RED)
        sh.text((540, top + 539), word, 58, "#FFFFFF", "ExtraBold")
    return sh


# ── S05: how hard each car braked ────────────────────────────────────────────────────────
def chain_overlay(state):
    """state = (shown, hardest braking so far per car (tuple, the tapping car first), the same with 25
    cars (tuple, may be empty), line 'it fades out' 0..1, stamp STOP 0..1). The second car is you."""
    k, bars, ghost, fade, stop = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = _panel(sh, "HOW HARD EACH CAR BRAKED", k)
    n = len(bars)
    step = 860 / n
    tops = []
    for i, b in enumerate(bars):  # the traffic drives to the right: the first to brake is rightmost
        x = 970 - step * (i + 0.5)
        h = 215 * float(np.clip(b, 0, 1))
        sh.rect(x - step * 0.34, top + 115, x + step * 0.34, top + 330, 16, "#EFE9DA")
        if h > 8:
            sh.rect(x - step * 0.34, top + 330 - h, x + step * 0.34, top + 330, min(16, h / 2), RED)
        if i < len(ghost) and ghost[i] > 0:
            yg = top + 330 - 215 * ghost[i]
            sh.line([(x - step * 0.36, yg), (x + step * 0.36, yg)], "#11141C", 10)
        tops.append((x, top + 330 - h - 22))
        sh.car(x, top + 392, step * 0.72, AMBER if i == 0 else BLUE if i == 1 else CARD)
    sh.text((970 - step * 1.5, top + 426), "you", 36, BLUE, "ExtraBold")
    if ghost:
        sh.line([(100, top + 426), (150, top + 426)], "#11141C", 10)
        sh.text((168, top + 426), "with 25 cars", 36, GREY, "Bold", "lm")
    if fade > 0:
        xs = np.linspace(tops[0][0], tops[-1][0], 40)[: max(2, int(fade * 40))]
        ys = np.interp(xs, [p[0] for p in tops][::-1], [p[1] for p in tops][::-1])
        sh.line(list(zip(xs, ys)), "#25A244", 14)
        if fade >= 1:
            sh.rect(250, top + 490, 830, top + 590, 50, "#25A244")
            sh.text((540, top + 539), "it fades out", 58, "#FFFFFF", "ExtraBold")
    if stop > 0:
        _stamp(sh, "STOP", (330, top + 620), min(1.0, stop))
    return sh


# ── S05: not bit by bit ──────────────────────────────────────────────────────────────────
def bit_card(state):
    """state = (steps drawn 0..1, crossed out 0..1)."""
    steps, cross = state
    sh = Sheet()
    sh.text((540, 330), "slower, bit by bit?", 88, INK)
    sh.line([(150, 520), (150, 1180), (960, 1180)], INK, 14)
    sh.text((150, 475), "speed", 52, GREY, "Bold")
    sh.text((780, 1245), "more cars", 52, GREY, "Bold")
    sh.poly([(985, 1180), (945, 1156), (945, 1204)], INK)
    sh.poly([(150, 500), (126, 540), (174, 540)], INK)
    pts = []
    for i in range(6):
        pts += [(190 + 125 * i, 620 + 82 * i), (315 + 125 * i, 620 + 82 * i)]
    n = max(0, int(steps * len(pts)))
    if n > 1:
        sh.line(pts[:n], "#2D62E8", 22)
    for i in range(int(steps * 6)):
        sh.car(252 + 125 * i, 606 + 82 * i, 96, CARD)
    if cross > 0:
        for a, b in (((210, 580), (930, 1120)), ((930, 580), (210, 1120))):
            c = _ease(min(1.0, cross * 2 if a[0] < 500 else cross * 2 - 1))
            if c > 0:
                sh.line([a, (a[0] + (b[0] - a[0]) * c, a[1] + (b[1] - a[1]) * c)], RED, 46)
    return sh


# ── S05: the same tap on two circles ─────────────────────────────────────────────────────
def _mix(a, b, k):
    a, b = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) for c in (a, b))
    return "#%02X%02X%02X" % tuple((a + (b - a) * float(np.clip(k, 0, 1))).astype(int))


def twin_card(state):
    """state = (angles, braking 0..1, tap shown, verdict 0..1) for 25 cars, then the same for 30."""
    sh = Sheet()
    for row, (angles, brakes, tap, verdict) in enumerate((state[:4], state[4:])):
        cy, r = 500 + row * 590, 200
        cx = 330
        sh.circle((cx, cy), r + 34, "#4C5160")
        sh.circle((cx, cy), r - 34, PAPER)
        for i, (a, b) in enumerate(zip(angles, brakes)):
            x, y = cx + r * np.cos(a), cy - r * np.sin(a)
            if b > 0.15:
                sh.circle((x, y), 18 + 17 * b, "#FF9A94")
            sh.circle((x, y), 18, _mix("#FFFDF7", RED, b * 1.3), INK, 5)
            if i == 0 and tap:
                sh.circle((x, y), 40, None, "#E08A00", 11)
        sh.text((cx, cy), str(len(angles)), 120, INK)
        sh.text((790, cy - 112), f"{len(angles)} cars", 80, INK)
        if tap:
            sh.rect(668, cy - 40, 912, cy + 44, 42, AMBER)
            sh.text((790, cy + 1), "one tap", 50, INK, "ExtraBold")
        if verdict > 0:
            z = _pop(verdict)
            col, word = ("#25A244", "dies out") if row == 0 else (RED, "JAM")
            sh.rect(790 - 160 * z, cy + 130 - 55 * z, 790 + 160 * z, cy + 130 + 55 * z, 40, col)
            sh.text((790, cy + 130), word, (64 if row == 0 else 84) * max(0.2, z), "#FFFFFF")
    sh.line([(110, 795), (970, 795)], "#CFC6AF", 6)
    return sh


# ── S06: were they careless? ─────────────────────────────────────────────────────────────
def careless_card(state):
    """state = (phone, coffee, dozing shown 0..1, struck 0..1, the NO stamp 0..1, shake px)."""
    *shown, cross, no, dx = state
    sh = Sheet()
    sh.text((540 + dx, 330), "CARELESS", 150)
    sh.text((540 + dx, 480), "DRIVERS?", 150)
    labels = ("on the phone", "sipping", "dozing")
    for i, k in enumerate(shown):
        if k <= 0:
            continue
        z = _pop(k)
        cx, cy = 215 + 325 * i + dx, 790
        sh.circle((cx, cy + 14), 145 * z, "#D9D2C0")
        sh.circle((cx, cy), 145 * z, CARD, INK, 12)

        def P(x, y):
            return (cx + x * z, cy + y * z)

        if i == 0:  # a phone
            sh.rect(*P(-46, -84), *P(46, 84), 20 * z, INK)
            sh.rect(*P(-34, -64), *P(34, 58), 6 * z, "#7FA7D9")
            sh.circle(P(0, 71), 7 * z, CARD)
        elif i == 1:  # a coffee cup
            sh.circle(P(52, 14), 34 * z, None, INK, 15 * z)
            sh.rect(*P(-62, -30), *P(52, 74), 24 * z, "#C08A55", INK, 9 * z)
            for x in (-34, 8):
                sh.line([P(x, -52), P(x + 14, -70), P(x, -90)], GREY, 9 * z)
        else:  # dozing
            for x, y, size in ((-48, 40, 112), (14, -10, 82), (58, -56, 58)):
                sh.text(P(x, y), "Z", size * max(0.2, z), "#2D62E8")
        sh.text((cx, cy + 205), labels[i], 44, GREY, "Bold")
        if cross > 0:
            a, b = np.array(P(-104, -104)), np.array(P(104, 104))
            sh.line([tuple(a), tuple(a + (b - a) * _ease(cross))], RED, 30)
    if no > 0:
        _stamp(sh, "NO.", (540 + dx, 1170), no)
    return sh


def told_overlay(state):
    """state = (shown, tick safely 0..1, tick steady 0..1, speeds km/h so far, steps in all,
    'and they did' 0..1)."""
    k, safe, steady, trace, total, did = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = _panel(sh, "WHAT THEY WERE TOLD", k)
    for row, (label, tk) in enumerate((("drive safely", safe), ("keep a steady speed", steady))):
        y = top + 122 + row * 112
        sh.rect(110, y, 184, y + 74, 18, CARD, INK, 8)
        if tk > 0:
            a, b, c = np.array((122.0, y + 36)), np.array((142.0, y + 60)), np.array((200.0, y - 12))
            pts = [tuple(a), tuple(a + (b - a) * min(1, tk / 0.35))]
            if tk > 0.35:
                pts.append(tuple(b + (c - b) * min(1, (tk - 0.35) / 0.65)))
            sh.line(pts, "#25A244", 20)
        sh.text((232, y + 37), label, 56, INK, "ExtraBold", "lm")
    base = top + 420
    sh.text((110, base - 40), "their speed", 38, GREY, "Bold", "lm")
    sh.line([(370, base), (970, base)], "#D9D2C0", 6)
    if len(trace) > 1:
        pts = [(370 + 600 * i / (total - 1), base - 2.7 * v) for i, v in enumerate(trace)]
        sh.line(pts, "#2D62E8", 14)
        sh.circle(pts[-1], 17, "#2D62E8", CARD, 6)
    if did > 0:
        z = _pop(did)
        sh.rect(540 - 260 * z, top + 540 - 55 * z, 540 + 260 * z, top + 540 + 55 * z, 55 * z, "#25A244")
        sh.text((540, top + 540), "and they did", 62 * max(0.2, z), "#FFFFFF", "ExtraBold")
    return sh


def tap_tag(state):
    """state = (shown 0..1, x, y of the point under the arrow)."""
    k, x, y = state
    sh = Sheet(None)
    if k > 0:
        z = _pop(k)
        sh.poly([(x, y), (x - 48 * z, y - 70 * z), (x + 48 * z, y - 70 * z)], AMBER)
        sh.rect(x - 150 * z, y - 214 * z, x + 150 * z, y - 66 * z, 54 * z, AMBER, "#FFFFFF", 9 * z)
        sh.text((x, y - 140 * z), "tap", 104 * max(0.2, z), INK)
    return sh


def run_chip(state):
    """state = (cars on the circle or 0, shown 0..1, verdict 0..1)."""
    n, k, verdict = state
    sh = Sheet(None)
    if not n or k <= 0:
        return sh
    z = _pop(k)
    sh.rect(540 - 300 * z, 262 - 92 * z + 12, 540 + 300 * z, 262 + 92 * z + 12, 80 * z, "#11141C")
    sh.rect(540 - 300 * z, 262 - 92 * z, 540 + 300 * z, 262 + 92 * z, 80 * z, CARD)
    sh.text((540, 262), f"{n} cars", 118 * max(0.2, z), INK)
    if verdict > 0:
        v = _pop(verdict)
        word, col = ("nobody noticed", "#25A244") if n == 25 else ("the whole circle did", RED)
        sh.rect(540 - 410 * v, 466 - 66 * v, 540 + 410 * v, 466 + 66 * v, 66 * v, col)
        sh.text((540, 466), word, 74 * max(0.2, v), "#FFFFFF")
    return sh


# ── S07: your road tips too ──────────────────────────────────────────────────────────────
def tipping_card(state):
    """state = (five cars set on the plank, each 0..1, the plank tipping 0..1)."""
    *cars, tip = state
    sh = Sheet("#26304A")
    sh.text((540, 330), "your highway", 108, "#F5EFE1")
    sh.text((540, 470), "has a tipping point", 80, "#FFC93C", "ExtraBold")
    pivot = (610, 1090)
    sh.poly([(pivot[0], pivot[1] + 8), (pivot[0] - 150, 1260), (pivot[0] + 150, 1260)], "#AEB4BF")
    sh.rect(90, 1250, 990, 1292, 20, "#131826")
    sh.rect(96, 1092, 168, 1252, 10, "#6E7586")  # the block the loaded end rests on
    top = Sheet(None)
    top.rect(80, 1048, 1010, 1090, 18, "#F5EFE1", "#131826", 6)
    for i, k in enumerate(cars):
        if k > 0:
            fall = (1 - min(1.0, k)) ** 2
            top.car(190 + 176 * i, 1050 - 360 * fall, 164, AMBER if i == 4 else CARD)
    turned = top.im.rotate(-19 * _ease(tip), Image.BICUBIC, center=(pivot[0] * S, pivot[1] * S))
    sh.im.paste(turned, (0, 0), turned)
    sh.circle(pivot, 20, "#131826")
    return sh


def clock_overlay(state):
    """state = (shown 0..1, minute 40..50, word shown 0..1, stopped flag)."""
    k, minute, word, jam = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = 190 - (1 - _ease(k)) * 700
    sh.rect(180, top + 12, 900, top + 282, 60, "#05070B")
    sh.rect(180, top, 900, top + 270, 60, "#11141C")
    sh.text((505, top + 138), f"7:{minute:02d}", 200, "#FFFFFF")
    sh.text((815, top + 172), "AM", 60, "#8B93A6", "ExtraBold")
    if word > 0:
        z = _pop(word)
        text, col = ("stop and go", RED) if jam else ("flowing", "#25A244")
        w = (font(80, "Black").getlength(text) / S + 110) / 2
        sh.rect(540 - w * z, top + 380 - 72 * z, 540 + w * z, top + 380 + 72 * z, 72 * z, col)
        sh.text((540, top + 380), text, 80 * max(0.2, z), "#FFFFFF")
    return sh


def fill_overlay(state):
    """state = (shown 0..1, how full the road is 0..1, word shown 0..1, the word)."""
    k, f, word, text = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    top = _panel(sh, "CARS ON THE ROAD", k)
    x0, x1, y0, y1, line = 120, 960, top + 215, top + 330, 0.72
    over = f > line
    sh.rect(x0, y0, x1, y1, 40, "#EFE9DA")
    sh.rect(x0, y0, x0 + (x1 - x0) * f, y1, 40, RED if over else "#25A244")
    for i in range(int(f * 9)):
        sh.car(x0 + 58 + i * 92, y1 - 22, 82, CARD)
    xl = x0 + (x1 - x0) * line
    for yy in range(int(top + 150), int(top + 370), 36):
        sh.line([(xl, yy), (xl, yy + 16)], INK, 11)
    sh.text((xl, top + 405), "tipping point", 48, INK, "ExtraBold")
    if word > 0:
        z = _pop(word)
        w = (font(66, "Black").getlength(text) / S + 100) / 2
        sh.rect(540 - w * z, top + 540 - 60 * z, 540 + w * z, top + 540 + 60 * z, 60 * z, RED if over else "#25A244")
        sh.text((540, top + 540), text, 66 * max(0.2, z), "#FFFFFF")
    return sh


# ── S08: not slowly: it tips ─────────────────────────────────────────────────────────────
def tips_card(state):
    """state = (the slow fill drawn 0..1, crossed out 0..1, the plank shown 0..1, tipping 0..1)."""
    fill, cross, shown, tip = state
    sh = Sheet()
    sh.text((540, 270), "fills up slowly?", 90, INK)
    sh.rect(150, 400, 930, 620, 50, CARD, INK, 12)
    if fill > 0:
        sh.rect(170, 420, 170 + 740 * fill, 600, 34, "#FFB0A8")
        for i in range(int(fill * 6)):
            sh.car(235 + 122 * i, 548, 108, CARD)
    if cross > 0:
        for j, (a, b) in enumerate((((190, 380), (890, 650)), ((890, 380), (190, 650)))):
            c = _ease(float(np.clip(cross * 2 - j, 0, 1)))
            if c > 0:
                sh.line([a, (a[0] + (b[0] - a[0]) * c, a[1] + (b[1] - a[1]) * c)], RED, 40)
    if shown > 0:
        drop = (1 - _ease(shown)) * 900
        pivot = (610, int(940 + drop))  # clear of the captions
        sh.poly([(pivot[0], pivot[1] + 8), (pivot[0] - 130, pivot[1] + 150), (pivot[0] + 130, pivot[1] + 150)],
                "#8B93A6")
        sh.rect(96, pivot[1] + 2, 168, pivot[1] + 142, 10, "#6E7586")
        sh.rect(90, pivot[1] + 140, 990, pivot[1] + 182, 20, INK)
        top = Sheet(None)
        top.rect(80, pivot[1] - 42, 1010, pivot[1], 18, INK)
        for i in range(5):
            top.car(190 + 176 * i, pivot[1] - 40, 164, AMBER if i == 4 else CARD)
        turned = top.im.rotate(-19 * _ease(tip), Image.BICUBIC, center=(pivot[0] * S, pivot[1] * S))
        sh.im.paste(turned, (0, 0), turned)
        sh.circle(pivot, 20, "#C9CED8", INK, 6)
    if tip >= 1:
        sh.rect(250, 1155, 830, 1305, 70, RED)
        sh.text((540, 1230), "it tips", 100, "#FFFFFF")
    return sh


def flow_chip(state):
    """state = (cars on the circle, shown 0..1, 'flows again' 0..1)."""
    n, k, flows = state
    sh = Sheet(None)
    if k <= 0:
        return sh
    z = _pop(k)
    sh.rect(540 - 300 * z, 262 - 92 * z + 12, 540 + 300 * z, 262 + 92 * z + 12, 80 * z, "#11141C")
    sh.rect(540 - 300 * z, 262 - 92 * z, 540 + 300 * z, 262 + 92 * z, 80 * z, CARD)
    sh.text((540, 262), f"{n} cars", 118 * max(0.2, z), INK)
    if flows > 0:
        v = _pop(flows)
        sh.rect(540 - 300 * v, 466 - 66 * v, 540 + 300 * v, 466 + 66 * v, 66 * v, "#25A244")
        sh.text((540, 466), "flows again", 74 * max(0.2, v), "#FFFFFF")
    return sh


# ── S08: the two suspects ────────────────────────────────────────────────────────────────
def who_overlay(state):
    """state = (question 0..1, then (shown, x, y) under the arrow for 'braked?' and for 'joined?')."""
    q, ka, xa, ya, kb, xb, yb = state
    sh = Sheet(None)
    if q > 0:
        z = _pop(q)
        sh.rect(540 - 470 * z, 270 - 130 * z + 12, 540 + 470 * z, 270 + 130 * z + 12, 70 * z, "#05070B")
        sh.rect(540 - 470 * z, 270 - 130 * z, 540 + 470 * z, 270 + 130 * z, 70 * z, INK)
        sh.text((540, 222), "who caused", 96 * max(0.2, z), "#FFFFFF")
        sh.text((540, 332), "the jam?", 96 * max(0.2, z), "#FFC93C")
    for k, x, y, text, col, ink in ((ka, xa, ya, "braked?", AMBER, INK), (kb, xb, yb, "joined?", BLUE, "#FFFFFF")):
        if k <= 0:
            continue
        z = _pop(k)
        sh.poly([(x, y), (x - 48 * z, y - 70 * z), (x + 48 * z, y - 70 * z)], col)
        sh.rect(x - 195 * z, y - 206 * z, x + 195 * z, y - 66 * z, 54 * z, col, "#FFFFFF", 9 * z)
        sh.text((x, y - 137 * z), text, 86 * max(0.2, z), ink)
    return sh


# ── the screen-pinned sheet ──────────────────────────────────────────────────────────────
class Card:
    def __init__(self, scene, clock, draw, state, y):
        size = (m.config.pixel_width, m.config.pixel_height)

        @lru_cache(maxsize=None)
        def texture(st):
            a = np.asarray(draw(st).out(size).convert("RGBA")).copy()
            a.setflags(write=False)
            return a

        h = W.layout.FRAME_H + 0.04
        im = m.ImageMobject(texture(state(0.0))).scale_to_fit_height(h)
        shown = {"st": state(0.0)}

        def upd(x):
            t = clock()
            k = float(y(t))
            x.move_to(np.array([0.0, -k * (h + 0.4), 0.0]))
            if k < 1.0:
                st = state(t)
                if st != shown["st"]:
                    shown["st"] = st
                    x.paint = x.paint.but(texture=texture(st))

        upd(im)
        im.add_updater(upd)
        scene.add_fixed_in_frame_mobjects(im)
