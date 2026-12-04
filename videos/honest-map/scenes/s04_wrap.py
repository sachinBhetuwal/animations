"""S04 · The honest map (B04.1–B04.2), shot plan v2: a paper sheet slides in, stands up and
wraps the globe; a glowing scan ring sweeps from pole to pole and at every latitude rays carry
the globe sideways onto the paper, which PRINTS band by band (coins too); the tube unrolls onto
the desk as Lambert's map. Mercator's Greenland collapses to Lambert's; a true-size Greenland
travels to Africa and stays the same size; the printed coins are equal but flat; Greenland's
true shape is squeezed into Lambert's ('lying... just differently?')."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W

LAM = "lambert"
R = W.R
COINS = [(39.0, la) for la in (-30.0, 0.0, 30.0, 60.0, 75.0)]
BANDS = [(-90.0 + 15 * k, -75.0 + 15 * k) for k in range(12)]


def shoelace(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


class S04Wrap(ks.Short3D):
    def construct(self):
        st = self.load_state("S03Mercator")
        S = C.Stage(self, st)
        d = S.d
        T = m.ValueTracker
        S.drift = st.get("drift", 0.0)
        globe_m = C.Morph(S, "sphere")
        earth = C.earth(globe_m)
        ring = C.equator_ring(1.0)
        self.add(earth.group, ring)
        C.set_op(ring, 1.0)
        gcoins = [C.Disc(globe_m, c, 6.0, opacity=1.0) for c in COINS]
        for x in gcoins:
            self.add(x.group)

        # Lambert's paper: flat on the desk (off to the left), then wall → tube → sheet
        pm = C.Morph(S, LAM, "tube", 0.0, off=(-9.0, 0.0))
        blank = C.plain_paper(pm)
        strips = [C.Earth(pm, W.land_texture(C.X["tube_tex"]), lit=False, lift=0.004, lat_range=bd, opacity=0.0)
                  for bd in BANDS]
        sheet = C.Earth(pm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"), opacity=0.0)
        pcoins = [C.Disc(pm, c, 6.0, lift=0.012) for c in COINS]
        hl_g = C.highlight(pm, "greenland", C.Q("greenland"))
        hl_a = C.highlight(pm, "africa", C.Q("africa"))
        rims = C.hide(C.tube_rims(1.0))
        self.add(sheet.group, blank.group, *[s.group for s in strips], *[x.group for x in pcoins], hl_a.group,
                 hl_g.group, rims)

        # the scan: a gold ring on the paper + a cream ring on the globe at latitude `scan`,
        # 36 rays carrying the globe sideways onto the paper
        scan, sop = T(-88.0), T(0.0)
        self.add(scan, sop)

        def scanner():
            o = sop.get_value()
            la = scan.get_value()
            th = np.linspace(0, 2 * np.pi, 121)
            z = R * np.sin(np.radians(la))
            rc = R * np.cos(np.radians(la))
            g = m.Group(W.glow_tube(np.c_[R * 1.012 * np.cos(th), R * 1.012 * np.sin(th), np.full_like(th, z)], C.GOLD_HOT,
                                    0.014, closed=True, opacity=o),
                        W.glow_tube(np.c_[rc * 1.006 * np.cos(th), rc * 1.006 * np.sin(th), np.full_like(th, z)], "#F3E6CF",
                                    0.008, closed=True, opacity=0.8 * o))
            for a in np.linspace(0, 2 * np.pi, 36, endpoint=False):
                v = np.array([np.cos(a), np.sin(a), 0.0])
                p0, p1 = v * rc * 1.01 + [0, 0, z], v * R * 1.01 + [0, 0, z]
                if np.linalg.norm(p1 - p0) < 0.01:
                    p1 = p0 + v * 0.01
                g.add(W.glow_tube([p0, p1], C.Q("area"), 0.007, opacity=0.9 * o))
            return g

        self.add(m.always_redraw(scanner))

        # ── B04.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B04.1")
        S.cam(b.t0, 1.0, C.sine, phi=70.0)
        d.val(blank.op, 1.0, b.t0, 0.2)
        d.val(pm.off[0], 0.0, b.t0 + 0.05, 0.6, C.out_cubic)  # the sheet slides in on the desk
        tw = b.w("wrap")
        d.val(pm.s, 0.42, b.t0 + 0.6, tw - b.t0 - 0.6, C.sine)  # stands up in front of the globe
        d.val(pm.s, 1.0, tw, 1.2, C.linear)  # and rolls around it
        C.fade(d, rims, 1.0, tw + 1.0, 0.3)
        tp = b.w("project")
        tsd = b.we("sideways")
        dur = tsd - tp + 0.1
        S.cam(tp, 0.6, C.sine, zoom=2.25)
        d.val(sop, 1.0, tp, 0.15)
        d.val(scan, 88.0, tp, dur, C.linear)
        d.fn(tp, dur, lambda a: S.pin[2].set_value(0.05 + 0.45 * np.sin(np.radians(scan.get_value()))), C.linear)
        for k, (a, bb) in enumerate(BANDS):
            tk = tp + dur * (((a + bb) / 2) + 88.0) / 176.0
            d.val(strips[k].op, 1.0, tk - 0.08, 0.2)
        for x in pcoins:
            tk = tp + dur * (x.center[1] + 88.0) / 176.0
            d.val(x.op, 1.0, tk, 0.15)
        d.val(blank.op, 0.0, tsd, 0.4)
        tu = b.w("unroll")
        d.val(sop, 0.0, tu - 0.35, 0.3)
        C.fade(d, rims, 0.0, tu - 0.2, 0.3)
        C.fade(d, ring, 0.0, tu - 0.2, 0.3)
        d.at(tu - 0.25, lambda: setattr(S, "drift", 0.0))
        pm.go(d, LAM, tu, 1.4, C.linear)  # unroll (front-tangent), then tip onto the desk
        d.val(sheet.op, 1.0, tu + 0.7, 0.6)
        for s_ in strips:
            d.val(s_.op, 0.0, tu + 0.9, 0.5)
        d.val(earth.op, 0.0, tu + 0.4, 0.9)  # the globe steps out of the way (it returns in S05)
        for x in gcoins:
            d.val(x.op, 0.0, tu + 0.2, 0.6)
        S.cam(tu, 1.6, C.sine, phi=14.0, theta=-90.0, zoom=1.0, pin=C.desk_pt(LAM, 15.0, 0.0), screen=(0.0, C.CORE[1]))
        self.beat("B04.1")

        # ── B04.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B04.2")
        PIN = C.desk_pt(LAM, -14.0, 32.0)
        S.cam(b.t0, 0.9, C.sine, zoom=2.75, pin=PIN, screen=(0.1, C.CORE[1] + 0.2))
        S.cam(b.t0 + 0.9, b.end + b.hold - b.t0 - 0.9, C.linear, zoom=2.85)
        main = max(W.rings(W.is_greenland, min_pts=30), key=len)
        lam_pts = W.outline_points(main, LAM, lift=0.03)
        mer = W.outline_points(main, "mercator", lift=0.03)
        mer = mer - mer.mean(0) + lam_pts.mean(0)
        # Greenland's true shape: seen straight down on the globe (orthographic), same area
        lo, la = np.radians(main[:, 0] - W.GREENLAND_C[0]), np.radians(main[:, 1])
        p0 = np.radians(W.GREENLAND_C[1])
        ox = R * np.cos(la) * np.sin(lo)
        oy = R * (np.cos(p0) * np.sin(la) - np.sin(p0) * np.cos(la) * np.cos(lo))
        tru = np.c_[ox, oy, np.zeros_like(ox)]
        tru *= np.sqrt(shoelace(lam_pts) / shoelace(tru))
        tru = tru - tru.mean(0) + lam_pts.mean(0)
        k_m, o_m, k_t, o_t = T(0.0), T(0.0), T(0.0), T(0.0)
        self.add(k_m, o_m, k_t, o_t)

        def shapes():
            g = m.Group()
            u, o = k_m.get_value(), o_m.get_value()
            p = (1 - u) * mer + u * lam_pts
            g.add(W.glow_tube(p, C.Q("lie"), 0.014, closed=True, opacity=o))
            u, o = k_t.get_value(), o_t.get_value()
            p = (1 - u) * tru + u * lam_pts + [0, 0, 0.005]
            g.add(W.flat_fill(p, "#DDF6FF", 0.25 * o), W.glow_tube(p, "#E8FBFF", 0.012, closed=True, opacity=o))
            return g

        self.add(m.always_redraw(shapes))
        tg = b.w("greenland")
        d.val(o_m, 1.0, tg - 0.1, 0.15)
        d.val(k_m, 1.0, tg + 0.15, 0.6, C.out_cubic)  # Mercator's giant collapses to Lambert's
        d.val(hl_g.op, 1.0, tg + 0.5, 0.3)
        d.val(o_m, 0.0, tg + 0.8, 0.25)
        ta = b.w("africa")
        d.val(hl_a.op, 1.0, ta, 0.35)
        cp = C.Copies(self, 1, LAM, lift=0.05, radius=0.01)
        d.val(cp.op[0], 1.0, ta + 0.1, 0.15)
        cp.go(d, 0, (20.0, 6.0), ta + 0.2, b.w("huge") + 0.35 - ta - 0.2, C.sine)  # same size all the way
        th = b.w("honest")
        d.val(cp.op[0], 0.0, th - 0.2, 0.25)
        for j, x in enumerate(pcoins):
            d.fn(th + 0.06 * j, 0.5, lambda a, x=x: x.op.set_value(1.0 - 0.6 * C.bump(a)), C.linear)
        tly = b.w("lying")
        d.val(o_t, 1.0, tly, 0.25)
        tj = b.w("just")
        d.val(k_t, 1.0, tj - 0.1, 0.8, C.sine)  # the true shape is squeezed into Lambert's
        cG = lam_pts.mean(0)
        wide = C.hide(C.double_arrow(cG + [-0.42, -0.05, 0.02], cG + [0.42, -0.05, 0.02], C.Q("stretch"), 0.014, 0.09))
        flat = C.hide(C.double_arrow(cG + [0.05, 0.3, 0.02], cG + [0.05, -0.3, 0.02], C.Q("squash"), 0.014, 0.08))
        self.add(wide, flat)
        C.fade(d, wide, 1.0, tj - 0.1, 0.25)
        C.fade(d, flat, 1.0, tj + 0.2, 0.25)
        te = b.end + 0.02  # (the beat's 0.25 s hold: clear the doubt marks so S05 starts clean)
        C.fade(d, wide, 0.0, te, 0.2)
        C.fade(d, flat, 0.0, te, 0.2)
        d.val(o_t, 0.0, te, 0.2)
        self.beat("B04.2")

        self.save_state(**S.state(hl_g=1.0, hl_a=1.0))
