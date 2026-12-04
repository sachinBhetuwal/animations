"""The core explanation as clean 2D on the notebook page: python board/explain.py

x_belief  the wrong picture (Earth spirals in?)
x_sun     the Sun: the pull at each distance, arrows to scale (1/r²)
x_hole    the same mass squeezed small: the very same arrows
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from ink import INK, Canvas, P, blob, caption, ell  # noqa: E402

CYAN, RED, ORANGE = (22, 148, 190), (214, 60, 46), (240, 160, 24)
BLUE, GREEN, FAINT = (52, 134, 206), (90, 160, 90), (118, 108, 140)
C0 = np.array((540.0, 720.0))
SUN_R, ORBIT = 148.0, 400.0
EARTH_AT = -38.0  # degrees, y down


def polar(r, deg):
    a = np.radians(deg)
    return C0 + r * np.array((np.cos(a), np.sin(a)))


def pull(r):
    """Arrow length at r px from the middle: inverse square, 130 px at 230."""
    return 130.0 * (230.0 / r) ** 2


def arrow(c, a, b, color, w):
    d = b - a
    ln = np.linalg.norm(d)
    d = d / ln
    n = np.array((-d[1], d[0]))
    head = min(w * 2.7, ln * 0.55)
    c.line(P(a, b - d * head * 0.7), w, color, jitter=0.35, passes=1, taper=False, alpha=1.0)
    tri = P(b, b - d * head + n * head * 0.62, b - d * head - n * head * 0.62)
    c.flat(tri, color)
    c.line(np.vstack([tri, tri[:1]]), 2.6, color, jitter=0.25, passes=1, taper=False)


def dashed(c, pts, w=4.0, color=FAINT, on=3, off=2, alpha=0.9):
    for i in range(0, len(pts) - on, on + off):
        c.line(pts[i:i + on + 1], w, color, alpha=alpha, jitter=0.3, passes=1, taper=False)


def earth(c, at, r=34.0):
    x, y = at
    c.shape(ell(x, y, r), BLUE, 0.92, 5, jitter=0.4)
    for dx, dy, k, sd in ((-0.38, -0.34, 0.42, 3), (0.34, 0.16, 0.36, 7), (-0.16, 0.56, 0.24, 9)):
        c.flat(blob(x + dx * r, y + dy * r, k * r, 0.3, 9, sd), GREEN, 0.95)
    c.line(ell(x, y, r), 5, jitter=0.3, passes=1, taper=False)


def field(c):
    """Identical in x_sun and x_hole: drawn first, so even the pen wobble matches."""
    for r, turn in ((230.0, 7.0), (326.0, 29.5)):
        for k in range(8):
            deg = turn + 45 * k
            if abs((deg - EARTH_AT + 180) % 360 - 180) < 16 and r > 300:
                continue
            half = pull(r) / 2
            arrow(c, polar(r + half, deg), polar(r - half, deg), CYAN, 9 if r < 300 else 7)


def orbit_and_earth(c):
    dashed(c, ell(*C0, ORBIT, n=240), 4.5)
    for k, back in enumerate((22, 14, 7)):  # where it has just been
        p = polar(ORBIT, EARTH_AT + back)
        c.flat(ell(*p, 34 - 4 * (3 - k)), BLUE, 0.16 + 0.1 * k)
    at = polar(ORBIT, EARTH_AT)
    earth(c, at)
    arrow(c, polar(ORBIT - 38, EARTH_AT), polar(ORBIT - 38 - pull(ORBIT), EARTH_AT), RED, 11)
    c.text("Earth", *polar(ORBIT + 80, EARTH_AT - 1), 42)


def tick(c, x, y):
    c.line(P((x - 18, y), (x - 5, y + 15), (x + 24, y - 20)), 8, (50, 140, 70), jitter=0.4, passes=1)


def ledger(c):
    for y, a, b in ((1190, "mass", "1 Sun"), (1262, "distance", "93 million miles")):
        c.text(a, 290, y, 44, FAINT)
        c.text(b, 620, y, 48, INK)
        c.line(P((170, y + 36), (910, y + 36)), 2.5, FAINT, alpha=0.55, jitter=0.5, passes=1)


def x_belief():
    c = Canvas(dy=0)
    # the guessed path: round and inward
    t = np.linspace(0, 1, 220)
    deg = EARTH_AT - 560 * t
    r = ORBIT * (1 - t) ** 0.85 + 34 * t
    path = np.array([polar(a, b) for a, b in zip(r, deg)])
    dashed(c, path[6:], 7, RED, 3, 2)
    for u, s in ((0.2, 27), (0.42, 20), (0.66, 13)):
        p = path[int(u * 219)]
        c.flat(ell(*p, s + 6), (243, 235, 216), 0.9)
        c.flat(ell(*p, s), BLUE, 0.5)
        c.line(ell(*p, s), 3, jitter=0.25, passes=1, alpha=0.6)
    d = path[200] - path[188]
    arrow(c, path[188], path[188] + d * 1.25, RED, 8)
    c.glow(*C0, 74, (110, 70, 170), 0.65)
    c.dot(*C0, 27, (16, 10, 28))
    earth(c, polar(ORBIT, EARTH_AT))
    c.text("Earth", *polar(ORBIT + 80, EARTH_AT - 1), 42)
    c.text("?", 190, 330, 190, RED, -12)
    return c, "...and then us, right?"


def x_sun():
    c = Canvas(dy=0)
    field(c)
    c.glow(*C0, SUN_R * 1.35, (255, 196, 70), 0.4)
    c.shape(ell(*C0, SUN_R), ORANGE, 0.9, 6, jitter=0.5)
    c.glow(C0[0] - 40, C0[1] - 48, 56, (255, 230, 140), 0.7)
    c.text("Sun", C0[0], C0[1], 62)
    orbit_and_earth(c)
    ledger(c)
    return c, "How heavy it is, and how far away you are."


def x_hole():
    c = Canvas(dy=0)
    field(c)
    dashed(c, ell(*C0, SUN_R, n=110), 4, (206, 132, 30))
    c.glow(*C0, 44, (110, 70, 170), 0.75)
    c.dot(*C0, 12, (16, 10, 28))
    c.line(P(C0 + (0, 26), C0 + (0, 52)), 3.5, passes=1, jitter=0.3)
    c.text("black hole", C0[0], C0[1] + 78, 34)
    c.text("old Sun's", C0[0], C0[1] - 94, 32, (170, 104, 20))
    c.text("edge", C0[0], C0[1] - 56, 32, (170, 104, 20))
    orbit_and_earth(c)
    ledger(c)
    tick(c, 900, 1186)
    tick(c, 900, 1258)
    return c, "Neither one changed. The Sun just got tiny."


if __name__ == "__main__":
    shots = (x_belief, x_sun, x_hole)
    for f in shots:
        c, text = f()
        caption(c.finish(), text, ("tiny",)).save(HERE / f"{f.__name__}.png")
    out = Image.new("RGB", (3 * 540 + 4 * 16, 960 + 32), (40, 36, 44))
    for i, f in enumerate(shots):
        out.paste(Image.open(HERE / f"{f.__name__}.png").resize((540, 960), Image.LANCZOS), (16 + i * 556, 16))
    out.save(HERE / "explain_sheet.png")
