"""Cover plate for braess-long (16:9): low at the mouth of the brand-new shortcut in golden light,
booms up, the whole town jammed nose to tail down it, and a huge trip board beside the road whose
65 has turned into a red 80. The puzzle without words: a new road, and the minutes went UP.

    cd videos/braess-long && PYTHONPATH=../.. <manimgx python> board/thumb.py 1920x1080
    -> build/thumb/plate.png  (lettering: board/thumb_letter.py)
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import toydev as T  # sets config (size from argv), paths
import manimgx as m
import numpy as np

from heroes import AMB, RED, city, trip_board, view
from kit import stills

GREY = "#8C8070"
EYE, TARGET = np.array([-4.3, 3.0, 0.75]), np.array([1.2, -1.3, 0.55])


class Plate(m.ThreeDScene):
    def construct(self):
        exp = city(self, shortcut=True, barrier=1.0, kind="golden", state="all")
        d = TARGET[:2] - EYE[:2]
        fwd = d / np.linalg.norm(d)
        right = np.array([fwd[1], -fwd[0]])
        p = EYE[:2] + fwd * 7.0 + right * 3.9
        to_cam = EYE[:2] - p
        yaw = float(np.arctan2(to_cam[1], to_cam[0]) + np.pi / 2)
        self.add(trip_board(((("65", GREY),), (("80", RED),)), x=p[0], y=p[1], yaw=yaw, z=3.12, width=2.55,
                            title="MINUTES", title_scale=1))
        view(self, EYE, TARGET, 50, at=(T.W * 0.42, T.H * 0.62), kind="golden", exposure=exp)
        self.wait(0.1)


if __name__ == "__main__":
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    stills.grab(Plate, ["end"])["end"].convert("RGB").save(out / "plate.png")
    print(out / "plate.png")
