"""newton-moon realistic props, built in ManimGX code (no Blender, no imported models).

Surfaces come from CC0 / NASA maps in assets\\media (CREDITS.md); geometry is generated here
(lathes, tubes, displaced grids, instanced leaves and grass). Replaces world.py's placeholders.
"""

from functools import lru_cache
from pathlib import Path

import manimgx as m
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

from kit import three

Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).resolve().parent
MEDIA = HERE / "assets" / "media"
BUILD = HERE / "build" / "props"
DEG = np.pi / 180


# ── images ──────────────────────────────────────────────────────────────────────
@lru_cache(None)
def image(rel, size=None, gain=1.0, gamma=1.0):
    """RGBA uint8 (read-only, cached so the engine uploads it once)."""
    im = Image.open(MEDIA / rel).convert("RGB")
    if size:
        im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im, float) / 255
    if gamma != 1.0 or gain != 1.0:
        a = np.clip(gain * a ** gamma, 0, 1)
    a = np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)
    out = np.ascontiguousarray((a * 255).astype(np.uint8))
    out.flags.writeable = False
    return out


@lru_cache(None)
def height(rel, size=None):
    """Greyscale height map as float 0..1 (a NASA float tif keeps its units)."""
    im = Image.open(MEDIA / rel)
    if im.mode not in ("F", "I;16", "I"):
        im = im.convert("L")
        if size:
            im = im.resize(size, Image.LANCZOS)
        return np.asarray(im, float) / 255
    a = np.asarray(im, float)
    return a


def sample(img, u, v):
    """Bilinear sample of a 2D array at u (x, wraps) and v (y, 0 = top) in 0..1."""
    h, w = img.shape[:2]
    return map_coordinates(img, [np.clip(v, 0, 1) * (h - 1), (u % 1.0) * (w - 1)], order=1, mode="wrap")


def rgba(img):
    a = np.clip(img, 0, 1)
    if a.shape[-1] == 3:
        a = np.concatenate([a, np.ones(a.shape[:2] + (1,))], -1)
    out = np.ascontiguousarray((a * 255).astype(np.uint8))
    out.flags.writeable = False
    return out


def disk_cached(name):
    """Cache a generated RGBA texture as PNG in build/props (generation can take ~30 s)."""
    def deco(fn):
        @lru_cache(None)
        def wrap(*a, **k):
            key = name + "_" + "_".join(str(x) for x in a) + "_" + "_".join(f"{x}{v}" for x, v in sorted(k.items()))
            f = BUILD / (key.replace(".", "p").replace(" ", "").replace("(", "").replace(")", "").replace(",", "-") + ".png")
            if f.exists():
                out = np.ascontiguousarray(np.asarray(Image.open(f).convert("RGBA")))
            else:
                out = fn(*a, **k)
                BUILD.mkdir(parents=True, exist_ok=True)
                Image.fromarray(np.asarray(out)).save(f)
            out.flags.writeable = False
            return out
        return wrap
    return deco


def write_hdr(path, rgb):
    """Linear float RGB (h, w, 3) -> flat (uncompressed) Radiance .hdr."""
    rgb = np.maximum(rgb, 0).astype(np.float64)
    mx = rgb.max(-1)
    e = np.where(mx > 1e-32, np.floor(np.log2(np.maximum(mx, 1e-32))) + 1, 0)
    scale = np.where(mx > 1e-32, 256.0 / np.exp2(e), 0)
    mant = np.clip(rgb * scale[..., None], 0, 255).astype(np.uint8)
    ex = np.where(mx > 1e-32, e + 128, 0).astype(np.uint8)
    data = np.concatenate([mant, ex[..., None]], -1)
    h, w = rgb.shape[:2]
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode())
        f.write(data.tobytes())
    return path


def lin(srgb):
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


# ── mesh helpers ────────────────────────────────────────────────────────────────
def mesh(V, F, *, uvs=None, texture=None, colors=None, material="matte", lit=True, **mat):
    kw = {}
    if texture is not None:
        kw.update(uvs=np.asarray(uvs, float), texture=texture)
    if colors is not None:
        c = np.asarray(colors, float)
        if c.ndim == 1:
            c = np.tile(c, (len(V), 1))
        if c.shape[1] == 3:
            c = np.concatenate([c, np.ones((len(c), 1))], 1)
        kw["vertex_colors"] = np.clip(c, 0, 1)
    V, F = np.asarray(V, float), np.asarray(F, np.int64)
    if lit:  # zero-area faces give zero normals -> NaN shading -> bloom specks
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        a = np.linalg.norm(fn, axis=1)
        F, fn = F[a > 1e-12], fn[a > 1e-12]
        # a face whose vertex normals disagree (> ~110 deg) interpolates through a zero normal:
        # a one-pixel NaN firefly that bloom blows up. Drop such faces.
        vn = np.zeros_like(V)
        for k in range(3):
            np.add.at(vn, F[:, k], fn)
        vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-30
        n0, n1, n2 = vn[F[:, 0]], vn[F[:, 1]], vn[F[:, 2]]
        worst = np.minimum(np.minimum((n0 * n1).sum(1), (n1 * n2).sum(1)), (n0 * n2).sum(1))
        F = F[worst > -0.35]
    mob = m.MeshMobject(V, F, shade_in_3d=lit, **kw)
    if lit and material:
        mob.paint = mob.paint.but(material=three.material(material, **mat))
    return mob


def grid_faces(rows, cols):
    i = (np.arange(rows - 1)[:, None] * cols + np.arange(cols - 1)[None]).ravel()
    return np.concatenate([np.stack([i, i + cols, i + 1], 1), np.stack([i + 1, i + cols, i + cols + 1], 1)])


def sphere_grid(n_lat, n_lon):
    """Equirectangular grid: u in 0..1 east, v 0 = north pole. Seam duplicated."""
    v = np.linspace(0, 1, n_lat)
    u = np.linspace(0, 1, n_lon + 1)
    U, Vv = np.meshgrid(u, v)
    lon = (U - 0.5) * 2 * np.pi
    lat = (0.5 - Vv) * np.pi
    d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    return d.reshape(-1, 3), np.stack([U, Vv], -1).reshape(-1, 2), grid_faces(n_lat, n_lon + 1)


# ── sky ─────────────────────────────────────────────────────────────────────────
SKY = "sky/qwantani_night_puresky.jpg"


def sky_hdr(gain=1.0):
    """The night-sky photo as an environment picture (linear light), cached on disk."""
    out = BUILD / f"sky_env_v3_{gain:g}.hdr"
    if not out.exists():
        im = Image.open(MEDIA / SKY).convert("RGB").resize((2048, 1024), Image.LANCZOS)
        a = lin(np.asarray(im, float) / 255) * gain
        # the photo has lamps below the horizon: the engine takes the brightest spot as a sun
        # (glints on far leaves). Dark ground fill below the horizon, highlights clamped.
        hh = a.shape[0] // 2
        a[hh - 4:] = a[hh - 40:hh - 30].mean(0, keepdims=True) * 0.3
        a = np.minimum(a, np.percentile(a, 99.5))
        a = gaussian_filter(a, (24, 24, 0), mode=("nearest", "wrap", "nearest"))  # ambient sky, no "sun"
        write_hdr(out, a)
    return out


@lru_cache(None)
def sky_texture(gain=0.55, tint=(0.62, 0.78, 1.25), gamma=1.35, stars=True):
    """The night-sky photo graded to a moonlit blue night: darker, cooler, stars kept."""
    im = Image.open(MEDIA / SKY).convert("RGB").resize((4096, 2048), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    L = a.mean(-1, keepdims=True)
    a = 0.35 * a + 0.65 * L  # desaturate the photo's warm cast
    # the photo's own stars smear (equirect + magnification): blur them out, add sharp generated ones
    a = gaussian_filter(a, (8, 8, 0), mode=("nearest", "wrap", "nearest"))
    if stars:
        st = np.asarray(star_texture(), float)[..., :3] / 255
        a = a + st * 0.9
    a = gain * a ** gamma * np.asarray(tint)
    # below the horizon the photo has ground and lights that peek past the hills: a dark fill
    hh = a.shape[0] // 2
    a[hh - 4:] = a[hh - 40:hh - 30].mean(0, keepdims=True) * 0.35
    return rgba(a)


def sky_dome(radius=400.0, hole_dir=None, hole_deg=4.0, n=(96, 192), yaw=0.0, **grade):
    """Inside-out unlit sphere with the sky photo. The key light must be a SpotLight inside
    it (a SunLight's shadow map takes the dome in and shadows the scene)."""
    D, UV, F = sphere_grid(*n)
    c, s = np.cos(yaw), np.sin(yaw)
    D = D @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
    F = F[:, ::-1]  # face inward
    if hole_dir is not None:
        h = np.asarray(hole_dir, float)
        h /= np.linalg.norm(h)
        cen = D[F].mean(1)
        cen /= np.linalg.norm(cen, axis=1, keepdims=True)
        F = F[cen @ h < np.cos(hole_deg * DEG)]
    tex = sky_texture(**grade)
    return mesh(D * radius, F, uvs=UV, texture=tex, lit=False)


# ── Moon (NASA LRO colour + LOLA relief) ────────────────────────────────────────
def moon(radius=1.0, center=(0, 0, 0), relief=3.0, n=(256, 512), face=(1, 0, 0), up=(0, 0, 1),
         material=dict(roughness=0.97, reflectance=0.15), lit=True, gain=1.0):
    """Textured, displaced Moon. `face` = direction the near side (lon 0) points to; `relief`
    exaggerates LOLA heights (km over 1737 km)."""
    D, UV, F = sphere_grid(*n)
    dem = height("moon/ldem_4.tif")  # km, 1440 x 720, lon -180..180 left to right
    hgt = sample(dem, UV[:, 0], UV[:, 1])
    r = radius * (1 + relief * hgt / 1737.4)
    # near side (lon 0, lat 0) is +x of the grid; rotate it to `face`
    f = np.asarray(face, float); f /= np.linalg.norm(f)
    z = np.asarray(up, float); z -= (z @ f) * f; z /= np.linalg.norm(z)
    y = np.cross(z, f)
    R = np.stack([f, y, z], 1)
    V = (D * r[:, None]) @ R.T + np.asarray(center, float)
    tex = image("moon/lroc_color_poles_4k.tif", gain=gain)
    if not lit:  # a full Moon in the orchard sky: the photo's own light, glowing with bloom
        return mesh(V, F, uvs=UV, texture=tex, lit=False)
    return mesh(V, F, uvs=UV, texture=tex, material="matte", **material)


def earth_texture():
    return image("earth/3840px-Whole_world_-_land_and_oceans_12000.jpg")


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


# ── tubes in texture blocks (textures clamp, so v restarts 0..1 every block) ────
def transport_frames(path):
    T = unit(np.gradient(path, axis=0))
    a = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    N = [unit(np.cross(T[0], a))]
    for i in range(1, len(T)):
        n = N[-1] - (N[-1] @ T[i]) * T[i]
        N.append(unit(n))
    N = np.array(N)
    return T, N, np.cross(T, N)


def resample(path, step):
    path = np.asarray(path, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    k = max(2, int(np.ceil(s[-1] / step)) + 1)
    ss = np.linspace(0, s[-1], k)
    return np.stack([np.interp(ss, s, path[:, j]) for j in range(3)], 1), ss / max(s[-1], 1e-9)


def tube_blocks(path, radius_fn, n_around, tile_len, disp=None, disp_k=0.0, rings_per_tile=8):
    """A tube as blocks of rings, each block's v running 0..1 over tile_len of length.
    radius_fn(t in 0..1) -> radius. Returns V, F, UV."""
    pts, t = resample(path, tile_len / rings_per_tile)
    T, N, B = transport_frames(pts)
    r = radius_fn(t)
    s = t * (len(pts) - 1) / rings_per_tile  # arc length in tiles
    ph = np.linspace(0, 2 * np.pi, n_around + 1)
    Vs, Fs, UVs, base = [], [], [], 0
    nb = int(np.ceil(s[-1] - 1e-9)) or 1
    for b in range(nb):
        idx = np.arange(b * rings_per_tile, min((b + 1) * rings_per_tile, len(pts) - 1) + 1)
        if len(idx) < 2:
            continue
        v = s[idx] - b
        U, VV = np.meshgrid(ph / (2 * np.pi), v)
        rr = r[idx][:, None] * np.ones_like(U)
        if disp is not None:
            rr = rr * (1 + disp_k * (sample(disp, U.ravel(), VV.ravel()).reshape(U.shape) - 0.5))
        ring = np.cos(ph)[None, :, None] * N[idx][:, None] + np.sin(ph)[None, :, None] * B[idx][:, None]
        V = pts[idx][:, None] + rr[..., None] * ring
        Vs.append(V.reshape(-1, 3))
        UVs.append(np.stack([U, VV], -1).reshape(-1, 2))
        Fs.append(grid_faces(len(idx), n_around + 1)[:, ::-1] + base)
        base += V.shape[0] * V.shape[1]
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(UVs)


def merge(parts):
    Vs, Fs, Us, base = [], [], [], 0
    for V, F, U in parts:
        Vs.append(V); Fs.append(F + base); Us.append(U); base += len(V)
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Us)


# ── apple tree ──────────────────────────────────────────────────────────────────
BARK = "textures/bark_brown_02_diff_2k.jpg"
BARK_H = "textures/bark_brown_02_disp_2k.jpg"


def rotate_about(v, axis, ang):
    axis = unit(axis)
    return v * np.cos(ang) + np.cross(axis, v) * np.sin(ang) + axis * (axis @ v) * (1 - np.cos(ang))


class AppleTree:
    """Procedural apple tree: trunk with root flare, 4 scaffold limbs, 3 more branch levels,
    spurs with leaf clusters, apples hanging on spurs. Everything in metres; base at `root`."""

    # per level: children, length factor, spread angle (deg), tropism (up), wiggle
    LEVELS = [
        dict(kids=0),
        dict(kids=8, lf=0.55, ang=(35, 65), trop=0.006, wig=0.035),
        dict(kids=7, lf=0.50, ang=(35, 70), trop=0.015, wig=0.05),
        dict(kids=6, lf=0.45, ang=(40, 75), trop=0.02, wig=0.07),
    ]

    def __init__(self, root=(0, 0, 0), seed=3, height=1.3, r_trunk=0.19, limbs=5, limb_len=3.3,
                 leaves_per_spur=12, n_apples=60, max_level=3, leaf_L=0.10, scale=1.0):
        self.max_level = max_level
        self.leaf_L = leaf_L * scale
        height, r_trunk, limb_len = height * scale, r_trunk * scale, limb_len * scale
        self.rng = np.random.default_rng(seed)
        self.root = np.asarray(root, float)
        self.branches = []  # (path, r0, r1, level)
        self.spurs = []  # (point, outward dir)
        rng = self.rng
        # trunk: slight lean and twist
        z = np.linspace(-0.15, height, 30)
        zn = np.clip(z / height, 0, None)
        lean = np.stack([0.10 * zn ** 1.5, -0.06 * zn ** 2, z], 1)
        lean[:, :2] += rng.normal(0, 0.006, (30, 2)).cumsum(0) * 0.3
        trunk = self.root + lean
        self.branches.append((trunk, r_trunk, r_trunk * 0.78, 0))
        top = trunk[-1]
        for k in range(limbs):
            az = (k + rng.uniform(-0.2, 0.2)) * 2 * np.pi / limbs + 0.4
            el = rng.uniform(48, 62) * DEG
            d = np.array([np.cos(az) * np.sin(el), np.sin(az) * np.sin(el), np.cos(el)])
            start = trunk[-int(rng.integers(1, 6))]
            self.grow(start, d, limb_len * rng.uniform(0.85, 1.1), r_trunk * 0.62, 1)
        # a leader up the middle
        self.grow(top, unit([0.05, 0, 1]), limb_len * 0.5, r_trunk * 0.45, 1)
        self.leaves_per_spur = leaves_per_spur
        self.haze = 0.0  # 0..1: blend toward the night air (depth cue; no fog in the engine)
        self.n_apples = n_apples

    def grow(self, p0, d0, L, r0, level):
        rng = self.rng
        P = self.LEVELS[min(level, 3)]
        steps = max(6, int(L / 0.06))
        pts, d = [np.asarray(p0, float)], unit(d0)
        for i in range(steps):
            d = unit(d + rng.normal(0, P["wig"], 3) + np.array([0, 0, P["trop"]]))
            # scaffold limbs arch: outward first, then up
            pts.append(pts[-1] + d * L / steps)
        pts = np.array(pts)
        r1 = max(r0 * 0.35, 0.006)
        self.branches.append((pts, r0, r1, level))
        if level >= max(1, self.max_level - 2):
            # spurs along every limb (fruiting wood); more toward the tips
            for t in np.linspace(0.3 if level < self.max_level - 1 else 0.15, 1.0,
                                 6 if level >= self.max_level else 4):
                i = int(t * (len(pts) - 1))
                self.spurs.append((pts[i], unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])))
        if level >= self.max_level:
            return
        nk = self.LEVELS[level + 1]["kids"]
        roll0 = rng.uniform(0, 2 * np.pi)
        for k in range(nk):
            t = rng.uniform(0.25, 0.97) if k else 0.98
            i = int(t * (len(pts) - 1))
            pd = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            perp = unit(np.cross(pd, rng.normal(0, 1, 3)))
            perp = rotate_about(perp, pd, roll0 + k * 2.4)
            lo, hi = self.LEVELS[level + 1]["ang"]
            nd = rotate_about(pd, np.cross(pd, perp), rng.uniform(lo, hi) * DEG)
            if level + 1 >= 2:  # side shoots spread more horizontally
                nd = unit(nd * np.array([1, 1, 0.6]))
            rr = (r0 + (r1 - r0) * t) * rng.uniform(0.5, 0.7)
            self.grow(pts[i], nd, L * self.LEVELS[level + 1]["lf"] * (1.15 - 0.5 * t) * rng.uniform(0.8, 1.2),
                      rr, level + 1)

    # meshes ------------------------------------------------------------------
    def wood(self):
        disp = height(BARK_H, (512, 512))
        parts = []
        for pts, r0, r1, level in self.branches:
            if level == 0:
                z0 = self.root[2]
                def rf(t, r0=r0, r1=r1):
                    zz = t * 1.65
                    return (r0 + (r1 - r0) * t) * (1 + 0.55 * np.exp(-zz / 0.12))
                n = 72
            else:
                rf = lambda t, r0=r0, r1=r1: r0 + (r1 - r0) * t ** 0.8
                n = int(np.clip(r0 * 420, 6, 48))
            tile = 2 * np.pi * max(r0, 0.02) * 1.2
            parts.append(tube_blocks(pts, rf, n, tile, disp=disp, disp_k=0.35 if r0 > 0.03 else 0.0,
                                     rings_per_tile=8 if r0 > 0.03 else 4))
        V, F, UV = merge(parts)
        tex = bark_texture(round(self.haze, 2))
        return mesh(V, F, uvs=UV, texture=tex, material="matte", roughness=0.95, reflectance=0.04)

    def leaf_mesh(self, L=None):
        L = L or self.leaf_L
        rng = self.rng
        P = np.array([p for p, _ in self.spurs])
        D = np.array([d for _, d in self.spurs])
        k = self.leaves_per_spur
        ctr = self.root + [0, 0, np.percentile(P[:, 2], 40)]
        anchors = np.repeat(P, k, 0) + rng.normal(0, 0.03 * L / 0.1, (len(P) * k, 3))
        radial = unit(np.repeat(P, k, 0) - ctr)
        outs = unit(0.4 * np.repeat(D, k, 0) + 0.5 * radial + rng.normal(0, 0.8, (len(P) * k, 3)))
        if self.max_level >= 3:  # hero tree: textured leaves (veins, serrated alpha outline)
            return leaves_textured(anchors, outs, L=L * 0.9, rng=rng, nu=3, nv=6)
        # big far leaves act as mirrors for the key: keep them matte (no glints)
        return leaves(anchors, outs, L=L, rng=rng, stations=6, haze=self.haze,
                      rough=0.42 if self.max_level >= 3 else 0.9, two_sided=self.max_level >= 3)

    def apple_mesh(self, R=0.04):
        rng = self.rng
        sp = [s for s in self.spurs]
        # lower / outer spurs carry fruit
        score = np.array([-p[2] + 0.4 * np.hypot(*(p[:2] - self.root[:2])) for p, _ in sp])
        order = np.argsort(-score + rng.normal(0, 0.6, len(sp)))
        pick = [sp[i][0] for i in order[: self.n_apples]]
        parts, stems = [], []
        for p in pick:
            stem_len = rng.uniform(0.02, 0.035)
            c = p - np.array([0, 0, stem_len + R * 0.6])
            V, F, U = apple_geom(R * rng.uniform(0.85, 1.15), c, rng=rng, n=(40, 64))
            parts.append((V, F, U))
            stems.append(np.linspace(p, c + [0, 0, R * 0.55], 4))
        V, F, U = merge(parts)
        body = mesh(V, F, uvs=U, texture=apple_texture(), material="satin", roughness=0.32, reflectance=0.5)
        stem = tubes_colored(stems, 0.0025, [0.28, 0.22, 0.12])
        return m.Group(body, stem), pick

    def mobject(self, apples=True):
        parts = [self.wood(), self.leaf_mesh()]
        if apples and self.n_apples:
            a, self.apple_points = self.apple_mesh()
            parts.append(a)
        return m.Group(*parts)


def tubes_colored(paths, radius, color, n=6, material="matte", **mat):
    parts = []
    for path in paths:
        V, F, U = tube_blocks(np.asarray(path, float), lambda t: radius * np.ones_like(t), n, 10.0)
        parts.append((V, F, U))
    V, F, U = merge(parts)
    return mesh(V, F, colors=np.r_[color, 1.0], material=material, roughness=0.8, **mat)


# ── leaves: instanced apple leaves (ovate, folded, drooping, two-sided) ─────────
HAZE = np.array([0.05, 0.08, 0.16])  # night air colour that far things fade toward


@lru_cache(None)
def bark_texture(haze=0.0, gain=0.9):
    a = np.asarray(image(BARK, (1024, 1024)), float)[..., :3] / 255 * gain
    return rgba(a * (1 - haze) + HAZE * haze)


def leaves(anchors, outs, L=0.08, rng=None, stations=8, haze=0.0, rough=0.42, two_sided=True):
    rng = rng or np.random.default_rng(1)
    n = len(anchors)
    s = np.linspace(0, 1, stations)
    wprof = 0.36 * np.sin(np.pi * s ** 0.8) ** 0.9 * (1 - 0.15 * s)
    if stations >= 12:  # serrated margin, visible in close-ups
        wprof = wprof * (1 + 0.05 * (np.arange(stations) % 2))
    d = unit(outs + np.array([0, 0, -0.25]))
    up = unit(np.cross(d, np.cross([0, 0, 1.0], d)) + rng.normal(0, 0.35, (n, 3)))
    up = unit(up - (up * d).sum(1, keepdims=True) * d)
    side = np.cross(d, up)
    Ls = L * (0.75 + 0.5 * rng.random(n))[:, None]
    base = anchors + d * 0.012
    rows = []
    for t, wv in zip(s, wprof):
        cen = base + d * (Ls * t) - up * (Ls * 0.30 * t ** 2)
        fold = up * (Ls * 0.10 * wv)
        rows += [cen - side * (Ls * wv) + fold, cen, cen + side * (Ls * wv) + fold]
    k = 3 * stations
    V1 = np.stack(rows, 1)
    V2 = V1 - up[:, None] * 0.0008
    V = np.concatenate([V1, V2], 1).reshape(-1, 3)
    loc = []
    for r in range(stations - 1):
        a = r * 3
        loc += [[a, a + 3, a + 1], [a + 1, a + 3, a + 4], [a + 1, a + 4, a + 2], [a + 2, a + 4, a + 5]]
    loc = np.array(loc)
    loc = np.concatenate([loc, loc[:, ::-1] + k])
    F = (np.arange(n)[:, None, None] * 2 * k + loc[None]).reshape(-1, 3)
    hue = rng.random(n)[:, None]
    top = np.array([0.055, 0.12, 0.035]) * (1 - hue) + np.array([0.12, 0.21, 0.06]) * hue
    yellow = rng.random(n) < 0.05
    top[yellow] = [0.30, 0.30, 0.08]
    bot = top * 1.35 + np.array([0.05, 0.06, 0.04])
    rib = np.tile([0, 1, 0], stations).astype(float)[None, :, None]
    C = np.concatenate([np.broadcast_to(top[:, None], (n, k, 3)) * (1 + 0.45 * rib),
                        np.broadcast_to(bot[:, None], (n, k, 3)) * (1 + 0.25 * rib)], 1)
    C = C.reshape(-1, 3) * (1 - haze) + HAZE * haze
    if not two_sided:  # far leaves: one skin (front/back 0.8 mm apart z-fight at distance -> SSAO fireflies)
        keep = (F // k) % 2 == 0
        F = F[keep.all(1)]
    if rough >= 0.85:  # far leaves: no specular at all (one-pixel glints flicker and bloom)
        return mesh(V, F, colors=C, material="matte", roughness=1.0, reflectance=0.0)
    return mesh(V, F, colors=C, material="satin", roughness=rough, reflectance=0.35)


# ── apple ───────────────────────────────────────────────────────────────────────
@lru_cache(None)
def apple_texture(h=512, w=1024, seed=1):
    rng = np.random.default_rng(seed)
    v = np.linspace(0, 1, h)[:, None]
    base = fbm(h, w, 5, 3, seed=1)
    streak = gaussian_filter(fbm(h, w, 4, 40, seed=2), (h / 60, 0.6), mode=("nearest", "wrap"))
    streak = (streak - streak.min()) / np.ptp(streak)
    blush = np.clip(0.55 + 0.6 * (base - 0.5) + 0.5 * (streak - 0.5), 0, 1)
    ground = np.array([0.78, 0.66, 0.22])
    red_dk = np.array([0.36, 0.03, 0.035])
    red = np.array([0.62, 0.07, 0.05])
    shoulder = np.exp(-(v / 0.12) ** 2)[..., None]
    k = np.clip(blush[..., None] * (1 - 0.75 * shoulder), 0, 1)
    col = ground * (1 - k) + (red * (1 - streak[..., None] * 0.6) + red_dk * streak[..., None] * 0.6) * k
    col = col * (1 - 0.6 * shoulder) + np.array([0.42, 0.33, 0.16]) * 0.6 * shoulder
    dots = np.zeros((h, w))
    nd = 2600
    dots[(rng.random(nd) ** 1.6 * (h - 1)).astype(int), rng.integers(0, w, nd)] = 1
    dots = gaussian_filter(dots, 0.8, mode=("nearest", "wrap"))
    dots = np.clip(dots / dots.max() * 2.4, 0, 1)[..., None]
    col = col * (1 - 0.55 * dots) + np.array([0.93, 0.85, 0.55]) * 0.55 * dots
    return rgba(col)


def lathe(profile, n_phi, center=(0, 0, 0), rfun=None):
    k = len(profile)
    ph = np.linspace(0, 2 * np.pi, n_phi + 1)
    PH = np.broadcast_to(ph[None, :], (k, n_phi + 1))
    R = profile[:, 0][:, None] * np.ones_like(PH)
    if rfun is not None:
        R = R * rfun(np.linspace(0, 1, k)[:, None] * np.ones_like(PH), PH)
    V = np.stack([R * np.cos(PH), R * np.sin(PH), profile[:, 1][:, None] * np.ones_like(PH)], -1).reshape(-1, 3)
    U = np.stack([PH / (2 * np.pi), np.linspace(0, 1, k)[:, None] * np.ones_like(PH)], -1).reshape(-1, 2)
    i = (np.arange(k - 1)[:, None] * (n_phi + 1) + np.arange(n_phi)[None, :]).ravel()
    F = np.concatenate([np.stack([i, i + n_phi + 1, i + 1], 1), np.stack([i + 1, i + n_phi + 1, i + n_phi + 2], 1)])
    return V + np.asarray(center, float), F, U


def apple_geom(R=0.075, center=(0, 0, 0), rng=None, n=(72, 128)):
    th = np.linspace(0, np.pi, n[0])
    x = R * np.sin(th) * (1 + 0.10 * np.cos(th)) * (1 - 0.06 * np.cos(2 * th))
    z = R * 0.92 * np.cos(th) - R * 0.42 * np.exp(-(th / 0.42) ** 2) + R * 0.18 * np.exp(-((np.pi - th) / 0.33) ** 2)
    x[0] = x[-1] = 0
    tilt = 0.0 if rng is None else rng.uniform(0, 2 * np.pi)
    lobes = lambda s, ph: 1 + 0.035 * s ** 3 * np.cos(5 * ph + tilt) + 0.015 * np.cos(2 * ph + 0.7 + tilt)
    return lathe(np.stack([x, z], 1), n[1], center, lobes)


def apple(R=0.075, center=(0, 0, 0), n=(72, 128), roughness=0.32, reflectance=0.55):
    V, F, U = apple_geom(R, center, n=n)
    body = mesh(V, F, uvs=U, texture=apple_texture(), material="satin", roughness=roughness, reflectance=reflectance)
    c = np.asarray(center, float)
    top = c + [0, 0, R * 0.5]
    s = np.linspace(0, 1, 12)[:, None]
    path = top + np.hstack([0.012 * s ** 2, 0.004 * s, 0.045 * s])
    return m.Group(body, tubes_colored([path], 0.0028, [0.30, 0.22, 0.12], 8))


def fbm(h, w, octaves=5, base=4.0, wrap_x=True, seed=0):
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w)), 1.0, 0.0
    for o in range(octaves):
        s = max(w / (base * 2 ** o), 0.6)
        nz = gaussian_filter(r.standard_normal((h, w)), (s * h / w, s), mode=("nearest", "wrap" if wrap_x else "nearest"))
        out += amp * nz / (nz.std() + 1e-9)
        tot += amp
        amp *= 0.55
    out /= tot
    return (out - out.min()) / (np.ptp(out) + 1e-9)


# ── ground: tiled scan texture with displacement, plus grass blades near camera ─
GROUND = "textures/leafy_grass_diff_2k.jpg"
GROUND_H = "textures/leafy_grass_disp_2k.jpg"


@lru_cache(None)
def ground_texture(gain=0.42, tint=(0.80, 1.0, 0.62)):
    im = Image.open(MEDIA / GROUND).convert("RGB").resize((1024, 1024), Image.LANCZOS)
    a = np.asarray(im, float) / 255
    return rgba(gain * a ** 1.15 * np.asarray(tint))


def ground(center=(0, 0), size=(40.0, 40.0), tile=2.5, k=12, relief=0.04, hills=None, **grade):
    """Tiles share one texture (UV 0..1 each); heights from the scan's displacement plus an
    optional hills(x, y) -> z."""
    disp = height(GROUND_H, (512, 512))
    nx, ny = int(np.ceil(size[0] / tile)), int(np.ceil(size[1] / tile))
    g = np.linspace(0, 1, k)
    U, Vv = np.meshgrid(g, g)
    Vs, Fs, UVs = [], [], []
    F0 = grid_faces(k, k)[:, ::-1]
    for i in range(nx):
        for j in range(ny):
            X = center[0] - size[0] / 2 + (i + (U - 0.5) * 1.004 + 0.5) * tile  # tiles overlap a hair: no seams
            Y = center[1] - size[1] / 2 + (j + (Vv - 0.5) * 1.004 + 0.5) * tile
            Z = relief * (sample(disp, U.ravel(), 1 - Vv.ravel()).reshape(U.shape) - 0.5)
            if hills is not None:
                Z = Z + hills(X, Y)
            Fs.append(F0 + len(Vs) * k * k)
            Vs.append(np.stack([X, Y, Z], -1).reshape(-1, 3))
            UVs.append(np.stack([U, 1 - Vv], -1).reshape(-1, 2))
    tex = ground_texture(**grade)
    return mesh(np.concatenate(Vs), np.concatenate(Fs), uvs=np.concatenate(UVs), texture=tex,
                material="matte", roughness=1.0, reflectance=0.02)


def grass(center=(0, 0, 0), size=(3.0, 3.0), n=30000, h=(0.05, 0.16), keep=None, seed=7, zfun=None,
          falloff=None):
    """falloff=(eye_xy, r_full, r_zero): density thins out with distance from the eye (no hard edge)."""
    rng = np.random.default_rng(seed)
    c = np.asarray(center, float)
    P = np.column_stack([(rng.random(n) - 0.5) * size[0], (rng.random(n) - 0.5) * size[1], np.zeros(n)]) + c
    if keep is not None:
        P = P[keep(P)]
    if falloff is not None:
        e, r0, r1 = falloff
        d = np.hypot(P[:, 0] - e[0], P[:, 1] - e[1])
        # and thin toward the patch edges
        ex = np.minimum(np.abs(P[:, 0] - c[0] + size[0] / 2), np.abs(c[0] + size[0] / 2 - P[:, 0]))
        ey = np.minimum(np.abs(P[:, 1] - c[1] + size[1] / 2), np.abs(c[1] + size[1] / 2 - P[:, 1]))
        p = np.clip((r1 - d) / (r1 - r0), 0, 1) * np.clip(np.minimum(ex, ey) / 1.5, 0, 1)
        P = P[rng.random(len(P)) < p]
    if zfun is not None:
        P[:, 2] = zfun(P[:, 0], P[:, 1])
    n = len(P)
    H = h[0] + (h[1] - h[0]) * rng.random(n) ** 1.5
    W = 0.004 + 0.003 * rng.random(n)
    yaw = rng.random(n) * 2 * np.pi
    bend = (0.2 + 0.5 * rng.random(n)) * H
    side = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 1)
    lean = np.stack([-np.sin(yaw), np.cos(yaw), 0 * yaw], 1)
    Vs = []
    for t in (0, 1 / 3, 2 / 3):
        cen = P + lean * (bend * t ** 2)[:, None] + np.c_[0 * H, 0 * H, H * t]
        ww = (W * (1 - t))[:, None]
        Vs += [cen - side * ww, cen + side * ww]
    Vs.append(P + lean * bend[:, None] + np.c_[0 * H, 0 * H, H])
    V = np.stack(Vs, 1).reshape(-1, 3)
    loc = np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4], [4, 5, 6]])
    F = (np.arange(n)[:, None, None] * 7 + loc[None]).reshape(-1, 3)
    hue = rng.random(n)
    base = np.array([0.08, 0.12, 0.04])
    tipc = np.stack([0.20 + 0.15 * hue, 0.30 + 0.12 * hue, 0.09 + 0.04 * hue], 1)
    tipc[rng.random(n) < 0.12] = [0.42, 0.38, 0.20]
    tk = np.array([0, 0, 1 / 3, 1 / 3, 2 / 3, 2 / 3, 1.0])
    C = base[None, None] * (1 - tk[None, :, None]) + tipc[:, None] * tk[None, :, None]
    return mesh(V, F, colors=C.reshape(-1, 3), material="matte", roughness=0.7, reflectance=0.2)


# ── farmhouse (Woolsthorpe-like: two-storey limestone, slate roof, gable chimneys) ─
STONE = "textures/stacked_stone_wall_diff_2k.jpg"
STONE_H = "textures/stacked_stone_wall_disp_2k.jpg"
SLATE = "textures/roof_slates_02_diff_2k.jpg"
SLATE_H = "textures/roof_slates_02_disp_2k.jpg"
WOOD = "textures/wood_planks_diff_2k.jpg"


def tiled_quad(origin, eu, ev, su, sv, tile, k=10, disp=None, relief=0.0, clip=None):
    """Planar rectangle origin + a*eu + b*ev (a in 0..su, b in 0..sv, eu/ev unit), split into
    tiles with UV 0..1 each; displaced along eu x ev by the height map. clip(a, b) -> max b
    (a gable's slope): vertices above it are pulled down onto it."""
    origin, eu, ev = (np.asarray(x, float) for x in (origin, eu, ev))
    nrm = unit(np.cross(eu, ev))
    nu, nv = max(1, int(np.ceil(su / tile - 1e-6))), max(1, int(np.ceil(sv / tile - 1e-6)))
    g = np.linspace(0, 1, k)
    U, W = np.meshgrid(g, g)
    F0 = grid_faces(k, k)[:, ::-1]
    Vs, Fs, UVs, n = [], [], [], 0
    for i in range(nu):
        for j in range(nv):
            a = np.minimum((i + U) * tile, su)
            b = np.minimum((j + W) * tile, sv)
            if clip is not None:
                top = clip(a)
                if (j * tile) >= top.max():
                    continue
                b = np.minimum(b, top)
            uu, vv = a / tile - i, b / tile - j
            h = 0.0
            if disp is not None:
                h = relief * (sample(disp, uu.ravel(), 1 - vv.ravel()).reshape(uu.shape) - 0.5)
            P = origin + a[..., None] * eu + b[..., None] * ev + (h if np.isscalar(h) else h[..., None]) * nrm
            Vs.append(P.reshape(-1, 3))
            UVs.append(np.stack([uu, 1 - vv], -1).reshape(-1, 2))
            Fs.append(F0 + n)
            n += k * k
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(UVs)


def box_quads(center, size, tile, **kw):
    """Six outward tiled quads of an axis box (x, y, z sizes)."""
    c, (sx, sy, sz) = np.asarray(center, float), size
    lo = c - np.array([sx, sy, sz]) / 2
    X, Y, Z = np.eye(3)
    q = [
        (lo, X, Z, sx, sz),  # -y face (front)
        (lo + [sx, sy, 0], -X, Z, sx, sz),  # +y
        (lo + [0, sy, 0], -Y, Z, sy, sz),  # -x
        (lo + [sx, 0, 0], Y, Z, sy, sz),  # +x
        (lo + [0, 0, sz], X, Y, sx, sy),  # top
        (lo + [0, sy, 0], X, -Y, sx, sy),  # bottom
    ]
    return [tiled_quad(o, eu, ev, su, sv, tile, **kw) for o, eu, ev, su, sv in q]


def flat_box(center, size, color, material="matte", rough=0.8):
    parts = box_quads(center, size, 100.0, k=2)
    V, F, U = merge(parts)
    return mesh(V, F, colors=np.r_[color, 1.0], material=material, roughness=rough)


@lru_cache(None)
def limestone():
    """The stacked-stone scan as pale Lincolnshire limestone: desaturated, warm grey."""
    a = np.asarray(image(STONE, (1024, 1024)), float)[..., :3] / 255
    L = a.mean(-1, keepdims=True)
    a = 0.25 * a + 0.75 * L
    return rgba(np.clip(0.95 * a ** 0.9 * np.array([1.0, 0.96, 0.86]), 0, 1))


@lru_cache(None)
def graded(rel, gain=1.0, tint=(1, 1, 1), size=(1024, 1024)):
    a = np.asarray(image(rel, size), float)[..., :3] / 255
    return rgba(gain * a * np.asarray(tint))


class Farmhouse:
    """Front faces -y before `yaw` (radians) turns it about its centre; ground at center z."""

    def __init__(self, center=(0, 0, 0), yaw=0.0, w=11.0, d=6.2, h=5.6, pitch=50.0, over=0.35,
                 window_color="#FFB45E", lit_windows=(0, 1, 2, 5, 6)):
        self.c, self.yaw = np.asarray(center, float), yaw
        self.w, self.d, self.h, self.pitch, self.over = w, d, h, pitch * DEG, over
        self.window_color = window_color
        self.lit_windows = lit_windows

    def _place(self, V):
        c, s = np.cos(self.yaw), np.sin(self.yaw)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        return V @ R.T + self.c

    def mobject(self):
        w, d, h = self.w, self.d, self.h
        rise = d / 2 * np.tan(self.pitch)
        sd = height(STONE_H, (512, 512))
        X, Y, Z = np.eye(3)
        x0, y0 = -w / 2, -d / 2
        walls = [
            tiled_quad([x0, y0, 0], X, Z, w, h, 2.4, 14, sd, 0.05),
            tiled_quad([-x0, -y0, 0], -X, Z, w, h, 2.4, 14, sd, 0.05),
        ]
        gable = lambda a: h + rise * (1 - np.abs(a - d / 2) / (d / 2))
        walls.append(tiled_quad([x0, -y0, 0], -Y, Z, d, h + rise, 2.4, 14, sd, 0.05, clip=gable))
        walls.append(tiled_quad([-x0, y0, 0], Y, Z, d, h + rise, 2.4, 14, sd, 0.05, clip=gable))
        # chimneys on both gables
        for sx in (-1, 1):
            walls += box_quads([sx * (w / 2 - 0.45), 0, h + rise + 0.2], (0.9, 1.1, 2.6), 1.2, k=8,
                               disp=sd, relief=0.03)
        V, F, U = merge(walls)
        stone = mesh(self._place(V), F, uvs=U, texture=limestone(),
                     material="matte", roughness=0.95, reflectance=0.04)
        # roof: two slate slopes with overhang + a ridge
        slh = height(SLATE_H, (512, 512))
        L = np.hypot(d / 2, rise) + self.over
        roofs = []
        for side in (-1, 1):
            eu = X if side < 0 else -X
            down = unit([0, side * d / 2, -rise])
            ridge = np.array([(-w / 2 - self.over) if side < 0 else (w / 2 + self.over), 0, h + rise + 0.12])
            roofs.append(tiled_quad(ridge, eu, down, w + 2 * self.over, L, 2.6, 12, slh, 0.06))
        V, F, U = merge(roofs)
        # face outward/up: the quads above run eu x down; flip where that points into the house
        nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        F = np.where((nrm[:, 2] < 0)[:, None], F[:, ::-1], F)
        slate = mesh(self._place(V), F, uvs=U, texture=graded(SLATE, 0.30, (0.85, 0.92, 1.0)),
                     material="matte", roughness=0.75, reflectance=0.12)
        # roof thickness (eaves / verges) and ridge cap as dark boxes
        parts = [stone, slate]
        parts.append(self._box([0, 0, h + rise + 0.16], (w + 2 * self.over, 0.22, 0.14), [0.10, 0.10, 0.11]))
        # verge/eave thickness under each slope edge
        for side in (-1, 1):
            parts.append(self._box([0, side * (d / 2 + self.over * 0.6), h - self.over * np.tan(self.pitch) * 0.6 + 0.05],
                                   (w + 2 * self.over, 0.12, 0.16), [0.07, 0.07, 0.08]))
        # windows: 2 storeys x 4 on the front, door in the middle
        xs = np.array([-3.9, -1.6, 1.6, 3.9])
        k = 0
        for row, zc in enumerate([1.45, 3.9]):
            for xc in xs:
                parts += self._window([xc, y0 - 0.035, zc], lit=k in self.lit_windows)
                k += 1
        parts += self._door([0, y0 - 0.035, 1.1])
        return m.Group(*parts)

    def _box(self, center, size, color, rough=0.8):
        V, F, U = merge(box_quads(center, size, 100.0, k=2))
        return mesh(self._place(V), F, colors=np.r_[color, 1.0], material="matte", roughness=rough)

    def _window(self, c, lit=True, ww=0.95, wh=1.35):
        c = np.asarray(c, float)
        stone = [0.40, 0.38, 0.33]
        f = 0.14  # surround width
        out = [
            self._box(c + [0, -0.05, wh / 2 + f / 2], (ww + 2 * f, 0.12, f), stone),  # lintel
            self._box(c + [0, -0.07, -wh / 2 - f / 2], (ww + 2 * f + 0.1, 0.16, f), stone),  # sill
            self._box(c + [-ww / 2 - f / 2, -0.04, 0], (f, 0.10, wh), stone),
            self._box(c + [ww / 2 + f / 2, -0.04, 0], (f, 0.10, wh), stone),
        ]
        glass = [1.0, 0.70, 0.36] if lit else [0.03, 0.035, 0.05]
        V, F, U = merge(box_quads(c + [0, -0.01, 0], (ww, 0.02, wh), 100.0, k=2))
        out.append(mesh(self._place(V), F, colors=np.r_[glass, 1.0], lit=not lit,
                        material="glass" if not lit else None))
        wood = [0.09, 0.07, 0.05]
        out.append(self._box(c + [0, -0.03, 0], (0.05, 0.04, wh), wood))
        out.append(self._box(c + [0, -0.03, 0.1], (ww, 0.04, 0.05), wood))
        return out

    def _door(self, c, dw=1.1, dh=2.2):
        c = np.asarray(c, float)
        stone = [0.40, 0.38, 0.33]
        V, F, U = tiled_quad(c + [-dw / 2, -0.03, -dh / 2], [1, 0, 0], [0, 0, 1], dw, dh, 2.2, 6)
        door = mesh(self._place(V), F, uvs=U, texture=graded(WOOD, 0.35, (0.9, 0.75, 0.6)),
                    material="matte", roughness=0.8, reflectance=0.05)
        return [door,
                self._box(c + [0, -0.06, dh / 2 + 0.1], (dw + 0.4, 0.14, 0.2), stone),
                self._box(c + [-dw / 2 - 0.1, -0.05, 0], (0.2, 0.12, dh), stone),
                self._box(c + [dw / 2 + 0.1, -0.05, 0], (0.2, 0.12, dh), stone)]

    def window_points(self):
        """World points just in front of the lit windows (for warm PointLights)."""
        xs = [-3.9, -1.6, 1.6, 3.9]
        pts = [[x, -self.d / 2 - 0.6, z] for z in (1.45, 3.9) for x in xs]
        return self._place(np.array(pts, float))[list(self.lit_windows)]


# ── space: Earth (Blue Marble + clouds), mountain, cannon, smoke ───────────────
def orient(V, axis_from=(0, 0, 1), axis_to=(1, 0, 0)):
    a, b = unit(axis_from), unit(axis_to)
    v = np.cross(a, b)
    c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return V if c > 0 else V * np.array([1, 1, -1])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    R = np.eye(3) + K + K @ K / (1 + c)
    return V @ R.T


@disk_cached("clouds_v4")
def cloud_alpha(w=2048, h=1024, seed=8, cover=0.6):
    """Swirled cloud cover (RGBA, white with alpha): fbm with domain warp, banded by latitude."""
    rng = np.random.default_rng(seed)
    base = fbm(h, w, 7, 6, seed=seed)
    wx = (fbm(h, w, 3, 2, seed=seed + 1) - 0.5) * 60
    wy = (fbm(h, w, 3, 2, seed=seed + 2) - 0.5) * 30
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    a = map_coordinates(base, [np.clip(yy + wy, 0, h - 1), (xx + wx) % w], order=1, mode="wrap")
    fine = fbm(h, w, 4, 48, seed=seed + 3)
    a = 0.6 * a + 0.4 * fine
    lat = np.linspace(90, -90, h)[:, None]
    belt = 0.55 + 0.35 * np.cos(np.radians(lat) * 6) ** 2 - 0.25 * np.exp(-((np.abs(lat) - 25) / 10) ** 2)
    a = (a - a.mean()) / a.std()
    alpha = np.clip((a + 1.2 * (belt - 0.6) + (cover - 0.6) * 2) * 0.8, 0, 1) ** 0.9
    out = np.dstack([np.full((h, w, 3), 1.0), alpha * 0.92])
    return rgba(out)


def globe(center, r, texture, n=(160, 320), lon0=0.0, material=None, lit=True, opacity=1.0):
    D, UV, F = sphere_grid(*n)
    c, s = np.cos(lon0 * DEG), np.sin(lon0 * DEG)
    D = D @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]).T
    mob = mesh(np.asarray(center, float) + r * D, F, uvs=UV, texture=texture, lit=lit,
               material=None if material is None else "matte", **(material or {}))
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def earth(center=(0, 0, 0), R=1.6, lon0=-20.0, clouds=True):
    g = m.Group(globe(center, R, earth_texture(), lon0=lon0,
                      material=dict(roughness=0.55, reflectance=0.35)))
    if clouds:
        g.add(globe(center, R * 1.01, cloud_alpha(), n=(120, 240), lon0=lon0 + 37,
                    material=dict(roughness=0.95, reflectance=0.2)))
    return g


ROCK = "textures/rock_face_03_diff_2k.jpg"
ROCK_H = "textures/rock_face_03_disp_2k.jpg"
SNOW = "textures/snow_02_diff_2k.jpg"


@disk_cached("mountain_v5")
def mountain_texture(snow_r=0.24, size=2048, reps=5):
    """Top-down texture for the mountain (UV = plan position): rock scan, snow above."""
    rock = np.asarray(image(ROCK, (size // reps, size // reps)), float)[..., :3] / 255
    rock = np.tile(rock, (reps + 1, reps + 1, 1))[:size, :size]
    L = rock.mean(-1, keepdims=True)
    rock = (0.3 * rock + 0.7 * L) * np.array([0.92, 0.93, 0.96])  # grey granite, not sandstone
    snow = np.asarray(image(SNOW, (size // 2, size // 2)), float)[..., :3] / 255
    snow = np.tile(snow, (2, 2, 1))
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r = np.hypot(xx, yy)
    n = fbm(size // 4, size // 4, 4, 6, wrap_x=False, seed=44)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((size, size)), float) / 255
    s = np.clip((snow_r + 0.25 * (n - 0.5) - r) / 0.04, 0, 1)[..., None]
    rock = np.clip((rock - 0.45) * 1.5 + 0.45, 0, 1) * 0.5  # dark granite, more contrast
    out = rock * (1 - s) + snow * 0.78 * s
    # the foot fades into the Arctic ice the mountain stands on (no cut edge against the globe)
    foot = np.clip((r - 0.62 + 0.15 * (n - 0.5)) / 0.3, 0, 1)[..., None]
    out = out * (1 - foot) + snow * 0.85 * foot
    return rgba(out)


def mountain(center=(0, 0, 0), R=1.6, h=0.45, base=0.55, n=(260, 300), seed=4, snow_r=0.24):
    """Newton's mountain on the Earth's north pole (+z): a ridged rock massif with a snow cap
    and a small flat summit for the cannon. Plan-projected rock texture + displacement."""
    nr, na = n
    rr = np.linspace(0, 1, nr) ** 1.3
    aa = np.linspace(0, 2 * np.pi, na + 1)
    RR, AA = np.meshgrid(rr, aa, indexing="ij")
    X, Y = RR * np.cos(AA), RR * np.sin(AA)
    # ridged multifractal height field in plan (sharp crests, gullies between)
    k = 384
    ridged = 0.0
    for o, (b, amp) in enumerate([(10.0, 0.5), (20.0, 0.3), (40.0, 0.2)]):
        nz = fbm(k, k, 2, b, wrap_x=False, seed=seed + o)
        ridged = ridged + amp * (1 - np.abs(2 * nz - 1)) ** 3  # sharp crests, wide gullies
    ridged = (ridged - ridged.min()) / np.ptp(ridged)
    iso = sample(ridged, (X.ravel() + 1) / 2, (Y.ravel() + 1) / 2).reshape(X.shape)
    # spurs radiating from the summit: noise stretched along r, wrapping around
    rad = 0.0
    r_ = np.random.default_rng(seed + 9)
    for sa, sr, amp in [(na / 26, nr / 5, 0.6), (na / 70, nr / 10, 0.4)]:
        nz = gaussian_filter(r_.standard_normal((nr, na + 1)), (sr, sa), mode=("nearest", "wrap"))
        nz = (nz - nz.min()) / np.ptp(nz)
        rad = rad + amp * (1 - np.abs(2 * nz - 1)) ** 2.5
    rad = (rad - rad.min()) / np.ptp(rad)
    rg = 0.6 * rad + 0.4 * iso
    disp = height(ROCK_H, (512, 512))
    d = sample(disp, ((X.ravel() + 1) * 3.0) % 1, ((Y.ravel() + 1) * 3.0) % 1).reshape(X.shape) - 0.5
    ledge = 0.13  # flat rocky ledge (plan radius) the cannon stands on
    s = np.clip((RR - ledge) / (1 - ledge), 0, 1)
    s = np.where(s < 0.08, s * s / 0.16, s - 0.04)  # round the ledge's edge
    prof = np.clip(1 - s, 0, 1) ** 2.0  # concave: steep below the summit, a long gentle foot
    H = h * prof * (1 + 1.3 * (rg - 0.5) * np.sqrt(s)) + 0.07 * d * (1 - s) * np.sqrt(s) + 0.004 * d
    H = H - 0.05 * RR ** 3  # sink the foot into the globe
    ang = RR * base / R
    z = R + H - 0.01
    V = np.stack([np.sin(ang) * np.cos(AA) * z, np.sin(ang) * np.sin(AA) * z, np.cos(ang) * z], -1).reshape(-1, 3)
    UV = np.stack([(X.ravel() + 1) / 2, 1 - (Y.ravel() + 1) / 2], 1)
    F = grid_faces(nr, na + 1)  # rows outward x columns around = up: already outward
    return mesh(V + np.asarray(center, float), F, uvs=UV, texture=mountain_texture(snow_r=snow_r), material="matte",
                roughness=0.92, reflectance=0.06)


def summit(center=(0, 0, 0), R=1.6, h=0.45):
    return np.asarray(center, float) + np.array([0, 0, R + h - 0.01])


# ── cannon: cast-iron barrel on a wooden field carriage (built in metres) ─────
IRON = dict(metallic=0.55, roughness=0.42, reflectance=0.5)


def _barrel_profile():
    # (radius, x) from the breech (x=0) to the muzzle (x=2.2), in metres
    pts = [(0.0, -0.20), (0.06, -0.19), (0.08, -0.14), (0.05, -0.10), (0.07, -0.06), (0.20, -0.02),
           (0.22, 0.0), (0.23, 0.05), (0.21, 0.08), (0.20, 0.55), (0.215, 0.58), (0.215, 0.64), (0.19, 0.67),
           (0.175, 0.95), (0.19, 0.98), (0.19, 1.02), (0.165, 1.05), (0.15, 1.85), (0.165, 1.98),
           (0.18, 2.12), (0.175, 2.18), (0.16, 2.2), (0.075, 2.2), (0.075, 2.1)]
    return np.array(pts, float)


def cannon(origin=(0, 0, 0), yaw=0.0, scale=1.0, elevation=0.0, recoil=0.0):
    """Field gun: barrel axis along +x (rotated by yaw) at ~1.1 m. Returns (group, muzzle point,
    barrel direction). Wheels 1.3 m, spoked; carriage cheeks of wood-plank scan; iron tyres."""
    O = np.asarray(origin, float)
    cy, sy = np.cos(yaw), np.sin(yaw)
    Rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    place = lambda V: (np.asarray(V) * scale - [recoil, 0, 0]) @ Rz.T + O
    parts = []
    axle_h, wr = 0.68, 0.66
    piv = np.array([-0.25, 0, axle_h + 0.32])  # trunnion axis
    ce, se = np.cos(elevation), np.sin(elevation)
    Ry = np.array([[ce, 0, -se], [0, 1, 0], [se, 0, ce]])
    # barrel (lathe about z, then laid along x, raised to the trunnions)
    prof = _barrel_profile()
    prof = np.stack([prof[:, 0], prof[:, 1] - 0.62], 1)  # trunnions ~0.62 m from the breech
    V, F, _ = lathe(prof[::-1], 64)  # top-down profile: outward faces
    V = orient(V, (0, 0, 1), (1, 0, 0)) @ Ry.T + piv
    nz = fbm(64, 128, 4, 8, seed=12)
    col = np.array([0.10, 0.10, 0.11]) * (0.8 + 0.4 * sample(nz, np.arange(len(V)) % 65 / 65, (np.arange(len(V)) // 65) / max(1, len(V) // 65)))[:, None]
    parts.append(mesh(place(V), F, colors=col, material="brushed", **IRON))
    # bore: dark disc inside the muzzle
    for side in (-1, 1):  # trunnions
        Vt, Ft, Ut = tube_blocks(np.array([piv + [0, side * 0.2, 0], piv + [0, side * 0.33, 0]]), lambda t: 0.06 + 0 * t, 20, 10.0)
        parts.append(mesh(place(Vt), Ft, colors=[0.1, 0.1, 0.11], material="brushed", **IRON))
    muzzle = piv + Ry @ np.array([2.2 - 0.62, 0, 0])
    Vb, Fb, _ = tube_blocks(np.array([muzzle - Ry @ [0.25, 0, 0], muzzle + Ry @ [0.005, 0, 0]]), lambda t: 0.074 + 0 * t, 24, 10.0)
    parts.append(mesh(place(Vb), Fb[:, ::-1], colors=[0.01, 0.01, 0.01], material="matte", roughness=1.0))
    # carriage cheeks (wood-plank scan), trail, axle-tree
    wood_tex = graded(WOOD, 0.32, (0.85, 0.72, 0.60))  # weathered oak
    cheeks = []
    for side in (-1, 1):
        cheeks += box_quads([-0.55, side * 0.27, axle_h + 0.05], (1.5, 0.09, 0.42), 1.5, k=4)
    cheeks += box_quads([-1.55, 0, 0.32], (1.7, 0.36, 0.16), 1.7, k=4)  # trail beam to the ground
    cheeks += box_quads([0, 0, axle_h], (0.18, 1.1, 0.16), 1.1, k=4)  # axle-tree
    V, F, U = merge(cheeks)
    # tilt the trail: rotate trail verts (x < -0.8) down toward the ground
    trail = V[:, 0] < -0.75
    V[trail, 2] -= (np.abs(V[trail, 0]) - 0.75) * 0.28
    parts.append(mesh(place(V), F, uvs=U, texture=wood_tex, material="matte", roughness=0.8, reflectance=0.05))
    # iron straps on the cheeks
    for side in (-1, 1):
        for x in (-0.15, -0.75):
            parts.append(mesh(*[place(merge(box_quads([x, side * 0.325, axle_h + 0.05], (0.05, 0.012, 0.44), 10.0, k=2))[0])],
                              merge(box_quads([x, side * 0.325, axle_h + 0.05], (0.05, 0.012, 0.44), 10.0, k=2))[1],
                              colors=[0.07, 0.07, 0.075], material="brushed", **IRON))
    # wheels: hub, 12 spokes, felloe (wood), tyre (iron)
    for side in (-1, 1):
        c = np.array([0, side * 0.58, axle_h])
        ph = np.linspace(0, 2 * np.pi, 97)
        ring = lambda r: c + np.stack([np.cos(ph) * r, 0 * ph, np.sin(ph) * r], 1)
        Vf, Ff, Uf = tube_blocks(ring(wr - 0.05), lambda t: 0.045 + 0 * t, 12, 0.6)
        parts.append(mesh(place(Vf), Ff, uvs=Uf, texture=wood_tex, material="matte", roughness=0.8, reflectance=0.05))
        Vy, Fy, _ = tube_blocks(ring(wr - 0.005), lambda t: 0.022 + 0 * t, 10, 10.0)
        parts.append(mesh(place(Vy), Fy, colors=[0.06, 0.06, 0.065], material="brushed", **IRON))
        hub = np.array([c - [0, 0.12, 0], c + [0, 0.12, 0]])
        Vh, Fh, Uh = tube_blocks(hub, lambda t: 0.11 - 0.03 * np.abs(t - 0.5) * 2, 20, 0.7)
        parts.append(mesh(place(Vh), Fh, uvs=Uh, texture=wood_tex, material="matte", roughness=0.8, reflectance=0.05))
        sp = []
        for k in range(12):
            a = k * 2 * np.pi / 12
            d = np.array([np.cos(a), 0, np.sin(a)])
            sp.append(tube_blocks(np.array([c + d * 0.09, c + d * (wr - 0.08)]),
                                  lambda t: 0.028 - 0.01 * t, 8, 0.7))
        V, F, U = merge(sp)
        parts.append(mesh(place(V), F, uvs=U, texture=wood_tex, material="matte", roughness=0.8, reflectance=0.05))
    direction = Rz @ (Ry @ np.array([1.0, 0, 0]))
    return m.Group(*parts), place(muzzle[None])[0], direction


# ── soft sprites (smoke, flash): camera-facing textured quads ────────────────
@lru_cache(None)
def puff_texture(seed=0, size=256, color=(0.62, 0.62, 0.64)):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r = np.hypot(xx, yy)
    n = fbm(size, size, 5, 3, wrap_x=False, seed=seed)
    a = np.clip(1 - r / (0.75 + 0.35 * (n - 0.5)), 0, 1) ** 1.6 * (0.55 + 0.6 * n)
    shade = np.clip(0.75 + 0.35 * (-yy) + 0.25 * (n - 0.5), 0, 1.2)[..., None]  # lit from above
    return rgba(np.dstack([np.asarray(color) * shade, np.clip(a, 0, 1)]))


@lru_cache(None)
def flash_texture(size=256, seed=3):
    rng = np.random.default_rng(seed)
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r, th = np.hypot(xx, yy), np.arctan2(yy, xx)
    rays = sum(np.exp(-((np.angle(np.exp(1j * (th - rng.uniform(-0.7, 0.7)))) / rng.uniform(0.05, 0.14)) ** 2))
               * rng.uniform(0.5, 1.0) for _ in range(9))
    core = np.exp(-(r / 0.16) ** 2)
    glow = np.exp(-(r / 0.45) ** 2) * 0.5
    a = np.clip(core + glow * 0.6 + rays * np.exp(-r / 0.45) * (xx > -0.1) * 0.9, 0, 1)
    a = a * np.clip((1 - r) / 0.25, 0, 1)  # fade before the quad's edge
    col = np.array([1.0, 0.93, 0.75]) * core[..., None] + np.array([1.0, 0.55, 0.18]) * (1 - core[..., None])
    return rgba(np.dstack([col, a]))


@lru_cache(None)
def burst_texture(size=256):
    """A short muzzle flash: soft orange-white core, no rays (not a lens-flare star)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r = np.hypot(xx * 0.8, yy)
    core = np.exp(-(r / 0.14) ** 2)
    a = np.clip(core + 0.45 * np.exp(-(r / 0.38) ** 2), 0, 1) * np.clip((1 - r) / 0.3, 0, 1)
    col = np.array([1.0, 0.85, 0.6]) * core[..., None] + np.array([0.95, 0.45, 0.12]) * (1 - core[..., None])
    return rgba(np.dstack([col, a]))


@lru_cache(None)
def halo_texture(r_limb=0.8, width=0.035, color=(0.45, 0.68, 1.0), size=1024):
    """Soft atmosphere: a glow that fades out from the limb (radius r_limb of the quad's half
    width) with an exponential falloff; zero inside (the globe hides it there anyway)."""
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r = np.hypot(xx, yy)
    d = r - r_limb
    a = np.where(d > 0, np.exp(-d / width), np.exp(d / (width * 0.4))) * 0.75
    a = a * np.clip((1 - r) / 0.05, 0, 1)
    return rgba(np.dstack([np.broadcast_to(color, r.shape + (3,)), a]))


def sprite(center, size, texture, view_dir, up=(0, 0, 1), opacity=1.0, roll=0.0):
    d = unit(view_dir)
    u = unit(np.cross(up, d)) if abs(float(unit(up) @ d)) < 0.99 else unit(np.cross([1, 0, 0], d))
    v = np.cross(d, u)
    cr, sr = np.cos(roll), np.sin(roll)
    u, v = cr * u + sr * v, -sr * u + cr * v
    c = np.asarray(center, float)
    V = np.array([c - size * (u + v) / 2, c + size * (u - v) / 2, c + size * (u + v) / 2, c + size * (v - u) / 2])
    UV = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)
    F = np.array([[0, 1, 2], [0, 2, 3]])
    mob = mesh(V, F, uvs=UV, texture=texture, lit=False)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def smoke(muzzle, direction, view_dir, n=12, scale=1.0, seed=3, age=1.0):
    """A cloud of soft puffs pushed out of the muzzle and drifting up."""
    rng = np.random.default_rng(seed)
    d = unit(direction)
    out = []
    for k in range(n):
        t = rng.uniform(0, 1) * age
        c = np.asarray(muzzle) + d * (0.2 + 2.2 * t) * scale + rng.normal(0, 0.25 * t + 0.05, 3) * scale \
            + np.array([0, 0, 0.6 * t * t]) * scale
        out.append(sprite(c, (0.5 + 1.6 * t) * scale, puff_texture(seed=k % 6), view_dir,
                          opacity=0.85 * (1 - 0.5 * t), roll=rng.uniform(0, 6.28)))
    return m.Group(*out)


@disk_cached("stars_v1")
def star_texture(w=4096, h=2048, n=14000, seed=5):
    """Equirectangular star field: point stars (power-law brightness, colour by temperature) and
    a faint dusty Milky Way band."""
    rng = np.random.default_rng(seed)
    img = np.zeros((h, w, 3))
    u = rng.random(n)
    zz = rng.uniform(-1, 1, n)  # uniform on the sphere
    v = np.arccos(zz) / np.pi
    x, y = (u * w).astype(int) % w, np.clip((v * h).astype(int), 0, h - 1)
    b = rng.pareto(2.2, n) * 0.08 + 0.02
    t = rng.random(n)
    col = np.where(t[:, None] < 0.15, [1.0, 0.82, 0.62], np.where(t[:, None] > 0.8, [0.72, 0.82, 1.0], [1, 1, 1]))
    np.add.at(img, (y, x), col * b[:, None])
    img = gaussian_filter(img, (0.6, 0.6, 0)) * 3.0
    # Milky Way: a tilted great-circle band with dust lanes
    yy, xx = np.mgrid[0:h, 0:w]
    lon, lat = (xx / w) * 2 * np.pi, (0.5 - yy / h) * np.pi
    D = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    ax = unit(np.array([0.35, -0.45, 0.82]))
    band = np.exp(-((D @ ax) / 0.16) ** 2)
    neb = fbm(h // 4, w // 4, 6, 6, seed=9)
    neb = np.asarray(Image.fromarray((neb * 255).astype(np.uint8)).resize((w, h)), float) / 255
    dust = np.clip((fbm(h // 4, w // 4, 5, 10, seed=10) - 0.45) * 3, 0, 1)
    dust = np.asarray(Image.fromarray((dust * 255).astype(np.uint8)).resize((w, h)), float) / 255
    glow = band * (0.4 + 0.8 * neb) * (1 - 0.7 * dust)
    img += glow[..., None] * np.array([0.055, 0.052, 0.065])
    img += np.array([0.004, 0.005, 0.010])
    return rgba(np.clip(img, 0, 1))


def star_dome(radius=220.0, center=(0, 0, 0), n=(96, 192)):
    D, UV, F = sphere_grid(*n)
    return mesh(np.asarray(center, float) + D * radius, F[:, ::-1], uvs=UV, texture=star_texture(), lit=False)


@disk_cached("starcard_v2")
def star_card_texture(size=2048, n=2600, seed=6, alpha=False):
    rng = np.random.default_rng(seed)
    img = np.zeros((size, size, 3))
    x, y = rng.integers(0, size, n), rng.integers(0, size, n)
    b = rng.pareto(2.0, n) * 0.25 + 0.05
    t = rng.random(n)
    col = np.where(t[:, None] < 0.15, [1.0, 0.82, 0.62], np.where(t[:, None] > 0.8, [0.72, 0.82, 1.0], [1, 1, 1]))
    np.add.at(img, (y, x), col * b[:, None])
    img = gaussian_filter(img, (0.7, 0.7, 0)) * 4.0
    if alpha:  # stars only, the sky behind shows through
        a = np.clip(img.max(-1) * 2.5, 0, 1)
        return rgba(np.dstack([np.clip(img / np.maximum(img.max(-1, keepdims=True), 1e-6), 0, 1), a]))
    return rgba(np.clip(img, 0, 1))


def star_card(center, toward, size, alpha=False):
    """A flat star backdrop for telephoto shots (the dome's texels blur when magnified):
    a square of `size` at `center`, facing the point `toward`."""
    d = unit(np.asarray(toward, float) - np.asarray(center, float))
    return sprite(center, size, star_card_texture(alpha=alpha), d)


# ── close-up leaves: textured, alpha-cut serrated outline, veins, backlit rim ──
@disk_cached("leaftex_v2")
def leaf_texture(w=256, h=512, back=False, seed=21):
    """Apple leaf, u across (0..1, midrib at 0.5), v along (0 = petiole, 1 = tip). RGBA: alpha
    is the serrated ovate outline; colour has a midrib, curved lateral veins, a paler margin."""
    rng = np.random.default_rng(seed)
    v = (np.arange(h) + 0.5)[:, None] / h
    u = (np.arange(w) + 0.5)[None, :] / w
    x = (u - 0.5) * 2  # -1..1 across
    half = np.sin(np.pi * v ** 0.8) ** 0.9 * (1 - 0.15 * v)  # 0..~1 half-width profile
    half = half / half.max()
    teeth = 0.035 * np.abs(((v * 46) % 1.0) - 0.5) * 2  # saw-tooth margin
    r = np.abs(x) / np.maximum(half - teeth, 1e-3)
    alpha = np.clip((1 - r) * 40, 0, 1)
    # veins
    mid = np.exp(-(x / 0.035) ** 2)
    ang = 0.55  # lateral veins sweep toward the tip
    phase = (v - np.abs(x) * ang) * 11
    lat = np.exp(-(((phase % 1.0) - 0.5) / 0.07) ** 2) * (np.abs(x) < half * 0.92) * (v > 0.06) * (v < 0.92)
    n = fbm(h, w, 5, 6, wrap_x=False, seed=seed)
    if back:
        base = np.array([0.17, 0.24, 0.11])
    else:
        base = np.array([0.10, 0.20, 0.06]) * (0.85 + 0.3 * n[..., None])
    col = base * (1 - 0.25 * np.abs(x)[..., None] ** 2)
    col = col + np.array([0.20, 0.22, 0.10]) * (0.9 * mid + 0.45 * lat)[..., None]  # pale veins
    margin = np.clip(1 - (1 - r) * 12, 0, 1) * alpha
    col = col + np.array([0.05, 0.07, 0.02]) * margin[..., None]  # light through the edge
    return rgba(np.dstack([np.clip(col, 0, 1), alpha]))


def leaves_textured(anchors, outs, L=0.09, rng=None, nu=7, nv=14):
    """Close-up leaves: each a curved, folded, drooping grid with the leaf texture (front and a
    paler back as two meshes). Returns a Group."""
    rng = rng or np.random.default_rng(1)
    n = len(anchors)
    d = unit(np.asarray(outs) + np.array([0, 0, -0.25]))
    up = unit(np.cross(d, np.cross([0, 0, 1.0], d)) + rng.normal(0, 0.35, (n, 3)))
    up = unit(up - (up * d).sum(1, keepdims=True) * d)
    side = np.cross(d, up)
    Ls = L * (0.8 + 0.4 * rng.random(n))[:, None, None]
    W = 0.40  # half-width / length
    s = np.linspace(0, 1, nv)[:, None]  # along
    xx = np.linspace(-1, 1, nu)[None, :]  # across
    L4, s4, x4 = Ls[..., None], s[None, :, :, None], xx[None, :, :, None]  # (n|1, nv|1, nu|1, 1)
    vd, vu, vs = d[:, None, None], up[:, None, None], side[:, None, None]  # (n, 1, 1, 3)
    base = np.asarray(anchors)[:, None, None] + vd * 0.012
    along = vd * (L4 * s4) - vu * (L4 * 0.28 * s4 ** 2)
    across = vs * (L4 * W * x4)
    fold = vu * (L4 * 0.12 * np.abs(x4))  # V-fold up from the midrib
    curl = -vu * (L4 * 0.05 * x4 ** 2 * s4)
    P_ = (base + along + across + fold + curl)  # (n, nv, nu, 3)
    uv = np.stack([np.broadcast_to((xx + 1) / 2, (nv, nu)), np.broadcast_to(s, (nv, nu))], -1).reshape(-1, 2)
    Fg = grid_faces(nv, nu)
    Vs, Fs, Us = [], [], []
    for i in range(n):
        Vs.append(P_[i].reshape(-1, 3)); Fs.append(Fg + i * nv * nu); Us.append(uv)
    V, F, U = np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Us)
    off = np.repeat(up, nv * nu, 0) * 0.0006
    front = mesh(V, F, uvs=U, texture=leaf_texture(), material="satin", roughness=0.45, reflectance=0.35)
    backm = mesh(V - off, F[:, ::-1], uvs=U, texture=leaf_texture(back=True), material="satin", roughness=0.6,
                 reflectance=0.3)
    return m.Group(front, backm)


# ── abstract marks (Gate C round 5): dotted paths, dimension lines, soft atmosphere ──
def rgb3(color):
    return np.asarray(m.ManimColor(color).to_rgb() if isinstance(color, str) else color, float)[:3]


def dot_points(pts, gap, start=0.0, upto=None):
    """Evenly spaced points along polyline `pts` (arc length start, start+gap, ... < upto)."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    at = np.arange(start, s[-1] + 1e-9 if upto is None else min(upto, s[-1] + 1e-9), gap)
    return np.stack([np.interp(at, s, pts[:, i]) for i in range(3)], 1).reshape(-1, 3)


def dots(C, r, color, opacity=1.0):
    """Small flat-colour (unlit) spheres of radius r at points C: one mesh."""
    C = np.asarray(C, float).reshape(-1, 3)
    if not len(C):
        return m.Group()
    D, UV, F = sphere_grid(8, 14)
    V = (C[:, None, :] + D[None] * r).reshape(-1, 3)
    FF = (F[None] + (np.arange(len(C)) * len(D))[:, None, None]).reshape(-1, 3)
    mob = mesh(V, FF, colors=np.r_[rgb3(color), 1.0], lit=False)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def dotted(pts, r, color, gap, start=0.0, upto=None, opacity=1.0):
    """A thin dotted path: evenly spaced small dots of one size, flat colour (an abstract line,
    not a lit tube)."""
    return dots(dot_points(pts, gap, start, upto), r, color, opacity)


def dim_line(a, b, tick, r, color=(0.92, 0.66, 0.20), opacity=1.0):
    """A thin dimension line a-b with short end ticks along `tick` (a half-length vector)."""
    a, b, tick = (np.asarray(v, float) for v in (a, b, tick))
    parts = [tube_blocks(np.array([a, b]), lambda t: r + 0 * t, 10, 100.0)]
    for p in (a, b):
        parts.append(tube_blocks(np.array([p - tick, p + tick]), lambda t: r + 0 * t, 10, 100.0))
    V, F, U = merge(parts)
    mob = mesh(V, F, colors=np.r_[rgb3(color), 1.0], lit=False)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def cone_head(tip, direction, length, radius, color, opacity=1.0, n=20):
    """A small solid unlit cone (arrow head) with its tip at `tip`, pointing along `direction`."""
    d = unit(direction)
    u = unit(np.cross(d, [0.31, 0.17, 0.93]))
    v = np.cross(d, u)
    base = np.asarray(tip, float) - d * length
    aa = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = base + radius * (np.cos(aa)[:, None] * u + np.sin(aa)[:, None] * v)
    V = np.vstack([ring, tip, base])
    F = [[k, (k + 1) % n, n] for k in range(n)] + [[(k + 1) % n, k, n + 1] for k in range(n)]
    mob = mesh(V, np.array(F), colors=np.r_[rgb3(color), 1.0], lit=False)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def atmosphere(center, R, toward_cam, opacity=1.0):
    """Soft atmosphere: a camera-facing glow quad centred just behind the globe, fading out
    from the limb (no hard ring)."""
    return sprite(np.asarray(center, float) - unit(toward_cam) * 0.05, 2 * R / 0.8, halo_texture(), toward_cam,
                  opacity=opacity)


def iron_ball(c, r, n=(48, 96)):
    """One solid cast-iron ball (dark, with a lit sheen so it reads against space)."""
    D, UV, F = sphere_grid(*n)
    return mesh(np.asarray(c) + D * r, F, colors=[0.20, 0.20, 0.21], material="satin", roughness=0.32, reflectance=0.7)


def throw_path(v_frac, start, R=1.6, turns=1.0, n=1400):
    """Cannonball path from `start` fired along +x at v_frac x circular speed (GM = 1),
    stopped where it meets the ground (radius R) or after `turns` revolutions."""
    p = np.asarray(start, float).copy()
    r0 = np.linalg.norm(p)
    v = v_frac * np.sqrt(1.0 / r0) * np.array([1.0, 0, 0])
    T = 2 * np.pi * np.sqrt(r0 ** 3)
    dt = T * turns / n
    pts, ang = [p.copy()], 0.0
    for _ in range(n):
        v = v + (-p / np.linalg.norm(p) ** 3) * dt * 0.5
        q = p + v * dt
        v = v + (-q / np.linalg.norm(q) ** 3) * dt * 0.5
        ang += np.arccos(np.clip(p @ q / np.linalg.norm(p) / np.linalg.norm(q), -1, 1))
        p = q
        if np.linalg.norm(p) < R * 1.003:
            pts.append(p / np.linalg.norm(p) * R * 1.003)
            break
        pts.append(p.copy())
        if ang >= 2 * np.pi * turns:
            break
    return np.array(pts)
