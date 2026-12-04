"""Round four (user 2026-11-30: 'have a diagram on one part, just line art of the same scene'):
the left half is an ink drawing traced from the very same render (the plan: no shortcut, 65) on the
video's cream paper; the right half the lit 3D town with the new road jammed (80).
-> build/thumb/cover_plan.png (+ plan_small.png at feed size)"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

from thumb_letter import put, word

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
RED, WHITE = (255, 92, 70), (255, 250, 240)
PAPER, INK = np.array([244, 239, 228.0]), np.array([43, 43, 43.0])


def load(name):
    im = Image.open(T / f"plate_{name}.png").convert("RGB")
    W, H = im.size
    box = (int(W * 0.125), int(H * 0.167), int(W * 0.875), int(H * 0.917))  # same zoom on both
    return im.crop(box).resize((W, H), Image.LANCZOS)


def line_art(im):
    """Single ink lines (a small Canny: gradient, thin to the ridge, keep connected strokes) traced
    from the render; colour changes count more than light changes, so the sun's shadows mostly drop
    out. A pale wash of the scene's own colours under them, on the video's paper."""
    a = np.asarray(im, float) / 255
    sm = ndimage.median_filter(a, size=(5, 5, 1))
    lum = sm @ [0.3, 0.59, 0.11]
    chroma = sm / (sm.sum(2, keepdims=True) + 0.05)
    feats = [chroma[..., c] * 3.0 for c in range(3)] + [lum * 0.7]
    g = sum(np.hypot(ndimage.sobel(f, 1), ndimage.sobel(f, 0)) for f in feats)
    # thin: keep a pixel only if it is the strongest across the edge (4 directions)
    ang = (np.rad2deg(np.arctan2(sum(ndimage.sobel(f, 0) for f in feats), sum(ndimage.sobel(f, 1) for f in feats))) + 180) % 180
    keep = np.zeros_like(g, bool)
    for lo, hi, dy, dx in ((0, 22.5, 0, 1), (157.5, 180, 0, 1), (22.5, 67.5, 1, 1), (67.5, 112.5, 1, 0), (112.5, 157.5, 1, -1)):
        sel = (ang >= lo) & (ang < hi)
        n1 = np.roll(np.roll(g, dy, 0), dx, 1)
        n2 = np.roll(np.roll(g, -dy, 0), -dx, 1)
        keep |= sel & (g >= n1) & (g >= n2)
    hi_t, lo_t = np.percentile(g, 93), np.percentile(g, 82)
    weak = keep & (g > lo_t)
    lab, n = ndimage.label(weak, np.ones((3, 3)))
    strong_ids = np.unique(lab[keep & (g > hi_t)])
    lines = np.isin(lab, strong_ids[strong_ids > 0])
    size = ndimage.sum(lines, lab, np.arange(n + 1))
    lines &= size[lab] > 25  # drop specks
    ink = ndimage.gaussian_filter(ndimage.binary_dilation(lines, iterations=1).astype(float), 0.7)
    ink = np.clip(ink * 1.6, 0, 1)
    wash = ndimage.gaussian_filter(sm, (6, 6, 0))
    grey = wash.mean(2, keepdims=True)
    wash = PAPER / 255 * (0.86 + 0.14 * (0.5 * grey + 0.5 * wash))
    rng = np.random.default_rng(3)
    grain = ndimage.gaussian_filter(rng.standard_normal(a.shape[:2]), 1.2)[..., None] * 0.01
    out = wash + grain
    out = out * (1 - ink[..., None]) + INK / 255 * ink[..., None]
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).convert("RGBA")


plan = line_art(load("split_a"))
real = ImageEnhance.Color(ImageEnhance.Contrast(load("split_b")).enhance(1.1)).enhance(1.2).convert("RGBA")
W, H = plan.size
s = W / 1920
xt, xb = 0.43 * W, 0.24 * W  # the seam, top and bottom: the new road lies wholly on the right
yy, xx = np.mgrid[0:H, 0:W]
mask = Image.fromarray(((xx > xt + (xb - xt) * yy / H) * 255).astype(np.uint8), "L")
im = plan.copy()
im.paste(real, mask=mask)
# a torn-paper edge: the drawing's edge casts a soft shadow onto the render
edge = Image.fromarray(((np.abs(xx - (xt + (xb - xt) * yy / H)) < 3 * s) * 255).astype(np.uint8), "L")
sh = mask.filter(ImageFilter.GaussianBlur(14 * s))
shadow = np.clip((np.asarray(sh, float) - np.asarray(mask, float) * 0) / 255, 0, 1)
shadow = (np.clip(np.asarray(mask, float) / 255 - (1 - shadow), 0, 1) * 0)  # (kept simple: line only)
d = ImageDraw.Draw(im)
d.line([(xt, 0), (xb, H)], fill=(*INK.astype(int), 255), width=int(6 * s))
# darken the top of the render side a little for the words
g = (np.clip((H * 0.34 - yy[:, :1]) / (H * 0.34), 0, 1) * 110).astype(np.uint8)
top = Image.fromarray(np.repeat(g, W, 1), "L")
top = Image.fromarray(np.minimum(np.asarray(top), np.asarray(mask)), "L")
im.paste((20, 10, 18, 255), mask=top)
h = int(150 * s)
w1, w2 = word("ONE ROAD", h), word("TOO MANY?", h)
gap = int(36 * s)
x = (W - (w1.width + gap + w2.width)) // 2
put(im, w1, (x, int(40 * s)), WHITE)
put(im, w2, (x + w1.width + gap, int(40 * s)), RED)
n65, n80 = word("65", int(300 * s)), word("80", int(300 * s))
put(im, n65, (int(60 * s), H - n65.height - int(50 * s)), tuple(int(v) for v in INK))
put(im, n80, (W - n80.width - int(70 * s), H - n80.height - int(50 * s)), RED)
im = im.convert("RGB")
im.save(T / "cover_plan.png")
im.resize((320, 180), Image.LANCZOS).save(T / "plan_small.png")
print(T / "cover_plan.png")
