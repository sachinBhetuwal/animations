"""The beaker-scale world: kitchen, glass, water, kitchen scale, hand, balance, balls, arrows.

Units: 1 = 3 cm, z up, table top at z = 0, the camera normally looks toward +y.
Builders return lists of mobjects; add them opaque first, see-through last.
"""

from __future__ import annotations

import os
import sys
from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MEDIA = HERE / "assets" / "media"
CACHE = HERE / "build" / "cache"
for p in (str(ROOT), str(HERE)):
    if p not in sys.path:
        sys.path.insert(0, p)

import envmap  # noqa: E402
import hand as H  # noqa: E402
from kit import three  # noqa: E402
from look import LOOK  # noqa: E402

X = LOOK.extra
CM = 1.0 / X["unit_cm"]
CYAN, AMBER, RED = LOOK.primary, LOOK.accent, LOOK.highlight


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


def frozen(a):
    out = np.ascontiguousarray(np.clip(a, 0, 255).astype(np.uint8))
    if out.shape[-1] == 3:
        out = np.dstack([out, np.full(out.shape[:2], 255, np.uint8)])
    out.flags.writeable = False
    return out


# ── mesh primitives ────────────────────────────────────────────────────────────
def mesh(V, F, color=None, *, colors=None, uvs=None, texture=None, mat="satin", opacity=1.0, lit=True, **over):
    V, F = np.asarray(V, float), np.asarray(F, np.int64)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = F[np.linalg.norm(fn, axis=1) > 1e-10]  # zero-area faces shade as NaN specks
    kw = {}
    if texture is not None:
        kw.update(uvs=np.asarray(uvs, float), texture=texture)
    elif colors is not None:
        c = np.asarray(colors, float)
        if c.shape[1] == 3:
            c = np.c_[c, np.full(len(c), opacity)]
        kw["vertex_colors"] = np.clip(c, 0, 1)
    else:
        kw["vertex_colors"] = np.tile(np.r_[rgb(color), opacity], (len(V), 1))
    mob = m.MeshMobject(V, F, shade_in_3d=lit, **kw)
    if lit and mat:
        mob.paint = mob.paint.but(material=three.material(mat, **over))
    return mob


def grid(rows, cols):
    i = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)[None]).ravel()
    return np.concatenate([np.stack([i, i + 1, i + cols], 1), np.stack([i + 1, i + cols + 1, i + cols], 1)])


def lathe(profile, center=(0, 0, 0), n=128):
    """Surface of revolution about z from (r, z) points. Repeat a point for a hard edge."""
    p = np.asarray(profile, float)
    a = np.linspace(0, 2 * np.pi, n + 1)
    V = np.stack([p[:, :1] * np.cos(a), p[:, :1] * np.sin(a), np.repeat(p[:, 1:], n + 1, 1)], -1)
    return V.reshape(-1, 3) + center, grid(len(p), n + 1)


def solid(profile, color, center=(0, 0, 0), n=128, **kw):
    """A lathed solid whose profile corners stay crisp (each segment is its own strip)."""
    p = np.asarray(profile, float)
    return [mesh(*lathe(p[i:i + 2], center, n), color, **kw) for i in range(len(p) - 1)]


def sphere(center, r, color, n=(64, 96), **kw):
    a = np.linspace(-np.pi / 2, np.pi / 2, n[0])
    return mesh(*lathe(np.stack([r * np.cos(a), r * np.sin(a)], 1), center, n[1]), color, **kw)


def tube(path, radius, color, n=16, cap=False, **kw):
    P = np.asarray(path, float)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
    N = np.zeros_like(P)
    ref = np.array([0.0, 0, 1]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    nv = unit(np.cross(T[0], ref))
    for i, t in enumerate(T):
        nv = unit(nv - t * (nv @ t))
        N[i] = nv
    B = np.cross(T, N)
    a = np.linspace(0, 2 * np.pi, n + 1)
    r = np.broadcast_to(radius, (len(P),))
    V = P[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * N[:, None] + np.sin(a)[None, :, None] * B[:, None])
    mobs = [mesh(V.reshape(-1, 3), grid(len(P), n + 1), color, **kw)]
    if cap:
        for end, ring in ((P[0], V[0]), (P[-1], V[-1])):
            W = np.concatenate([[end], ring])
            F = np.array([[0, i, i + 1] for i in range(1, len(ring))])
            mobs.append(mesh(W, F, color, **kw))
    return mobs


def rod(a, b, radius, color, **kw):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return tube([a + (b - a) * t for t in np.linspace(0, 1, 8)], radius, color, cap=True, **kw)


def _loop(w, d, r, n=24):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
        a = np.radians(a0 + np.linspace(0, 90, n))
        pts.append(np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1))
    p = np.concatenate(pts)
    return np.concatenate([p, p[:1]])


def rbox(size, center, color, radius=0.35, bevel=0.12, **kw):
    """A box with rounded upright corners and a rounded top and bottom edge; center = bottom middle."""
    w, d, h = size
    ang = np.linspace(0, np.pi / 2, 8)
    rings = [(bevel * (1 - np.sin(t)), bevel * (1 - np.cos(t))) for t in ang]      # inset, z (bottom)
    rings += [(bevel * (1 - np.cos(t)), h - bevel + bevel * np.sin(t)) for t in ang]  # top
    rows = []
    for inset, z in rings:
        L = _loop(w - 2 * inset, d - 2 * inset, max(radius - inset, 0.02))
        rows.append(np.c_[L, np.full(len(L), z)])
    V = np.stack(rows)
    out = [mesh(V.reshape(-1, 3) + center, grid(*V.shape[:2]), color, **kw)]
    for row, up in ((rows[0], False), (rows[-1], True)):
        W = np.concatenate([[[0, 0, row[0, 2]]], row]) + center
        F = np.array([[0, i, i + 1] if up else [0, i + 1, i] for i in range(1, len(row))])
        out.append(mesh(W, F, color, **kw))
    return out


def quad(corners, texture, lit=False, uv=((0, 0), (1, 0), (1, 1), (0, 1)), **kw):
    """A textured rectangle: corners top-left, top-right, bottom-right, bottom-left."""
    return mesh(np.asarray(corners, float), [[0, 2, 1], [0, 3, 2]], uvs=uv, texture=texture, lit=lit, **kw)


# ── kitchen: photo backdrop, oak table, light ─────────────────────────────────────
_light = [X["light"]]


def use_light(name):
    """The lighting preset of the shot being built (LIGHT=<name> overrides every shot)."""
    _light[0] = os.environ.get("LIGHT") or name


def light():
    return X["lights"][_light[0]]


@lru_cache(None)
def _backdrop_texture(name, gain, blur, contrast, shadow, high):
    f = CACHE / f"pano_{name}_{blur}.npy"
    if not f.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        lin = envmap.read_hdr(MEDIA / "env" / f"{name}_4k.hdr")
        lin = np.stack([gaussian_filter(lin[..., c], blur, mode=("nearest", "wrap")) for c in range(3)], -1)
        np.save(f, lin.astype(np.float16))
    lin = np.load(f).astype(np.float32)
    a = envmap.tonemap(lin, gain)
    a = np.clip(0.42 + (a - 0.42) * contrast, 0, 1)
    k = np.clip(a.mean(-1, keepdims=True) * 1.25, 0, 1)  # split tone: shadows one way, highlights the other
    a = a * (np.asarray(shadow) * (1 - k) + np.asarray(high) * k)
    return frozen(a * 255)


def pano_turn():
    """Radians the panorama is turned so that its yaw `pano_yaw` sits at world +y."""
    return np.radians(90.0 - X["pano_yaw"])


def backdrop(radius=90.0, n=(64, 128), lift=0.0):
    lat = np.linspace(np.pi / 2, -np.pi / 2, n[0])
    u = np.linspace(0, 1, n[1] + 1)
    U, La = np.meshgrid(u, lat)
    lon = (0.5 - U) * 2 * np.pi + pano_turn()
    D = np.stack([np.cos(La) * np.cos(lon), np.cos(La) * np.sin(lon), np.sin(La)], -1)
    V = D.reshape(-1, 3) * radius + [0, 0, lift]
    UV = np.stack([U, 0.5 - La / np.pi], -1).reshape(-1, 2)
    L = light()
    tex = _backdrop_texture(X["pano"], L["pano_gain"], X["pano_blur"], L["contrast"], tuple(L["shadow"]), tuple(L["high"]))
    return mesh(V, grid(*n[:1], n[1] + 1), uvs=UV, texture=tex, lit=False)


@lru_cache(None)
def _tex(rel, gain=1.0):
    a = np.asarray(Image.open(MEDIA / rel).convert("RGB"), float)
    return frozen(a * np.asarray(gain))


def table(width=44.0, depth=34.0, center=(0.0, -4.0)):
    tile = X["oak_tile"]
    tex = _tex("textures/oak_veneer_01_diff_2k.jpg", tuple(light()["wood"]))
    out = []
    x0, y0 = center[0] - width / 2, center[1] - depth / 2
    for i in range(int(np.ceil(width / tile))):
        for j in range(int(np.ceil(depth / tile))):
            a, b = x0 + i * tile, y0 + j * tile
            c, d = min(a + tile, x0 + width), min(b + tile, y0 + depth)
            u, v = (c - a) / tile, (d - b) / tile
            xs, ys = np.linspace(a, c, 12), np.linspace(b, d, 12)
            Xg, Yg = np.meshgrid(xs, ys)
            V = np.stack([Xg, Yg, np.zeros_like(Xg)], -1).reshape(-1, 3)
            UV = np.stack([(Xg - a) / tile, v - (Yg - b) / tile], -1).reshape(-1, 2)
            out.append(mesh(V, grid(12, 12), uvs=UV, texture=tex, mat="satin", roughness=0.42, reflectance=0.35))
    edge = "#8A6A47"
    out += rbox((width, depth, 1.2), (center[0], center[1], -1.22), edge, radius=0.3, bevel=0.2, roughness=0.5)
    return out + pane_shadows()


@lru_cache(None)
def _vignette(strength, w=270, h=480):
    x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))
    r = np.sqrt((x / 1.15) ** 2 + (y / 1.12) ** 2)
    a = strength * np.clip((r - 0.42) / 0.75, 0, 1) ** 1.5
    return frozen(np.dstack([np.full((h, w), 6), np.full((h, w), 4), np.full((h, w), 8), a * 255]))


def window_bars(source, target=(0.0, 0.0, 1.0), at=0.55, pitch=3.6, bar=0.42, span=22.0):
    """A window frame between the key and the table, out of shot: it throws pane shadows."""
    s, t = np.asarray(source, float), np.asarray(target, float)
    d = unit(t - s)
    r = unit(np.cross(d, [0, 0, 1]))
    u = np.cross(r, d)
    c = s + (t - s) * at
    scale = at  # a bar this far along the beam grows by 1/at on the table
    out = []
    for along, across in ((r, u), (u, r)):
        for k in (-1.5, -0.5, 0.5, 1.5):
            o = c + along * (k * pitch + 0.9) * scale
            h = along * bar * scale / 2
            e = across * span * scale / 2
            out.append(mesh([o - h - e, o + h - e, o + h + e, o - h + e], [[0, 1, 2], [0, 2, 3]], "#000000", mat="matte"))
    return out


@lru_cache(None)
def _pane_texture(strength, size=1024):
    """Soft shadows of a window's bars, slanting across the table (alpha only)."""
    y, x = np.mgrid[0:size, 0:size] / size * 60 - 30
    a = np.radians(24)
    u, v = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a)
    bars = np.zeros_like(u)
    for coord, pitch, wide, off in ((u, 6.4, 0.62, 2.1), (v, 9.0, 0.62, 3.3)):
        d = np.abs((coord - off + pitch / 2) % pitch - pitch / 2)
        bars = np.maximum(bars, np.clip((wide - d) / 0.5 + 0.5, 0, 1))
    bars = gaussian_filter(bars, 5)
    return frozen(np.dstack([np.full((size, size), 28), np.full((size, size), 12), np.full((size, size), 6), bars * strength * 255]))


def pane_shadows():
    s = light().get("panes")
    if not s:
        return []
    z = 0.006
    return [quad([(-30, 14, z), (30, 14, z), (30, -22, z), (-30, -22, z)], _pane_texture(s), lit=False)]


def setup(scene, phi=74.0, theta=-90.0, zoom=1.0, fd=40.0, look=(0.0, 0.0, 2.0), screen=(0.0, 0.0), key_at=(0.0, 0.0, 1.5)):
    L = light()
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = L["exposure"], L["bloom"], X["ssao"]
    scene.set_camera_orientation(phi=phi * m.DEGREES, theta=theta * m.DEGREES, zoom=zoom, focal_distance=fd)
    env = m.EnvironmentLight(MEDIA / "env" / f"{X['pano']}_4k.hdr", color=L["fill_color"], intensity=L["fill"], shadows=False)
    env.rotate(pano_turn(), axis=m.OUT, about_point=env.points[0])
    scene.add(env)
    lamps = [env]
    for k in L["spots"]:  # spots sit inside the photo dome (a sun would be shadowed by it)
        at = np.array(k["at"], float)
        aim = np.array(k.get("aim", key_at), float)
        dist2 = float((at - aim) @ (at - aim))
        lamps.append(m.SpotLight(at, toward=aim, color=k["color"], intensity=k["power"] * dist2, radius=300.0,
                                 angle=k["angle"], softness=k["soft"], shadows=k.get("shadows", False)))
        scene.add(lamps[-1])
    if L.get("bars"):
        scene.add(*window_bars(L["spots"][0]["at"], key_at))
    if look is not None:  # (None: the caller moves the camera frame itself)
        three.pin_to_screen(scene, np.asarray(look, float), screen)
    if L.get("vignette"):
        v = m.ImageMobject(_vignette(L["vignette"]))
        v.stretch_to_fit_width(8.04).stretch_to_fit_height(14.3)
        scene.add_fixed_in_frame_mobjects(v)
    return lamps  # the room's light, then the spots in the preset's order


# ── glass and water (true size: 9 cm across, 11 cm tall) ────────────────────────
G_R, G_RI, G_H, G_BASE = 4.5 * CM, 4.28 * CM, 11.0 * CM, 0.7 * CM
WATER_H = 9.0 * CM  # water surface above the glass's own bottom (outside) with nothing in it


def glass(c, water=WATER_H, view=-90.0, tint=0.30, rim=True, slope=0.0):
    """Return (water mobjects, glass mobjects) standing at c. `view`: camera theta, for highlights.
    `slope`: the water surface's rise per unit of x in the glass's own frame (a tilted glass)."""
    c = np.asarray(c, float)
    wat, gl = [], []
    if water:
        def level(profile):
            V, F = lathe(profile, (0, 0, 0))
            V[:, 2] += np.where(V[:, 2] > water - 0.1, slope * V[:, 0], 0.0)
            return V + c, F

        wat.append(mesh(*level([(G_RI - 0.012, G_BASE), (G_RI - 0.012, water)]), "#58BDEB", mat="glass", opacity=tint, roughness=0.03))
        wat.append(mesh(*level([(0.0, water), (G_RI - 0.012, water)]), "#A9E4FA", mat="glass", opacity=tint * 0.9, roughness=0.02))
        wat.append(mesh(*level([(G_RI - 0.06, water - 0.004), (G_RI - 0.01, water + 0.03)]), "#E9FCFF", lit=False, opacity=0.75))
    gl.append(mesh(*lathe([(G_R, 0.06), (G_R, G_H)], c), "#DCEFF2", mat="glass", opacity=0.07))
    gl += [mesh(*lathe([(0.0, G_BASE), (G_RI, G_BASE)], c), "#E8F7FA", mat="glass", opacity=0.18),
           mesh(*lathe([(G_R - 0.1, 0.0), (G_R, 0.08), (G_R, 0.2)], c), "#E8F7FA", mat="glass", opacity=0.45),
           mesh(*lathe([(0.0, 0.005), (G_R - 0.1, 0.005)], c), "#CFE6EA", mat="glass", opacity=0.14)]
    if rim:
        a = np.linspace(0, 2 * np.pi, 160)
        ring = np.stack([(G_R - 0.045) * np.cos(a), (G_R - 0.045) * np.sin(a), np.full_like(a, G_H)], 1) + c
        gl += tube(ring, 0.036, "#EAF8FA", mat="glass", opacity=0.75)
    th = np.radians(view)
    for off, wdeg, op in ((-52, 5.0, 0.38), (-43, 1.6, 0.22), (58, 2.6, 0.26)):
        a = np.linspace(th + np.radians(off - wdeg / 2), th + np.radians(off + wdeg / 2), 5)
        zs = np.linspace(0.35, G_H - 0.2, 24)
        A, Z = np.meshgrid(a, zs)
        V = np.stack([(G_R + 0.006) * np.cos(A), (G_R + 0.006) * np.sin(A), Z], -1)
        fade = np.sin(np.linspace(0, np.pi, 24))[:, None] ** 0.35 * np.sin(np.linspace(0.12, np.pi - 0.12, 5))[None]
        col = np.zeros((24, 5, 4))
        col[..., :3] = 1.0
        col[..., 3] = op * fade
        gl.append(mesh(V.reshape(-1, 3) + c, grid(24, 5), colors=col.reshape(-1, 4), lit=False))
    return wat, gl


def level_with(volume_cm3):
    """The water surface after something displacing `volume_cm3` goes in."""
    return WATER_H + volume_cm3 / (np.pi * (G_RI / CM) ** 2) * CM


# ── seven-segment readouts ───────────────────────────────────────────────────────
_SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
        "7": "abc", "8": "abcdefg", "9": "abfgcd", " ": "", "-": "g"}


def _digit(d, x, y, w, h, t, ch, on, off, skew=0.08):
    boxes = {"a": (t * .6, 0, w - t * .6, t), "g": (t * .6, h / 2 - t / 2, w - t * .6, h / 2 + t / 2), "d": (t * .6, h - t, w - t * .6, h),
             "f": (0, t * .6, t, h / 2 - t * .15), "b": (w - t, t * .6, w, h / 2 - t * .15),
             "e": (0, h / 2 + t * .15, t, h - t * .6), "c": (w - t, h / 2 + t * .15, w, h - t * .6)}
    for k, (x0, y0, x1, y1) in boxes.items():
        horiz = (x1 - x0) > (y1 - y0)
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        pts = ([(x0, my), (x0 + t / 2, y0), (x1 - t / 2, y0), (x1, my), (x1 - t / 2, y1), (x0 + t / 2, y1)] if horiz else
               [(mx, y0), (x1, y0 + t / 2), (x1, y1 - t / 2), (mx, y1), (x0, y1 - t / 2), (x0, y0 + t / 2)])
        d.polygon([(x + px + skew * (h - py), y + py) for px, py in pts], fill=on if k in _SEG[ch] else off)


def font(size, bold=True):
    f = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", size)
    f.set_variation_by_name("Bold" if bold else "Regular")
    return f


@lru_cache(None)
def lcd_texture(value: str, unit_: str = "g", gain: str = ""):
    """A lit LCD: big digits, the unit, and (optionally) the gain in amber on a dark chip."""
    W, Hh = 1024, 384
    im = Image.new("RGB", (W, Hh), (178, 206, 163))
    d = ImageDraw.Draw(im)
    for y in range(Hh):
        k = 1.06 - 0.16 * y / Hh
        d.line([(0, y), (W, y)], fill=(int(178 * k), int(208 * k), int(164 * k)))
    on, off = (24, 38, 30), (160, 187, 148)
    dw, dh, t, gap = 150, 272, 40, 38
    x = 620 - (len(value) * (dw + gap)) + 70
    if gain:
        x += 175
    for ch in value:
        _digit(d, x, 56, dw, dh, t, ch, on, off)
        x += dw + gap
    d.text((x + 8, 215), unit_, font=font(120), fill=on)
    if gain:
        d.rectangle([40, 196, 130, 214], fill=on)      # a segment "+"
        d.rectangle([76, 160, 94, 250], fill=on)
        for k, ch in enumerate(gain.lstrip("+")):
            _digit(d, 150 + 100 * k, 122, 84, 166, 22, ch, on, off)
    return frozen(np.asarray(im))


@lru_cache(None)
def _label_texture(text):
    im = Image.new("RGBA", (256, 120), (201, 194, 180, 255))
    ImageDraw.Draw(im).text((128, 60), text, font=font(72), fill=(58, 52, 44, 255), anchor="mm")
    return frozen(np.asarray(im))


def _label(text, center, w, h):
    c = np.asarray(center, float)
    r, u = np.array([w / 2, 0, 0]), np.array([0, 0, h / 2])
    return quad([c - r + u, c + r + u, c + r - u, c - r - u], _label_texture(text), lit=True, mat="satin")


# ── kitchen scale ────────────────────────────────────────────────────────────────
SCALE_TOP = 1.32  # the plate's top: the glass stands here


def kitchen_scale(value="580", gain="", c=(0.0, 0.0, 0.0)):
    c = np.asarray(c, float)
    out = rbox((5.9, 7.4, 1.0), c + [0, -0.9, 0.05], "#ECE7DC", radius=1.1, bevel=0.28, roughness=0.32, reflectance=0.5)
    out += rbox((5.6, 7.1, 0.08), c + [0, -0.9, 0.0], "#2A2724", radius=1.0, bevel=0.03, mat="matte")
    seam = _loop(5.92, 7.42, 1.1)
    out += tube(np.c_[seam, np.full(len(seam), 0.2)] + c + [0, -0.9, 0], 0.014, "#8F887B", n=8, mat="matte")
    for bx, word in ((-1.75, "ON"), (1.75, "TARE")):
        at = c + [bx, -4.57, 0.6]
        out += rod(at, at - [0, 0.09, 0], 0.27, "#C9C2B4", n=64, mat="satin", roughness=0.3)
        out += rod(at, at - [0, 0.05, 0], 0.33, "#6F695F", n=64, mat="brushed")
        out.append(_label(word, at - [0, 0.097, 0], 0.42, 0.2))
    out += solid([(0.0, 1.05), (0.9, 1.05), (0.9, 1.2)], "#77777A", c, mat="brushed")
    out += solid([(0.0, 1.2), (2.2, 1.2), (2.27, 1.26), (2.2, SCALE_TOP), (0.0, SCALE_TOP)], "#C8CBCF", c, mat="brushed", roughness=0.34)
    # the display: a dark bezel wedge on the front, tilted toward the viewer
    tilt = np.radians(24)
    up = np.array([0, np.cos(tilt), np.sin(tilt)])
    right = np.array([1.0, 0, 0])
    nrm = np.cross(right, up)
    o = c + np.array([0, -3.45, 1.56])

    def panel(w, h, lift):
        p = o + nrm * lift
        return [p - right * w / 2 + up * h / 2, p + right * w / 2 + up * h / 2,
                p + right * w / 2 - up * h / 2, p - right * w / 2 - up * h / 2]

    front, back = panel(4.4, 2.0, 0.0), [q - nrm * 0.45 for q in panel(4.4, 2.0, 0.0)]
    box = np.array(front + back)
    faces = [[0, 2, 1], [0, 3, 2], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5], [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]]
    for k in range(0, len(faces), 2):
        out.append(mesh(box, faces[k:k + 2], "#1C1B1A", roughness=0.3))
    out.append(quad(panel(3.9, 1.46, 0.012), lcd_texture(value, "g", gain)))
    return out


# ── the hand ─────────────────────────────────────────────────────────────────────
def hand(tip, finger_to=(0.42, 0.18, -0.89), palm_to=(0.55, 0.45, -0.7), pose="point", sleeve=True, mirror=False, cloth=None, arm_to=None, hold=False, lace=None):
    """The posed hand with its index tip at `tip`; returns (mobjects, vertices in world units)."""
    V, F, C, fr = H.hand(pose, skin=X["skin"])
    if arm_to is None:
        R = H.orient(fr, finger_to, palm_to)
    else:  # aim the forearm (so the sleeve leaves the frame where an arm would)
        aim = np.array(arm_to, float) * ([-1, 1, 1] if mirror else [1, 1, 1])
        R = H.orient(dict(index=fr["arm"], palm=fr["palm"]), aim, palm_to)
    W = V @ R.T * CM
    arm = unit(R @ fr["arm"])
    F2 = F
    if mirror:  # a left hand: mirror across the x = const plane through the tip
        W = W * [-1, 1, 1]
        arm = arm * [-1, 1, 1]
        F2 = F[:, ::-1]
    if hold:  # `tip` is the middle of the closed hand, where the held thing runs
        at = fr["fist"]
        tip = tip - R @ at * CM * ([-1, 1, 1] if mirror else [1, 1, 1])
    W = W + tip
    out = [mesh(W, F2, colors=C, mat="satin", roughness=0.52, reflectance=0.32)]
    if lace is not None:  # report which way the thumb side of the fist points
        flip = np.array([-1.0, 1, 1]) if mirror else np.ones(3)
        lace.update(radial=unit((R @ fr["radial"]) * flip))
    if sleeve:
        s = W @ arm
        end = W[s > s.max() - 1.2 * CM]
        mid = end.mean(0)
        rad = np.percentile(np.linalg.norm(np.cross(end - mid, arm), axis=1), 92)
        start = mid - arm * 2.6 * CM
        ts = np.concatenate([[0, 0.12, 0.5, 0.62], np.linspace(1.0, 40, 40)])
        rr = rad * np.concatenate([[1.16, 1.30, 1.30, 1.18], 1.2 + 0.28 * (1 - np.exp(-np.linspace(0, 3, 40)))])
        rr[4:] *= 1 + 0.035 * np.sin(np.linspace(0, 23, 40)) * np.exp(-np.linspace(0, 2.2, 40))
        path = start + arm[None] * (ts * CM * 1.8)[:, None]
        out += tube(path, rr, cloth or X["sleeve"], n=48, mat="matte", roughness=0.92)
        out += tube(path[:2], rr[:2] * [0.88, 1.0], cloth or "#22384C", n=48, mat="matte")
    return out, W


def submerged_cm3(W, level, step=0.04):
    """The volume of the (finger) mesh below `level`, from convex slice areas (cm³)."""
    from scipy.spatial import ConvexHull

    zs = np.arange(W[:, 2].min() + step / 2, level, step)
    total = 0.0
    for z in zs:
        s = W[np.abs(W[:, 2] - z) < step * 0.8][:, :2]
        if len(s) > 3:
            total += ConvexHull(s).volume * step
    return total / CM ** 3


# ── explanatory lines ────────────────────────────────────────────────────────────
def arrow(a, b, color, width=0.065, head=0.36, opacity=1.0):
    """A thin glowing arrow from a to b (an abstract line: unlit)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    L = np.linalg.norm(b - a)
    head = min(head, 0.55 * L)
    neck = b - d * head
    kw = dict(lit=False, opacity=opacity)
    out = tube([a + (neck - a) * t for t in np.linspace(0, 1, 6)], width, color, cap=True, **kw)
    out += tube([neck + d * head * t for t in np.linspace(0, 1, 6)], width * 2.9 * np.linspace(1, 0.02, 6), color, n=24, cap=True, **kw)
    return out


def curve(points, color, width=0.04, opacity=1.0):
    return tube(points, width, color, lit=False, opacity=opacity)


def water_body(V, F, color="#7FD4EE", opacity=0.55):
    """A shape made of water (the little blob): see-through, glossy."""
    return mesh(V, F, color, mat="glass", opacity=opacity, roughness=0.04)


# ── the balance: a beam on a pivot, short travel between two stops ───────────────
PIVOT_Z = 1.75
ARM = 2.75                      # pivot to each glass
PLATE_Z = PIVOT_Z + 0.46        # a glass's bottom on the level beam
TILT = 8.0                      # degrees at the stops (the hung ball stays 2 cm under)
BALL_R = 2.0 * CM               # both balls: 4 cm across
BALL_WATER = WATER_H + (4 / 3 * np.pi * 2.0 ** 3) / (np.pi * (G_RI / CM) ** 2) * CM
PING_Z, STEEL_Z = 5.2 * CM, 4.6 * CM   # ball centres above their glass's bottom, level beam
BEAM_Y = 0.0


def tilt_point(p, deg):
    """A point carried by the beam turned `deg` about its pivot (positive: right side down)."""
    a = np.radians(deg)
    q = np.asarray(p, float) - [0, 0, PIVOT_Z]
    return np.array([q[0] * np.cos(a) + q[2] * np.sin(a), q[1], -q[0] * np.sin(a) + q[2] * np.cos(a)]) + [0, 0, PIVOT_Z]


def _turn(mobs, deg):
    if deg:
        for mob in mobs:
            mob.rotate(np.radians(deg), axis=m.UP, about_point=np.array([0, 0, PIVOT_Z]))
    return mobs


@lru_cache(None)
def _plaque(text, w=512, h=190):
    """An engraved brass plaque."""
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None]
    shade = 1.0 + 0.16 * np.sin(2.4 * xx + 1.3 * yy) - 0.18 * yy
    brush = 1 + 0.05 * gaussian_filter(np.random.default_rng(3).normal(size=(h, w)), (0.6, 14)) * 4
    a = np.array([214, 170, 92]) * (shade * brush)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 9, h - 9], 14, outline=(116, 82, 36), width=5)
    d.text((w / 2 + 2, h / 2 + 3), text, font=font(124), fill=(248, 222, 160), anchor="mm")
    d.text((w / 2, h / 2), text, font=font(124), fill=(40, 24, 8), anchor="mm")
    return frozen(np.asarray(im))


@lru_cache(None)
def _plaque_lit(text):
    a = _plaque(text).astype(float)
    a[..., :3] = a[..., :3] * [1.18, 1.18, 1.05] + [26, 20, 0]
    return frozen(a)


def plaque(text, center, w, h, lit_up=False):
    c = np.asarray(center, float)
    r, u = np.array([w / 2, 0, 0]), np.array([0, 0, h / 2])
    tex = _plaque_lit(text) if lit_up else _plaque(text)
    return [quad([c - r + u, c + r + u, c + r - u, c - r - u], tex, lit=False)]


def balance(deg=0.0, choice=None, labels=False):
    """The balance without its glasses. `labels`: the three engraved choices on the base."""
    out = rbox((5.4, 2.3, 0.62), (0, 0, 0.02), "#5A3A24", radius=0.35, bevel=0.14, roughness=0.42)
    out += solid([(0.0, 0.62), (0.62, 0.62), (0.45, 0.8), (0.24, 0.95), (0.2, PIVOT_Z - 0.22), (0.0, PIVOT_Z - 0.2)], "#C89B52", (0, BEAM_Y, 0), mat="gold", roughness=0.32)
    out += rod((0, -0.42, PIVOT_Z), (0, 0.42, PIVOT_Z), 0.17, "#B9BDC2", mat="brushed", roughness=0.28)
    for x in (-ARM + 0.45, ARM - 0.45):  # the stops
        top = PIVOT_Z - 0.17 - abs(x) * np.sin(np.radians(TILT))
        out += solid([(0.0, 0.0), (0.42, 0.0), (0.42, 0.14), (0.15, 0.18), (0.15, top - 0.16), (0.0, top - 0.16)], "#C89B52", (x, 0, 0), mat="gold", roughness=0.35)
        out += solid([(0.0, top - 0.16), (0.26, top - 0.16), (0.26, top - 0.04), (0.2, top), (0.0, top)], "#2B2826", (x, 0, 0), mat="matte")
    beam = rbox((2 * ARM + 0.7, 0.72, 0.28), (0, 0, PIVOT_Z - 0.14), "#C89B52", radius=0.3, bevel=0.07, mat="gold", roughness=0.3)
    for x in (-ARM, ARM):
        beam += solid([(0.0, PIVOT_Z + 0.12), (0.3, PIVOT_Z + 0.12), (0.2, PLATE_Z - 0.18), (0.0, PLATE_Z - 0.18)], "#B9BDC2", (x, 0, 0), mat="brushed")
        beam += solid([(0.0, PLATE_Z - 0.18), (1.72, PLATE_Z - 0.18), (1.78, PLATE_Z - 0.09), (1.72, PLATE_Z), (0.0, PLATE_Z)], "#C4C7CC", (x, 0, 0), mat="brushed", roughness=0.33)
    out += _turn(beam, deg)
    if labels:
        for x, text, key in ((-1.82, "LEFT", "left"), (0.0, "LEVEL", "level"), (1.82, "RIGHT", "right")):
            out += rbox((2.0, 0.3, 0.92), (x * 1.16, -1.62, 0.0), "#5A3A24", radius=0.1, bevel=0.05, roughness=0.45)
            out += plaque(text, (x * 1.16, -1.79, 0.47), 1.86, 0.7, lit_up=choice == key)
    return out


def beam_ghost(deg, color="#DDF3FF", opacity=0.2):
    """A see-through copy of the beam, its pans and glasses, tilted about the pivot."""
    kw = dict(lit=False, opacity=opacity)
    out = rbox((2 * ARM + 0.7, 0.5, 0.2), (0, -0.45, PIVOT_Z - 0.1), color, radius=0.2, bevel=0.05, **kw)
    a = np.linspace(0, 2 * np.pi, 120)
    for x in (-ARM, ARM):
        out += solid([(1.72, PLATE_Z - 0.18), (1.78, PLATE_Z - 0.09), (1.72, PLATE_Z), (0.0, PLATE_Z)], color, (x, 0, 0), **kw)
        ring = np.stack([x + G_R * np.cos(a), G_R * np.sin(a), np.full_like(a, PLATE_Z + G_H)], 1)
        out += curve(ring, color, 0.02, opacity * 1.8)
        for s in (-1, 1):
            out += curve([(x + s * G_R, 0, PLATE_Z + k * G_H) for k in np.linspace(0, 1, 8)], color, 0.02, opacity * 1.8)
    return _turn(out, deg)


# ── balls, thread, wire, stand ───────────────────────────────────────────────────
def ping_pong(c):
    out = [sphere(c, BALL_R, "#FFFDF6", mat="satin", roughness=0.3)]
    a = np.linspace(0, 2 * np.pi, 90)
    out += tube(np.stack([(BALL_R + 0.004) * np.cos(a), (BALL_R + 0.004) * np.sin(a) * 0.45, (BALL_R + 0.004) * np.sin(a) * 0.893], 1) + c,
                0.008, "#C9C4B6", mat="matte")
    return out


@lru_cache(None)
def _room():
    lin = envmap.read_hdr(MEDIA / "env" / f"{X['pano']}_4k.hdr")[::4, ::4]
    return np.stack([gaussian_filter(lin[..., i], 1.5, mode=("nearest", "wrap")) for i in range(3)], -1)


def chrome(V, centre, view=-90.0, phi=80.0):
    """Mirror colours for points on a ball seen from the camera at (view, phi)."""
    n = V - centre
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    th, ph = np.radians(view), np.radians(phi)
    e = np.array([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)])
    r = 2 * (n @ e)[:, None] * n - e
    room = _room()
    h, wd = room.shape[:2]
    lon = np.arctan2(r[:, 1], r[:, 0]) - pano_turn()
    u = ((0.5 - lon / (2 * np.pi)) % 1) * wd
    v = (0.5 - np.arcsin(np.clip(r[:, 2], -1, 1)) / np.pi) * h
    col = envmap.tonemap(room[np.clip(v.astype(int), 0, h - 1), u.astype(int) % wd], 1.25)
    col = np.clip((col - 0.45) * 1.55 + 0.48, 0.03, 1) * np.array([0.93, 0.96, 1.0])
    floor = np.clip(-r[:, 2] * 1.6, 0, 1)[:, None]            # the table below, warm
    col = col * (1 - floor) + np.array([0.36, 0.22, 0.13]) * floor
    for spot in light()["spots"][:3]:                          # sharp glints of the lamps
        L = unit(np.array(spot["at"], float) - centre)
        tint = rgb(spot["color"]) * 0.4 + 0.6
        col += np.clip(r @ L, 0, 1)[:, None] ** 140 * tint * 1.2 + np.clip(r @ L, 0, 1)[:, None] ** 14 * tint * 0.16
    return np.clip(col, 0, 1)


def steel_ball(c, view=-90.0):
    a = np.linspace(-np.pi / 2, np.pi / 2, 96)
    V, F = lathe(np.stack([BALL_R * np.cos(a), BALL_R * np.sin(a)], 1), c, 144)
    return [mesh(V, F, colors=chrome(V, np.asarray(c, float), view), lit=False)]


def thread(a, b, color=RED, radius=0.01):
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 90)
    turn = 2 * np.pi * np.linalg.norm(b - a) / 0.22 * t
    out = []
    for phase in (0, np.pi):
        p = a + (b - a) * t[:, None] + 0.0075 * np.stack([np.cos(turn + phase), np.sin(turn + phase), 0 * t], 1)
        out += tube(p, radius, color, n=8, lit=False)
    for end, up in ((a, 0.11), (b, -0.015)):
        k = np.linspace(0, 4 * np.pi, 60)
        knot = end + [0, 0, up] + np.stack([0.04 * np.cos(k), 0.04 * np.sin(k), 0.012 * np.sin(2.5 * k)], 1)
        out += tube(knot, 0.013, color, n=8, lit=False)
    return out


STAND_BASE = np.array([4.75, 2.3, 0.0])


def stand(ball, top=9.4):
    """A lab stand on the table beside the balance, holding `ball` from a thin wire."""
    b = np.asarray(ball, float)
    s = STAND_BASE
    out = rbox((2.5, 2.1, 0.34), s + [0, 0, 0.02], "#2E3236", radius=0.5, bevel=0.1, mat="brushed", roughness=0.5)
    out += rod(s + [0, 0, 0.3], s + [0, 0, top + 0.35], 0.14, "#B9BDC2", mat="brushed", roughness=0.25)
    elbow = np.array([s[0], s[1], top])
    tip = np.array([b[0], b[1], top])
    out += rbox((0.6, 0.6, 0.6), elbow - [0, 0, 0.3], "#2E3236", radius=0.14, bevel=0.08, mat="brushed", roughness=0.4)
    out += rod(elbow, tip + (tip - elbow) * 0.07, 0.1, "#B9BDC2", mat="brushed", roughness=0.25)
    out += [sphere(tip, 0.17, "#2E3236", mat="brushed")]
    out += rod(tip, b + [0, 0, BALL_R], 0.02, "#E6E9EC", mat="brushed", roughness=0.3)
    return out


def pair(deg=0.0, balls=True, view=-90.0, left=True, right=True):
    """The two glasses on the beam turned `deg`: returns (opaque, water, glass) lists and ball centres.
    The ping-pong ball stands straight up its thread; the steel ball stays where the stand holds it."""
    opaque, wat, gl = [], [], []
    centres = {}
    slope = np.tan(np.radians(-deg))
    for side, x in (("left", -ARM), ("right", ARM)):
        if not {"left": left, "right": right}[side]:
            continue
        w, g = glass((x, 0, PLATE_Z), water=BALL_WATER if balls else WATER_H, view=view, slope=-slope, tint=0.2)
        wat += _turn(w, deg)
        gl += _turn(g, deg)
    if balls:
        anchor = tilt_point((-ARM, 0, PLATE_Z + G_BASE), deg)
        pc = anchor + [0, 0, PING_Z - G_BASE]
        centres["ping"], centres["anchor"] = pc, anchor
        centres["steel"] = np.array([ARM, 0, PLATE_Z + STEEL_Z])
        if left:
            opaque += ping_pong(pc) + thread(anchor, pc - [0, 0, BALL_R])
            opaque += solid([(0.0, 0.0), (0.2, 0.0), (0.14, 0.1), (0.0, 0.13)], "#B9BDC2", anchor, mat="brushed")
        if right:
            opaque += steel_ball(centres["steel"], view)
    return opaque, wat, gl, centres


def scissors(tip, opening=24.0, angle=12.0, length=1.9, size=1.0, flat=False):
    """Open scissors crossing at `tip`, pointing along +x turned by `angle` (deg), in the x-z plane.
    Each blade's cutting edge faces the gap, so a thread placed in the V stays visible between them."""
    out = []
    pivot = np.asarray(tip, float)
    for sgn in (1, -1):
        a = np.radians(angle + sgn * opening / 2)
        d = np.array([np.cos(a), 0, np.sin(a)])
        n = np.array([-np.sin(a), 0, np.cos(a)]) * -sgn
        L = length
        t = np.linspace(0, 1, 24)
        edge = pivot + d * (L * t)[:, None]
        spine = edge - n * (0.42 * (1 - t) ** 0.7 + 0.015)[:, None]  # the back of the blade, away from the gap
        y = np.array([0, -0.03 * sgn, 0])
        V = np.concatenate([edge + y, spine + y])
        F = np.concatenate([[[i, i + 1, i + 24], [i + 1, i + 25, i + 24]] for i in range(23)])
        out.append(mesh(V, F, "#E9EDF3", mat="satin", roughness=0.25, reflectance=0.9))
        out += tube(edge[:-1] + y, 0.028 * (1 - 0.7 * t[:-1]), "#FFFFFF", n=8, mat="satin", roughness=0.2)  # the bright cutting edge
        shank_end = pivot - d * length * 0.75 + n * 0.1
        out += tube([pivot + n * 0.14 + (shank_end - pivot - n * 0.14) * k for k in np.linspace(0, 1, 8)], 0.085, "#C3C7CD", cap=True, mat="gold", roughness=0.28)
        centre = shank_end - d * 0.52 + n * 0.16
        s = np.linspace(0, 2 * np.pi, 60)
        ring = centre + d * (0.55 * np.cos(s))[:, None] + n * (0.38 * np.sin(s))[:, None]
        out += tube(ring, 0.12, "#2B6CB0", mat="satin", roughness=0.35)
    out += rod(pivot + [0, -0.1, 0], pivot + [0, 0.1, 0], 0.08, "#8A9097", mat="brushed")
    if size != 1.0:
        for mob in out:
            mob.scale(size, about_point=pivot)
    if flat:  # held level (how a hanging thread is cut): `angle` becomes the heading, +x toward -y
        for mob in out:
            mob.rotate(np.pi / 2 + 0.4, axis=m.RIGHT, about_point=pivot)  # tipped a little toward the viewer
    return out


# ── the water blob (the finger's shape, made of water) ───────────────────────────
def blob_rings(W_, level, n=48, slices=22):
    """Cross-section rings of the finger mesh below `level` (bottom to top)."""
    from scipy.spatial import ConvexHull

    z0 = W_[:, 2].min()
    rings = []
    for z in np.linspace(z0 + 0.04, level - 0.02, slices):
        s = W_[np.abs(W_[:, 2] - z) < 0.055][:, :2]
        if len(s) < 4:
            continue
        hull = s[ConvexHull(s).vertices]
        c = (hull.max(0) + hull.min(0)) / 2
        ang = np.arctan2(*(hull - c).T[::-1])
        order = np.argsort(ang)
        a = np.linspace(-np.pi, np.pi, n + 1)
        r = np.interp(a, ang[order], np.linalg.norm(hull - c, axis=1)[order], period=2 * np.pi)
        rings.append(np.c_[c + r[:, None] * np.stack([np.cos(a), np.sin(a)], 1), np.full(n + 1, z)])
    R = np.stack(rings)
    for _ in range(3):  # smooth along the finger
        R[1:-1] = 0.5 * R[1:-1] + 0.25 * (R[:-2] + R[2:])
    return R


def water_blob(R, color="#1FA8E8", opacity=0.62, outline="#E4FBFF"):
    tip = R[0].mean(0) - [0, 0, 0.07]
    R2 = np.concatenate([np.broadcast_to(tip, (1,) + R[0].shape), R])
    out = [water_body(R2.reshape(-1, 3), grid(*R2.shape[:2]), color, opacity)]
    top = np.concatenate([[R[-1].mean(0)], R[-1]])
    out.append(water_body(top, [[0, i, i + 1] for i in range(1, len(R[-1]))], "#8FDcFF", opacity * 0.8))
    for side in (0, len(R[0]) // 2):  # a thin outline down both sides and round the top
        path = np.concatenate([[tip], R[:, side]])
        out += curve(path, outline, 0.016)
    out += curve(R[-1], outline, 0.018)
    return out


# ── a swimmer in a little glass pool ─────────────────────────────────────────────
@lru_cache(None)
def _tiles(base=(38, 130, 178), grout=(206, 234, 240), n=8, size=512, seed=5):
    r = np.random.default_rng(seed)
    cell = size // n
    a = np.zeros((size, size, 3))
    for i in range(n):
        for j in range(n):
            a[i * cell:(i + 1) * cell, j * cell:(j + 1) * cell] = np.array(base) * r.uniform(0.86, 1.14)
    g = max(size // 180, 2)
    for k in range(n + 1):
        a[max(k * cell - g, 0):k * cell + g, :] = grout
        a[:, max(k * cell - g, 0):k * cell + g] = grout
    return frozen(a)


def swimmer_pool(center, turn=-14.0):
    """A clear tank of water on tiles with a person floating chest deep: (opaque, see-through)."""
    c = np.asarray(center, float)
    a = np.radians(turn)
    R = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    P = lambda x, y, z: R @ [x, y, z] + c
    wd, dp, ht, wl = 4.4, 3.0, 4.2, 3.45
    solid_, clear = [], []
    solid_ += rbox((wd + 0.5, dp + 0.5, 0.3), c + [0, 0, 0.01], "#E7EEF0", radius=0.25, bevel=0.08, roughness=0.3)
    z0 = 0.33
    solid_.append(quad([P(-wd / 2, dp / 2, z0), P(wd / 2, dp / 2, z0), P(wd / 2, -dp / 2, z0), P(-wd / 2, -dp / 2, z0)], _tiles(), lit=True, mat="satin"))
    solid_.append(quad([P(-wd / 2, dp / 2, wl + 0.1), P(wd / 2, dp / 2, wl + 0.1), P(wd / 2, dp / 2, z0), P(-wd / 2, dp / 2, z0)], _tiles(), lit=True, mat="satin"))
    V, F, C = H.body()
    s = 0.24
    W_ = np.stack([V[:, 0] * s, -V[:, 2] * s, (V[:, 1] + 8.17) * s + z0 + 0.38], 1)
    solid_.append(mesh(W_ @ R.T + c * [1, 1, 1], F, colors=C, mat="satin", roughness=0.55))
    corners = [(-wd / 2, -dp / 2), (wd / 2, -dp / 2), (wd / 2, dp / 2), (-wd / 2, dp / 2)]
    for i in (3, 0, 1):  # the two sides and the front
        (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % 4]
        clear.append(quad_c([P(x0, y0, wl), P(x1, y1, wl), P(x1, y1, z0), P(x0, y0, z0)], "#35BCEB", 0.24))
    clear.append(quad_c([P(*corners[3], wl), P(*corners[2], wl), P(*corners[1], wl), P(*corners[0], wl)], "#A8E8FF", 0.22))
    ring = [P(x, y, wl) for x, y in corners + corners[:1]]
    for p, q in zip(ring[:-1], ring[1:]):
        clear += tube([p + (q - p) * k for k in np.linspace(0, 1, 6)], 0.025, "#EAFBFF", lit=False, opacity=0.9)
    for x, y in corners:
        clear += rod(P(x, y, z0), P(x, y, ht), 0.04, "#EAF6F8", mat="glass", opacity=0.55)
    top = [P(x, y, ht) for x, y in corners + corners[:1]]
    for p, q in zip(top[:-1], top[1:]):
        clear += rod(p, q, 0.04, "#EAF6F8", mat="glass", opacity=0.55)
    return solid_, clear


def quad_c(corners, color, opacity):
    return mesh(np.asarray(corners, float), [[0, 2, 1], [0, 3, 2]], color, mat="glass", opacity=opacity, roughness=0.04)


# ── the bathroom scale, sneakers and a pair of tugging hands ─────────────────────
@lru_cache(None)
def _denim(w=768, h=1024):
    r = np.random.default_rng(11)
    y, x = np.mgrid[0:h, 0:w].astype(float)
    twill = 0.07 * np.sin((x * 1.9 + y * 1.3)) + gaussian_filter(r.normal(size=(h, w)), 0.7) * 0.11 \
        + gaussian_filter(r.normal(size=(h, w)), (22, 3)) * 0.55
    fade = 0.16 * np.exp(-((x / w - 0.75) / 0.09) ** 2)
    a = np.array([52, 86, 128])[None, None] * (1 + twill + fade)[..., None]
    for seam in (0.5, 0.0, 0.995):  # stitched seams
        for off in (-7, 7):
            col = int(np.clip(seam * w + off, 0, w - 3))
            dash = ((y // 11) % 3 != 0)
            a[:, col:col + 3][dash[:, col:col + 3]] = (208, 150, 70)
    return frozen(a)


def bathroom_room():
    """Tiled floor, white tiled wall and a skirting board."""
    floor = _tiles((150, 142, 132), (206, 200, 190), n=4, seed=9)
    wall = _tiles((222, 226, 222), (150, 156, 154), n=8, seed=3)
    out = []
    for i in range(-4, 4):
        for j in range(-4, 2):
            x0, y0 = i * 14.0, j * 14.0 - 3.0
            out.append(quad([(x0, y0 + 14, -0.02), (x0 + 14, y0 + 14, -0.02), (x0 + 14, y0, -0.02), (x0, y0, -0.02)], floor, lit=True, mat="satin", roughness=0.35))
    yw = 25.0
    for i in range(-3, 3):
        for j in range(3):
            x0, z0 = i * 14.0, j * 14.0 + 1.6
            out.append(quad([(x0, yw, z0 + 14), (x0 + 14, yw, z0 + 14), (x0 + 14, yw, z0), (x0, yw, z0)], wall, lit=True, mat="satin", roughness=0.4))
    out += rbox((90, 0.5, 1.7), (0, yw - 0.2, 0), "#F1EDE4", radius=0.1, bevel=0.1)
    return out


def _sneaker(x, y, z, color="#3E7C8C"):
    """A canvas sneaker, toe toward -y, standing at height z, with the ankle inside its collar.
    Returns (mobjects, the two top eyelets where the loose laces leave)."""
    n, m_ = 90, 72
    t = np.linspace(0, 1, n)
    yy = y + 4.4 - 8.8 * t                       # heel (+y) to toe (-y)
    half = 1.5 * np.sqrt(np.clip(np.sin(np.pi * (0.05 + 0.9 * t)), 0, 1)) * (1 + 0.13 * np.exp(-((t - 0.72) / 0.18) ** 2))
    half[[0, -1]] = 0.14
    height = np.interp(t, [0, 0.04, 0.14, 0.26, 0.38, 0.5, 0.62, 0.82, 0.96, 1.0], [0.5, 2.0, 2.4, 2.45, 2.35, 1.95, 1.55, 1.1, 0.75, 0.2])
    a = np.linspace(0, np.pi, m_)
    U = np.stack([x + half[:, None] * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.7,
                  np.repeat(yy[:, None], m_, 1),
                  z + 0.7 + height[:, None] * np.abs(np.sin(a)) ** 0.75], -1).reshape(-1, 3)
    F = grid(n, m_)
    ankle = np.array([x, y + 2.15, z + 2.55])
    mid = U[F].mean(1)
    hole = (np.hypot(mid[:, 0] - ankle[0], (mid[:, 1] - ankle[1]) / 1.1) < 1.08) & (mid[:, 2] > z + 2.0)
    r = np.random.default_rng(int(abs(x) * 10) + 3)
    weave = 1 + 0.07 * np.sin(U[:, 1] * 46) * np.sin(np.arctan2(U[:, 2] - z, U[:, 0] - x) * 60) + r.normal(0, 0.025, len(U))
    side = np.abs(U[:, 0] - x)
    stripe = np.exp(-((U[:, 2] - z - 1.35 - 0.16 * (U[:, 1] - y)) / 0.13) ** 2) * (side > 0.75)
    col = rgb(color) * weave[:, None] * (1 - stripe[:, None]) + rgb("#F1ECE0") * stripe[:, None]
    toe = (np.repeat(t[:, None], m_, 1).reshape(-1) > 0.86)[:, None]
    col = np.where(toe, rgb("#EFEAE0"), col)
    out = [mesh(U, F[~hole], colors=col, mat="matte", roughness=0.9)]
    ring = np.linspace(0, 2 * np.pi, 90)
    collar = ankle + np.stack([1.08 * np.cos(ring), 1.19 * np.sin(ring), 0.16 * np.sin(ring) - 0.02], 1)
    out += tube(collar, 0.17, "#2C5A66", n=24, mat="matte")
    disc = np.concatenate([[ankle - [0, 0, 0.75]], collar - [0, 0, 0.35]])
    out.append(mesh(disc, [[0, i, i + 1] for i in range(1, len(ring))], "#14282E", mat="matte"))
    sole = []
    for inset, zz in ((0.14, 0.0), (-0.12, 0.16), (-0.14, 0.62), (0.02, 0.76)):
        hw = np.clip(half - inset, 0.05, None)
        L = np.concatenate([np.stack([x + hw, yy], 1), np.stack([x - hw[::-1], yy[::-1]], 1)])
        L = np.concatenate([L, L[:1]])
        sole.append(np.c_[L, np.full(len(L), z + zz)])
    S_ = np.stack(sole)
    out.append(mesh(S_.reshape(-1, 3), grid(*S_.shape[:2]), "#F4F0E8", mat="satin", roughness=0.5))
    for zz, shade in ((0.22, "#B9B2A4"), (0.46, "#C9473A")):  # grooves in the rubber
        out += tube(S_[1] * [1, 1, 0] + [0, 0, z + zz] + np.sign(S_[1][:, :1] - x) * [0.015, 0, 0], 0.035, shade, n=8, mat="matte")

    def top(tt, side_=0.0, lift=0.0):
        k = np.argmin(np.abs(t - tt))
        c_ = np.clip(side_, -0.9, 0.9)
        th = np.arccos(c_)
        return np.array([x + half[k] * np.sign(c_) * abs(c_) ** 0.7, yy[k], z + 0.7 + height[k] * np.sin(th) ** 0.75 + lift])

    tt = np.linspace(0.40, 0.66, 26)
    sd = np.linspace(-0.34, 0.34, 15)
    tongue = np.array([[top(a_, b_, 0.05) for b_ in sd] for a_ in tt])
    out.append(mesh(tongue.reshape(-1, 3), grid(len(tt), len(sd)), "#5E9AA6", mat="matte", roughness=0.9))
    rows = np.linspace(0.43, 0.66, 5)
    circle = np.linspace(0, 2 * np.pi, 30)
    for tr in rows:
        for s_ in (-1, 1):
            e = top(tr, 0.46 * s_, 0.09)
            out += tube(e + 0.1 * np.stack([np.cos(circle), np.sin(circle), 0 * circle], 1), 0.04, "#D5D8DC", n=10, mat="brushed")
    for i in range(len(rows) - 1):
        for s_ in (1, -1):
            p, q = top(rows[i], 0.46 * s_, 0.12), top(rows[i + 1], -0.46 * s_, 0.12)
            m1 = top((rows[i] + rows[i + 1]) / 2, 0.0, 0.2 + 0.03 * s_)
            k_ = np.linspace(0, 1, 16)[:, None]
            out += tube((1 - k_) ** 2 * p + 2 * (1 - k_) * k_ * (2 * m1 - (p + q) / 2) + k_ ** 2 * q, 0.075, RED, n=12, mat="matte", cap=True)
    tops = [top(rows[0], 0.46 * s_, 0.14) for s_ in (-1, 1)]
    path = np.array([[x * (1 - 0.1 * (k / 24) ** 1.5), y + 2.1 - 0.05 * k ** 1.25, z + 2.15 + 1.1 * k] for k in np.linspace(0, 24, 120)])
    k = np.linspace(0, 24, 120)
    rad = np.interp(k, [0, 1.2, 3.0, 8, 24], [0.86, 1.0, 1.28, 1.8, 2.15])
    a = np.linspace(0, 2 * np.pi, 73)
    folds = 0.024 * np.sin(5.1 * k[:, None] + 2 * np.sin(a)[None] + x) * np.exp(-((k - 2.6) / 2.2) ** 2)[:, None] \
        + 0.02 * np.sin(2.3 * k[:, None] - 3 * np.cos(a)[None]) * np.exp(-((k - 10) / 3.5) ** 2)[:, None]
    rr = rad[:, None] * (1 + folds)
    V = path[:, None] + np.stack([rr * np.cos(a), rr * np.sin(a), 0 * rr], -1)
    UV = np.stack(np.broadcast_arrays(a[None] / (2 * np.pi), 1 - k[:, None] / 24), -1)
    out.append(mesh(V.reshape(-1, 3), grid(120, 73), uvs=UV.reshape(-1, 2), texture=_denim(), mat="matte", roughness=0.95))
    return out, tops


def spline(points, per=14):
    """A smooth path through `points` (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    t = np.linspace(0, 1, per, endpoint=False)[:, None]
    out = [0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t ** 2
                  + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3) for i in range(1, len(p) - 2)]
    return np.concatenate(out + [p[-2:-1]])


def bathroom_scale(value="154", tug=1.0):
    """Someone on a bathroom scale pulling up on their own laces."""
    out = rbox((11.4, 12.6, 1.05), (0, -0.6, 0.12), "#E9EDF0", radius=1.7, bevel=0.3, roughness=0.18, reflectance=0.6)
    for sx in (-4.4, 4.4):
        for sy in (-5.4, 4.2):
            out += solid([(0.0, 0.0), (0.7, 0.0), (0.7, 0.14), (0.0, 0.14)], "#2A2927", (sx, sy - 0.0, 0.0), mat="matte")
    top = 1.17
    out += rbox((6.6, 3.0, 0.1), (0, -5.3, top - 0.02), "#2B2D30", radius=0.4, bevel=0.03, roughness=0.3)
    z = top + 0.1
    out.append(quad([(-3.0, -4.1, z), (3.0, -4.1, z), (3.0, -6.5, z), (-3.0, -6.5, z)], lcd_texture(value, "lb")))
    for sx, mirror in ((-2.35, False), (2.35, True)):  # facing us: their right hand is on our left, thumbs inward
        shoe, eyes = _sneaker(sx, 0.5, top)
        out += shoe
        grip = np.array([sx * 1.08, -1.7, top + 6.5 + 0.5 * (tug - 1)])
        held = {}
        hm, _ = hand(grip, arm_to=(0.1 * np.sign(sx), -0.04, 0.99), palm_to=(0.3, 0.95, 0.05), pose="fist", mirror=mirror,
                     cloth="#B5813A", hold=True, lace=held)
        thumb = held["radial"]
        for off, a in zip((-0.2, 0.2), eyes):  # both ends taut into the bottom of the fist
            b = grip + [off, -0.12, -0.25]
            out += tube([a + (b - a) * k for k in np.linspace(0, 1, 30)], 0.085, RED, n=12, mat="matte", cap=True)
            out += tube([a - [0, 0, 0.02], a + unit(b - a) * 0.16], 0.13, RED, n=12, mat="matte", cap=True)
            # the loose end bursts out of the thumb side and hangs
            o = np.array([0, off * 0.6 - 0.45, 0])
            end = grip + thumb * (1.75 + off) + o + [0, 0, -1.25 - off]
            path = spline([grip + thumb * 0.5 + o * 0.5, grip + thumb * 1.15 + o + [0, 0, 0.05], grip + thumb * (1.6 + off) + o + [0, 0, -0.45], end])
            out += tube(path, 0.075, RED, n=12, mat="matte", cap=True)
            out += rod(end, end + unit(path[-1] - path[-3]) * 0.28, 0.062, "#D5D8DC", mat="brushed")
        side = np.array([np.sign(sx) * 2.1, 1.9, 0])  # which way they are heaving (set back, so no shadow on the fist)
        out += arrow(grip + side + [0, 0, -0.7], grip + side + [0, 0, 1.5], "#FFFFFF", width=0.075, head=0.5, opacity=0.9)
        out += hm
    return out


def water_ball(c, r=BALL_R):
    """A loose ball of water: a wobbling, see-through drop with glints (no outline)."""
    la = np.linspace(-np.pi / 2, np.pi / 2, 72)
    lo = np.linspace(0, 2 * np.pi, 97)
    La, Lo = np.meshgrid(la, lo, indexing="ij")
    k = r * (1 + 0.055 * np.sin(3 * Lo + 2 * La) * np.cos(La) + 0.04 * np.sin(5 * La - Lo) * np.cos(La))
    V = np.stack([k * np.cos(La) * np.cos(Lo), k * np.cos(La) * np.sin(Lo), k * np.sin(La)], -1).reshape(-1, 3)
    n = V / np.linalg.norm(V, axis=1, keepdims=True)
    face = np.clip(-n[:, 1] * 0.98 + n[:, 2] * 0.2, 0, 1)            # thin in the middle, bright at the rim
    glint = np.clip(n @ unit((-0.55, -0.7, 0.55)), 0, 1) ** 40 + 0.6 * np.clip(n @ unit((0.35, -0.7, -0.62)), 0, 1) ** 14
    col = rgb("#4FC4EE") * (1 - face[:, None] * 0.35) + rgb("#EFFCFF") * ((1 - face) ** 2)[:, None]
    col = np.clip(col + glint[:, None], 0, 1)
    alpha = np.clip(0.22 + 0.62 * (1 - face) ** 1.6 + glint, 0, 0.95)
    out = [mesh(V + c, grid(72, 97), colors=np.c_[col, alpha], lit=False)]
    for dx, dz, rr in ((0.95, -0.55, 0.11), (0.72, -0.98, 0.065)):      # two drops falling away
        out.append(sphere(np.asarray(c) + [dx * r, -0.1, dz * r], rr, "#A8E6FA", mat="glass", opacity=0.8, roughness=0.04))
    return out
