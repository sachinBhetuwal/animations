"""Hand-drawn notebook engine: paper, watercolour fills and wobbly ink on a 1080×1920 canvas.

Everything is a point list in page px, so Build can move the same drawings per frame.
`Canvas(boil=n)` changes the wobble: stepping it every few frames gives the sketchy "boil".
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter

WD, HT, S = 1080, 1920, 2
INK = (38, 34, 52)
PAPER = (243, 235, 216)
FONT = "/usr/share/fonts/aajohan-comfortaa-fonts/Comfortaa-Bold.otf"
NOTO = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


@lru_cache(None)
def _paper():
    r = np.random.default_rng(4)
    a = np.zeros((HT, WD, 3), np.float32) + np.array(PAPER, np.float32)
    a += (gaussian_filter(r.normal(size=(HT, WD)), 1.1) * 9 + gaussian_filter(r.normal(size=(HT, WD)), 40) * 150)[..., None]
    for x in range(40, WD, 64):
        a[:, x:x + 2] += (np.array((90, 140, 190)) - a[:, x:x + 2]) * 0.18
    for y in range(24, HT, 64):
        a[y:y + 2] += (np.array((90, 140, 190)) - a[y:y + 2]) * 0.18
    return np.clip(a, 0, 255).astype(np.float32)


@lru_cache(None)
def _blot():
    r = np.random.default_rng(11)
    b = gaussian_filter(r.normal(size=(HT, WD)), 22, mode="wrap")
    f = gaussian_filter(r.normal(size=(HT, WD)), 3, mode="wrap")
    return (b / b.std() * 0.8 + f / f.std() * 0.2).astype(np.float32)


# ---------------------------------------------------------------- point lists

def P(*pts):
    return np.array(pts, float)


def smooth(pts, closed=False, n=14):
    """Catmull-Rom through the points."""
    p = np.asarray(pts, float)
    if len(p) < 3:
        return p
    q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(q[len(q) - 2][None])
    return np.vstack(out)


def ell(cx, cy, rx, ry=None, a0=0.0, a1=360.0, rot=0.0, n=72):
    ry = rx if ry is None else ry
    t = np.radians(np.linspace(a0, a1, n))
    x, y = rx * np.cos(t), ry * np.sin(t)
    c, s = np.cos(np.radians(rot)), np.sin(np.radians(rot))
    return np.stack([cx + c * x - s * y, cy + s * x + c * y], 1)


def rrect(x0, y0, x1, y1, r):
    return np.vstack([ell(x1 - r, y0 + r, r, a0=-90, a1=0, n=12), ell(x1 - r, y1 - r, r, a0=0, a1=90, n=12),
                      ell(x0 + r, y1 - r, r, a0=90, a1=180, n=12), ell(x0 + r, y0 + r, r, a0=180, a1=270, n=12)])


def blob(cx, cy, r, bumps=0.08, k=11, seed=1, ry=None):
    ry = r if ry is None else ry
    g = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi, k, endpoint=False)
    m = 1 + g.uniform(-bumps, bumps, k)
    return smooth(np.stack([cx + r * m * np.cos(t), cy + ry * m * np.sin(t)], 1), closed=True)


def resample(p, step):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    if d[-1] <= 0:
        return p
    s = np.linspace(0, d[-1], max(int(d[-1] / step) + 1, 2))
    return np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)


class T:
    """Local coordinates to page: scale, turn (degrees), move."""

    def __init__(self, x, y, s=1.0, rot=0.0, flip=False):
        self.o, self.s, self.rot, self.flip = np.array((x, y), float), s, rot, flip

    def __call__(self, pts):
        p = np.array(pts, float)
        one = p.ndim == 1
        p = np.atleast_2d(p) * self.s
        if self.flip:
            p = p * (-1, 1)
        c, s = np.cos(np.radians(self.rot)), np.sin(np.radians(self.rot))
        q = p @ np.array([[c, s], [-s, c]]) + self.o
        return q[0] if one else q


# ---------------------------------------------------------------- canvas

class Canvas:
    def __init__(self, boil=0, dy=-80):
        self.a = _paper().copy()
        self.n = boil * 1000
        self.o = np.array((0.0, dy))  # lifts the drawing clear of the caption

    def _seed(self):
        self.n += 1
        return self.n

    def _bbox(self, pts, pad):
        x0, y0 = np.floor(pts.min(0) - pad).astype(int)
        x1, y1 = np.ceil(pts.max(0) + pad).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, WD), min(y1, HT)
        return None if x1 <= x0 or y1 <= y0 else (x0, y0, x1, y1)

    def _mask(self, poly, box):
        x0, y0, x1, y1 = box
        im = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0)
        ImageDraw.Draw(im).polygon([tuple(v) for v in (poly - (x0, y0)) * S], fill=255)
        return im.resize((x1 - x0, y1 - y0), Image.BOX)

    def _blend(self, box, alpha, color):
        x0, y0, x1, y1 = box
        reg = self.a[y0:y1, x0:x1]
        reg += (np.asarray(color, np.float32) - reg) * np.clip(alpha, 0, 1)[..., None].astype(np.float32)

    def wobble(self, p, amp, seed=None):
        q = resample(p, 6.0)
        g = np.random.default_rng(self._seed() if seed is None else seed)
        n = gaussian_filter(g.normal(size=(len(q), 2)), (5, 0), mode="wrap") * amp * 2.6
        return q + n

    def paper(self, poly, alpha=1.0):
        """Put bare paper back inside a shape, so it hides what is behind."""
        poly = poly + self.o
        box = self._bbox(poly, 4)
        if not box:
            return
        x0, y0, x1, y1 = box
        m = np.asarray(self._mask(poly, box), np.float32) / 255 * alpha
        reg = self.a[y0:y1, x0:x1]
        reg += (_paper()[y0:y1, x0:x1] - reg) * m[..., None]

    def flat(self, poly, color, alpha=1.0, blur=0.0):
        poly = poly + self.o
        box = self._bbox(poly, 4 + blur * 3)
        if not box:
            return
        im = self._mask(poly, box)
        if blur:
            im = im.filter(ImageFilter.GaussianBlur(float(blur)))
        self._blend(box, np.asarray(im, np.float32) / 255 * alpha, color)

    def wash(self, poly, color, alpha=0.75, edge=0.35, blot=0.12):
        """Watercolour: uneven, pooled darker at the edge."""
        poly = poly + self.o
        box = self._bbox(poly, 30)
        if not box:
            return
        x0, y0, x1, y1 = box
        im = self._mask(poly, box)
        m = np.asarray(im, np.float32) / 255
        inner = np.asarray(im.filter(ImageFilter.GaussianBlur(11)), np.float32) / 255
        g = self._seed()
        bl = np.roll(_blot(), (g * 137 % HT, g * 61 % WD), (0, 1))[y0:y1, x0:x1]
        rim = np.clip(1 - inner, 0, 1)
        self._blend(box, m * np.clip(alpha * (1 + edge * rim * 1.6 + blot * bl), 0, 1), color)
        dark = np.asarray(color, float) * 0.72
        self._blend(box, m * np.clip(rim - 0.12, 0, 1) * edge, dark)

    def line(self, pts, w=6.0, color=INK, alpha=0.94, jitter=1.3, passes=2, taper=True, curve=False):
        p = smooth(pts) if curve else np.asarray(pts, float)
        for k in range(passes):
            q = self.wobble(p, jitter * (1 + 0.6 * k)) + self.o
            box = self._bbox(q, w + 6)
            if not box:
                continue
            x0, y0, x1, y1 = box
            im = Image.new("L", ((x1 - x0) * S, (y1 - y0) * S), 0)
            d = ImageDraw.Draw(im)
            v = (q - (x0, y0)) * S
            base = w * S * (1.0 if k == 0 else 0.42)
            for i in range(len(v) - 1):
                t = i / max(len(v) - 1, 1)
                wi = base * (0.68 + 0.32 * np.sin(np.pi * min(max(t, 0.08), 0.92))) if taper else base
                d.line([tuple(v[i]), tuple(v[i + 1])], fill=255, width=max(int(wi), 1))
                for e in (v[i], v[i + 1]):
                    d.ellipse([e[0] - wi / 2, e[1] - wi / 2, e[0] + wi / 2, e[1] + wi / 2], fill=255)
            m = np.asarray(im.resize((x1 - x0, y1 - y0), Image.LANCZOS), np.float32) / 255
            self._blend(box, m * (alpha if k == 0 else alpha * 0.5), color)

    def shape(self, pts, color=None, alpha=0.85, w=6.0, ink=INK, curve=False, solid=True, jitter=0.9, passes=2, edge=0.35):
        """A closed drawn object: hides what is behind, painted, then outlined."""
        p = smooth(pts, closed=True) if curve else np.asarray(pts, float)
        if solid:
            self.paper(p)
        if color is not None:
            self.wash(p, color, alpha, edge=edge)
        if w:
            k = min(5, len(p) - 1)
            self.line(np.vstack([p, p[:k + 1]]), w, ink, jitter=jitter, passes=passes, taper=False)

    def dot(self, x, y, r, color=INK, alpha=1.0):
        self.flat(ell(x, y, r, n=40), color, alpha)

    def glow(self, x, y, r, color, alpha=0.6, ry=None):
        self.flat(ell(x, y, r, ry), color, alpha, blur=r * 0.35)

    def text(self, s, x, y, size, color=INK, rot=0.0, font=FONT, alpha=1.0):
        f = ImageFont.truetype(font, size)
        l, t, r, b = f.getbbox(s, anchor="mm")
        pad = 8
        im = Image.new("L", (int(r - l) + pad * 2, int(b - t) + pad * 2), 0)
        ImageDraw.Draw(im).text((pad - l, pad - t), s, font=f, fill=255, anchor="mm")
        if rot:
            im = im.rotate(-rot, expand=True, resample=Image.BICUBIC)
        self.stamp(np.asarray(im, np.float32) / 255 * alpha, x, y, color)

    def stamp(self, m, x, y, color):
        h, w = m.shape
        x0, y0 = int(x + self.o[0] - w / 2), int(y + self.o[1] - h / 2)
        cx0, cy0, cx1, cy1 = max(x0, 0), max(y0, 0), min(x0 + w, WD), min(y0 + h, HT)
        if cx1 > cx0 and cy1 > cy0:
            self._blend((cx0, cy0, cx1, cy1), m[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0], color)

    def tone(self, color, amount):
        """Multiply the whole page toward a colour (night)."""
        mul = 1 + (np.asarray(color, np.float32) / 255 - 1) * amount
        self.a *= mul.astype(np.float32)

    def finish(self):
        """A warm lamp on the page and darker edges."""
        y, x = np.mgrid[0:HT, 0:WD].astype(np.float32)
        r = np.hypot((x - WD * 0.34) / WD, (y - HT * 0.3) / HT)
        k = np.clip(1.11 - 0.52 * r ** 1.4, 0.6, 1.11)
        out = self.a * np.stack([k * 1.02, k * 0.99, k * 0.93], -1)
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def caption(im, text, keys=(), y=1362):
    """The channel's "F glass pop" caption, for judging layout on the stills."""
    f = ImageFont.truetype(NOTO, 54)
    f.set_variation_by_axes([600])
    lines, cur = [], ""
    for word in text.split():
        if cur and f.getlength(cur + " " + word) > 760:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    lines.append(cur)
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for i, ln in enumerate(lines):
        w = f.getlength(ln)
        x, yy = (WD - w) / 2, y + i * 96
        d.rounded_rectangle([x - 28, yy - 14, x + w + 28, yy + 78], 22, fill=(0, 0, 0, 150))
        for word in ln.split():
            gold = word.strip(".,?!…").lower() in keys
            d.text((x, yy), word, font=f, fill=(255, 204, 51) if gold else (255, 255, 255))
            x += f.getlength(word + " ")
    return Image.alpha_composite(im.convert("RGBA"), over).convert("RGB")
