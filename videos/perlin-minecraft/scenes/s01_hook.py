"""S01 · Hook (B01.1–B01.2), 3D PBR (shots.yaml): frame 0 = the sting's last frame (HOOK camera,
octave 1 at GROW0, dim pulse dots). The plain finishes rising while the camera orbits slowly
(theta -62 -> -52, phi 64 -> 61, linear) and pushes 0.8 -> 0.86 onto "four"; three overshoot pulses
add octaves 2-4. B01.2 orbits back to -62/64; on "So what is it?" the cut plane slides in, the front
half drops through the slab, the camera pushes onto the back half and the yellow skyline tube
draws left -> right along the cut face."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import (CUT_PIN, GROW0, HOOK, Skyline, Terrain, beat, camera_to, clack, cut_plane, ease_out_back,
                    later, pulse_dots, rig_state, setup_camera, speech_of, to, word_time)
from kit import sfx

DEG = m.DEGREES


class S01Hook(ks.Short3D):
    def construct(self) -> None:
        setup_camera(self, HOOK)
        ter = Terrain(self, w=(GROW0, 0, 0, 0))
        dots = pulse_dots()
        self.add_fixed_in_frame_mobjects(dots)

        sp = speech_of(self, "B01.1")
        t_mtn = word_time(sp, "mountain$")
        t_four = word_time(sp, "four")
        span = sp.duration + self.hold
        # frame 0 already moving: linear rise and linear orbit (the sting's end velocity)
        rise = to(ter.w[0], 1.0, run_time=t_mtn, rate_func=m.linear)
        orbit = camera_to(self, theta=-52 * DEG, phi=HOOK["phi"] - 3 * DEG, run_time=span, rate_func=m.linear)
        push = camera_to(self, zoom=0.86, run_time=0.5, rate_func=m.ease_out_quart)

        def pulse(k):
            return m.AnimationGroup(to(ter.w[k], 1.0, run_time=0.32, rate_func=ease_out_back(1.2)),
                                    dots[k].animate(run_time=0.22).set_fill(opacity=1.0), clack(760 + 160 * k))

        beat(self, "B01.1",
             m.AnimationGroup(dots[0].animate(run_time=0.4).set_fill(opacity=1.0)),
             m.Succession(pulse(1), m.Wait(0.06), pulse(2), m.Wait(0.06), pulse(3)),
             at=[(0.0, rise), (0.0, orbit), (t_mtn - 0.12, clack(760)), (max(t_four - 0.45, 0), push)])

        sp2 = speech_of(self, "B01.2")
        t_q = word_time(sp2, "So")
        plane_ = cut_plane()
        sky = Skyline(self, draw=0.0)
        beat(self, "B01.2",
             m.AnimationGroup(
                 m.FadeIn(plane_, shift=5 * m.RIGHT, run_time=0.4, rate_func=m.ease_out_cubic),
                 later(0.15, to(ter.drop, 1.0, run_time=0.5, rate_func=m.ease_in_quad if hasattr(m, "ease_in_quad")
                                else m.ease_in_cubic)),
                 later(0.2, camera_to(self, zoom=0.95, run_time=1.0, rate_func=m.ease_out_quart, **CUT_PIN)),
                 later(0.5, to(sky.draw, 1.0, run_time=0.7, rate_func=m.linear)),
                 sfx.whoosh(0.7)),
             at=[(0.0, camera_to(self, theta=HOOK["theta"], phi=HOOK["phi"], run_time=max(t_q - 0.1, 1.0),
                                 rate_func=m.ease_in_out_cubic)),
                 (t_q, dots.animate(run_time=0.5).set_fill(opacity=0.4))])
        ter.s["front"].set_value(0.0)  # dropped out of frame: gone
        self.save_state(**rig_state(self))
