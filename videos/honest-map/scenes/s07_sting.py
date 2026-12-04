"""S07 · Back to the news (B07.1–B07.3), shot plan v2: Lambert's sheet rolls back into the
tube, which becomes Archimedes' brass can around a plain ball; a glass plane slices down and
ball and can light band for band (equal-height bands, equal areas); the striped can unrolls into
Lambert's map (the stripes become straight equal bands) and bends into Equal Earth (they bend
too); the sheet flips through Mercator, Lambert and Equal Earth (each one's lie); the headline
strip returns; the last 0.5 s morph 60 % back toward Mercator for the loop into S01."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W
from kit import three

LAM, MERC, EE = "lambert", "mercator", "equal_earth"
R = W.R
NB = 8
ZB = np.linspace(-R, R, NB + 1)  # equal-height slices
LB = np.degrees(np.arcsin(np.clip(ZB / R, -1, 1)))
BCOL = [C.Q("area") if k % 2 == 0 else "#F3E6CF" for k in range(NB)]
HEMI = C.desk_pt(MERC, -24.0, -14.0)  # S01's frame 0
START = dict(phi=16.0, zoom=2.4, pin=HEMI + [-0.2, 0.25, 0.0], screen=C.CORE[:2] + [0.0, -0.35])


def solid(color, alpha):
    t = np.zeros((4, 4, 4), np.uint8)
    t[..., :3] = (W._rgb(color) * 255).astype(np.uint8)
    t[..., 3] = int(255 * alpha)
    t.flags.writeable = False
    return t


class S07Sting(ks.Short3D):
    def construct(self):
        st = self.load_state("S06Price")
        S = C.Stage(self, st)
        d = S.d
        T = m.ValueTracker
        gm = C.Morph(S, "sphere")
        earth = C.earth(gm, opacity=0.0)
        pm = C.Morph(S, LAM)
        sheet = C.Earth(pm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"))
        land = C.paper(pm)
        stripes = [C.Earth(pm, solid(BCOL[k], 0.55), step=1.0, lat_range=(LB[k], LB[k + 1]), lit=False, lift=0.008,
                           opacity=0.0) for k in range(NB)]
        hl_a = C.highlight(pm, "africa", C.Q("africa"))
        hl_g = C.highlight(pm, "greenland", C.Q("greenland"))
        mm = C.Morph(S, MERC, off=(0.0, st["merc_y"]))
        merc = C.Earth(mm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"))
        self.add(earth.group, sheet.group, land.group, *[s.group for s in stripes], hl_a.group, hl_g.group, merc.group)
        # S06's frames and verdicts
        fr_op, fr_s, fr_w = T(1.0), T(0.0), T(1.0)
        self.add(fr_op, fr_s, fr_w)
        frame = m.always_redraw(lambda: C.frame_tube(LAM, EE, fr_s.get_value(), C.Q("area"), 0.03 * fr_w.get_value(),
                                                     opacity=fr_op.get_value()))
        f_mer = W.glow_tube(W.on_desk(W.mercator(*C.map_frame(MERC, "").T), (0, st["merc_y"]), W.MAP_LIFT + 0.012),
                            C.Q("stretch"), 0.03, closed=True)
        C.set_op(f_mer, 1.0)
        self.add(frame, f_mer)
        card = C.scorecard()
        ce2 = (12, -90, 0.75, 22, (0.0, 3.8, W.DESK_Z), np.r_[st["screen"], 0])
        C.place_scorecard(*card, ce2, st["merc_y"])
        C.pinned(self, *card)

        # Archimedes: a plain ivory ball and a brass can; their bands
        ball = m.Sphere(radius=R * 0.999, resolution=(72, 36), checkerboard_colors=False)
        ball.set_fill("#E9E2D0", opacity=1).set_stroke(width=0)
        ball.set_material(three.material("satin"))
        can = three.open_tube(R * 1.012, -R, R, "#C9A24A", 0.6, res=(96, 2))
        can.set_material(C.mat("brass"))
        rims = C.tube_rims(0.0)
        bbands = [C.hide(three.sphere_zone(R * 1.008, ZB[k], ZB[k + 1], BCOL[k], 0.9, res=(72, 6))) for k in range(NB)]
        C.hide(ball, can)
        self.add(ball, can, rims, *bbands)

        # ── B07.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B07.1")
        t0 = b.t0
        d.val(mm.off[0], -12.0, t0, 0.6, C.sine)
        C.fade(d, f_mer, 0.0, t0, 0.3)
        for x in card:
            C.fade(d, x, 0.0, t0, 0.3)
        d.val(merc.op, 0.0, t0 + 0.3, 0.3)
        d.val(fr_op, 0.0, t0, 0.3)
        pm.go(d, "tube", t0 + 0.1, 1.0, C.linear)
        d.val(sheet.op, 0.0, t0 + 0.5, 0.5)
        d.val(land.op, 1.0, t0 + 0.4, 0.5)
        d.val(earth.op, 1.0, t0 + 0.3, 0.6)
        S.cam(t0, 1.2, C.sine, phi=72.0, theta=-66.0, zoom=1.8, pin=(0.0, 0.0, 0.05), screen=C.CORE[:2] + [0.3, -0.85])
        S.lamp(t0, 1.0, to=C.X["lamp_to"])
        ta = b.w("archimedes")
        fetti = C.portrait_card("fetti_archimedes_1620.jpg", "Archimedes", "Domenico Fetti, 1620")
        lamb = C.portrait_card("lambert_engelmann_1829.png", "Johann Heinrich Lambert", "Godefroy Engelmann, 1829")
        for cd in (fetti, lamb):
            cd._home = cd.get_center().copy()
            cd.shift(1.2 * m.LEFT)
            C.hide(cd)
        C.pinned(self, fetti, lamb)
        C.move(d, fetti, fetti._home, ta, 0.45, C.out_cubic)
        C.fade(d, fetti, 1.0, ta, 0.3)
        d.val(land.op, 0.0, ta + 0.1, 0.6)
        # the ball is alone for a moment, then 'the can' comes down around it
        tc = b.w("the can")
        S.cam(ta + 0.5, tc - ta - 0.7, C.sine, zoom=1.95)
        S.cam(tc - 0.2, 0.9, C.sine, zoom=1.8)
        d.at(tc - 0.2, lambda: [x.shift(1.7 * m.OUT) for x in (can, rims)])
        for x in (can, rims):
            C.move(d, x, (0.0, 0.0, 0.0), tc - 0.19, 0.8, C.sine)
            C.fade(d, x, 1.0, tc - 0.19, 0.35)
        d.val(earth.op, 0.0, ta + 0.2, 0.6)
        C.fade(d, ball, 1.0, ta + 0.1, 0.5)
        S.lamp(ta, 0.6, intensity=C.X["lamp_i"] * 1.15)
        S.drift = 0.0
        d.at(ta + 0.6, lambda: setattr(S, "drift", 0.03))
        # the glass plane slices down; each band lights on the ball AND the can as it passes
        pz, po = T(1.5 * R), T(0.0)
        self.add(pz, po)

        def plane():
            z, o = pz.get_value(), po.get_value()
            s = 1.6 * R
            sq = m.Surface(lambda u, v: np.array([u, v, z]), u_range=(-s, s), v_range=(-s, s), resolution=1,
                           checkerboard_colors=False)
            sq.set_fill("#E6EDF3", opacity=0.12 * o).set_stroke(width=0)
            edge = W.glow_tube([[-s, -s, z], [s, -s, z], [s, s, z], [-s, s, z]], C.GOLD_HOT, 0.012, closed=True, opacity=o)
            return m.Group(sq, edge)

        self.add(m.always_redraw(plane))
        tsu, tsl = b.w("same surface"), b.w("slice for slice")
        d.val(po, 1.0, tsu - 0.3, 0.2)
        d.val(pz, ZB[5], tsu - 0.25, 0.6, C.sine)
        d.val(pz, -R - 0.05, tsl, 0.9, C.linear)

        def light_at(k):
            return (tsu - 0.25 + 0.6 * (1.5 * R - ZB[k + 1]) / (1.5 * R - ZB[5])) if k >= 5 else \
                (tsl + 0.9 * (ZB[5] - ZB[k + 1]) / (ZB[5] + R + 0.05))

        for k in range(NB):
            tk = light_at(k)
            C.fade(d, bbands[k], 1.0, tk, 0.15)
            d.val(stripes[k].op, 1.0, tk, 0.15)
        d.val(po, 0.0, tsl + 0.9, 0.25)
        # TOP: the lit band's area on the ball = on the can (two equal bars)
        x0, y0, x1, y1 = C.layout.TOP.units
        yb = (y0 + y1) / 2 - 0.55
        bars = m.VGroup()
        for j, word in enumerate(("ball", "can")):
            bar = m.Rectangle(width=1.6, height=0.2, fill_color=C.Q("area"), fill_opacity=0.95, stroke_width=0)
            bar.move_to([0.95 + 0.0, yb - 0.42 * j, 0])
            lab = C.tag(word, "#F3E6CF", 38).next_to(bar, m.RIGHT, buff=0.15)
            bars.add(m.VGroup(bar, lab))
        C.hide(bars)
        C.pinned(self, bars)
        C.fade(d, bars[0], 1.0, tsu + 0.25, 0.2)
        C.fade(d, bars[1], 1.0, tsu + 0.4, 0.2)
        tl = b.w("lambert")
        C.move(d, fetti, fetti._home + np.array([-1.2, 0, 0]), tl, 0.3)
        C.fade(d, fetti, 0.0, tl, 0.3)
        C.fade(d, bars, 0.0, tl, 0.3)
        C.move(d, lamb, lamb._home, tl + 0.05, 0.35, C.out_cubic)
        C.fade(d, lamb, 1.0, tl + 0.05, 0.3)
        # 'made it a map': the striped can unrolls into Lambert's map (equal-height bands)
        tm = b.w("made it a map")
        t72 = b.w("1772")
        C.fade(d, can, 0.0, tm - 0.3, 0.4)
        C.fade(d, rims, 0.0, tm, 0.4)
        d.val(land.op, 1.0, tm - 0.3, 0.4)
        C.fade(d, ball, 0.0, tm - 0.2, 0.4)
        for bb in bbands:
            C.fade(d, bb, 0.0, tm - 0.2, 0.4)
        d.at(tm - 0.2, lambda: setattr(S, "drift", 0.0))
        S.lamp(tm, 0.6, intensity=C.X["lamp_i"])
        pm.go(d, LAM, tm, 1.3, C.linear)
        d.val(sheet.op, 1.0, tm + 0.6, 0.5)
        d.val(land.op, 0.0, tm + 0.9, 0.4)
        S.cam(tm, t72 + 0.15 - tm, C.sine, phi=14.0, theta=-90.0, zoom=1.05, pin=C.desk_pt(LAM, 15.0, 0.0),
              screen=(0.0, C.CORE[1]))
        d.val(fr_w, 0.47, tm, 0.01)
        d.val(fr_op, 1.0, t72, 0.4)
        for k in range(NB):  # on '1772' a flash runs up the bands
            d.fn(t72 + 0.09 * k, 0.35, lambda a, k=k: stripes[k].op.set_value(1.0 - 0.65 * C.bump(a)), C.linear)
        C.move(d, lamb, lamb._home + np.array([-1.2, 0, 0]), tm + 0.5, 0.4)
        C.fade(d, lamb, 0.0, tm + 0.5, 0.35)
        self.beat("B07.1")

        # ── B07.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B07.2")
        te = b.w("equal earth")
        pm.go(d, EE, te, 1.3, C.smooth)  # the stripes bend with the sheet
        d.fn(te, 1.3, lambda a: fr_s.set_value(a), C.smooth)
        S.cam(te, 1.3, C.sine, phi=16.0, zoom=1.15, pin=C.desk_pt(EE, 15.0, 5.0), screen=(0.0, C.CORE[1]))
        cart = C.tag("EQUAL EARTH · 2018", "#EFE3C4", 44)
        tx0, ty0, tx1, ty1 = C.layout.TOP.units
        cart.move_to([tx0 + cart.width / 2 + 0.1, (ty0 + ty1) / 2, 0])
        C.hide(cart)
        C.pinned(self, cart)
        C.pop(d, cart, te + 0.3, 0.2, 1.15)
        # a flick of the headline strip on 'the UN named'
        strip = C.headline_strip()
        shome = strip.get_center().copy()
        strip.shift(C.STRIP_OFF * m.UP * 0.25)
        C.hide(strip)
        C.pinned(self, strip)
        tun = b.w("un")
        C.fade(d, cart, 0.0, tun - 0.1, 0.15)
        C.move(d, strip, shome, tun, 0.3, C.out_cubic)
        C.fade(d, strip, 1.0, tun, 0.2)
        C.fade(d, strip, 0.0, tun + 0.75, 0.2)
        C.move(d, strip, shome + C.STRIP_OFF * m.UP * 0.25, tun + 0.75, 0.25)
        # 'same deal': the bands flash from the equator outward, then go
        tsd = b.w("same deal")
        for j, pair in enumerate(((3, 4), (2, 5), (1, 6), (0, 7))):
            for k in pair:
                d.fn(tsd + 0.12 * j, 0.35, lambda a, k=k: stripes[k].op.set_value(0.55 + 0.45 * C.bump(a)), C.linear)
        for s_ in stripes:
            d.val(s_.op, 0.0, tsd + 0.7, 0.4)
        # 'every size true': a true-size Greenland travels to Africa; 14 ghosts fill it
        tv = b.w("every size true")
        cp = C.Copies(self, 1, EE, lift=0.05, radius=0.009)
        d.val(cp.op[0], 1.0, tv - 0.25, 0.15)
        cp.go(d, 0, (20.0, 6.0), tv - 0.2, 0.6, C.sine)
        d.val(cp.op[0], 0.0, tv + 0.45, 0.2)
        pack = C.africa_pack(14)
        gh = C.Copies(self, 14, EE, lift=0.045, radius=0.007, fill=0.6, dst=pack)
        for k in range(14):
            d.val(gh.op[k], 1.0, tv + 0.35 + 0.02 * k, 0.3)
            d.val(gh.op[k], 0.0, tv + 0.75 + 0.02 * k, 0.3)
        d.val(gh.edge_op, 0.0, tv + 1.1, 0.01)
        d.val(hl_a.op, 1.0, tv - 0.2, 0.3)
        self.beat("B07.2")

        # ── B07.3 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B07.3")
        tz = b.end + 0.25  # the scene's last instant (after the hold)
        tpk = b.w("every")
        d.val(hl_a.op, 0.0, tpk, 0.2)
        d.val(fr_op, 0.0, tpk, 0.2)
        S.cam(tpk, 0.4, C.sine, zoom=0.98, pin=C.desk_pt(EE, 15.0, 0.0))
        names = [(MERC, C.tag("Mercator: true shapes, swollen sizes", C.Q("lie"), 40)),
                 (LAM, C.tag("Lambert: true sizes, squashed shapes", C.Q("squash"), 40)),
                 (EE, C.tag("Equal Earth: true sizes, bent shapes", C.Q("area"), 40))]
        sx0, sy0, sx1, sy1 = C.layout.STAGE_CORE.units
        for k, (kind, t) in enumerate(names):
            t.move_to([0, sy1 - 0.1, 0])
            if t.width > 7.4:
                t.scale_to_fit_width(7.4)
            C.hide(t)
            C.pinned(self, t)
            tk = tpk + 0.05 + 0.48 * k
            pm.go(d, kind, tk, 0.38, C.smooth)
            C.fade(d, t, 1.0, tk + 0.1, 0.12)
            C.fade(d, t, 0.0, tk + 0.5, 0.1) if k < 2 else None
        C.fade(d, names[2][1], 0.0, b.w("the un") - 0.2, 0.2)
        tu = b.w("the un")
        C.move(d, strip, shome, tu, 0.45, C.out_cubic)
        C.fade(d, strip, 1.0, tu, 0.25)
        S.cam(tu, tz - 0.5 - tu, C.linear, zoom=1.1)
        th = b.w("the one")
        d.val(fr_op, 1.0, th - 0.3, 0.3)
        d.fn(th, 0.6, lambda a: fr_w.set_value(0.47 * (1 + 1.2 * C.bump(a))), C.linear)
        d.val(hl_a.op, 1.0, th, 0.3)
        d.val(hl_g.op, 1.0, th, 0.3)
        glows = C.hide(m.Group(C.coast_glow(EE, W.is_africa, "#FFD2A6"), C.coast_glow(EE, W.is_greenland, "#DDF6FF")))
        self.add(glows)
        C.pulse(d, glows, th + 0.2, 0.9, lo=0.0, hi=1.0)
        # the loop: highlights and frame go, the sheet bends 60 % back toward Mercator, the
        # camera lands on S01's frame 0
        d.val(hl_a.op, 0.0, tz - 0.5, 0.45)
        d.val(hl_g.op, 0.0, tz - 0.5, 0.45)
        d.val(fr_op, 0.0, tz - 0.5, 0.45)

        def to_merc():
            pm.a, pm.b = EE, MERC
            pm.s.set_value(0.0)

        d.fn(tz - 0.5, 0.5, lambda a: pm.s.set_value(0.6 * a), C.sine, to_merc)
        S.cam(tz - 0.5, 0.5, C.sine, **START)
        self.beat("B07.3")

        self.save_state(**S.state())
