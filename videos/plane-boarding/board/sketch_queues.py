"""Flat top-down sketches (true metres) of three ways to put the two queues in the centre gap,
so the "random order" shuffle reads in the race view (review c4 bug 1). Pick one before 3D.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/sketch_queues.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
S = 18                      # px per metre
X0, X1, Y0, Y1 = -14, 14, -15, 22
W, H = int((X1 - X0) * S), int((Y1 - Y0) * S)
ZONES = ["#F2639E", "#9C7CFF", "#35C2E0", "#5ED36A"]
rng = np.random.default_rng(7)
FONT = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 22)
SMALL = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 16)


def px(x, y):
    return (x - X0) * S, (Y1 - y) * S


def rect(d, x0, y0, x1, y1, **kw):
    a, b = px(x0, y1), px(x1, y0)
    d.rectangle([a, b], **kw)


def cabin(d, cx, door_side):
    """12-row tube, 4 m wide, y -5.5..6.3, rounded tail; door at the front on door_side."""
    a, b = px(cx - 2, 6.3), px(cx + 2, -5.5)
    d.rounded_rectangle([a, b], radius=1.6 * S, fill="#E9E6E0", outline="#9A968E", width=2)
    for r in range(12):
        y = 4.4 - 0.8 * r
        for sx in (-1.4, -0.95, -0.5, 0.5, 0.95, 1.4):
            rect(d, cx + sx - 0.2, y - 0.2, cx + sx + 0.2, y + 0.2, fill="#2B3854")
    return cx + door_side * 2.0, 5.8


def person(d, x, y, col):
    a, b = px(x - 0.22, y + 0.22), px(x + 0.22, y - 0.22)
    d.ellipse([a, b], fill=col, outline="#1A1612")


def line(d, pts, mixed):
    n = len(pts)
    for k, (x, y) in enumerate(pts):
        z = (rng.integers(4) if mixed else min(3, k * 4 // n))
        person(d, x + rng.normal(0, 0.05), y + rng.normal(0, 0.05), ZONES[z])


def path(poly, n, step=0.7):
    """n spots along a polyline, step metres apart."""
    poly = np.array(poly, float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(poly, axis=0), axis=1))]
    out = []
    for k in range(n):
        s = min(k * step, seg[-1])
        i = min(np.searchsorted(seg, s, "right") - 1, len(poly) - 2)
        f = (s - seg[i]) / (seg[i + 1] - seg[i])
        out.append(tuple(poly[i] + (poly[i + 1] - poly[i]) * f))
    return out


def camera(d):
    e = px(0, -12.5)
    for ang in (-29, 29):
        t = np.radians(90 + ang)
        d.line([e, px(0 + 40 * np.cos(t), -12.5 + 40 * np.sin(t))], fill="#FFC93C", width=2)
    d.ellipse([e[0] - 7, e[1] - 7, e[0] + 7, e[1] + 7], fill="#FFC93C")
    d.text((e[0] + 10, e[1] - 6), "race camera", font=SMALL, fill="#FFC93C")


def board(title, note, draw):
    im = Image.new("RGB", (W, H + 110), "#B9AE9C")
    d = ImageDraw.Draw(im)
    for x in (-7.5, 7.5):
        d.line([px(x, Y0), px(x, Y1)], fill="#D9B640", width=3)
    draw(d)
    camera(d)
    d.rectangle([0, H, W, H + 110], fill="#1A1612")
    d.text((14, H + 12), title, font=FONT, fill="#FFF8EC")
    for i, ln in enumerate(note):
        d.text((14, H + 44 + 20 * i), ln, font=SMALL, fill="#D8D2C6")
    return im


def a(d):  # airstairs on the inner front doors, two straight lanes down the gap
    for cx, side in ((-3.6, 1), (3.6, -1)):
        dx, dy = cabin(d, cx, side)
        rect(d, dx + side * 0.0 - (0.9 if side < 0 else 0), 5.3, dx + (0.9 if side > 0 else 0), 6.1, fill="#7C7F86")
    line(d, path([(-1.2, 5.7), (-0.75, 5.0), (-0.75, -14)], 26), False)
    line(d, path([(1.2, 5.7), (0.75, 5.0), (0.75, -14)], 26), True)


def b(d):  # jet bridges kept, angled in; lines run back down the gap past the tails
    for cx in (-3.6, 3.6):
        cabin(d, cx, 0)
        s = np.sign(cx)
        poly = [px(cx - 0.8, 6.3), px(cx + 0.8, 6.3), px(s * 1.0 + 0.8 * s, 11.5), px(s * 1.0 - 0.8 * s, 11.5)]
        d.polygon(poly, fill="#8F949B", outline="#5A5E64")
    line(d, path([(-1.0, 11.0), (-0.85, 8.0), (-0.8, -14)], 30), False)
    line(d, path([(1.0, 11.0), (0.85, 8.0), (0.8, -14)], 30), True)


def c(d):  # cabins 1.2 m further apart; each line folds once in the gap (two short lanes)
    for cx, side in ((-4.2, 1), (4.2, -1)):
        cabin(d, cx, side)
    line(d, path([(-2.0, 5.7), (-1.6, 5.0), (-1.6, -9), (-0.6, -9.6), (-0.6, 1.0)], 30), False)
    line(d, path([(2.0, 5.7), (1.6, 5.0), (1.6, -9), (0.6, -9.6), (0.6, 1.0)], 30), True)


opts = [board("A  Airstairs, straight lanes", ["Inner front doors get a short airstair; each line runs", "straight back down the 3.2 m gap toward the camera."], a),
        board("B  Bridges angled in", ["Jet bridges kept, swung toward the centre; the lines", "start at the bridge stairs and run back past the tails."], b),
        board("C  Wider gap, folded lines", ["Cabins 1.2 m further apart (gap 4.4 m); each line", "folds once, so the people bunch nearer the camera."], c)]
out = Image.new("RGB", (W * 3 + 40, H + 110), "#0E0C0A")
for i, im in enumerate(opts):
    out.paste(im, (i * (W + 20), 0))
out.save(HERE / "sketch_queues.png")
print(HERE / "sketch_queues.png")
