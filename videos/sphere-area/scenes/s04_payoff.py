"""S04 · Add it up (B04.1–B04.3): every slice matches; stack them; unroll the side; 4πr²."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

from common import (BAND_GOLD, CREAM, FS, HOOK, R, SHEET_FD, SHEET_ZOOM, TEAL, Hero, Sheet, Slices, camera_to, formula, nearest,
                    pin_only, setup_camera, sheet_labels, three, why_overlay, X)
from kit import sfx


def band_pair(z0, z1):
    bt = X["band_teal"]
    return m.Group(three.sphere_zone(R * 1.006, z0, z1, BAND_GOLD, 1.0, res=(96, 6)),
                   three.open_tube(R * 1.03, z0, z1, TEAL, 0.22, res=(96, 2)),
                   three.ring(R * 1.03, z0, TEAL, bt["edge"]), three.ring(R * 1.03, z1, TEAL, bt["edge"]))


class S04Payoff(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S03Why")
        setup_camera(self, st)
        hero = Hero().add_to(self)
        hero.ball.set_opacity(0.45)
        f = formula(0.0)
        self.add_fixed_in_frame_mobjects(f)
        sl = Slices(self, st["z0"], st["z1"], band_op=1.0).add_to(self)
        o = why_overlay()
        left = m.VGroup(o["outline"], o["profile"], o["full"], o["radius"], o["tangent"], o["ref"], o["upright"], o["one"])
        self.add_fixed_in_frame_mobjects(left)

        # [So every slice of the ball]: back to 3D, the overlay and the study band go
        theta = self.camera.theta_tracker.get_value()
        back = m.AnimationGroup(
            m.FadeOut(left, run_time=0.6),
            camera_to(self, phi=HOOK["phi"], theta=nearest(-62 * m.DEGREES, theta), focal_distance=HOOK["focal_distance"],
                      zoom=1.0),
            self.pin_x.animate.set_value(0.0), self.pin_z.animate.set_value(0.0),
            hero.ball.animate.set_opacity(1.0), sl.bands_to(0.0), run_time=2.2, rate_func=m.ease_in_out_sine)

        zs = np.linspace(-R, R, 11)
        pairs = [band_pair(a + 0.02, b - 0.02) for a, b in zip(zs[:-1], zs[1:])]
        stack = m.LaggedStart(*[m.AnimationGroup(m.FadeIn(p), sfx.tick(1500 + 120 * i)) for i, p in enumerate(pairs)],
                              lag_ratio=0.35, run_time=2.2)
        whole = m.AnimationGroup(*[m.FadeOut(p) for p in pairs], hero.glow_ball(0.5), hero.paint_side(),
                                 run_time=0.8)
        self.beat("B04.1", back, stack, whole)

        # [Unroll it]: side-on, the painted side peels into a flat sheet in front of the ball
        sh = Sheet(self, t=0.0, opacity=0.0)
        theta = self.camera.theta_tracker.get_value()
        unroll = m.AnimationGroup(
            # pull back (not shrink) so the true-size sheet fits: its 2r height stays the ball's
            camera_to(self, phi=90 * m.DEGREES, theta=nearest(-90 * m.DEGREES, theta), focal_distance=SHEET_FD,
                      zoom=SHEET_ZOOM),
            # faint while it rolls past the gold ball (teal over gold reads green), fuller once flat
            m.Succession(sh.op.animate(run_time=0.4).set_value(0.22), m.Wait(1.4),
                         sh.op.animate(run_time=0.6).set_value(0.55)),
            hero.tint.animate(run_time=0.4).set_fill(opacity=0.0),
            sh.t.animate(rate_func=m.smooth).set_value(1.0),
            hero.glow.animate.set_fill(opacity=0.0), hero.ball.animate.set_opacity(0.5),
            *[r.animate.set_stroke(opacity=0.25) for r in hero.rims], sfx.whoosh(1.2), run_time=2.4)
        b1, l1, b2, l2 = sheet_labels()
        pin_only(self, b1, l1, b2, l2)
        self.beat("B04.2", unroll,
                  m.AnimationGroup(m.GrowFromCenter(b1), m.Write(l1), run_time=0.7),
                  m.AnimationGroup(m.GrowFromCenter(b2), m.Write(l2), run_time=0.7))

        # [2πr × 2r] is [4πr²]: copies of the labels fly into the product, which becomes 4πr²
        # three separate parts centred on one line (one MathTex split into args set "2r" high)
        prod = m.VGroup(*[m.MathTex(t, font_size=FS["formula"] * 0.8, color=CREAM) for t in (r"2\pi r", r"\times", r"2r")])
        prod.arrange(m.RIGHT, buff=0.22).next_to(l1, m.DOWN, buff=0.45)
        res = m.MathTex(r"4\pi r^2", font_size=FS["formula"] * 0.8, color=CREAM).move_to(prod)
        c1, c2 = l1.copy(), l2.copy()  # on top of the labels: invisible until they move
        pin_only(self, prod, res, c1, c2)
        build = m.AnimationGroup(m.Transform(c1, prod[0]), m.Transform(c2, prod[2]), m.FadeIn(prod[1]), run_time=0.9)
        land = m.Succession(
            m.AnimationGroup(m.FadeOut(m.VGroup(c1, c2, prod[1]), scale=0.6), m.FadeIn(res, scale=1.4), sfx.swell(2.4),
                             run_time=0.7),
            m.AnimationGroup(res.animate.move_to(f).set_opacity(0.0), f.animate.set_opacity(1.0), run_time=0.8),
            m.Indicate(f, color=self.look.highlight, scale_factor=1.15, run_time=0.8))
        self.beat("B04.3", build, land)
        self.save_state(sheet_t=1.0, ball_op=0.5, formula=1.0)
