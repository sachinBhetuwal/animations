"""S02 Ã‚Â· Random isn't enough (B02.1Ã¢â‚¬â€œB02.3), 3D PBR (shots.yaml): the camera swings almost side-on
(phi 84, theta -78, fd 60) so the cut row becomes 32 real lit block columns (Row3D, one block
deep); random heights clatter in left -> right; a jolt and a red cross on the spiky comb; then a
ghost yellow tube previews the line, the two neighbours get cream outlines and the comb settles
onto it while the camera dollies in on them."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

from common import (Lerp, COMB, CORE, CX, HERO, NEIGHBOURS, R, RANDOM, RELAXED, Row3D, Skyline, Terrain, beat, buzz,
                    bx, bz, camera_to, cross, light_levels, light_state, PB, cut_plane, ease_out_back, ghost_line, later, pin_only, pulse_dots,
                    rig_state, setup_camera, speech_of, to, word_time)
from kit import sfx

DEG = m.DEGREES
ROWV = dict(phi=84 * DEG, theta=-78 * DEG, zoom=1.0, focal_distance=60.0,
            px=0.0, py=0.09, pz=1.4, sx=CX, sy=-0.6)


class S02Random(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S01Hook")
        setup_camera(self, st)
        lv = light_levels(self, st)
        ter = Terrain(self, front=0.0)
        plane_ = cut_plane()
        sky = Skyline(self, draw=1.0)
        self.add(plane_)
        dots = pulse_dots(0.4)
        self.add_fixed_in_frame_mobjects(dots)

        row = Row3D(self, [0] * len(HERO[:, R]), highlight=NEIGHBOURS)
        sp = speech_of(self, "B02.1")
        t_span = word_time(sp, "every")
        swing = min(1.5, t_span - 0.05)
        beat(self, "B02.1",
             m.AnimationGroup(
                 row.to(RANDOM, stagger=0.03, run_time=1.4, rate_func=ease_out_back(1.4)),
                 m.Succession(*[sfx.tick(1800 + 90 * k, -28) for k in range(8)], lag_ratio=1)),
             at=[(0.0, camera_to(self, run_time=swing, rate_func=m.ease_in_out_cubic, **ROWV)),
                 (0.0, ter.scale(0.0, parts=("rest",), run_time=swing * 0.8, rate_func=m.ease_in_cubic)),
                 (0.0, m.FadeOut(plane_, run_time=0.6)),
                 (0.0, m.FadeOut(dots, run_time=0.6)),
                 (0.2, to(sky.op, 0.0, run_time=0.6)),
                 # the 3D row takes over from the cut-row mesh once the back rows are gone
                 (swing - 0.05, m.AnimationGroup(row.to(HERO[:, R], run_time=0.03, rate_func=m.linear),
                                                 later(0.04, to(ter.s["cut"], 0.0, run_time=0.02,
                                                                rate_func=m.linear))))])

        x = cross(1.0).move_to([CX + bx(16) * 1.0, -0.6 + (bz(10) - 1.4), 0])
        pin_only(self, x)
        beat(self, "B02.2",
             m.AnimationGroup(m.Succession(row.to(COMB, stagger=0.006, run_time=0.25, rate_func=m.rush_from),
                                           row.to(RANDOM, run_time=0.12), row.to(COMB, run_time=0.12)),
                              camera_to(self, zoom=1.04, run_time=0.15, rate_func=m.ease_out_quart),
                              m.Succession(*[sfx.tick(2400 - 60 * k, -28) for k in range(6)], lag_ratio=1)),
             at=[("not", m.AnimationGroup(m.Succession(m.FadeIn(x, scale=1.3, run_time=0.2), m.Wait(0.6),
                                                       m.FadeOut(x, shift=0.6 * m.DOWN, run_time=0.3)), buzz(),
                                          # shots3d B02.2: the key dips 0.2 for 0.8 s on the cross, then returns
                                          m.Succession(to(lv["key"], PB["key_i"] - 0.2, run_time=0.2),
                                                       m.Wait(0.5), to(lv["key"], PB["key_i"], run_time=0.3)),
                                          camera_to(self, zoom=1.02, run_time=0.5)))])

        ghost = ghost_line(0.45)
        sp3 = speech_of(self, "B02.3")
        a, b = NEIGHBOURS
        top = bz((RELAXED[a] + RELAXED[b]) / 2)
        dolly = camera_to(self, zoom=1.25, px=bx(b), pz=top, sx=CX, sy=0.5,
                          run_time=word_time(sp3, "heights$") - word_time(sp3, "smoother") + 0.3,
                          rate_func=m.ease_in_out_cubic)
        # the comb settles onto the line, from the two neighbours outward (user note: end ON the line)
        mid = (a + b) / 2
        order = sorted(range(len(RELAXED)), key=lambda i: abs(i - mid))
        settle = Lerp([(row.h[i], float(RELAXED[i])) for i in order], stagger=0.02,
                      run_time=1.4, rate_func=m.ease_out_cubic)
        beat(self, "B02.3",
             m.AnimationGroup(to(row.hl_op, 1.0, run_time=0.35), later(0.25, settle)),
             at=[("smoother", m.FadeIn(ghost, run_time=0.6)), ("smoother", dolly)])
        self.save_state(**rig_state(self), **light_state(lv))

