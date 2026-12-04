"""The lake set for the analogy "paddle a boat: push water backward, the water pushes you forward".

    import lake
    lake.setup(scene)                       # camera + lights (static camera)
    L = lake.build(0.25)                    # static parts built once, posed at s
    scene.add(*L.mobjects())
    L.pose(0.60)                            # re-pose in place (static parts are kept)
    self.play(L.animate(0, 1, run_time=4))  # the stroke as an animation
    L.show_arrows(scene, water=True, boat=False)

Cost: building takes some seconds; each new pose repaints the water, about 8 s at 1080×1920 and
about 4 s at 720×1280.

World (metres, z up, water at z = 0): the canoe lies along x with its bow toward -x (screen left);
the paddle works on the near (-y) side; water is thrown toward +x.

Everything display-referred (sky, far shore, water, spray, arrows) is painted here per pixel for
the one camera of `setup` and shown unlit; the canoe and paddle are lit PBR meshes. If the camera
moves, the painted parts must be rebuilt for it, so keep it still (the boat does the travelling).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import manimgx as m

from mesh import SEED, fbm, frozen, noise, rgb, textured

HERE = Path(__file__).resolve().parent

# ── camera (all pixel numbers are for a 1080×1920 frame) ─────────────────────────────────
# low and close beside the stern: the eye barely above the gunwale, so the inside of the canoe is
# never seen and its paddler is just above and behind the frame
HORIZON_Y = 560.0               # where the horizon shows
FPX = 1950.0                    # focal length in pixels (vertical field of view ≈ 52°)
EYE_H = 0.585                   # eye height above the water
PHI = float(90 - np.degrees(np.arctan((960 - HORIZON_Y) / FPX)))     # degrees from straight down
THETA = -102.0                  # a little from the bow quarter: the stern recedes
ANCHOR = (np.array([0.0, -0.55, 0.0]), (325.0, 1000.0))  # this world point shows at this pixel

SUN_AZ, SUN_EL = 212.0, 27.0    # world azimuth/elevation of the sun (behind-left of the camera)
CYAN, GOLD = "#45E0F2", "#FFC23D"
STROKE_SECONDS = 1.4            # physical time one stroke (s: 0 → 1) stands for


def _basis():
    p, t = np.radians(PHI), np.radians(THETA)
    toward = np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])
    right = np.array([-np.sin(t), np.cos(t), 0.0])
    up = np.array([-np.cos(p) * np.cos(t), -np.cos(p) * np.sin(t), np.sin(p)])
    return right, up, -toward


RIGHT, UP, FWD = _basis()


def _camera():
    p, (u, v) = ANCHOR
    ray = FWD + RIGHT * (u - 540) / FPX - UP * (v - 960) / FPX
    depth = (p[2] - EYE_H) / ray[2]
    eye = p - ray * depth
    return eye, float(depth)


EYE, FOCAL = _camera()
CENTER = EYE + FWD * FOCAL
HORIZON_V = 960 - FPX * (-FWD[2]) / np.hypot(FWD[0], FWD[1])
VIEW_AZ = float(np.degrees(np.arctan2(FWD[1], FWD[0])))


def project(P):
    """World points (..., 3) → (u, v) pixels at 1080×1920, and the depth along the view."""
    q = np.asarray(P, float) - EYE
    d = q @ FWD
    return 540 + FPX * (q @ RIGHT) / d, 960 - FPX * (q @ UP) / d, d


def setup(scene, key: float = 2.3, env: float = 0.75):
    """Camera and lights for the set. Call first, in a m.ThreeDScene (1080×1920 or any 9:16 size,
    set in m.config before the scene is made).

    Camera (static): low and close beside the stern: phi = PHI (78.4°), theta -102°,
    focal_distance = FOCAL (2.65), zoom = 1950·8/(1080·FOCAL), frame_center = CENTER; eye 0.585 above the
    water, just over the gunwale. In 1080×1920 pixels the water point (0, -0.55, 0) lands at
    (325, 1000) and the horizon at y = 560. The bow runs out of the frame to the left.
    Lights: a warm shadow-casting sun from behind-left, the set's own sky/shore panorama as the
    environment light (so the varnish reflects the place), a cool bounce from the water below.
    Tone mapping is linear: the painted sky and water show exactly as painted."""
    cam = scene.camera
    cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "linear", 1.0, 0.0, 0.9
    cam.ambient_occlusion_radius = 0.14
    scene.set_camera_orientation(phi=PHI * m.DEGREES, theta=THETA * m.DEGREES, focal_distance=FOCAL,
                                 zoom=FPX * 8 / (1080 * FOCAL), frame_center=CENTER)
    scene.add(m.EnvironmentLight(env_hdr(), intensity=env, shadows=False),
              m.SunLight(_dir(SUN_AZ, SUN_EL) * 8, color="#FFDDAE", intensity=key, shadows=True),
              m.SunLight(_dir(SUN_AZ + 150, 20) * 8, color="#FFE9D0", intensity=0.55, shadows=False),
              m.SunLight(_dir(SUN_AZ + 20, -45) * 8, color="#6FA8B8", intensity=0.30, shadows=False))


def _dir(az, el):
    a, e = np.radians(az), np.radians(el)
    return np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)])


SUN = _dir(SUN_AZ, SUN_EL)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _mix(a, b, t):
    return a + (b - a) * t[..., None]


# ═════════════════════════════════════════════════════════════════════════════════════════
# sky and far shore: one panorama, used for the backdrop, the water reflections and the light
# ═════════════════════════════════════════════════════════════════════════════════════════
PPD = 54                     # panorama pixels per degree
AZ_HALF, EL_MAX = 50, 42     # degrees either side of the view, and above the horizon
_CACHE: dict = {}


def _ridge(n, cell, seed, sharp=1.0):
    r = fbm(4, n, cell, seed, 6)[1]
    r = (r - r.min()) / (np.ptp(r) + 1e-9)
    return r**sharp


def panorama() -> np.ndarray:
    """(EL_MAX·PPD, 2·AZ_HALF·PPD, 3) floats 0..1; row 0 = highest elevation, column 0 = leftmost."""
    if "pano" in _CACHE:
        return _CACHE["pano"]
    W, H = 2 * AZ_HALF * PPD, EL_MAX * PPD
    az = (np.arange(W) + 0.5) / PPD - AZ_HALF            # degrees right of the view centre
    el = EL_MAX - (np.arange(H) + 0.5) / PPD
    E = np.repeat(el[:, None], W, 1)
    # clear sky: peach at the horizon to deep blue overhead, warmer toward the sun (left)
    stops = [(0.0, "#F6DCC0"), (2.5, "#EFE0D2"), (5.0, "#C3D8EA"), (9.0, "#8DBBE4"), (18.0, "#5C93CF"), (42.0, "#2C62A4")]
    img = np.stack([np.interp(E, [a for a, _ in stops], [rgb(c)[k] for _, c in stops]) for k in range(3)], -1)
    warm = np.exp(-(((az + 26) / 24.0) ** 2))[None, :] * np.exp(-E / 7.0)
    img = _mix(img, rgb("#FFC98E"), np.clip(warm * 0.85, 0, 1))
    # clouds: flat-bottomed cumulus rows low down, larger soft heaps above
    def clouds(seed, sx, sy, lo, hi, band):
        h2, w2 = int(H / sy) + 2, int(W / sx) + 2
        n = fbm(h2, w2, 48, seed, 6)
        n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((int(w2 * sx), int(h2 * sy)), Image.BICUBIC), float)[:H, :W] / 255
        return smooth(lo, hi, n) * band, n

    for seed, sx, sy, lo, hi, band, lit, shade in (
        (31, 6.0, 2.2, 0.47, 0.71, smooth(2.8, 4.2, E) * (1 - smooth(16, 24, E)), "#FFF3E2", "#9FAFCB"),
        (57, 3.2, 1.0, 0.52, 0.75, smooth(3.8, 5.0, E) * (1 - smooth(10, 14, E)), "#FFE9D2", "#B7AFC4"),
        (83, 9.0, 6.0, 0.52, 0.80, smooth(10, 18, E), "#FFFFFF", "#A9BEDD"),
    ):
        cov, n = clouds(seed, sx, sy, lo, hi, band)
        above = np.roll(n, int(0.35 * PPD), 0)            # the density a little higher up
        t = np.clip(0.55 + (n - above) * 5.0, 0, 1)       # bright tops, shaded bellies
        col = _mix(np.broadcast_to(rgb(shade), img.shape), rgb(lit), t)
        col = _mix(col, rgb("#FFD2A0"), np.clip(warm * 1.2, 0, 1) * 0.6)
        img = _mix(img, col, cov * 0.92)

    # mountains: two ranges, snow-dusted and blue with distance
    def mountain(base, amp, cell, seed, colour, haze, snow, sharp):
        nonlocal img
        top = base + amp * _ridge(W, cell, seed, sharp)
        top += 0.16 * (_ridge(W, 24, seed + 5) - 0.5)
        inside = smooth(-0.5 / PPD, 0.8 / PPD, top[None, :] - E)
        depth = np.clip((top[None, :] - E) / np.maximum(top[None, :], 0.5), 0, 1)
        # spurs and gullies: warped ridged noise, a little taller than wide, lit from the left
        def tall(cell, sd, stretch):
            n_ = fbm(int(H / stretch) + 3, W, cell, sd, 5)
            return np.asarray(Image.fromarray((n_ * 255).astype(np.uint8)).resize((W, int((int(H / stretch) + 3) * stretch)), Image.BICUBIC), float)[:H, :W] / 255

        wx = ((fbm(H, W, 110, seed + 13, 4) - 0.5) * 150).astype(int)
        wy = ((fbm(H, W, 80, seed + 15, 4) - 0.5) * 70).astype(int)
        yy_, xx_ = np.mgrid[0:H, 0:W]
        g = tall(96, seed + 9, 1.7)[np.clip(yy_ + wy, 0, H - 1), (xx_ + wx) % W]
        ridged = 1 - np.abs(2 * g - 1)
        slope = np.roll(ridged, -5, 1) - np.roll(ridged, 5, 1)
        col = np.broadcast_to(rgb(colour), img.shape).copy()
        col *= (1 + np.clip(slope * 0.55, -0.15, 0.20) + 0.10 * (ridged - 0.6))[..., None]
        if snow:
            patch = fbm(H, W, 22, seed + 21, 4)
            sn = smooth(0.80, 1.02, 0.55 * ridged + 0.75 * patch - 0.9 * depth + 0.22) * smooth(base + amp * 0.25, base + amp * 0.7, E)
            snow_col = _mix(np.broadcast_to(rgb("#B4C0DA"), img.shape), rgb("#FFE0C8"), smooth(-0.12, 0.2, slope))
            col = _mix(col, snow_col, sn * 0.92)
        col = _mix(col, rgb("#E6D8D4"), np.clip(haze + 0.55 * depth**1.5, 0, 1))
        img = _mix(img, col, inside)

    mountain(1.2, 2.7, 760, 101, "#6E83AC", 0.26, True, 1.4)
    mountain(0.8, 1.6, 480, 131, "#566F8C", 0.14, False, 1.2)

    # forest: painted conifer by conifer at 2× and scaled down
    S = 2
    band = int(5.0 * PPD)
    layer = Image.new("RGBA", (W * S, band * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rng = np.random.default_rng([SEED, 211])
    base_y = band * S

    def col8(c, jit=0.0, mul=1.0):
        return tuple(int(v) for v in np.clip((rgb(c) * mul + jit) * 255, 0, 255)) + (255,)

    def conifer(x, foot, h, c_dark, c_light):
        w = h * rng.uniform(0.17, 0.25)
        tiers = int(rng.integers(6, 10))
        left, rightp = [], []
        for k in range(tiers):
            f = (k + 1) / tiers
            y = foot - h + h * 0.94 * f
            ww = w * (f**0.8) * rng.uniform(0.82, 1.18)
            left += [(x - ww, y), (x - ww * 0.45, y - h * 0.02)]
            rightp += [(x + ww, y + rng.uniform(-2, 2)), (x + ww * 0.45, y - h * 0.02)]
        tip = (x + rng.uniform(-1.5, 1.5), foot - h)
        d.polygon([tip, *left, (x, foot), *rightp[::-1]], fill=c_dark)
        d.polygon([tip, *left, (x - w * 0.05, foot - h * 0.05)], fill=c_light)

    def forest(hill_base, hill_amp, cell, seed, tree_h, step, dark, light, autumn=0.0):
        crest = hill_base + hill_amp * _ridge(W, cell, seed, 1.3)
        poly = [(i * S, base_y - crest[i] * PPD * S) for i in range(0, W, 4)]
        d.polygon([(0, base_y), *poly, (W * S, base_y)], fill=col8(dark))
        for row in np.linspace(1.0, 0.0, 5):                # back rows first
            x = rng.uniform(0, 10)
            while x < W * S:
                i = min(int(x / S), W - 1)
                foot = base_y - crest[i] * PPD * S * row * rng.uniform(0.85, 1.05) + rng.uniform(-3, 5)
                h = tree_h * PPD * S * rng.uniform(0.55, 1.35) * (0.8 + 0.4 * (row < 0.3))
                j = rng.uniform(-0.025, 0.025)
                mul = 1.0 + 0.18 * (1 - row) * rng.uniform(-0.6, 1)
                if rng.random() < autumn * (row < 0.45):      # a clump of turning leaves
                    base = rng.choice(["#A86B2C", "#B58A34", "#84432A", "#667330", "#4F6A30"])
                    r = h * 0.24
                    top = h * rng.uniform(0.55, 0.85)
                    for _ in range(110):
                        a_, q_ = rng.uniform(0, 2 * np.pi), np.sqrt(rng.random())
                        cx = x + np.cos(a_) * q_ * r
                        cy = foot - top * 0.5 + np.sin(a_) * q_ * top * 0.55
                        rr = r * rng.uniform(0.10, 0.22)
                        lit_ = 0.78 - 0.30 * (cx - x) / r - 0.30 * (cy - foot + top * 0.5) / top
                        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr * 0.8], fill=col8(base, j + rng.uniform(-0.03, 0.03), lit_ + 0.12))
                else:
                    conifer(x, foot, h, col8(dark, j, mul), col8(light, j, mul))
                x += step * PPD * S * rng.uniform(0.6, 1.5)

    def stamp(fade, mist):
        nonlocal img, layer, d
        a = np.asarray(layer.resize((W, band), Image.LANCZOS), float) / 255
        rows = slice(H - band, H)
        e = E[rows]
        col = _mix(a[..., :3], rgb("#C9CFD6"), np.clip(fade + mist * np.exp(-e / 0.45), 0, 1))
        img[rows] = img[rows] * (1 - a[..., 3:]) + col * a[..., 3:]
        layer = Image.new("RGBA", (W * S, band * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)

    forest(0.45, 1.25, 640, 151, 0.34, 0.080, "#34525C", "#4A6A68")
    stamp(0.28, 0.38)
    forest(0.14, 0.55, 400, 171, 0.66, 0.14, "#17332F", "#2F5242", autumn=0.26)
    stamp(0.04, 0.16)
    # shore: a low line of pale rocks and sand under the trees, then a drift of mist over the water
    shore = fbm(8, W, 20, 191, 4)[3]
    hgt = 0.05 + 0.10 * shore
    on = smooth(-0.6 / PPD, 0.6 / PPD, hgt[None, :] - E)
    rock = _mix(np.broadcast_to(rgb("#454A44"), img.shape), rgb("#A8937A"), smooth(0.35, 0.80, fbm(H, W, 22, 193, 3)))
    img = _mix(img, rock, on * 0.95)
    drift = fbm(H, W, 220, 197, 4)
    mist = np.exp(-(((E - 0.25) / 0.28) ** 2)) * smooth(0.35, 0.75, drift)
    img = _mix(img, rgb("#EFE6E0"), np.clip(mist * 0.60, 0, 1))
    out = np.clip(img, 0, 1).astype(np.float32)
    _CACHE["pano"] = out
    return out


def env_sample(dx, dy, dz) -> np.ndarray:
    """The panorama seen along world directions (elevation mirrored above the horizon), bilinear."""
    P = panorama()
    H, W = P.shape[:2]
    az = (VIEW_AZ - np.degrees(np.arctan2(dy, dx)) + 180) % 360 - 180
    el = np.degrees(np.arctan2(np.abs(dz), np.hypot(dx, dy)))
    x = np.clip((az + AZ_HALF) * PPD - 0.5, 0, W - 1.001)
    y = np.clip((EL_MAX - el) * PPD - 0.5, 0, H - 1.001)
    return _bilinear(P, x, y)


def _bilinear(img, x, y):
    x0, y0 = x.astype(np.int32), y.astype(np.int32)
    fx, fy = (x - x0)[..., None].astype(np.float32), (y - y0)[..., None].astype(np.float32)
    a, b = img[y0, x0], img[y0, x0 + 1]
    c, d = img[y0 + 1, x0], img[y0 + 1, x0 + 1]
    top = a + (b - a) * fx
    return top + (c + (d - c) * fx - top) * fy


def env_hdr() -> str:
    """The place as a Radiance panorama for the lit props: sky and far shore above, water below."""
    path = HERE / "build" / "env_lake.hdr"
    if "hdr" in _CACHE:
        return _CACHE["hdr"]
    w, h = 512, 256
    az = np.radians((0.5 - (np.arange(w) + 0.5) / w) * 360)
    el = np.radians(90 - (np.arange(h) + 0.5) / h * 180)
    A, E = np.meshgrid(az, el)
    img = env_sample(np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E))
    high = smooth(30, 70, np.degrees(E))
    img = _mix(img, rgb("#3A6CAE"), high)
    below = np.degrees(-E)
    water = _mix(img * 0.5, rgb("#16363C"), smooth(2, 28, below))
    img = np.where((E < 0)[..., None], water, img)
    lin = np.clip(img, 0, 1) ** 2.2
    ex = np.floor(np.log2(np.maximum(lin.max(-1), 1e-6))) + 1
    m8 = np.clip(lin / (2.0**ex)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, ex + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    _CACHE["hdr"] = str(path)
    return str(path)


def _screen_quad(u0, v0, u1, v1, depth, tex):
    """A picture covering the pixel rectangle (u0,v0)-(u1,v1), `depth` in front of the eye."""
    def at(u, v):
        return EYE + (FWD + RIGHT * (u - 540) / FPX - UP * (v - 960) / FPX) * depth

    V = np.array([at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)])
    return textured(V, np.array([[0, 2, 1], [0, 3, 2]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), tex, lit=False)


def _rgba(img: np.ndarray, alpha=None) -> np.ndarray:
    a = np.full(img.shape[:2], 255, np.uint8) if alpha is None else (np.clip(alpha, 0, 1) * 255).astype(np.uint8)
    return frozen(np.dstack([(np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), a]))


def backdrop() -> m.MeshMobject:
    """Sky, mountains and the far shore, painted for this camera (the water mesh covers its foot)."""
    k = m.config.pixel_width / 1080
    w, h = m.config.pixel_width + 8, int((HORIZON_V + 40) * k) + 4
    u = (np.arange(w) - 4 + 0.5) / k
    v = (np.arange(h) - 4 + 0.5) / k
    U, Vv = np.meshgrid(u, v)
    acc = 0
    for ou, ov in ((-0.25, -0.25), (0.25, 0.25)):
        D = FWD[None, None] + RIGHT * ((U + ou / k - 540) / FPX)[..., None] - UP * ((Vv + ov / k - 960) / FPX)[..., None]
        acc = acc + env_sample(D[..., 0], D[..., 1], D[..., 2])
    img = acc / 2
    img = img + (noise(h, w, 1, 401) - 0.5)[..., None] / 200
    return _screen_quad(-4 / k, -4 / k, (w - 4) / k, (h - 4) / k, 900.0, _rgba(img))


# ═════════════════════════════════════════════════════════════════════════════════════════
# canoe
# ═════════════════════════════════════════════════════════════════════════════════════════
LENGTH = 4.3
HALF_BEAM = 0.47
SKIN = 0.024


def _sheer(u):
    return 0.43 + 0.21 * np.abs(u) ** 3.2


def _keel(u):
    return -0.15 + 0.05 * np.abs(u) ** 4 + 0.56 * np.clip((np.abs(u) - 0.80) / 0.20, 0, 1) ** 2.4


def _beam(u):
    return HALF_BEAM * np.clip(1 - np.abs(u) ** 2.3, 0, 1) ** 0.80 + 0.006


def hull_points(u, v, inner: float = 0.0):
    """Boat-local points: u in [-1, 1] bow → stern, v in [-1, 1] near gunwale… keel (0) … far gunwale."""
    a = np.abs(v) * np.pi / 2
    b = np.maximum(_beam(u) - inner, 0.002)
    zk = np.minimum(_keel(u) + inner, _sheer(u) - 0.004)
    tumble = 1 - 0.07 * smooth(0.72, 1.0, np.abs(v))
    y = np.sign(v) * b * np.sin(a) ** 0.58 * tumble
    z = zk + (_sheer(u) - zk) * np.clip(1 - np.cos(a), 0, 1) ** 1.12
    x = u * (LENGTH / 2 - inner * 1.5)
    return np.stack([x, y, z], -1)


def _waterline_table():
    u = np.linspace(-1, 1, 401)
    v = np.linspace(0, 1, 400)
    U, Vv = np.meshgrid(u, v, indexing="ij")
    P = hull_points(U, Vv)
    w = np.where(P[..., 2] <= 0.004, P[..., 1], 0).max(1)
    w[_keel(u) > 0] = 0
    return u * LENGTH / 2, w


WL_X, WL_W = _waterline_table()


def waterline_halfwidth(x_local):
    return np.interp(x_local, WL_X, WL_W, left=0, right=0)


def _grid(nu, nv):
    a = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None, :]).ravel()
    return np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])


def _grain(h, w, seed, stretch=40, cell=6):
    """Wood grain 0..1, running along the picture's width."""
    small = fbm(h, w // stretch + 4, cell, seed, 4)
    g = np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize(((w // stretch + 4) * stretch, h), Image.BICUBIC), float)[:, :w] / 255
    rings = 0.5 + 0.5 * np.sin(g * 46)
    return 0.55 * g + 0.45 * rings**3


def wood_planks(h, w, strips, palette, seed, seam=0.55, accents=(), joint=True):
    """Strips of wood along the width: each its own tone, grain, dark seams, a few butt joints."""
    rng = np.random.default_rng([SEED, seed])
    out = np.zeros((h, w, 3))
    edges = np.linspace(0, h, strips + 1).astype(int)
    grain = _grain(h, w, seed + 1, 48, 5)
    fine = _grain(h, w, seed + 2, 10, 3)
    tone = fbm(h, w, 256, seed + 3, 3)
    order = rng.integers(0, len(palette), strips)
    for k in range(strips):
        a, b = edges[k], edges[k + 1]
        base = rgb(dict(accents).get(k, palette[order[k]]))
        shift = int(rng.integers(0, w))
        g = np.roll(grain[a:b], shift, 1)
        f = np.roll(fine[a:b], shift // 2, 1)
        c = base * (0.80 + 0.30 * g + 0.14 * (f - 0.5) + 0.22 * (tone[a:b] - 0.5))[..., None]
        c *= rng.uniform(0.9, 1.08)
        if joint:
            for jx in rng.integers(0, w - 3, 2):
                c[:, jx:jx + 2] *= 0.6
        c[:2] *= seam
        c[2:3] *= 1.14
        out[a:b] = c
    return np.clip(out, 0, 1)


def _tex(img):
    return _rgba(img)


def _sweep(path, side, upv, w, h, rounding=0.35):
    """Rings of a rounded rectangle (w along `side`, h along `upv`) swept along `path`."""
    t = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    cx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** rounding
    cy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** rounding
    w = np.broadcast_to(w, len(path))
    h = np.broadcast_to(h, len(path))
    side = np.broadcast_to(side, path.shape)
    upv = np.broadcast_to(upv, path.shape)
    return [path[i] + np.outer(cx * w[i] / 2, side[i]) + np.outer(cy * h[i] / 2, upv[i]) for i in range(len(path))]


def _bar(rings, tex, roughness=0.35, tile=1.0):
    """A lofted wooden member with the grain running along it."""
    n = len(rings[0])
    closed = [np.vstack([r, r[:1]]) for r in rings]
    V = np.concatenate(closed)
    F = _grid(len(rings), n + 1)
    cum = np.r_[0, np.cumsum([np.linalg.norm(rings[i + 1].mean(0) - rings[i].mean(0)) for i in range(len(rings) - 1)])]
    uv = np.stack([np.repeat(cum / max(cum[-1], 1e-6) * tile, n + 1), np.tile(np.linspace(0, 1, n + 1), len(rings))], -1)
    uv[:, 0] = np.clip(uv[:, 0], 0, 1)
    # orient outward
    vol = np.einsum("ij,ij->i", V[F[:, 0]] - V.mean(0), np.cross(V[F[:, 1]] - V.mean(0), V[F[:, 2]] - V.mean(0))).sum()
    if vol < 0:
        F = F[:, ::-1]
    parts = [(V, F, uv)]
    for end, flip in ((0, False), (len(rings) - 1, True)):
        r = rings[end]
        Vc = np.vstack([r, r.mean(0)])
        Fc = np.array([[n, (k + 1) % n, k] if not flip else [n, k, (k + 1) % n] for k in range(n)])
        parts.append((Vc, Fc, np.tile([0.3, 0.5], (n + 1, 1)) + np.c_[np.linspace(0, 0.08, n + 1), np.linspace(-0.3, 0.3, n + 1)]))
    V, F, U, off = [], [], [], 0
    for v, f, u in parts:
        V.append(v), F.append(f + off), U.append(u)
        off += len(v)
    return textured(np.concatenate(V), np.concatenate(F), np.concatenate(U), tex, roughness=roughness, reflectance=0.45)


def canoe_parts() -> list[m.MeshMobject]:
    """The canoe in boat-local coordinates (origin amidships at the waterline)."""
    parts = []
    nu, nv = 170, 36
    us = np.sin(np.linspace(-np.pi / 2, np.pi / 2, nu)) * 0.55 + np.linspace(-1, 1, nu) * 0.45
    # outer hull: varnished cedar strips, a pale ash line and a dark walnut line under the gunwale
    th, tw = 640, 2048
    outer = wood_planks(th, tw, 22, ["#6E2A12", "#7F3716", "#5C210E", "#8C4119", "#521C0C"], 301,
                        accents=((18, "#E8C588"), (19, "#2E130A"), (21, "#4A1D0D")))
    # below the water line: darker, wet
    vwl = 0.36
    rows = np.linspace(0, 1, th)[:, None]
    outer *= (1 - 0.42 * (1 - smooth(vwl - 0.03, vwl + 0.07, rows)))[..., None]
    inner = wood_planks(th, tw, 26, ["#C08A4E", "#B47C42", "#CC9A5E", "#A86F3A"], 321, seam=0.5)
    inner *= (0.62 + 0.38 * smooth(0.0, 0.8, rows))[..., None]
    for side in (-1, 1):
        for skin, tex, rough, refl in ((0.0, outer, 0.22, 0.55), (SKIN, inner, 0.42, 0.40)):
            v = np.linspace(0, 1, nv) * side
            U, Vv = np.meshgrid(us, v, indexing="ij")
            P = hull_points(U, Vv, skin).reshape(-1, 3)
            uv = np.stack([(U + 1) / 2, np.abs(Vv)], -1).reshape(-1, 2)
            F = _grid(nu, nv)
            if (side < 0) == (skin == 0.0):
                F = F[:, ::-1]
            # texture row 0 = keel (v = 0)
            parts.append(textured(P, F, uv, _tex(tex), roughness=rough, reflectance=refl))
    dark = wood_planks(128, 1024, 3, ["#5C2A14", "#6B331A"], 341, seam=0.8, joint=False)
    ash = wood_planks(128, 1024, 3, ["#D2A469", "#C69457"], 351, seam=0.85, joint=False)
    trim = wood_planks(128, 1024, 4, ["#7A3C1C", "#8A4722"], 361, seam=0.75, joint=False)
    uu = np.linspace(-1, 1, 150)
    for side in (-1, 1):   # gunwales (a rail outside and inside the sheer)
        edge = hull_points(uu, np.full_like(uu, side * 1.0))
        tan = np.gradient(edge, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        out = np.cross(tan, [0, 0, 1.0]) * (-side)
        out /= np.linalg.norm(out, axis=1, keepdims=True)
        if np.mean(out[:, 1] * side) < 0:
            out = -out
        path = edge + out * -0.004 + np.array([0, 0, 0.008])
        parts.append(_bar(_sweep(path, out, np.array([0, 0, 1.0]), 0.062, 0.040), _tex(dark), 0.25))
        # a pale rubbing strip just under it, outside
        low = hull_points(uu, np.full_like(uu, side * 0.915))
        parts.append(_bar(_sweep(low + out * 0.010, out, np.array([0, 0, 1.0]), 0.012, 0.016), _tex(ash), 0.3))
    # stems and keel band
    ue = np.linspace(-1, 1, 260)
    kl = hull_points(ue, np.zeros_like(ue)) + np.array([0, 0, -0.006])
    kl[0, 2], kl[-1, 2] = _sheer(1.0), _sheer(1.0)
    stem_pts = np.vstack([[kl[0] + [0.0, 0, 0.0]], kl[1:-1], [kl[-1]]])
    tan = np.gradient(stem_pts, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    nrm = np.cross(tan, [0, 1.0, 0])
    parts.append(_bar(_sweep(stem_pts, np.array([0, 1.0, 0]), nrm, 0.026, 0.026), _tex(dark), 0.3))
    # ribs: ash half-rounds lying on the inner planking
    for x in np.arange(-0.86, 0.87, 0.086):
        v = np.linspace(-0.975, 0.975, 44)
        path = hull_points(np.full_like(v, x), v, SKIN + 0.006)
        tan = np.gradient(path, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        ax = np.broadcast_to(np.array([1.0, 0, 0]), path.shape)
        nrm = np.cross(tan, ax)
        parts.append(_bar(_sweep(path, ax, nrm, 0.044, 0.014, 0.5), _tex(ash), 0.4))
    # deck plates at both ends
    for sgn in (-1, 1):
        ud = np.linspace(0.80, 0.995, 24) * sgn
        vv = np.linspace(-1, 1, 15)
        L_ = hull_points(ud, np.full_like(ud, -1.0))
        R_ = hull_points(ud, np.full_like(ud, 1.0))
        P = L_[:, None] + (R_ - L_)[:, None] * ((vv + 1) / 2)[None, :, None]
        P[..., 2] += -0.006 + 0.014 * (1 - vv**2)[None, :]    # stays below the rails
        P[0] -= (1 - vv**2)[:, None] * np.array([-0.07 * sgn, 0, 0])  # a curved inner edge
        UV = np.stack(np.meshgrid(np.linspace(0, 1, 24), (vv + 1) / 2, indexing="ij"), -1)
        F = _grid(24, 15)
        if sgn < 0:
            F = F[:, ::-1]
        deck = wood_planks(256, 512, 9, ["#7C391A", "#A75A28", "#5A2813"], 371, accents=((4, "#E0B676"),), joint=False)
        parts.append(textured(P.reshape(-1, 3), F, UV.reshape(-1, 2), _tex(deck), roughness=0.25, reflectance=0.5))

    def crossbar(u, drop, width, height, tex, rough=0.35):
        zt = _sheer(u) - drop
        v = np.linspace(0, 1, 300)
        side = hull_points(np.full_like(v, u), v, SKIN)
        half = float(np.interp(zt, side[:, 2], side[:, 1])) + 0.006
        y = np.linspace(-half, half, 30)
        path = np.stack([np.full_like(y, u * LENGTH / 2), y, np.full_like(y, zt)], -1)
        w = width * (1 + 0.5 * (np.abs(y) / half) ** 4)
        return _bar(_sweep(path, np.array([1.0, 0, 0]), np.array([0, 0, 1.0]), w, height), _tex(tex), rough), half, zt

    for u, drop, w in ((0.02, 0.018, 0.065), (0.50, 0.018, 0.055), (-0.74, 0.02, 0.05)):
        parts.append(crossbar(u, drop, w, 0.026, trim)[0])
    # caned seats on two bars
    cane = _cane()
    for u in (-0.30, 0.66):
        a, h1, z1 = crossbar(u - 0.065, 0.115, 0.045, 0.028, ash)
        b, h2, z2 = crossbar(u + 0.065, 0.115, 0.045, 0.028, ash)
        parts += [a, b]
        half = min(h1, h2) * 0.82
        z = (z1 + z2) / 2 + 0.004
        x0, x1 = (u - 0.062) * LENGTH / 2, (u + 0.062) * LENGTH / 2
        P = np.array([[x0, -half, z], [x1, -half, z], [x1, half, z], [x0, half, z]])
        parts.append(textured(P, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), _tex(cane), roughness=0.55))
    return parts


def _cane(n=256):
    yy, xx = np.mgrid[0:n, 0:n * 2]
    a = ((xx // 11) % 2 == 0)
    b = ((yy // 11) % 2 == 0)
    diag = (((xx + yy) // 16) % 2 == 0)
    base = np.where(a[..., None], rgb("#D9B574"), rgb("#B98F52"))
    base = np.where((b ^ diag)[..., None], base * 1.08, base * 0.82)
    base[(xx % 11 < 2) & (yy % 11 < 2)] = rgb("#4A2F18")
    base[(xx < 16) | (xx > 2 * n - 17) | (yy < 12) | (yy > n - 13)] = rgb("#7A3C1C")
    return np.clip(base, 0, 1)


# ═════════════════════════════════════════════════════════════════════════════════════════
# paddle
# ═════════════════════════════════════════════════════════════════════════════════════════
BLADE = 0.64          # blade length
BLADE_W = 0.255
PADDLE = 2.35         # to the grip (it leaves the frame at the top)


def paddle_mesh():
    """(V, F, uv, texture) in paddle coordinates: tip at the origin, shaft up +z, blade face ±x."""
    nz, nt = 150, 40
    z = np.r_[np.linspace(0, BLADE + 0.22, 100), np.linspace(BLADE + 0.24, PADDLE - 0.14, nz - 124), np.linspace(PADDLE - 0.135, PADDLE, 24)]
    r = 0.0215
    t = np.linspace(0, 2 * np.pi, nt + 1)
    # half width (y) and half thickness (x) along the paddle
    s = np.clip(z / BLADE, 0, 1)
    tip = np.clip(z / 0.085, 0, 1)
    blade_w = BLADE_W / 2 * (0.52 + 0.48 * np.sqrt(tip)) * np.sqrt(np.clip(1 - (1 - tip) ** 2, 0.02, 1))
    shape = blade_w * (1 - 0.06 * np.sin(np.pi * s))
    throat = smooth(0.52, 1.12, z / BLADE)
    half_w = shape * (1 - throat) + r * throat
    half_t = 0.0045 + (r - 0.0045) * smooth(0.25, 1.2, z / BLADE)
    grip = smooth(PADDLE - 0.14, PADDLE - 0.04, z)
    cap = np.sqrt(np.clip(1 - np.clip((z - (PADDLE - 0.035)) / 0.035, 0, 1) ** 2, 0.02, 1))
    half_w = np.where(z > PADDLE - 0.14, r + (0.062 - r) * grip, half_w) * cap
    half_t = np.where(z > PADDLE - 0.14, r * (1 - 0.15 * grip), half_t) * cap
    rings = []
    for i in range(len(z)):
        c, sn = np.cos(t), np.sin(t)
        y = half_w[i] * sn
        flat = 1 - smooth(0.7, 1.15, z[i] / BLADE)
        edge = np.abs(c) ** (1 - 0.25 * flat) * np.sign(c)
        spine = 0.012 * flat * np.exp(-((y / 0.028) ** 2)) * smooth(0.18, 0.8, z[i] / BLADE)
        x = half_t[i] * edge + np.sign(c) * spine * np.abs(c) ** 0.3
        rings.append(np.stack([x, y, np.full_like(y, z[i])], -1))
    V = np.concatenate(rings)
    F = _grid(len(z), nt + 1)
    # texture: u across the width (planar for the blade), v along the length
    maxw = BLADE_W / 2
    U = np.clip(V[:, 1] / (2 * maxw) + 0.5, 0, 1)
    uvv = 1 - V[:, 2] / PADDLE
    uv = np.stack([U, uvv], -1)
    vol = np.einsum("ij,ij->i", V[F[:, 0]] - V.mean(0), np.cross(V[F[:, 1]] - V.mean(0), V[F[:, 2]] - V.mean(0))).sum()
    if vol < 0:
        F = F[:, ::-1]
    n = nt + 1
    for end, flip in ((0, False), (len(z) - 1, True)):
        c = len(V)
        V = np.vstack([V, rings[end].mean(0)])
        uv = np.vstack([uv, [0.5, 1 - z[end] / PADDLE]])
        base = end * n
        extra = np.array([[c, base + k + 1, base + k] if not flip else [c, base + k, base + k + 1] for k in range(nt)])
        F = np.vstack([F, extra])
    return V, F, uv, _paddle_texture()


def _paddle_texture(w=512, h=2048):
    """Laminated maple with walnut and cherry strips, a varnished dark tip."""
    lay = wood_planks(w, h, 1, ["#E2B678"], 401, seam=1.0, joint=False)
    img = np.rot90(lay).copy()[:h, :w]          # grain along the length
    grain = img / rgb("#E2B678")
    x = (np.arange(w) + 0.5) / w - 0.5          # across the blade, in blade widths
    col = np.tile(rgb("#E2B678"), (w, 1))
    for lo, hi, c in ((0.0, 0.026, "#4A2110"), (0.026, 0.052, "#F0D6A2"), (0.052, 0.105, "#A04A22"),
                      (0.105, 0.20, "#DDAA66"), (0.20, 0.235, "#5A2A14"), (0.235, 0.30, "#C98F4E"), (0.30, 0.52, "#E4B97A")):
        col[(np.abs(x) >= lo) & (np.abs(x) < hi)] = rgb(c)
    for e in (0.026, 0.052, 0.105, 0.20, 0.235, 0.30):
        col[np.abs(np.abs(x) - e) < 0.0022] *= 0.55
    z = (1 - (np.arange(h) + 0.5) / h) * PADDLE
    img = col[None, :, :] * grain
    shaft = rgb("#D6A262")[None, None] * grain
    k = smooth(BLADE * 0.98, BLADE * 1.22, z)[:, None, None]
    img = img * (1 - k) + shaft * k
    # a dark hardwood tip with a curved edge, and two bands at the throat
    curve = (0.075 + 0.09 * (np.abs(x) * 2.2) ** 2)[None, :]
    tipm = z[:, None] < curve
    img[tipm] = (rgb("#52230F") * grain[tipm])
    edge = (z[:, None] >= curve) & (z[:, None] < curve + 0.012)
    img[edge] = rgb("#F3DDAC") * grain[edge]
    for a, b, c in ((BLADE * 1.30, BLADE * 1.33, "#52230F"), (BLADE * 1.345, BLADE * 1.36, "#A04A22")):
        img[(z >= a) & (z < b)] = rgb(c)
    return _rgba(np.clip(img, 0, 1))


def _smoothstep01(s):
    s = np.clip(s, 0, 1)
    return s * s * (3 - 2 * s)


PADDLE_STATION = LENGTH / 2 - 0.70     # where along the boat the paddle works (boat-local x): the stern


def stroke(s: float) -> dict:
    """The pose at s in [0, 1] (catch → pull → exit): boat_x (amidships, world), tip (blade tip,
    world), axis (unit, tip → grip), face (unit normal of the blade pushing the water), blade
    (the blade's centre where it meets the water)."""
    s = float(np.clip(s, 0, 1))
    go = 0.72 * _smoothstep01(s) + 0.28 * s
    boat_x = -PADDLE_STATION + 0.20 - 0.38 * go                   # the boat glides toward -x
    rel = -0.27 + 0.58 * _smoothstep01(s * 1.04 - 0.02)           # blade, relative to the boat
    x = boat_x + PADDLE_STATION + rel
    lean = np.radians(25 - 44 * _smoothstep01(s))                 # top toward the stern → toward the bow
    axis = np.array([np.sin(lean), 0.19, np.cos(lean)])
    axis /= np.linalg.norm(axis)
    dip = -0.25 * np.sin(np.pi * np.clip((s + 0.12) / 1.18, 0, 1)) ** 0.5 + 0.0
    yb = -(float(_beam((PADDLE_STATION + rel) / (LENGTH / 2))) + 0.25)
    surf = np.array([x, yb, 0.0])
    tip = surf + axis * (dip / axis[2])
    yaw = np.radians(-52)                                          # the face turned to the camera
    face = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    face -= axis * (face @ axis)
    face /= np.linalg.norm(face)
    return dict(s=s, boat_x=float(boat_x), tip=tip, axis=axis, face=face, blade=surf)


def _paddle_matrix(P):
    z = P["axis"]
    x = P["face"]
    y = np.cross(z, x)
    return np.stack([x, y, z], 1)


# ═════════════════════════════════════════════════════════════════════════════════════════
# water
# ═════════════════════════════════════════════════════════════════════════════════════════
def _ripple_tile(n, size, peak, width, aniso, seed, wind=(0.35, 1.0)):
    """A seamless height field by inverse FFT (metres `size` across), as gradient mip levels with
    unit rms slope."""
    rng = np.random.default_rng([SEED, seed])
    k = np.fft.fftfreq(n, d=size / n)                    # cycles per metre
    KX, KY = np.meshgrid(k, k)
    K = np.hypot(KX, KY) + 1e-9
    d = np.array(wind) / np.linalg.norm(wind)
    along = np.abs(KX * d[0] + KY * d[1]) / K
    amp = np.exp(-((np.log(K * peak) / width) ** 2)) * (1 - aniso + aniso * along**4) / K**1.6
    amp[0, 0] = 0
    F = amp * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    gx = np.real(np.fft.ifft2(F * 2j * np.pi * KX))
    gy = np.real(np.fft.ifft2(F * 2j * np.pi * KY))
    rms = np.sqrt(np.mean(gx**2 + gy**2))
    g = np.stack([gx, gy], -1).astype(np.float32) / np.float32(rms)
    mips = [g]
    while mips[-1].shape[0] > 4:
        a = mips[-1]
        mips.append((a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4)
    return size, mips


def _sample_wrap(img, x, y):
    n = img.shape[0]
    x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = (x - x0).astype(np.float32), (y - y0).astype(np.float32)
    if img.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    x0 %= n
    y0 %= n
    x1, y1 = (x0 + 1) % n, (y0 + 1) % n
    a, b, c, d = img[y0, x0], img[y0, x1], img[y1, x0], img[y1, x1]
    top = a + (b - a) * fx
    return top + (c + (d - c) * fx - top) * fy


def _ripples(tile, x, y, foot):
    """Gradient of the tile at world (x, y), taken from the mip level matching the pixel footprint."""
    size, mips = tile
    n = mips[0].shape[0]
    lvl = np.clip(np.log2(np.maximum(foot / (size / n), 1e-6)), 0, len(mips) - 1.001)
    out = np.zeros(x.shape + (2,), np.float32)
    li = np.floor(lvl).astype(np.int8)
    for k in np.unique(li):
        sel = li == k
        t = (lvl[sel] - k).astype(np.float32)[:, None]
        vals = []
        for j in (k, k + 1):
            nj = mips[j].shape[0]
            vals.append(_sample_wrap(mips[j], x[sel] / size * nj, y[sel] / size * nj))
        out[sel] = vals[0] * (1 - t) + vals[1] * t
    return out


class _Splash:
    """The disturbance a stroke makes, as functions of world (x, y): height, slope, foam."""

    def __init__(self, P):
        s = self.s = P["s"]
        self.P = P
        b = P["blade"]
        self.entry = stroke(0.06)["blade"]
        self.strength = float(smooth(0.03, 0.55, s))
        # eddies shed from the two edges of the blade, left behind in the water
        self.eddies = []
        for born, side, size in ((0.16, 1, 0.12), (0.22, -1, 0.14), (0.46, 1, 0.14), (0.55, -1, 0.17)):
            if s <= born:
                continue
            age = s - born
            o = stroke(born)["blade"]
            c = o[:2] + np.array([0.13 + 0.62 * age, side * (0.11 + 0.13 * age) - 0.12 * age])
            self.eddies.append((c, size * (0.55 + 0.9 * min(age, 0.5)), side, float(smooth(0, 0.14, age) * (1 - 0.45 * smooth(0.3, 0.9, age)))))
        # foam shed along the blade's path and thrown backward
        self.blobs = []
        rng = np.random.default_rng([SEED, 441])
        for tau in np.linspace(0.07, 0.97, 60):
            j = rng.normal(size=4)
            if tau > s:
                continue
            age = s - tau
            o = stroke(tau)["blade"]
            c = o[:2] + np.array([0.08 + (0.95 + 0.25 * j[0]) * age, 0.065 * j[1] - 0.28 * age + 0.22 * age * j[2]])
            self.blobs.append((c, 0.075 + 0.20 * age + 0.012 * abs(j[3]), 1.0 * float(np.exp(-age * 0.8))))
        c = b[:2] + np.array([0.09, 0.0])
        self.blobs.append((c, 0.07 + 0.05 * self.strength, 1.0 * float(smooth(0.03, 0.2, s))))

    def flow(self, x, y):
        """Unit direction of the surface water's motion: thrown back, wound into the eddies,
        sliding along the hull, never quite straight."""
        s = self.s
        b = self.P["blade"]
        vx = np.ones_like(x)
        vy = 0.17 * np.sin(6.3 * x + 3.1 * y + 2.0 * s) + 0.10 * np.sin(15.0 * x - 8.0 * y - 3.0 * s)
        # spreading out behind the blade
        dx, dy = x - b[0], y - b[1]
        vy = vy + 0.9 * dy / 0.3 * np.exp(-((dx - 0.25) / 0.45) ** 2 - (dy / 0.35) ** 2)
        for c, r0, side, k in self.eddies:
            ex, ey = x - c[0], y - c[1]
            r = np.hypot(ex, ey) + 1e-5
            g = 3.4 * k * np.exp(-((r / r0 - 0.65) ** 2) / 0.5) * np.minimum(r / (0.3 * r0), 1)
            # counter-clockwise for side +1, with a slight inward spiral
            vx = vx + g * (-side * ey - 0.28 * ex) / r
            vy = vy + g * (side * ex - 0.28 * ey) / r
        # the bow's spreading arms
        bow = self.P["boat_x"] - LENGTH / 2 * 0.90
        xi = x - bow
        arm = np.exp(-(((np.abs(y) - (0.06 + xi * 0.36)) / 0.16) ** 2)) * smooth(0.0, 0.3, xi) * np.exp(-np.clip(xi, 0, None) / 1.2)
        vy = vy + arm * 0.36 * np.sign(y)
        n = np.hypot(vx, vy) + 1e-6
        return vx / n, vy / n

    def field(self, x, y):
        """height, gx, gy, foam at world points (arrays); zero far from the boat."""
        bx = self.P["boat_x"]
        near = (x > bx - LENGTH) & (x < bx + 5.0) & (np.abs(y + 0.3) < 3.2)
        out = [np.zeros_like(x) for _ in range(4)]
        for dst, val in zip(out, self._field(x[near], y[near])):
            dst[near] = val
        return out

    def _field(self, x, y):
        s = self.s
        h = np.zeros_like(x)
        gx = np.zeros_like(x)
        gy = np.zeros_like(x)
        foam = np.zeros_like(x)
        # rings from the catch, and fainter ones round the blade now
        for centre, age, amp, wl in ((self.entry, s - 0.04, 0.0070, 0.23), (self.P["blade"], 0.35 * min(s / 0.1, 1), 0.0040, 0.15),
                                     (stroke(0.45)["blade"] + np.array([0.15, 0, 0]), s - 0.45, 0.0050, 0.19)):
            if age <= 0:
                continue
            dx, dy = x - centre[0], y - centre[1]
            r = np.hypot(dx, dy) + 1e-6
            R = 0.12 + 1.15 * age
            env = np.exp(-(((r - R) / (0.16 + 0.3 * age)) ** 2)) * amp * np.exp(-age * 1.0) * min(age / 0.05, 1)
            k = 2 * np.pi / wl
            r = r + 0.035 * np.sin(5 * x + 8 * y) + 0.018 * np.sin(17 * x - 11 * y + 4 * s)
            env = env * (0.65 + 0.35 * np.sin(7 * x - 5 * y + 1.3))
            h += env * np.sin(k * (r - R))
            dh = env * k * np.cos(k * (r - R))
            gx += dh * dx / r
            gy += dh * dy / r
        # the mound the blade shoves up behind it and the hollow in front
        b = self.P["blade"]
        power = self.strength * (1 - 0.5 * float(smooth(0.88, 1.0, s)))
        for off, amp, rx, ry in ((0.14, 0.050, 0.095, 0.15), (-0.12, -0.026, 0.09, 0.13)):
            dx, dy = x - b[0] - off, y - b[1]
            g = amp * power * np.exp(-((dx / rx) ** 2) - (dy / ry) ** 2)
            h += g
            gx += g * (-2 * dx / rx**2)
            gy += g * (-2 * dy / ry**2)
        for c, r0, side, k in self.eddies:
            dx, dy = x - c[0], y - c[1]
            r = np.hypot(dx, dy) + 1e-6
            q = r / r0
            th = np.arctan2(dy, dx)
            window = np.exp(-(q**2) / 1.6)
            phase = 2 * th * side + 9.5 * q - 9.0 * s * 1.0
            arm = np.cos(phase)
            amp = 0.0034 * k
            dimple = -0.007 * k * np.exp(-((q / 0.45) ** 2))
            h += dimple + amp * arm * window * np.minimum(q * 2, 1)
            dr = (-9.5 / r0 * np.sin(phase) - 2 * q / (1.6 * r0) * arm) * window * np.minimum(q * 2, 1) * amp
            dr += dimple * (-2 * q / (0.45**2 * r0))
            dth = -2 * side * np.sin(phase) * window * amp * np.minimum(q * 2, 1) / r
            gx += dr * dx / r - dth * dy / r
            gy += dr * dy / r + dth * dx / r
            foam += k * 0.30 * np.exp(-(((q - 0.72) / 0.50) ** 2)) * (0.45 + 0.55 * smooth(-0.3, 0.95, np.cos(phase + 0.6)))
        for c, r, w in self.blobs:
            d2 = ((x - c[0]) ** 2 + ((y - c[1]) * 1.25) ** 2) / r**2
            foam = 1 - (1 - foam) * (1 - 0.82 * w * np.exp(-d2 * 1.2))
        # the water thrown back: a long ragged plume of aerated water streaming from the blade
        reach = 0.12 + 1.15 * float(smooth(0.05, 0.95, s))
        dx = x - b[0] - 0.04
        along = dx / reach
        yc = b[1] - 0.20 * np.clip(dx, 0, None) + 0.035 * np.sin(8.5 * dx - 7 * s) * np.clip(dx * 3, 0, 1)
        width = 0.075 + 0.17 * np.clip(dx, 0, None)
        plume = (smooth(-0.04, 0.08, dx) * (1 - smooth(0.55, 1.25, along))
                 * np.exp(-(((y - yc) / width) ** 2)))
        clumps = 0.70 + 0.30 * np.sin(11 * dx - 9 * s + 14 * y) * np.sin(23 * y + 5 * dx)
        foam += float(smooth(0.04, 0.30, s)) * 1.0 * plume * clumps
        # the boat's own wake: crests leaving the bow, a ripple along the side
        bx = self.P["boat_x"]
        bow = bx - LENGTH / 2 * 0.90
        xi = x - bow
        side = np.abs(y) - (0.06 + xi * 0.36)
        mask = smooth(0.0, 0.35, xi) * np.exp(-np.clip(xi, 0, None) / 3.0)
        for off, a in ((0.0, 0.012), (-0.22, 0.007)):
            e = np.exp(-(((side - off) / 0.065) ** 2)) * a * mask
            h += e
            dd = e * (-2 * (side - off) / 0.065**2)
            gy += dd * np.sign(y)
            gx += dd * -0.36
        foam += 0.50 * np.exp(-((side / 0.085) ** 2)) * mask * np.exp(-np.clip(xi, 0, None) / 0.9)
        local = x - bx
        gap = np.abs(y) - waterline_halfwidth(local)
        near = (waterline_halfwidth(local) > 0) * np.exp(-np.clip(gap, 0, None) / 0.035)
        foam += 0.34 * near * (0.45 + 0.55 * np.exp(-((local + LENGTH * 0.38) / 0.5) ** 2))
        return h, gx, gy, np.clip(foam, 0, 1)


def _fibres(splash, x, y, foot, grain, T):
    """Thin strands following the water's motion (line integral convolution of fine noise along the
    flow): 0..1 per point, about half of it gaps."""
    out = np.zeros((2, len(x)), np.float32)
    for oct_, (size, step, n) in enumerate(((0.0085, 0.0085, 26), (0.024, 0.022, 16))):
        acc = np.zeros(len(x), np.float32)
        weight = 0.0
        for direction in (-1.0, 1.0):
            px, py = x.copy(), y.copy()
            for i in range(n // 2):
                w = 1.0 - i / (n / 2 + 1)
                v = _sample_wrap(grain, (px - 0.22 * T) / size + 97 * oct_, py / size + 31 * oct_)
                acc += w * v
                weight += w
                vx, vy = splash.flow(px, py)
                px = px + direction * step * vx
                py = py + direction * step * vy
        a = acc / weight
        a = (a - a.mean()) / (a.std() + 1e-6)
        # far away the strands are finer than a pixel: they become an even veil
        fade = smooth(size * 0.8, size * 2.4, foot)
        out[oct_] = a * (1 - fade)
    z = 0.78 * out[0] + 0.50 * out[1]
    # broken into threads of bubbles, with clear water between
    speck = _sample_wrap(grain, (x - 0.22 * T) / 0.011 + 211, y / 0.011 + 57) - 0.5
    return smooth(0.05, 1.85, z + 1.5 * speck * smooth(-0.2, 0.8, z))


def _raster(tris_uvz, cols, w, h, y0):
    """Painter's raster of projected triangles (far first) into an RGBA float image of rows y0.."""
    im = Image.new("RGBA", (w, h - y0), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    order = np.argsort(-tris_uvz[:, :, 2].mean(1))
    pts = tris_uvz[:, :, :2] - np.array([0, y0])
    if cols.shape[1] == 3:
        cols = np.c_[cols, np.ones(len(cols))]
    cols = np.c_[cols[:, :3] * cols[:, 3:], cols[:, 3]]               # premultiplied
    c8 = (np.clip(cols, 0, 1) * 255).astype(np.uint8)
    for i in order:
        p = pts[i]
        d.polygon([(p[0, 0], p[0, 1]), (p[1, 0], p[1, 1]), (p[2, 0], p[2, 1])], fill=tuple(c8[i].tolist()))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255


def _reach(alpha, pad):
    """The slices of an image holding anything, grown by `pad` pixels."""
    r = np.flatnonzero(alpha.max(1) > 0)
    c = np.flatnonzero(alpha.max(0) > 0)
    if not len(r):
        return slice(0, 1), slice(0, 1)
    return slice(max(r[0] - pad, 0), r[-1] + pad), slice(max(c[0] - pad, 0), c[-1] + pad)


def _tri_colours(mob):
    """A lit colour per triangle of a textured mesh, for its reflection and its underwater part."""
    V, F, uv = mob.points, mob.triangles, mob.uvs
    tex = mob.paint.texture
    th, tw = tex.shape[:2]
    c = uv[F].mean(1)
    col = tex[np.clip((c[:, 1] * (th - 1)).astype(int), 0, th - 1), np.clip((c[:, 0] * (tw - 1)).astype(int), 0, tw - 1), :3] / 255.0
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    lam = np.clip(n @ SUN, 0, 1)
    return col * (0.42 + 0.75 * lam)[:, None]


class _Water:
    def __init__(self):
        self.k = m.config.pixel_width / 1080
        k = self.k
        self.W, self.H = m.config.pixel_width, m.config.pixel_height
        self.y0 = int(HORIZON_V * k) + 1
        u = (np.arange(self.W) + 0.5) / k
        v = (np.arange(self.y0, self.H) + 0.5) / k
        U, Vv = np.meshgrid(u, v)
        D = FWD[None, None] + RIGHT * ((U - 540) / FPX)[..., None] - UP * ((Vv - 960) / FPX)[..., None]
        D /= np.linalg.norm(D, axis=-1, keepdims=True)
        self.D = D.astype(np.float32)
        t = np.minimum(EYE[2] / np.maximum(-D[..., 2], 1e-5), 1500.0)
        self.t = t.astype(np.float32)
        self.x = (EYE[0] + t * D[..., 0]).astype(np.float32)
        self.y = (EYE[1] + t * D[..., 1]).astype(np.float32)
        px = t / (FPX * k)
        self.foot = (px / np.sqrt(np.clip(-D[..., 2], 0.01, 1))).astype(np.float32)
        self.swell = _ripple_tile(512, 9.0, 0.95, 0.55, 0.55, 411)
        self.chop = _ripple_tile(512, 3.7, 0.27, 0.65, 0.35, 413)
        self.fine = _ripple_tile(512, 1.3, 0.085, 0.6, 0.3, 417)
        self.patch = _ripple_tile(256, 40.0, 7.0, 0.7, 0.85, 415, wind=(0.1, 1.0))
        g_ = np.random.default_rng([SEED, 431]).random((512, 512)).astype(np.float32)
        self.grain = g_
        # the mesh: a grid in screen space laid on the water, finer toward the horizon
        vs = [HORIZON_V + 0.6]
        while vs[-1] < 1990:
            gap = vs[-1] - HORIZON_V
            vs.append(vs[-1] + float(np.clip(gap * 0.06, 0.5, 4.0)))
        us = np.arange(-60, 1141, 4.0)
        U, Vv = np.meshgrid(us, np.array(vs), indexing="ij")
        D = FWD[None, None] + RIGHT * ((U - 540) / FPX)[..., None] - UP * ((Vv - 960) / FPX)[..., None]
        t = np.minimum(EYE[2] / np.maximum(-D[..., 2], 1e-6), 3000.0)
        self.base = (EYE + D * t[..., None]).reshape(-1, 3)
        self.base[:, 2] = 0
        self.F = _grid(len(us), len(vs))

    def mesh_points(self, splash):
        P = self.base.copy()
        x, y = P[:, 0], P[:, 1]
        h, *_ = splash.field(x, y)
        near = np.exp(-np.maximum(np.hypot(x, y) - 4, 0) / 3)
        h = h + 0.005 * np.sin(5.1 * x + 3.3 * y + 4 * splash.s) * np.sin(2.3 * x - 4.7 * y) * near
        P[:, 2] = h
        u, v, _ = project(P)
        uv = np.stack([u / 1080, v / 1920], -1)
        local = x - splash.P["boat_x"]
        inside = np.abs(y) < waterline_halfwidth(local) - 0.014
        P[inside, 2] = -0.7
        return P, np.clip(uv, 0, 1)

    def texture(self, splash, mobs):
        s = splash.s
        x, y, D, foot = self.x, self.y, self.D, self.foot
        T = s * STROKE_SECONDS
        # wind lanes: glassy water between ruffled bands
        lanes = _ripples(self.patch, x + 7.0, y + 3.0, foot)[..., 0]
        ruff = smooth(-0.7, 1.1, lanes)
        far = smooth(5.0, 30.0, self.t)
        g = _ripples(self.swell, x - 0.12 * T, y - 0.22 * T, foot) * (0.030 + 0.030 * ruff)[..., None]
        g += _ripples(self.chop, x + 0.10 * T, y - 0.16 * T, foot) * (0.014 + 0.030 * ruff * (1 - 0.4 * far))[..., None]
        g += _ripples(self.fine, x - 0.05 * T, y + 0.09 * T, foot) * (0.006 + 0.016 * ruff)[..., None]
        g /= (1 + np.maximum(self.t - 9, 0) / 16)[..., None]          # the far water lies flatter: it mirrors the shore
        h, sx, sy, foam = splash.field(x, y)
        gx, gy = g[..., 0] + sx, g[..., 1] + sy
        n = np.stack([-gx, -gy, np.ones_like(gx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        cos = np.clip(-(D * n).sum(-1), 0.02, 1)
        R = D + 2 * cos[..., None] * n
        rz = np.abs(R[..., 2]) + 0.006                       # ripples lift the grazing reflections
        env = env_sample(R[..., 0], R[..., 1], rz)
        F = np.clip(0.045 + 0.955 * (1 - cos) ** 3.2, 0, 1)
        # the body of the water: deep green-blue, greener where you look down into it
        down = smooth(0.18, 0.62, -D[..., 2])
        body = _mix(np.broadcast_to(rgb("#12414C").astype(np.float32), D.shape), rgb("#08262A").astype(np.float32), down)
        sunface = np.clip((n @ SUN.astype(np.float32)) - SUN[2], -0.15, 0.15)
        body = body * (1 + 1.6 * sunface)[..., None] + rgb("#0C3A36") * np.clip(h * 14, 0, 0.8)[..., None]
        col = _mix(body, env * 0.96, F)

        k = self.k
        W, H, y0 = self.W, self.H, self.y0
        rows, cols = x.shape
        jj, ii = np.mgrid[0:rows, 0:cols].astype(np.float32)
        # reflections of the boat and paddle: mirrored geometry, shaken by the ripples
        tris, tcol, wet, wcol, wdep = [], [], [], [], []
        for mob in mobs:
            V = mob.points
            F3 = mob.triangles
            c = _tri_colours(mob)
            zc = V[F3][:, :, 2]
            above = zc.max(1) > 0.0
            Vm = V.copy()
            Vm[:, 2] = -np.maximum(Vm[:, 2], 0)
            u, v, d = project(Vm)
            q = np.stack([u * k, v * k, d], -1)[F3[above]]
            tris.append(q)
            # high things (the long shaft) fade out of the broken reflection
            fade = np.exp(-np.clip(zc.mean(1)[above] - 0.26, 0, None) / 0.20)
            tcol.append(np.c_[c[above], fade])
        refl = _raster(np.concatenate(tris), np.concatenate(tcol), W, H, y0)
        bend = np.stack([(R[..., 0] - 0) , R[..., 1]], -1)
        # offset in pixels from the slope: sideways small, vertical long
        flat_n = np.array([0.0, 0.0, 1.0], np.float32)
        del bend, flat_n
        amp = 250.0 * k / (1 + 0.04 * self.t)
        du = (gx * RIGHT[0] + gy * RIGHT[1]) * amp * 0.55
        dv = (gx * FWD[0] + gy * FWD[1]) * amp * 1.5
        qx = np.clip(ii + du, 0, cols - 1.001)
        qy = np.clip(jj + dv, 0, rows - 1.001)
        box = _reach(refl[..., 3], int(150 * k))               # only where a reflection can land
        smp = _bilinear(refl, qx[box], qy[box])
        smp += _bilinear(refl, qx[box], np.clip(qy[box] + 5 * k, 0, rows - 1.001))
        smp += _bilinear(refl, qx[box], np.clip(qy[box] - 5 * k, 0, rows - 1.001))
        full_ = np.zeros((rows, cols, 4), np.float32)
        full_[box] = smp / 3
        smp = full_
        a = smp[..., 3]
        rc = smp[..., :3] / np.maximum(a, 1e-3)[..., None]
        rc = _mix(rc * 0.74, body, np.full(a.shape, 0.18, np.float32))
        col = _mix(col, rc, np.clip(a * (0.62 + 0.5 * F), 0, 0.88))

        # shade: the hull's shadow and the dark seam where it meets the water
        local = x - splash.P["boat_x"]
        shade = np.zeros_like(x)
        for hh, wgt in ((0.05, 0.4), (0.16, 0.35), (0.28, 0.25)):
            qx_, qy_ = local + SUN[0] / SUN[2] * hh, y + SUN[1] / SUN[2] * hh
            w_ = waterline_halfwidth(qx_)
            shade += wgt * smooth(-0.02, 0.07, w_ + 0.03 - np.abs(qy_)) * (w_ > 0)
        wl = waterline_halfwidth(local)
        gap = np.abs(y) - wl
        contact = np.where(wl > 0, np.exp(-np.clip(gap, 0, None) / 0.06), 0)
        col *= (1 - 0.40 * shade - 0.42 * contact)[..., None]

        # under water: the blade seen through the surface, bent and fading with depth
        pad = mobs[-1]
        V, F3 = pad.points, pad.triangles
        c = _tri_colours(pad)
        zc = V[F3][:, :, 2].mean(1)
        sub = zc < 0.004
        if sub.any():
            Vr = V.copy()
            Vr[:, 2] = np.minimum(Vr[:, 2], 0) * 0.72
            u, v, d = project(Vr)
            q = np.stack([u * k, v * k, d], -1)[F3[sub]]
            depth = np.clip(-zc[sub], 0, 1)[:, None]
            t_ = np.exp(-depth * 3.2)
            cc = c[sub] * np.array([0.55, 0.92, 0.86]) * t_ + rgb("#0F4A48") * (1 - t_)
            under = _raster(q, cc, W, H, y0)
            qx = np.clip(ii + du * 0.22, 0, cols - 1.001)
            qy = np.clip(jj + dv * 0.12, 0, rows - 1.001)
            smp = _bilinear(under, qx, qy)
            a = smp[..., 3]
            uc = smp[..., :3] / np.maximum(a, 1e-3)[..., None]
            col = _mix(col, uc, np.clip(a * (0.86 - 0.6 * F), 0, 1))

        # foam and spray on the surface: a soft milky cloud made of fine strands that follow the flow
        sunlit = np.clip(0.88 + 3.0 * sunface - 0.30 * shade, 0.50, 1.08)
        sel = (foam > 0.012) & (foot < 0.08)
        strands = np.zeros_like(x)
        if sel.any():
            strands[sel] = _fibres(splash, x[sel], y[sel], foot[sel], self.grain, T)
        thick = np.clip(foam, 0, 1)
        col = _mix(col, rgb("#78BFC0").astype(np.float32) * np.clip(sunlit, 0, 1)[..., None], np.clip(thick * 0.34, 0, 0.34))
        cloud = smooth(0.02, 0.80, thick)
        cover = np.clip(cloud * (0.12 + 1.05 * strands) + 0.30 * smooth(0.55, 1.0, thick) * strands, 0, 0.92)
        fc = rgb("#EAF6F4")[None, None] * sunlit[..., None]
        col = _mix(col, fc.astype(np.float32), cover)

        # sun sparkle on the steep little faces, and haze with distance
        spark = np.clip((_ripples(self.chop, x * 1.7 + 3.1, y * 1.7 - T * 0.2, foot * 1.7)[..., 1] - 2.3) * 1.2, 0, 1)
        col = col + (spark * ruff * (1 - far) * 0.30)[..., None] * rgb("#FFE9C4")
        hz = 1 - np.exp(-np.maximum(self.t - 25, 0) / 420.0)
        col = _mix(col, rgb("#B9C2C6").astype(np.float32), hz * 0.55)
        # a soft darkening toward the bottom corners keeps the eye on the stroke
        vg = smooth(1450, 1920, (np.arange(y0, H)[:, None] + 0.5) / k) * 0.14
        col = col * (1 - vg)[..., None]
        full = np.zeros((H, W, 3), np.float32)
        full[y0:] = col
        full[:y0] = col[:1]
        full += ((noise(H, W, 1, 451) - 0.5) / 220)[..., None].astype(np.float32)
        return _rgba(full)


# ═════════════════════════════════════════════════════════════════════════════════════════
# spray
# ═════════════════════════════════════════════════════════════════════════════════════════
def _ico():
    p = (1 + 5**0.5) / 2
    V = np.array([[-1, p, 0], [1, p, 0], [-1, -p, 0], [1, -p, 0], [0, -1, p], [0, 1, p], [0, -1, -p], [0, 1, -p],
                  [p, 0, -1], [p, 0, 1], [-p, 0, -1], [-p, 0, 1]], float)
    V /= np.linalg.norm(V[0])
    F = np.array([[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2],
                  [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11],
                  [6, 2, 10], [8, 6, 7], [9, 8, 1]])
    return V, F


class _Drops:
    """Droplets flung backward from the blade on ballistic paths (constant topology)."""

    N = 2600

    def __init__(self):
        rng = np.random.default_rng([SEED, 461])
        n = self.N
        self.born = np.sort(rng.uniform(0.07, 0.98, n))
        spray = rng.random(n)
        self.v = np.stack([rng.gamma(3.0, 0.27, n) + 0.15, rng.normal(-0.22, 0.28, n), rng.gamma(3.2, 0.33, n) + 0.2], -1)
        fine = spray < 0.86
        self.r = np.where(fine, rng.uniform(0.0012, 0.0032, n), rng.gamma(2.0, 0.0012, n) + 0.0028)
        self.r = np.minimum(self.r, 0.0065) * 0.56
        self.off = np.stack([rng.uniform(0.02, 0.12, n), rng.normal(0, 0.075, n), rng.uniform(0.0, 0.05, n)], -1)
        self.origin = np.array([stroke(t)["blade"] for t in self.born])
        self.V0, self.F0 = _ico()
        self.F = (self.F0[None] + (np.arange(n) * len(self.V0))[:, None, None]).reshape(-1, 3)
        top = np.clip(self.V0[:, 2] * 0.5 + 0.5, 0, 1)
        base = _mix(np.broadcast_to(rgb("#8FD0DC"), (12, 3)), rgb("#FFFFFF"), top**0.7)
        alpha = np.repeat(rng.uniform(0.25, 0.72, n), 12)
        self.colors = np.c_[np.tile(base, (n, 1)), alpha]

    def points(self, s):
        a = (s - self.born) * STROKE_SECONDS * 0.75
        g = np.array([0, 0, -9.81])
        p = self.origin + self.off + self.v * a[:, None] + 0.5 * g * (a**2)[:, None]
        vel = self.v + g * a[:, None]
        alive = (a > 0) & (p[:, 2] > 0.004)
        speed = np.linalg.norm(vel, axis=1)
        t = vel / speed[:, None]
        stretch = 1 + np.clip(speed * 4.2, 0, 14) * np.clip(1.25 - self.r / 0.0033, 0.28, 1)
        r = self.r * alive
        V = self.V0[None] * r[:, None, None]
        along = np.einsum("nvk,nk->nv", V, t)
        V = V + along[..., None] * (stretch - 1)[:, None, None] * t[:, None, :]
        return (V + p[:, None, :]).reshape(-1, 3)


def _strands(h, w, seed, long=150, fine=3, wander=14.0):
    """0..1 fine fibres running along the picture's width, wandering and breaking up."""
    cols = w // long + 3
    r = np.random.default_rng([SEED, seed]).random((h // fine + 12, cols))
    base = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize((cols * long, (h // fine + 12) * fine), Image.BICUBIC), float) / 255
    yy, xx = np.mgrid[0:h, 0:w]
    warp = (fbm(h, w, 96, seed + 1, 3) - 0.5) * 2 * wander + (fbm(h, w, 24, seed + 2, 2) - 0.5) * wander * 0.4
    iy = np.clip((yy + warp + 14).astype(int), 0, base.shape[0] - 1)
    a = base[iy, xx]
    return smooth(0.50, 0.86, a)


def _spray_texture(w=512, h=256, seed=471):
    """A soft drift of spray: fine strands with gaps inside a cloudy outline."""
    yy, xx = np.mgrid[0:h, 0:w]
    xx, yy = xx / w * 2 - 1, yy / h * 2 - 1
    cloud = fbm(h, w, 64, seed, 5)
    r = np.hypot(xx, yy + 0.35 * xx**2 - 0.1)
    env = np.clip(1 - r, 0, 1) ** 1.1 * smooth(0.30, 0.75, cloud) * 1.6
    f = np.maximum(_strands(h, w, seed + 3, 90, 3, 20), 0.8 * _strands(h, w, seed + 9, 55, 2, 12))
    speck = smooth(0.78, 0.93, noise(h, w, 3, seed + 5)) * np.clip(1 - r * 1.05, 0, 1)
    a = np.clip(env * (0.10 + 0.90 * f) + speck * 0.7, 0, 1)
    return _rgba(np.ones((h, w, 3)) * rgb("#EEF9FA"), a * 0.85)


class _Sheet:
    """The water the blade throws backward: a few thin, see-through veils of fine strands."""

    NU, NV = 30, 22
    LANES = (-1.0, -0.2, 0.55, 1.25)

    def __init__(self):
        h, w = 384, 640
        yy, xx = np.mgrid[0:h, 0:w]
        u, v = xx / w, yy / h
        self.tex = []
        for i in range(len(self.LANES)):
            s0 = 481 + 20 * i
            f = np.maximum(_strands(h, w, s0, 170, 3, 22), 0.75 * _strands(h, w, s0 + 7, 80, 2, 12))
            cloud = fbm(h, w, 90, s0 + 11, 4)
            edge = np.clip(np.sin(np.pi * v), 0, 1) ** 1.2
            tail = 1 - smooth(0.35 + 0.55 * fbm(h, w, 40, s0 + 13, 3), 1.0, u)
            head = smooth(0.0, 0.10, u)
            beads = smooth(0.74, 0.90, noise(h, w, 4, s0 + 15)) * smooth(0.35, 0.8, u) * (1 - smooth(0.85, 1.0, u))
            a = edge * head * (tail * smooth(0.22, 0.72, cloud) * (0.06 + 1.15 * f) + 0.7 * beads)
            img = _mix(np.broadcast_to(rgb("#A9DFE3"), (h, w, 3)), rgb("#FFFFFF"), smooth(0.2, 0.9, f))
            self.tex.append(_rgba(img, np.clip(a, 0, 0.85)))
        U, V = np.meshgrid(np.linspace(0, 1, self.NU), np.linspace(0, 1, self.NV), indexing="ij")
        self.U, self.V = U, V
        self.uv = np.stack([U, V], -1).reshape(-1, 2)
        self.F = _grid(self.NU, self.NV)

    def points(self, P, lane):
        s = P["s"]
        b = P["blade"]
        k = float(smooth(0.05, 0.38, s) * (1 - smooth(0.9, 1.0, s)))
        U, V = self.U, self.V
        spread = (V - 0.5)
        length, height = (0.46 + 0.28 * s - 0.05 * abs(lane)) * k, (0.19 + 0.05 * lane) * k
        wob = 0.025 * np.sin(11 * V + 7 * U + 9 * s + 2 * lane)
        x = b[0] + 0.07 + U * length * (1.0 - 0.9 * spread**2) + 0.02 * lane
        y = b[1] + spread * (0.20 + 0.30 * U) + lane * 0.05 * U - 0.03 - 0.20 * U
        z = np.maximum(4 * height * U * (1 - 0.82 * U) * np.sin(np.pi * (0.12 + 0.76 * V)) + wob * U, -0.005)
        return np.stack([x, y, z], -1).reshape(-1, 3)


# ═════════════════════════════════════════════════════════════════════════════════════════
# arrows
# ═════════════════════════════════════════════════════════════════════════════════════════
def glow_arrow(points3d, colour, width=12.0, head=56.0, depth=0.60):
    """A thin glowing arrow through world points (a smooth curve), drawn in front of everything."""
    k = m.config.pixel_width / 1080
    u, v, _ = project(np.asarray(points3d, float))
    p = np.stack([u, v], -1)
    t = np.linspace(0, 1, 200)[:, None]
    if len(p) == 3:
        c = 2 * p[1] - (p[0] + p[2]) / 2
        path = (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c + t**2 * p[2]
    else:
        path = p[0] + (p[-1] - p[0]) * t
    pad = 70
    lo = path.min(0) - pad
    hi = path.max(0) + pad
    S = 3 * k
    size = tuple(((hi - lo) * S).astype(int) + 1)
    q = (path - lo) * S
    tip = q[-1]
    dirn = q[-1] - q[-8]
    dirn /= np.linalg.norm(dirn)
    side = np.array([-dirn[1], dirn[0]])
    HL = head * S
    seg = np.linalg.norm(np.diff(q, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    keep = cum < cum[-1] - HL * 0.62
    shaft = q[keep]
    n = len(shaft)
    d_ = np.gradient(shaft, axis=0)
    d_ /= np.linalg.norm(d_, axis=1, keepdims=True)
    nrm = np.stack([-d_[:, 1], d_[:, 0]], -1)
    w = (0.30 + 0.70 * np.linspace(0, 1, n) ** 0.7)[:, None] * width * S / 2     # tapering tail
    poly = np.vstack([shaft + nrm * w, (shaft - nrm * w)[::-1]])
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    d.polygon([tuple(a) for a in poly], fill=255)
    base = tip - dirn * HL
    notch = tip - dirn * HL * 0.70
    d.polygon([tuple(tip), tuple(base + side * HL * 0.48), tuple(notch), tuple(base - side * HL * 0.48)], fill=255)
    out = (max(size[0] // 3, 1), max(size[1] // 3, 1))
    core = np.asarray(mask.resize(out, Image.LANCZOS), float) / 255
    g1 = np.asarray(mask.filter(ImageFilter.GaussianBlur(5 * S)).resize(out, Image.LANCZOS), float) / 255
    g2 = np.asarray(mask.filter(ImageFilter.GaussianBlur(17 * S)).resize(out, Image.LANCZOS), float) / 255
    shadow = np.asarray(mask.filter(ImageFilter.GaussianBlur(9 * S)).resize(out, Image.LANCZOS), float) / 255
    hot = np.asarray(mask.filter(ImageFilter.MinFilter(int(3 * k) * 2 + 1)).filter(ImageFilter.GaussianBlur(1.4 * S)).resize(out, Image.LANCZOS), float) / 255
    c = rgb(colour)
    under = np.clip(shadow * 0.80, 0, 0.5)                          # a soft dark seat, for contrast
    glow = np.clip(g1 * 0.85 + g2 * 0.95, 0, 0.82)
    a = under
    col = np.ones(core.shape + (3,)) * rgb("#041218")
    for layer_a, layer_c in ((glow, np.broadcast_to(c, col.shape)), (core, _mix(np.broadcast_to(c, col.shape), rgb("#FFFFFF"), hot * 0.55))):
        na = layer_a + a * (1 - layer_a)
        col = (layer_c * layer_a[..., None] + col * (a * (1 - layer_a))[..., None]) / np.maximum(na, 1e-4)[..., None]
        a = na
    return _screen_quad(lo[0], lo[1], lo[0] + size[0] / S, lo[1] + size[1] / S, depth, _rgba(col, a))


def _arrow_points(P):
    b = P["blade"]
    water = [b + [0.02, -0.50, 0.015], b + [0.23, -0.64, 0.040], b + [0.45, -0.60, 0.015]]
    u = np.array([0.93, 0.765])                        # on the dark planking: from the stern, short of the shaft
    boat = hull_points(u, -0.92 * np.ones(2)) + [P["boat_x"], -0.05, 0.0]
    return water, boat


# ═════════════════════════════════════════════════════════════════════════════════════════
# the set
# ═════════════════════════════════════════════════════════════════════════════════════════
def _move(mob, pts):
    mob.points = np.asarray(pts, float)


class Lake:
    """Static parts built once; `pose(s)` moves the boat and paddle and swaps the water and spray."""

    def __init__(self, s: float = 0.0):
        self.sky = backdrop()
        self.canoe = canoe_parts()
        self._canoe0 = [p.points.copy() for p in self.canoe]
        V, F, uv, tex = paddle_mesh()
        self._pad0 = V
        self.paddle = textured(V, F, uv, tex, roughness=0.24, reflectance=0.5)
        self._water = _Water()
        self._drops = _Drops()
        self._sheet = _Sheet()
        self._spray_tex = _spray_texture()
        first = stroke(s)
        splash = _Splash(first)
        pts, uvs = self._water.mesh_points(splash)
        blank = _rgba(np.zeros((4, 4, 3)))
        self.water = textured(pts, self._water.F, uvs, blank, lit=False)
        self.drops = m.MeshMobject(self._drops.points(s), self._drops.F, vertex_colors=self._drops.colors)
        self.sheets = [textured(self._sheet.points(first, lane), self._sheet.F, self._sheet.uv, tex_, lit=False)
                       for lane, tex_ in zip(_Sheet.LANES, self._sheet.tex)]
        self.mist = [textured(np.zeros((4, 3)), np.array([[0, 2, 1], [0, 3, 2]]),
                              np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), self._spray_tex, lit=False) for _ in range(5)]
        wp, bp = _arrow_points(first)
        self.arrow_water = glow_arrow(wp, CYAN)
        self.arrow_boat = glow_arrow(bp, GOLD, depth=0.59)
        self.s = None
        self.grow = {"water": 1.0, "boat": 1.0}
        self.pose(s)

    def mobjects(self, water_arrow: bool = True, boat_arrow: bool = True) -> list:
        """Everything to add to the scene, back to front (opaque first, see-through after)."""
        out = [self.sky, self.water, *self.canoe, self.paddle, *self.sheets, self.drops, *self.mist]
        out += [self.arrow_water] * water_arrow + [self.arrow_boat] * boat_arrow
        return out

    def show_arrows(self, scene, water: bool = True, boat: bool = True):
        for mob, on in ((self.arrow_water, water), (self.arrow_boat, boat)):
            scene.remove(mob)
            if on:
                scene.add(mob)

    def animate(self, s0: float = 0.0, s1: float = 1.0, **kwargs):
        """An animation driving the stroke from s0 to s1 (self.play(L.animate(run_time=4))).
        Linear by default, because `stroke` already eases the blade and the boat."""
        kwargs.setdefault("rate_func", m.linear)
        return m.UpdateFromAlphaFunc(self.water, lambda _, a: self.pose(s0 + (s1 - s0) * a), **kwargs)

    def arrows(self, water: float, boat: float):
        """How much of each arrow is drawn (0..1), for the pose now showing."""
        self.grow = {"water": water, "boat": boat}
        wp, bp = _arrow_points(stroke(self.s))
        for name, mob, pts, colour, depth in (("water", self.arrow_water, wp, CYAN, 0.60),
                                             ("boat", self.arrow_boat, bp, GOLD, 0.59)):
            g = float(np.clip(self.grow[name], 0.3, 1.0))
            p = np.asarray(pts, float)
            if len(p) == 3:  # the first g of the curve through the three points
                c = 2 * p[1] - (p[0] + p[2]) / 2
                at = lambda t: (1 - t) ** 2 * p[0] + 2 * (1 - t) * t * c + t**2 * p[2]
                part = [at(0.0), at(g / 2), at(g)]
            else:
                part = [p[0], p[0] + (p[-1] - p[0]) * g]
            new = glow_arrow(part, colour, depth=depth)
            _move(mob, new.points)
            mob.paint = mob.paint.but(texture=new.paint.texture)

    def pose(self, s: float):
        """Everything at stroke position s (0..1), in place."""
        P = stroke(s)
        s = P["s"]
        if s == self.s:
            return self
        self.s = s
        shift = np.array([P["boat_x"], 0.0, 0.0])
        for mob, p0 in zip(self.canoe, self._canoe0):
            _move(mob, p0 + shift)
        _move(self.paddle, P["tip"] + self._pad0 @ _paddle_matrix(P).T)
        splash = _Splash(P)
        pts, uvs = self._water.mesh_points(splash)
        _move(self.water, pts)
        self.water.uvs = uvs
        tex = self._water.texture(splash, [*self.canoe, self.paddle])
        self.water.paint = self.water.paint.but(texture=tex)
        _move(self.drops, self._drops.points(s))
        for lane, mob in zip(_Sheet.LANES, self.sheets):
            _move(mob, self._sheet.points(P, lane))
        b = P["blade"]
        k = float(smooth(0.03, 0.40, s) * (1 - 0.5 * smooth(0.9, 1.0, s)))
        for mob, (dx, dy, dz, w, h) in zip(self.mist, ((0.15, -0.10, 0.09, 0.40, 0.24), (0.34, -0.10, 0.11, 0.56, 0.28),
                                                       (0.60, -0.22, 0.07, 0.52, 0.20), (0.05, -0.14, 0.05, 0.28, 0.14),
                                                       (0.86, -0.26, 0.04, 0.44, 0.13))):
            grow = k * float(smooth(dx * 0.7, dx * 0.7 + 0.25, s))
            c = b + np.array([dx, dy, dz * grow])
            r, u = RIGHT * w * grow / 2, UP * h * grow / 2
            _move(mob, np.array([c - r + u, c + r + u, c + r - u, c - r - u]))
        wp, bp = _arrow_points(P)
        for mob, pts_, colour, depth in ((self.arrow_water, wp, CYAN, 0.60), (self.arrow_boat, bp, GOLD, 0.59)):
            new = glow_arrow(pts_, colour, depth=depth)
            _move(mob, new.points)
            mob.paint = mob.paint.but(texture=new.paint.texture)
        return self


def build(s: float = 0.0) -> Lake:
    """The whole set posed at s. Call `setup(scene)` first (and set the 9:16 pixel size before)."""
    return Lake(s)
