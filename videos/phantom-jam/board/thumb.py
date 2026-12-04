"""Cover plate: your blue car, huge, brake lamps lit, behind a queue of braking cars on the curve.

    PYTHONPATH=<animations> VID_PROFILE=final ~/.local/share/uv/tools/manimgx/bin/python board/thumb.py [width] [shot]
        -> build/thumb/plate_<shot>.png   (render only when no other render is running; memory-capped)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]

import kit.short as ks  # noqa: E402

ks.configure(str(HERE.parent / "scenes" / "s01_hook.py"), "final")

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import toy as T  # noqa: E402
from common import R, X, Cam, Stage, car, pose, ring_pt  # noqa: E402
from kit.stills import grab  # noqa: E402

A = np.radians(-84)
GAPS = (0.0, 1.55, 2.65, 3.7, 4.7, 5.75, 6.85, 8.1, 9.5, 11.1, 12.9, 14.8, 16.8)
angles = np.array([A + g / R for g in GAPS] + [A - g / R for g in (4.6, 7.0, 9.6)])
brakes = np.array([1.0] * 11 + [0.35, 0.0] + [0.0] * 3)

SHOTS = {  # (back, out, up, look ahead, look in, look up, fov, screen spot)
    "low": (1.75, 0.55, 0.82, 1.5, -0.12, 0.42, 52, (560, 1120)),
    "high": (2.3, 1.35, 1.65, 1.5, -0.2, 0.2, 48, (540, 1180)),
    "low2": (2.55, 0.7, 1.12, 1.5, -0.12, 0.42, 50, (560, 1085)),
    "low3": (2.35, 0.95, 1.25, 1.6, -0.15, 0.4, 48, (560, 1150)),
}


def make(name):
    back, out, up, ahead, lin, lup, fov, at = SHOTS[name]

    class Plate(m.ThreeDScene):
        def construct(self):
            clock = lambda: 0.0  # noqa: E731

            def frame(t):
                cars = [car(a, b, X["you"] if i == 0 else None, pitch=-0.04 * b)
                        for i, (a, b) in enumerate(zip(angles, brakes))]
                return {"cars": cars, "brakes": list(brakes), "extra": [T.strip(A - 4.0 / R, A + 13.2 / R, 0.7)],  # runs off the bottom of the frame
                        "paint": [T.road()], "count": None, "lamps": False, "door": 0.0}

            Stage(self, clock, frame)
            Cam(self, clock, pose(ring_pt(A - back / R, R + out, up), ring_pt(A + ahead / R, R + lin, lup), fov, at))
            self.wait(0.1)

    return Plate


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
    name = sys.argv[2] if len(sys.argv) > 2 else "low"
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(make(name), [0.0])[0.0].convert("RGB").save(out / f"plate_{name}.png")
    print(out / f"plate_{name}.png")
