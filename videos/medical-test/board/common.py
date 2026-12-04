"""Shared pieces for the medical-test stills: the desk, the phone, a lab slip, people."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.frame_height = 8.0 * 16 / 9  # width follows the 9:16 pixels: 8 units
m.config.background_color = LOOK.background
X, Q, U = LOOK.extra, LOOK.q, 135.0  # U = reference px per scene unit


def P(x, y):
    return np.array([(x - 540) / U, (960 - y) / U, 0.0])


def desk():
    """Dark walnut under a warm lamp pool, made once with numpy."""
    path = HERE.parent / "assets" / "desk.png"
    if not path.exists():
        rng = np.random.default_rng(7)
        w, h = 1080, 1920
        yy, xx = np.mgrid[0:h, 0:w].astype(float)
        grain = np.zeros((h, w))
        for sx, sy, a in ((6, 420, 1.0), (2, 90, 0.5), (1, 12, 0.18)):
            n = rng.random((h // sy + 2, w // sx + 2)).astype(np.float32)
            grain += a * np.array(Image.fromarray(n).resize((w + 2 * sx, h + 2 * sy), Image.BICUBIC))[:h, :w]
        grain = (grain - grain.mean()) / grain.std()
        plank = ((xx // 360) % 2) * 0.05 - 1.0 * (np.abs(xx % 360) < 3) * 0.35
        lamp = np.exp(-(((xx - 330) / 760) ** 2 + ((yy - 640) / 1100) ** 2))
        base = np.array((44, 36, 36), float)
        img = base[None, None] * (1 + 0.09 * grain + plank)[..., None]
        img *= (0.42 + 0.95 * lamp)[..., None]
        img += lamp[..., None] ** 2 * np.array((14, 9, 2), float)
        Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA").save(path)
    a = np.array(Image.open(path).convert("RGBA"))
    im = m.ImageMobject(a)
    im.height = m.config.frame_height
    return im


def shadow(w, h, x, y, r=40, alpha=150, blur=28):
    pad = blur * 3
    img = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=(0, 0, 0, alpha))
    im = m.ImageMobject(np.array(img.filter(ImageFilter.GaussianBlur(blur))))
    im.height = (h + 2 * pad) / U
    return im.move_to(P(x + 18, y + 26))


def text(s, px, x, y, color=None, weight="BOLD"):
    """Text whose capital height is about 0.72 * px reference pixels, centred at (x, y)."""
    probe = m.Text("H", font=LOOK.font, weight=weight, font_size=100)
    t = m.Text(s, font=LOOK.font, weight=weight, font_size=100, color=color or X["ink"])
    t.scale(0.72 * px / U / probe.height)
    return t.move_to(P(x, y))


def rect(w, h, x, y, color, r=24, angle=0.0, **kw):
    s = m.RoundedRectangle(width=w / U, height=h / U, corner_radius=r / U, fill_color=color,
                           fill_opacity=kw.pop("opacity", 1.0), stroke_width=0, **kw).move_to(P(x, y))
    return s.rotate(angle * m.DEGREES)


def slip(lines, x, y, w, h, angle=0.0):
    """A paper lab slip with printed lines [(text, px, dy, colour)]."""
    paper = rect(w, h, x, y, X["paper"], r=10)
    rules = m.VGroup(*[m.Line(P(x - w / 2 + 24, y - h / 2 + 18 + k * 8), P(x + w / 2 - 24, y - h / 2 + 18 + k * 8),
                              color="#C9C2B2", stroke_width=2) for k in (0,)])
    words = m.VGroup(*[text(s, px, x, y + dy, c) for s, px, dy, c in lines])
    g = m.VGroup(paper, rules, words).rotate(angle * m.DEGREES, about_point=P(x, y))
    return m.Group(shadow(w, h, x, y, 10, 130, 16).rotate(angle * m.DEGREES), g)


def person(x, y, s, color, ring=False, opacity=1.0):
    """A pictogram `s` reference px tall: head and shoulders."""
    head = m.Circle(radius=0.17 * s / U, fill_color=color, fill_opacity=opacity, stroke_width=0).move_to(P(x, y - 0.30 * s))
    body = m.RoundedRectangle(width=0.50 * s / U, height=0.56 * s / U, corner_radius=0.22 * s / U,
                              fill_color=color, fill_opacity=opacity, stroke_width=0).move_to(P(x, y + 0.18 * s))
    g = m.VGroup(head, body)
    if ring:
        g.add(m.Circle(radius=0.68 * s / U, stroke_color="#FFFFFF", stroke_width=max(3, s / 14), fill_opacity=0).move_to(P(x, y)))
    return g
