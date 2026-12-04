"""Poster thumbnail: the riddled bomber diving at the viewer, holes glowing red, engines untouched.
    python board/thumb.py <variant> [width]      -> build/thumb/plate_<variant>.png (+ .json: engine points on screen)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from PIL import Image

import lookdev  # noqa: F401
import world as W
from kit import three
from kit.stills import grab
from sky import clouds as C

DEG = m.DEGREES
OUT = HERE.parent / "build" / "thumb"
BASE = dict(phi=52, theta=72, zoom=1.75, focal=11, dutch=24, pin=(0.0, -0.8), sky="storm", pitch=17, roll=-16,
            key=2.3, env=0.6, r=0.09)
V = {"l": dict(phi=46, theta=106, dutch=-64, roll=22, zoom=1.73, focal=9.5, pin=(0.0, -1.2), key=3.0, env=0.85, fill=0.65)}


def holes():
    pts = W.hit_points()
    body = [p for p in pts["fuselage"] if -1.9 < p[1] < 1.3][::3]
    wings = [p for p in pts["other"] if p[1] > -1.0][::3]
    tail = [p for p in pts["other"] if p[1] <= -1.0][::5]
    return body + list(pts["fuel"][::5]) + wings + tail


def red_holes(points, r, phi, theta):
    """The video's torn holes, lit from inside: an ember disc in each and a soft red glow over it."""
    glow, hot, white, halos = [], [], [], []
    _, _, fwd = W.cam_basis(phi, theta)
    tex = W.glow_texture("#FF1E08", 0.7)
    for x, y, z in points:
        n = W._normal(x, y)
        rng = np.random.default_rng(int(abs(x * 977 + y * 7717) * 100))
        rr = r * rng.uniform(0.8, 1.15)
        glow.append(W._disc((x, y, z), n, 0.0, rr * 0.92, lift=0.022, jag=0.28, rng=rng))
        hot.append(W._disc((x, y, z), n, 0.0, rr * 0.56, lift=0.026, jag=0.3, rng=rng))
        white.append(W._disc((x, y, z), n, 0.0, rr * 0.22, lift=0.030))
        c = np.array([x, y, z]) + n * 0.05 - fwd * 0.07
        halos.append(W.billboard(c, rr * 3.6, rr * 3.6, tex, phi, theta))
    return [W.hits(points, r=r), W.unlit(glow, "#E51200"), W.unlit(hot, "#FF5A0A"), W.unlit(white, "#FFD27A"), *halos]


def scene_for(v, w):
    class Poster(m.ThreeDScene):
        def construct(self):
            cam = self.camera
            cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", 1.25, 0.16, 0.5
            phi, theta = v["phi"], v["theta"]
            self.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=v["zoom"], focal_distance=v["focal"])
            three.pin_to_screen(self, np.zeros(3), np.array([*v["pin"], 0.0]))
            W.flight_lights(self, v["sky"], theta, key_i=v["key"], env=v["env"])
            self.add(m.SunLight(-W.cam_basis(phi, theta)[2] * 8 + [0, 0, 3.0], color="#FFF0DA", intensity=v.get("fill", 0.0),
                                shadows=False))
            # the cloud sea, rendered larger then rolled, so the horizon tips with the dive
            sky, view = W.SKIES[v["sky"]]
            h = w * 16 // 9
            big = (int(w * 1.9), int(h * 1.45))
            img = C.render(sky, *big, samples=3, **{**view, "pitch": v["pitch"], "half_v": 35})
            img = Image.fromarray(img).rotate(v["roll"], Image.BICUBIC)
            x0, y0 = (big[0] - w) // 2, (big[1] - h) // 2
            img = np.asarray(img.crop((x0, y0, x0 + w, y0 + h)))
            orig = C.render
            W.C.render = lambda *a, **k: img
            self.add(W.backdrop(self, v["sky"], depth=14.0, size=(w, h)))
            W.C.render = orig
            right, up, fwd = W.cam_basis(phi, theta)
            g = m.Group(W.bomber(prop_angle=0.35), *red_holes(holes(), v["r"], phi, theta))
            g.rotate(v["dutch"] * DEG, axis=fwd, about_point=m.ORIGIN)
            self.add(g)
            self.wait(0.1)

    return Poster


def screen_points(v, pts, w):
    """Where model points land in the picture (pixels at 1080 wide), for the lettering stage."""
    right, up, fwd = W.cam_basis(v["phi"], v["theta"])
    a = np.radians(v["dutch"])
    k = fwd / np.linalg.norm(fwd)
    out = []
    for p in np.asarray(pts, float):
        q = p * np.cos(a) + np.cross(k, p) * np.sin(a) + k * (k @ p) * (1 - np.cos(a))
        s = v["focal"] / (v["focal"] + q @ fwd) * v["zoom"]
        ux = q @ right * s + v["pin"][0]
        uy = q @ up * s + v["pin"][1]
        px = 1080 / m.config.frame_width
        out.append([540 + ux * px, 960 - uy * px])
    return out


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    v = {**BASE, **V[key]}
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    OUT.mkdir(parents=True, exist_ok=True)
    grab(scene_for(v, w), [0.0])[0.0].convert("RGB").save(OUT / f"plate_{key}.png")
    t = np.linspace(0, 2 * np.pi, 80)
    rings = [screen_points(v, np.stack([s * W.ENG_X + 0.47 * np.cos(t), np.full(80, 1.12), W.ENG_Z + 0.47 * np.sin(t)], -1), w)
             for s in (1, -1)]
    (OUT / f"plate_{key}.json").write_text(json.dumps(rings))
    print(OUT / f"plate_{key}.png")
