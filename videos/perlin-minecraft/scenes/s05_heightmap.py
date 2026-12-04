"""S05 · A height map (B05.1–B05.2), 3D PBR (shots.yaml): from S04's last frame (the octave row,
the yellow sum, the rod tower) the tower sinks and the camera cranes up into the hook view; a grey
height-map tile floats down onto the ground, the field spreads out of the cut row as a 1-block grey
floor, and every column rises to its shade in a wave out from the row. B05.2 is the reveal: the
camera swings round and down toward the moon (wide lens, low over the hills), the field extends
past the window (EXT ring) and the moon enters the top right of the stage."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import world as W
from common import (CORE, CREAM, CX, HOOK, N, NOISE, OCT, OFF, PB, U, YL, Lerp, Row3D, T, Terrain, Tube3D, beat,
                    camera_to, grey_tile, holder, later, light_levels, light_state, pin_only, plinth, r3, rig_state,
                    rod, screen_of, setup_camera, speech_of, to, word_time)
from kit import layout, sfx

DEG = m.DEGREES
TX, TU = OFF + 0.55, 2.0  # S04's tower (x, unit)
TOWER = dict(phi=80 * DEG, theta=-72 * DEG, zoom=1.08, focal_distance=60.0, px=0.35, py=0.0, pz=TU * 1.0,
             sx=CX - 0.9, sy=-0.1)  # = S04 TOWER (QA move)
# B05.1 lands in the hook framing (theta carried on toward the B05.2 swing)
CRANE = dict(HOOK, phi=60 * DEG, theta=-84 * DEG)
# B05.2: low and wide toward the moon (az 35, el 24): k = zoom * fd ~ 5 puts it at screen ~(1.4, 3.1)
REVEAL = dict(phi=82 * DEG, theta=-130 * DEG, zoom=0.42, focal_distance=12.0, px=0.0, py=0.0, pz=1.2,
              sx=CX - 0.65, sy=CORE[1] - 0.5)  # QA: right corner off the rail


class S05Heightmap(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S04Octaves")
        setup_camera(self, st)
        lv = light_levels(self, st)

        # ── S04's last frame: plinth, the 4-octave row, the yellow sum, the tower + ring, labels ──
        slab = plinth()
        self.add(slab)
        row = Row3D(self, W.columns(range(4)))
        total = Tube3D(self, w=(1, 1, 1, 1), color=NOISE, op=1.0, radius=PB["line_r"] * 1.3, y=YL - 0.005)
        sink = m.ValueTracker(0.0)
        rop = m.ValueTracker(0.7)
        self.add(sink, rop)
        z0s = np.cumsum([0.0] + [TU / 2 ** k for k in range(4)])

        def tower():
            dz = -sink.get_value()
            g = m.Group(*[rod(TX, z0s[k] + dz, z0s[k + 1] + dz - 0.01, OCT[k], half=0.11) for k in range(4)])
            o = rop.get_value()
            if o > 0.01:
                import blocks as B
                pts = [[TX + 0.24 * np.cos(a), 0.24 * np.sin(a), 2 * TU + dz] for a in np.linspace(0, 2 * np.pi, 49)]
                g.add(*[B.tube(pts[i:i + 3], CREAM, 0.012, opacity=o) for i in range(0, 48, 4)])
            return g
        holder(self, tower, lambda: (r3(sink.get_value()), round(rop.get_value(), 2)))
        two = T("2", 44, CREAM).move_to(screen_of([TX + 0.45, 0, 2 * TU], TOWER))
        fr = m.VGroup(*[T(s, 34, OCT[k]).move_to(screen_of([TX - 0.42, 0, (z0s[k] + z0s[k + 1]) / 2], TOWER))
                        for k, s in enumerate(["1", "½", "¼", "⅛"])])
        self.add_fixed_in_frame_mobjects(two, fr)

        # the field: cut row takes over from Row3D mid-move; the rest grows as a grey floor
        ter = Terrain(self, cut=0.0, front=0.0, rest=0.0, ring=0.0, spread=0.0, grey=1.0, floor=1)
        ter.wave = 0.7
        ter.dry = True
        tz, top = m.ValueTracker(3.2), m.ValueTracker(0.0)
        self.add(tz, top)
        holder(self, lambda: grey_tile(tz.get_value(), top.get_value()) if top.get_value() > 0.01 else None,
               lambda: (r3(tz.get_value()), round(top.get_value(), 2)))

        def swap(*_):
            if ter.s["cut"].get_value() < 0.5:
                ter.s["cut"].set_value(1.0)
                for t in row.h:
                    t.set_value(0.0)

        def floor_on(*_):
            ter.spread.set_value(1.0)
            for p in ("front", "rest"):
                if ter.s[p].get_value() < 1e-3:
                    ter.s[p].set_value(0.002)  # 1-block grey floor (Terrain.floor)

        sp = speech_of(self, "B05.1")
        t_grid = word_time(sp, "on")
        beat(self, "B05.1",
             # [on a 2D grid]: the grey map floats down onto the ground; the floor appears under it
             m.Succession(m.AnimationGroup(to(top, 1.0, run_time=0.2),
                                           to(tz, U + 0.004, run_time=0.75, rate_func=m.ease_out_cubic)),
                          m.UpdateFromAlphaFunc(m.Mobject(), floor_on, run_time=0.02),
                          later(0.1, to(top, 0.0, run_time=0.35))),
             # [a height]: every column rises to its shade, a wave out from the cut row
             m.AnimationGroup(ter.scale(1.0, parts=("front", "rest"), run_time=1.1, rate_func=m.ease_out_cubic),
                              later(0.35, to(ter.grey, 0.0, run_time=0.8)), sfx.thud(-24)),
             at=[(0.0, camera_to(self, run_time=t_grid + 0.9, rate_func=m.ease_in_out_cubic, **CRANE)),
                 (0.0, m.FadeOut(m.VGroup(two, fr), run_time=0.35)),
                 (0.0, to(rop, 0.0, run_time=0.4)),
                 (0.0, to(sink, 4.6, run_time=1.1, rate_func=m.ease_in_cubic)),
                 (0.0, to(total.op, 0.0, run_time=0.7)),
                 (0.0, slab.animate(run_time=0.9).shift(0.4 * m.IN)),
                 (0.0, Lerp([(lv["key"], 2.1), (lv["rim"], 0.75), (lv["env"], 0.45)], run_time=1.5)),
                 (0.0, sfx.whoosh(1.0, -30)),
                 (0.45, m.UpdateFromAlphaFunc(m.Mobject(), swap, run_time=0.02))])

        label = T("height map", "label", CREAM)
        layout.place(label, "TOP")
        pin_only(self, label)
        sp2 = speech_of(self, "B05.2")
        beat(self, "B05.2",
             m.Write(label, run_time=0.8),
             at=[(0.0, camera_to(self, run_time=sp2.duration + self.hold - 0.2, rate_func=m.smooth, **REVEAL)),
                 ("Notch's", m.AnimationGroup(ter.scale(1.0, parts=("ring",), run_time=1.6, rate_func=m.ease_out_cubic),
                                              sfx.swell(1.6, -28)))])
        self.save_state(**rig_state(self), **light_state(lv))
