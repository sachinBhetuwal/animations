"""S02 · Slice it (B02.1–B02.4): two cuts, matching bands, equal areas wherever the cuts go."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import R, Hero, Slices, counters, formula, orbit, setup_camera
from kit import sfx

# where the cuts are at the end of each beat (scene units, R = 2)
CUT_A = (0.15 * R, 0.45 * R)
CUT_B = (-0.62 * R, -0.25 * R)
CUT_TOP = (0.62 * R, 0.92 * R)


class S02Slices(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S01Hook")
        setup_camera(self, st)
        hero = Hero().add_to(self)
        orbit(self)
        f = formula(st["formula"])
        self.add_fixed_in_frame_mobjects(f)

        sl = Slices(self, *CUT_A, band_op=0.0, plane_op=0.0, slide=4.0, count=0.0).add_to(self)
        self.beat("B02.1", m.AnimationGroup(
            sl.plane_op.animate(run_time=0.4).set_value(1.0),
            sl.slide.animate(run_time=1.3, rate_func=m.ease_out_cubic).set_value(0.0),
            f.animate(run_time=1.0).set_opacity(0.4),
            sfx.whoosh(0.8)))

        c = counters(sl, opacity=0.0)
        self.add_fixed_in_frame_mobjects(c)
        self.beat("B02.2",
                  m.AnimationGroup(sl.ball_op.animate.set_value(1.0), sfx.pop()),
                  m.AnimationGroup(sl.can_op.animate.set_value(1.0), sfx.pop()),
                  m.AnimationGroup(c.animate(run_time=0.3).set_opacity(1.0),
                                   sl.count.animate(run_time=1.2, rate_func=m.ease_out_cubic).set_value(1.0),
                                   m.Succession(*[sfx.tick(2000 + 150 * i) for i in range(6)], lag_ratio=1)))

        self.beat("B02.3",
                  m.AnimationGroup(sl.move(*CUT_B), run_time=1.6),
                  m.AnimationGroup(m.Indicate(c[1], color=self.look.highlight, scale_factor=1.12), sfx.tick(2600)))

        self.beat("B02.4", m.AnimationGroup(sl.move(*CUT_TOP), run_time=1.8))
        self.save_state(z0=CUT_TOP[0], z1=CUT_TOP[1], formula=0.4)
