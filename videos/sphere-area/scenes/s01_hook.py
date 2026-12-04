"""S01 · Hook (B01.1–B01.3): the ball is already falling into the can at frame 0."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import BALL_START, HOOK, Hero, formula, orbit, pin_only, setup_camera
from kit import sfx


class S01Hook(ks.Short3D):
    def construct(self) -> None:
        setup_camera(self, HOOK)
        hero = Hero(ball_z=BALL_START).add_to(self)
        orbit(self)

        drop = hero.ballg.animate(run_time=1.1, rate_func=m.ease_out_bounce).shift(BALL_START * m.IN)
        push = self.camera.zoom_tracker.animate(run_time=3.4, rate_func=m.smooth).set_value(1.0)
        self.beat("B01.1",
                  m.AnimationGroup(drop, push, m.Succession(m.Wait(0.62), sfx.thud())),
                  m.AnimationGroup(hero.paint_side(), sfx.whoosh(0.5, -30)))

        f = formula()
        pin_only(self, f)
        self.beat("B01.2",
                  m.AnimationGroup(hero.pulse_ball(0.6), hero.pulse_side(peak=0.2, base=0.08), sfx.pop()),
                  m.Write(f, run_time=1.0))

        self.beat("B01.3",
                  m.AnimationGroup(hero.glow_ball(0.45), hero.paint_side(on=False)),
                  m.AnimationGroup(hero.glow.animate.set_fill(opacity=0.0), hero.paint_side()), hold=0)
        self.play(hero.paint_side(on=False), run_time=0.25)  # back to glass for S02 (replaces the hold)
        self.save_state(formula=1.0)
        self.save_state(formula=1.0)
