"""S02 · Flying clocks (B02.1-B02.3): pull back to the true-scale constellation; push in on S1, a
flying atomic clock broadcasting time + position; the phone only listens."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C


class S02Clocks(ks.Short3D):
    def construct(self):
        C.start(self, "S01Hook")
        C.top(self, "top_when", "WHEN?", C.GOLD, 96)
        C.top(self, "top_alt", "20,200 km", C.LOOK.highlight, 72)
        C.top(self, "top_time", "14:07:32.000 000 000", C.GOLD, 54, dy=0.32)
        C.top(self, "top_where", "+ exactly where I am", C.SATC[0], 44, dy=-0.38)

        b = "B02.1"
        pull = C.CamMove(self, "constellation", run_time=4.2, rate_func=m.ease_in_out_cubic)
        C.beat(self, b,
               m.AnimationGroup(C.to(self, run_time=1.2, altbar=1.0), C.later(0.3, C.to(self, run_time=0.5, top_alt=1.0))),
               at=[(0.0, m.AnimationGroup(pull, C.to(self, run_time=0.5, top_when=0.0),
                                          C.later(0.6, C.to(self, run_time=2.0, others=1.0, rings=1.0)))),
                   (0.0, C.to(self, run_time=C.dur(self, b), rate_func=m.linear, orbit=0.22))], hold=0.2)

        b = "B02.2"
        push = C.CamMove(self, "sat1", run_time=2.6, rate_func=m.ease_in_out_cubic)
        C.beat(self, b,
               C.to(self, run_time=0.7, clock_atomic=1.0),
               m.AnimationGroup(C.to(self, run_time=0.01, wf1=0.0, wfa1=1.0),
                                C.later(0.02, C.to(self, run_time=2.5, rate_func=m.linear, wf1=0.25)),
                                C.to(self, run_time=0.5, top_time=1.0)),
               m.AnimationGroup(C.to(self, run_time=0.5, top_where=1.0), C.to(self, run_time=1.2, arc1=1.0)),
               at=[(0.0, m.AnimationGroup(push, C.to(self, run_time=1.0, top_alt=0.0, altbar=0.0, others=0.0,
                                                     rings=0.0, dim2=0.35, dim3=0.35, dim4=0.35)))], hold=0.2)

        b = "B02.3"
        back = C.CamMove(self, "range1", run_time=2.4, rate_func=m.ease_in_out_cubic)
        waves = [m.Succession(C.to(self, run_time=0.01, **{f"wf{k}": 0.0, f"wfa{k}": 1.0}),
                              C.to(self, run_time=1.1, rate_func=m.linear, **{f"wf{k}": 1.0}),
                              C.to(self, run_time=0.35, **{f"wfa{k}": 0.0})) for k in (2, 3, 4)]
        C.beat(self, b,
               m.AnimationGroup(*[C.later(0.15 * i, w) for i, w in enumerate(waves)]),
               at=[(0.0, m.AnimationGroup(back, C.to(self, run_time=0.6, top_time=0.0, top_where=0.0, arc1=0.0,
                                                     dim2=1.0, dim3=1.0, dim4=1.0, wfa1=0.0)))], hold=0.3)
        self.save_state(**C.tracker_state(self))
