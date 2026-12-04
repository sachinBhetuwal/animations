"""S02 · A ball won't lie flat (B02.1–B02.2), shot plan v2: the Mercator sheet curls into the
globe, which spins up and refuses a press (a wobble); an orange rolls in, its peel cap lifts
off and lands on the desk, a glass plate presses it and it tears; pressed again, the petals
are dragged shut and the grid on the skin heats rose where it stretched; three candidates
(size? shape? distance?) answer 'what?'."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W

RP = C.PEEL_RP
CX, CY = C.PEEL_C
CREAM = np.array(W._rgb("#F3E6CF"))
ROSE = np.array(W._rgb(C.Q("stretch")))


class S02Flat(ks.Short3D):
    def construct(self):
        st = self.load_state("S01Hook")
        S = C.Stage(self, st)
        d = S.d
        mo = C.Morph(S, "mercator")
        earth = C.earth(mo)
        hl_a = C.highlight(mo, "africa", C.Q("africa"), opacity=st["hl_a"])
        hl_g = C.highlight(mo, "greenland", C.Q("greenland"), opacity=st["hl_g"])
        self.add(earth.group, hl_a.group, hl_g.group)

        # the whole orange (rolls in), then its peel cap: t (0 dome → 1 flat), stretch, height
        T = m.ValueTracker
        ox, orot, oop = T(-4.2), T(0.0), T(0.0)
        pt, sx, dz, cap_op = T(0.0), T(0.0), T(RP), T(0.0)
        plate_h, plate_op = T(0.9), T(0.0)
        grid_op, grad = T(0.0), T(1.0)
        self.add(ox, orot, oop, pt, sx, dz, cap_op, plate_h, plate_op, grid_op, grad)

        U, FO, COL = C.orange_mesh()
        orange = m.MeshMobject(U * RP + [CX, CY, W.DESK_Z + RP], FO, vertex_colors=COL, shade_in_3d=True)
        orange.set_material(C.mat("peel"))
        C.hide(orange)
        self.add(orange)
        obox = {}

        def orange_upd(mob):
            key = (round(ox.get_value(), 5), round(orot.get_value(), 5), round(oop.get_value(), 4))
            if key == obox.get("k"):
                return
            obox["k"] = key
            a = key[1]
            Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
            mob.points = (U @ Ry.T) * RP + [CX + key[0], CY, W.DESK_Z + RP]
            mob.set_opacity(key[2])

        orange.add_updater(lambda mob, dt: orange_upd(mob))

        V0, F0, S0 = C.peel_mesh(0.0)
        peel = C.hide(m.MeshMobject(V0, F0, vertex_colors=C.peel_colors(S0), shade_in_3d=True))
        peel.set_material(C.mat("peel"))
        self.add(peel)
        pbox = {}

        def peel_upd(mob):
            key = (round(pt.get_value(), 5), round(sx.get_value(), 5), round(dz.get_value(), 5))
            if key != pbox.get("k"):
                pbox["k"] = key
                mob.points = C.peel_mesh(*key)[0]
            o = cap_op.get_value()
            if o != pbox.get("o"):
                pbox["o"] = o
                mob.set_opacity(o)

        peel.add_updater(lambda mob, dt: peel_upd(mob))

        # the glass press plate rides on the peel's top (+ plate_h while it hovers)
        plate = C.glass_plate()
        plate_base = [p.points.copy() for p in plate]
        self.add(plate)
        qbox = {}

        def plate_z():
            return W.DESK_Z + 0.03 + RP * (1 - pt.get_value()) + max(dz.get_value(), 0.0) + plate_h.get_value()

        def plate_upd(mob):
            key = (round(plate_z(), 5), round(plate_op.get_value(), 4))
            if key == qbox.get("k"):
                return
            qbox["k"] = key
            for p, b0 in zip(plate, plate_base):
                p.points = b0 + [CX, CY, key[0]]
            C.set_op(plate, key[1])

        plate.add_updater(lambda mob, dt: plate_upd(mob))

        self.add(m.always_redraw(lambda: C.peel_grid(pt.get_value(), sx.get_value(), dz.get_value(), grid_op.get_value(),
                                                     grad.get_value())))

        # ── B02.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B02.1")
        d.val(hl_a.op, 0.0, b.t0, 0.4)
        d.val(hl_g.op, 0.0, b.t0 + 0.3, 0.6)
        tb = b.we("ball")
        mo.go(d, "sphere", b.t0 + 0.1, tb + 0.45 - b.t0, C.linear)
        d.val(mo.spin, -360.0, tb - 0.1, 1.3, C.out_cubic)  # the globe spins up as it closes
        S.cam(b.t0, 1.35, C.sine, phi=58.0, zoom=1.6, pin=(0.0, -1.5, -0.9), screen=C.CORE[:2] + [0.0, -0.2])
        tw = b.w("won't")
        d.fn(tw, 0.45, lambda a: mo.bulge.set_value(0.05 * C.bump(a) * (1 - 0.5 * a)), C.linear)  # refuses a press
        d.fn(tw + 0.45, 0.3, lambda a: mo.bulge.set_value(-0.02 * C.bump(a)), C.linear)
        # the orange rolls in under the globe
        tp = b.w("press")
        d.val(oop, 1.0, tw, 0.2)
        d.val(ox, 0.0, tw, tp - tw, C.out_cubic)
        d.val(orot, 4.2 / RP, tw, tp - tw, C.out_cubic)
        S.lamp(tw, 0.9, to=(CX, CY, W.DESK_Z))
        S.cam(tw, tp - tw + 1.2, C.sine, zoom=1.9, pin=(CX, CY + 0.6, W.DESK_Z + 0.9))
        # its cap lifts off, the body leaves, the cap lands upside-up on the desk
        d.val(cap_op, 1.0, tp, 0.05)
        d.val(dz, RP + 0.35, tp, 0.25, C.out_cubic)
        d.val(oop, 0.0, tp + 0.05, 0.25)
        tor = b.w("orange")
        d.val(dz, 0.0, tor + 0.08, 0.28, C.out_back)
        # the glass plate drops on 'flat' and presses
        tf = b.w("flat", 1)
        d.val(plate_op, 1.0, tf - 0.45, 0.2)
        d.val(plate_h, 0.0, tf - 0.25, 0.25, lambda a: a * a)
        d.val(pt, 0.6, tf, 0.45, C.sine)
        tt = b.w("tears")
        d.val(pt, 0.85, tt, 0.2, C.out_expo)
        d.fn(tt, 0.35, lambda a: plate_h.set_value(0.12 * C.bump(a)), C.linear)  # the plate jumps on the snap
        self.beat("B02.1")

        # ── B02.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B02.2")
        S.cam(b.t0, 0.9, C.sine, phi=16.0, zoom=2.45, pin=(CX, CY + 0.15, W.DESK_Z), screen=C.CORE[:2] + [0.0, -0.1])
        d.val(earth.op, 0.35, b.t0, 0.6)
        S.lamp(b.t0, 0.9, to=(CX, CY, W.DESK_Z))
        ts = b.w("stretches")
        d.val(grid_op, 1.0, ts - 0.35, 0.3)
        d.fn(ts, 0.9, lambda a: plate_h.set_value(-0.0 * a), C.linear)
        d.val(sx, 1.0, ts, 0.9, C.sine)
        d.val(pt, 1.0, ts, 0.9, C.sine)
        d.val(plate_op, 0.35, ts + 0.9, 0.4)  # the glass steps back so the grid reads

        # three candidates: what stretches? (lettered, each with a tiny moving mark)
        cands = C.candidates(self)
        tq = b.w("question")
        for j, (grp, mk, base) in enumerate(cands):
            C.pop(d, grp, tq + 0.16 * j, 0.25, 1.3)

        def anim(k, mk, base, amt):
            def f(a):
                c = mk.get_center()
                nb = base.copy().move_to(c)
                e = C.bump(a)
                if k == 0:
                    nb.scale(1 + amt * e)
                elif k == 1:
                    nb.stretch(1 + 1.4 * amt * e, 0).stretch(1 - 0.4 * amt * e, 1)
                else:
                    nb.stretch(1 + 1.2 * amt * e, 0)
                mk.become(nb)
            return f

        for j, (grp, mk, base) in enumerate(cands):
            d.fn(tq + 0.16 * j + 0.3, 0.7, anim(j, mk, base, 0.4), C.linear)
        tw = b.w("what")
        for j, (grp, mk, base) in enumerate(cands):
            d.fn(tw, 0.55, anim(j, mk, base, 0.6), C.linear)
        d.fn(tw, 0.5, lambda a: grad.set_value(1 + 1.2 * C.bump(a)), C.linear)  # the grid pulses once
        self.beat("B02.2")

        self.save_state(**S.state(earth_op=0.35, peel_t=1.0, peel_s=1.0, plate_op=0.35))
