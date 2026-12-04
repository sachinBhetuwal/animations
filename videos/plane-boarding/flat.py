"""Flat-illustration toolkit for the 2D look: shapes with gradient fills, two-tone shading,
soft shadows, additive glows, grain and vignette. Draws at SS x the output size, in output pixels.
The frames are numpy/PIL images; ManimGX shows them as ImageMobjects in the scenes.
"""
from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 2


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def mix(a, b, k):
    c = hexrgb(a) * (1 - k) + hexrgb(b) * k
    return "#%02x%02x%02x" % tuple(np.clip(c, 0, 255).astype(int))


def shade(h, k):
    """k < 1 darker (multiplied), k > 1 lighter (toward white)."""
    c = hexrgb(h)
    c = c * k if k < 1 else c + (255 - c) * (k - 1)
    return "#%02x%02x%02x" % tuple(np.clip(c, 0, 255).astype(int))


class Canvas:
    def __init__(self, w=1080, h=1920, bg="#000000"):
        self.w, self.h = w, h
        self.a = np.zeros((h * SS, w * SS, 3), np.float32)
        self.a[:] = hexrgb(bg)
        self.glows = []  # (layer, strength) added at the end

    # ── masks ──────────────────────────────────────────────────────────────────────────
    def _mask(self, kind, geo, blur=0.0):
        pts = None
        if kind == "poly":
            pts = [(x * SS, y * SS) for x, y in geo]
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        else:  # ellipse / rrect: (x0, y0, x1, y1[, r])
            xs, ys = [geo[0] * SS, geo[2] * SS], [geo[1] * SS, geo[3] * SS]
        pad = int(blur * SS * 3) + 2
        x0, y0 = max(int(min(xs)) - pad, 0), max(int(min(ys)) - pad, 0)
        x1, y1 = min(int(max(xs)) + pad + 1, self.w * SS), min(int(max(ys)) + pad + 1, self.h * SS)
        if x1 <= x0 or y1 <= y0:
            return None
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        d = ImageDraw.Draw(m)
        if kind == "poly":
            d.polygon([(x - x0, y - y0) for x, y in pts], fill=255)
        elif kind == "ellipse":
            d.ellipse([geo[0] * SS - x0, geo[1] * SS - y0, geo[2] * SS - x0, geo[3] * SS - y0], fill=255)
        else:
            d.rounded_rectangle([geo[0] * SS - x0, geo[1] * SS - y0, geo[2] * SS - x0, geo[3] * SS - y0],
                                radius=geo[4] * SS, fill=255)
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * SS))
        return (x0, y0, x1, y1), np.asarray(m, np.float32)[..., None] / 255.0

    def _fill(self, got, fill, alpha=1.0, grad=None, add=False):
        if got is None:
            return
        (x0, y0, x1, y1), m = got
        if grad is not None:  # grad = (c0, c1, (gx0, gy0), (gx1, gy1)) in output px
            c0, c1, p0, p1 = grad
            yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) / SS
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            t = np.clip(((xx - p0[0]) * dx + (yy - p0[1]) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1)[..., None]
            col = hexrgb(c0) * (1 - t) + hexrgb(c1) * t
        else:
            col = hexrgb(fill)
        reg = self.a[y0:y1, x0:x1]
        if add:
            reg += col * m * alpha
        else:
            reg[:] = reg * (1 - m * alpha) + col * m * alpha

    def poly(self, pts, fill=None, alpha=1.0, grad=None, blur=0.0):
        self._fill(self._mask("poly", pts, blur), fill, alpha, grad)

    def ellipse(self, box, fill=None, alpha=1.0, grad=None, blur=0.0):
        self._fill(self._mask("ellipse", box, blur), fill, alpha, grad)

    def rrect(self, box, r, fill=None, alpha=1.0, grad=None, blur=0.0):
        self._fill(self._mask("rrect", (*box, r), blur), fill, alpha, grad)

    def light(self, kind, geo, color, alpha=1.0, blur=0.0):
        """Additive light (glows, light pools)."""
        self._fill(self._mask(kind, geo, blur), color, alpha, add=True)

    def radial(self, cx, cy, rx, ry, color, alpha=1.0, add=True, power=1.6):
        """A soft radial pool of light (add) or shade (multiply toward color)."""
        x0, y0 = max(int((cx - rx) * SS), 0), max(int((cy - ry) * SS), 0)
        x1, y1 = min(int((cx + rx) * SS), self.w * SS), min(int((cy + ry) * SS), self.h * SS)
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32) / SS
        r = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        k = (np.clip(1 - r, 0, 1) ** power)[..., None] * alpha
        reg = self.a[y0:y1, x0:x1]
        if add:
            reg += hexrgb(color) * k
        else:
            reg[:] = reg * (1 - k) + hexrgb(color) * k

    def line(self, pts, color, width, alpha=1.0, blur=0.0):
        """A stroked polyline, masked only over its own bounding box."""
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        pad = width + blur * 3 + 2
        x0, y0 = max(int((min(xs) - pad) * SS), 0), max(int((min(ys) - pad) * SS), 0)
        x1, y1 = min(int((max(xs) + pad) * SS) + 1, self.w * SS), min(int((max(ys) + pad) * SS) + 1, self.h * SS)
        if x1 <= x0 or y1 <= y0:
            return
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).line([(x * SS - x0, y * SS - y0) for x, y in pts], fill=255, width=max(1, int(width * SS)),
                               joint="curve")
        if blur:
            m = m.filter(ImageFilter.GaussianBlur(blur * SS))
        k = np.asarray(m, np.float32)[..., None] / 255.0 * alpha
        reg = self.a[y0:y1, x0:x1]
        reg[:] = reg * (1 - k) + hexrgb(color) * k

    def capsule(self, p0, p1, w0, w1, fill=None, grad=None, alpha=1.0):
        """A tapered limb from p0 (width w0) to p1 (width w1) with round ends."""
        d = np.array(p1, float) - np.array(p0, float)
        n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-6)
        a, b = np.array(p0, float), np.array(p1, float)
        self.poly([tuple(a + n * w0 / 2), tuple(b + n * w1 / 2), tuple(b - n * w1 / 2), tuple(a - n * w0 / 2)],
                  fill, alpha, grad)
        self.ellipse((a[0] - w0 / 2, a[1] - w0 / 2, a[0] + w0 / 2, a[1] + w0 / 2), fill, alpha, grad)
        self.ellipse((b[0] - w1 / 2, b[1] - w1 / 2, b[0] + w1 / 2, b[1] + w1 / 2), fill, alpha, grad)

    def text(self, xy, s, font, color, anchor="mm", alpha=1.0, glow=0.0):
        m = Image.new("L", (self.w * SS, self.h * SS), 0)
        ImageDraw.Draw(m).text((xy[0] * SS, xy[1] * SS), s, font=font, fill=255, anchor=anchor)
        k = np.asarray(m, np.float32)[..., None] / 255.0
        if glow:
            g = np.asarray(m.filter(ImageFilter.GaussianBlur(glow * SS)), np.float32)[..., None] / 255.0
            self.a += hexrgb(color) * g * 0.9
        self.a[:] = self.a * (1 - k * alpha) + hexrgb(color) * k * alpha

    # ── whole-frame passes ───────────────────────────────────────────────────────────
    def grade(self, warm=(1.0, 1.0, 1.0), vignette=0.35, grain=5.0, seed=1, shadows="#1C2B5A", split=0.35):
        h, w = self.a.shape[:2]
        lum = (self.a @ np.array([0.3, 0.59, 0.11], np.float32))[..., None] / 255.0
        k = np.clip(1 - lum * 1.6, 0, 1) ** 2 * split          # cool the darks, keep the lights warm
        self.a[:] = self.a * (1 - k) + hexrgb(shadows) * k
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h * 0.45) / (h * 0.62)) ** 2)
        self.a *= (1 - vignette * np.clip(r - 0.55, 0, 1) ** 1.5)[..., None]
        self.a *= np.array(warm, np.float32)
        rng = np.random.default_rng(seed)
        self.a += rng.normal(0, grain, (h, w, 1)).astype(np.float32)

    def bloom(self, threshold=200.0, radius=18, strength=0.45):
        lum = self.a.max(axis=2, keepdims=True)
        hi = np.clip(self.a * np.clip((lum - threshold) / 55.0, 0, 1), 0, 255)
        im = Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius * SS))
        self.a += np.asarray(im, np.float32) * strength

    def image(self):
        im = Image.fromarray(np.clip(self.a, 0, 255).astype(np.uint8))
        return im.resize((self.w, self.h), Image.LANCZOS)
