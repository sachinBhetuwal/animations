"""S03 · Gradient noise (B03.1–B03.7), 3D PBR (shots.yaml): the S02 row sinks into the ground
and a dark plinth becomes the stage; the world dims and the maths takes the light. Stone grid
posts pop up to the zero line, glowing 3D slope arrows spin up on their tops (the real gradients
of world.py), stretch into ramps, and in a push-in on the hero cell the yellow tube is woven from
the two ramps by the S-curve (a point light rides its head). The pull-back completes the line;
it is zero at every post, the hills rise between them and the posts sink: Perlin noise."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import world as W
from common import (CREAM, CX, LAT_X, MUTED, N, NEIGHBOURS, NOISE, PB, RELAXED, YL, ZL, Lerp, Row3D, Slopes3D,
                    Tube3D, bead, beat, bx, ease_out_back, ghost_line, glow_light, holder, lattice3d, later,
                    light_levels, light_state, partial_tube, photo_card, pin_only, plinth, rig_state, scurve_inset, setup_camera,
                    slope_angle, speech_of, stone_post, T, to, camera_to, word_time)
from kit import layout, sfx

DEG = m.DEGREES
SINK = 1.7  # posts and plinth are built this far below and translate up (never scaled)
GROUND = dict(phi=82 * DEG, theta=-70 * DEG, zoom=1.1, focal_distance=60.0, px=0.0, py=0.0, pz=ZL, sx=CX, sy=0.0)
CELL = dict(phi=78 * DEG, theta=-56 * DEG, zoom=2.0, px=bx(16), py=0.0, pz=ZL + 0.3, sx=CX, sy=0.9)  # QA: posts clear of bottom zone


class S03Gradient(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S02Random")
        setup_camera(self, st)
        lv = light_levels(self, st)
        lamp, lamp_i = glow_light(self, NOISE, radius=2.4)

        # S02's last frame: the relaxed row with its neighbour outlines and the ghost line
        row = Row3D(self, RELAXED, highlight=NEIGHBOURS, hl_op=1.0)
        gop = m.ValueTracker(0.45)
        self.add(gop)
        holder(self, lambda: ghost_line(gop.get_value()) if gop.get_value() > 0.005 else None,
               lambda: round(gop.get_value(), 2))
        slab = plinth(z_top=-0.004 - 0.45)  # hidden under the horizon ground until it rises
        self.add(slab)

        card, card_in, card_out = photo_card(self, "perlin_portrait.png", "Ken Perlin", "1983")
        sp = speech_of(self, "B03.1")
        land = word_time(sp, "Ken") - 0.1
        order = sorted(range(N), key=lambda i: min(i, N - 1 - i))  # edges first, inward
        beat(self, "B03.1",
             card_in,
             at=[(0.0, to(row.hl_op, 0.0, run_time=0.35)),
                 (0.0, to(gop, 0.0, run_time=0.9)),
                 (0.2, Lerp([(row.h[i], 0.0) for i in order], stagger=0.03, run_time=2.4, rate_func=m.ease_in_cubic)),
                 (0.0, camera_to(self, run_time=land, rate_func=m.ease_in_out_cubic, **GROUND)),
                 (0.8, slab.animate(run_time=1.4, rate_func=m.ease_out_cubic).shift(0.45 * m.OUT)),
                 (0.3, Lerp([(lv["key"], 1.2), (lv["env"], 0.35), (lv["exposure"], 0.95)], run_time=1.5))])

        # the grid: zero line tube, four stone posts up to it
        zdraw, zop = m.ValueTracker(0.0), m.ValueTracker(0.85)
        self.add(zdraw, zop)
        zpts = [[bx(0) - 0.15, YL, ZL], [bx(N) + 0.15, YL, ZL]]
        holder(self, lambda: partial_tube(zpts, zdraw.get_value(), color=MUTED, radius=0.013, opacity=zop.get_value()),
               lambda: (round(zdraw.get_value(), 3), round(zop.get_value(), 2)))
        posts = [stone_post(k, SINK) for k in range(4)]
        self.add(*posts)
        slopes = Slopes3D(self)
        sp2 = speech_of(self, "B03.2")
        pop = m.AnimationGroup(
            to(zdraw, 1.0, run_time=0.4, rate_func=m.ease_out_cubic),
            *[later(0.15 + 0.14 * k, p.animate(run_time=0.5, rate_func=ease_out_back(1.4)).shift(SINK * m.OUT),
                    sfx.tick(2200 + 120 * k, -26)) for k, p in enumerate(posts)])
        spin = m.AnimationGroup(
            *[later(0.1 * k, m.AnimationGroup(Lerp([(slopes.aop[k], 1.0), (slopes.alen[k], 1.0)], run_time=0.2),
                                              to(slopes.ang[k], slope_angle(k), run_time=0.7,
                                                 rate_func=ease_out_back(1.6)))) for k in range(4)])
        beat(self, "B03.2", pop, spin,
             at=[(0.0, card_out(0.6)),
                 (0.0, camera_to(self, run_time=sp2.duration + 0.4, rate_func=m.smooth,
                                 theta=-66 * DEG, px=0.8 * 0.5))])

        sp3 = speech_of(self, "B03.3")
        beat(self, "B03.3",
             Lerp([(slopes.rlen[k], 0.5) for k in range(4)], stagger=0.12, run_time=0.8, rate_func=m.ease_out_cubic),
             at=[(0.0, camera_to(self, run_time=sp3.duration + 0.3, rate_func=m.smooth, theta=-64 * DEG, px=0.4))])

        # the hero cell: the yellow tube woven from ramps 1 and 2
        line = Tube3D(self, w=(1, 0, 0, 0), x0=LAT_X[1], x1=LAT_X[1], radius=PB["line_r"] * 1.3)
        lamp.at = lambda: line.head() + np.array([0.0, -0.35, 0.25])
        inset = scurve_inset()
        dot = m.Dot(inset[1].get_start(), radius=0.07, color=NOISE)
        pin_only(self, inset, dot)
        sp4 = speech_of(self, "B03.4")
        push = word_time(sp4, "blend") - 0.05
        beat(self, "B03.4",
             m.AnimationGroup(to(line.x1, LAT_X[2], rate_func=m.linear),
                              to(slopes.blend, 1.0, rate_func=m.linear),
                              m.MoveAlongPath(dot, inset[1], rate_func=m.linear),
                              to(lamp_i, 1.4, run_time=0.3),
                              sfx.swell(1.6, -28)),
             at=[(0.0, camera_to(self, run_time=push, rate_func=m.ease_in_out_cubic, **CELL)),
                 (0.0, m.AnimationGroup(*[to(slopes.aop[k], 0.0, run_time=0.6) for k in range(4)],
                                        to(slopes.rop[0], 0.0, run_time=0.6), to(slopes.rop[3], 0.0, run_time=0.6),
                                        to(slopes.rlen[1], 1.0, run_time=0.9), to(slopes.rlen[2], 1.0, run_time=0.9),
                                        to(slopes.rop[1], 0.9, run_time=0.6), to(slopes.rop[2], 0.9, run_time=0.6))),
                 (0.3, m.AnimationGroup(m.Create(inset, run_time=0.6), m.FadeIn(dot, run_time=0.3)))])

        sp5 = speech_of(self, "B03.5")
        beat(self, "B03.5",
             m.AnimationGroup(to(line.x0, 0.0, rate_func=m.smooth, run_time=0.9),
                              to(line.x1, N, rate_func=m.smooth, run_time=0.9)),
             at=[(0.0, camera_to(self, run_time=word_time(sp5, "wandering"), rate_func=m.ease_in_out_cubic,
                                 **{**GROUND, "theta": -66 * DEG, "phi": 81 * DEG, "px": 0.4})),
                 (0.0, m.FadeOut(m.VGroup(inset, dot), run_time=0.5)),
                 (0.0, m.AnimationGroup(*[to(slopes.rop[k], 0.3, run_time=0.6) for k in (1, 2)],
                                        to(slopes.blend, 0.0, run_time=0.6))),
                 ("line$", m.AnimationGroup(*[to(slopes.rop[k], 0.0, run_time=0.6) for k in range(4)],
                                            to(lamp_i, 0.6, run_time=0.8)))])
        self.remove(slopes.mob)

        beads = [bead(lattice3d(k), 0.065) for k in range(4)]
        hills = [Tube3D(self, w=(1, 0, 0, 0), x0=a, x1=b, op=0.0, color="#FFF2A8", radius=PB["line_r"] * 2.0,
                        y=YL - 0.01) for a, b in zip(LAT_X[:-1], LAT_X[1:])]
        flashes = [m.Succession(to(h.op, 0.95, run_time=0.25, rate_func=m.ease_out_cubic),
                                to(h.op, 0.0, run_time=0.45)) for h in hills]
        sp6 = speech_of(self, "B03.6")
        beat(self, "B03.6",
             m.LaggedStart(*flashes, lag_ratio=0.45, run_time=1.4),
             at=[(0.0, camera_to(self, run_time=sp6.duration + 0.4, rate_func=m.smooth,
                                 theta=-74 * DEG, phi=82 * DEG, px=0.0)),
                 ("zero", m.AnimationGroup(m.LaggedStart(*[m.FadeIn(b, scale=2.0) for b in beads], lag_ratio=0.2,
                                                         run_time=0.7),
                                           m.Succession(*[sfx.pop(-28) for _ in range(4)], lag_ratio=1))),
                 ("grid hides", m.AnimationGroup(
                     *[p.animate(run_time=0.8, rate_func=m.ease_in_cubic).shift(-SINK * m.OUT) for p in posts],
                     m.FadeOut(m.Group(*beads), run_time=0.6), to(zop, 0.35, run_time=0.8)))])
        self.remove(*posts, *[h.mob for h in hills])

        title = T("Perlin noise", "title", NOISE)
        plaque = m.VGroup(m.RoundedRectangle(corner_radius=0.08, width=0.62, height=0.82, stroke_color=CREAM,
                                             stroke_width=3), m.Star(5, outer_radius=0.18, color=NOISE, fill_opacity=1))
        m.VGroup(title, plaque).arrange(m.RIGHT, buff=0.25)
        layout.place(m.VGroup(title, plaque), "TOP", pad=0.35)  # QA: badge inside the safe width
        pin_only(self, title, plaque)
        beat(self, "B03.7",
             m.AnimationGroup(m.Write(title, run_time=0.9),
                              m.Succession(to(line.lift, 1.3, run_time=0.4), to(line.lift, 1.0, run_time=0.6)),
                              camera_to(self, zoom=1.18, run_time=0.8, rate_func=m.ease_out_quart)),
             m.AnimationGroup(m.FadeIn(plaque, scale=0.5, run_time=0.4), sfx.chime(880, -26)))
        self.save_state(**rig_state(self), **light_state(lv), zero_op=zop.get_value(), lamp_i=lamp_i.get_value())
