"""S04 · Where spheres meet (B04.1-B04.4): circle, two points, dive to you; the catch."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C


def grow(scene, k, dur=1.1):
    """A satellite's wavefront grows to its range, then freezes as its range sphere."""
    return m.Succession(C.to(scene, run_time=0.01, **{f"wf{k}": 0.0, f"wfa{k}": 1.0, f"dim{k}": 1.0}),
                        C.to(scene, run_time=dur, rate_func=m.linear, **{f"wf{k}": 1.0}),
                        m.AnimationGroup(C.to(scene, run_time=0.4, **{f"sph{k}": 1.0}),
                                         C.to(scene, run_time=0.4, **{f"wfa{k}": 0.0})))


class S04Meet(ks.Short3D):
    def construct(self):
        C.start(self, "S03Sphere")

        b = "B04.1"
        C.beat(self, b, grow(self, 2), C.to(self, run_time=1.4, rate_func=m.linear, ring12=1.0),
               at=[(0.0, m.AnimationGroup(C.CamMove(self, "meet", run_time=2.4, rate_func=m.ease_in_out_cubic),
                                          C.to(self, run_time=0.6, dim3=0.3, dim4=0.0, sat4=0.0)))], hold=0.2)

        b = "B04.2"
        C.beat(self, b, grow(self, 3),
               m.Succession(C.to(self, run_time=0.25, rate_func=m.rush_from, pts=1.0, far=1.0, flare=1.0),
                            C.to(self, run_time=0.5, flare=0.0)), hold=0.25)

        b = "B04.3"
        s = C.wt(self, b, "the other")
        # two-stage dive (straight down over you, then tilt to the map table): the direct path
        # grazed the Earth and gave a black frame
        dive = m.Succession(C.CamMove(self, "approach", run_time=1.3, rate_func=m.ease_in_cubic),
                            C.CamMove(self, "ground", run_time=1.2, rate_func=m.ease_out_cubic))
        land = m.AnimationGroup(C.later(1.0, C.to(self, run_time=0.9, local=1.0, earth_lights=0.0)),
                                C.later(1.8, C.to(self, run_time=0.5, tr1=1.0, tr2=1.0, tr3=1.0)),
                                C.later(2.3, m.Succession(C.to(self, run_time=0.15, flare=1.0),
                                                          C.to(self, run_time=0.5, flare=0.0))))
        C.beat(self, b, m.AnimationGroup(dive, land, C.to(self, run_time=0.6, ring12=0.0)),
               at=[(0.0, C.to(self, run_time=0.8, far=0.25))], hold=0.3)

        b = "B04.4"
        shiver = m.Succession(*[C.to(self, run_time=0.07, bias=v) for v in (0.5, -0.4, 0.3, -0.2, 0.0)],
                              *[C.to(self, run_time=0.08, you=v) for v in (0.3, 1.0, 0.4, 1.0)])
        C.beat(self, b, shiver, hold=0.3)
        self.save_state(**C.tracker_state(self))
