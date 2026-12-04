"""The inside of your car (IN_CAR, B03.2, B04.1, B06.1): dashboard, speedometer, the instruction
card, wheel, pillars, roof edge and the bonnet, built around the driver's eye (right-hand drive,
as in Japan). Parts are in car-local units (x forward, y left, z up; car centre on the floor)."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import world as W
from common import R, X, pose

G = W.G
EYE = np.array([-0.06, -0.085, 0.34])
FOV = 74.0
NEAR_F = 0.3


def to_world(a):
    p = W.ring_pt(a, R)
    f = W.ahead(a)
    left = np.array([-f[1], f[0], 0.0])

    def T(v):
        v = np.asarray(v, float)
        return p + np.outer(v[..., 0], f).reshape(v.shape) + np.outer(v[..., 1], left).reshape(v.shape) \
            + v[..., 2:3] * np.array([0, 0, 1.0])

    return T


def _pt(a, v):
    p = W.ring_pt(a, R)
    f = W.ahead(a)
    left = np.array([-f[1], f[0], 0.0])
    return p + f * v[0] + left * v[1] + np.array([0, 0, v[2]])


def eye_pose(a, a_ahead=None):
    """The driver's view: from the eye along the lane toward the car ahead."""
    tgt_a = a + 3.2 / R if a_ahead is None else a_ahead
    tgt = W.ring_pt(tgt_a, R, 0.2)
    eye = _pt(a, EYE)
    d = (tgt - eye) / np.linalg.norm(tgt - eye)
    return pose(eye, eye + d * NEAR_F, FOV, (560, 770))  # a short focal distance keeps the dash unclipped


def _font(size, bold=True):
    f = ImageFont.truetype(G.font_file(), size)
    f.set_variation_by_name("Bold" if bold else "Medium")
    return f


@lru_cache(maxsize=64)
def dial(kmh: int):
    """The speedometer face, 0-60 km/h, needle at kmh."""
    S = 512
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([6, 6, S - 6, S - 6], fill=(18, 20, 24, 255), outline=(170, 178, 188, 255), width=12)
    c = S / 2

    def ang(v):
        return np.radians(135 + 270 * v / 60)

    for v in range(0, 61, 5):
        a = ang(v)
        r0 = 190 if v % 10 == 0 else 208
        d.line([c + r0 * np.cos(a), c + r0 * np.sin(a), c + 232 * np.cos(a), c + 232 * np.sin(a)],
               fill=(235, 238, 242, 255), width=10 if v % 10 == 0 else 5)
        if v % 10 == 0:
            d.text((c + 144 * np.cos(a), c + 144 * np.sin(a)), str(v), font=_font(52),
                   fill=(235, 238, 242, 255), anchor="mm")
    d.text((c, c + 135), "km/h", font=_font(40, False), fill=(150, 158, 168, 255), anchor="mm")
    a = ang(kmh)
    d.line([c - 40 * np.cos(a), c - 40 * np.sin(a), c + 200 * np.cos(a), c + 200 * np.sin(a)],
           fill=(255, 255, 255, 255), width=18)
    d.ellipse([c - 30, c - 30, c + 30, c + 30], fill=(210, 214, 220, 255))
    return G.frozen(np.asarray(im).copy())


@lru_cache(maxsize=4)
def card(glint: float = 0.0):
    """The instruction card clipped to the dash: '30 km/h · DRIVE SAFELY' (F2)."""
    w, h = 640, 360
    base = (236, 232, 218)
    col = tuple(int(c + (255 - c) * glint) for c in base)
    im = Image.new("RGBA", (w, h), col + (255,))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=(60, 60, 60, 255), width=10)
    d.text((w / 2, 118), "30 km/h", font=_font(128), fill=(24, 26, 30, 255), anchor="mm")
    d.text((w / 2, 262), "DRIVE SAFELY", font=_font(70), fill=(24, 26, 30, 255), anchor="mm")
    return G.frozen(np.asarray(im).copy())


def _screen_quad(a, c, width, height, tilt):
    """A face toward the driver at local centre c, leaning back by `tilt` radians."""
    up = np.array([np.sin(tilt), 0.0, np.cos(tilt)])
    right = np.array([0.0, -1.0, 0.0])
    c = np.asarray(c, float)
    pts = [c + up * height / 2 - right * width / 2, c + up * height / 2 + right * width / 2,
           c - up * height / 2 + right * width / 2, c - up * height / 2 - right * width / 2]
    return G.quad_parts([_pt(a, p) for p in pts])


def build(a, kmh=30.0, glint=0.0, steer=0.0, ahead_shadow=True):
    """All interior meshes for your car standing at ring angle a."""
    def hexa(pts):
        return G.outward(*G.hexahedron([_pt(a, p) for p in pts]))

    def slab(x0, x1, y0, y1, z0, z1, x0t=None, x1t=None):
        x0t = x0 if x0t is None else x0t
        x1t = x1 if x1t is None else x1t
        return hexa([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                     (x0t, y0, z1), (x1t, y0, z1), (x1t, y1, z1), (x0t, y1, z1)])

    def bar(p, q, w):
        return G.beam(_pt(a, p), _pt(a, q), w, w)

    dark = [slab(0.075, 0.15, -0.23, 0.23, 0.10, 0.235, x1t=0.19),  # the dash, rising toward the glass
            slab(0.123, 0.14, -0.125, -0.03, 0.22, 0.244)]          # the pod under the dials
    mid = [slab(0.15, 0.20, -0.23, 0.23, 0.225, 0.242)]
    pillars = [bar((0.20, 0.225, 0.235), (0.07, 0.205, 0.425), 0.022),
               bar((0.20, -0.225, 0.235), (0.07, -0.205, 0.425), 0.022),
               bar((0.07, 0.215, 0.425), (0.07, -0.215, 0.425), 0.024),
               bar((-0.2, 0.225, 0.22), (0.2, 0.225, 0.225), 0.03),
               bar((-0.2, -0.225, 0.22), (0.2, -0.225, 0.225), 0.03)]
    # bonnet, orange: the viewer is the orange car
    bonnet = [slab(0.205, 0.44, -0.2, 0.2, 0.18, 0.212, x1t=0.425)]
    parts = [G.solid(dark, "#3B4352", roughness=0.75, reflectance=0.25),
             G.solid(mid, "#8A93A4", roughness=0.55, reflectance=0.3),
             G.solid(pillars, "#2B303A", roughness=0.6),
             G.solid(bonnet, X["you"], roughness=0.35, reflectance=0.5)]
    # wheel: a ring in a plane leaning toward the driver, three spokes
    wc = np.array([0.085, -0.085, 0.188])
    up = np.array([0.38, 0.0, 0.925])
    side = np.array([0.0, 1.0, 0.0])
    t = np.linspace(0, 2 * np.pi, 49) + steer
    rim = np.array([_pt(a, wc + 0.058 * (np.cos(u) * side + np.sin(u) * up)) for u in t])
    spokes = [G.beam(_pt(a, wc), _pt(a, wc + 0.056 * (np.cos(u) * side + np.sin(u) * up)), 0.009, 0.009)
              for u in (steer, steer + np.pi, steer - np.pi / 2)]
    parts.append(G.solid([G.tube(rim, 0.0075, sides=10)] + spokes, "#0B0C0E", roughness=0.5, reflectance=0.4))
    hood = [slab(0.112, 0.15, -0.082, -0.022, 0.282, 0.289, x0t=0.118),   # the binnacle's brow
            slab(0.122, 0.145, -0.082, -0.078, 0.235, 0.283), slab(0.122, 0.145, -0.026, -0.022, 0.235, 0.283),
            slab(0.123, 0.145, -0.125, -0.078, 0.235, 0.2495)]
    trim = [slab(0.072, 0.076, -0.23, 0.23, 0.205, 0.213)]
    vents = [slab(0.0725, 0.076, y, y + 0.05, 0.165, 0.19) for y in (0.0, 0.065, 0.15)]
    column = [G.beam(_pt(a, wc), _pt(a, wc + np.array([0.05, 0.0, -0.025])), 0.022, 0.022)]
    hub = [G.beam(_pt(a, wc - 0.004 * up), _pt(a, wc + 0.014 * up), 0.032, 0.012)]
    parts += [G.solid(hood, "#232833", roughness=0.6), G.solid(trim, "#B9C2D0", roughness=0.35, metallic=0.5),
              G.solid(vents, "#12151B", roughness=0.8), G.solid(column + hub, "#2B303A", roughness=0.6)]
    # the speedometer, left of the wheel, and the card beside it
    parts.append(G.textured(*_screen_quad(a, (0.12, -0.052, 0.263), 0.036, 0.036, 0.3), dial(int(round(kmh))), lit=False))
    parts.append(G.textured(*_screen_quad(a, (0.12, -0.101, 0.262), 0.040, 0.0225, 0.3), card(round(glint, 1)), lit=False))
    return parts
