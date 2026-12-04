"""The 2D media: a kitchen notebook (the "why", drawn by hand) and the pool photograph.

Every frame is a full 1080×1920 picture. Shapes are point lists in px, so Build can draw the
same strokes on screen one after another.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy.ndimage import binary_dilation, gaussian_filter, gaussian_filter1d, label

import hand as H
import world as W

WD, HT, S = 1080, 1920, 2
INK = (38, 34, 52)
CYAN, AMBER, RED = (22, 168, 204), (238, 140, 10), (222, 66, 52)


@lru_cache(None)
def _paper():
    r = np.random.default_rng(4)
    a = np.zeros((HT, WD, 3)) + [243, 235, 216]
    a += gaussian_filter(r.normal(size=(HT, WD)), 1.1)[..., None] * 9 + gaussian_filter(r.normal(size=(HT, WD)), 40)[..., None] * 150
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for x in range(40, WD, 64):
        d.line([(x, 0), (x, HT)], fill=(90, 140, 190, 46), width=2)
    for y in range(24, HT, 64):
        d.line([(0, y), (WD, y)], fill=(90, 140, 190, 46), width=2)
    return Image.alpha_composite(im, over)


def _smooth(pts, step=6.0, jitter=1.6, seed=0):
    p = np.asarray(pts, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s = np.linspace(0, d[-1], max(int(d[-1] / step), 2))
    q = np.stack([np.interp(s, d, p[:, 0]), np.interp(s, d, p[:, 1])], 1)
    r = np.random.default_rng(seed)
    wob = gaussian_filter(r.normal(size=(len(q), 2)), (5, 0)) * jitter * 2.6
    return q + wob


def stroke(im, pts, color=INK, width=7, seed=0, passes=2, alpha=235, jitter=1.6):
    over = Image.new("RGBA", (WD * S, HT * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for k in range(passes):
        q = _smooth(pts, jitter=jitter * (1 + 0.5 * k), seed=seed + 17 * k) * S
        w = width * S * (1.0 if k == 0 else 0.45)
        for i in range(len(q) - 1):
            t = i / (len(q) - 1)
            wi = w * (0.7 + 0.3 * np.sin(np.pi * min(max(t, 0.08), 0.92)))
            d.line([tuple(q[i]), tuple(q[i + 1])], fill=color + (alpha if k == 0 else alpha // 2,), width=max(int(wi), 1))
            d.ellipse([q[i][0] - wi / 2, q[i][1] - wi / 2, q[i][0] + wi / 2, q[i][1] + wi / 2], fill=color + (alpha if k == 0 else alpha // 2,))
    im.alpha_composite(over.resize((WD, HT), Image.LANCZOS))


def wash(im, poly, color, alpha=90, seed=1):
    """A watercolour fill: soft, uneven, darker at the edge."""
    mask = Image.new("L", (WD, HT), 0)
    ImageDraw.Draw(mask).polygon([tuple(p) for p in _smooth(poly, step=8, jitter=2.4, seed=seed)], fill=255)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)), float) / 255
    inner = np.asarray(mask.filter(ImageFilter.GaussianBlur(16)), float) / 255
    r = np.random.default_rng(seed)
    blot = gaussian_filter(r.normal(size=(HT, WD)), 26) * 9
    a = m * np.clip(alpha * (1.0 + 0.9 * np.clip(1 - inner, 0, 1) + 0.25 * blot), 0, 255)
    lay = np.zeros((HT, WD, 4), np.uint8)
    lay[..., :3] = color
    lay[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))


def arrow(im, a, b, color, width=24, seed=3):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    head = width * 2.6
    stroke(im, [a, b - d * head * 0.55], color, width, seed=seed, passes=2, jitter=1.1)
    tri = [b, b - d * head + n * head * 0.62, b - d * head - n * head * 0.62, b]
    wash(im, tri, color, 235, seed=seed)
    stroke(im, tri, color, width * 0.35, seed=seed + 1, passes=1, jitter=0.8)


def _light(im):
    """A warm lamp on the page and darker edges."""
    y, x = np.mgrid[0:HT, 0:WD].astype(float)
    r = np.hypot((x - WD * 0.32) / WD, (y - HT * 0.3) / HT)
    k = np.clip(1.13 - 0.62 * r ** 1.4, 0.55, 1.13)
    tint = np.stack([k * 1.02, k * 0.99, k * 0.93], -1)
    a = np.asarray(im.convert("RGB"), float) * tint
    return np.dstack([np.clip(a, 0, 255), np.full((HT, WD), 255)]).astype(np.uint8)


CX, SURF = 470, 640
GL, GR, GT, GB = 130, 810, 520, 1300
PX = 205.0  # px per world unit on the page


def _to_page(p, level):
    p = np.asarray(p, float)
    return np.stack([CX + p[:, 0] * PX, SURF + (level - p[:, 1]) * PX], 1)


def _glass(im):
    wash(im, [(GL + 14, SURF), (GR - 14, SURF), (GR - 22, GB - 40), (GL + 22, GB - 40)], (96, 184, 224), 62, seed=2)
    stroke(im, [(GL, GT), (GL + 10, GB - 60), (GL + 46, GB - 18), (CX, GB - 8), (GR - 46, GB - 18), (GR - 10, GB - 60), (GR, GT)], INK, 9, seed=5)
    xs = np.linspace(GL + 12, GR - 12, 40)
    stroke(im, np.stack([xs, SURF + 7 * np.sin(xs / 34)], 1), (24, 110, 160), 7, seed=8)


@lru_cache(None)
def hand_layers():
    """The 3D hand seen straight on, flattened to page layers: (mask, depth, shade, nail),
    so the drawn hand has the real anatomy and lines up with the 3D shot it dissolves from."""
    V, F, _, fr = H.hand("point", skin=W.X["skin"])
    to = W.unit((0.3, 0.1, -0.95))
    R = H.orient(fr, to, (0.55, 0.45, -0.7))
    level = W.SCALE_TOP + W.WATER_H
    tip = np.array([0.3, 0.0, level - 1.0])
    P = V @ R.T * W.CM + tip
    page = _to_page(P[:, [0, 2]], level) * S
    nrm = H.normals(P, F)
    lamp = W.unit((-0.65, -0.55, 0.52))
    val = np.clip(nrm @ lamp, 0, 1)
    order = np.argsort(-P[F, 1].mean(1))  # far triangles first
    size = (WD * S, HT * S)
    layers = [Image.new("F", size, v) for v in (1e3, 0.0, 0.0)]
    pens = [ImageDraw.Draw(a) for a in layers]
    for t in order:
        i = F[t]
        poly = [tuple(p) for p in page[i]]
        for d, v in zip(pens, (P[i, 1].mean(), val[i].mean(), fr["nail"][i].mean())):
            d.polygon(poly, fill=float(v))
    depth, shade, nail = (np.asarray(a.resize((WD, HT), Image.BILINEAR if n else Image.NEAREST), float) for n, a in enumerate(layers))
    cover = Image.fromarray(((np.asarray(layers[0]) < 999) * 255).astype(np.uint8)).resize((WD, HT), Image.LANCZOS)
    mask = gaussian_filter(np.asarray(cover, float) / 255, 1.2) > 0.5
    return mask, depth, shade, nail


def _largest(mask):
    lab, n = label(mask)
    if n == 0:
        return mask
    return lab == 1 + np.argmax(np.bincount(lab.ravel())[1:])


def trace(mask, smooth=2.5, every=4):
    """The outline of the largest blob in `mask`, as an ordered path of (x, y)."""
    m = np.pad(_largest(mask), 1)
    ys, xs = np.nonzero(m)
    start = (xs[ys == ys.min()].min(), ys.min())
    ring = [(-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1)]
    path, p, back = [start], start, 0
    for _ in range(40000):
        for k in range(1, 9):
            j = (back + k) % 8
            q = (p[0] + ring[j][0], p[1] + ring[j][1])
            if m[q[1], q[0]]:
                prev = ring[(j - 1) % 8]
                rel = (p[0] + prev[0] - q[0], p[1] + prev[1] - q[1])
                back, p = ring.index(rel), q
                break
        if p == start and len(path) > 2:
            break
        path.append(p)
    a = np.array(path, float) - 1
    a = gaussian_filter1d(a, smooth, axis=0, mode="wrap")
    return np.concatenate([a[::every], a[:1]])


def runs(path, keep):
    """Split a path into the stretches where `keep(points)` holds."""
    k = keep(path)
    if k.all():
        return [path]
    first = int(np.argmin(k))
    p, k = np.roll(path, -first, 0), np.roll(k, -first)
    out, cur = [], []
    for pt, ok in zip(p, k):
        if ok:
            cur.append(pt)
        else:
            if len(cur) > 3:
                out.append(np.array(cur))
            cur = []
    if len(cur) > 3:
        out.append(np.array(cur))
    return out


def _tint(im, alpha, color):
    lay = np.zeros((HT, WD, 4), np.uint8)
    lay[..., :3] = color
    lay[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))


def draw_hand(im):
    """Watercolour skin, then ink: outline, the folds between fingers, nail and knuckle creases."""
    mask, depth, shade, nail = hand_layers()
    r = np.random.default_rng(12)
    blot = gaussian_filter(r.normal(size=(HT, WD)), 20) * 12 + gaussian_filter(r.normal(size=(HT, WD)), 4) * 1.6
    soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), float) / 255
    edge = np.clip(1 - soft, 0, 1)
    body = gaussian_filter(mask.astype(float), 0.8)
    sh = gaussian_filter(np.where(mask, shade, 0), 5) / np.maximum(gaussian_filter(mask.astype(float), 5), 1e-3)
    _tint(im, body * 255, (247, 233, 214))                                       # paper under the paint
    _tint(im, body * (150 + 70 * edge + 26 * blot), (240, 166, 124))              # first wash
    _tint(im, body * np.clip((0.56 - sh) / 0.14, 0, 1) * (112 + 24 * blot), (196, 96, 82))   # shadow wash
    _tint(im, body * np.clip((0.30 - sh) / 0.10, 0, 1) * 90, (128, 62, 76))
    _tint(im, body * np.clip((sh - 0.80) / 0.14, 0, 1) * 120, (255, 236, 214))    # lit side
    under = np.arange(HT)[:, None] > SURF
    _tint(im, body * under * 52, (110, 190, 232))                                 # seen through the water
    nm = _largest((nail > 0.5) & mask)
    if nm.sum() > 80:
        nb = gaussian_filter(nm.astype(float), 1.5)
        _tint(im, nb * 215, (250, 196, 188))
        ys, xs = np.nonzero(nm)
        stroke(im, trace(nm, 3.5), INK, 4, seed=14, passes=1, alpha=215, jitter=0.5)
        cx, cy = xs.mean(), ys.mean()
        stroke(im, [(cx - 8, cy - 24), (cx - 13, cy - 4), (cx - 9, cy + 14)], (255, 252, 246), 6, seed=15, passes=1, jitter=0.4)
    # folds: where one part of the hand passes in front of another
    d = np.where(mask, depth, np.nan)
    jump = np.zeros((HT, WD), bool)
    for ax in (0, 1):
        step = np.abs(d - np.roll(d, 3, ax))
        jump |= (np.nan_to_num(step) > 0.16)
    jump &= binary_dilation(~mask, iterations=7) == 0
    lab, n = label(binary_dilation(jump, iterations=1))
    if n:
        sizes = np.bincount(lab.ravel())
        jump = (sizes[lab] > 150) & (lab > 0)
    wobble = gaussian_filter(jump.astype(float), 1.3)
    _tint(im, np.clip(wobble * 1.5, 0, 1) * (205 + 20 * blot), INK)
    for i, seg in enumerate(runs(trace(mask), lambda p: (p[:, 1] > 3) & (p[:, 0] > 3))):
        stroke(im, seg, INK, 8, seed=13 + i, passes=2, jitter=0.7)
    # knuckle creases across the pointing finger
    axis = np.array([0.3, 0.95])
    axis /= np.linalg.norm(axis)
    side = np.array([axis[1], -axis[0]])
    ys, xs = np.nonzero(mask)
    tip = np.array([xs[ys > ys.max() - 4].mean(), ys.max()])
    for k, (up, share) in enumerate(((190, 0.50), (213, 0.30), (385, 0.56), (410, 0.36))):
        c = tip - axis * up
        t = np.arange(-140, 141)
        pts = np.rint(c + side * t[:, None]).astype(int)
        inside = mask[np.clip(pts[:, 1], 0, HT - 1), np.clip(pts[:, 0], 0, WD - 1)]
        lab, _ = label(inside)
        if not inside.any():
            continue
        here = lab == lab[np.argmin(np.where(inside, np.abs(t), 999))]
        lo, hi = t[here].min(), t[here].max()
        mid, half = (lo + hi) / 2, (hi - lo) * share / 2
        u = np.linspace(-1, 1, 14)
        arc = c + side * (mid + u * half)[:, None] + axis * (9 * (1 - u ** 2))[:, None]
        stroke(im, arc, (112, 56, 52), 3.4 if k % 2 == 0 else 2.6, seed=70 + k, passes=1, alpha=170, jitter=0.5)


def blob_page(stage):
    """stage: 'blob' (the water shape), 'push' (arrows), 'finger' (the finger back, same arrows)."""
    im = _paper().copy()
    _glass(im)
    mask = hand_layers()[0]
    under = mask & (np.arange(HT)[:, None] >= SURF + 2)
    ys, xs = np.nonzero(under)
    bottom, mid_x = ys.max(), xs.mean()
    if stage in ("blob", "push"):
        _tint(im, gaussian_filter(under.astype(float), 0.8) * 60, (18, 112, 196))
        outline = trace(under)
        wash(im, outline, (18, 112, 196), 135, seed=6)
        stroke(im, outline, INK, 7, seed=9, jitter=0.7)
        above = mask & (np.arange(HT)[:, None] > SURF - 215)
        for seg in runs(trace(above, every=3), lambda p: (p[:, 1] < SURF - 6) & (p[:, 1] > SURF - 207)):
            for i in range(0, len(seg) - 5, 11):  # where the finger was: dashes
                stroke(im, seg[i:i + 6], INK, 4, seed=i, passes=1, alpha=125, jitter=0.4)
    else:
        draw_hand(im)
        row = np.nonzero(mask[SURF])[0]
        for sx, sd in ((row.min(), -1), (row.max(), 1)):  # the water meets the finger
            for k, (gap, ln) in enumerate(((8, 44), (36, 26))):
                xs_ = np.linspace(sx + sd * gap, sx + sd * (gap + ln), 10)
                stroke(im, np.stack([xs_, SURF + 12 + 13 * k - 5 * np.sin(np.linspace(0, np.pi, 10))], 1), (24, 110, 160), 4, seed=80 + k + sd, passes=1, jitter=0.4)
        xs_ = np.linspace(row.min() + 3, row.max() - 3, 24)
        stroke(im, np.stack([xs_, SURF + 11 * np.sin(np.linspace(0, np.pi, 24))], 1), (24, 110, 160), 5, seed=86, passes=1, jitter=0.4)
    if stage in ("push", "finger"):
        arrow(im, (mid_x - 78, bottom + 385), (mid_x - 78, bottom + 6), CYAN, 30, seed=20)
        arrow(im, (mid_x + 90, bottom - 82), (mid_x + 90, bottom + 297), AMBER, 30, seed=31)
        y = int(SURF + (bottom - SURF) * 0.5)
        row = np.nonzero(mask[y])[0]
        for sx, sd in ((row.min() - 20, -1), (row.max() + 20, 1)):
            arrow(im, (sx + sd * 120, y + 34), (sx, y), CYAN, 11, seed=41 + sd)
    return _light(im)


def cancel_page():
    """The tied side: everything pushes and pulls inside one glass."""
    im = _paper().copy()
    _glass(im)
    c, r = np.array([CX, 790.0]), 140.0
    t = np.linspace(0, 2 * np.pi, 70)
    ball = np.stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t)], 1)
    wash(im, ball, (252, 250, 244), 240, seed=15)
    stroke(im, ball, INK, 8, seed=16)
    stroke(im, np.stack([c[0] + 96 * np.cos(t[40:52]), c[1] + 96 * np.sin(t[40:52])], 1), (150, 150, 165), 7, seed=17, passes=1)
    top, bot = c[1] + r, GB - 46
    stroke(im, [(CX, top), (CX, bot)], RED, 10, seed=18, jitter=1.0)
    for y in (top + 6, bot - 4):
        stroke(im, np.stack([CX + 17 * np.cos(t), y + 10 * np.sin(t)], 1), RED, 9, seed=19, passes=1)
    spots = ((-150, top + 12, top + 206), (150, bot - 6, bot - 200))
    for i, (dx, y0, y1) in enumerate(spots):
        arrow(im, (CX + dx, y0), (CX + dx, y1), RED, 30, seed=21 + i)
        y = (y0 + y1) / 2
        for sgn in (1, -1):
            stroke(im, [(CX + dx - 80, y - 74 * sgn), (CX + dx + 80, y + 74 * sgn)], INK, 13, seed=500 + sgn + 10 * i)
    loop = np.stack([CX + 420 * np.cos(t * 1.06 + 0.4), 885 + 425 * np.sin(t * 1.06 + 0.4)], 1)
    stroke(im, loop, (120, 108, 150), 6, seed=60, passes=1, alpha=190, jitter=3.0)
    return _light(im)


def pool_photo():
    """The real pool, cut to the frame (seen from above, so it may be turned head-up)."""
    im = Image.open(W.MEDIA / "photos" / "floating_in_a_pool_unsplash.jpg").convert("RGB").rotate(180)
    w, h = im.size
    cw = int(h * WD / HT)
    x0 = int(w * 0.49 - cw / 2)
    im = im.crop((x0, 0, x0 + cw, h)).resize((WD, HT), Image.LANCZOS)
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.12)).enhance(1.08)
    y, x = np.mgrid[0:HT, 0:WD].astype(float)
    r = np.hypot((x - WD / 2) / WD, (y - HT * 0.45) / HT)
    a = np.asarray(im, float) * np.clip(1.1 - 0.55 * np.clip(r - 0.25, 0, 1), 0.6, 1.1)[..., None]
    return np.dstack([np.clip(a, 0, 255), np.full((HT, WD), 255)]).astype(np.uint8)
