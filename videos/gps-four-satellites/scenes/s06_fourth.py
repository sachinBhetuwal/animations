"""S06 · The fourth satellite (B06.1-B06.5): the gold sphere misses -> the gap is the clock error;
nudge the clock, all four spheres shrink together into one point; four unknowns; atomic time."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C
import world as W


def fix_point():
    import common as Cm  # noqa: F401

    return W.false_fix(W.C_KM_PER_US * 10.0 / 1000.0)[0]


class S06Fourth(ks.Short3D):
    def construct(self):
        C.start(self, "S05Clock")
        C.mark(self, "check", "✓", "#5BE38A", fix_point, offset=(0.42, 0.42), size=84)
        C.mark(self, "qmark", "?", C.RED, fix_point, offset=(0.42, 0.42), size=96)
        C.top(self, "top_xyz", "x   y   z", C.LOOK.highlight, 90, dx=-0.9)
        C.top(self, "top_t", "+  t", C.GOLD, 90, dx=1.55)

        b = "B06.1"
        C.beat(self, b, m.AnimationGroup(C.to(self, run_time=0.01, sat4=1.0, sph4=1.0, dim4=1.0),
                                         C.to(self, run_time=0.9, rate_func=m.rush_from, tr4=1.0)), hold=0.2)

        b = "B06.2"
        C.beat(self, b, C.to(self, run_time=1.0, gap=1.0),
               m.AnimationGroup(C.to(self, run_time=0.3, check=0.0), C.later(0.15, C.to(self, run_time=0.3, qmark=1.0)),
                                m.Succession(*[C.to(self, run_time=0.18, gap=v) for v in (0.6, 1.0, 0.6, 1.0)])),
               hold=0.25)

        b = "B06.3"
        s_sh, e_sh = C.wt(self, b, "shrinks"), C.wt(self, b, "one point")
        C.beat(self, b,
               C.to(self, run_time=0.8, rate_func=m.smooth, phone_hand=-0.02),
               C.to(self, run_time=max(e_sh - s_sh, 1.0), rate_func=m.ease_in_out_cubic, bias=0.0),
               m.AnimationGroup(C.to(self, run_time=0.2, rate_func=m.rush_from, flare=1.0, gap=0.0, fix=0.0, qmark=0.0),
                                C.to(self, run_time=0.3, you=1.0, you_ghost=0.0),
                                C.later(0.25, C.to(self, run_time=0.7, flare=0.0))),
               at=[(s_sh, C.CamMove(self, "fix", run_time=max(e_sh - s_sh, 1.0) + 0.3, rate_func=m.smooth))],
               hold=0.35)

        b = "B06.4"
        C.beat(self, b, m.AnimationGroup(C.to(self, run_time=0.6, axes=1.0), C.to(self, run_time=0.5, top_xyz=1.0)),
               m.AnimationGroup(C.to(self, run_time=0.4, rate_func=m.rush_from, top_t=1.0),
                                m.Succession(C.to(self, run_time=0.15, clock_phone=0.5), C.to(self, run_time=0.2, clock_phone=1.0))),
               hold=0.25)

        b = "B06.5"
        rise = C.CamMove(self, "bonus", run_time=3.4, rate_func=m.ease_in_out_cubic)
        C.beat(self, b,
               C.to(self, run_time=0.9, phone_lock=1.0),
               C.to(self, run_time=1.6, threads=1.0),
               at=[(0.0, m.AnimationGroup(rise, C.to(self, run_time=0.5, top_xyz=0.0, top_t=0.0, axes=0.0),
                                          C.later(0.3, C.to(self, run_time=1.4, local=0.0, earth_lights=1.0,
                                                            tr1=0.0, tr2=0.0, tr3=0.0, tr4=0.0,
                                                            sph1=0.0, sph2=0.0, sph3=0.0, sph4=0.0)),
                                          C.to(self, run_time=0.6, clock_atomic=1.0)))], hold=0.3)
        self.save_state(**C.tracker_state(self))
