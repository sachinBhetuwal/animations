"""S05 · The cheap clock (B05.1-B05.3): atomic vs phone clock; 1 µs = 300 m; three wrong spheres
still meet, so the error is invisible."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C
import world as W


def false_fix_point():
    return W.false_fix(W.C_KM_PER_US * 10.0 / 1000.0)[0]


class S05Clock(ks.Short3D):
    def construct(self):
        C.start(self, "S04Meet")
        C.top(self, "top_us", "1 µs  =  300 m", C.LOOK.highlight, 72)
        C.mark(self, "check", "✓", "#5BE38A", false_fix_point, offset=(0.42, 0.42), size=84)

        b = "B05.1"
        C.beat(self, b, m.AnimationGroup(C.to(self, run_time=0.7, clock_atomic=1.0), C.to(self, run_time=0.3, pts=0.0, far=0.0)),
               C.to(self, run_time=0.5, rate_func=m.rush_from, clock_phone=1.0), hold=0.2)

        b = "B05.2"
        s2 = C.wt(self, b, "so if")
        C.beat(self, b,
               m.AnimationGroup(C.CamMove(self, "micro", run_time=1.6, rate_func=m.ease_in_out_cubic),
                                C.later(1.0, C.to(self, run_time=0.8, bracket=1.0, top_us=1.0))),
               m.AnimationGroup(C.to(self, run_time=0.25, rate_func=m.rush_from, phone_hand=0.06),
                                C.to(self, run_time=2.2, rate_func=m.ease_in_out_cubic, bias=10.0)),
               at=[(s2, m.AnimationGroup(C.CamMove(self, "ground", run_time=1.6, rate_func=m.ease_in_out_cubic),
                                         C.to(self, run_time=0.5, bracket=0.0, top_us=0.0)))], hold=0.25)

        b = "B05.3"
        C.beat(self, b,
               m.AnimationGroup(C.CamMove(self, "gap", run_time=1.4, rate_func=m.smooth),
                                C.to(self, run_time=0.5, rate_func=m.rush_from, fix=1.0),
                                C.to(self, run_time=0.6, you=0.0, you_ghost=1.0)),
               C.to(self, run_time=0.35, rate_func=m.rush_from, check=1.0), hold=0.3)
        self.save_state(**C.tracker_state(self))
