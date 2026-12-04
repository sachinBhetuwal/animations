"""Cover idea (user 2026-11-30): the town from straight above, and on the shortcut itself words
that say this road is making traffic slower. Golden light, both narrow roads packed, the
shortcut itself clear (it never jams), booms up. Lettering: board/thumb_top_letter.py.

    cd videos/braess-long && PYTHONPATH=../.. <python> board/thumb_top.py 1920x1080
    -> build/thumb/plate_top.png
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

EYE, TARGET, FOV = (0.0, -0.3, 15.5), (0.0, 0.0, 0.0), 29


def on_shortcut(c):
    r = toy.ROADS["shortcut"]
    return np.min(np.hypot(r.p[:, 0] - c.x, r.p[:, 1] - c.y)) < r.half + 0.3 and toy.in_plaza(c.x, c.y, 0.3)


class Plate(m.ThreeDScene):
    def construct(self):
        toy.REGION, toy.SUN = None, LIGHT["golden"][0]
        self.add(toy.scenery(True), toy.barriers(1.0))
        for name in ("narrow_top", "narrow_bot", "express_top", "express_bot", "shortcut"):
            self.add(toy.role_lines(name))
        cars = [c for c in traffic("all") if not on_shortcut(c)]
        self.add(paints(), car_shadows(cars, LIGHT["golden"][0]), C.fleet(cars))
        exp = light(self, "golden")
        view(self, EYE, TARGET, FOV, kind="golden", at=(T.W / 2, T.H / 2), exposure=exp * 1.25)
        self.wait(0.1)


if __name__ == "__main__":
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    stills.grab(Plate, ["end"])["end"].convert("RGB").save(out / "plate_top.png")
    print(out / "plate_top.png")
