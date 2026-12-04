"""S01 · Hook (B01.1-B01.2): three wavefronts already racing to the blue dot; the gold fourth
satellite flares in; WHERE? -> WHEN?"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C

# frame 0 (S08 ends exactly here): wavefronts mid-flight, gold satellite hidden
FRAME0 = dict(**C.view_values("hook"), sat1=1, sat2=1, sat3=1, sat4=0, wf1=0.35, wfa1=1, wf2=0.25, wfa2=1,
              wf3=0.45, wfa3=1, you=1, earth_lights=1)


class S01Hook(ks.Short3D):
    def construct(self):
        C.start(self, None, **FRAME0)
        T = self.T
        C.top(self, "top_where", "WHERE?", C.LOOK.highlight, 84)
        C.top(self, "top_when", "WHEN?", C.GOLD, 96)

        # the wavefronts keep their frame-0 speed (radius fraction per second) and arrive in turn
        speed = 0.36
        arrive = [(1 - T[f"wf{k}"].get_value()) / speed for k in (1, 2, 3)]
        waves = []
        for k, a in zip((1, 2, 3), arrive):
            waves.append(m.Succession(C.to(self, run_time=a, rate_func=m.linear, **{f"wf{k}": 1.0}),
                                      C.to(self, run_time=0.7, **{f"wfa{k}": 0.0})))
        dolly = C.CamMove(self, C.view(C.VIEWS["hook"]["eye"], C.VIEWS["hook"]["target"],
                                       C.VIEWS["hook"]["zoom"] * 1.08, C.VIEWS["hook"]["fd"],
                                       C.VIEWS["hook"]["screen"]), run_time=C.dur(self, "B01.1"), rate_func=m.linear)
        C.beat(self, "B01.1",
               m.AnimationGroup(*waves),
               C.to(self, run_time=0.5, rate_func=m.rush_from, sat4=1.0),
               at=[(0.0, dolly)], hold=0.15)

        C.beat(self, "B01.2",
               C.to(self, run_time=0.5, top_where=1.0),
               m.AnimationGroup(C.to(self, run_time=0.35, top_where=0.0),
                                C.later(0.15, C.to(self, run_time=0.4, rate_func=m.rush_from, top_when=1.0)),
                                C.to(self, run_time=0.01, wfa4=1.0, wf4=0.0),
                                C.later(0.02, C.to(self, run_time=1.4, rate_func=m.linear, wf4=1.0))),
               hold=0.2)
        self.play(C.to(self, run_time=0.4, wfa4=0.0))
        self.save_state(**C.tracker_state(self))
