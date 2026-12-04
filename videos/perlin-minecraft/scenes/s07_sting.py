"""S07 · Sting (B07.1), 3D PBR (shots.yaml): from S06's last frame (the true-size slice with its
Y 256 peak, the axis, the continentalness tile) the slice sinks row by row while the camera swings
back to the hook; the hero field rises around the pin, a seed types in TOP, the mountain flattens
to the plain and regrows from the same seed. The camera ends on a LINEAR orbit and octave 1 on a
LINEAR rise at exactly S01's start velocities, landing on S01's frame 0 (HOOK camera, octave 1 at
GROW0, rig at the look's values, dim pulse dots, ground disc back): the Short loops."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import (GROW0, HOOK, MAP_NAMES, NOISE, PB, SL_BACK, TOP_C, Slice3D, T, Terrain, YAxis, beat,
                    camera_to, later, light_levels, map_tile, pin_only, pulse_dots, rig_state, scenery,
                    setup_camera, slice_frame, speech_of, to, word_time)
from kit import layout, sfx

DEG = m.DEGREES
LIN = 1.3  # the camera's last LIN seconds: S01's linear orbit, already running


class S07Sting(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S06Modern")
        setup_camera(self, st)
        lv = light_levels(self, st)
        disc = scenery()[1]
        self.remove(disc)  # S06 took the ground disc out (it hid the slice below Y 63)

        # ── S06's last frame ──
        s3 = Slice3D(self, noise=1, lo=1, hi=1, peak=1, water=1, rise=1, gop=1, marks=0)
        frame_ = slice_frame().shift(SL_BACK * m.UP)
        self.add(frame_)
        yax = YAxis(self, op=1.0)
        yax.add_tick(256).set_value(1.0)
        tile = map_tile(0, MAP_NAMES[0][1], height=1.35)
        tile.move_to(TOP_C)
        self.add_fixed_in_frame_mobjects(tile)

        ter = Terrain(self, front=0.0, cut=0.0, rest=0.0)
        seed = T("seed 1983", "label", NOISE)
        layout.place(seed, "TOP")
        seed.set_opacity(0.0)
        pin_only(self, seed)
        dots = pulse_dots()
        pin_only(self, dots)

        # ── timing: end exactly on S01's start velocities ──
        sp = speech_of(self, "B07.1")
        end = sp.duration + 0.65  # the caption clears (kit holds it 0.6 s) before the loop
        sp1 = speech_of(self, "B01.1")
        span1 = sp1.duration + self.hold
        rate = (1.0 - GROW0) / word_time(sp1, "mountain$")  # S01's linear octave-1 rise (per second)
        t_same = word_time(sp, "Same") - 0.05  # the regrow starts on "Same seed"
        # ease-in power ramp 0 -> GROW0 over [t_same, end]: slower first, ending at S01's linear speed
        kpow = max(1.0, rate * (end - t_same) / GROW0)
        bq = min(max((kpow - 2.0) / 10.0, 0.0), 1.0)  # s^2 / s^12 blend: visible rise from the start, f'(1) = kpow
        t_rise = t_same
        t_lin = end - LIN
        pre = dict(HOOK, theta=HOOK["theta"] - 10 * DEG * LIN / span1, phi=HOOK["phi"] + 3 * DEG * LIN / span1)
        t_but = max(word_time(sp, "but"), 1.35)  # let the risen mountain read first
        flat_t = max(min(t_rise - t_but - 0.02, 0.7), 0.25)

        away = m.AnimationGroup(
            to(s3.t["gop"], 0.0, run_time=0.3), to(s3.t["rise"], 0.0, run_time=1.1, rate_func=m.ease_in_cubic),
            to(yax.op, 0.0, run_time=0.4), m.FadeOut(frame_, run_time=0.5), m.FadeOut(tile, run_time=0.4),
            # slice gone: the ground disc returns (unlit, dark: matches the dome below the horizon)
            later(1.15, m.UpdateFromAlphaFunc(m.Mobject(), lambda *_: self.add(disc) if disc not in self.mobjects
                                              else None, run_time=0.02)))
        rig = m.AnimationGroup(to(lv["key"], PB["key_i"], run_time=2.5), to(lv["rim"], PB["rim_i"], run_time=2.5),
                               to(lv["env"], PB["env"], run_time=2.5), to(lv["exposure"], PB["exposure"], run_time=2.5))
        beat(self, "B07.1",
             m.AnimationGroup(seed.animate(run_time=0.3).set_opacity(1.0).scale(1.08),
                              later(0.3, seed.animate(run_time=0.3).scale(1 / 1.08)), sfx.tick(1800, -26)),
             m.AnimationGroup(m.FadeOut(seed, run_time=0.5), m.FadeIn(dots, run_time=0.5)),
             at=[(0.0, away), (0.0, rig),
                 (0.0, camera_to(self, run_time=t_lin, log_zoom=True, rate_func=m.ease_in_out_cubic,
                                 **{k: pre[k] for k in ("phi", "theta", "zoom", "focal_distance", "px", "py", "pz",
                                                         "sx", "sy")})),
                 (t_lin, camera_to(self, theta=HOOK["theta"], phi=HOOK["phi"], run_time=LIN, rate_func=m.linear)),
                 (0.2, ter.scale(1.0, run_time=1.0, rate_func=m.ease_out_cubic)),
                 (0.15, seed.animate(run_time=0.5).set_opacity(0.7)),
                 (t_but, m.AnimationGroup(ter.weights((0, 0, 0, 0), run_time=flat_t, rate_func=m.ease_in_out_sine),
                                          sfx.whoosh(0.6, -30))),
                 (t_rise, to(ter.w[0], GROW0, run_time=end - t_rise, rate_func=lambda s: (1 - bq) * s * s + bq * s ** 12))],
             hold=0)
        print(f"S07: kpow {kpow:.2f} end {end:.2f} t_but {t_but:.2f} t_rise {t_rise:.2f} t_lin {t_lin:.2f} scene {self.time:.2f}")
        self.save_state(**rig_state(self), **{k: v for k, v in
                                               dict(key_i=lv["key"].get_value(), rim_i=lv["rim"].get_value(),
                                                    env_i=lv["env"].get_value(),
                                                    exposure=lv["exposure"].get_value()).items()})
