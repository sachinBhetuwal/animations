"""Props: vacuum hose, socket and plug, chair, apple, scale, tape, city, ice, switch."""

from __future__ import annotations

import numpy as np

from ink import INK, P, T, FONT, blob, ell, resample, rrect, smooth
import cast as C


def tube(c, pts, width, color, ribs=26, edge=6, end_width=None):
    """A ribbed hose along a smooth path."""
    p = resample(smooth(np.asarray(pts, float), n=40), 7.0)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    half = np.linspace(width, end_width or width, len(p))[:, None] / 2
    a, b = p + nrm * half, p - nrm * half
    for i in range(0, len(p) - 1, 6):
        j = min(i + 7, len(p) - 1)
        quad = np.vstack([a[i:j + 1], b[i:j + 1][::-1]])
        c.paper(quad)
        c.flat(quad, color, 0.95)
    for i in range(ribs // 7, len(p) - 2, max(ribs // 7, 1)):
        c.line(smooth(P(a[i], p[i] + d[i] * width * 0.16, b[i])), 4.5, (60, 56, 74), alpha=0.8, passes=1, jitter=0.5)
    c.line(a, edge, taper=False)
    c.line(b, edge, taper=False)


def nozzle(c, x, y, ang, s=1.0):
    """A wide vacuum mouth; (x, y) joins the hose and it opens toward `ang` (degrees)."""
    t = T(x, y, s, ang)
    c.shape(t(smooth(P((-6, -40), (46, -48), (104, -96), (128, -92), (128, 92), (104, 96), (46, 48), (-6, 40)), True, 6)), (232, 76, 60), 0.92, 6 * s)
    c.shape(t(ell(126, 0, 24, 92)), (36, 22, 40), 1.0, 6 * s)
    c.line(t(P((16, -34), (16, 34))), 5 * s)


def socket(c, x, y, s=1.0):
    t = T(x, y, s)
    c.shape(t(rrect(-74, -92, 74, 92, 22)), (252, 248, 238), 0.98, 6 * s)
    for dy in (-34, 34):
        for dx in (-22, 22):
            c.shape(t(rrect(dx - 7, dy - 18, dx + 7, dy + 18, 5)), (60, 52, 66), 1.0, 3 * s)


def plug(c, x, y, rot=0.0, s=1.0, prongs=True):
    """Points toward -x (into the wall); the cord leaves at (+70, 0)."""
    t = T(x, y, s, rot)
    if prongs:
        for dy in (-22, 22):
            c.shape(t(rrect(-98, dy - 8, -40, dy + 8, 5)), (230, 180, 80), 1.0, 4 * s)
    c.shape(t(smooth(P((-48, -46), (14, -46), (44, -24), (74, -15), (74, 15), (44, 24), (14, 46), (-48, 46)), True, 5)), (74, 70, 90), 0.95, 6 * s)


def cord(c, pts, w=15):
    p = smooth(np.asarray(pts, float), n=40)
    c.line(p, w + 8, INK, taper=False, passes=1)
    c.line(p, w - 3, (96, 90, 112), taper=False, passes=1, jitter=0.6)


def fist(c, x, y, rot=0.0, s=1.0, sleeve_color=(22, 150, 130)):
    """A cartoon fist gripping from below-right; the arm runs toward +y in local units."""
    t = T(x, y, s, rot)
    c.shape(t(smooth(P((-56, 74), (62, 70), (230, 900), (-90, 920)), True, 6)), sleeve_color, 0.9, 7 * s)
    c.shape(t(rrect(-66, 56, 70, 108, 16)), (250, 246, 236), 1.0, 6 * s)
    c.shape(t(smooth(P((-60, 66), (-76, 6), (-64, -40), (-24, -58), (30, -54), (66, -28), (74, 22), (58, 68)), True)), C.SKIN, 0.85, 7 * s)
    for k, dx in enumerate((-44, -8, 28)):
        c.shape(t(rrect(dx - 19, -70 + k * 3, dx + 19, -6 + k * 3, 17)), C.SKIN, 0.85, 5.5 * s)
    c.shape(t(smooth(P((-70, 10), (-36, -2), (6, 8), (22, 30), (-4, 40), (-50, 40)), True)), C.SKIN, 0.9, 6 * s)


def burst(c, x, y, r0, r1, n=9, color=INK, w=6, phase=0.0, a0=0.0, a1=360.0):
    for k in range(n):
        a = np.radians(a0 + (a1 - a0) * (k + 0.5) / n + phase)
        far = r1 * (1.0 if k % 2 == 0 else 0.8)
        c.line(P((x + r0 * np.cos(a), y + r0 * np.sin(a)), (x + far * np.cos(a), y + far * np.sin(a))), w, color, passes=1)


def star(c, x, y, r, color=(255, 198, 40), rot=0.0, pts=8):
    t = np.radians(np.linspace(0, 360, pts * 2, endpoint=False) + rot)
    rr = np.where(np.arange(pts * 2) % 2 == 0, r, r * 0.48)
    c.shape(np.stack([x + rr * np.cos(t), y + rr * np.sin(t)], 1), color, 0.95, 5)


def speed(c, a, b, n=3, gap=26, color=INK, w=5, bend=0.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    nrm = np.array((-d[1], d[0])) / np.linalg.norm(d)
    for k in range(n):
        o = nrm * (k - (n - 1) / 2) * gap
        cut = 0.1 * (k % 2)
        c.line(smooth(P(a + o + d * cut, a + o + d * 0.5 + nrm * bend, b + o - d * cut)), w, color, alpha=0.8, passes=1)


def apple(c, x, y, r, rot=0.0):
    t = T(x, y, r / 50, rot)
    c.shape(t(smooth(P((0, -36), (30, -50), (52, -22), (46, 24), (22, 50), (0, 42), (-22, 50), (-46, 24), (-52, -22), (-30, -50)), True)),
            (220, 50, 46), 0.95, 5.5)
    c.line(t(P((0, -34), (4, -56), (16, -68))), 6, (100, 64, 40), curve=True)
    c.shape(t(smooth(P((8, -58), (30, -78), (52, -66), (30, -52)), True)), C.LAND, 0.95, 4)
    c.line(t(P((-32, -8), (-26, -24), (-12, -32))), 6, (255, 210, 200), curve=True, passes=1)


def rocking_chair(c, t: T, front=False):
    s = t.s

    def beam(pts, w):
        p = t(smooth(np.asarray(pts, float)))
        c.line(p, (w + 8) * s, INK, taper=False, passes=1)
        c.line(p, (w - 4) * s, C.WOOD, taper=False, passes=1, jitter=0.5)

    if not front:
        for x in (-130, -78, -26):
            beam(((x - 30, 40), (x - 6, 330)), 16)
        beam(((-196, 66), (-130, 14), (-40, 2), (30, 30)), 28)
        beam(((-182, 40), (-150, 200), (-138, 360), (-150, 520)), 26)
    else:
        beam(((-160, 345), (0, 352), (140, 342)), 30)
        beam(((120, 345), (128, 440), (136, 524)), 24)
        beam(((-60, 262), (50, 250), (164, 256)), 24)
        beam(((150, 256), (140, 345)), 18)
        beam(((-270, 468), (-150, 530), (10, 548), (170, 522), (262, 462)), 30)


def digits(c, s, x, y, size, color, rot=0.0):
    c.text(s, x, y, size, color, rot, FONT)


def scale(c, x, y, s=1.0, reading="1 SUN"):
    """A bathroom scale seen a little from above; (x, y) is the middle of the top face."""
    t = T(x, y, s)
    c.glow(x, y + 96 * s, 300 * s, (90, 80, 90), 0.35, 34 * s)
    c.shape(t(smooth(P((-262, -6), (-250, 78), (-224, 96), (224, 96), (250, 78), (262, -6)), True, 4)), (170, 200, 214), 0.95, 6 * s)
    c.shape(t(smooth(P((-214, -48), (0, -54), (214, -48), (264, -10), (230, 8), (0, 16), (-230, 8), (-264, -10)), True)), (222, 238, 244), 0.97, 6 * s)
    c.shape(t(rrect(-130, 22, 130, 86, 14)), (172, 214, 150), 1.0, 5.5 * s)
    c.text(reading, *t((0, 54)), int(50 * s), (30, 54, 30))


def tape(c, a, b, text, s=1.0, flip_text=False):
    """A yellow measuring tape from a to b with ticks and its length printed along it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    ln = np.linalg.norm(d)
    d /= ln
    n = np.array((-d[1], d[0]))
    h = 34 * s
    quad = P(a + n * h, b + n * h, b - n * h, a - n * h)
    c.shape(np.vstack([resample(np.vstack([quad, quad[:1]]), 10.0)]), (255, 214, 50), 0.95, 5 * s, edge=0.15)
    for k, u in enumerate(np.arange(16, ln - 8, 26)):
        q = a + d * u
        c.line(P(q + n * h, q + n * h * (0.42 if k % 4 == 0 else 0.68)), 3.5, passes=1, jitter=0.3)
    ang = np.degrees(np.arctan2(d[1], d[0]))
    if ang > 90 or ang < -90:
        ang += 180
    mid = a + d * ln * 0.52 - n * h * 0.3 * (1 if d[0] >= 0 else -1) * -1
    c.text(text, mid[0], mid[1], int(38 * s), INK, ang)
    for q in (a, b):
        c.shape(ell(q[0], q[1], 14 * s), C.RED, 1.0, 4.5 * s)


def city(c, x, y, w):
    """A tiny town `w` px wide standing on y."""
    g = np.random.default_rng(8)
    u = x - w / 2
    cols = ((236, 110, 90), (90, 160, 214), (246, 190, 70), (120, 182, 120), (180, 140, 206))
    i = 0
    while u < x + w / 2 - 6:
        bw = min(g.uniform(20, 34), x + w / 2 - u)
        bh = g.uniform(0.24, 0.62) * w * (1.0 - 0.5 * abs(u + bw / 2 - x) / (w / 2))
        c.shape(P((u, y), (u, y - bh), (u + bw / 2, y - bh - (14 if i % 3 == 0 else 0)), (u + bw, y - bh), (u + bw, y)), cols[i % 5], 0.95, 3.2, jitter=0.4, passes=1)
        for wy in np.arange(y - bh + 12, y - 8, 17):
            c.dot(u + bw * 0.34, wy, 3.2)
            c.dot(u + bw * 0.7, wy, 3.2)
        u += bw
        i += 1
    c.line(P((x - w / 2 - 12, y + 2), (x + w / 2 + 12, y + 2)), 6)


def pedestal(c, x, top, bottom):
    """A column with a plump velvet cushion whose top is at `top`."""
    c.shape(P((x - 62, bottom), (x - 38, bottom - 30), (x - 30, top + 66), (x + 30, top + 66), (x + 38, bottom - 30), (x + 62, bottom)), (214, 196, 168), 0.95, 6)
    for dx in (-12, 12):
        c.line(P((x + dx, top + 84), (x + dx, bottom - 40)), 3.5, passes=1)
    c.shape(smooth(P((x - 148, top + 14), (x - 92, top - 6), (x, top + 6), (x + 92, top - 6), (x + 148, top + 14), (x + 120, top + 48),
                     (x + 146, top + 74), (x + 60, top + 68), (x, top + 78), (x - 60, top + 68), (x - 146, top + 74), (x - 120, top + 44)), True),
            (188, 40, 66), 0.95, 6)
    for sx in (-148, 146):
        c.line(P((x + sx, top + 72), (x + sx * 1.08, top + 112)), 6, (232, 176, 50))
        c.dot(x + sx * 1.08, top + 114, 10, (232, 176, 50))


def sparkle(c, x, y, r, color=(236, 160, 20)):
    c.line(P((x, y - r), (x, y + r)), 5, color, passes=1)
    c.line(P((x - r * 0.7, y), (x + r * 0.7, y)), 5, color, passes=1)


def note(c, x, y, s=1.0):
    t = T(x, y, s)
    c.shape(t(ell(0, 0, 20, 14, rot=-22)), INK, 1.0, 4 * s)
    c.line(t(P((17, -4), (20, -72))), 6 * s)
    c.line(t(P((20, -72), (42, -56), (44, -34))), 7 * s, curve=True)


def ice(c, x, y, w, h, seed=2):
    """A see-through ice cube drawn over whatever is already there."""
    t = np.array((x, y), float)
    out = smooth(P((-w, -h + 40), (-w + 40, -h), (0, -h - 8), (w - 36, -h + 4), (w, -h + 44), (w + 6, 0), (w - 4, h - 40), (w - 40, h),
                   (0, h + 6), (-w + 38, h - 2), (-w, h - 42), (-w - 6, 0)), True) + t
    c.flat(out, (150, 214, 250), 0.34)
    c.wash(out, (110, 190, 240), 0.14, edge=0.8)
    c.line(np.vstack([out, out[:6]]), 8, (226, 246, 255), taper=False)
    c.line(P((x - w + 34, y - h + 150), (x - w + 36, y - h + 46), (x - w + 120, y - h + 32)), 12, (255, 255, 255), curve=True, alpha=0.85, passes=1)
    c.line(P((x + w - 30, y + h - 130), (x + w - 38, y + h - 44)), 9, (255, 255, 255), alpha=0.7, passes=1)
    g = np.random.default_rng(seed)
    u = -w + 24
    while u < w - 30:
        iw, il = g.uniform(22, 40), g.uniform(26, 84)
        c.shape(P((x + u, y + h - 6), (x + u + iw / 2, y + h + il), (x + u + iw, y + h - 6)), (200, 236, 255), 0.85, 4, (226, 246, 255), solid=False)
        u += iw + g.uniform(12, 46)


def flake(c, x, y, r, color=(214, 240, 255)):
    for k in range(3):
        a = np.radians(60 * k + 12)
        c.line(P((x - r * np.cos(a), y - r * np.sin(a)), (x + r * np.cos(a), y + r * np.sin(a))), 4.5, color, passes=1)


def switch(c, x, y, s=1.0, on=False):
    t = T(x, y, s)
    c.shape(t(rrect(-72, -108, 72, 108, 20)), (236, 232, 222), 0.98, 6 * s)
    for dy in (-82, 82):
        c.dot(*t((0, dy)), 7 * s)
    c.shape(t(rrect(-24, -50, 24, 50, 8)), (70, 62, 80), 1.0, 4 * s)
    dy = -34 if on else 34
    c.shape(t(rrect(-19, dy - 26, 19, dy + 26, 9)), (250, 240, 200), 1.0, 5 * s)


def pencil(c, x, y, rot, s=1.0):
    """Tip at (x, y), the body running toward +x."""
    t = T(x, y, s, rot)
    c.shape(t(P((0, 0), (90, -38), (90, 38))), (240, 202, 150), 0.95, 6 * s)
    c.shape(t(P((0, 0), (30, -13), (30, 13))), INK, 1.0, 3 * s)
    c.shape(t(P((90, -38), (470, -38), (470, 38), (90, 38))), (250, 190, 40), 0.95, 6 * s)
    c.line(t(P((92, 0), (468, 0))), 4 * s)
    c.shape(t(P((470, -38), (516, -38), (516, 38), (470, 38))), (190, 196, 206), 0.95, 5 * s)
    c.shape(t(rrect(516, -38, 580, 38, 22)), (236, 120, 130), 0.95, 6 * s)


def beach_chair(c, t: T):
    s = t.s

    def beam(pts):
        c.line(t(P(*pts)), 30 * s, INK, taper=False, passes=1)
        c.line(t(P(*pts)), 18 * s, C.WOOD, taper=False, passes=1, jitter=0.4)

    beam(((-330, -230), (130, 250)))
    beam(((-300, 250), (120, -20)))
    cloth = smooth(P((-346, -246), (-250, -90), (-100, 80), (60, 170), (250, 176), (430, 120), (446, 168), (260, 244), (40, 240), (-150, 140), (-300, -40), (-392, -216)), True)
    c.shape(t(cloth), (252, 244, 226), 0.97, 6.5 * s)
    for k in range(6):
        u = k / 6
        a = np.array((-330, -222)) * (1 - u) + np.array((420, 138)) * u
        pts = smooth(P((-372, -226), (-275, -70), (-125, 108), (52, 205), (255, 210), (438, 144)))
        i, j = int(len(pts) * u), int(len(pts) * (u + 0.085))
        c.line(t(pts[i:j]), 52 * s, C.RED, alpha=0.82, passes=1, taper=False)
    c.line(t(cloth), 6.5 * s, passes=1)
    beam(((250, 220), (320, 330)))
    beam(((-300, 250), (-340, 330)))
