"""Inside the hangar at dusk-free daylight: stained concrete, corrugated sliding doors with one
slid open onto the bright field, steel trusses and posts, two pendant lamps that light the air
and the floor, and the clutter of a working bay."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import world as W

Z = W.GROUND
BACK = 13.0  # the back wall
OPEN = (-6.5, -3.2, 5.2)  # the open doorway: left edge, right edge, height
SPAN_X, SPAN_Y, MID_Y = 44.0, 44.0, -5.0


@lru_cache(maxsize=None)
def floor_texture(size: int = 4096, seed: int = 311) -> np.ndarray:
    """Old hangar concrete over the whole bay (no repeats): poured slabs, oil pools, drips,
    tyre arcs, cracks and a worn painted stand."""
    px = size / SPAN_X
    a = (0.33 + 0.17 * (W.fbm(size, size, 640, seed, 5) - 0.5) + 0.12 * (W.fbm(size, size, 48, seed + 1, 4) - 0.5)
         + 0.09 * (W.noise(size, size, 3, seed + 2) - 0.5))
    rng = np.random.default_rng([W.SEED, seed])
    to_px = lambda x, y: ((x + SPAN_X / 2) * px, (MID_Y + SPAN_Y / 2 - y) * px)
    step = int(5.5 * px)
    for i in range(0, size, step):
        for j in range(0, size, step):
            a[j:j + step, i:i + step] *= rng.uniform(0.9, 1.1)
    pools = np.clip((W._warped(size, 230, seed + 3, 120) - 0.64) * 3.0, 0, 1)
    a = a * (1 - 0.5 * pools)
    col = np.dstack([a * 1.02, a * 1.0, a * 0.96])
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ov)
    for i in range(0, size, step):
        for p in (((i, 0), (i, size)), ((0, i), (size, i))):
            d.line(p, fill=(10, 9, 8, 230), width=8)
            d.line([(p[0][0] + 7, p[0][1] + 7), (p[1][0] + 7, p[1][1] + 7)], fill=(225, 218, 200, 70), width=3)
    for cx, cy, n, spread in ((-1.2, 1.0, 90, 0.8), (1.4, 0.6, 90, 0.8), (-5.5, -4.0, 50, 1.4), (6.0, 3.0, 60, 1.6), (0.0, -6.5, 40, 3.0)):
        for _ in range(n):  # drips, thickest under the engines
            x, y = to_px(cx + rng.normal(0, spread), cy + rng.normal(0, spread))
            r = abs(rng.normal(0, 0.06)) * px + 2
            d.ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=(14, 11, 8, int(rng.uniform(70, 175))))
    for _ in range(46):  # cracks
        p = rng.uniform(0, size, 2)
        ang = rng.uniform(0, 6.3)
        pts = [tuple(p)]
        for _ in range(24):
            ang += rng.normal(0, 0.45)
            p = p + 26 * np.array([np.cos(ang), np.sin(ang)])
            pts.append(tuple(p))
        d.line(pts, fill=(16, 13, 10, 150), width=3)
    im = Image.alpha_composite(im, ov.filter(ImageFilter.GaussianBlur(0.8)))
    tyres = Image.new("L", im.size, 0)
    t = ImageDraw.Draw(tyres)
    for _ in range(14):
        cx, cy = to_px(rng.uniform(-14, 14), rng.uniform(-14, 10))
        r = rng.uniform(4, 13) * px
        a0 = rng.uniform(0, 360)
        for off in (0, 0.55 * px):
            t.arc([cx - r - off, cy - r - off, cx + r + off, cy + r + off], a0, a0 + rng.uniform(25, 70), fill=int(rng.uniform(70, 130)), width=int(0.24 * px))
    im = Image.composite(Image.new("RGBA", im.size, (8, 7, 7, 255)), im, tyres.filter(ImageFilter.GaussianBlur(4)))
    paint = Image.new("RGBA", im.size)
    q = ImageDraw.Draw(paint)
    line = int(0.2 * px)
    for x0, y0, x1, y1 in ((-4.3, -6.4, -4.3, 5.2), (4.3, -6.4, 4.3, 5.2), (-4.3, 5.2, 4.3, 5.2), (0.0, 3.6, 0.0, 9.5)):
        q.line([to_px(x0, y0), to_px(x1, y1)], fill=(228, 174, 38, 225), width=line)
    wear = np.clip(1.3 - 2.4 * np.clip(W.fbm(size, size, 40, seed + 7, 4) - 0.45, 0, 1), 0, 1)
    paint.putalpha(Image.fromarray((np.asarray(paint.getchannel("A"), float) * wear).astype(np.uint8)))
    return W.frozen(np.asarray(Image.alpha_composite(im, paint)))


def steel(points, r=0.1, color="#39454F"):
    return W.solid(W._tube_mesh(points, r, 6), color, metallic=0.7, roughness=0.42)


def block(cx, cy, z0, w, d, h, color, metallic=0.2, roughness=0.65):
    V = np.array([[cx + sx * w / 2, cy + sy * d / 2, z] for z in (z0, z0 + h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    F = np.array([f for i in range(4) for f in ([i, (i + 1) % 4, (i + 1) % 4 + 4], [i, (i + 1) % 4 + 4, i + 4])]
                 + [[4, 5, 6], [4, 6, 7]])
    return W.solid((V[F].reshape(-1, 3), np.arange(F.size).reshape(-1, 3)), color, metallic=metallic, roughness=roughness)


def drum(x, y, color):
    prof = [(0.0, 0.52), (0.04, 0.56), (0.10, 0.52), (0.46, 0.52), (0.52, 0.56), (0.58, 0.52), (1.02, 0.52), (1.08, 0.56),
            (1.14, 0.52), (1.52, 0.52), (1.56, 0.55), (1.57, 0.46)]
    t = np.linspace(0, 2 * np.pi, 29)[:-1]
    top = np.vstack([np.c_[x + 0.47 * np.cos(t), y + 0.47 * np.sin(t), np.full(28, Z + 1.55)], [x, y, Z + 1.55]])
    F = np.array([[i, (i + 1) % 28, 28] for i in range(28)])
    return [W.solid(W.revolve_z((x, y, Z), prof), color, metallic=0.55, roughness=0.4),
            W.solid((top, F), "#23272B", metallic=0.6, roughness=0.45),
            W.quad(1.9, 1.5, W.shadow_texture(), (x, y - 0.1, Z + 0.02), lit=False)]


def bench(x, y):
    out = [block(x, y, Z + 1.35, 4.2, 1.3, 0.18, "#6B4A2C", 0.0, 0.6)]
    out += [steel([[x + sx * 1.95, y + sy * 0.5, Z], [x + sx * 1.95, y + sy * 0.5, Z + 1.35]], 0.08) for sx in (-1, 1) for sy in (-1, 1)]
    out += [block(x - 1.2, y, Z + 1.53, 0.9, 0.6, 0.55, "#A8321F", 0.35, 0.4), block(x + 0.2, y, Z + 1.53, 0.5, 0.5, 0.3, "#8A8F96", 0.8, 0.35),
            block(x + 1.4, y, Z + 1.53, 0.7, 0.5, 0.8, "#2F4F45", 0.3, 0.5)]
    out += [steel([[x - 1.6 + 0.35 * k, y + 0.55, Z + 2.5], [x - 1.5 + 0.35 * k, y + 0.55, Z + 3.4 - 0.1 * (k % 3)]], 0.05, "#9AA0A8") for k in range(9)]
    return out


def ladder(x, y, h=4.2, lean=0.9):
    out = [steel([[x + sx * 0.42, y, Z], [x + sx * 0.42, y + lean, Z + h]], 0.06, "#B7862D") for sx in (-1, 1)]
    out += [steel([[x - 0.42, y + lean * k / 9, Z + h * k / 9], [x + 0.42, y + lean * k / 9, Z + h * k / 9]], 0.04, "#B7862D") for k in range(1, 9)]
    return out


def doorway() -> list:
    """The open bay door: bright sky, the field and a far hut, and the light it throws in."""
    x0, x1, h = OPEN
    n = 384
    v = np.linspace(0, 1, n)  # top row first
    stops, cols = [0.0, 0.55, 0.70, 0.72, 1.0], ["#8FC0EC", "#E9F4FB", "#D8E4EA", "#B9B4A6", "#E2DBC8"]
    rows = np.stack([np.interp(v, stops, [W.rgb(c)[k] for c in cols]) for k in range(3)], -1)
    img = np.repeat(rows[:, None, :], n, 1)
    yy, xx = np.mgrid[0:1:n * 1j, 0:1:n * 1j]
    hut = (((xx - 0.62) / 0.3) ** 2 + ((yy - 0.71) / 0.13) ** 2 < 1) & (yy < 0.71)
    img[hut] = W.rgb("#7E8C95")
    img = W.frozen((np.dstack([img, np.ones((n, n))]) * 255).astype(np.uint8))
    V = np.array([[x0, BACK + 0.35, Z + h], [x1, BACK + 0.35, Z + h], [x1, BACK + 0.35, Z], [x0, BACK + 0.35, Z]])
    F = np.array([[0, 1, 2], [0, 2, 3]])
    out = [W.textured(V, F, np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), img, lit=False)]
    out += [steel([[x, BACK - 0.25, Z], [x, BACK - 0.25, Z + h]], 0.16) for x in (x0, x1)]
    out.append(steel([[x0 - 0.3, BACK - 0.3, Z + h], [x1 + 0.3, BACK - 0.3, Z + h]], 0.2))
    return out


@lru_cache(maxsize=None)
def spill_texture() -> np.ndarray:
    """Daylight lying on the floor: soft sides, fading away from the door (the top row)."""
    n = 256
    v = np.linspace(0, 1, n)[:, None]
    x = np.linspace(-1, 1, n)[None]
    a = np.clip((1 - np.abs(x)) / 0.28, 0, 1) * np.clip(1 - v, 0, 1) ** 1.3 * 0.42
    col = np.tile(W.rgb("#FFF1D6"), (n, n, 1))
    return W.frozen((np.dstack([col, a]) * 255).astype(np.uint8))


def spill() -> m.MeshMobject:
    x0, x1, _ = OPEN
    V = np.array([[x0, BACK - 0.3, Z + 0.012], [x1, BACK - 0.3, Z + 0.012], [x1 + 6.5, -1.0, Z + 0.012], [x0 + 3.0, -2.2, Z + 0.012]])
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), spill_texture(), lit=False)


def lamp(x, y, z) -> m.Group:
    """A deep enamel pendant: shade, a glowing bulb, the cone of lit dust and its pool."""
    shade = W.revolve_z((x, y, z), [(0.0, 0.74), (0.14, 0.70), (0.44, 0.36), (0.60, 0.15), (0.74, 0.13)])
    t = np.linspace(0, 2 * np.pi, 41)[:-1]
    ring = lambda r, zz: np.c_[x + r * np.cos(t), y + r * np.sin(t), np.full(40, zz)]
    disc = np.vstack([ring(0.66, z - 0.02), [x, y, z - 0.02]])
    F = np.array([[(i + 1) % 40, i, 40] for i in range(40)])
    levels = [(z - 0.03, 0.62, 0.24), (z - 1.2, 1.15, 0.10), (z - 2.6, 1.8, 0.045), (Z + 0.05, 2.6, 0.0)]
    V = np.vstack([ring(r, zz) for zz, r, _ in levels])
    cf = np.array([f for k in range(3) for i in range(40) for f in
                   ([k * 40 + i, k * 40 + (i + 1) % 40, (k + 1) * 40 + (i + 1) % 40], [k * 40 + i, (k + 1) * 40 + (i + 1) % 40, (k + 1) * 40 + i])])
    col = np.array([np.r_[W.rgb("#FFE3A6"), a] for _, _, a in levels for _ in range(40)])
    cone = m.MeshMobject(V, cf, vertex_colors=col)
    return m.Group(W.solid(shade, "#4E6B5C", metallic=0.55, roughness=0.3), W.unlit((disc, F), "#FFF6D8", 1.0, 1.6),
                   steel([[x, y, z + 0.7], [x, y, z + 5.0]], 0.035, "#17191D"), cone,
                   W.quad(5.6, 4.8, W.glow_texture("#FFD88F", 0.5), (x, y, Z + 0.018), lit=False))


def trusses() -> list:
    out = []
    for y, z in ((BACK - 0.7, 6.6), (6.4, 7.6)):
        lo, hi = Z + z, Z + z + 1.15
        out += [steel([[-15, y, lo], [15, y, lo]], 0.09), steel([[-15, y, hi], [15, y, hi]], 0.09)]
        out += [steel([[x, y, lo if i % 2 == 0 else hi], [x + 1.25, y, hi if i % 2 == 0 else lo]], 0.05)
                for i, x in enumerate(np.arange(-15, 14, 1.25))]
        out += [steel([[x, y, lo], [x, y, hi]], 0.05) for x in np.arange(-15, 15.1, 2.5)]
    for x in (-9.6, -2.9, 3.1, 9.6):  # posts against the wall, each with a flange
        out += [block(x, BACK - 0.35, Z, 0.34, 0.2, 8.0, "#313C45", 0.7, 0.42), block(x, BACK - 0.5, Z, 0.7, 0.16, 0.22, "#C89A2A", 0.3, 0.5)]
    return out


def room() -> m.Group:
    x0, x1, h = OPEN
    floor = W.quad(SPAN_X, SPAN_Y, floor_texture(), (0, MID_Y, Z), roughness=0.46, nx=24, ny=24)
    wall = [W.corrugated(-18, x0, BACK, Z, Z + 10, "#5F7079", pitch=0.62, depth=0.2),
            W.corrugated(x1, 18, BACK, Z, Z + 10, "#5F7079", pitch=0.62, depth=0.2),
            W.corrugated(x0, x1, BACK, Z + h, Z + 10, "#4F5E68", pitch=0.62, depth=0.2),
            W.corrugated(x1 - 0.2, x1 + 2.3, BACK - 0.3, Z, Z + h + 0.2, "#6E7F70", pitch=0.8, depth=0.14)]  # the door that slid back
    rails = [steel([[x, BACK - 0.45, Z + 0.1], [x, BACK - 0.45, Z + h]], 0.045, "#222A30") for x in (0.45, 0.65)]
    rails += [steel([[-18, BACK - 0.4, Z + 5.75], [18, BACK - 0.4, Z + 5.75]], 0.12, "#252D34")]
    clutter = [*bench(5.9, BACK - 1.4), *drum(-5.2, 9.4, "#7A2E22"), *drum(-4.1, 10.1, "#38543F"), *drum(-5.5, 8.1, "#38543F"),
               *drum(5.7, 8.2, "#7A2E22"), *ladder(4.0, BACK - 1.6)]
    return m.Group(floor, *wall, *rails, *doorway(), spill(), *trusses(), *clutter)


def lights(scene) -> None:
    x0, x1, h = OPEN
    door = np.array([(x0 + x1) / 2, BACK - 0.5, Z + h * 0.8])
    scene.add(
        m.EnvironmentLight(intensity=0.16),
        m.SpotLight((-6.5, -4.0, 8.0), toward=(0.3, -0.4, 0.0), color="#FFE9C4", intensity=260, radius=26, angle=0.55, softness=0.55),
        m.SpotLight(tuple(door), toward=(0.0, -1.5, Z), color="#E4F0FF", intensity=230, radius=30, angle=0.62, softness=0.7),
        m.SpotLight((-3.2, 5.0, 4.6), toward=(-3.0, 5.2, Z), color="#FFC978", intensity=55, radius=10, angle=0.9, softness=0.7, shadows=False),
        m.SpotLight((4.4, 5.0, 4.6), toward=(4.2, 5.4, Z), color="#FFC978", intensity=55, radius=10, angle=0.9, softness=0.7, shadows=False),
        m.SunLight((6.0, -3.0, 4.0), color="#9FC2FF", intensity=0.35, shadows=False))


def interior() -> m.Group:
    return m.Group(room(), lamp(-3.2, 5.0, 4.75), lamp(4.4, 5.0, 4.75))
