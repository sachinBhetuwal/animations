"""S05 · Sting (B05.1): the side rolls back, the camera returns to the hook view, and the ball
lifts back to where frame 0 has it, so the Short loops."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import (BALL_START, GLASS, HOOK, Hero, Sheet, camera_to, formula, nearest, setup_camera, sheet_labels)
from kit import sfx


class S05Sting(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S04Payoff")
        setup_camera(self, st)
        hero = Hero().add_to(self)
        hero.ball.set_opacity(st["ball_op"])
        for r in hero.rims:
            r.set_stroke(opacity=0.25)
        f = formula(st["formula"])
        sh = Sheet(self, t=st["sheet_t"], opacity=0.6)
        labels = m.VGroup(*sheet_labels())
        self.add_fixed_in_frame_mobjects(f, labels)

        theta = self.camera.theta_tracker.get_value()
        home = m.AnimationGroup(
            m.FadeOut(labels, run_time=0.5),
            sh.t.animate(rate_func=m.smooth).set_value(0.0),
            camera_to(self, phi=HOOK["phi"], theta=nearest(HOOK["theta"], theta), focal_distance=HOOK["focal_distance"],
                      zoom=HOOK["zoom"]),
            hero.ball.animate.set_opacity(1.0),
            hero.rims[0].animate.set_stroke(GLASS["rim"], opacity=0.9), hero.rims[1].animate.set_stroke(GLASS["rim"], opacity=0.6),
            # fade the sheet while it is still curling: a full teal can would turn the ball green
            sh.op.animate(run_time=1.2, rate_func=m.ease_in_cubic).set_value(0.0),
            sfx.whoosh(1.0), run_time=2.6, rate_func=m.ease_in_out_sine)
        lift = m.AnimationGroup(hero.ballg.animate(rate_func=m.ease_out_cubic).shift(BALL_START * m.OUT),
                                f.animate.set_opacity(0.0), run_time=1.1)
        self.beat("B05.1", home, lift, hold=0.4)
        self.save_state()
