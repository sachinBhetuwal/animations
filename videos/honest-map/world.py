"""honest-map geometry and set (shared by look-dev, boards and, after Gate C, the scenes).

One idea carries the whole video: the Earth is ONE textured mesh on a lon/lat grid. Its uvs
never change; only its vertices move. Globe, paper tube, Lambert map, Mercator map and Equal
Earth are just different vertex positions for the same grid, so every "the map curls into a
globe" / "the tube unrolls" / "Lambert bends into Equal Earth" is a vertex morph of one object
(persist and morph, never cut).

Units: scene units, true scale everywhere (never rescale geometry: the camera moves).
- globe radius R; the paper tube has radius R and height 2R; Lambert is 2πR × 2R.
- flat maps lie on the chart-room desk (the xy-plane at DESK_Z), north = +y, east = +x.
Data: Natural Earth 1:50m admin-0 countries (public domain), assets/media/.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
MEDIA = HERE / "assets" / "media"
CACHE = HERE / "build" / "cache"

R = 1.2  # globe radius
LON0 = 15.0  # central meridian (deg): Africa faces the camera, Greenland and the Americas left
MERC_LAT = 84.0  # the Mercator map is cut at ±84° (Greenland's north tip is 83.6°N)
DESK_Z = -1.9  # desk top (the globe floats 0.7 R above it: its shadow grounds it)
TEX_W, TEX_H = 4096, 2048  # world texture (equirectangular, left edge at LON0 - 180)
DEG = np.pi / 180


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


# ── data ─────────────────────────────────────────────────────────────────────────────────
@lru_cache(None)
def countries():
    """[(props, [polygon, …])], polygon = [exterior (n,2) lon/lat, hole, …]."""
    gj = json.loads((MEDIA / "ne_50m_admin_0_countries.geojson").read_text(encoding="utf-8"))
    out = []
    for f in gj["features"]:
        g, p = f["geometry"], f["properties"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        out.append((p, [[np.asarray(r, float) for r in poly] for poly in polys]))
    return out


def rings(pred, min_pts: int = 8, holes: bool = False):
    """Exterior rings (lon, lat) of the countries matching pred(props)."""
    out = []
    for p, polys in countries():
        if pred(p):
            for poly in polys:
                for r in (poly if holes else poly[:1]):
                    if len(r) >= min_pts:
                        out.append(r)
    return out


def is_greenland(p):
    return p.get("ADM0_A3") == "GRL"


def is_africa(p):
    return p.get("CONTINENT") == "Africa"


GREENLAND_C = np.array([-41.5, 72.5])  # rough centroid (lon, lat)


# ── projections (lon, lat in degrees → scene units, true scale R) ────────────────────────
def lam(lon):
    """Longitude relative to LON0, in [-π, π]. Both ends are kept (the mesh grid's last column
    at +180° must not wrap to -180°, or a row of map-wide triangles is drawn)."""
    d = np.asarray(lon, float) - LON0
    d = np.where(d > 180 + 1e-9, d - 360, np.where(d < -180 - 1e-9, d + 360, d))
    return d * DEG


def mercator(lon, lat):
    phi = np.clip(np.asarray(lat, float), -MERC_LAT, MERC_LAT) * DEG
    return R * lam(lon), R * np.log(np.tan(np.pi / 4 + phi / 2))


def lambert(lon, lat):
    return R * lam(lon), R * np.sin(np.asarray(lat, float) * DEG)


_A = (1.340264, -0.081106, 0.000893, 0.003796)


def equal_earth(lon, lat):
    A1, A2, A3, A4 = _A
    th = np.arcsin(np.sqrt(3) / 2 * np.sin(np.asarray(lat, float) * DEG))
    t2, t6, t8 = th ** 2, th ** 6, th ** 8
    x = R * 2 * np.sqrt(3) * lam(lon) * np.cos(th) / (3 * (9 * A4 * t8 + 7 * A3 * t6 + 3 * A2 * t2 + A1))
    y = R * th * (A4 * t8 + A3 * t6 + A2 * t2 + A1)
    return x, y


FLAT = {"mercator": mercator, "lambert": lambert, "equal_earth": equal_earth}


def sphere(lon, lat, r: float = R, center=(0, 0, 0)):
    """Globe point, z-up; LON0 faces the camera at -y (theta -90°), east to the right."""
    a = lam(lon) - np.pi / 2
    phi = np.asarray(lat, float) * DEG
    p = np.stack([r * np.cos(phi) * np.cos(a), r * np.cos(phi) * np.sin(a), r * np.sin(phi)], -1)
    return p + np.asarray(center, float)


def tube(lon, lat, r: float = R, center=(0, 0, 0)):
    """Lambert's push: every point straight out sideways onto the tube of radius R."""
    a = lam(lon) - np.pi / 2
    z = R * np.sin(np.asarray(lat, float) * DEG)
    return np.stack([r * np.cos(a), r * np.sin(a), z], -1) + np.asarray(center, float)


MAP_LIFT = 0.03  # maps float this far over the desk (less z-fights with the wood)


def on_desk(xy, origin=(0.0, 0.0), lift: float = MAP_LIFT):
    """A flat map's (x, y) laid on the desk at `origin` (desk xy of the map's (0, 0))."""
    x, y = xy
    return np.stack([x + origin[0], y + origin[1], np.full_like(np.asarray(x, float), DESK_Z + lift)], -1)


def rotate_to(lonlat, src, dst):
    """Move points on the sphere rigidly (shape and true size kept) so `src` lands on `dst`
    (both lon/lat in degrees): the 'true-size Greenland' copies."""
    def unit(ll):
        lo, la = np.radians(ll[..., 0]), np.radians(ll[..., 1])
        return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)

    # two rigid steps so north stays up: spin about the axis (longitude shift), then slide
    # along the destination meridian (one great-circle hop from src to dst turns the shape)
    src, dst = np.asarray(src, float), np.asarray(dst, float)
    ll = np.asarray(lonlat, float).copy()
    ll[:, 0] += dst[0] - src[0]
    a, b = unit(np.array([dst[0], src[1]])), unit(dst)
    v, c = np.cross(a, b), float(np.dot(a, b))
    if np.linalg.norm(v) < 1e-12:
        return ll
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    Rm = np.eye(3) + K + K @ K / (1 + c)
    p = unit(ll) @ Rm.T
    return np.stack([np.degrees(np.arctan2(p[:, 1], p[:, 0])), np.degrees(np.arcsin(np.clip(p[:, 2], -1, 1)))], -1)


# ── textures ─────────────────────────────────────────────────────────────────────────────
def _px(r, W=TEX_W, H=TEX_H):
    """lon/lat ring → texture pixels (no wrap: callers draw shifted copies)."""
    x = (r[:, 0] - (LON0 - 180)) % 360
    # keep the ring continuous: unwrap jumps of > 180°
    x = np.degrees(np.unwrap(np.radians(x)))
    return np.c_[x / 360 * W, (90 - r[:, 1]) / 180 * H]


def _draw_rings(draw, rs, W, H, **kw):
    for r in rs:
        p = _px(r, W, H)
        for s in (-W, 0, W):
            q = p + [s, 0]
            if q[:, 0].max() < 0 or q[:, 0].min() > W:
                continue
            pts = [tuple(v) for v in q]
            if "fill" in kw:
                draw.polygon(pts, fill=kw["fill"])
            if "outline" in kw:
                draw.line(pts + [pts[0]], fill=kw["outline"], width=kw.get("width", 1))


def _cached(name, make):
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / name
    from PIL import Image

    if f.exists():
        return np.array(Image.open(f).convert("RGBA"))
    img = make()
    Image.fromarray(img).save(f)
    return img


def world_texture(style: dict) -> np.ndarray:
    """The chart-room Earth: parchment land with faint country borders, deep teal sea with a
    lighter shelf along every coast, a faint 15° graticule. (h, w, 4) uint8, read-only."""
    key = "world_" + "_".join(f"{v}".strip("#") for v in style.values()) + ".png"

    def make():
        from PIL import Image, ImageDraw
        from scipy.ndimage import gaussian_filter

        S = 2  # draw at 2× and downsample (anti-aliasing)
        W, H = TEX_W * S, TEX_H * S
        mask = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(mask)
        _draw_rings(d, rings(lambda p: True, min_pts=3), W, H, fill=255)
        land = np.asarray(mask.resize((TEX_W, TEX_H), Image.LANCZOS), float) / 255
        # sea: deep → shelf near the coasts
        near = np.clip(gaussian_filter(land, 10) * 2.2, 0, 1)
        deep, shelf = _rgb(style["sea"]), _rgb(style["shelf"])
        rng = np.random.default_rng(5)
        n = gaussian_filter(rng.standard_normal((TEX_H, TEX_W)), 3)
        n = n / (np.abs(n).max() + 1e-9)
        sea = deep[None, None] * (1 - near[..., None]) + shelf[None, None] * near[..., None]
        sea *= (1 + 0.04 * n)[..., None]
        # land: parchment, each country a touch lighter/darker, paper grain
        tint = Image.new("L", (W, H), 128)
        dt = ImageDraw.Draw(tint)
        crng = np.random.default_rng(11)
        for p, polys in countries():
            v = int(128 + crng.uniform(-9, 9))
            _draw_rings(dt, [poly[0] for poly in polys if len(poly[0]) >= 3], W, H, fill=v)
        tint = (np.asarray(tint.resize((TEX_W, TEX_H), Image.BILINEAR), float) - 128) / 128
        grain = gaussian_filter(rng.standard_normal((TEX_H, TEX_W)), 1.2)
        grain /= np.abs(grain).max() + 1e-9
        ground = _rgb(style["land"])[None, None] * (1 + 0.55 * tint[..., None] + 0.05 * grain[..., None])
        # inland shading: land slightly darker toward the coasts (an old globe's hand colouring)
        inner = np.clip(gaussian_filter(land, 6) * 1.6 - 0.3, 0, 1)
        ground *= (0.9 + 0.1 * inner)[..., None]
        rgb = sea * (1 - land[..., None]) + ground * land[..., None]
        # lines: borders, coasts, graticule (drawn at 2×)
        lines = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lines)
        gcol = tuple(int(255 * c) for c in _rgb(style["graticule"])) + (70,)
        for lo in range(-180, 181, 15):
            x = ((lo - (LON0 - 180)) % 360) / 360 * W
            dl.line([(x, 0), (x, H)], fill=gcol, width=2)
        for la in range(-75, 76, 15):
            y = (90 - la) / 180 * H
            dl.line([(0, y), (W, y)], fill=gcol, width=2 if la else 4)
        bcol = tuple(int(255 * c) for c in _rgb(style["border"])) + (150,)
        _draw_rings(dl, rings(lambda p: True, min_pts=3, holes=False), W, H, outline=bcol, width=2)
        ccol = tuple(int(255 * c) for c in _rgb(style["coast"])) + (230,)
        _draw_rings(dl, rings(lambda p: True, min_pts=3), W, H, outline=ccol, width=3)
        ln = np.asarray(lines.resize((TEX_W, TEX_H), Image.LANCZOS), float) / 255
        a = ln[..., 3:4]
        rgb = rgb * (1 - a) + ln[..., :3] * a
        out = np.dstack([np.clip(rgb, 0, 1) * 255, np.full((TEX_H, TEX_W), 255)]).astype(np.uint8)
        return out

    t = _cached(key, make)
    t.flags.writeable = False
    return t


def mask_texture(pred, color: str, name: str, fill: float = 0.85, edge: float = 1.0, glow: float = 0.0,
                 w: int = 2048, h: int = 1024) -> np.ndarray:
    """A highlight layer: the matching countries filled in `color` (alpha `fill`), a bright
    edge, optional soft outer glow. Same uv layout as world_texture, so it rides any morph."""
    def make():
        from PIL import Image, ImageDraw
        from scipy.ndimage import gaussian_filter

        S = 2
        W, H = w * S, h * S
        mk = Image.new("L", (W, H), 0)
        _draw_rings(ImageDraw.Draw(mk), rings(pred, min_pts=3), W, H, fill=255)
        a = np.asarray(mk.resize((w, h), Image.LANCZOS), float) / 255
        e = np.clip(np.abs(a - gaussian_filter(a, 1.2)) * 6, 0, 1)
        g = gaussian_filter(a, 6) * glow
        alpha = np.clip(np.maximum(a * fill, np.maximum(e * edge, g * (1 - a))), 0, 1)
        c = _rgb(color)
        rgb = c[None, None] * (1 - 0.5 * e[..., None]) + 0.5 * e[..., None]  # edges whiter
        return np.dstack([np.clip(rgb, 0, 1) * 255, alpha * 255]).astype(np.uint8)

    t = _cached(f"mask_{name}_{w}.png", make)
    t.flags.writeable = False
    return t


def land_texture(style: dict) -> np.ndarray:
    """For the paper tube: land carried over (opaque parchment), sea as faint gold paper."""
    def make():
        base = world_texture(style).astype(float)
        from PIL import Image, ImageDraw

        W, H = TEX_W, TEX_H
        mk = Image.new("L", (W * 2, H * 2), 0)
        _draw_rings(ImageDraw.Draw(mk), rings(lambda p: True, min_pts=3), W * 2, H * 2, fill=255)
        a = np.asarray(mk.resize((W, H), Image.LANCZOS), float) / 255
        paper = _rgb(style["paper"]) * 255
        rgb = base[..., :3] * a[..., None] + paper[None, None] * (1 - a[..., None])
        alpha = 255 * (style["paper_alpha"] + (1 - style["paper_alpha"]) * a)
        return np.dstack([rgb, alpha]).astype(np.uint8)

    t = _cached("land_" + "_".join(f"{v}".strip("#") for v in style.values()) + ".png", make)
    t.flags.writeable = False
    return t


# ── the world mesh ───────────────────────────────────────────────────────────────────────
def grid(lon_range=(-180.0, 180.0), lat_range=(-90.0, 90.0), step: float = 1.0):
    """lon/lat samples (relative-to-LON0 longitudes, so the seam sits at the back/edges)."""
    l0, l1 = lon_range
    nlo = max(int(round((l1 - l0) / step)), 1)
    nla = max(int(round((lat_range[1] - lat_range[0]) / step)), 1)
    rel = np.linspace(l0, l1, nlo + 1)
    la = np.linspace(lat_range[0], lat_range[1], nla + 1)
    LO, LA = np.meshgrid(rel + LON0, la, indexing="ij")  # absolute longitudes
    i = np.arange(nlo)[:, None] * (nla + 1) + np.arange(nla)[None, :]
    i = i.ravel()
    F = np.concatenate([np.stack([i, i + nla + 1, i + nla + 2], 1), np.stack([i, i + nla + 2, i + 1], 1)])
    uv = np.c_[((LO.ravel() - (LON0 - 180)) / 360), (90 - LA.ravel()) / 180]
    return LO.ravel(), LA.ravel(), F.astype(np.int64), uv


def positions(kind: str, lon, lat, t: float = 1.0, origin=(0.0, 0.0), lift: float = 0.0, center=(0, 0, 0)):
    """Vertex positions for a projection. kind: sphere | tube | mercator | lambert |
    equal_earth (flat ones on the desk at `origin`)."""
    if kind == "sphere":
        return sphere(lon, lat, R + lift, center)
    if kind == "tube":
        return tube(lon, lat, R + lift, center)
    return on_desk(FLAT[kind](lon, lat), origin, MAP_LIFT + lift)


def world_mesh(kind: str, texture, lon_range=(-180.0, 180.0), lat_range=(-90.0, 90.0), step=1.0,
               lit: bool = True, material=None, opacity: float = 1.0, shade=None, **pos):
    """One textured mesh per longitude chunk (≤ 60 000 vertices each, to stay clear of any
    16-bit index limit)."""
    import manimgx as m

    nla = int(round((lat_range[1] - lat_range[0]) / step)) + 1
    per = max(int(60000 // nla) - 1, 1)  # longitude steps per chunk
    nlo = int(round((lon_range[1] - lon_range[0]) / step))
    out = m.Group()
    for k0 in range(0, nlo, per):
        k1 = min(k0 + per, nlo)
        sub = (lon_range[0] + k0 * step, lon_range[0] + k1 * step)
        lo, la, F, uv = grid(sub, lat_range, step)
        V = positions(kind, lo, la, **pos)
        vc = None
        if shade is not None:  # baked light: an (n,) brightness per vertex, × the texture
            s = np.clip(shade(V), 0, 4)
            vc = np.c_[s, s, s, np.ones(len(V))]
        mob = m.MeshMobject(V, F, uvs=uv, texture=texture, shade_in_3d=lit, vertex_colors=vc)
        if opacity < 1:
            mob.set_opacity(opacity)
        if lit and material is not None:
            mob.set_material(material)
        out.add(mob)
    return out


def outline_points(r_lonlat, kind: str, lift: float = 0.0, **pos):
    """A coastline ring through any projection, as 3D points (for glowing tubes)."""
    return positions(kind, r_lonlat[:, 0], r_lonlat[:, 1], lift=lift, **pos)


# ── glowing lines (after perlin-minecraft/blocks.py: unlit meshes read as emissive) ──────
def glow_tube(points, color, radius: float = 0.012, sides: int = 8, opacity: float = 1.0, closed=False):
    import manimgx as m

    p = np.asarray(points, float)
    if closed:
        p = np.r_[p, p[:1]]
    keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-7]
    p = p[keep]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    nrm = np.cross(tan, ref)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    bi = np.cross(tan, nrm)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = (np.cos(ang)[None, :, None] * nrm[:, None] + np.sin(ang)[None, :, None] * bi[:, None]) * radius
    V = (p[:, None] + ring).reshape(-1, 3)
    L = len(p)
    i = np.arange(L - 1)[:, None] * sides + np.arange(sides)[None, :]
    j = np.arange(L - 1)[:, None] * sides + (np.arange(sides)[None, :] + 1) % sides
    F = np.concatenate([np.stack([i, j, j + sides], -1).reshape(-1, 3), np.stack([i, j + sides, i + sides], -1).reshape(-1, 3)])
    C = np.tile(np.r_[_rgb(color), opacity], (len(V), 1))
    return m.MeshMobject(V, F.astype(np.int64), vertex_colors=C)


def glow_arrow(start, end, color, radius=0.016, head=0.12, head_r=0.05, opacity=1.0):
    import manimgx as m

    s, e = np.asarray(start, float), np.asarray(end, float)
    d = e - s
    d /= np.linalg.norm(d)
    shaft = glow_tube([s, e - d * head * 0.9], color, radius, opacity=opacity)
    ref = np.array([0, 0, 1.0]) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0])
    u = np.cross(d, ref)
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    base = e - d * head
    Vc = np.array([e] + [base + head_r * (np.cos(t) * u + np.sin(t) * v) for t in ang] + [base])
    F = [[0, 1 + k, 1 + (k + 1) % 16] for k in range(16)] + [[17, 1 + (k + 1) % 16, 1 + k] for k in range(16)]
    cone = m.MeshMobject(Vc, np.array(F, np.int64), vertex_colors=np.tile(np.r_[_rgb(color), opacity], (len(Vc), 1)))
    return m.Group(shaft, cone)


def flat_fill(r_xy_world, color, opacity=0.9):
    """A filled flat polygon from desk points (the true-size Greenland copies)."""
    import manimgx as m

    p = np.asarray(r_xy_world, float)
    return m.Polygon(*p, fill_color=color, fill_opacity=opacity, stroke_width=0)


def small_circle(center, radius_deg, n=120):
    """A circle of true angular radius on the globe (lon/lat ring) around `center`."""
    t = np.linspace(0, 360, n, endpoint=False)
    ring = np.c_[t, np.full(n, 90.0 - radius_deg)]
    c = np.asarray(center, float)
    return rotate_to(ring, (0.0, 90.0), c) if c[1] < 89.9 else ring


def peel_points(t: float, Rp: float = 0.85, petals: int = 8, gap0: float = 0.0, res=(96, 24),
                center=(0.0, -2.4), smax=np.pi / 2):
    """An orange-peel dome (pole up, rim on the desk) pressed flat: t 0 = dome, 1 = flat on
    the desk. Lengths along each petal's midline are kept; each petal keeps its true width, so
    gaps open between petals (sin s / s of the full circle). Returns (V (n,3), F, s, a)."""
    nu, nv = res
    nup = max(nu // petals, 2)
    w = 2 * np.pi / petals
    cx, cy = center
    Vs, Fs, Ss, As = [], [], [], []
    base = 0
    for p in range(petals):
        a = np.linspace(p * w + gap0, (p + 1) * w - gap0, nup + 1)
        s = np.linspace(1e-4, smax, nv + 1)
        A, S = np.meshgrid(a, s, indexing="ij")
        ak = (p + 0.5) * w
        dome = np.stack([cx + Rp * np.sin(S) * np.cos(A), cy + Rp * np.sin(S) * np.sin(A),
                         DESK_Z + Rp * (np.cos(S) - np.cos(smax))], -1)
        ang = ak + (A - ak) * np.sin(S) / S
        flat = np.stack([cx + Rp * S * np.cos(ang), cy + Rp * S * np.sin(ang), np.full_like(S, DESK_Z + 0.02)], -1)
        Vs.append(((1 - t) * dome + t * flat).reshape(-1, 3))
        i = (np.arange(nup)[:, None] * (nv + 1) + np.arange(nv)[None, :]).ravel() + base
        Fs.append(np.concatenate([np.stack([i, i + nv + 1, i + nv + 2], 1), np.stack([i, i + nv + 2, i + 1], 1)]))
        Ss.append(S.ravel())
        As.append(A.ravel())
        base += (nup + 1) * (nv + 1)
    return np.concatenate(Vs), np.concatenate(Fs).astype(np.int64), np.concatenate(Ss), np.concatenate(As)


# ── the chart room (environment) ─────────────────────────────────────────────────────────
def wood_texture(style: dict, n: int = 2048) -> np.ndarray:
    """Dark walnut planks: long grain along x, planks 1.1 units wide, a faint varnish noise."""
    def make():
        from scipy.ndimage import gaussian_filter

        rng = np.random.default_rng(3)
        y, x = np.mgrid[0:n, 0:n] / n
        warp = gaussian_filter(rng.standard_normal((n, n)), (40, 160)) * 60
        plank = np.floor(y * style["planks"])
        off = rng.uniform(0, 50, int(style["planks"]) + 1)[plank.astype(int)]
        rings_ = np.sin((y * n * 0.9 + warp + off * 7) * 0.32) * 0.5 + 0.5
        fine = gaussian_filter(rng.standard_normal((n, n)), (0.6, 14))
        fine /= np.abs(fine).max()
        tone = rng.uniform(-0.12, 0.12, int(style["planks"]) + 1)[plank.astype(int)]
        v = 0.55 + 0.25 * rings_ ** 3 + 0.18 * fine + tone
        seam = np.abs((y * style["planks"]) % 1 - 0.0) < 0.0025
        v[seam] *= 0.35
        a, b = _rgb(style["wood_dark"]), _rgb(style["wood_light"])
        rgb = a[None, None] + (b - a)[None, None] * np.clip(v, 0, 1)[..., None]
        # the far desk sinks into the dark room (no hard horizon): fade to black from 30 %
        # to 48 % of the texture's half-size away from its centre
        r = np.hypot(x - 0.5, (y - 0.5) * 1.0) * 2
        rgb *= (1 - np.clip((r - 0.45) / 0.45, 0, 1) ** 1.5)[..., None]
        return np.dstack([np.clip(rgb, 0, 1) * 255, np.full((n, n), 255)]).astype(np.uint8)

    t = _cached("wood_" + "_".join(f"{v}".strip("#") for v in style.values()) + ".png", make)
    t.flags.writeable = False
    return t


def desk(style: dict, size: float = 36.0, center=(0.0, 4.0)):
    """The cartographer's desk: a big plank top (lit, satin varnish) the maps lie on."""
    import manimgx as m

    cx, cy = center
    h = size / 2
    V = np.array([[cx - h, cy + h, DESK_Z], [cx + h, cy + h, DESK_Z], [cx - h, cy - h, DESK_Z], [cx + h, cy - h, DESK_Z]])
    reps = 1  # one texture over the whole top (grain scale set in wood_texture)
    uv = np.array([[0, 0], [reps, 0], [0, reps], [reps, reps]], float)
    mob = m.MeshMobject(V, np.array([[0, 2, 1], [1, 2, 3]]), uvs=uv, texture=wood_texture(style), shade_in_3d=True)
    mob.set_material(m.Material(metallic=0.0, roughness=style["wood_rough"], reflectance=0.2))
    return mob


def room_dome(style: dict, radius: float = 150.0, bokeh: int = 90, seed: int = 8):
    """An unlit gradient dome (night study: deep blue-black above, warm lamp-lit haze at the
    desk's far edge) with soft out-of-focus lamp lights (bokeh) on the far wall."""
    import manimgx as m

    stops = [(-90, style["floor"]), (-4, style["floor"]), (0, style["haze"]), (10, style["wall"]),
             (35, style["upper"]), (90, style["zenith"])]
    el = np.array([s[0] for s in stops], float)
    cs = np.array([_rgb(s[1]) for s in stops])
    nu = 96
    us = np.linspace(0, 2 * np.pi, nu + 1)
    vs = np.radians(np.concatenate([np.linspace(-90, -5, 6), np.linspace(-4, 40, 36), np.linspace(43, 90, 12)]))
    U, Vv = np.meshgrid(us, vs, indexing="ij")
    P = np.stack([np.cos(Vv) * np.cos(U), np.cos(Vv) * np.sin(U), np.sin(Vv)], -1) * radius + [0, 0, DESK_Z]
    deg = np.degrees(Vv)
    col = np.stack([np.interp(deg, el, cs[:, c]) for c in range(3)], -1)
    # the lamp's warm pool on the far wall, toward the key light's side
    az = np.arctan2(style["key"][1], style["key"][0]) + np.pi  # opposite the key: lit wall behind
    warm = np.clip(np.cos(U - az - 0.5), 0, 1) ** 6 * np.exp(-np.abs(deg - 8) / 14)
    col = np.clip(col + warm[..., None] * (_rgb(style["lamp"]) - col) * 0.10, 0, 1)
    Vt = P.reshape(-1, 3)
    nv = len(vs)
    a = (np.arange(nu)[:, None] * nv + np.arange(nv - 1)[None, :]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    dome = m.MeshMobject(Vt, F, vertex_colors=np.c_[col.reshape(-1, 3), np.ones(len(Vt))])
    # bokeh discs (behind the desk, in the -y half the camera looks into: +y)
    rng = np.random.default_rng(seed)
    discs = []
    for _ in range(bokeh):
        th = np.radians(rng.uniform(0, 360))
        e = np.radians(rng.uniform(1, 24))
        d = np.array([np.cos(e) * np.cos(th), np.cos(e) * np.sin(th), np.sin(e)])
        c = d * radius * 0.95 + [0, 0, DESK_Z]
        size = rng.uniform(0.35, 1.0) * radius / 60
        col_b = _rgb(style["lamp"]) if rng.uniform() < 0.7 else _rgb(style["bokeh_cool"])
        u = np.cross(d, [0, 0, 1.0])
        u /= np.linalg.norm(u)
        v = np.cross(u, d)
        ang = np.linspace(0, 2 * np.pi, 33)[:-1]
        Vd = np.r_[[c], c + size * (np.cos(ang)[:, None] * u + np.sin(ang)[:, None] * v)]
        Fd = np.array([[0, 1 + k, 1 + (k + 1) % 32] for k in range(32)] + [[0, 1 + (k + 1) % 32, 1 + k] for k in range(32)])
        op = rng.uniform(0.05, 0.18)
        C = np.tile(np.r_[col_b, op], (len(Vd), 1))
        C[1:, 3] = op * 0.55  # soft rim
        discs.append(m.MeshMobject(Vd, Fd, vertex_colors=C))
    return m.Group(dome, *discs)


# ── projection to the pinned 2D layer (labels at 3D points) ──────────────────────────────
def screen_point(scene, p, pin, screen):
    """Where world point p is drawn, in frame units, for a camera pinned so world `pin` sits
    at `screen` (kit.three.pin_to_screen). Perspective: F/(F + depth) about the frame centre."""
    from kit.three import camera_basis

    cam = scene.camera
    phi, theta = cam.phi_tracker.get_value(), cam.theta_tracker.get_value()
    z, F = cam.zoom_tracker.get_value(), cam.focal_distance_tracker.get_value()
    right, up = camera_basis(phi, theta)
    back = np.array([np.sin(phi) * np.cos(theta), np.sin(phi) * np.sin(theta), np.cos(phi)])
    focus = np.asarray(pin, float) - (screen[0] * right + screen[1] * up) / z
    rel = np.asarray(p, float) - focus
    depth = -float(np.dot(rel, back))
    k = F / (F + depth)  # (checked against a rendered dot on the globe, 2026-11-21)
    return np.array([k * z * np.dot(rel, right), k * z * np.dot(rel, up), 0.0])
