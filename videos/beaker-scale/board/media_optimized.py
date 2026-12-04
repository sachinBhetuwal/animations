"""Cohesive light-background watercolor-and-ink visual engine for beaker-scale (_optimized).

Uses sketch.py's warm cream notebook paper, organic double-pass ink strokes, watercolor washes,
and real anatomical MakeHuman watercolor hands (pointing finger for hovering; wrist-extended
open palm for realistically pushing a full-sized horizontal 500 ml plastic bottle underwater).
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import binary_dilation, gaussian_filter, label

import hand as H
import sketch as SK
import world as WLD

W, H_PX = 1080, 1920
HERE = Path(__file__).resolve().parent

FONT_PATH = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"

AMBER = (255, 154, 8)          # #FF9A08
CREAM = (246, 242, 233)        # #F6F2E9
INK = SK.INK                   # (38, 34, 52)
RED = SK.RED                   # (222, 66, 52)


@lru_cache(None)
def font(size: int, weight: int = 600) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(FONT_PATH, size)
    f.set_variation_by_axes([weight])
    return f


def _ease_out(x: float) -> float:
    x = min(max(float(x), 0.0), 1.0)
    return 1.0 - (1.0 - x) ** 3


def _smooth(x: float) -> float:
    x = min(max(float(x), 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


@lru_cache(1)
def _tint_array() -> np.ndarray:
    y, x = np.mgrid[0:H_PX, 0:W].astype(np.float32)
    r = np.hypot((x - W * 0.32) / W, (y - H_PX * 0.3) / H_PX)
    k = np.clip(1.13 - 0.62 * r ** 1.4, 0.55, 1.13)
    return np.stack([k * 1.02, k * 0.99, k * 0.93], -1)


def _tint_array_h(h: int) -> np.ndarray:
    y, x = np.mgrid[0:h, 0:W].astype(np.float32)
    off = h - H_PX
    r = np.hypot((x - W * 0.32) / W, (y - off - H_PX * 0.3) / H_PX)
    k = np.clip(1.13 - 0.62 * r ** 1.4, 0.55, 1.13)
    return np.stack([k * 1.02, k * 0.99, k * 0.93], -1)


def _apply_light_rgba(im: Image.Image) -> Image.Image:
    w_im, h_im = im.size
    arr = np.asarray(im.convert("RGBA"), np.float32)
    tint = _tint_array() if h_im == H_PX else _tint_array_h(h_im)
    rgb = np.clip(arr[..., :3] * tint, 0, 255)
    out = np.dstack([rgb, arr[..., 3]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _centered_text(draw: ImageDraw.ImageDraw, xy: tuple[float, float], text: str,
                   sz: int, color: tuple[int, ...], weight: int = 600) -> None:
    f = font(sz, weight=weight)
    bb = draw.textbbox((0, 0), text, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    draw.text((xy[0] - tw / 2, xy[1] - th / 2), text, font=f, fill=color)


def _draw_dashed_ink(im: Image.Image, x0: float, x1: float, y: float,
                     color: tuple[int, int, int] = INK, width: int = 5,
                     dash: int = 24, gap: int = 18, alpha: int = 190, seed: int = 700) -> None:
    x = float(x0)
    k = 0
    while x < x1 - 4:
        x_end = min(x + dash, x1)
        SK.stroke(im, [(x, y), (x_end, y)], color, width, seed=seed + k, passes=1, alpha=alpha, jitter=0.6)
        x += dash + gap
        k += 1


def _wipe_y(layer: Image.Image, p: float, y0: int, y1: int, downward: bool = True) -> Image.Image:
    p = min(max(float(p), 0.0), 1.0)
    if p <= 0.01:
        return Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    if p >= 1.0:
        return layer
    arr = np.array(layer).copy()
    if downward:
        cut = int(round(y0 + p * (y1 - y0)))
        arr[cut:, :, 3] = 0
    else:
        cut = int(round(y1 - p * (y1 - y0)))
        arr[:cut, :, 3] = 0
    return Image.fromarray(arr, "RGBA")


def _fade_rgba(layer: Image.Image, p: float) -> Image.Image:
    p = min(max(float(p), 0.0), 1.0)
    if p <= 0.01:
        return Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    if p >= 1.0:
        return layer
    arr = np.array(layer).copy()
    arr[..., 3] = (arr[..., 3].astype(np.float32) * p).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _paste_shifted(base: Image.Image, layer: Image.Image, dx: int, dy: int) -> Image.Image:
    tmp = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    tmp.paste(layer, (int(dx), int(dy)))
    return Image.alpha_composite(base, tmp)


# ─────────────────────────────────────────────────────────────────────────────
# SHARED WATERCOLOR MAKEHUMAN HAND RENDERER (POINTING + OPEN-PALM PUSH)
# ─────────────────────────────────────────────────────────────────────────────
PALM_TOP_PAD = 300


def _tint_to_h(im: Image.Image, alpha: np.ndarray, color: tuple[int, int, int]) -> None:
    lay = np.zeros((*alpha.shape, 4), np.uint8)
    lay[..., :3] = color
    lay[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    im.alpha_composite(Image.fromarray(lay))


def _stroke_h(im: Image.Image, pts, color=INK, width=7, seed=0, passes=2, alpha=235, jitter=1.6) -> None:
    w_im, h_im = im.size
    s = SK.S
    over = Image.new("RGBA", (w_im * s, h_im * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for k in range(passes):
        q = SK._smooth(pts, jitter=jitter * (1 + 0.5 * k), seed=seed + 17 * k) * s
        w_s = width * s * (1.0 if k == 0 else 0.45)
        for i in range(len(q) - 1):
            t = i / (len(q) - 1)
            wi = w_s * (0.7 + 0.3 * np.sin(np.pi * min(max(t, 0.08), 0.92)))
            col = color + (alpha if k == 0 else alpha // 2,)
            d.line([tuple(q[i]), tuple(q[i + 1])], fill=col, width=max(int(wi), 1))
            d.ellipse([q[i][0] - wi / 2, q[i][1] - wi / 2, q[i][0] + wi / 2, q[i][1] + wi / 2], fill=col)
    im.alpha_composite(over.resize((w_im, h_im), Image.LANCZOS))


def _render_hand_watercolor(mask: np.ndarray, depth: np.ndarray, shade: np.ndarray,
                            nail: np.ndarray, add_knuckles: bool = False,
                            draw_nail: bool = True) -> Image.Image:
    h_im, w_im = mask.shape
    im = Image.new("RGBA", (w_im, h_im), (0, 0, 0, 0))
    r = np.random.default_rng(12)
    blot = gaussian_filter(r.normal(size=(h_im, w_im)), 20) * 12 + gaussian_filter(r.normal(size=(h_im, w_im)), 4) * 1.6
    soft = np.asarray(Image.fromarray((mask * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)), float) / 255
    edge = np.clip(1 - soft, 0, 1)
    body = gaussian_filter(mask.astype(float), 0.8)
    sh = gaussian_filter(np.where(mask, shade, 0), 5) / np.maximum(gaussian_filter(mask.astype(float), 5), 1e-3)

    _tint_to_h(im, body * 255, (247, 233, 214))
    _tint_to_h(im, body * (150 + 70 * edge + 26 * blot), (240, 166, 124))
    _tint_to_h(im, body * np.clip((0.56 - sh) / 0.14, 0, 1) * (112 + 24 * blot), (196, 96, 82))
    _tint_to_h(im, body * np.clip((0.30 - sh) / 0.10, 0, 1) * 90, (128, 62, 76))
    _tint_to_h(im, body * np.clip((sh - 0.80) / 0.14, 0, 1) * 120, (255, 236, 214))

    if draw_nail:
        nm = SK._largest((nail > 0.5) & mask)
        if nm.sum() > 80:
            nb = gaussian_filter(nm.astype(float), 1.5)
            _tint_to_h(im, nb * 215, (250, 196, 188))
            ys, xs = np.nonzero(nm)
            _stroke_h(im, SK.trace(nm, 3.5), INK, 4, seed=14, passes=1, alpha=215, jitter=0.5)
            cx, cy = xs.mean(), ys.mean()
            _stroke_h(im, [(cx - 8, cy - 24), (cx - 13, cy - 4), (cx - 9, cy + 14)],
                      (255, 252, 246), 6, seed=15, passes=1, jitter=0.4)

    d = np.where(mask, depth, np.nan)
    jump = np.zeros((h_im, w_im), bool)
    for ax in (0, 1):
        step = np.abs(d - np.roll(d, 3, ax))
        jump |= (np.nan_to_num(step) > 0.16)
    jump &= binary_dilation(~mask, iterations=7) == 0
    lab, n = label(binary_dilation(jump, iterations=1))
    if n:
        sizes = np.bincount(lab.ravel())
        jump = (sizes[lab] > 120) & (lab > 0)
    wobble = gaussian_filter(jump.astype(float), 1.3)
    _tint_to_h(im, np.clip(wobble * 1.5, 0, 1) * (205 + 20 * blot), INK)

    for i, seg in enumerate(SK.runs(SK.trace(mask), lambda p: (p[:, 1] > 3) & (p[:, 0] > 3) & (p[:, 0] < w_im - 4))):
        _stroke_h(im, seg, INK, 8, seed=13 + i, passes=2, jitter=0.7)

    if add_knuckles:
        axis = np.array([0.3, 0.95])
        axis /= np.linalg.norm(axis)
        side = np.array([axis[1], -axis[0]])
        ys, xs = np.nonzero(mask)
        tip = np.array([xs[ys > ys.max() - 4].mean(), ys.max()])
        for k, (up, share) in enumerate(((190, 0.50), (213, 0.30), (385, 0.56), (410, 0.36))):
            c = tip - axis * up
            t = np.arange(-140, 141)
            pts = np.rint(c + side * t[:, None]).astype(int)
            inside = mask[np.clip(pts[:, 1], 0, h_im - 1), np.clip(pts[:, 0], 0, w_im - 1)]
            lab_k, _ = label(inside)
            if not inside.any():
                continue
            here = lab_k == lab_k[np.argmin(np.where(inside, np.abs(t), 999))]
            lo, hi = t[here].min(), t[here].max()
            mid, half = (lo + hi) / 2, (hi - lo) * share / 2
            u = np.linspace(-1, 1, 14)
            arc = c + side * (mid + u * half)[:, None] + axis * (9 * (1 - u ** 2))[:, None]
            _stroke_h(im, arc, (112, 56, 52), 3.4 if k % 2 == 0 else 2.6, seed=70 + k, passes=1, alpha=170, jitter=0.5)

    return _apply_light_rgba(im)


@lru_cache(1)
def _point_hand_layer() -> Image.Image:
    """Pointing MakeHuman hand (used ONLY for B02.1 hovering finger)."""
    mask, depth, shade, nail = SK.hand_layers()
    return _render_hand_watercolor(mask, depth, shade, nail, add_knuckles=True)


@lru_cache(1)
def _palm_push_hand_layer() -> tuple[tuple[Image.Image, Image.Image], int, int]:
    """Top-down MakeHuman hand pressing the horizontal plastic bottle just beneath the water surface.

    Returns ((front_rgba, back_rgba), palm_center_x, bottle_top_y).
    """
    V, Q, Wm, bones = H._extract(1.0)
    rot = {}
    n_palm = H._palm_frame(bones)
    rot["wrist.R"] = H._flex(bones, "wrist.R", n_palm, -32.0)
    flex_specs = {
        2: (34.0, 44.0, 28.0),
        3: (38.0, 48.0, 30.0),
        4: (40.0, 50.0, 30.0),
        5: (38.0, 46.0, 28.0),
    }
    for f, (a0, a1, a2) in flex_specs.items():
        rot[H.FINGERS[f][0]] = H._flex(bones, H.FINGERS[f][0], n_palm, a0)
        rot[H.FINGERS[f][1]] = H._flex(bones, H.FINGERS[f][1], n_palm, a1)
        rot[H.FINGERS[f][2]] = H._flex(bones, H.FINGERS[f][2], n_palm, a2)
    rot["finger1-1.R"] = H._flex(bones, "finger1-1.R", n_palm, 20.0)
    rot["finger1-2.R"] = H._flex(bones, "finger1-2.R", n_palm, 25.0)
    rot["finger1-3.R"] = H._flex(bones, "finger1-3.R", n_palm, 20.0)

    T = H._transforms(bones, rot)

    nail_m = np.zeros(len(V))

    # Critical: hand coordinates must be scaled by H.CM = 10.0 to match H.hand() scale!
    P = H._skin(V, Wm, T) * H.CM
    A = nail_m[:, None]
    for _ in range(2):
        P, Q, A = H.subdivide(P, Q, A)
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    nm = np.clip((A[:, 0] - 0.28) * 2.4, 0, 1)

    wristR, _ = T["wrist.R"]
    arm_v = H.unit(T["lowerarm02.R"][0] @ (bones["lowerarm01.R"]["head"] - bones["wrist.R"]["head"]))
    palm_v = H.unit(wristR @ n_palm)

    def basis(a, b):
        a = H.unit(np.asarray(a, float))
        b = np.asarray(b, float)
        b = H.unit(b - a * (a @ b))
        return np.stack([a, b, np.cross(a, b)], 1)

    # Forearm straight down from top; palm rests on top of bottle (above waterline), fingers grip top-front shoulder
    R_ori = basis((-0.08, 0.42, 0.90), (0.0, 0.48, -0.88)) @ basis(arm_v, palm_v).T
    scale = WLD.CM * 0.44
    P_rot = P @ R_ori.T * scale

    mcp3 = ((T["finger3-1.R"][0] @ bones["finger3-1.R"]["head"] + T["finger3-1.R"][1]) * H.CM) @ R_ori.T * scale
    pg_m3 = SK._to_page(mcp3[[0, 2]][None], 0.0)[0]

    by_top = 656
    dx_world = (415.0 - pg_m3[0]) / SK.PX
    dz_world = (pg_m3[1] - (by_top - 16.0)) / SK.PX
    P_world = P_rot + np.array([dx_world, 0.0, dz_world])

    page = (SK._to_page(P_world[:, [0, 2]], 0.0) + np.array([0.0, PALM_TOP_PAD])) * SK.S
    nrm = H.normals(P_world, F)
    lamp = WLD.unit((-0.65, -0.55, 0.52))
    val = np.clip(nrm @ lamp, 0, 1)
    order = np.argsort(-P_world[F, 1].mean(1))
    h_pad = H_PX + PALM_TOP_PAD
    size = (W * SK.S, h_pad * SK.S)
    layers = [Image.new("F", size, v) for v in (1e3, 0.0, 0.0)]
    pens = [ImageDraw.Draw(a) for a in layers]
    for tri in order:
        idx = F[tri]
        poly = [tuple(p) for p in page[idx]]
        for pen, v in zip(pens, (P_world[idx, 1].mean(), val[idx].mean(), nm[idx].mean())):
            pen.polygon(poly, fill=float(v))
    depth, shade, nail = (np.asarray(a.resize((W, h_pad), Image.BILINEAR if n else Image.NEAREST), float)
                          for n, a in enumerate(layers))
    cover = Image.fromarray(((np.asarray(layers[0]) < 999) * 255).astype(np.uint8)).resize((W, h_pad), Image.LANCZOS)
    mask = gaussian_filter(np.asarray(cover, float) / 255, 1.2) > 0.5

    im_lit = _render_hand_watercolor(mask, depth, shade, nail, add_knuckles=False, draw_nail=False)
    arr = np.array(im_lit)
    y_grid = np.arange(h_pad)[:, None]
    behind = (y_grid > by_top + PALM_TOP_PAD) & (depth > float(mcp3[1]) + 0.95)
    arr_front = arr.copy()
    arr_front[behind, 3] = 0
    arr_back = arr.copy()
    arr_back[~behind, 3] = 0
    return (Image.fromarray(arr_front, "RGBA"), Image.fromarray(arr_back, "RGBA")), 415, by_top


# ─────────────────────────────────────────────────────────────────────────────
# 1. 12 FPS STEPPED SKETCHBOOK HOVER (B02.1 second half — zero glass contact)
# ─────────────────────────────────────────────────────────────────────────────
@lru_cache(1)
def _sketch_hover_static() -> dict[str, Image.Image]:
    im = SK._paper().copy()
    tx0, tx1, ty0, ty1, surf = 155, 785, 490, 1140, 625
    SK.wash(im, [(tx0 + 14, surf), (tx1 - 14, surf), (tx1 - 22, ty1 - 16), (tx0 + 22, ty1 - 16)],
            (96, 184, 224), 62, seed=2)
    SK.stroke(im, [(tx0, ty0), (tx0 + 10, ty1 - 30), (tx0 + 36, ty1 - 8), (470, ty1 - 4),
                   (tx1 - 36, ty1 - 8), (tx1 - 10, ty1 - 30), (tx1, ty0)], INK, 9, seed=5)
    xs = np.linspace(tx0 + 12, tx1 - 12, 40)
    SK.stroke(im, np.stack([xs, surf + 7 * np.sin(xs / 34)], 1), (24, 110, 160), 7, seed=8)
    _draw_dashed_ink(im, tx0 + 25, tx1 - 25, 606, color=RED, width=5, dash=22, gap=16, alpha=215, seed=90)

    sx0, sx1, sy0, sy1 = 165, 775, 1142, 1295
    SK.wash(im, [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], (82, 78, 72), 205, seed=91)
    SK.stroke(im, [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1), (sx0, sy0)], INK, 7, seed=92)
    SK.wash(im, [(335, 1174), (605, 1174), (605, 1262), (335, 1262)], (220, 232, 220), 235, seed=93)
    SK.stroke(im, [(335, 1174), (605, 1174), (605, 1262), (335, 1262), (335, 1174)], INK, 5, seed=94)

    d = ImageDraw.Draw(im)
    _centered_text(d, (470, 1218), "580 g", 48, INK + (255,), weight=600)
    _centered_text(d, (655, 555), "NO CONTACT", 36, RED + (255,), weight=600)

    lit_bg = Image.fromarray(SK._light(im), "RGBA")
    return {"bg": lit_bg, "hand": _point_hand_layer()}


def sketch_hover_B021(t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    layers = _sketch_hover_static()
    step = int(t_local * 12.0)
    rng = np.random.default_rng(300 + step)
    jx = int(rng.integers(-1, 2))
    jy = int(rng.integers(-1, 2))
    hy = -255 + int(round(6.0 * np.sin(step * 0.45)))

    bg = layers["bg"]
    if jx or jy:
        shifted = bg.copy()
        shifted.paste(bg, (jx, jy))
        bg = shifted
    out = _paste_shifted(bg, layers["hand"], jx, hy + jy)
    return out.convert("RGB")


# ─────────────────────────────────────────────────────────────────────────────
# 2 & 3. BIG HORIZONTAL 500 ML BOTTLE + TOP-DOWN HAND (B03.2 & B03.3)
# Exact 2D hydrostatic displacement:
#   Tank inner width = 750 px; bottle cross-section = 70,100 px^2 (minus ~1,800 px^2 floating skim)
#   -> water rises exactly 91 px (ORIG_Y=832 -> LIFT_Y=741) as bottle moves down 86 px (by_top: 656 -> 742),
#   so the risen water meets the exact top of the submerged bottle with ZERO water covering the hand!
# ─────────────────────────────────────────────────────────────────────────────
TX0, TX1, TY0, TY1 = 125, 895, 515, 1140
ORIG_Y = 832
LIFT_Y = 741
SUB_TRAVEL = 86


@lru_cache(1)
def _bottle_notebook_layers() -> dict[str, Image.Image]:
    (palm_front, palm_back), contact_x, contact_y = _palm_push_hand_layer()

    # A. Base page + wide tank + sketchy scale
    base = SK._paper().copy()
    SK.stroke(base, [(TX0, TY0), (TX0 + 8, TY1 - 12), (TX1 - 8, TY1 - 12), (TX1, TY0)], INK, 9, seed=201)
    SK.wash(base, [(140, 1142), (880, 1142), (880, 1300), (140, 1300)], (82, 78, 72), 205, seed=202)
    SK.stroke(base, [(140, 1142), (880, 1142), (880, 1300), (140, 1300), (140, 1142)], INK, 7, seed=203)
    SK.wash(base, [(355, 1176), (665, 1176), (665, 1268), (355, 1268)], (220, 232, 220), 235, seed=204)
    SK.stroke(base, [(355, 1176), (665, 1176), (665, 1268), (355, 1268), (355, 1176)], INK, 5, seed=205)
    base_lit = Image.fromarray(SK._light(base), "RGBA")

    # B. Tall wavy watercolor water volume (surface at y=500 inside local layer)
    wat = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.wash(wat, [(TX0 + 10, 500), (TX1 - 10, 500), (TX1 - 14, 1220), (TX0 + 14, 1220)], (96, 184, 224), 76, seed=210)
    xs = np.linspace(TX0 + 10, TX1 - 10, 48)
    SK.stroke(wat, np.stack([xs, 500 + 6 * np.sin(xs / 36)], 1), (24, 110, 160), 7, seed=211)
    wat_lit = _apply_light_rgba(wat)

    # C. Dashed original waterline at ORIG_Y=832
    dash_im = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    _draw_dashed_ink(dash_im, TX0 + 12, TX1 - 12, ORIG_Y, color=(40, 88, 124), width=4, dash=20, gap=16, alpha=175, seed=215)
    dash_lit = _apply_light_rgba(dash_im)

    # D. BIG realistic horizontal 500 ml plastic bottle (~437 px wide x 182 px tall)
    by_top = contact_y
    by_bot = by_top + 182
    by_mid = (by_top + by_bot) / 2.0
    bx_left = 245
    bx_body_r = 565
    bx_neck_r = 645
    bx_cap_r = 682

    bot = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    bottle_poly = [
        (bx_left + 26, by_top),
        (bx_body_r - 12, by_top),
        (bx_body_r + 36, by_top + 28),
        (bx_neck_r, by_mid - 32),
        (bx_neck_r, by_mid + 32),
        (bx_body_r + 36, by_bot - 28),
        (bx_body_r - 12, by_bot),
        (bx_left + 26, by_bot),
        (bx_left, by_bot - 24),
        (bx_left, by_top + 24),
    ]
    cap_poly = [
        (bx_neck_r, by_mid - 35), (bx_cap_r, by_mid - 35),
        (bx_cap_r, by_mid + 35), (bx_neck_r, by_mid + 35),
    ]
    SK.wash(bot, bottle_poly, (248, 251, 255), 250, seed=220)
    SK.wash(bot, [(bx_left + 32, by_top + 16), (bx_body_r - 18, by_top + 16),
                  (bx_body_r - 18, by_top + 52), (bx_left + 32, by_top + 52)], (255, 255, 255), 180, seed=221)
    SK.stroke(bot, bottle_poly + [bottle_poly[0]], INK, 8, seed=222)
    for rx in (320, 390, 460, 525):
        SK.stroke(bot, [(rx, by_top + 14), (rx, by_bot - 14)], (120, 152, 178), 4.5, seed=223 + rx, passes=1, alpha=165)
    SK.stroke(bot, [(bx_neck_r - 12, by_mid - 36), (bx_neck_r - 12, by_mid + 36)], INK, 5, seed=228, passes=1)
    SK.wash(bot, cap_poly, RED, 245, seed=229)
    SK.stroke(bot, cap_poly + [cap_poly[0]], INK, 6, seed=230)
    bot_lit = _apply_light_rgba(bot)

    bot_mask_im = Image.new("L", (W, H_PX), 0)
    bmd = ImageDraw.Draw(bot_mask_im)
    bmd.polygon(bottle_poly, fill=255)
    bmd.polygon(cap_poly, fill=255)

    # E. Single continuous stretchy amber push arrow for B03.2 (clear right of bottle & hand)
    arr1 = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.arrow(arr1, (845, 760), (845, 955), SK.AMBER, 28, seed=232)
    arr2_steps = []
    for k_step, y_end in enumerate(np.linspace(955, 1130, 6)):
        a_im = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
        SK.arrow(a_im, (845, 760), (845, float(y_end)), SK.AMBER, 28, seed=232)
        arr2_steps.append(_apply_light_rgba(a_im))

    # F. Lifted water amber watercolor band (B03.3: strictly between LIFT_Y=741 and ORIG_Y=832, around bottle)
    lifted_band = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.wash(lifted_band, [(TX0 + 10, LIFT_Y + 4), (TX1 - 10, LIFT_Y + 4),
                          (TX1 - 10, ORIG_Y - 2), (TX0 + 10, ORIG_Y - 2)], SK.AMBER, 150, seed=240)
    lift_arrow = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.arrow(lift_arrow, (935, ORIG_Y + 4), (935, LIFT_Y - 4), SK.AMBER, 18, seed=241)

    grav_arrows = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    for gx, s_id in ((185, 242), (785, 243)):
        SK.arrow(grav_arrows, (gx, (LIFT_Y + ORIG_Y) // 2), (gx, 1065), SK.AMBER, 26, seed=s_id)

    return {
        "base": base_lit,
        "wat": wat_lit,
        "dash": dash_lit,
        "bottle": bot_lit,
        "bottle_mask": bot_mask_im,
        "palm_front": palm_front,
        "palm_back": palm_back,
        "bottle_mid_y": int(round(by_mid)),
        "arr1": _apply_light_rgba(arr1),
        "arr2_steps": arr2_steps,
        "lifted_band": _apply_light_rgba(lifted_band),
        "lift_arrow": _apply_light_rgba(lift_arrow),
        "grav_arrows": _apply_light_rgba(grav_arrows),
    }


def _water_cropped(wat_lit: Image.Image, water_top: int, clip_bottom: int = TY1 - 14) -> Image.Image:
    dy = water_top - 500
    shifted = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    shifted.paste(wat_lit, (0, dy))
    arr = np.array(shifted)
    arr[clip_bottom:, :, 3] = 0
    return Image.fromarray(arr, "RGBA")


def _mask_out_bottle(layer: Image.Image, bottle_mask_im: Image.Image, dy: int) -> Image.Image:
    shifted_m = Image.new("L", (W, H_PX), 0)
    shifted_m.paste(bottle_mask_im, (0, int(dy)))
    arr = np.array(layer).copy()
    arr[np.array(shifted_m) > 64, 3] = 0
    return Image.fromarray(arr, "RGBA")


def notebook_bottle_B032(t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    layers = _bottle_notebook_layers()
    im = layers["base"].copy()

    t0 = W_fn("B03.2", "pushing")
    t_alm = W_fn("B03.2", "almost")
    t_push2 = W_fn("B03.2", "push", 2)
    p1 = _smooth((t_global - t0) / 2.2) * 0.45
    p_bob = -0.10 * float(np.sin(np.pi * np.clip((t_global - t_alm) / max(t_push2 - t_alm, 0.4), 0.0, 1.0)))
    p_pre = 0.27 * _smooth((t_global - (t_alm + 0.35)) / max(t_push2 - t_alm - 0.35, 0.4))
    p2 = 0.28 * _smooth((t_global - t_push2) / 1.6)
    p_sub = float(np.clip(p1 + p_bob + p_pre + p2, 0.0, 1.0))

    dy = int(round(SUB_TRAVEL * p_sub))
    water_top = int(round(ORIG_Y - (ORIG_Y - LIFT_Y) * p_sub))
    im = Image.alpha_composite(im, _water_cropped(layers["wat"], water_top))
    if p_sub > 0.03:
        im = Image.alpha_composite(im, _mask_out_bottle(layers["dash"], layers["bottle_mask"], dy))

    im = _paste_shifted(im, layers["palm_back"], 0, dy - PALM_TOP_PAD)
    im = _paste_shifted(im, layers["bottle"], 0, dy)
    im = _paste_shifted(im, layers["palm_front"], 0, dy - PALM_TOP_PAD)

    d = ImageDraw.Draw(im)
    if t_global >= t_alm:
        _centered_text(d, (415, layers["bottle_mid_y"] + 56 + dy), "AIR ~ 0 g", 36, INK + (255,), weight=600)

    p_arr1 = _ease_out((t_global - t_push2) / 0.45)
    p_arr2 = _ease_out((t_global - W_fn("B03.2", "through")) / 0.55)
    if p_arr2 > 0.02:
        steps = layers["arr2_steps"]
        idx = min(int(round(p_arr2 * (len(steps) - 1))), len(steps) - 1)
        im = Image.alpha_composite(im, steps[idx])
    elif p_arr1 > 0:
        im = Image.alpha_composite(im, _wipe_y(layers["arr1"], p_arr1, 750, 965, downward=True))

    grams = int(round(580 + 500 * p_arr2))
    d = ImageDraw.Draw(im)
    _centered_text(d, (510, 1222), f"{grams} g", 48, INK + (255,), weight=600)
    if p_arr2 > 0.3:
        _centered_text(d, (770, 1222), "+500 g", 42, AMBER + (255,), weight=700)

    return im.convert("RGB")


# ─────────────────────────────────────────────────────────────────────────────
# 3. LIGHT WATERCOLOR NOTEBOOK: LIFTED WATER AGAINST GRAVITY (B03.3)
# ─────────────────────────────────────────────────────────────────────────────
def notebook_lift_B033(t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    layers = _bottle_notebook_layers()
    im = layers["base"].copy()

    t_lift = W_fn("B03.3", "lift")
    t_grav = W_fn("B03.3", "Gravity")
    p_lift = _ease_out((t_global - t_lift) / 0.85)
    p_grav = _ease_out((t_global - t_grav) / 0.50)
    p_eq = _ease_out((t_global - W_fn("B03.3", "equal")) / 0.45)

    # Bottle stays held right beneath the risen surface (never pushing hand underwater!)
    bob = int(round(3.0 * np.sin(t_local * 3.6)))
    dy = SUB_TRAVEL + bob
    water_top = LIFT_Y + int(round(bob * 0.5))
    im = Image.alpha_composite(im, _water_cropped(layers["wat"], water_top))

    if p_lift > 0.02:
        band_masked = _mask_out_bottle(layers["lifted_band"], layers["bottle_mask"], dy)
        band_wiped = _wipe_y(band_masked, p_lift, LIFT_Y, ORIG_Y, downward=False)
        im = Image.alpha_composite(im, band_wiped)
        im = Image.alpha_composite(im, _wipe_y(layers["lift_arrow"], p_lift, LIFT_Y - 10, ORIG_Y + 10, downward=False))

    im = Image.alpha_composite(im, _mask_out_bottle(layers["dash"], layers["bottle_mask"], dy))
    im = _paste_shifted(im, layers["palm_back"], 0, dy - PALM_TOP_PAD)
    im = _paste_shifted(im, layers["bottle"], 0, dy)
    im = _paste_shifted(im, layers["palm_front"], 0, dy - PALM_TOP_PAD)

    if p_grav > 0:
        im = Image.alpha_composite(im, _wipe_y(layers["grav_arrows"], p_grav, (LIFT_Y + ORIG_Y) // 2 - 10, 1075, downward=True))

    d = ImageDraw.Draw(im)
    _centered_text(d, (510, 1222), "1080 g", 48, INK + (255,), weight=600)
    _centered_text(d, (770, 1222), "+500 g", 42, AMBER + (255,), weight=700)
    if p_lift > 0.30:
        _centered_text(d, (715, 685), "1 BOTTLE LIFTED", 34, INK + (255,), weight=600)
    if p_eq > 0:
        _centered_text(d, (715, 565), "PUSH = LIFTED WATER", 34, INK + (int(255 * p_eq),), weight=700)

    return im.convert("RGB")


# ─────────────────────────────────────────────────────────────────────────────
# 4. SPLIT-SCREEN BRIDGE (B03.4 first half — Sunlit 3D top <-> Warm Notebook bottom)
# ─────────────────────────────────────────────────────────────────────────────
@lru_cache(1)
def _finger_3d_frame() -> Image.Image:
    return Image.open(HERE / "key_B03_4_a.png").convert("RGB").resize((W, H_PX), Image.LANCZOS)


@lru_cache(1)
def _paper_lit_rgb() -> Image.Image:
    return Image.fromarray(SK._light(SK._paper()), "RGBA").convert("RGB")


def split_bridge_B034(t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    top_crop = _finger_3d_frame().crop((0, 250, W, 250 + 840))

    bot_diag = notebook_lift_B033(t_local, length, max(t_global, W_fn("B03.3", "equal") + 0.5), W_fn).crop((0, 475, W, 1150))
    dw = int(round(W * 0.68))
    dh = int(round((1150 - 475) * 0.68))
    bot_scaled = bot_diag.resize((dw, dh), Image.LANCZOS)

    canvas = _paper_lit_rgb().copy()
    canvas.paste(top_crop, (0, 0))
    px = (W - dw) // 2
    py = 865
    canvas.paste(bot_scaled, (px, py))

    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 840, W, 852], fill=AMBER)
    d.rectangle([px - 2, py - 2, px + dw + 2, py + dh + 2], outline=INK, width=3)
    return canvas


# ─────────────────────────────────────────────────────────────────────────────
# 5. LIGHT WATERCOLOR NOTEBOOK: STEEL BALL & OUTSIDE WIRE (B05.1)
# ─────────────────────────────────────────────────────────────────────────────
@lru_cache(1)
def _steel_notebook_layers() -> dict[str, Image.Image]:
    im = SK._paper().copy()
    tx0, tx1, ty0, ty1, surf, orig_y = 155, 785, 490, 1140, 640, 780
    cx = float(SK.CX)

    SK.wash(im, [(tx0 + 14, surf), (tx1 - 14, surf), (tx1 - 22, ty1 - 16), (tx0 + 22, ty1 - 16)],
            (96, 184, 224), 68, seed=308)
    SK.wash(im, [(tx0 + 14, surf + 4), (tx1 - 14, surf + 4),
                 (tx1 - 16, orig_y), (tx0 + 16, orig_y)], SK.AMBER, 130, seed=310)
    _draw_dashed_ink(im, tx0 + 16, tx1 - 16, orig_y, color=(40, 88, 124), width=4, dash=20, gap=16, alpha=185, seed=311)
    SK.stroke(im, [(tx0, ty0), (tx0 + 10, ty1 - 30), (tx0 + 36, ty1 - 8), (cx, ty1 - 4),
                   (tx1 - 36, ty1 - 8), (tx1 - 10, ty1 - 30), (tx1, ty0)], INK, 9, seed=309)
    xs = np.linspace(tx0 + 12, tx1 - 12, 40)
    SK.stroke(im, np.stack([xs, surf + 7 * np.sin(xs / 34)], 1), (24, 110, 160), 7, seed=307)

    # Sketchy scale housing + desk horizon so the beaker isn't floating
    SK.wash(im, [(165, 1142), (775, 1142), (775, 1265), (165, 1265)], (82, 78, 72), 205, seed=320)
    SK.stroke(im, [(165, 1142), (775, 1142), (775, 1265), (165, 1265), (165, 1142)], INK, 7, seed=321)
    SK.wash(im, [(355, 1170), (585, 1170), (585, 1238), (355, 1238)], (220, 232, 220), 235, seed=322)
    SK.stroke(im, [(355, 1170), (585, 1170), (585, 1238), (355, 1238), (355, 1170)], INK, 5, seed=323)
    SK.stroke(im, [(70, 1268), (870, 1268)], (96, 86, 76), 5, seed=324, passes=1, alpha=165)

    # Support stand arm at top holding the outside suspension wire
    SK.stroke(im, [(W - 40, 165), (cx - 18, 165)], (68, 72, 84), 10, seed=325, jitter=0.8)
    t = np.linspace(0, 2 * np.pi, 70)
    ring = np.stack([cx + 12 * np.cos(t), 165 + 12 * np.sin(t)], 1)
    SK.stroke(im, ring, INK, 6, seed=326, passes=1)

    cy, r = 955.0, 115.0
    ball = np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1)
    SK.wash(im, ball, (92, 102, 114), 230, seed=312)
    SK.stroke(im, ball, INK, 8, seed=313)
    SK.stroke(im, np.stack([cx + 78 * np.cos(t[40:52]), cy + 78 * np.sin(t[40:52])], 1),
              (220, 226, 232), 7, seed=314, passes=1)
    SK.stroke(im, [(cx, 177), (cx, cy - r)], (55, 60, 72), 6, seed=315, jitter=0.6)

    base_lit = Image.fromarray(SK._light(im), "RGBA")

    down_arr = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.arrow(down_arr, (670, 795), (670, 1110), SK.AMBER, 28, seed=316)

    wire_arr = Image.new("RGBA", (W, H_PX), (0, 0, 0, 0))
    SK.arrow(wire_arr, (405, 470), (405, 235), SK.CYAN, 26, seed=317)

    return {
        "base": base_lit,
        "down": _apply_light_rgba(down_arr),
        "wire": _apply_light_rgba(wire_arr),
    }


def notebook_steel_B051(t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    layers = _steel_notebook_layers()
    im = layers["base"].copy()

    p_down = _ease_out((t_global - W_fn("B05.1", "pushes")) / 0.50)
    p_wire = _ease_out((t_global - W_fn("B05.1", "outside")) / 0.45)

    if p_down > 0:
        im = Image.alpha_composite(im, _wipe_y(layers["down"], p_down, 795, 1125, downward=True))
    if p_wire > 0:
        im = Image.alpha_composite(im, _wipe_y(layers["wire"], p_wire, 225, 480, downward=False))

    d = ImageDraw.Draw(im)
    _centered_text(d, (635, 505), "1 BALL OF", 34, INK + (255,), weight=600)
    _centered_text(d, (635, 550), "WATER LIFTED", 34, INK + (255,), weight=600)
    if p_down > 0.5:
        _centered_text(d, (470, 1320), "WATER'S WEIGHT", 34, INK + (255,), weight=600)
    if p_wire > 0.5:
        _centered_text(d, (695, 300), "WIRE HOLDS", 34, INK + (255,), weight=600)
        _centered_text(d, (695, 345), "THE REST", 34, INK + (255,), weight=600)

    return im.convert("RGB")


RENDERERS = {
    "sketch_hover_B021": sketch_hover_B021,
    "notebook_bottle_B032": notebook_bottle_B032,
    "notebook_lift_B033": notebook_lift_B033,
    "split_bridge_B034": split_bridge_B034,
    "notebook_steel_B051": notebook_steel_B051,
}


def render_media(name: str, t_local: float, length: float, t_global: float, W_fn) -> Image.Image:
    return RENDERERS[name](t_local, length, t_global, W_fn)
