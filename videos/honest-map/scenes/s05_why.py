"""S05 · Why it works (B05.1–B05.5), shot plan v2: the sheet re-rolls into the tube; the
narrow 70° ring grows out to the paper (Greenland's patch widens: three short bars = one long);
a ghost says 'bigger', the camera swings side-on; a spirit level climbs the limb and lies down;
a brass walker goes a long way while a height gauge barely moves; the arc straightens into a
bar and three heights match it; nine tiles stretch 3× wide and squash 3× flat (same area); the
five coins from S03 push out together and every one keeps its area."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W
from kit.three import camera_basis

LAM = "lambert"
R = W.R
AG = np.degrees(W.lam(W.GREENLAND_C[0])) - 90.0  # Greenland's azimuth on the globe (deg)
TH_SIDE = AG - 90.0 + 360.0  # side-on camera: Greenland on the right limb (123.5°)
COINS = [(39.0, la) for la in (-30.0, 0.0, 30.0, 60.0, 75.0)]
VIO, GOLD, ROSE = C.Q("squash"), C.Q("area"), C.Q("stretch")


class S05Why(ks.Short3D):
    def construct(self):
        st = self.load_state("S04Wrap")
        S = C.Stage(self, st)
        d = S.d
        T = m.ValueTracker
        gm = C.Morph(S, "sphere")
        earth = C.earth(gm, opacity=0.0)
        hl_gs = C.highlight(gm, "greenland", C.Q("greenland"))
        pm = C.Morph(S, LAM)
        sheet = C.Earth(pm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"))
        land = C.paper(pm)
        pcoins = [C.Disc(pm, c, 6.0, lift=0.012, opacity=1.0) for c in COINS]
        hl_gt = C.highlight(pm, "greenland", C.Q("greenland"), opacity=st["hl_g"])
        hl_a = C.highlight(pm, "africa", C.Q("africa"), opacity=st["hl_a"])
        patch_m = C.Morph(S, "sphere")  # Greenland's patch, travelling globe → paper
        patch = C.highlight(patch_m, "greenland", C.Q("greenland"), lift=0.014)
        rims = C.tube_rims(0.0)
        self.add(earth.group, hl_gs.group, sheet.group, land.group, *[x.group for x in pcoins], hl_a.group,
                 hl_gt.group, patch.group, rims)
        x0, y0, x1, y1 = C.layout.TOP.units
        ymid = (y0 + y1) / 2

        # ── B05.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B05.1")
        pm.go(d, "tube", b.t0, 1.3, C.linear)  # the sheet re-rolls into the tube around the globe
        d.val(sheet.op, 0.0, b.t0 + 0.4, 0.5)
        d.val(land.op, 1.0, b.t0 + 0.3, 0.5)
        d.val(hl_a.op, 0.0, b.t0, 0.4)
        for x in pcoins:
            d.val(x.op, 0.0, b.t0 + 0.5, 0.5)
        d.val(hl_gt.op, 0.35, b.t0 + 0.8, 0.4)
        d.val(earth.op, 1.0, b.t0 + 0.2, 0.8)
        C.fade(d, rims, 1.0, b.t0 + 1.1, 0.3)
        S.cam(b.t0, 1.5, C.sine, phi=62.0, theta=AG + 6.0, zoom=2.2, pin=(0.0, 0.0, 0.45), screen=C.CORE[:2])
        tgr = b.w("greenland")
        gC = W.sphere(*W.GREENLAND_C, R * 1.01)
        pinA = C.Grow(self, [([gC * 1.45, gC * 1.03], C.Q("greenland"), 0.014, 0.09)])
        pinA.draw(d, tgr, 0.35, ease=C.out_cubic)
        d.val(hl_gs.op, 0.8, tgr + 0.2, 0.3)
        # 'narrow': the 70° ring (cream) beside the equator (gold), radius lines from the axis
        r70 = T(R * np.cos(np.radians(70.0)))
        ring_o = T(0.0)
        self.add(r70, ring_o)
        z70 = R * np.sin(np.radians(70.0))
        th = np.linspace(0, 2 * np.pi, 121)

        def rings():
            o, r = ring_o.get_value(), r70.get_value()
            return m.Group(W.glow_tube(np.c_[r * np.cos(th), r * np.sin(th), np.full_like(th, z70)], "#F3E6CF", 0.012,
                                       closed=True, opacity=o),
                           W.glow_tube(np.c_[R * 1.006 * np.cos(th), R * 1.006 * np.sin(th), 0 * th], GOLD, 0.012,
                                       closed=True, opacity=0.8 * o))

        self.add(m.always_redraw(rings))
        az = np.radians(AG + 6.0 - 180.0)  # the side facing the camera
        fv = np.array([np.cos(az), np.sin(az), 0.0])
        radii = C.Grow(self, [([[0, 0, z70], [0, 0, z70] + fv * R * np.cos(np.radians(70.0))], "#F3E6CF", 0.01, 0.0),
                              ([[0, 0, 0], fv * R], GOLD, 0.01, 0.0)])
        tn = b.w("narrow")
        d.val(ring_o, 1.0, tn - 0.2, 0.3)
        radii.draw(d, tn, 0.35, stagger=0.1)
        ts = b.w("stretches")
        d.val(r70, R * 1.01, ts, 0.8, C.sine)  # the narrow ring grows out to the paper
        d.val(radii.op, 0.0, ts, 0.3)
        d.val(patch.op, 1.0, ts - 0.2, 0.2)
        patch_m.go(d, "tube", ts, 0.8, C.sine)
        S.cam(ts, 1.0, C.sine, zoom=2.4)
        # TOP: one short bar (the 70° ring) and one long bar (the paper): three shorts = one long
        L = 1.15
        ybar = ymid + 0.45
        long_bar = m.Rectangle(width=3 * L, height=0.2, fill_color=ROSE, fill_opacity=0.9, stroke_width=0)
        long_bar.move_to([0.0, ybar - 0.42, 0])
        lx = long_bar.get_left()[0]
        shorts = [m.Rectangle(width=L - 0.06, height=0.2, fill_color="#F3E6CF", fill_opacity=0.95, stroke_width=0)
                  .move_to([lx + L / 2, ybar, 0]) for _ in range(3)]
        t_wide = C.tag("3× wider", ROSE, 56).next_to(long_bar, m.DOWN, buff=0.15)
        for x in [long_bar, *shorts, t_wide]:
            C.hide(x)
        C.pinned(self, long_bar, *shorts, t_wide)
        tw = b.w("three times wider")
        C.fade(d, shorts[0], 1.0, tw - 0.3, 0.2)
        C.fade(d, long_bar, 1.0, tw - 0.1, 0.25)
        for k in range(3):
            if k:
                C.fade(d, shorts[k], 1.0, tw + 0.15 * k, 0.1)
            C.move(d, shorts[k], [lx + L / 2 + k * L, ybar - 0.42 + 0.22, 0], tw + 0.15 * k, 0.3, C.out_cubic)
        C.pop(d, t_wide, tw + 0.45, 0.3, 1.4)
        self.beat("B05.1")

        # ── B05.2: 'bigger' (a ghost), then one move to exactly side-on ───────────────
        b = C.Beat(self, "B05.2")
        gring = max(W.rings(W.is_greenland, min_pts=30), key=len)
        gp = W.tube(gring[:, 0], gring[:, 1], R * 1.02)
        gc = gp.mean(0)
        gk, go_ = T(1.0), T(0.0)
        self.add(gk, go_)
        self.add(m.always_redraw(lambda: W.glow_tube(gc + (gp - gc) * gk.get_value(), ROSE, 0.014, closed=True,
                                                     opacity=go_.get_value())))
        tbg = b.w("bigger")
        d.val(go_, 0.9, tbg - 0.35, 0.15)
        d.val(gk, 1.73, tbg - 0.3, 0.5, C.out_back)  # what you'd expect: 3× the area
        tside = b.w("side")
        tm0 = b.w("look") - 0.55
        d.val(gk, 1.0, tm0, 0.6, C.sine)
        d.val(go_, 0.0, tm0 + 0.4, 0.3)
        d.val(ring_o, 0.0, tm0, 0.4)
        d.val(pinA.op, 0.0, tm0, 0.3)
        S.cam(tm0, tside + 0.15 - tm0, C.sine, phi=88.0, theta=TH_SIDE, focal=90.0, zoom=2.3, pin=(0.0, 0.0, 0.0),
              screen=C.CORE[:2])
        S.lamp(tm0, 1.0, fill=1.6)
        bars = m.VGroup(long_bar, *shorts, t_wide)
        C.move(d, bars, [x0 + bars.width * 0.3 + 0.2, y1 - 0.3, 0], tm0, 0.6, scale=0.55)
        right, _ = camera_basis(88 * C.DEG, TH_SIDE * C.DEG)
        zax = np.array([0, 0, 1.0])
        circle = W.glow_tube([R * 1.003 * (np.cos(t) * right + np.sin(t) * zax) for t in th], C.CREAM, 0.008, opacity=0.85)
        edges = m.Group(*[W.glow_tube([s * R * right - R * zax, s * R * right + R * zax], GOLD, 0.01) for s in (1, -1)])
        side = C.hide(m.Group(circle, edges))
        self.add(side)
        C.fade(d, side, 1.0, b.w("look"), 0.5)
        d.val(land.op, 0.12, b.w("look"), 0.5)
        C.fade(d, rims, 0.0, b.w("look"), 0.4)
        self.beat("B05.2")

        # ── B05.3: the level climbs and lies down; the walker and the height gauge ────
        b = C.Beat(self, "B05.3")
        lim = lambda la: R * (np.cos(np.radians(la)) * right + np.sin(np.radians(la)) * zax)  # noqa: E731
        tan = lambda la: -np.sin(np.radians(la)) * right + np.cos(np.radians(la)) * zax  # noqa: E731
        lv, lvo = T(0.0), T(0.0)
        self.add(lv, lvo)

        def level():
            la, o = lv.get_value(), lvo.get_value()
            c = lim(la) * 1.012 + 0.02 * (lim(la) / R)
            t_ = tan(la)
            return m.Group(W.glow_tube([c - 0.42 * t_, c + 0.42 * t_], "#F3E6CF", 0.028, opacity=o),
                           W.glow_tube([c - 0.05 * t_ + 0.02 * lim(la) / R, c + 0.05 * t_ + 0.02 * lim(la) / R],
                                       "#B8F0C0", 0.016, opacity=o))

        self.add(m.always_redraw(level))
        tt = b.w("the surface")
        d.val(lvo, 1.0, b.t0 + 0.05, 0.2)
        d.val(lv, 70.0, tt - 0.15, b.w("tilts") + 0.3 - tt + 0.15, C.sine)  # climbs, rotating until almost flat
        d.val(patch.op, 0.3, b.t0, 0.5)
        d.val(hl_gt.op, 0.15, b.t0, 0.5)
        # walker + gauge + the gold arc (draw fraction wf, straighten ks)
        tube_x = R * right + 0.035 * right
        A0, A1 = 60.0, 80.0  # Greenland's span of latitude (arc : height ≈ 2.9 : 1)
        z0, z1 = R * np.sin(np.radians(A0)), R * np.sin(np.radians(A1))
        Lr = R * np.radians(A1 - A0)
        arc = np.array([lim(v) for v in np.linspace(A0, A1, 60)]) * 1.008
        bar_x = tube_x - 0.09 * right  # inside the paper line (clear of the button rail)
        straight = np.array([bar_x + [0, 0, z0 + Lr * s] for s in np.linspace(0, 1, 60)])
        wf, ks_, wo = T(0.0), T(0.0), T(0.0)
        self.add(wf, ks_, wo)

        def walk():
            f, k, o = wf.get_value(), ks_.get_value(), wo.get_value()
            n = max(2, int(round(1 + f * 59)))
            p = (1 - k) * arc[:n] + k * straight[:n]
            la = A0 + (A1 - A0) * f
            zw = R * np.sin(np.radians(la))
            g = m.Group(W.glow_tube(p, GOLD, 0.02, opacity=o))
            g.add(W.glow_tube([tube_x + [0, 0, z0], tube_x + [0, 0, max(zw, z0 + 1e-3)]], VIO, 0.022, opacity=o))
            g.add(W.glow_tube([tube_x - 0.05 * right + [0, 0, zw], tube_x + 0.05 * right + [0, 0, zw]], VIO, 0.008,
                              opacity=o))
            return g

        self.add(m.always_redraw(walk))
        U, FO, _ = C.orange_mesh((24, 12))
        walker = m.MeshMobject(U * 0.035, FO, shade_in_3d=True,
                               vertex_colors=np.tile([0.85, 0.66, 0.3, 1.0], (len(U), 1)))
        walker.set_material(m.Material(metallic=0.6, roughness=0.35))
        self.add(walker)
        C.hide(walker)
        wbase = walker.points.copy()
        wk = {}

        def wupd(mob):
            key = (round(wf.get_value(), 5), round(ks_.get_value(), 4))
            if key == wk.get("k"):
                return
            wk["k"] = key
            la = A0 + (A1 - A0) * key[0]
            mob.points = wbase + lim(la) * (1 + 0.04 / R)

        walker.add_updater(lambda mob, dt: wupd(mob))
        scr3 = np.array([0.0, C.CORE[1] - 0.5])
        ZM = 6.2
        PIN3 = 0.75 * right + 1.11 * zax  # between the arc and the bars
        ta = b.w("a long walk")
        S.cam(ta - 0.6, 0.9, C.sine, zoom=ZM, pin=PIN3, screen=scr3)
        ce = (88, TH_SIDE, ZM, 90, PIN3, np.r_[scr3, 0])
        d.val(lvo, 0.0, ta - 0.4, 0.3)
        d.val(wo, 1.0, ta - 0.1, 0.15)
        C.fade(d, walker, 1.0, ta - 0.1, 0.15)
        tcl = b.w("climbs")
        d.val(wf, 1.0, ta, tcl + 0.3 - ta, C.linear)
        lw = C.tag("a long walk", GOLD, 52).move_to(C.proj(lim(70), *ce) + np.array([0.6, 1.1, 0]))
        lwl = C.leader(lw, C.proj(lim(71) * 1.008, *ce), GOLD, side=m.DOWN)
        tlh = b.w("a little height")
        lh = C.tag("a little height", VIO, 52)
        C.keep_safe(lh.move_to(C.proj(tube_x + [0, 0, z0], *ce) + np.array([-2.0, -1.0, 0])))
        lhl = C.leader(lh, C.proj(tube_x + [0, 0, (z0 + z1) / 2], *ce) + np.array([-0.06, 0, 0]), VIO, side=m.UP)
        for x in (lw, lwl, lh, lhl):
            C.hide(x)
        C.pinned(self, lw, lwl, lh, lhl)
        C.fade(d, lw, 1.0, ta + 0.4, 0.3)
        C.fade(d, lwl, 1.0, ta + 0.5, 0.3)
        C.pop(d, lh, tlh, 0.3, 1.3)
        C.fade(d, lhl, 1.0, tlh + 0.1, 0.25)
        self.beat("B05.3")

        # ── B05.4: rays sideways; the arc straightens; three heights match it ─────────
        b = C.Beat(self, "B05.4")
        S.cam(b.t0, b.end - b.t0 + b.hold, C.linear, zoom=ZM * 1.04)
        tp = b.w("projection")
        rays = C.Grow(self, [([lim(v) * 1.01, tube_x + [0, 0, R * np.sin(np.radians(v))] - 0.012 * right], GOLD, 0.006, 0.035)
                             for v in np.linspace(A0, A1, 7)])
        rays.draw(d, tp, 0.35, stagger=0.07)
        C.fade(d, walker, 0.0, tp, 0.3)
        tk = b.w("keeps")
        d.val(rays.op, 0.0, tk + 0.6, 0.4)
        C.fade(d, lw, 0.0, tk, 0.2)
        C.fade(d, lwl, 0.0, tk, 0.2)
        d.val(ks_, 1.0, tk + 0.2, 0.7, C.sine)  # the long walk straightens into a bar
        h3 = (z1 - z0)
        bx3 = tube_x - 0.18 * right
        vio3 = C.Grow(self, [([bx3 + [0, 0, z0 + h3 * i + 0.004], bx3 + [0, 0, z0 + h3 * (i + 1) - 0.004]], VIO, 0.022, 0.0)
                             for i in range(3)])
        tf = b.w("about three times flatter")
        vio3.draw(d, tf, 0.2, stagger=0.2, ease=C.out_cubic)
        fl = C.tag("3× flatter", VIO, 56)
        fl.move_to(C.proj(bx3 + [0, 0, z0 + 1.5 * h3], *ce) + np.array([-2.1, 0.2, 0]))
        fl.shift([min(0.0, 2.45 - fl.get_right()[0]), 0, 0])
        C.hide(fl)
        C.pinned(self, fl)
        C.pop(d, fl, tf + 0.55, 0.3, 1.4)
        C.fade(d, lh, 0.0, tf + 0.4, 0.2)
        C.fade(d, lhl, 0.0, tf + 0.4, 0.2)
        self.beat("B05.4")

        # ── B05.5: nine tiles: 3× wider, 3× flatter, same area; then every latitude ──
        b = C.Beat(self, "B05.5")
        C.fade(d, bars, 0.0, b.t0, 0.3)
        C.fade(d, fl, 0.0, b.t0, 0.3)
        sx_, sy_ = T(1.0), T(1.0)
        tile_o, flash = T(0.0), T(0.0)
        self.add(sx_, sy_, tile_o, flash)
        TS, GAP = 0.36, 0.05
        cy = ymid - 0.05

        def tiles():
            a, bb, o, f = sx_.get_value(), sy_.get_value(), tile_o.get_value(), flash.get_value()
            g = m.VGroup()
            ghost = m.Square(3 * TS + 2 * GAP, stroke_color="#F3E6CF", stroke_width=2, stroke_opacity=0.6 * o,
                             fill_opacity=0).move_to([0, cy, 0])
            g.add(ghost)
            col = C.GOLD_HOT if f > 0.5 else GOLD
            for i in range(3):
                for j in range(3):
                    w, h = TS * a, TS * bb
                    x = (j - 1) * (TS + GAP) * a
                    y = cy + (1 - i) * (TS + GAP) * bb
                    g.add(m.Rectangle(width=w, height=h, fill_color=col, fill_opacity=0.92 * o, stroke_width=0).move_to([x, y, 0]))
            return g

        tm_ = m.always_redraw(tiles)
        C.pinned(self, tm_)
        arrows2 = m.VGroup(m.DoubleArrow([-1.9, cy, 0], [1.9, cy, 0], color=ROSE, stroke_width=5, buff=0),
                           m.DoubleArrow([2.05, cy + 0.65, 0], [2.05, cy - 0.65, 0], color=VIO, stroke_width=5, buff=0))
        C.hide(arrows2)
        C.pinned(self, arrows2)
        tw3 = b.w("three times wider")
        d.val(tile_o, 1.0, b.t0, 0.25)
        d.val(sx_, 3.0, tw3, 0.6, C.sine)
        C.pulse(d, arrows2[0], tw3, 0.8, lo=0.0, hi=1.0)
        tf3 = b.w("three times flatter")
        d.val(sy_, 1 / 3, tf3, 0.6, C.sine)
        C.pulse(d, arrows2[1], tf3, 0.8, lo=0.0, hi=1.0)
        tsa = b.w("same area")
        same = C.tag("same area · 9 = 9", GOLD, 52).move_to([0, cy - 0.55, 0])
        C.hide(same)
        C.pinned(self, same)
        C.pop(d, same, tsa, 0.35, 1.3)
        d.fn(tsa, 0.5, lambda a: flash.set_value(C.bump(a)), C.linear)
        # pull out to 3/4; the five coins on the globe push out to the paper together
        tl = b.w("latitude")
        SCR5 = np.array([-0.45, C.CORE[1] - 0.35])
        S.cam(tsa + 0.3, tl + 0.2 - tsa - 0.3, C.sine, phi=70.0, theta=-66.0, focal=22.0, zoom=1.75, pin=(0.0, 0.0, 0.05),
              screen=SCR5)
        d.val(patch.op, 0.0, tsa + 0.3, 0.4)
        d.val(hl_gs.op, 0.0, tsa + 0.3, 0.4)
        S.lamp(tsa, 1.2, fill=0.0)
        d.val(wo, 0.0, tsa + 0.2, 0.35)
        d.val(vio3.op, 0.0, tsa + 0.2, 0.35)
        C.fade(d, side, 0.0, tsa + 0.2, 0.35)
        d.val(land.op, 0.6, tsa + 0.5, 0.6)
        C.fade(d, rims, 1.0, tsa + 0.6, 0.4)
        cm = C.Morph(S, "sphere")
        coins = [C.Disc(cm, c, 6.0) for c in COINS]
        for x in coins:
            self.add(x.group)
            d.val(x.op, 1.0, tsa + 0.6, 0.3)
        te = b.w("every")
        cm.go(d, "tube", te, 0.8, C.sine)
        # every patch keeps its area: lettered ×1.00 beside each, on 'match exactly'
        ce5 = (70, -66, 1.75, 22, (0.0, 0.0, 0.05), np.r_[SCR5, 0])
        labs, head = C.area_labels(self, ce5, COINS)
        for x in labs + [head]:
            C.hide(x)
        C.pinned(self, *labs, head)
        for k in range(4):
            C.fade(d, labs[2 * k], 1.0, te + 0.7 + 0.08 * k, 0.2)
            C.fade(d, labs[2 * k + 1], 1.0, te + 0.75 + 0.08 * k, 0.2)
        d.val(tile_o, 0.0, te, 0.3)
        C.fade(d, same, 0.0, te, 0.3)
        C.fade(d, head, 1.0, te + 0.3, 0.3)
        tx = b.w("match exactly")
        for x in coins:
            d.fn(tx, 0.5, lambda a, x=x: x.op.set_value(1.0 - 0.5 * C.bump(a)), C.linear)
        for t in labs[::2]:
            C.pop(d, t, tx, 0.3, 1.25)
        self.beat("B05.5")

        self.save_state(**S.state(land_op=0.6, hl_gt=0.15, scr5=list(SCR5)))
