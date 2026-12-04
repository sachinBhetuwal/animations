"""Hook framing variants: python -m kit.stills board/hooktest.py H1 end out.png"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]
import manimgx as m

m.config.pixel_width, m.config.pixel_height = 540, 960
import common as C  # noqa: E402
import world as W  # noqa: E402

m.config.background_color = C.LOOK.background
VAR = {
    "H1": ([0.95, -0.1, 0.32], 9.5, 0.42, 160, 1.0),
    "H2": ([0.9, 0.15, 0.45], 10.0, 0.4, 160, 1.2),
    "H3": ([0.85, -0.35, 0.40], 9.5, 0.42, 160, 1.0),
    "H4": ([0.95, 0.05, 0.25], 9.0, 0.45, 160, 0.8),
}


def make(k):
    e, up, z, fd, sy = VAR[k]

    class _S(m.ThreeDScene):
        def construct(self):
            st = C.view_values(C.view(e, W.USER + W.UP * up, z, fd, (-0.45, sy)))
            st.update(sat1=1, sat2=1, sat3=1, sat4=1, wf1=0.55, wfa1=1, wf2=0.4, wfa2=1, wf3=0.7, wfa3=1)
            C.World(self, st)
            self.wait(0.1)
    return _S


for _k in VAR:
    globals()[_k] = make(_k)
