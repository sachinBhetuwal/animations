"""Test stills of the lake set: the stroke before (s = 0.25) and after (s = 0.75).

    PYTHONPATH=<workspace> python -m kit.stills videos/airplane-lift/board/assets_lake.py LakeA end build/assets/lake_a.png
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]

import manimgx as m

import lake

m.config.pixel_width, m.config.pixel_height = 1080, 1920


class _Lake(m.ThreeDScene):
    s = 0.25

    def construct(self):
        lake.setup(self)
        L = lake.build(self.s)
        self.add(*L.mobjects())
        self.wait(0.1)


class LakeA(_Lake):
    s = 0.25


class LakeB(_Lake):
    s = 0.75
