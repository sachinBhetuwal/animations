"""S06: the spring workshop, in the toy city's cartoon style. World units, z up, the camera to the south (-y).

The Cohen-Horowitz rig (F10), drawn to scale:
  hook (z = HOOK) -> spring 1 -> short blue string -> spring 2 -> brass weight
  red safety string: hook -> top of spring 2 (slack before the cut)
  green safety string: bottom of spring 1 -> top of the weight (slack before the cut)
Spring length = REST + STRETCH x share of the weight it carries. Before: both carry it all (series).
After the cut: two paths side by side, each spring carries half; the safety strings go taut.
  before  weight top = HOOK - 2 * (REST + STRETCH) - SHORT
  after   weight top = HOOK - (REST + STRETCH / 2) - SAFE     (higher: it rises)
"""

from __future__ import annotations

import manimgx as m
import numpy as np

import shapes as G

HOOK, REST, STRETCH, SHORT, SAFE = 5.0, 0.3, 1.6, 0.3, 2.4
W_H, W_R = 0.62, 0.36  # the weight: height, radius
SPRING_R, COILS = 0.17, 9

BENCH_Z = 0.0


SEP = 0.12  # half the spacing of the two attachment points on the hook bar and on the weight's hanger


def state(k: float):
    """Key points for 0 (before) .. 1 (after the cut, settled), as (x, z). Everything that carries
    load hangs vertically (gravity): before, the whole chain hangs on one line under the left hook
    point; after, the two paths hang side by side at x = -SEP and x = +SEP, the weight centred."""
    s_len = REST + STRETCH * (1 - 0.5 * k)
    w_top_before = HOOK - 2 * (REST + STRETCH) - SHORT
    w_top_after = HOOK - (REST + STRETCH / 2) - SAFE
    w_top = w_top_before + (w_top_after - w_top_before) * k
    x1 = -SEP  # path 1: spring 1 (and, after, the green string) always under the left point
    x2 = -SEP + 2 * SEP * k  # spring 2: under the left point before, the right point after
    s1_top, s1_bot = (x1, HOOK), (x1, HOOK - s_len)
    if k <= 0:
        s2_top = (x2, s1_bot[1] - SHORT)
    else:
        s2_top = (x2, w_top + s_len)
    s2_bot = (x2, w_top)
    w_x = x2 - SEP  # the weight's right eye sits under spring 2
    return {"s1_top": s1_top, "s1_bot": s1_bot, "s2_top": s2_top, "s2_bot": s2_bot, "w_top": w_top, "w_x": w_x}


EYE_R, LEAD = 0.032, 0.05  # a spring's end eyes and the straight wire from eye to coil


def spring(top, bot, y=0.0, color="#AEB7C1"):
    """A coil spring between two attachment points: each end is a small round eye whose outer edge
    sits exactly on the point, so a string or hook tied there meets the eye, never the coils."""
    (x0, z0), (x1, z1) = top, bot
    c0, c1 = z0 - 2 * EYE_R - LEAD, z1 + 2 * EYE_R + LEAD  # where the coils start and end
    t = np.linspace(0, 1, COILS * 40)
    ang = t * COILS * 2 * np.pi
    pts = np.c_[x0 + (x1 - x0) * t + SPRING_R * np.cos(ang), y + SPRING_R * np.sin(ang), c0 + (c1 - c0) * t]
    ends = [np.array([x0, y, z0 - 2 * EYE_R]), np.array([x0, y, c0 + 0.02]), np.array([x0 + SPRING_R * 0.7, y, c0])]
    tail = [np.array([x1 + SPRING_R * 0.7, y, c1]), np.array([x1, y, c1 - 0.02]), np.array([x1, y, z1 + 2 * EYE_R])]
    parts = [G.tube(np.vstack([ends, pts, tail]), 0.016, 14)]
    for ex, ez in ((x0, z0 - EYE_R), (x1, z1 + EYE_R)):
        q = np.linspace(0, 2 * np.pi, 25)
        parts.append(G.tube(np.c_[ex + EYE_R * np.sin(q), np.full(25, y), ez + EYE_R * np.cos(q)], 0.011, 10))
    return G.solid(parts, color, roughness=0.08, metallic=1.0, reflectance=0.9)


def env_hdr(path) -> str:
    """A workshop to reflect: warm walls, dark floor, a bright window and the lamp. Polished steel
    only looks like metal when it has something contrasty to mirror."""
    from pathlib import Path
    path = Path(path)
    w, h = 512, 256
    el = np.linspace(90, -90, h)[:, None] * np.ones((1, w))
    az = np.linspace(-180, 180, w)[None, :] * np.ones((h, 1))
    img = np.zeros((h, w, 3))
    img[:] = (0.75, 0.66, 0.52)  # plaster walls
    img[el > 35] = (0.55, 0.52, 0.48)  # ceiling
    img[el < -8] = (0.16, 0.10, 0.06)  # plank floor and bench
    img[(el < 4) & (el > -8)] = (0.42, 0.27, 0.15)  # wainscot
    win = (np.abs(az - 40) < 22) & (el > 8) & (el < 40)
    img[win] = (7.0, 7.6, 8.5)  # the window
    lamp = (np.abs(az + 60) < 10) & (el > 55) & (el < 72)
    img[lamp] = (16.0, 14.0, 10.0)  # the lamp
    img[(np.abs(az + 150) < 18) & (el > 5) & (el < 30)] = (3.0, 2.8, 2.4)  # a lit far wall
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


def string(a, b, length, color, y=0.0, side=1.0, thick=0.016):
    """A string of `length` between two points: straight if taut, else sagging to one side."""
    a, b = np.array([a[0], y, a[1]]), np.array([b[0], y, b[1]])
    d = np.linalg.norm(b - a)
    t = np.linspace(0, 1, 40)
    p = a[None] + (b - a)[None] * t[:, None]
    if length > d + 1e-3:
        bow = np.sqrt(max(length**2 - d**2, 0)) * 0.42
        p[:, 0] += side * bow * np.sin(np.pi * t)
    return cord(p, thick, color)


def cord(p, thick, color):
    """Two matte strands twisted round each other along the path: it reads as string, not a rod."""
    p = np.asarray(p, float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, seg[-1], max(12, int(seg[-1] / 0.007)))
    p = np.stack([np.interp(q, seg, p[:, k]) for k in range(3)], 1)
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    a = np.cross(tan, ref); a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tan, a)
    r = thick * 0.42
    th = 2 * np.pi * q / (thick * 3.2)
    shade = G.mix(color, "#000000", 0.18)
    parts = []
    for k, col in ((0.0, color), (np.pi, shade)):
        ply = p + r * 0.7 * (np.cos(th + k)[:, None] * a + np.sin(th + k)[:, None] * b)
        parts.append((G.tube(ply, r, 8), col))
    return G.coloured(parts, roughness=0.95, reflectance=0.15)


def weight(top_z, x=0.0):
    """A turned brass weight with a little hanger bar carrying two eyes (at x - SEP and x + SEP)."""
    body = [(G.cyl((x, 0, top_z - W_H / 2 - 0.14), W_R, W_H, n=40), "#E0AE45"),
            (G.cyl((x, 0, top_z - W_H * 0.3 - 0.14), W_R * 1.02, 0.035, n=40), "#B9862C"),
            (G.cyl((x, 0, top_z - W_H * 0.7 - 0.14), W_R * 1.02, 0.035, n=40), "#B9862C"),
            (G.cyl((x, 0, top_z - 0.11), W_R * 0.5, 0.07, n=24), "#C99A3A"),
            (G.cyl((x, 0, top_z - W_H - 0.14), W_R * 1.03, 0.04, n=40), "#A5782A")]
    hanger = [(G.box((x, 0, top_z - 0.05), (2 * SEP + 0.06, 0.04, 0.03)), "#8E7A50"),
              (G.box((x, 0, top_z - 0.08), (0.03, 0.03, 0.06)), "#8E7A50")]
    g = m.Group(G.coloured(body, roughness=0.3, metallic=0.75, reflectance=0.8),
                G.coloured(hanger, roughness=0.4, metallic=0.8))
    for ex in (x - SEP, x + SEP):  # two eyes
        ring = [np.array([ex + 0.035 * np.cos(a), 0, top_z - 0.005 + 0.035 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 13)]
        g.add(G.solid(G.tube(np.array(ring), 0.012, 6), "#8E7A50", roughness=0.4, metallic=0.8))
    return g


def rig(k: float = 0.0, cut: bool | None = None):
    """The springs, strings and weight. k 0 = before, 1 = after (cut, settled)."""
    s = state(k)
    cut = k > 0 if cut is None else cut
    left, right = (-SEP, HOOK), (SEP, HOOK)  # the two points on the hook bar
    eye_l, eye_r = (s["w_x"] - SEP, s["w_top"]), (s["w_x"] + SEP, s["w_top"])
    g = m.Group(spring(s["s1_top"], s["s1_bot"]), spring(s["s2_top"], s["s2_bot"]), weight(s["w_top"], s["w_x"]))
    if not cut:
        g.add(string(s["s1_bot"], s["s2_top"], SHORT, "#3E7BD8", thick=0.02))
    else:  # the two cut ends dangle straight down / curl up
        g.add(string(s["s1_bot"], (s["s1_bot"][0], s["s1_bot"][1] - 0.13), 0.13, "#3E7BD8", thick=0.02),
              string((s["s2_top"][0], s["s2_top"][1] + 0.13), s["s2_top"], 0.13, "#3E7BD8", thick=0.02))
    g.add(string(right, s["s2_top"], SAFE, "#E0473A", y=0.05, side=1))  # hook bar right -> top of spring 2
    g.add(string(s["s1_bot"], eye_l, SAFE, "#2E9C6A", y=-0.05, side=-1))  # bottom of spring 1 -> weight's left eye
    bar = [(G.box((0, 0, HOOK + 0.02), (2 * SEP + 0.1, 0.05, 0.04)), "#5A5A60")]
    g.add(G.coloured(bar, roughness=0.4, metallic=0.8))
    return g


def weight_bottom(k: float) -> float:
    return state(k)["w_top"] - W_H - 0.16


def _planks(w, h, base, seed, vertical=False, n=8):
    """A plank texture: boards with grain streaks and dark seams."""
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(seed)
    W_, H_ = 512, 512
    col = G.rgb(base)[None, None] * (0.9 + 0.2 * G.fbm(H_, W_, 40, seed, 3))[..., None]
    streak = G.noise(H_ * 8, W_, 3, seed + 1)[::8] if not vertical else G.noise(H_, W_ * 8, 3, seed + 1)[:, ::8]
    col *= (0.88 + 0.22 * streak)[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    for i in range(n + 1):
        p = int(i * (W_ if vertical else H_) / n)
        if vertical:
            d.line([(p, 0), (p, H_)], fill=G.hexa(G.rgb(base) * 0.45), width=4)
        else:
            d.line([(0, p), (W_, p)], fill=G.hexa(G.rgb(base) * 0.45), width=4)
    for _ in range(5):  # knots
        x, y = rng.uniform(20, W_ - 20, 2)
        d.ellipse([x - 7, y - 4, x + 7, y + 4], fill=G.hexa(G.rgb(base) * 0.6))
    return G.rgba8(np.asarray(im, np.float32) / 255)


def _view():
    """The window's view: sky, a hazy row of the toy city's towers."""
    from PIL import Image, ImageDraw
    W_, H_ = 256, 192
    y = np.linspace(0, 1, H_)[:, None, None]
    col = G.rgb("#9CC6EC") * (1 - y) + G.rgb("#FBE3C4") * y
    col = np.repeat(col, W_, 1)
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(5)
    x = 0
    while x < W_:
        w, h = rng.integers(14, 30), rng.integers(40, 120)
        d.rectangle([x, H_ - h, x + w, H_], fill=(176, 196, 214))
        for wy in range(H_ - h + 6, H_ - 4, 10):
            d.line([(x + 3, wy), (x + w - 3, wy)], fill=(206, 222, 236), width=2)
        x += w + rng.integers(2, 8)
    return G.rgba8(np.asarray(im, np.float32) / 255)


def _quad(c, w, h, y, tex, **kw):
    x0, x1, z0, z1 = c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2
    return G.quads([G.quad_parts([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])], tex, **kw)


def _floor(tex):
    return G.quads([G.quad_parts([(-8, 6, -2.95), (8, 6, -2.95), (8, -9, -2.95), (-8, -9, -2.95)],
                                  ((0, 0), (4, 0), (4, 4), (0, 4)))], tex, roughness=0.7)


def room(chalk_z: float | None = None) -> m.Group:
    """A cartoon workshop: plaster wall over plank wainscot, plank floor, a heavy workbench, the hook
    beam, a pegboard of tools, shelves of tins, a window with a view of the city, a hanging lamp,
    and a slate measuring board on a stand behind the weight."""
    g = m.Group()
    wall = G.rgb("#EAD9BC")
    g.add(G.solid(G.box((0, 1.2, 4.2), (30, 0.2, 5.6)), "#E6E0D4", roughness=0.9))
    g.add(_quad((0, -0.85), 30, 4.3, 1.09, _planks(30, 4.3, "#B07A4A", 3, vertical=True, n=22), roughness=0.75))  # wainscot
    g.add(G.solid(G.box((0, 1.05, 1.33), (30, 0.12, 0.1)), "#7E512D"))
    g.add(G.solid(G.box((0, -4.0, -3.0), (30, 10.4, 0.1)), "#A8723F", roughness=0.7))
    g.add(G.solid(G.box((0, -4.0, -1.35 - 1.6), (30, 10.4, 0.02)), "#A8723F", roughness=0.7))
    parts = []
    parts.append((G.box((0, -0.4, -1.0), (5.6, 2.2, 0.16)), "#B98552"))  # bench top
    for x in (-2.5, 2.5):
        for yy in (-1.3, 0.5):
            parts.append((G.box((x, yy, -2.0), (0.2, 0.2, 1.9)), "#7E512D"))
    parts.append((G.box((0, -0.4, -2.4), (5.2, 2.0, 0.08)), "#8A5A34"))  # lower shelf
    parts.append((G.box((0, 0.2, HOOK + 0.35), (6.4, 0.34, 0.34)), "#7E512D"))  # beam
    for x in (-3.0, 3.0):
        parts.append((G.box((x, 0.85, HOOK + 0.35), (0.3, 0.7, 0.3)), "#6E4626"))
    # pegboard and tools
    parts.append((G.box((-4.4, 1.08, 3.2), (2.6, 0.04, 2.0)), "#D9B98C"))
    for i in range(12):
        for j in range(8):
            parts.append((G.box((-5.55 + i * 0.21, 1.055, 2.35 + j * 0.24), (0.035, 0.01, 0.035)), "#9A7A50"))
    parts += [((G.box((-5.2, 1.0, 3.3), (0.09, 0.05, 1.0))), "#8A5A34"), ((G.box((-5.2, 1.0, 3.85), (0.42, 0.08, 0.16))), "#4A5058")]  # hammer
    parts += [((G.box((-4.55, 1.0, 3.25), (0.07, 0.04, 1.1))), "#B9C0C6"), ((G.cyl((-4.55, 1.0, 3.85), 0.14, 0.05, axis="y", n=12)), "#B9C0C6")]  # wrench
    parts += [((G.box((-3.85, 1.0, 3.05), (0.6, 0.03, 0.34))), "#C9CED4"), ((G.box((-3.5, 1.0, 3.1), (0.22, 0.06, 0.3))), "#C94F3D")]  # saw
    parts += [((G.box((-3.4, 1.0, 3.75), (0.5, 0.06, 0.12))), "#F2C14E"), ((G.box((-4.0, 1.0, 2.55), (0.9, 0.05, 0.06))), "#2E6FB8")]  # level, ruler
    # shelves of tins and jars
    for sx, n, cols in ((-4.4, 4, ("#C94F3D", "#3E7BD8", "#F2C14E", "#2E9C6A")), (4.6, 3, ("#E58A5E", "#7FB2DA", "#D9B98C"))):
        parts.append((G.box((sx, 0.95, 1.95), (2.4, 0.42, 0.07)), "#7E512D"))
        for k in range(n):
            parts.append((G.cyl((sx - 0.8 + k * 0.52, 0.9, 2.15), 0.17, 0.34, n=14), cols[k]))
            parts.append((G.cyl((sx - 0.8 + k * 0.52, 0.9, 2.33), 0.175, 0.03, n=14), "#C9CED4"))
    # toolbox and a coil of rope on the bench
    parts += [((G.box((-2.0, -0.6, -0.76), (0.9, 0.45, 0.34))), "#C94F3D"), ((G.box((-2.0, -0.6, -0.55), (0.5, 0.06, 0.1))), "#4A5058")]
    parts.append((G.cyl((2.0, -0.7, -0.86), 0.32, 0.12, n=20), "#C9A46A"))
    # the window frame
    for (x, z, w, h) in ((4.4, 4.9, 2.5, 0.12), (4.4, 2.9, 2.5, 0.16), (3.2, 3.9, 0.12, 2.1), (5.6, 3.9, 0.12, 2.1), (4.4, 3.9, 0.08, 2.0), (4.4, 3.9, 2.4, 0.06)):
        parts.append((G.box((x, 1.06, z), (w, 0.1, h)), "#F4EDE0"))
    # measuring board on a stand just behind the weight
    parts.append((G.box((0.0, 0.66, 0.9), (1.62, 0.04, 2.72)), "#8A5A34"))
    parts.append((G.box((0.0, 0.62, 0.9), (1.5, 0.05, 2.6)), "#33403F"))
    parts.append((G.box((0.0, 0.66, -0.55), (0.12, 0.12, 0.9)), "#7E512D"))
    for z in np.arange(-0.3, 2.15, 0.1):
        L = 0.3 if abs(round(z * 10) % 5) == 0 else 0.14
        parts.append((G.box((-0.66 + L / 2, 0.59, z), (L, 0.01, 0.018)), "#E8E4D8"))
        parts.append((G.box((0.66 - L / 2, 0.59, z), (L, 0.01, 0.018)), "#E8E4D8"))
    g.add(G.coloured(parts, roughness=0.75, reflectance=0.25))
    g.add(_quad((4.4, 3.9), 2.4, 2.0, 1.08, _view(), lit=False))
    # the lamp: cord, shade, glowing bulb
    g.add(G.solid(G.tube(np.array([[-1.8, 0.0, 7.0], [-1.8, 0.0, 5.9]]), 0.015, 6), "#2B2B2B"))
    g.add(G.solid(G.cyl((-1.8, 0.0, 5.72), 0.36, 0.34, n=20, r1=0.1), "#2E6F62", roughness=0.5))
    g.add(G.solid(G.cyl((-1.8, 0.0, 5.5), 0.1, 0.12, n=12), "#FFF4C8", lit=False))
    hook = [np.array([0, 0, HOOK + 0.2]), np.array([0, 0, HOOK + 0.04])]
    g.add(G.solid(G.tube(np.array(hook), 0.03, 6), "#5A5A60", roughness=0.4, metallic=0.8))
    if chalk_z is not None:  # a chalk line on the board, level with the weight's bottom before the cut
        g.add(G.solid(G.box((0, 0.585, chalk_z), (1.5, 0.01, 0.04)), "#FFFFFF", lit=False))
    return g


def _floor_parts():
    v, f, u = G.quad_parts([(-8, 1.1, -2.95), (8, 1.1, -2.95), (8, -9, -2.95), (-8, -9, -2.95)])
    return v, f, u


