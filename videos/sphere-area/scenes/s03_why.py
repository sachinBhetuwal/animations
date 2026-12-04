"""S03 · Why they match (B03.1–B03.2): one camera move to side-on, then the cancel."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

from common import (SIDE_FD, SIDE_PIN, SIDE_ZOOM, THIN, Hero, Slices, camera_to, counters, formula, nearest, orbit, pin_only,
                    setup_camera, why_overlay)
from kit import sfx


class S03Why(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S02Slices")
        setup_camera(self, st)
        hero = Hero().add_to(self)
        orbit(self)
        f = formula(st["formula"])
        sl = Slices(self, st["z0"], st["z1"], band_op=1.0, plane_op=1.0).add_to(self)
        c = counters(sl)
        self.add_fixed_in_frame_mobjects(f, c)
        o = why_overlay()
        pin_only(self, *o.values())  # 2D over the 3D view (added later by their animations)

        # [Look from the side.]: stop the orbit, swing to side-on; the band thins to the one we study
        orbit(self, False)
        theta = self.camera.theta_tracker.get_value()
        side = m.AnimationGroup(
            camera_to(self, phi=90 * m.DEGREES, theta=nearest(-90 * m.DEGREES, theta), focal_distance=SIDE_FD,
                      zoom=SIDE_ZOOM),
            self.pin_x.animate.set_value(SIDE_PIN[0]), self.pin_z.animate.set_value(SIDE_PIN[1]),
            sl.move(*THIN), sl.plane_op.animate.set_value(0.0),
            c.animate.set_opacity(0.0), f.animate.set_opacity(0.0),
            hero.ball.animate.set_opacity(0.45), run_time=2.0, rate_func=m.ease_in_out_sine)
        show = m.AnimationGroup(m.Create(o["outline"]), m.FadeIn(o["profile"]), run_time=0.6)
        self.beat("B03.1",
                  m.Succession(side, show),
                  m.AnimationGroup(m.Create(o["full"]), m.GrowArrow(o["radius"]), run_time=0.9),
                  m.AnimationGroup(m.Create(o["tangent"]), run_time=0.7),
                  # TransformFromCopy and Indicate add their mobject when the beat starts, not when
                  # their delayed span does: only animations that start invisible (Create, Write,
                  # FadeIn, Grow*) are safe on objects not yet on screen
                  m.AnimationGroup(m.Create(o["ref"]), m.Create(o["upright"]), run_time=1.0))

        self.beat("B03.2",
                  m.Write(o["lab_cos"], run_time=0.6),
                  m.Write(o["lab_sec"], run_time=0.6),
                  m.Succession(
                      m.AnimationGroup(o["lab_cos"].animate.move_to(o["one"]), o["lab_sec"].animate.move_to(o["one"]),
                                       run_time=0.6, rate_func=m.ease_in_cubic),
                      m.AnimationGroup(m.FadeOut(o["lab_cos"], scale=0.4), m.FadeOut(o["lab_sec"], scale=0.4),
                                       m.FadeIn(o["one"], scale=1.4), sfx.chime(), run_time=0.5)))
        self.save_state(z0=THIN[0], z1=THIN[1], pin_x=SIDE_PIN[0], pin_z=SIDE_PIN[1])
