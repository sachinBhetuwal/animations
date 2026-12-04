"""Cover idea (user 2026-11-30): the video's own map view at 1:11 (B02.2, nearly straight down on
both ways, the narrow roads glowing yellow and the highways blue), now with the shortcut in and
glowing in the accent red, both narrow roads packed. Lettering: board/thumb_map_letter.py.

    cd videos/braess-long && PYTHONPATH=../.. <python> board/thumb_map.py 1920x1080
    -> build/thumb/plate_map.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import toydev as T  # noqa: E402  (size from argv[1])
import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import cars as C  # noqa: E402
import toy  # noqa: E402
from heroes import LIGHT, car_shadows, light, paints, traffic, view  # noqa: E402
from kit import stills  # noqa: E402

EYE, TARGET, FOV = (0.0, -6.0, 36.0), (0.0, 0.3, 0.0), 36.0  # = s02_town.py MAP_EYE / MAP_AT / MAP_FOV
RED = "#FF4A36"


def on_shortcut(c):
    r = toy.ROADS["shortcut"]
    return np.min(np.hypot(r.p[:, 0] - c.x, r.p[:, 1] - c.y)) < r.half + 0.3 and toy.in_plaza(c.x, c.y, 0.3)


class Plate(m.ThreeDScene):
    def construct(self):
        toy.REGION, toy.SUN = None, LIGHT["morning"][0]
        self.add(toy.scenery(True), toy.barriers(1.0))
        for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
            self.add(toy.role_lines(name, 1.0, width=0.22, glow=1.8))
        self.add(toy.role_lines("shortcut", 1.0, color=RED, width=0.3, glow=1.25))
        cars = [c for c in traffic("all") if not on_shortcut(c)]
        self.add(paints(), car_shadows(cars, LIGHT["morning"][0]), C.fleet(cars))
        exp = light(self, "morning")
        view(self, EYE, TARGET, FOV, kind="morning", at=(T.W / 2, T.H / 2), exposure=exp * 1.3)
        self.wait(0.1)


if __name__ == "__main__":
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    stills.grab(Plate, ["end"])["end"].convert("RGB").save(out / "plate_map.png")
    print(out / "plate_map.png")
