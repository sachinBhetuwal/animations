"""The wind tunnel: a lit steel test section, the wing, and the smoke that shows the air.

Units are scene units, z up, the air blows toward +x, the camera looks along +y (theta -90).
Smoke lies in the plane y = SHEET, just in front of the wing's near end, so a side view reads as
a true cross-section. All air positions come from flow.py.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import manimgx as m

import fiber
import flow
from mesh import FONTS, cam_basis, fbm, frozen, join, loft, noise, rgb, solid, textured, tube, unlit, _tube_mesh
from look import LOOK

HERE = Path(__file__).resolve().parent
Q = LOOK.q
SMOKE = LOOK.extra["smoke"]
SHEET = -0.95  # the smoke plane
SPAN = (-0.75, 3.4)  # near end to the far wall; hero views pull the near end closer  # the wing, near end to the far wall
BACK, FLOOR, CEIL = 3.4, -6.3, 7.0


# ── the wing ──────────────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def skin(seed: int = 5) -> np.ndarray:
    """Brushed aluminium skin: u runs round the section, v along the span. Panel seams, rivet
    rows, faint brush strokes and wear."""
    h, w = 1024, 2048
    streak = np.asarray(Image.fromarray((np.random.default_rng(seed).random((h, w // 64)) * 255).astype(np.uint8))
                        .resize((w, h), Image.BILINEAR), float) / 255
    a = 0.74 + 0.07 * (streak - 0.5) + 0.10 * (fbm(h, w, 256, seed) - 0.5)
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    seams_u = [0.07, 0.22, 0.38, 0.5, 0.62, 0.78, 0.93]
    seams_v = [0.04, 0.36, 0.68, 0.965]
    for u in seams_u:
        x = int(u * w)
        d.line([(x, 0), (x, h)], fill=(96, 100, 108), width=3)
        d.line([(x + 3, 0), (x + 3, h)], fill=(222, 226, 232), width=1)
        for y in range(10, h, 26):
            for o in (-11, 13):
                d.ellipse([x + o - 3, y - 3, x + o + 3, y + 3], fill=(120, 124, 132), outline=(214, 218, 226))
    for v in seams_v:
        y = int(v * h)
        d.line([(0, y), (w, y)], fill=(96, 100, 108), width=3)
        d.line([(0, y + 3), (w, y + 3)], fill=(222, 226, 232), width=1)
        for x in range(12, w, 28):
            d.ellipse([x - 3, y + 9, x + 3, y + 15], fill=(120, 124, 132), outline=(214, 218, 226))
    # a test model's livery: a black rubber de-icing boot round the nose, a red chordwise
    # stripe and a black-and-gold reference band near the near end
    rgb_ = np.asarray(im, float) / 255
    uu = np.linspace(0, 1, w)[None, :] * np.ones((h, 1))
    vv = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    sheen = 0.86 + 0.30 * np.exp(-((uu - 0.36) / 0.07) ** 2) + 0.16 * np.exp(-((uu - 0.16) / 0.05) ** 2)
    rgb_ = rgb_ * sheen[..., None]
    boot = ((uu > 0.452) & (uu < 0.548))[..., None]
    rgb_ = np.where(boot, np.array([0.055, 0.062, 0.075]) * (0.9 + 0.5 * np.exp(-((uu - 0.474) / 0.012) ** 2))[..., None], rgb_)
    for u in (0.452, 0.548):
        rgb_ = np.where((np.abs(uu - u) < 0.0028)[..., None], np.array([0.93, 0.94, 0.96]), rgb_)
    red = (vv > 0.085) & (vv < 0.150) & ~boot[..., 0]
    rgb_ = np.where(red[..., None], rgb_ * np.array([0.95, 0.20, 0.16]) * 1.1, rgb_)
    check = (vv > 0.175) & (vv < 0.198) & ~boot[..., 0]
    tile = (np.floor(uu * 44).astype(int) % 2).astype(bool)
    rgb_ = np.where((check & tile)[..., None], np.array([0.08, 0.08, 0.09]), rgb_)
    rgb_ = np.where((check & ~tile)[..., None], np.array([1.0, 0.76, 0.22]), rgb_)
    under = (uu > 0.556) & (uu < 0.985)
    bands = (np.floor(vv * 9).astype(int) % 2).astype(bool)
    base = rgb_.mean(-1, keepdims=True)
    rgb_ = np.where((under & bands)[..., None], base * np.array([1.25, 0.30, 0.20]), rgb_)
    rgb_ = np.where((under & ~bands)[..., None], np.clip(base * 1.45, 0, 1), rgb_)
    return np.dstack([(np.clip(rgb_, 0, 1) * 255).astype(np.uint8), np.full((h, w), 255, np.uint8)])


def wing(w: flow.Wing, span=SPAN, rim: str | None = "#DDEBFF", cap="#39475C", both=False, flip=False) -> m.Group:
    """The wing section as a solid: skinned surface, a dark cut end with a lit profile rim."""
    P = w.profile[::3]
    P = np.r_[P, P[:1]]
    n = len(P)
    arc = np.r_[0, np.cumsum(np.abs(np.diff(P)))]
    u = arc / arc[-1]
    ys = np.linspace(span[0], span[1], 9)
    V = np.concatenate([np.stack([P.real, np.full(n, y), P.imag], -1) for y in ys])
    uv = np.concatenate([np.stack([u, np.full(n, (y - span[0]) / (span[1] - span[0]))], -1) for y in ys])
    if w.camber < 0:  # the same wing upside down: its painted underside is now on top
        uv[:, 0] = 1 - uv[:, 0]
    if flip:  # the livery's near-end stripes at the far end (a wing that is about to roll over)
        uv[:, 1] = 1 - uv[:, 1]
    F = []
    for j in range(len(ys) - 1):
        a = j * n + np.arange(n - 1)
        F.append(np.stack([a, a + n, a + n + 1], 1))
        F.append(np.stack([a, a + n + 1, a + 1], 1))
    F = np.concatenate(F)
    # wind outward
    vol = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if vol < 0:
        F = F[:, ::-1]
    parts = [textured(V, F, uv, skin(), metallic=0.85, roughness=0.30, reflectance=0.6)]
    # the cut end: a fan between the upper and lower surface, station by station
    xs = np.linspace(w.profile.real.min() + 1e-3, w.profile.real.max() - 1e-3, 120)
    Pf = w.profile
    i0 = int(np.argmin(Pf.real))
    up, lo = Pf[: i0 + 1][::-1], Pf[i0:]
    lo = np.r_[lo, Pf[:1]]
    zu = np.interp(xs, up.real, up.imag)
    zl = np.interp(xs, lo.real, lo.imag)
    face = np.r_[np.stack([xs, np.full_like(xs, span[0]), zu], -1), np.stack([xs, np.full_like(xs, span[0]), zl], -1)]
    k = len(xs)
    a = np.arange(k - 1)
    Fc = np.r_[np.stack([a, a + k, a + k + 1], 1), np.stack([a, a + k + 1, a + 1], 1)]
    parts.append(solid((face, Fc), cap, metallic=0.55, roughness=0.42))
    # screw heads along the mean line of the cut end: a bolted test model
    bolts, holes = [], []
    for f_, r in ((0.10, 0.075), (0.27, 0.11), (0.46, 0.095), (0.64, 0.07), (0.79, 0.048)):
        j = int(f_ * (k - 1))
        c = np.array([xs[j], span[0], (zu[j] + zl[j]) / 2])
        bolts.append(_tube_mesh([c + [0, -0.035, 0], c + [0, 0.01, 0]], r, 28))
        t = np.linspace(0, 2 * np.pi, 29)[:-1]
        disc = np.r_[[c + [0, -0.045, 0]], c + [0, -0.045, 0] + r * 0.62 * np.stack([np.cos(t), 0 * t, np.sin(t)], -1)]
        holes.append((disc, np.array([[0, 1 + i, 1 + (i + 1) % 28] for i in range(28)])))
    parts.append(solid(join(bolts), "#AEB9CB", metallic=1.0, roughness=0.28))
    parts.append(solid(join(holes), "#1A2130", metallic=0.6, roughness=0.5))
    if rim:
        edge = np.stack([P.real, np.full(n, span[0] - 0.015), P.imag], -1)
        parts.append(tube(edge, rim, radius=0.022, sides=8))
    if both:
        for part in list(parts[1:]):
            far = part.copy()
            pts = far.points.copy()
            pts[:, 1] = span[0] + span[1] - pts[:, 1]
            far.points = pts
            parts.append(far)
    return m.Group(*parts)


def spar(w: flow.Wing, span=SPAN, clear: bool = False) -> m.Group:
    """The wing's mount. clear: no smoke in front yet, so the wall shadow shows at full weight
    (under smoke a strong one reads as soot)."""
    return mount(w, clear)


SHADE = (0.9, -0.6, 4.6)  # the wall shadow's plane: centre x, centre z, half size
CAST = (1.05, -1.35)  # how far down and along the key light throws the wing's near end


@lru_cache(maxsize=None)
def shadow_texture(w: flow.Wing, soft: float, strength: int = 125) -> np.ndarray:
    """The wing's shadow on the far wall: sharp-ish at the root, sliding down to the near end."""
    n, (cx, cz, half) = 512, SHADE
    im = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(im)
    for f in np.linspace(0, 1, 48):
        d.polygon([((c.real + f * CAST[0] - cx + half) / (2 * half) * n,
                    (half - (c.imag + f * CAST[1] - cz)) / (2 * half) * n) for c in w.profile], fill=255)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(soft * n / (2 * half))), float) / 255
    root = Image.new("L", (n, n), 0)
    ImageDraw.Draw(root).polygon([((c.real - cx + half) / (2 * half) * n, (half - (c.imag - cz)) / (2 * half) * n)
                                  for c in w.profile], fill=255, outline=255, width=14)
    touch = np.asarray(root.filter(ImageFilter.GaussianBlur(0.16 * n / (2 * half))), float) / 255
    return frozen(np.dstack([np.zeros((n, n, 3)), np.maximum(a * strength, touch * max(strength, 150))]).astype(np.uint8))


@lru_cache(maxsize=None)
def pool_texture() -> np.ndarray:
    n = 256
    x = np.linspace(-1, 1, n)
    a = np.clip(1 - np.sqrt(x[None] ** 2 + x[:, None] ** 2), 0, 1) ** 1.4
    return frozen(np.dstack([np.zeros((n, n, 3)), a * 175]).astype(np.uint8))


@lru_cache(maxsize=None)
def glow_texture(color: str, strength: float) -> np.ndarray:
    n = 256
    x = np.linspace(-1, 1, n)
    a = np.clip(1 - np.sqrt(x[None] ** 2 + x[:, None] ** 2), 0, 1) ** 1.7 * strength
    return frozen(np.dstack([np.broadcast_to((rgb(color) * 255).astype(np.uint8), (n, n, 3)), (a * 255).astype(np.uint8)]).astype(np.uint8))


def mount(w: flow.Wing, clear: bool = False) -> m.Group:
    """The wing's root: a steel turntable bolted to the far wall, with the shadows the wing
    throws on that wall and on the floor."""
    y = BACK - 0.03
    centre = w.to_world(complex(0.5 * (w.to_map(w.nose).real + w.to_map(w.tail).real), 0))
    cx, cz = (w.nose.real + w.tail.real) / 2, (w.nose.imag + w.tail.imag) / 2
    R = 2.75

    def disc(r0, r1, yy, n=96):
        t = np.linspace(0, 2 * np.pi, n + 1)[:-1]
        ring_ = lambda r: np.stack([cx + r * np.cos(t), np.full(n, yy), cz + r * np.sin(t)], -1)
        V = np.r_[ring_(r0), ring_(r1)]
        i = np.arange(n)
        j = (i + 1) % n
        return V, np.r_[np.stack([i, i + n, j + n], 1), np.stack([i, j + n, j], 1)]

    bolts = join([_tube_mesh([(cx + 2.48 * np.cos(a), y - 0.1, cz + 2.48 * np.sin(a)), (cx + 2.48 * np.cos(a), y, cz + 2.48 * np.sin(a))],
                             0.075, 12) for a in np.linspace(0, 2 * np.pi, 25)[:-1]])
    rim = join([_tube_mesh([(cx + r * np.cos(a), y - 0.05, cz + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 121)], t, 10)
                for r, t in ((R, 0.085), (2.22, 0.035))])
    sx, sz, half = SHADE
    shade = _plane((sx - half, y - 0.16, sz + half), (2 * half, 0, 0), (0, 0, -2 * half), shadow_texture(w, 0.12, 215) if clear else shadow_texture(w, 0.15, 150))
    floor = _plane((cx - 3.4, BACK - 0.2, FLOOR + 0.02), (6.8, 0, 0), (0, -5.6, 0), pool_texture())
    warm = _plane((cx - 4.6, y - 0.13, cz + 4.4), (9.2, 0, 0), (0, 0, -8.8), glow_texture("#FF9E45", 0.30))
    return m.Group(warm, solid(disc(0.02, R, y), "#3A475E", metallic=0.55, roughness=0.55), solid(rim, "#5E6C84", metallic=1.0, roughness=0.42),
                   solid(bolts, "#8E9AB0", metallic=1.0, roughness=0.35), shade, floor, _plane((cx - 3.6, BACK - 0.25, FLOOR + 0.04), (7.2, 0, 0), (0, -5.0, 0), glow_texture("#FF9E45", 0.17)))


# ── smoke ─────────────────────────────────────────────────────────────────────────────────
def ribbon_mesh(x, z, width, y=SHEET):
    """A flat strip along the path (x, z) in the plane y, facing a side-on camera (guide marks)."""
    p = np.stack([x, z], -1).astype(float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    side = np.stack([-tan[:, 1], tan[:, 0]], -1) * width / 2
    V = np.zeros((2 * len(p), 3))
    V[0::2] = np.stack([(p + side)[:, 0], np.full(len(p), y), (p + side)[:, 1]], -1)
    V[1::2] = np.stack([(p - side)[:, 0], np.full(len(p), y), (p - side)[:, 1]], -1)
    i = np.arange(len(p) - 1) * 2
    return V, np.r_[np.stack([i, i + 1, i + 3], 1), np.stack([i, i + 3, i + 2], 1)]


def smoke(w: flow.Wing, y=SHEET, opacity=1.0, seed=0, **kw) -> m.MeshMobject:
    """A sheet of fine fibrous smoke in the plane y (see fiber.Air.texture for the options)."""
    img = fiber.air(w).texture(seed=seed, opacity=opacity, **kw)
    return _plane((fiber.X0, y, fiber.Z1), (fiber.X1 - fiber.X0, 0, 0), (0, 0, fiber.Z0 - fiber.Z1), img)


def rake(w: flow.Wing, x: float = -3.05) -> m.Group:
    """The smoke rake: a vertical streamlined strut with a brass nozzle at every filament."""
    split = w.split_height(fiber.START)
    lines = w.streamlines(split + fiber.NOZZLES[1:-1], x0=fiber.START, x1=x + 0.5)
    zs = [float(np.interp(x, L.x, L.z)) for L in lines]
    y = SHEET + 0.1
    parts = [solid(_tube_mesh([(x - 0.22, y, FLOOR), (x - 0.22, y, CEIL)], 0.10, 20), "#59657A", metallic=0.85, roughness=0.35)]
    noz = join([_tube_mesh([(x - 0.22, y, z), (x + 0.02, y, z)], 0.045, 12) for z in zs])
    parts.append(solid(noz, "#C8A15A", metallic=1.0, roughness=0.3))
    return m.Group(*parts, footing(x - 0.22, y))


def footing(x: float, y: float, r: float = 0.46) -> m.Group:
    """Where a strut meets the floor: a bolted base plate, a collar, and the dark contact under it."""
    t = np.linspace(0, 2 * np.pi, 49)[:-1]
    top = FLOOR + 0.13
    cap = np.r_[[[x, y, top]], np.stack([x + r * np.cos(t), y + r * np.sin(t), np.full_like(t, top)], -1)]
    faces = np.array([[0, 1 + i, 1 + (i + 1) % 48] for i in range(48)])
    side = _tube_mesh([(x, y, FLOOR), (x, y, top)], r, 48)
    collar = _tube_mesh([(x, y, top), (x, y, top + 0.32)], 0.17, 24)
    bolts = join([_tube_mesh([(x + 0.74 * r * np.cos(a), y + 0.74 * r * np.sin(a), top),
                              (x + 0.74 * r * np.cos(a), y + 0.74 * r * np.sin(a), top + 0.07)], 0.055, 10)
                  for a in np.linspace(0.4, 0.4 + 2 * np.pi, 7)[:-1]])
    s = 2.6 * r
    contact = _plane((x - s + 0.2, y + s, FLOOR + 0.07), (2 * s, 0, 0), (0, -2 * s, 0), pool_texture())
    return m.Group(solid((cap, faces), "#7A879C", metallic=0.8, roughness=0.45), solid(side, "#5E6B80", metallic=0.9, roughness=0.4),
                   solid(collar, "#8E9AB0", metallic=1.0, roughness=0.35), solid(bolts, "#B4BED0", metallic=1.0, roughness=0.3), contact)


# ── the room ──────────────────────────────────────────────────────────────────────────────
def _font(px, bold=True):
    names = sorted(FONTS.rglob("*NotoSans*Bold*.ttf" if bold else "*NotoSans*Regular*.ttf")) or sorted(FONTS.rglob("*.ttf"))
    return ImageFont.truetype(str(names[0]), px)


@lru_cache(maxsize=None)
def wall_texture(seed: int = 12) -> np.ndarray:
    """The far wall: dark blue-grey acoustic panels in bolted steel frames, an observation
    window onto a dim control room; lit from the ceiling and floor strips."""
    W_, H_ = 2048, 2048  # covers x -10..10, z -8..9
    px = lambda x: (x + 10) / 20 * W_
    py = lambda z: (9 - z) / 17 * H_
    base = 0.5 + 0.18 * (fbm(H_, W_, 300, seed) - 0.5) + 0.08 * (fbm(H_, W_, 6, seed + 3, 3) - 0.5)
    col = np.stack([base * 0.215, base * 0.285, base * 0.385], -1)
    zz = 9 - np.arange(H_) / H_ * 17
    light = 0.62 + 0.75 * np.exp(-((zz - 6.4) / 3.2) ** 2) + 0.35 * np.exp(-((zz + 6.2) / 2.2) ** 2) + 0.22 * np.exp(-((zz - 0.3) / 3.0) ** 2)
    xx = -10 + np.arange(W_) / W_ * 20
    pools = 1 + 0.16 * np.cos(xx * 2 * np.pi / 4.4)[None, :] * np.exp(-((zz - 5.5) / 3.5) ** 2)[:, None]
    col = col * light[:, None, None] * pools[..., None] * 0.62
    r2 = ((xx[None, :] - 0.7) / 4.6) ** 2 + ((zz[:, None] - 0.2) / 4.4) ** 2
    pool = np.exp(-r2)[..., None]
    col = col * (0.5 + 1.0 * pool) + pool**1.3 * np.array([0.20, 0.115, 0.045])
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    # perforated acoustic dots
    for x in np.arange(-10, 10, 0.2):
        for z in np.arange(-8, 9, 0.2):
            cx, cy = px(x), py(z)
            d.ellipse([cx - 2.2, cy - 2.2, cx + 2.2, cy + 2.2], fill=(0, 0, 0, 60))
    for x in np.arange(-9.9, 10.1, 3.3):
        X0 = px(x)
        d.rectangle([X0 - 9, 0, X0 + 9, H_], fill=(52, 66, 88, 255))
        d.line([(X0 - 9, 0), (X0 - 9, H_)], fill=(120, 142, 176, 200), width=3)
        d.line([(X0 + 11, 0), (X0 + 11, H_)], fill=(0, 0, 0, 150), width=7)
        for z in np.arange(-7.6, 9, 0.8):
            d.ellipse([X0 - 4, py(z) - 4, X0 + 4, py(z) + 4], fill=(150, 165, 190, 255), outline=(20, 26, 36, 255))
    for z in (4.9, -4.9):
        Y0 = py(z)
        d.rectangle([0, Y0 - 13, W_, Y0 + 13], fill=(58, 73, 96, 255))
        d.line([(0, Y0 - 13), (W_, Y0 - 13)], fill=(132, 154, 188, 220), width=3)
        d.line([(0, Y0 + 16), (W_, Y0 + 16)], fill=(0, 0, 0, 150), width=8)
        for x in np.arange(-9.8, 10, 0.55):
            d.ellipse([px(x) - 4, Y0 - 4, px(x) + 4, Y0 + 4], fill=(150, 165, 190, 255), outline=(20, 26, 36, 255))
    return np.dstack([np.asarray(im), np.full((H_, W_), 255, np.uint8)])


@lru_cache(maxsize=None)
def deck_texture(seed: int = 31, top: bool = False) -> np.ndarray:
    """Floor plates (or the ceiling): brushed steel tiles with seams, slotted vents and bolts."""
    n = 1024
    a = 0.5 + 0.25 * (fbm(n, n, 128, seed) - 0.5) + 0.12 * (fbm(n, n, 4, seed + 7, 2) - 0.5)
    tint = np.array([0.13, 0.15, 0.20]) if not top else np.array([0.07, 0.09, 0.13])
    im = Image.fromarray((np.clip(a[..., None] * tint * 1.5, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im, "RGBA")
    step = n // 6
    for k in range(7):
        for horiz in (0, 1):
            p = k * step
            line = [(p, 0), (p, n)] if horiz else [(0, p), (n, p)]
            d.line(line, fill=(6, 9, 15, 230), width=6)
            d.line([(x + 5, y + 5) for x, y in line], fill=(150, 172, 205, 90), width=2)
    for i in range(6):
        for j in range(6):
            x, y = i * step, j * step
            for bx, by in ((16, 16), (step - 16, 16), (16, step - 16), (step - 16, step - 16)):
                d.ellipse([x + bx - 5, y + by - 5, x + bx + 5, y + by + 5], fill=(92, 106, 130, 255), outline=(10, 14, 22, 255))
            if (i + j) % 3 == 0:
                for s in range(6):
                    d.rounded_rectangle([x + 40, y + 42 + s * 16, x + step - 40, y + 49 + s * 16], 3, fill=(4, 6, 10, 220))
    return np.dstack([np.asarray(im), np.full((n, n), 255, np.uint8)])


def _plane(p0, du, dv, tex, nu=2, nv=2, uvrep=(1, 1), lit=False, rough=0.5, metal=0.0):
    """A textured rectangle: corner p0, edges du (texture u) and dv (texture v, downward)."""
    p0, du, dv = (np.asarray(q, float) for q in (p0, du, dv))
    V = np.array([p0, p0 + du, p0 + du + dv, p0 + dv])
    uv = np.array([[0, 0], [uvrep[0], 0], [uvrep[0], uvrep[1]], [0, uvrep[1]]], float)
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=lit, roughness=rough, metallic=metal)


@lru_cache(maxsize=None)
def strip_texture(color: str = "#E4F1FF") -> np.ndarray:
    h = 64
    v = np.linspace(-1, 1, h)[:, None] * np.ones((1, 8))
    a = np.clip(np.exp(-(v / 0.28) ** 2) + 0.4 * np.exp(-(v / 0.7) ** 2), 0, 1)
    a[0] = a[-1] = 0
    return np.dstack([np.broadcast_to((rgb(color) * 255).astype(np.uint8), (h, 8, 3)), (a * 255).astype(np.uint8)])


def room() -> m.Group:
    """The test section: far wall, floor and ceiling with light strips, steel ribs."""
    parts = [_plane((-10, BACK, 9), (20, 0, 0), (0, 0, -17), wall_texture())]
    # floor and ceiling run from the far wall toward the camera
    parts.append(_plane((-10, BACK, FLOOR), (20, 0, 0), (0, -11, 0), deck_texture(), lit=True, rough=0.42, metal=0.45))
    parts.append(_plane((-10, BACK, CEIL), (20, 0, 0), (0, -11, 0), deck_texture(top=True), lit=False))
    glow = strip_texture("#B9C9DC")
    for y in (BACK - 0.7, BACK - 3.2):
        parts.append(_plane((-10, y + 0.55, CEIL - 0.03), (20, 0, 0), (0, -1.1, 0), glow))
    parts.append(_plane((-10, BACK - 0.04, CEIL - 0.35), (20, 0, 0), (0, 0, -0.7), glow))
    parts.append(_plane((-10, BACK - 0.04, FLOOR + 0.55), (20, 0, 0), (0, 0, -0.5), strip_texture("#1D456E")))
    ribs = []
    for x in (-6.4, 6.4):
        ribs.append(_tube_mesh([(x, BACK - 0.15, FLOOR), (x, BACK - 0.15, CEIL)], 0.17, 20))
    for z in (FLOOR + 0.12, CEIL - 0.12):
        ribs.append(_tube_mesh([(-10, BACK - 0.18, z), (10, BACK - 0.18, z)], 0.15, 20))
    parts.append(solid(join(ribs), "#4A5568", metallic=0.85, roughness=0.4))
    return m.Group(*parts)


@lru_cache(maxsize=None)
def env_hdr() -> str:
    """What the metal reflects: a dark tunnel with bright strips above and a cool one below."""
    path = HERE / "build" / "env_tunnel.hdr"
    w, h = 256, 128
    el = np.linspace(np.pi / 2, -np.pi / 2, h)[:, None] * np.ones((1, w))
    az = np.linspace(-np.pi, np.pi, w)[None] * np.ones((h, 1))
    img = np.zeros((h, w, 3)) + np.array([0.035, 0.05, 0.08])
    for e0, width, k, c in ((1.05, 0.10, 3.4, (0.9, 0.95, 1.0)), (0.55, 0.05, 2.0, (0.85, 0.92, 1.0)),
                            (-0.5, 0.12, 0.9, (0.35, 0.65, 1.0)), (0.05, 0.25, 0.25, (0.55, 0.65, 0.85))):
        img += (np.exp(-((el - e0) / width) ** 2) * (0.8 + 0.2 * np.cos(az * 6)) * k)[..., None] * np.array(c)
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


def lights(scene) -> None:
    scene.add(m.EnvironmentLight(env_hdr(), intensity=0.55),
              m.SunLight(np.array([-3.0, -3.5, 8.0]), color="#FFE3BC", intensity=2.1, shadows=True),
              m.PointLight(np.array([-0.4, -2.6, 2.6]), color="#FFC27A", intensity=70.0),
              m.SunLight(np.array([7.0, -3.0, 1.5]), color="#FFB46A", intensity=0.7, shadows=False),
              m.SunLight(np.array([-2.0, -4.0, -6.0]), color="#3F6FB8", intensity=0.3, shadows=False))


# ── explanatory marks (thin, unlit; they are diagrams, not props) ───────────────────────────
def arrow(a, b, color, width=0.09, head=0.34, y=SHEET - 0.12, glow=True, opacity=1.0) -> m.Group:
    """A flat glowing arrow from a to b (x, z) in a side view."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]])
    neck = b - d * head

    def poly(grow, yy, op):
        pts = [a + n * (width / 2 + grow) - d * grow, neck + n * (width / 2 + grow) - d * grow * 1.2,
               neck + n * (head * 0.52 + grow * 1.7) - d * grow * 1.2, b + d * grow * 2.0,
               neck - n * (head * 0.52 + grow * 1.7) - d * grow * 1.2, neck - n * (width / 2 + grow) - d * grow * 1.2,
               a - n * (width / 2 + grow) - d * grow]
        V = np.array([[p[0], yy, p[1]] for p in pts])
        F = np.array([[0, 1, 5], [0, 5, 6], [2, 3, 4]])
        return unlit((V, F), color, op * opacity)

    parts = [poly(0.0, y, 1.0)]
    if glow:
        parts = [poly(0.07, y + 0.02, 0.18), poly(0.03, y + 0.01, 0.3)] + parts
    return m.Group(*parts)


def cross(center, size, color, width=0.17, y=SHEET - 0.3, opacity=1.0) -> m.Group:
    c = np.asarray(center, float)
    strokes = []
    for sx in (1, -1):
        d = np.array([sx, 1.0]) / np.sqrt(2) * size / 2
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        for grow, yy, op in ((0.1, y + 0.02, 0.2), (0.0, y, 1.0)):
            a, b = c - d * (1 + grow / size), c + d * (1 + grow / size)
            h = n * (width / 2 + grow)
            V = np.array([[p[0], yy - 0.001 * sx, p[1]] for p in (a + h, b + h, b - h, a - h)])
            strokes.append(unlit((V, np.array([[0, 1, 2], [0, 2, 3]])), color, op * opacity))
    return m.Group(*strokes)


def dashed(x, z, color, width=0.07, dash=0.22, gap=0.15, y=SHEET - 0.1, opacity=1.0) -> m.Mobject:
    p = np.stack([x, z], -1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    parts, start = [], 0.0
    while start < s[-1]:
        ss = np.linspace(start, min(start + dash, s[-1]), 8)
        v, f = ribbon_mesh(np.interp(ss, s, p[:, 0]), np.interp(ss, s, p[:, 1]), width, y)
        parts.append((v, f))
        start += dash + gap
    return unlit(join(parts), color, opacity)


@lru_cache(maxsize=None)
def blob_texture(color: str, strength: float = 0.75) -> np.ndarray:
    n = 256
    x = np.linspace(-1, 1, n)
    r = np.sqrt(x[None] ** 2 + x[:, None] ** 2)
    a = np.clip(np.exp(-(r / 0.55) ** 2) - np.exp(-(1 / 0.55) ** 2), 0, 1) * strength
    wisp = 0.85 + 0.3 * (fbm(n, n, 48, 8) - 0.5)
    return frozen(np.dstack([np.broadcast_to((rgb(color) * 255).astype(np.uint8), (n, n, 3)), (np.clip(a * wisp, 0, 1) * 255).astype(np.uint8)]))


def glow_patch(center, w_, h_, color, strength=0.75, y=SHEET + 0.04, tilt: float = 0.0) -> m.MeshMobject:
    """A soft cloud of colour in the smoke plane (pressure)."""
    c = np.asarray(center, float)
    t = np.radians(tilt)
    ex = np.array([np.cos(t), 0, np.sin(t)]) * w_ / 2
    ez = np.array([-np.sin(t), 0, np.cos(t)]) * h_ / 2
    o = np.array([c[0], y, c[1]])
    V = np.array([o - ex + ez, o + ex + ez, o + ex - ez, o - ex - ez])
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float),
                    blob_texture(color, strength), lit=False)


def marker(center, color, r=0.17, y=SHEET - 0.3, opacity=1.0) -> m.Group:
    """A diagram's packet: a flat disc in a soft halo."""
    t = np.linspace(0, 2 * np.pi, 41)[:-1]
    c = np.array([center[0], y, center[1]])
    V = np.r_[[c], c + r * np.stack([np.cos(t), 0 * t, np.sin(t)], -1)]
    F = np.array([[0, 1 + i, 1 + (i + 1) % 40] for i in range(40)])
    return m.Group(glow_patch(center, r * 6, r * 6, color, 0.8 * opacity, y=y + 0.02), unlit((V, F), color, opacity))


