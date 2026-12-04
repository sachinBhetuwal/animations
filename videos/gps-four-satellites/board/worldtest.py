"""Quick stills of the tracker world at named states (dev aid for look-dev / boards)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m

m.config.pixel_width, m.config.pixel_height = 540, 960
import common as C  # noqa: E402
from look import LOOK  # noqa: E402

m.config.background_color = LOOK.background


def make(state_view, **vals):
    class _S(m.ThreeDScene):
        def construct(self):
            st = C.view_values(state_view)
            st.update(vals)
            C.World(self, st)
            C.clocks(self)
            self.wait(0.1)
    return _S


import numpy as np  # noqa: E402
import world as W  # noqa: E402


def hookv(e, up, zoom, fd, sy):
    return C.view(W.unit(e), W.USER + W.UP * up, zoom, fd, (-0.45, sy))


HA = make(hookv([0.7, 0.45, 0.55], 7.0, 0.62, 70, 0.4), sat1=1, sat2=1, sat3=1, sat4=1, wf1=0.5, wfa1=1, wf2=0.3, wfa2=1, wf3=0.7, wfa3=1)
HB = make(hookv([0.9, 0.2, 0.42], 9.0, 0.5, 80, 0.8), sat1=1, sat2=1, sat3=1, sat4=1, wf1=0.5, wfa1=1, wf2=0.3, wfa2=1, wf3=0.7, wfa3=1)
HC = make(hookv([0.45, 0.75, 0.5], 8.0, 0.55, 60, 0.6), sat1=1, sat2=1, sat3=1, sat4=1, wf1=0.5, wfa1=1, wf2=0.3, wfa2=1, wf3=0.7, wfa3=1)
Hook = make("hook", sat1=1, sat2=1, sat3=1, sat4=1, wf1=0.6, wfa1=1, wf2=0.4, wfa2=1, wf3=0.8, wfa3=1)
Constellation = make("constellation", sat1=1, sat2=1, sat3=1, sat4=1, others=1, rings=1, altbar=1)
Sat1 = make("sat1", sat1=1, dim2=0.35, sat2=1, clock_atomic=1)
Sphere1 = make("sphere1", sat1=1, sph1=1, line1=1)
Meet = make("meet", sat1=1, sat2=1, sat3=1, sph1=1, sph2=1, sph3=1, ring12=1, pts=1, far=1)
Ground = make("ground", local=1, earth_lights=0, tr1=1, tr2=1, tr3=1, sat1=1, sat2=1, sat3=1)
Gap = make("gap", local=1, earth_lights=0, tr1=1, tr2=1, tr3=1, tr4=1, bias=10, gap=1, fix=1, you=0, you_ghost=1,
           clock_atomic=1, clock_phone=1)
Bonus = make("bonus", sat1=1, sat2=1, sat3=1, sat4=1, threads=1, clock_atomic=1, clock_phone=1, phone_lock=1)
Relativity = make("relativity", sat1=1, sph1=0)
