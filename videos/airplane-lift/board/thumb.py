"""Poster thumbnail (test): the aerobatic jet upside down, huge, climbing out of the frame.
    python board/thumb.py <variant> [width]      -> build/thumb/plate_<variant>.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import lookdev  # noqa: F401
import aircraft as A
import skies
from airstills import jet_vapour, trail
from kit import three
from kit.stills import grab
from mesh import cam_basis

DEG = m.DEGREES
# phi, theta, zoom, focal, dutch (screen rotation), screen y, sky
V = {"a": (80, -138, 1.75, 17, -28, 0.7, "high"),
     "b": (66, -128, 1.65, 15, -34, 0.7, "high"),
     "c": (98, -145, 1.7, 14, -24, 0.8, "open"),
     "d": (102, -138, 1.78, 14, -27, -0.25, "open", 0.28)}


def scene_for(key):
    phi, theta, zoom, focal, dutch, sy, sky, *sx = V[key]
    sx = sx[0] if sx else 0.0

    class Poster(m.ThreeDScene):
        def construct(self):
            cam = self.camera
            cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", 1.3, 0.1, 0.5
            self.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
            three.pin_to_screen(self, np.zeros(3), np.array([sx, sy, 0.0]))
            skies.flight_lights(self, sky, theta, key_i=2.3, env=0.45)
            self.add(skies.backdrop(self, sky, depth=15.0))
            _, _, fwd = cam_basis(phi, theta)
            parts = [A.jet()] + [v[0] for v in jet_vapour()]
            # the air thrown down: two broad sheets sweeping off the wing
            for k, y in enumerate((-1.5, 1.5)):
                parts.append(trail((0.5, y, -0.1), (1, 0.05 * y, -0.12), 6.0, 1.5, drop=-2.6, seed=20 + k, across=(0, 1, 0),
                                   opacity=1.0, color="#FFFFFF", strands=14.0, edge=0.3, head=0.1, tail=0.45, soft=0.45))
            g = m.Group(*parts)
            g.rotate(180 * DEG, axis=m.RIGHT, about_point=m.ORIGIN)
            g.rotate(dutch * DEG, axis=fwd / np.linalg.norm(fwd), about_point=m.ORIGIN)
            self.add(g)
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
