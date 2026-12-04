"""The airfield seen from low down: 400 parking places in rows that widen into the distance,
359 aircraft standing, 41 painted places left empty, huts and a tower on the horizon.

Everything is placed from the camera: it stands `HEIGHT` above the ground at y = 0 and looks
along +y, `ELEVATION` degrees down. Geometry is true size throughout (wingspan 6.4)."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import world as W

HEIGHT, ELEVATION, FOCAL_PX = 13.0, 12.0, 1890.0  # camera height, pitch, focal length in pixels
FD = 40.0  # distance from the camera to the point it looks at
ZOOM = FOCAL_PX / (FD * 135.0)
PHI, THETA = 90.0 - ELEVATION, -90.0
Z = W.GROUND
EYE = np.array([0.0, 0.0, Z + HEIGHT])
TARGET = EYE + FD * np.array([0.0, np.cos(np.radians(ELEVATION)), -np.sin(np.radians(ELEVATION))])
HAZE = "#B3C8D8"
SPACING_X, SPACING_Y, FIRST = 6.8, 12.0, 34.0
YAW = np.radians(152.0)  # noses toward us and a little to the left


def rows() -> list[np.ndarray]:
    """Row by row from the front: the parking places, 400 in all (3, 4, 5 … a wedge that
    keeps every row about as wide as the view)."""
    counts, n = [], 3
    while sum(counts) < 400:
        counts.append(min(n, 400 - sum(counts)))
        n += 1
    out = []
    for k, c in enumerate(counts):
        x = (np.arange(c) - (c - 1) / 2) * SPACING_X
        out.append(np.c_[x, np.full(c, FIRST + k * SPACING_Y), np.zeros(c)])
    return out


@lru_cache(maxsize=None)
def missing() -> tuple:
    """(row, place) of the 41 that never came back. A few are set near the front, where the
    empty place can be seen for what it is."""
    near = [(0, 1), (1, 3), (2, 0), (3, 4), (4, 2), (4, 6), (5, 5)]
    rest = [(r, i) for r, row in enumerate(rows()) for i in range(len(row)) if r > 5]
    rng = np.random.default_rng([W.SEED, 41])
    pick = rng.choice(len(rest), 41 - len(near), replace=False)
    return tuple(near + [rest[i] for i in sorted(pick)])


def hazed(color, y: float) -> str:
    k = float(np.clip((y - 55) / 420, 0, 1)) ** 0.8
    c = W.rgb(color) * (1 - k) + W.rgb(HAZE) * k
    return "#" + "".join(f"{int(v * 255 + 0.5):02X}" for v in c)


@lru_cache(maxsize=None)
def apron_texture(size: int = 2048, seed: int = 211) -> np.ndarray:
    """One 24-unit square of old concrete: four slabs, tar joints, stains, cracks, grit."""
    a = (0.43 + 0.15 * (W.fbm(size, size, 700, seed, 5) - 0.5) + 0.13 * (W.fbm(size, size, 56, seed + 1, 4) - 0.5)
         + 0.11 * (W.noise(size, size, 3, seed + 2) - 0.5))
    rng = np.random.default_rng([W.SEED, seed])
    half = size // 2
    for i in range(2):
        for j in range(2):
            a[j * half:(j + 1) * half, i * half:(i + 1) * half] *= rng.uniform(0.92, 1.08)
    stains = np.clip((W._warped(size, 150, seed + 3, 80) - 0.66) * 2.6, 0, 1)
    a = a * (1 - 0.34 * stains)
    col = np.dstack([a * 0.99, a * 1.0, a * 1.01])
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ov)
    for i in (0, half, size - 1):
        for p in (((i, 0), (i, size)), ((0, i), (size, i))):
            d.line(p, fill=(24, 21, 18, 235), width=11)
            d.line([(p[0][0] + 9, p[0][1] + 9), (p[1][0] + 9, p[1][1] + 9)], fill=(235, 228, 212, 80), width=4)
    for _ in range(16):
        p = rng.uniform(0, size, 2)
        ang = rng.uniform(0, 6.3)
        pts = [tuple(p)]
        for _ in range(26):
            ang += rng.normal(0, 0.45)
            p = p + 24 * np.array([np.cos(ang), np.sin(ang)])
            pts.append(tuple(p))
        d.line(pts, fill=(28, 24, 20, 160), width=3)
    for _ in range(90):
        x, y, r = rng.uniform(40, size - 40), rng.uniform(40, size - 40), rng.uniform(3, 22)
        d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(26, 22, 18, int(rng.uniform(50, 130))))
    return W.frozen(np.asarray(Image.alpha_composite(im, ov.filter(ImageFilter.GaussianBlur(0.8)))))


def ground(tile: float = 24.0) -> m.MeshMobject:
    rng = np.random.default_rng([W.SEED, 212])
    V, F, uv = [], [], []
    base = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    n = 0
    for i in range(-15, 15):
        for j in range(0, 30):
            x0, y0 = i * tile, j * tile - 4
            V.append(np.array([[x0, y0, Z], [x0 + tile, y0, Z], [x0 + tile, y0 + tile, Z], [x0, y0 + tile, Z]]))
            t = base.copy()
            if rng.random() < 0.5:
                t[:, 0] = 1 - t[:, 0]
            if rng.random() < 0.5:
                t[:, 1] = 1 - t[:, 1]
            uv.append(t)
            F.append(np.array([[0, 1, 2], [0, 2, 3]]) + n)
            n += 4
    return W.textured(np.vstack(V), np.vstack(F), np.vstack(uv), apron_texture(), roughness=0.85, reflectance=0.25)


@lru_cache(maxsize=None)
def paint_texture(color: str, seed: int) -> np.ndarray:
    """Worn road paint: solid with flakes gone."""
    n = 256
    a = np.clip(1.25 - 1.9 * np.clip(W.fbm(n, n, 24, seed, 4) - 0.52, 0, 1), 0, 1)
    shade = 1 + 0.18 * (W.fbm(n, n, 64, seed + 1, 3) - 0.5)
    col = np.clip(W.rgb(color)[None, None] * shade[..., None], 0, 1)
    return W.frozen((np.dstack([col, a * 0.97]) * 255).astype(np.uint8))


@lru_cache(maxsize=None)
def wash_texture() -> np.ndarray:
    """A thin uneven coat of the same paint inside the box, so a far gap still reads."""
    n = 128
    a = np.clip(0.30 + 0.5 * (W.fbm(n, n, 32, 71, 4) - 0.5), 0, 1)
    col = np.tile(W.rgb("#1F8EA6"), (n, n, 1))
    return W.frozen((np.dstack([col, a]) * 255).astype(np.uint8))


def _quads(rects, z):
    """Flat rectangles (cx, cy, w, d) as one mesh with 0..1 uvs each."""
    V, F, uv = [], [], []
    for k, (x, y, w, d) in enumerate(rects):
        V.append(np.array([[x - w / 2, y - d / 2, z], [x + w / 2, y - d / 2, z], [x + w / 2, y + d / 2, z], [x - w / 2, y + d / 2, z]]))
        uv.append(np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float))
        F.append(np.array([[0, 1, 2], [0, 2, 3]]) + 4 * k)
    return np.vstack(V), np.vstack(F), np.vstack(uv)


def chock(x, y, s=1.0):
    """A pair of wooden wedges roped together, left where a wheel stood."""
    parts = []
    for side in (-1, 1):
        yy = y + side * 0.62 * s
        tri = np.array([[yy - 0.13 * s, Z], [yy + 0.13 * s, Z], [yy + side * 0.1 * s, Z + 0.22 * s]])
        parts.append(W.loft([np.c_[np.full(3, x + k * 0.55 * s), tri[:, 0], tri[:, 1]] for k in (-1, 1)]))
    rope = W._tube_mesh([[x + 0.53 * s, y - 0.62 * s, Z + 0.07], [x + 0.86 * s, y - 0.2 * s, Z + 0.03],
                         [x + 0.76 * s, y + 0.35 * s, Z + 0.03], [x + 0.53 * s, y + 0.62 * s, Z + 0.07]], 0.05 * s, 6)
    return parts, rope


def empty_bays(places) -> m.Group:
    """Each lost aircraft's place: a painted box, its oil stains, two pairs of chocks."""
    lines, stains, wood, ropes = [], [], [], []
    w, d, t = 6.1, 8.2, 0.34
    for x, y, _ in places:
        lines += [(x, y - d / 2, w + t, t), (x, y + d / 2, w + t, t), (x - w / 2, y, t, d - t), (x + w / 2, y, t, d - t)]
        stains += [(x - 1.15, y - 0.3, 2.1, 2.6), (x + 1.15, y - 0.3, 2.1, 2.6), (x, y + 1.9, 1.1, 1.3)]
        for side in (-1, 1):
            parts, rope = chock(x + side * 1.15, y - 0.35, 1.0)
            wood += parts
            ropes.append(rope)
    V, F, uv = _quads(lines, Z + 0.015)
    paint = W.textured(V, F, uv, paint_texture(W.LOOK.q("expected"), 61), roughness=0.6)
    V, F, uv = _quads(stains, Z + 0.008)
    oil = W.textured(V, F, uv, W.shadow_texture(), lit=False)
    V, F, uv = _quads([(x, y, w, d) for x, y, _ in places], Z + 0.005)
    wash = W.textured(V, F, uv, wash_texture(), lit=False)
    return m.Group(wash, oil, paint, W.solid(wood, "#D99A1F", roughness=0.6), W.solid(ropes, "#2A2118", roughness=0.9))


def parked(places_by_row) -> m.Group:
    """Aircraft on their wheels: the full painted model in the front rows, a lighter one beyond."""
    c, s = np.cos(YAW), np.sin(YAW)
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    mini = W.mini_parts()
    hero = None
    out, shadows = [], []
    for r, places in enumerate(places_by_row):
        if not len(places):
            continue
        y = float(places[0][1])
        if r < 3:
            hero = hero or W.bomber(prop_angle=0.35, gear=True)
            for k, p in enumerate(places):
                g = hero.copy()
                g.rotate(YAW, axis=m.OUT, about_point=m.ORIGIN).shift([p[0], p[1], 0])
                out.append(g)
        else:
            scale = 6.4
            off = np.array([0.0, 0.0, Z + 0.103 * scale])
            move = lambda V, F: [((V @ R.T) * scale + p + off, F) for p in places]
            out += [W.solid(move(*mini[0]), hazed("#6F7740", y), roughness=0.6, reflectance=0.35),
                    W.solid(move(*mini[1]), hazed("#1C2830", y), metallic=0.4, roughness=0.35),
                    W.solid(move(*mini[2]), hazed("#B9BEC4", y), metallic=0.7, roughness=0.4)]
        shadows += [(p[0] - 0.15, p[1] - 0.25, 7.0, 5.4) for p in places]
    V, F, uv = _quads(shadows, Z + 0.012)
    return m.Group(W.textured(V, F, uv, W.shadow_texture(), lit=False), *out)


def quonset(x, y, w=34.0, d=22.0) -> m.Group:
    """A corrugated barrel hut facing us: ribbed arch, sheeted end wall, doors slid apart."""
    h = w * 0.36
    ny, na = 90, 40
    t = np.linspace(0, np.pi, na)
    ys = np.linspace(y, y + d, ny)
    rib = 1 + 0.018 * np.sin(ys * 2 * np.pi / 1.5)
    V = np.stack([x + np.outer(rib, np.cos(t)) * w / 2, np.repeat(ys[:, None], na, 1), Z + np.outer(rib, np.sin(t)) * h], -1)
    a = (np.arange(ny - 1)[:, None] * na + np.arange(na - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + 1, a + na + 1], 1), np.stack([a, a + na + 1, a + na], 1)])
    roof = W.solid((V.reshape(-1, 3), F), hazed("#6B747B", y - 120), metallic=0.45, roughness=0.5)
    xs = np.linspace(x - w / 2, x + w / 2, 121)
    top = Z + h * np.sqrt(np.clip(1 - ((xs - x) / (w / 2)) ** 2, 0, 1))
    wy = y - 0.2 + 0.22 * np.sin(xs * 2 * np.pi / 1.4)
    wall = np.vstack([np.c_[xs, wy, np.full(len(xs), Z)], np.c_[xs, wy, top]])
    n = len(xs)
    wf = np.array([f for i in range(n - 1) for f in ([i, i + 1, n + i + 1], [i, n + i + 1, n + i])])
    parts = [roof, W.solid((wall, wf), hazed("#848C8E", y - 120), metallic=0.35, roughness=0.6)]

    def panel(x0, x1, z1, yy, color):
        V_ = np.array([[x0, yy, Z], [x1, yy, Z], [x1, yy, z1], [x0, yy, z1]])
        return W.solid((V_, np.array([[0, 1, 2], [0, 2, 3]])), hazed(color, y - 120), roughness=0.8)

    dw, dh = w * 0.27, h * 0.62
    parts.append(panel(x - dw, x + dw, Z + dh, y - 0.55, "#11151A"))
    parts += [panel(x - dw - 0.5, x - dw * 0.42, Z + dh, y - 0.75, "#56635A"), panel(x + dw * 0.42, x + dw + 0.5, Z + dh, y - 0.75, "#56635A")]
    parts.append(W.solid(W._tube_mesh([[x - dw - 1.2, y - 0.8, Z + dh + 0.25], [x + dw + 1.2, y - 0.8, Z + dh + 0.25]], 0.28, 6), hazed("#30383C", y - 120)))
    return m.Group(*parts)


def tower(x, y) -> m.Group:
    """A control tower: block shaft, a glazed cab with a roof and mast."""
    def block(cx, cy, z0, z1, w, color, metallic=0.1, rough=0.8):
        V = np.array([[cx + sx * w / 2, cy + sy * w / 2, z] for z in (z0, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        F = np.array([f for i in range(4) for f in ([i, (i + 1) % 4, (i + 1) % 4 + 4], [i, (i + 1) % 4 + 4, i + 4])] + [[4, 5, 6], [4, 6, 7]])
        return W.solid((V, F), hazed(color, y - 120), metallic=metallic, roughness=rough)

    return m.Group(block(x, y, Z, Z + 17, 6.5, "#A8A294"), block(x, y, Z + 17, Z + 18, 10, "#5A564C"),
                   block(x, y, Z + 18, Z + 22, 8.4, "#1E3446", 0.5, 0.15), block(x, y, Z + 22, Z + 23.2, 10, "#6A665A"),
                   W.solid(W._tube_mesh([[x, y, Z + 23], [x, y, Z + 29]], 0.25, 6), hazed("#3A3A36", y - 120)))


@lru_cache(maxsize=None)
def haze_texture(alpha: float) -> np.ndarray:
    """A veil that is thickest at the ground and gone at the top."""
    n = 256
    v = np.linspace(1, 0, n)  # height above the ground, 0 on the bottom row
    a = np.clip(1 - v, 0, 1) ** 2.2 * alpha
    a[-6:] *= np.linspace(1, 0.55, 6)
    col = np.tile(W.rgb(HAZE), (n, 8, 1))
    return W.frozen((np.dstack([col, np.tile(a[:, None], (1, 8))]) * 255).astype(np.uint8))


def veil(y: float, alpha: float, height: float) -> m.MeshMobject:
    x = y * 0.9 + 60
    V = np.array([[-x, y, Z + height], [x, y, Z + height], [x, y, Z], [-x, y, Z]])
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), haze_texture(alpha), lit=False)


def beyond(y0: float, y1: float = 3600.0) -> m.MeshMobject:
    """The land past the apron, fading into the haze at the horizon."""
    ys = np.r_[np.linspace(y0, y0 + 500, 24), np.linspace(y0 + 700, y1, 8)]
    n = len(ys)
    V = np.vstack([np.c_[np.full(n, sx * 3000.0), ys, np.full(n, Z - 0.05)] for sx in (-1, 1)])
    F = np.array([f for i in range(n - 1) for f in ([i, n + i, n + i + 1], [i, n + i + 1, i + 1])])
    k = np.clip((ys - y0) / 450, 0, 1)[:, None]
    col = W.rgb("#A3ACB0")[None] * (1 - k) + W.rgb(HAZE)[None] * k
    col = np.vstack([col, col])
    return m.MeshMobject(V, F, vertex_colors=np.c_[col, np.ones(len(V))])


def field() -> m.Group:
    """The whole set, back to front."""
    all_rows, gone = rows(), set(missing())
    assert sum(len(r) for r in all_rows) == 400 and len(gone) == 41
    here = [np.array([p for i, p in enumerate(row) if (r, i) not in gone]).reshape(-1, 3) for r, row in enumerate(all_rows)]
    empty = [all_rows[r][i] for r, i in gone]
    last = float(all_rows[-1][0][1])
    huts = [quonset(-96, last + 50), quonset(-34, last + 74, 30), quonset(78, last + 55), tower(32, last + 60)]
    veils = [veil(y + SPACING_Y / 2, a, h) for y, a, h in ((last + 30, 0.35, 20.0), (FIRST + 18 * SPACING_Y, 0.30, 14.0),
                                                            (FIRST + 11 * SPACING_Y, 0.24, 11.0), (FIRST + 6 * SPACING_Y, 0.16, 9.0))]
    far = veil(620.0, 1.0, 22.0)
    return m.Group(ground(), beyond(30 * 24.0 - 4), empty_bays(empty), parked(here), *huts, far, *veils)
