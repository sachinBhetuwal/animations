"""S03 · Time is distance (B03.1-B03.3): one wavefront, a stopwatch, delay x c, one sphere."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C


class S03Sphere(ks.Short3D):
    def construct(self):
        C.start(self, "S02Clocks")
        C.stopwatch(self, "ms", "wf1", 68.3)
        C.top(self, "top_sent", "sent      14:07:32.000 000", C.GOLD, 44, dy=0.36)
        C.top(self, "top_arr", "arrived  14:07:32.068 300", C.BLUE, 44, dy=-0.30)
        C.top(self, "top_dist0", "68.3 ms × light speed", "#C8CEDA", 38, dy=0.42)
        C.top(self, "top_dist", "= 20,483 km", C.LOOK.highlight, 72, dy=-0.2)

        b = "B03.1"
        s0 = C.wt(self, b, "the speed")
        s1 = C.wt(self, b, "milliseconds$")
        travel = m.AnimationGroup(C.to(self, run_time=0.01, wf1=0.0, wfa1=1.0),
                                  C.later(0.02, C.to(self, run_time=s1 - s0, rate_func=m.linear, wf1=1.0)),
                                  C.to(self, run_time=0.4, ms=1.0))
        C.beat(self, b, travel, C.to(self, run_time=0.3, flare=0.0),
               at=[(0.0, C.to(self, run_time=0.8, dim2=0.3, dim3=0.3, dim4=0.3, clock_atomic=0.0)),
                   (s1, m.Succession(C.to(self, run_time=0.15, flare=1.0), C.to(self, run_time=0.5, flare=0.0)))],
               hold=0.2)

        b = "B03.2"
        C.beat(self, b,
               m.AnimationGroup(C.to(self, run_time=0.3, ms=0.0), C.to(self, run_time=0.5, top_sent=1.0)),
               C.to(self, run_time=0.5, top_arr=1.0),
               m.AnimationGroup(C.to(self, run_time=0.4, top_sent=0.0, top_arr=0.0),
                                C.later(0.2, C.to(self, run_time=0.5, top_dist=1.0, top_dist0=1.0)),
                                C.to(self, run_time=1.0, line1=1.0, wfa1=0.35)), hold=0.25)

        b = "B03.3"
        pull = C.CamMove(self, "sphere1", run_time=2.6, rate_func=m.ease_in_out_cubic)
        C.beat(self, b,
               m.AnimationGroup(C.to(self, run_time=1.4, sph1=1.0), C.to(self, run_time=0.8, wfa1=0.0, line1=0.0)),
               at=[(0.0, m.AnimationGroup(pull, C.to(self, run_time=0.5, top_dist=0.0, top_dist0=0.0)))], hold=0.3)
        self.save_state(**C.tracker_state(self))
