"""S06 · Modern Minecraft (B06.1–B06.10), 3D PBR (shots.yaml): the field sinks and a real block
cliff with an overhang rises in the cut plane (one column, two tops). The camera pulls back 20x to
the slice at true size (Y -64…320): its density field, then real 4 x 4-block cells (Slice3D, 4 cells
deep: stone, meadow/rock/snow tops, water below Y 63); a tilt makes a ground (the yellow line
returns), the 3D noise bends it into cliffs and overhangs. Three noise maps are small lit 3D height
fields hovering above the slice (Y ~350, sky behind them), named and tinted, splined into dials;
the dials go to TOP while the camera cranes down onto the slice's rising peak (Y 256). Each map
is octaves of Perlin noise (the TOP tile peels into the four S04 strips)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import blocks as B
from common import (CLIFF_BASE, CLIFF_COL, CLIFF_LIP, CORE, CREAM, CW, CX, D_NOISE, DIAL_NAMES, FULL, MAP_HINTS,
                    MAP_NAMES, MUTED, NOISE, OCT, RED, SL_BACK, SL_COLS, SL_ROWS, SLX0, STONE, TOP_C, TOP_Y0, TOP_Y1,
                    U, Cliff3D, Dial, Lerp, Slice, Slice3D, T, Terrain, YAxis, bead, beat, bz, camera_to, cell_xz,
                    cliff_x, holder, later, light_levels, light_state, map_tile, map_tile3d, pin_only, r3, rig_state,
                    screen_of, setup_camera, slice_frame, speech_of, strip_line, strip_y, to, word_time, y_z)
from common import scenery
from kit import layout, sfx

DEG = m.DEGREES
CLIFF3D = dict(phi=84 * DEG, theta=-80 * DEG, zoom=1.5, focal_distance=30.0, px=0.0, py=0.0, pz=bz(9), sx=CX,
               sy=CORE[1] - 0.9)
FULL3D = dict(phi=88 * DEG, theta=-80 * DEG, zoom=FULL["zoom"], focal_distance=55.0, px=0.0, py=0.0,
              pz=FULL["pz"], sx=FULL["sx"], sy=FULL["sy"])
BAND3D = dict(phi=86 * DEG, theta=-62 * DEG, zoom=FULL["zoom"] * 1.75, focal_distance=55.0, px=0.0, py=0.0,
              pz=y_z(90), sx=CX - 0.9, sy=CORE[1] + 1.3)  # QA: slice above the caption band
# the three map tiles hover in front of the empty upper slice (Y ~350): sky and stars behind them
TXC, TY0, ZMID = -1.0, -4.6, y_z(350)
TILE_Z = [ZMID + 2.3, ZMID, ZMID - 2.3]
TILES = dict(phi=72 * DEG, theta=-72 * DEG, zoom=1.0,  # QA: was 1.1 (right column inside the safe width)
             focal_distance=30.0, px=TXC, py=TY0 + 0.72, pz=ZMID + 0.2,
             sx=-1.75, sy=0.65)
# tiles 16 x 8 blocks, up to 4 high: their screen boxes at the TILES camera (names/splines placed from these)
_TB = [np.array([screen_of(np.array([TXC - 1.44, TY0, z]) + np.array(d) * U, TILES)[:2]
                 for d in ((0, 0, 0), (16, 0, 0), (0, 8, 4), (16, 8, 4), (16, 0, 4), (0, 0, 4))]) for z in TILE_Z]
TROW = [float(b[:, 1].mean()) for b in _TB]  # screen rows of the tiles
TILE_L = float(min(b[:, 0].min() for b in _TB))
TILE_R = float(max(b[:, 0].max() for b in _TB))
TILE_TOP = [float(b[:, 1].max()) for b in _TB]
PEAK = dict(phi=82 * DEG, theta=-66 * DEG, zoom=0.11, focal_distance=55.0, px=0.0, py=0.0, pz=y_z(160), sx=CX,
            sy=CORE[1] + 0.8)
NAME_X, SPL_X, DIAL_XS = TILE_R + 0.25, TILE_R + 0.65, TILE_R + 1.75  # QA: dials inside the safe width
HINTS = ["coast → inland", "rugged → flat", "rivers → ridges"]


def magnifier_cell():
    """A positive cell near the ground right of centre (its density shown in B06.2)."""
    cand = [(abs(c - 50) + abs(r - 44), r, c) for r in range(SL_ROWS) for c in range(SL_COLS) if 0.35 < D_NOISE[r, c] < 0.5]
    _, r, c = min(cand)
    return r, c


def spline2d(k, center, w=1.35, h=0.56):
    from common import SPLINE_SHAPES
    center = np.asarray(center, float)
    box = m.Rectangle(width=w, height=h, stroke_color=MUTED, stroke_width=2).move_to(center)
    xs = np.linspace(0, 1, 40)
    pts = [center + np.array([(x - 0.5) * w * 0.9, (y - 0.5) * h * 0.85, 0]) for x, y in zip(xs, SPLINE_SHAPES[k](xs))]
    return m.VGroup(box, m.VMobject(stroke_color=MAP_NAMES[k][1], stroke_width=4).set_points_smoothly(pts))


def tube_line(pts, color, r, op):
    return B.tube(pts, color, r, opacity=op) if op > 0.005 else None


class S06Modern(ks.Short3D):
    def construct(self) -> None:
        st = self.load_state("S05Heightmap")
        setup_camera(self, st)
        lv = light_levels(self, st)
        ter = Terrain(self, ring=1.0)
        label = T("height map", "label", CREAM)
        layout.place(label, "TOP")
        self.add_fixed_in_frame_mobjects(label)

        # ── B06.1: a height-map cliff (one top per column); a pulsing red ring marks the gap under
        # where the lip would be, and a red ghost of the overhang blocks appears and is crossed out ──
        cliff = Cliff3D(self)  # the real lip stays off: a height map can't place it
        mk = m.ValueTracker(0.0)   # ring draw / opacity
        pr = m.ValueTracker(0.0)   # ring pulse 0…1
        xo = m.ValueTracker(0.0)   # ghost opacity
        xx = m.ValueTracker(0.0)   # cross-out draw
        self.add(mk, pr, xo, xx)

        def ex(i):
            return cliff_x(i) - U / 2
        YG = -0.05
        lip = [(ex(11), 18), (ex(13), 18), (ex(13), 17), (ex(14), 17), (ex(14), 15), (ex(13), 15), (ex(13), 14),
               (ex(11), 14), (ex(11), 18)]
        grid = [[(ex(12), 14), (ex(12), 18)], [(ex(13), 15), (ex(13), 17)],
                [(ex(11), 15), (ex(13), 15)], [(ex(11), 16), (ex(14), 16)], [(ex(11), 17), (ex(13), 17)]]
        rc = np.array([(ex(11) + ex(14)) / 2 + 0.15 * U, YG, 9.7 * U])

        def marks():
            a, g, x, p = mk.get_value(), xo.get_value(), xx.get_value(), pr.get_value()
            out = m.Group()
            if False and a > 0.01:  # user 2026-11-21: no ring; the crossed-out ghost alone reads better
                s = 1.0 + 0.08 * np.sin(np.pi * p)
                th = np.linspace(0, 2 * np.pi * min(a * 1.02, 1.0), 64)
                pts = [rc + [1.7 * U * s * np.cos(t), 0, 4.6 * U * s * np.sin(t)] for t in th]
                out.add(B.tube(pts, RED, 0.03, opacity=min(1.0, a)))
                out.add(B.tube(pts, RED, 0.075, opacity=0.22 * min(1.0, a) * (1 - 0.5 * p)))  # soft glow
            if g > 0.01:
                out.add(B.tube([[xp, YG, k * U] for xp, k in lip], RED, 0.022, opacity=0.9 * g))
                for seg in grid:
                    out.add(B.tube([[xp, YG, k * U] for xp, k in seg], RED, 0.009, opacity=0.45 * g))
            if x > 0.01:
                c = np.array([(ex(11) + ex(14)) / 2, YG - 0.02, 16 * U])
                d = 1.9 * U
                for sgn, f in ((1, min(x * 2, 1.0)), (-1, max(x * 2 - 1, 0.0))):
                    if f > 0.01:
                        p0 = c + [-d, 0, sgn * d]
                        out.add(B.tube([p0, p0 + f * np.array([2 * d, 0, -2 * sgn * d])], RED, 0.03))
            return out if len(out) else None
        holder(self, marks, lambda: tuple(round(t.get_value(), 2) for t in (mk, pr, xo, xx)))
        sp1 = speech_of(self, "B06.1")
        t_ov = word_time(sp1, "overhang")
        pulse = m.Succession(*[to(pr, v, run_time=0.3, rate_func=m.smooth) for v in (1, 0, 1, 0)])
        beat(self, "B06.1",
             m.AnimationGroup(to(mk, 1.0, run_time=0.5, rate_func=m.ease_out_cubic), later(0.5, pulse)),
             at=[(0.0, camera_to(self, run_time=1.8, rate_func=m.ease_in_out_cubic, **CLIFF3D)),
                 (0.0, ter.scale(0.0, parts=("front", "cut", "rest", "ring"), run_time=1.1, rate_func=m.ease_in_cubic)),
                 (0.0, m.FadeOut(label, run_time=0.5)),
                 (1.15, to(cliff.rise, 1.0, run_time=0.8, rate_func=m.linear)),
                 ("overhang", m.Succession(to(xo, 1.0, run_time=0.35), m.Wait(0.25),
                                           m.AnimationGroup(to(xx, 1.0, run_time=0.35, rate_func=m.linear), sfx.thud(-26)),
                                           to(xo, 0.45, run_time=0.4)))])
        # ── B06.2: the slice at true size; its density ──
        sl = Slice(self, fill=0.0)
        sl.img.shift(SL_BACK * m.UP)
        frame_ = slice_frame().shift(SL_BACK * m.UP)
        yax = YAxis(self)
        r, c = magnifier_cell()
        cx, cz = cell_xz(c + 0.5, r + 0.5)
        p0 = screen_of([cx, SL_BACK, cz], FULL3D)
        small = m.Square(CW * FULL["zoom"] * 1.6, stroke_color=CREAM, stroke_width=2, fill_opacity=0).move_to(p0)
        val = D_NOISE[r, c]
        fill = m.interpolate_color(m.ManimColor("#1A2236"), m.ManimColor(STONE), float(np.clip(val / 0.9, 0, 1)))
        num = T(f"{val:.2f}", 46, CREAM)
        big = m.RoundedRectangle(corner_radius=0.08, width=num.width + 0.5, height=num.height + 0.45,
                                 stroke_color=CREAM, stroke_width=3, fill_color=fill, fill_opacity=1.0)
        big.move_to([p0[0], (TOP_Y0 + TOP_Y1) / 2 - 0.1, 0])
        num.move_to(big)
        link = m.Line(p0, big.get_bottom(), color=CREAM, stroke_width=2)
        pin_only(self, small, big, num, link)
        beat(self, "B06.2",
             to(sl.t["fill"], 1.0, run_time=1.0, rate_func=m.linear),
             m.AnimationGroup(m.FadeIn(small, run_time=0.2), m.Create(link, run_time=0.3),
                              later(0.15, m.FadeIn(big, target_position=p0, scale=0.1, run_time=0.45)),
                              later(0.5, m.Write(num, run_time=0.4)), sfx.pop(-26)),
             at=[(0.0, camera_to(self, run_time=1.9, log_zoom=True, rate_func=m.ease_in_out_cubic, **FULL3D)),
                 (0.0, to(mk, 0.0, run_time=0.3)), (0.0, to(xo, 0.0, run_time=0.3)), (0.0, to(xx, 0.0, run_time=0.3)),
                 (1.3, to(cliff.on, 0.0, run_time=0.02)),  # sub-pixel by now: it joins the slice
                 (0.5, m.Create(frame_, run_time=0.8)),
                 (1.0, to(yax.op, 1.0, run_time=0.6)),
                 (0.0, Lerp([(lv["exposure"], 1.1)], run_time=1.5)),
                 # the opaque ground disc (z -0.32) would hide the slice below Y 63: off for S06 (dome below = same dark)
                 (0.9, m.UpdateFromAlphaFunc(m.Mobject(), lambda *_: self.remove(scenery()[1]), run_time=0.02))])

        # ── B06.3: stone, air, water (real blocks) ──
        s3 = Slice3D(self)
        beat(self, "B06.3",
             m.AnimationGroup(to(s3.t["rise"], 1.0, run_time=0.45, rate_func=m.linear), sfx.thud(-26)),
             m.FadeOut(sl.img, run_time=0.4),
             at=[(0.0, m.FadeOut(m.VGroup(small, big, num, link), run_time=0.4)),
                 (0.0, camera_to(self, theta=-70 * DEG, run_time=3.6, rate_func=m.smooth)),
                 ("water", to(s3.t["water"], 1.0, run_time=0.05))])

        # ── B06.4: a tilt makes a ground; the yellow line returns ──
        beat(self, "B06.4",
             m.AnimationGroup(to(s3.t["lo"], 1.0), to(s3.t["noise"], 0.5)),
             m.AnimationGroup(to(s3.t["hi"], 1.0), to(s3.t["noise"], 0.0)),
             at=[("ground", m.AnimationGroup(to(s3.t["gdraw"], 0.0, run_time=0.01), to(s3.t["gop"], 1.0, run_time=0.2),
                                             later(0.02, to(s3.t["gdraw"], 1.0, run_time=0.8, rate_func=m.linear))))])

        # ── B06.5: the 3D noise bends it: cliffs and overhangs (push-in, orbit) ──
        beat(self, "B06.5",
             m.AnimationGroup(to(s3.t["noise"], 1.0, run_time=1.5), sfx.swell(1.8, -24)),
             m.Succession(to(s3.t["marks"], 1.0, run_time=0.2), m.Wait(0.5), to(s3.t["marks"], 0.6, run_time=0.4)),
             at=[(0.0, camera_to(self, run_time=word_time(speech_of(self, "B06.5"), "overhangs"),
                                 rate_func=m.ease_out_quart, log_zoom=True, **BAND3D))])

        # ── B06.6: three giant noise maps (lit 3D tiles above the slice) ──
        dx = [m.ValueTracker(-7.0) for _ in range(3)]
        wipe = [m.ValueTracker(0.0) for _ in range(3)]
        self.add(*dx, *wipe)
        for k in range(3):
            holder(self, lambda k=k: map_tile3d(k, (TXC - 1.44 + dx[k].get_value(), TY0, TILE_Z[k]),
                                                _qw(wipe[k].get_value()), MAP_NAMES[k][1])
                   if dx[k].get_value() > -6.9 else None,
                   lambda k=k: (r3(dx[k].get_value()), _qw(wipe[k].get_value())))
        beat(self, "B06.6",
             m.LaggedStart(*[to(dx[k], 0.0, run_time=0.6, rate_func=m.ease_out_cubic) for k in range(3)],
                           lag_ratio=0.25, run_time=1.0),
             at=[(0.0, camera_to(self, run_time=2.6, log_zoom=True, rate_func=m.ease_in_out_cubic, **TILES)),
                 (0.0, to(s3.t["marks"], 0.0, run_time=0.5)), (0.0, to(yax.op, 0.0, run_time=0.5)),
                 (0.0, Lerp([(lv["exposure"], 1.0)], run_time=1.5))])

        # ── B06.7: each map named (tile tints left -> right) ──
        names = [T(n, 38, hue).next_to([TILE_L + 0.05, TILE_TOP[k] + 0.08, 0], m.UR, buff=0) for k, (n, hue) in enumerate(MAP_NAMES)]
        hints = [T(h, 25, MUTED).next_to([NAME_X, TROW[k], 0], m.RIGHT, buff=0) for k, h in enumerate(HINTS)]  # QA: 32 -> 25, off the rail
        pin_only(self, *names, *hints)

        def name(k):
            return m.AnimationGroup(to(wipe[k], 1.0, run_time=0.5, rate_func=m.linear), m.Write(names[k], run_time=0.6),
                                    later(0.3, m.FadeIn(hints[k], run_time=0.4)))

        sp7 = speech_of(self, "B06.7")
        beat(self, "B06.7", name(0), name(1), name(2),
             at=[(0.0, camera_to(self, theta=-66 * DEG, run_time=sp7.duration, rate_func=m.smooth))])

        # ── B06.8: splines turn them into height, steepness, jaggedness (pinned dials) ──
        heads = names  # the names stay above their tiles
        splines = [spline2d(k, [SPL_X, TROW[k] - 0.05, 0]) for k in range(3)]
        arrows = [m.Arrow([SPL_X + 0.66, TROW[k] - 0.05, 0], [DIAL_XS - 0.40, TROW[k] - 0.05, 0], buff=0, color=MUTED,
                          stroke_width=4, max_tip_length_to_length_ratio=0.3) for k in range(3)]
        dials = [Dial(self, DIAL_NAMES[k], [DIAL_XS, TROW[k] - 0.15], label_dx=-0.05) for k in range(3)]
        dots = [m.Dot(splines[k][1].get_start(), radius=0.07, color=MAP_NAMES[k][1]) for k in range(3)]
        pin_only(self, *heads, *splines, *arrows, *dots)

        def flow(k):
            path = m.Line(splines[k][1].get_end(), arrows[k].get_end())
            return m.AnimationGroup(
                m.Succession(m.FadeIn(dots[k], run_time=0.05), m.MoveAlongPath(dots[k], splines[k][1], run_time=0.4),
                             m.MoveAlongPath(dots[k], path, run_time=0.3), m.FadeOut(dots[k], run_time=0.1)),
                m.GrowArrow(arrows[k], run_time=0.5),
                later(0.55, to(dials[k].op, 1.0, run_time=0.25), to(dials[k].frac, 0.5, run_time=0.4)),
                later(0.6, sfx.tick(1500 + 300 * k, -26)))

        beat(self, "B06.8", flow(0), flow(1), flow(2),
             at=[(0.0, m.AnimationGroup(*[m.FadeOut(h, run_time=0.4) for h in hints])),
                 ("splines", m.LaggedStart(*[m.Create(s) for s in splines], lag_ratio=0.25, run_time=0.9))])

        # ── B06.9: far inland, low erosion, high ridges: jagged mountains up to Y 256 ──
        ty = (TOP_Y0 + TOP_Y1) / 2 + 0.15
        tops_xy = [[-2.7 + 2.2 * k, ty] for k in range(3)]
        tick256 = yax.add_tick(256)
        fold = m.AnimationGroup(*[m.FadeOut(m.Group(heads[k], splines[k], arrows[k]), shift=0.4 * m.LEFT, run_time=0.5)
                                  for k in range(3)],
                                *[to(dx[k], -6.95, run_time=0.7, rate_func=m.ease_in_cubic) for k in range(3)],
                                *[later(0.3, dials[k].move(tops_xy[k], run_time=0.8)) for k in range(3)],
                                later(1.2, to(yax.op, 1.0, run_time=0.6)))

        def turn(k):
            return m.AnimationGroup(to(dials[k].frac, 0.92, run_time=0.45, rate_func=m.smooth), sfx.tick(2600, -24))

        sp9 = speech_of(self, "B06.9")
        t_jag = word_time(sp9, "jagged")
        beat(self, "B06.9",
             m.AnimationGroup(to(s3.t["peak"], 1.0, run_time=1.6), to(lv["key"], 2.4, run_time=1.6),
                              sfx.swell(2.0, -22)),
             m.AnimationGroup(to(tick256, 1.0, run_time=0.4), sfx.pop(-24)),
             at=[(0.0, fold),
                 (0.0, camera_to(self, run_time=t_jag + 1.0, log_zoom=True, rate_func=m.ease_in_out_cubic, **PEAK)),
                 (("far inland", 0.55), turn(0)), ("erosion is low", turn(1)), ("ridges run high", turn(2))])

        # ── B06.10: every map is octaves of Perlin noise ──
        tile = map_tile(0, MAP_NAMES[0][1], height=1.35)
        tile.move_to(TOP_C)
        layers = m.VGroup(*[m.VGroup(strip_line(k, strip_y(k)), T(f"{k + 1}", 36, OCT[k]).next_to(
            [strip_line(k, strip_y(k)).get_left()[0], strip_y(k), 0], m.LEFT, buff=0.14)) for k in range(4)])
        pin_only(self, tile, layers)
        peel = m.Succession(
            m.AnimationGroup(m.FadeOut(tile, scale=1.2, run_time=0.4),
                             m.LaggedStart(*[m.FadeIn(L, target_position=TOP_C, scale=0.25) for L in layers],
                                           lag_ratio=0.15, run_time=0.8)),
            m.Wait(0.5),
            m.AnimationGroup(m.LaggedStart(*[m.FadeOut(L, target_position=TOP_C, scale=0.25) for L in layers],
                                           lag_ratio=0.1, run_time=0.6),
                             later(0.25, m.FadeIn(tile, scale=0.8, run_time=0.45))))
        sp10 = speech_of(self, "B06.10")
        beat(self, "B06.10", peel,
             at=[(0.0, m.AnimationGroup(*[to(d.op, 0.0, run_time=0.5) for d in dials],
                                        later(0.2, m.FadeIn(tile, run_time=0.5)))),
                 (0.0, camera_to(self, zoom=0.105, run_time=sp10.duration + self.hold, rate_func=m.smooth)),
                 (0.0, to(lv["key"], 2.1, run_time=1.5))])
        self.save_state(**rig_state(self), **light_state(lv), slice_peak=1.0)


def _qw(v):
    return round(round(float(v) * 8) / 8, 3)
