import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import manimgx as m
import numpy as np

import mirror_world as mw
import people

POINT = {"elbow": (0.78, 0.18, 1.92), "wrist": (1.12, 0.40, 1.92), "along": (0.75, 0.66, 0.0), "up": (0, 0, 1), "point": True}


class Test(m.ThreeDScene):
    def construct(self):
        mw.setup(self, phi=76, zoom=1.9, aim=(0.0, 0.0, 1.5), screen_y=900)
        self.add(people.model((-1.15, 0), 180), people.model((1.0, 0), 25, right=POINT, marked=1))
        self.wait(0.1)
