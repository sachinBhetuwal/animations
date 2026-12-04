"""S04 · Four layers (B04.1–B04.7), 3D PBR (shots.yaml): the S03 tube recolours cyan as layer 1
and the 32-column block row rises out of the plinth under it; each next octave draws as a
glowing tube floating above the row, then falls onto it: the yellow sum and the columns take it.
After four, the row is the hook's cut face (a ghost of its skyline flashes). The octaves are
named (TOP strips), mapped to scale (wide = mountains, close = rocks), and a 3D tower of rods
1, 1/2, 1/4, 1/8 stands beside the row, stopping short of the dashed "2" ring."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import world as W
from common import (CREAM, CX, MUTED, N, NOISE, OCT, OFF, PB, STRIP_X0, U, YL, ZL, Lerp, Row3D, Strips, T, Tube3D,
                    beat, bx, bz, camera_to, clack, ease_out_back, glow_light, holder, later, light_levels,
                    light_state, partial_tube, pin_only, plinth, rig_state, rod, screen_of, setup_camera,
                    skyline_pts, speech_of, strip_y, to, word_time)
from kit import layout, sfx

DEG = m.DEGREES
FLOAT = 2.4  # the falling octave floats this high above its landing place (scene units)
ROW = dict(phi=82 * DEG, theta=-76 * DEG, zoom=1.0, focal_distance=60.0, px=0.0, py=0.0, pz=ZL, sx=CX, sy=-0.6)
SDROP = 60 / 135  # QA: strips ~60 px lower, out of the strict top band
TX, TU = OFF + 0.55, 2.0  # the tower's x and its unit length
TOWER = dict(phi=80 * DEG, theta=-72 * DEG, zoom=1.08, focal_distance=60.0, px=0.35, py=0.0, pz=TU * 1.0,
             sx=CX - 0.9, sy=-0.1)  # QA: tower left of the button rail


class S04Octaves(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S03Gradient")
        setup_camera(self, st)
        lv = light_levels(self, st)
        lamp, lamp_i = glow_light(self, NOISE, radius=2.4)
        lamp_i.set_value(st.get("lamp_i", 0.6))
        flash, flash_i = glow_light(self, OCT[1], radius=3.0)
        flash.move_to([0.0, -0.6, 0.5])

        # S03's last frame
        self.add(plinth())
        zop = m.ValueTracker(st.get("zero_op", 0.35))
        self.add(zop)
        zpts = [[bx(0) - 0.15, YL, ZL], [bx(N) + 0.15, YL, ZL]]
        holder(self, lambda: partial_tube(zpts, 1.0, color=MUTED, radius=0.013, opacity=zop.get_value()),
               lambda: round(zop.get_value(), 2))
        line = Tube3D(self, w=(1, 0, 0, 0), color=NOISE, color_b=OCT[0], radius=PB["line_r"] * 1.3)
        lamp.at = lambda: line.head() + np.array([0.0, -0.35, 0.25])
        title = T("Perlin noise", "title", NOISE)
        plaque = m.VGroup(m.RoundedRectangle(corner_radius=0.08, width=0.62, height=0.82, stroke_color=CREAM,
                                             stroke_width=3), m.Star(5, outer_radius=0.18, color=NOISE, fill_opacity=1))
        layout.place(m.VGroup(title, plaque).arrange(m.RIGHT, buff=0.4), "TOP")
        self.add_fixed_in_frame_mobjects(title, plaque)

        row = Row3D(self, [0] * N)
        strips = Strips(self, drop=SDROP)
        sp = speech_of(self, "B04.1")
        beat(self, "B04.1",
             m.AnimationGroup(to(line.mix, 1.0, run_time=0.3), strips.show(0, run_time=0.6),
                              row.to(W.columns([0]), stagger=0.02, run_time=1.2, rate_func=ease_out_back(1.2))),
             at=[(0.0, camera_to(self, run_time=word_time(sp, "Layer") - 0.05, rate_func=m.ease_in_out_cubic, **ROW)),
                 (0.0, m.FadeOut(m.Group(title, plaque), shift=0.6 * m.UP, run_time=0.6)),
                 (0.0, to(zop, 0.0, run_time=0.8)),
                 (0.0, to(lamp_i, 0.0, run_time=1.0)),
                 (0.0, Lerp([(lv["key"], 1.9), (lv["env"], 0.5), (lv["exposure"], 1.0)], run_time=1.5))])

        total = Tube3D(self, w=(1, 0, 0, 0), color=NOISE, op=0.0, radius=PB["line_r"] * 1.3, y=YL - 0.005)

        def octave(k):
            """Octave k as a floating tube (drawn in mid-air), plus its drop onto the running sum."""
            f = Tube3D(self, w=[0.0] * k + [1.0] + [0.0] * (3 - k), color=OCT[k], x0=0.0, x1=0.0, dz=FLOAT,
                       radius=PB["line_r"] * 1.1, y=YL - 0.01)
            draw = to(f.x1, N, run_time=0.8, rate_func=m.smooth)
            ws = [1.0 if j <= k else 0.0 for j in range(4)]

            def setcol(*_):
                flash.light_color = m.ManimColor(OCT[k])
            fall = m.AnimationGroup(
                Lerp([(f.dz, 0.0)] + [(f.w[j], 1.0) for j in range(k)], run_time=0.4, rate_func=m.ease_in_quad),
                later(0.4, m.AnimationGroup(
                    total.weights(ws, run_time=0.3), to(total.op, 1.0, run_time=0.2), to(line.op, 0.0, run_time=0.2),
                    to(f.op, 0.0, run_time=0.35),
                    row.to(W.columns(range(k + 1)), run_time=0.6, rate_func=ease_out_back(1.4)),
                    m.UpdateFromAlphaFunc(m.Mobject(), setcol, run_time=0.01),
                    m.Succession(to(flash_i, 0.9, run_time=0.05), to(flash_i, 0.0, run_time=0.4)),
                    sfx.thud(-22))))
            return f, draw, fall

        f2, draw2, fall2 = octave(1)
        tag = T("×2 detail, ½ height", 36, OCT[1]).move_to([CX + 1.45, strip_y(1, drop=SDROP), 0])
        tag.move_to([layout.TOP.center[0] + 1.3, layout.TOP.units[1] - 0.3, 0])
        pin_only(self, tag)
        sp2 = speech_of(self, "B04.2")
        beat(self, "B04.2",
             m.AnimationGroup(draw2, strips.show(1, run_time=0.8), to(strips.op[0], 0.5, run_time=0.5)),
             m.FadeIn(tag, scale=1.2, run_time=0.35),
             fall2,
             at=[(0.0, camera_to(self, run_time=1.1, rate_func=m.ease_in_out_cubic, phi=78 * DEG, zoom=0.92)),
                 ("Add", camera_to(self, run_time=0.8, rate_func=m.ease_out_quart, phi=81 * DEG))])

        f3, draw3, fall3 = octave(2)
        sp3 = speech_of(self, "B04.3")
        beat(self, "B04.3",
             m.AnimationGroup(draw3, strips.show(2, run_time=0.8), to(strips.op[1], 0.5, run_time=0.5),
                              m.FadeOut(tag, run_time=0.4)),
             fall3,
             at=[(0.0, camera_to(self, run_time=sp3.duration, rate_func=m.smooth, theta=-72 * DEG))])

        f4, draw4, fall4 = octave(3)
        gop = m.ValueTracker(0.0)
        self.add(gop)
        gpts = skyline_pts(y=YL - 0.02)
        holder(self, lambda: partial_tube(gpts, 1.0, color=NOISE, radius=PB["line_r"] * 0.9, opacity=gop.get_value()),
               lambda: round(gop.get_value(), 2))
        beat(self, "B04.4",
             m.AnimationGroup(m.AnimationGroup(draw4, run_time=0.6), strips.show(3, run_time=0.6),
                              to(strips.op[2], 0.5, run_time=0.5)),
             m.AnimationGroup(fall4, camera_to(self, zoom=1.0, run_time=0.6, rate_func=m.ease_out_quart),
                              later(0.45, m.Succession(to(gop, 0.5, run_time=0.2), to(gop, 0.0, run_time=0.4)),
                                    clack(760, -28))))

        x2 = m.VGroup(*[T("×2", 30, CREAM).move_to([STRIP_X0 + N * U + 0.4, (strip_y(k, drop=SDROP) + strip_y(k + 1, drop=SDROP)) / 2, 0])
                        for k in range(3)])
        staff = m.VGroup(*[m.Line([STRIP_X0, strip_y(k, drop=SDROP), 0], [STRIP_X0 + N * U, strip_y(k, drop=SDROP), 0], color=MUTED,
                                  stroke_width=2, stroke_opacity=0.55) for k in range(4)])
        pin_only(self, x2, staff)
        sp5 = speech_of(self, "B04.5")
        beat(self, "B04.5",
             m.AnimationGroup(strips.ops([1, 1, 1, 1], run_time=0.6), to(lv["key"], 1.5, run_time=0.6),
                              to(total.op, 0.5, run_time=0.6)),
             at=[(0.0, camera_to(self, run_time=sp5.duration, rate_func=m.smooth, zoom=0.96, theta=-76 * DEG)),
                 ("like in music", m.LaggedStart(*[m.Create(s) for s in staff], lag_ratio=0.2, run_time=0.9)),
                 ("doubles", m.LaggedStart(*[m.FadeIn(t, scale=1.4) for t in x2], lag_ratio=0.3, run_time=0.8))])

        big = Tube3D(self, w=(1, 0, 0, 0), color=OCT[0], op=0.0, radius=PB["line_r"] * 2.2, y=YL - 0.03)
        mint = Tube3D(self, w=(1, 1, 1, 1), color=OCT[3], op=0.0, radius=PB["line_r"] * 1.6, y=YL - 0.04)
        hs = W.columns(range(4))
        c16 = 16
        beat(self, "B04.6",
             m.AnimationGroup(strips.ops([1, 0.3, 0.3, 0.3], run_time=0.5), to(big.op, 1.0, run_time=0.6),
                              to(lv["key"], 1.9, run_time=0.5), to(total.op, 1.0, run_time=0.5),
                              m.FadeOut(x2, run_time=0.4), m.FadeOut(staff, run_time=0.4),
                              camera_to(self, zoom=0.9, run_time=0.6, rate_func=m.ease_out_quart)),
             m.AnimationGroup(strips.ops([0.3, 0.3, 0.3, 1], run_time=0.5), to(big.op, 0.0, run_time=0.5),
                              camera_to(self, zoom=1.25, px=bx(c16 + 0.5), pz=bz(hs[c16]), sx=CX - 0.8, sy=0.9,  # QA: row in STAGE_CORE
                                        run_time=1.1, rate_func=m.ease_out_quart),
                              m.Succession(to(mint.op, 1.0, run_time=0.3), m.Wait(0.3), to(mint.op, 0.0, run_time=0.5))))

        # the tower: rods 1, 1/2, 1/4, 1/8 (x TU) stacked beside the row, a dashed ring at 2
        grow = [m.ValueTracker(0.0) for _ in range(4)]
        self.add(*grow)
        z0s = np.cumsum([0.0] + [TU / 2 ** k for k in range(4)])

        def tower():
            g = m.Group()
            for k in range(4):
                r = rod(TX, z0s[k], z0s[k] + grow[k].get_value() * (z0s[k + 1] - z0s[k]) - 0.01, OCT[k], half=0.11)
                if r is not None:
                    g.add(r)
            return g if len(g) else None
        holder(self, tower, lambda: tuple(r3v(t.get_value()) for t in grow))
        rop = m.ValueTracker(0.0)
        self.add(rop)
        ring_pts = [[TX + 0.24 * np.cos(a), 0.24 * np.sin(a), 2 * TU] for a in np.linspace(0, 2 * np.pi, 49)]

        def ring():
            o = rop.get_value()
            if o < 0.01:
                return None
            return m.Group(*[B_tube(ring_pts[i:i + 3], o) for i in range(0, 48, 4)])
        holder(self, ring, lambda: round(rop.get_value(), 2))
        two = T("2", 44, CREAM).move_to(screen_of([TX + 0.45, 0, 2 * TU], TOWER))
        fr = m.VGroup(*[T(s, 34, OCT[k]).move_to(screen_of([TX - 0.42, 0, (z0s[k] + z0s[k + 1]) / 2], TOWER))
                        for k, s in enumerate(["1", "½", "¼", "⅛"])])
        pin_only(self, two, fr)
        sp7 = speech_of(self, "B04.7")
        tnev = word_time(sp7, "never")
        stack = m.AnimationGroup(*[later(min(0.3 + 0.45 * k, tnev), to(grow[k], 1.0, run_time=0.45, rate_func=m.ease_out_cubic),
                                         sfx.tick(2000 + 200 * k, -24)) for k in range(4)],
                                 later(0.3, m.LaggedStart(*[m.FadeIn(f) for f in fr], lag_ratio=0.3, run_time=1.6)))
        beat(self, "B04.7",
             m.Succession(m.Succession(to(rop, 1.0, run_time=0.25), to(rop, 0.45, run_time=0.25),
                                       to(rop, 1.0, run_time=0.25), to(rop, 0.7, run_time=0.25))),
             at=[(0.0, camera_to(self, run_time=1.6, rate_func=m.ease_in_out_cubic, **TOWER)),
                 (0.0, strips.ops([0, 0, 0, 0], run_time=0.5)),
                 (0.5, stack),
                 (1.2, m.AnimationGroup(to(rop, 0.7, run_time=0.4), m.FadeIn(two, run_time=0.4)))])
        self.save_state(**rig_state(self), **light_state(lv))


def r3v(v):
    return round(float(v), 3)


def B_tube(pts, op):
    import blocks as B
    return B.tube(pts, CREAM, 0.012, opacity=op)
