"""Poster thumbnail: a gigantic Moon coming down over the orchard, a huge apple falling beside us.
    python board/thumb.py <variant> [width]      -> build/thumb/plate_<variant>.png
"""
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from scipy.ndimage import gaussian_filter

import heroes as H
import props as P
from kit.stills import grab

DEG = m.DEGREES

# pitch (up), roll; moon: screen x, y (px on 1080x1920), radius px; apple: x, y, radius px
V = {"g": dict(pitch=22, roll=0, moon=(610, 1110, 610), apple=(345, 1390, 285), tilt=0.42),
     "h": dict(pitch=22, roll=0, moon=(500, 1120, 620), apple=(750, 1385, 280), tilt=-0.42)}


@lru_cache(None)
def apple_red():
    """The video's apple skin, deepened so it stays crimson and streaked under strong light."""
    a = np.asarray(P.apple_texture(), float)[..., :3] / 255
    lum = a.mean(-1, keepdims=True)
    a = np.clip(lum + (a - lum) * 1.25, 0, 1) ** np.array([1.15, 2.0, 1.8])
    h, w = a.shape[:2]
    streak = P.fbm(h, w, 4, 36, seed=9)
    streak = gaussian_filter(streak, (h / 50, 0.8), mode=("nearest", "wrap"))
    streak = ((streak - streak.mean()) / streak.std())[..., None]
    a = a * np.clip(1 + streak * np.array([0.12, 0.26, 0.09]), 0.55, 1.7)
    return P.rgba(a)


@lru_cache(None)
def moon_texture():
    """The LRO photo with its own relief and a soft terminator baked in (drawn unlit)."""
    w, h = 4096, 2048
    a = np.asarray(P.image("moon/lroc_color_poles_4k.tif", (w, h)), float)[..., :3] / 255
    from PIL import Image
    dem = np.asarray(Image.fromarray(P.height("moon/ldem_4.tif").astype(np.float32)).resize((w, h), Image.BICUBIC), float)
    dem = gaussian_filter(dem, 1.0)
    lon = (np.linspace(0, 1, w) - 0.5) * 2 * np.pi
    lat = (0.5 - np.linspace(0, 1, h)) * np.pi
    LO, LA = np.meshgrid(lon, lat)
    n = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1)
    east = np.stack([-np.sin(LO), np.cos(LO), 0 * LO], -1)
    north = np.cross(n, east)
    k = 14.0 / 1737.4  # exaggerated relief
    ge = np.gradient(dem, axis=1) / (2 * np.pi / w) / np.maximum(np.cos(LA), 0.15)
    gn = -np.gradient(dem, axis=0) / (np.pi / h)
    nb = P.unit(n - k * (ge[..., None] * east + gn[..., None] * north))
    L = P.unit(np.array([0.50, 0.70, 0.50]))  # from the upper right (x toward us, y right, z up)
    big = np.clip((n @ L + 0.25) / 1.05, 0, 1) ** 0.8
    detail = np.clip(1 + 1.1 * (nb @ L - n @ L), 0.45, 1.6)
    shade = (0.13 + 1.02 * big) * detail
    col = np.clip(a, 0, 1) ** 1.25 * 1.28 * shade[..., None]
    night = np.clip(1 - big * 1.6, 0, 1)[..., None]
    col = col * np.array([1.06, 0.99, 0.86]) * (1 - night) + col * np.array([0.65, 0.85, 1.35]) * night
    return P.rgba(col)


def moon_mesh(radius, center, face, up):
    D, UV, F = P.sphere_grid(384, 768)
    f = P.unit(face)
    z = P.unit(up - (up @ f) * f)
    R = np.stack([f, np.cross(z, f), z], 1)
    return P.mesh((D * radius) @ R.T + center, F, uvs=UV, texture=moon_texture(), lit=False)


def scene_for(key):
    c = V[key]

    class Poster(m.ThreeDScene):
        def construct(self):
            pitch, roll = c["pitch"] * DEG, c["roll"] * DEG
            eye = np.array([0.0, -7.0, 0.75])
            fwd = np.array([0.0, np.cos(pitch), np.sin(pitch)])
            right = np.array([1.0, 0, 0])
            up = np.cross(right, fwd)
            fd, zoom = 4.0, 2.7
            H.aim(self, eye, eye + fwd * fd, zoom)
            per_px = (8.0 / 1080) / (zoom * fd)  # tangent per pixel

            def ray(x, y):
                return fwd + per_px * ((x - 540) * right + (960 - y) * up)

            cam = self.camera
            cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", 1.5, 0.07, 0.6
            self.add(P.sky_dome(450, gain=1.15, tint=(0.30, 0.66, 1.55), gamma=1.15))

            mx, my, mr = c["moon"]
            r = ray(mx, my)
            dist = 400.0
            mc = eye + P.unit(r) * dist
            ang = np.arctan(mr * per_px / np.linalg.norm(r))
            mrad = dist * np.sin(ang)
            self.add(moon_mesh(mrad, mc, -P.unit(r), up))

            # the orchard under it
            look = np.array([0.0, 6.0, 1.0])
            self.add(m.AmbientLight(color="#5C86E0", intensity=0.5))
            for az, el, col, i in ((35, 28, "#FFE6B8", 3.8), (140, 20, "#7FB0FF", 3.0), (-100, 25, "#FFB874", 0.9)):
                self.add(m.SpotLight(look + H.dirn(az, el) * 60, toward=look, color=col, intensity=i * 3600,
                                     radius=3000, angle=40 * DEG, softness=0.5))
            hills = lambda X, Y: 1.2 * np.clip((Y - 20) / 30, 0, 1) ** 1.3 * (0.6 + 0.4 * np.sin(X * 0.11 + 1))
            self.add(P.ground(size=(120.0, 120.0), tile=2.5, hills=hills))
            self.add(P.grass(center=(0, 0, 0), size=(18, 18), n=160000, falloff=(eye[:2], 8, 16), h=(0.08, 0.25),
                             keep=lambda Q: np.hypot(Q[:, 0] - eye[0], Q[:, 1] - eye[1]) > 1.5))
            # the orchard: (x px of the trunk, distance, height m, seed)
            mirror = c["apple"][0] > 540
            for x, d, ht, seed in ((1010, 14, 3.9, 8), (30, 19, 4.0, 3), (780, 22, 3.3, 21), (590, 31, 3.6, 5),
                                   (250, 30, 3.4, 11), (900, 36, 4.0, 17), (430, 42, 3.6, 13), (690, 46, 3.8, 4),
                                   (130, 40, 4.0, 2), (1100, 27, 3.8, 6)):
                x = 1080 - x if mirror else x
                q = eye + ray(x, 1550) * d
                base = np.array([q[0], q[1], float(hills(q[0], q[1]))])
                t = P.AppleTree(root=base, seed=seed, max_level=2, leaves_per_spur=20, leaf_L=0.25,
                                n_apples=45 if d < 25 else 0, scale=ht / 4.6)
                t.haze = float(np.clip((d - 20) / 60, 0, 0.35))
                self.add(t.mobject(apples=d < 25))
            h = P.Farmhouse(center=(*(eye + ray(150 if mirror else 880, 1550) * 52)[:2], 0.5), yaw=-0.3)
            self.add(h.mobject())

            # the apple: big, close, just let go
            ax, ay, ar = c["apple"]
            d = 1.5
            ac = eye + ray(ax, ay) * d
            R = ar * per_px * d
            V3, F3, U3 = P.apple_geom(R, ac, n=(144, 256))
            body = P.mesh(V3, F3, uvs=U3, texture=apple_red(), material="satin", roughness=0.36, reflectance=0.38)
            # a thick stem and one leaf, readable at card size
            top = ac + np.array([0, 0, R * 0.48])
            u = np.linspace(0, 1, 16)[:, None]
            stem = top + R * np.hstack([0.20 * u ** 2, 0 * u, 0.75 * u])
            Vs, Fs, Us = P.tube_blocks(stem, lambda t: R * (0.038 - 0.008 * t), 14, 10.0)
            stm = P.mesh(Vs, Fs, colors=[0.17, 0.10, 0.04, 1.0], material="matte", roughness=0.8)
            side = -1.0 if mirror else 1.0
            leaf = P.leaves_textured(np.array([stem[7]]), P.unit(np.array([[side, -0.15, 0.35]])), L=R * 1.15,
                                     rng=np.random.default_rng(5), nu=9, nv=20)
            g = m.Group(body, stm, leaf)
            g.rotate(0.36, axis=right, about_point=ac)
            g.rotate(c["tilt"], axis=fwd, about_point=ac)
            self.add(g)
            at = lambda dx, dy, dz: ac + R * (dx * right + dy * up - dz * fwd)
            for off, col, i, rad in (((3.2, 2.2, 1.2), "#FFE8C8", 1.1, 4.0), ((-3.0, 0.8, -1.6), "#6FB4FF", 1.5, 3.8),
                                     ((2.6, -0.4, -1.8), "#FFE6B0", 0.7, 3.4), ((-1.5, -1.5, 3.0), "#FF7050", 0.08, 4.0)):
                p = at(*off)
                self.add(m.SpotLight(p, toward=ac, color=col, intensity=i * float(np.sum((p - ac) ** 2)),
                                     radius=3.0, angle=14 * DEG, softness=0.5))
            self.wait(0.1)

    return Poster


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(scene_for(key), [0.0])[0.0].convert("RGB").save(out / f"plate_{key}.png")
    print(out / f"plate_{key}.png")
