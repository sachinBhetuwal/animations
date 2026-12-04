"""The cartoon cast. Every function draws onto an ink.Canvas around a centre (x, y)."""

from __future__ import annotations

import numpy as np

from ink import INK, PAPER, T, P, blob, ell, rrect, smooth

WHITE = (253, 250, 242)
SUN, SUN_D, EARTH, LAND = (250, 176, 30), (236, 120, 20), (50, 142, 214), (96, 176, 84)
HOLE, VIOLET = (28, 20, 44), (124, 82, 190)
SKIN, SKIN_D = (246, 186, 150), (206, 124, 104)
PLUM, WOOD, WOOD_D = (128, 52, 104), (186, 122, 66), (128, 80, 44)
WIG, RED, ORANGE = (188, 178, 170), (222, 66, 52), (238, 140, 10)
CYAN, GREY, DARK = (22, 168, 204), (150, 148, 160), (84, 80, 96)


# ---------------------------------------------------------------- faces

def eye(c, x, y, r, look=(0.0, 0.0), lid=0.0, lid_color=None, closed=False, pupil=0.5, rim=INK, w=4.5):
    if closed:
        c.line(ell(x, y + r * 0.25, r * 0.9, r * 0.6, 200, 340), w * 1.2, rim, curve=False)
        return
    ball = ell(x, y, r, r * 1.08)
    c.shape(ball, WHITE, 0.98, w, rim, jitter=0.4, edge=0.05)
    px, py = x + look[0] * r * 0.45, y + look[1] * r * 0.45
    c.dot(px, py, r * pupil)
    c.dot(px - r * pupil * 0.32, py - r * pupil * 0.38, r * pupil * 0.3, WHITE)
    if lid > 0:
        cut = y - r * 1.1 + 2.2 * r * lid
        top = ell(x, y, r * 1.03, r * 1.12)
        top[:, 1] = np.minimum(top[:, 1], cut)
        c.flat(top, lid_color or SKIN)
        half = r * np.sqrt(max(1 - ((cut - y) / (r * 1.08)) ** 2, 0.05))
        c.line(ell(x, y, r, r * 1.08, 180, 360)[:], w, rim)
        c.line(P((x - half, cut), (x + half, cut)), w * 1.15, rim)


def mouth(c, x, y, w, kind="smile", color=INK, lw=6):
    if kind == "smile":
        c.line(ell(x, y - w * 0.45, w, w * 0.75, 40, 140), lw, color)
    elif kind == "frown":
        c.line(ell(x, y + w * 0.55, w, w * 0.65, 230, 310), lw, color)
    elif kind == "flat":
        c.line(P((x - w * 0.6, y + 3), (x + w * 0.6, y - 3)), lw, color)
    elif kind == "wavy":
        xs = np.linspace(-w * 0.8, w * 0.8, 30)
        c.line(np.stack([x + xs, y + 7 * np.sin(xs / w * 7)], 1), lw, color)
    elif kind == "o":
        c.shape(ell(x, y, w * 0.34, w * 0.44), (70, 28, 40), 1.0, lw * 0.8, color)
    elif kind == "whistle":
        c.shape(ell(x, y, w * 0.18, w * 0.2), (70, 28, 40), 1.0, lw * 0.8, color)
    elif kind in ("open", "grin"):
        h = w * (0.9 if kind == "open" else 0.62)
        pts = np.vstack([smooth(P((x - w, y - h * 0.18), (x, y - h * 0.04), (x + w, y - h * 0.22))),
                         ell(x, y - h * 0.2, w, h, 0, 180)])
        c.shape(pts, (90, 28, 46), 1.0, lw, color)
        c.flat(ell(x + w * 0.08, y + h * 0.5, w * 0.46, h * 0.24), (236, 110, 120))


def brow(c, x, y, w, tilt, color=INK, lw=8):
    c.line(P((x - w, y + tilt), (x, y - abs(tilt) * 0.25 - 3), (x + w, y - tilt)), lw, color, curve=True)


def limb(c, pts, w=16, color=INK, hand=0, hand_color=None):
    p = smooth(np.asarray(pts, float))
    c.line(p, w, color, taper=False, jitter=0.7, passes=1, alpha=1.0)
    if hand:
        c.shape(ell(p[-1, 0], p[-1, 1], hand), hand_color or WHITE, 0.95, 5, jitter=0.5)


# ---------------------------------------------------------------- sky

def sun(c, x, y, r, face="smile", shades=False, rays=True, skip=(), shift=(0.0, 0.0)):
    c.glow(x, y, r * 1.5, (255, 196, 70), 0.34)
    if rays:
        for k in range(14):
            deg = (k * 360 / 14 + 8) % 360
            if skip and skip[0] < deg < skip[1]:
                continue
            a = np.radians(deg)
            far = r * (1.52 if k % 2 == 0 else 1.34)
            tri = P((x + r * 1.1 * np.cos(a - 0.13), y + r * 1.1 * np.sin(a - 0.13)),
                    (x + far * np.cos(a), y + far * np.sin(a)),
                    (x + r * 1.1 * np.cos(a + 0.13), y + r * 1.1 * np.sin(a + 0.13)))
            c.shape(tri, SUN_D, 0.8, 4.5)
    body = ell(x, y, r)
    c.shape(body, SUN, 0.95, 8)
    c.glow(x - r * 0.35, y - r * 0.4, r * 0.4, (255, 232, 140), 0.75)
    if face is None:
        return
    x, y = x + shift[0] * r, y + shift[1] * r
    ex, ey, er = r * 0.34, y - r * 0.18, r * 0.17
    if shades:
        for s in (-1, 1):
            lens = rrect(x + s * ex - er * 1.45, ey - er * 0.85, x + s * ex + er * 1.45, ey + er * 1.15, er * 0.7)
            c.shape(lens, (36, 32, 52), 1.0, 6)
            c.line(P((x + s * ex - er * 0.8, ey + er * 0.45), (x + s * ex - er * 0.2, ey - er * 0.4)), 6, (190, 214, 240))
        c.line(P((x - ex + er * 1.4, ey - 4), (x + ex - er * 1.4, ey - 4)), 8)
    elif face == "shy":
        for s in (-1, 1):
            eye(c, x + s * ex, ey, er, look=(-0.9 * 1, 0.5))
            brow(c, x + s * ex, ey - er * 1.75, er, -s * 9)
    else:
        for s in (-1, 1):
            eye(c, x + s * ex, ey, er)
    if face == "shy":
        for s in (-1, 1):
            c.glow(x + s * r * 0.58, y + r * 0.16, r * 0.19, (236, 70, 60), 0.75, r * 0.12)
        mouth(c, x, y + r * 0.35, r * 0.22, "wavy", lw=7)
    elif face == "squashed":
        mouth(c, x, y + r * 0.4, r * 0.25, "o", lw=7)
    else:
        mouth(c, x, y + r * 0.42, r * 0.34, face, lw=7)


def hole(c, x, y, r, face="confused", ring=True, seed=3, look=(0.0, 0.0)):
    """The black hole: a scribbled ink ball with a violet halo and a face."""
    c.glow(x, y, r * 1.42, VIOLET, 0.5)
    if ring:
        c.line(ell(x, y + r * 0.05, r * 1.42, r * 0.38, -18, 198, -12), max(r * 0.05, 4), (226, 120, 40))
    body = blob(x, y, r, 0.035, 14, seed)
    c.shape(body, HOLE, 1.0, max(r * 0.045, 4), edge=0.1)
    g = np.random.default_rng(seed)
    for _ in range(46):
        a = g.uniform(0, 2 * np.pi)
        rr = r * g.uniform(0.8, 1.05)
        arc = ell(x, y, rr, rr * g.uniform(0.9, 1.0), np.degrees(a), np.degrees(a) + g.uniform(35, 85))
        c.line(arc, max(r * 0.018, 2), (14, 8, 26) if _ % 3 else (110, 80, 160), alpha=0.8, passes=1, jitter=2.0)
    if ring:
        c.line(ell(x, y + r * 0.05, r * 1.42, r * 0.38, 4, 176, -12), max(r * 0.06, 5), ORANGE)
    ex, ey, er = r * 0.33, y - r * 0.2, r * 0.21
    lw = max(r * 0.035, 3.5)
    mc = WHITE
    for s in (-1, 1):
        px = x + s * ex
        if face == "wheeze":
            c.shape(ell(px, ey, er), WHITE, 0.98, lw)
            t = np.linspace(0, 4.6 * np.pi, 90)
            c.line(np.stack([px + er * 0.8 * t / t[-1] * np.cos(t), ey + er * 0.8 * t / t[-1] * np.sin(t)], 1), lw * 0.9)
        elif face == "offended":
            eye(c, px, ey, er, look=(0.0, 0.25), lid=0.5, lid_color=(74, 58, 110), w=lw)
        elif face == "sup":
            eye(c, px, ey, er, look=look, lid=0.42, lid_color=(74, 58, 110), w=lw)
        else:
            k = 1.18 if (face == "confused" and s > 0) else 1.0
            eye(c, px, ey - (8 * r / 150 if k > 1 else 0), er * k, look=look, w=lw, pupil=0.36 if face == "confused" else 0.5)
    if face == "confused":
        brow(c, x - ex, ey - er * 1.5, er * 0.9, 3, mc, lw * 1.5)
        brow(c, x + ex, ey - er * 2.0, er * 0.9, -er * 0.5, mc, lw * 1.5)
        mouth(c, x, y + r * 0.34, r * 0.22, "wavy", mc, lw * 1.2)
    elif face == "slurp":
        for s in (-1, 1):
            brow(c, x + s * ex, ey - er * 1.55, er, s * er * 0.5, mc, lw * 1.6)
        mouth(c, x, y + r * 0.26, r * 0.34, "open", mc, lw * 1.2)
    elif face == "wheeze":
        mouth(c, x, y + r * 0.42, r * 0.2, "o", mc, lw * 1.3)
    elif face == "offended":
        for s in (-1, 1):
            brow(c, x + s * ex, ey - er * 1.45, er, s * er * 0.35, mc, lw * 1.6)
        mouth(c, x, y + r * 0.4, r * 0.24, "frown", mc, lw * 1.4)
    elif face == "sup":
        brow(c, x - ex, ey - er * 1.7, er, -er * 0.2, mc, lw * 1.6)
        brow(c, x + ex, ey - er * 1.5, er, 0, mc, lw * 1.6)
        mouth(c, x + r * 0.06, y + r * 0.36, r * 0.24, "smile", mc, lw * 1.4)
    else:
        mouth(c, x, y + r * 0.38, r * 0.24, "flat", mc, lw * 1.4)


def earth(c, x, y, r, face="smile", legs=None, arms=None, seed=5):
    """legs / arms: lists of point lists in units of r, from the centre."""
    for group, w, foot in ((legs, 0.13, True), (arms, 0.11, False)):
        for pts in group or []:
            p = np.array(pts, float) * r + (x, y)
            limb(c, p, r * w)
            if foot:
                d = p[-1] - p[-2]
                a = np.degrees(np.arctan2(d[1], d[0]))
                c.shape(ell(p[-1, 0], p[-1, 1], r * 0.14, r * 0.24, rot=a), (222, 66, 52), 0.95, 4.5)
            else:
                c.shape(ell(p[-1, 0], p[-1, 1], r * 0.15), WHITE, 0.95, 4.5)
    c.shape(ell(x, y, r), EARTH, 0.9, max(r * 0.07, 4))
    for dx, dy, rr, sd in ((-0.5, -0.52, 0.34, 1), (0.58, -0.3, 0.3, 2), (0.42, 0.62, 0.28, 3), (-0.7, 0.36, 0.22, 4)):
        c.shape(blob(x + dx * r, y + dy * r, rr * r, 0.3, 9, seed + sd), LAND, 0.9, 3, solid=False)
    c.line(ell(x, y, r), max(r * 0.07, 4), passes=1)
    ex, ey, er = r * 0.33, y - r * 0.12, r * 0.23
    if face == "chill":
        for s in (-1, 1):
            lens = rrect(x + s * ex - er * 1.25, ey - er * 0.8, x + s * ex + er * 1.25, ey + er * 1.0, er * 0.65)
            c.shape(lens, (36, 32, 52), 1.0, 5)
            c.line(P((x + s * ex - er * 0.7, ey + er * 0.35), (x + s * ex - er * 0.15, ey - er * 0.35)), 4.5, (190, 214, 240))
        c.line(P((x - ex + er * 1.2, ey - 3), (x + ex - er * 1.2, ey - 3)), 6)
        mouth(c, x + r * 0.2, y + r * 0.42, r * 0.34, "whistle")
    else:
        for s in (-1, 1):
            eye(c, x + s * ex, ey, er, pupil=0.3 if face == "scared" else 0.5)
        if face == "scared":
            for s in (-1, 1):
                brow(c, x + s * ex, ey - er * 1.6, er * 0.9, -s * er * 0.5, lw=6)
            mouth(c, x, y + r * 0.5, r * 0.62, "o", lw=6)
        else:
            mouth(c, x, y + r * 0.42, r * 0.28, face)


def planet(c, x, y, r, color, face="o", bands=False, seed=9, squash=1.0, rot=0.0):
    pts = ell(x, y, r * squash, r / squash ** 0.5, rot=rot)
    c.shape(pts, color, 0.92, 5)
    g = np.random.default_rng(seed)
    for _ in range(3):
        a, d = g.uniform(0, 6.28), g.uniform(0.45, 0.7)
        if bands:
            c.line(ell(x, y - r * 0.2 + _ * r * 0.38, r * 0.7, r * 0.16, 20, 160), 4, (190, 120, 40), alpha=0.7)
        else:
            c.line(ell(x + r * d * np.cos(a), y + r * d * np.sin(a), r * 0.13), 3.5, (110, 104, 116), alpha=0.8, passes=1)
    for s in (-1, 1):
        eye(c, x + s * r * 0.3, y - r * 0.1, r * 0.2, pupil=0.35)
    mouth(c, x, y + r * 0.45, r * 0.4, face, lw=4.5)


# ---------------------------------------------------------------- people

def person(c, t: T, arms=(((-62, 18), (-78, 70)), ((62, 18), (78, 70))), legs=(((-34, 140), (-46, 205)), ((34, 140), (46, 205))),
           face="smile", hair="tuft", shirt=(222, 66, 52), mug=None, look=(0.0, 0.0), w=13):
    """A stick figure; (0, 0) is the neck, head above. arms/legs are two local points after the root."""
    s = t.s
    for l in legs:
        p = t(P((0, 82), *l))
        limb(c, p, w * s)
    torso = t(P((-20, 2), (20, 2), (27, 86), (-27, 86)))
    c.shape(smooth(torso, True, 6), shirt, 0.92, 5 * s)
    for i, a in enumerate(arms):
        p = t(P(((-1) ** (i + 1) * 17, 14), *a))
        limb(c, p, w * 0.85 * s, hand=11 * s, hand_color=SKIN)
    hx, hy = t((0, -52))
    R = 54 * s
    c.shape(ell(hx, hy, R, R * 1.04), SKIN, 0.8, 6 * s)
    if hair == "tuft":
        for k, (dx, ln) in enumerate(((-16, 30), (0, 42), (18, 28))):
            c.line(t(P((dx * 0.6, -102), (dx, -112 - ln * 0.4), (dx + 18, -106 - ln))), 7 * s, curve=True)
    elif hair == "cap":
        cap = np.vstack([ell(hx, hy - R * 0.22, R * 1.06, R * 0.9, 180, 360)])
        c.shape(cap, (22, 120, 190), 0.95, 5 * s)
        c.line(P((hx - R * 1.35, hy - R * 0.18), (hx + R * 1.06, hy - R * 0.22)), 12 * s, (22, 90, 150))
    for sd in (-1, 1):
        ex, ey = hx + sd * R * 0.36, hy - R * 0.02
        eye(c, ex, ey, R * 0.2, look=look, w=3.5 * s)
        if face in ("scared", "o"):
            brow(c, ex, ey - R * 0.38, R * 0.18, -sd * 7 * s, lw=5 * s)
    mouth(c, hx, hy + R * 0.48, R * 0.32, {"scared": "o"}.get(face, face), lw=5 * s)
    if mug:
        mx, my = t(mug)
        coffee_mug(c, mx, my, s)


def coffee_mug(c, x, y, s=1.0, rot=0.0, steam=True, spill=False):
    t = T(x, y, s, rot)
    c.line(t(ell(30, 2, 20, 18, -100, 100)), 9 * s)
    c.shape(t(P((-28, -30), (28, -30), (25, 28), (14, 34), (-14, 34), (-25, 28))), WHITE, 0.97, 5 * s)
    c.shape(t(ell(0, -30, 28, 9)), (120, 74, 44), 0.95, 4.5 * s)
    c.flat(t(P((-24, -4), (25, -4), (24, 9), (-23, 9))), CYAN, 0.7)
    if steam:
        for dx in (-10, 12):
            ys = np.linspace(-46, -96, 20)
            c.line(t(np.stack([dx + 8 * np.sin(ys / 11), ys], 1)), 4 * s, GREY, alpha=0.75, passes=1)
    if spill:
        c.shape(t(smooth(P((-12, -34), (-44, -62), (-78, -68), (-102, -50), (-74, -48), (-44, -40), (-16, -26)), True)),
                (150, 90, 50), 0.9, 4 * s)
        for dx, dy, rr in ((-118, -30, 9), (-96, -12, 6), (-128, -66, 5)):
            c.shape(t(ell(dx, dy, rr, rr * 1.3, rot=30)), (150, 90, 50), 0.9, 3.5 * s)


def wig(c, t: T, back=True, front=True, seed=21):
    """Newton's long curls, around a head centred on (0, 0) with radius about 90."""
    s = t.s
    g = np.random.default_rng(seed)

    def curl(x, y, r, a):
        c.shape(t(blob(x, y, r, 0.07, 9, int(g.integers(1e6)))), WIG, 0.88, 4.5 * s)
        q = np.linspace(0.3, 2.6 * np.pi, 46)
        rr = r * 0.72 * (1 - q / (3.2 * np.pi))
        c.line(t(np.stack([x + rr * np.cos(a * q), y + rr * np.sin(q)], 1)), 3 * s, (108, 96, 100), alpha=0.85, passes=1)

    if back:
        c.shape(t(smooth(P((0, -128), (86, -112), (134, -44), (142, 56), (168, 130), (112, 164), (66, 112), (0, 96),
                           (-66, 112), (-112, 164), (-168, 130), (-142, 56), (-134, -44), (-86, -112)), True)), WIG, 0.88, 6 * s)
        for sd in (-1, 1):
            for x, y, r in ((118, -40, 34), (134, 20, 36), (126, 80, 38), (152, 128, 32), (104, 134, 34), (92, -94, 30)):
                curl(sd * x, y, r, sd)
    if front:
        for x, y, r, a in ((-34, -104, 38, -1), (34, -106, 38, 1), (-78, -78, 33, -1), (78, -80, 33, 1),
                           (-100, -34, 26, -1), (100, -36, 26, 1)):
            curl(x, y, r, a)


def newton_head(c, t: T, wigged=True, face="smile", look=(0.0, 0.0)):
    s = t.s
    if wigged:
        wig(c, t, front=False)
    c.shape(t(ell(0, 2, 86, 100)), SKIN, 0.78, 6 * s)
    if not wigged:
        c.glow(*t((-30, -62)), 26 * s, (255, 244, 232), 0.9, 16 * s)
        for sd in (-1, 1):
            for k in range(4):
                c.line(t(P((sd * 80, -18 + k * 14), (sd * (106 + k * 4), -30 + k * 20), (sd * (118 + k * 2), -12 + k * 24))),
                       4.5 * s, (140, 130, 134), curve=True, passes=1)
        for dx in (-12, 6, 20):
            c.line(t(P((dx, -96), (dx + 8, -126), (dx + 26, -134))), 3.5 * s, (120, 110, 116), curve=True, passes=1)
    for k, y in enumerate((-60, -45)):
        c.line(t(smooth(P((-34 + k * 8, y), (0, y - 6), (34 - k * 8, y)))), 3 * s, SKIN_D, passes=1)
    for sd in (-1, 1):
        ex, ey = t((sd * 36, -14))
        eye(c, ex, ey, 17 * s, look=look, w=3.5 * s)
        bx, by = t((sd * 40, -40))
        tilt = {"smug": (-9 if sd > 0 else 3), "shock": sd * 10, "strain": -sd * 11}.get(face, sd * 3)
        for k in (0, 1):
            brow(c, bx, by + k * 5 * s, 24 * s, tilt * s, (150, 142, 146), 8 * s)
        c.line(t(P((sd * 56, -6), (sd * 72, -2))), 3 * s, SKIN_D, passes=1)
        c.line(t(P((sd * 54, 6), (sd * 68, 18))), 3 * s, SKIN_D, passes=1)
        c.glow(*t((sd * 50, 28)), 20 * s, (232, 96, 84), 0.4, 13 * s)
    nose = t(smooth(P((-8, -22), (-12, 8), (-24, 34), (-12, 48), (10, 46), (20, 34), (12, 20), (8, -4))))
    c.flat(np.vstack([nose, nose[:1]]), (240, 158, 128), 0.95)
    c.line(nose, 5.5 * s)
    mx, my = t((2, 68))
    if face == "shock":
        mouth(c, mx, my + 4 * s, 34 * s, "o", lw=6 * s)
    elif face == "strain":
        c.shape(t(rrect(-34, 56, 36, 80, 10)), WHITE, 1.0, 5 * s)
        c.line(t(P((-32, 68), (34, 68))), 3 * s)
        for dx in (-17, 1, 18):
            c.line(t(P((dx, 58), (dx, 78))), 3 * s)
    elif face == "smug":
        mouth(c, mx + 4 * s, my, 30 * s, "smile", lw=6 * s)
    else:
        mouth(c, mx, my, 28 * s, "smile", lw=6 * s)
    if wigged:
        wig(c, t, back=False)


def newton_coat(c, t: T):
    """Torso below a head at (0, 0)."""
    s = t.s
    c.shape(t(smooth(P((-44, 90), (-96, 128), (-112, 230), (-118, 300), (0, 314), (118, 300), (112, 230), (96, 128), (44, 90), (0, 108)), True, 8)),
            PLUM, 0.9, 6.5 * s)
    c.line(t(P((-6, 180), (-10, 306))), 5 * s)
    for y in (196, 232, 268):
        c.shape(t(ell(14, y, 9)), (240, 190, 60), 1.0, 3.5 * s)
    for k, (y, w) in enumerate(((172, 28), (146, 36), (118, 44))):
        c.shape(t(smooth(P((-w * 0.55, y - 28), (-w, y + 4), (-w * 0.35, y + 20), (0, y + 8), (w * 0.35, y + 20), (w, y + 4), (w * 0.55, y - 28)), True, 8)),
                WHITE, 0.98, 4.5 * s)


def newton_leg(c, t: T, hip, knee, foot, flip=1):
    s = t.s
    limb(c, t(P(hip, knee)), 44 * s, (92, 40, 78))
    limb(c, t(P(knee, foot)), 28 * s, (226, 218, 208))
    c.line(t(P(knee, foot)), 5 * s, passes=1, jitter=2.0)
    fx, fy = foot
    c.shape(t(smooth(P((fx - 26 * flip, fy - 8), (fx + 14 * flip, fy - 20), (fx + 62 * flip, fy + 4), (fx + 54 * flip, fy + 22), (fx - 24 * flip, fy + 22)), True, 8)),
            (44, 36, 52), 1.0, 5 * s)
    c.shape(t(rrect(fx + 4 * flip - 12, fy - 18, fx + 4 * flip + 12, fy + 2, 4)), (240, 190, 60), 1.0, 3.5 * s)


def sleeve(c, t: T, pts, hand=True, point=None):
    s = t.s
    p = t(P(*pts))
    limb(c, p, 44 * s, INK)
    limb(c, p, 34 * s, PLUM)
    end = p[-1]
    c.shape(ell(end[0], end[1], 25 * s), WHITE, 1.0, 4 * s)
    if hand:
        c.shape(ell(end[0], end[1], 18 * s), SKIN, 0.9, 4 * s)
    if point is not None:
        tip = t(point)
        limb(c, P(end, tip), 17 * s, INK)
        limb(c, P(end, tip), 9 * s, SKIN)
