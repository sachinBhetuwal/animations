"""S06 · The price (B06.1–B06.2), shot plan v2: the tube unrolls onto the desk; a ripple of
light runs out from the equator over every country; 14 true-size Greenlands stream out of
Greenland and stack beside Africa (counted); the true shapes of Greenland, Alaska and
Scandinavia float over the map and are pressed flat into Lambert's; Mercator's sheet slides in
and each sheet gets its verdict (sizes / shapes)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W

LAM, MERC = "lambert", "mercator"
MERC_Y = 5.2  # the Mercator sheet's centre on the desk, above Lambert's (stacked for 9:16)
BLOCK = [(lo, la) for la, lons in ((25.0, (66, 81, 96, 111, 126)), (0.0, (66, 81, 96, 111, 126)),
                                   (-25.0, (73.5, 88.5, 103.5, 118.5))) for lo in lons]
COINS = [(39.0, la) for la in (-30.0, 0.0, 30.0, 60.0, 75.0)]
VIO = C.Q("squash")
R_ = W.R
ALL_LAND = lambda p: True  # noqa: E731


def alaska_rings():
    return [r for r in W.rings(lambda p: p.get("ADM0_A3") == "USA", min_pts=30) if r[:, 0].mean() < -129 and r[:, 1].mean() > 50]


def scandi_rings():
    rs = W.rings(lambda p: p.get("ADM0_A3") in ("NOR", "SWE", "FIN"), min_pts=30)
    return [r for r in rs if r[:, 1].mean() > 54 and r[:, 0].mean() < 35]


class S06Price(ks.Short3D):
    def construct(self):
        st = self.load_state("S05Why")
        S = C.Stage(self, st)
        d = S.d
        T = m.ValueTracker
        gm = C.Morph(S, "sphere")
        earth = C.earth(gm)
        pm = C.Morph(S, "tube")
        sheet = C.Earth(pm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"), opacity=0.0)
        land = C.paper(pm, st["land_op"])
        hl_gt = C.highlight(pm, "greenland", C.Q("greenland"), opacity=st["hl_gt"])
        hl_a = C.highlight(pm, "africa", C.Q("africa"))
        # the ripple: all land in 9 bands of |latitude|, flashing from the equator outward
        bands = []
        for k in range(9):
            for sgn in (1, -1):
                a, b_ = sorted((sgn * 10.0 * k, sgn * 10.0 * (k + 1)))
                bands.append((k, C.Earth(pm, W.mask_texture(ALL_LAND, "#FFF1C8", "all_land_cream"), lit=False, lift=0.006,
                                         lat_range=(a, b_), opacity=0.0)))
        cm = C.Morph(S, "tube")
        coins = [C.Disc(cm, c, 6.0, opacity=1.0) for c in COINS]
        rims = C.tube_rims(1.0)
        self.add(earth.group, sheet.group, land.group, hl_a.group, hl_gt.group, *[L.group for _, L in bands],
                 *[x.group for x in coins], rims)
        # S05's last overlays, as it left them
        scr5 = np.array(st["scr5"])
        ce5 = (70, -66, 1.75, 22, (0.0, 0.0, 0.05), np.r_[scr5, 0])
        labs, head = C.area_labels(self, ce5, COINS)
        C.pinned(self, *labs, head)

        # ── B06.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B06.1")
        t0 = b.t0
        for x in labs + [head]:
            C.fade(d, x, 0.0, t0, 0.3)
        for x in coins:
            d.val(x.op, 0.0, t0, 0.3)
        d.val(hl_gt.op, 0.0, t0, 0.3)
        C.fade(d, rims, 0.0, t0, 0.3)
        pm.go(d, LAM, t0 + 0.05, 1.0, C.linear)
        d.val(sheet.op, 1.0, t0 + 0.5, 0.5)
        d.val(land.op, 0.0, t0 + 0.7, 0.4)
        d.val(earth.op, 0.0, t0 + 0.1, 0.6)
        pin1 = C.desk_pt(LAM, 40.0, 10.0)
        scr1 = C.CORE[:2] + [0.0, -0.1]
        S.cam(t0, 1.1, C.sine, phi=12.0, theta=-90.0, zoom=1.7, focal=22.0, pin=pin1, screen=scr1)
        ce = (12, -90, 1.7, 22, pin1, np.r_[scr1, 0])
        tc = b.w("country")
        for k, L in bands:
            d.fn(tc - 0.1 + 0.07 * k, 0.35, lambda a, L=L: L.op.set_value(0.6 * C.bump(a)), C.linear)
        # 14 true-size Greenlands stream out of Greenland and stack beside Africa
        cps = C.Copies(self, 14, LAM, lift=0.04, radius=0.009)
        ts = b.w("its true size")
        d.val(hl_a.op, 1.0, ts - 0.3, 0.3)
        for k, dst in enumerate(BLOCK):
            tk = ts - 0.25 + 0.07 * k
            d.val(cps.op[k], 1.0, tk, 0.1)
            cps.go(d, k, dst, tk, 0.55, C.sine)

        def cnum(v):
            return C.tag(str(v), C.Q("greenland"), 64)

        cpos = C.proj(C.desk_pt(LAM, 62.0, -52.0), *ce)
        count = C.Ticker(self, d, range(1, 15), cnum, lambda t: t.move_to(cpos))
        word = C.tag("Greenlands", C.Q("greenland"), 38).next_to(count.mobs[-1], m.RIGHT, buff=0.12)
        ta_ = C.tag("1 Africa", C.Q("africa"), 38).move_to(C.proj(C.desk_pt(LAM, 8.0, -52.0), *ce))
        eq = C.tag("=", "#F3E6CF", 44).move_to((ta_.get_right() + count.mobs[-1].get_left()) / 2)
        for x in (word, ta_, eq):
            C.hide(x)
        C.pinned(self, word, ta_, eq)
        d.val(count.v, 14, ts + 0.3, 0.07 * 13, C.linear)
        C.fade(d, word, 1.0, ts + 0.3, 0.2)
        C.fade(d, ta_, 1.0, ts + 0.8, 0.25)
        C.fade(d, eq, 1.0, ts + 0.9, 0.25)
        # 'Shapes': pan north; true shapes float over the map, then are pressed flat
        tsh = b.w("shapes")
        for k in range(14):
            d.val(cps.op[k], 0.0, tsh - 0.25, 0.3)
        d.val(count.op, 0.0, tsh - 0.25, 0.3)
        for x in (word, ta_, eq):
            C.fade(d, x, 0.0, tsh - 0.25, 0.3)
        d.val(hl_a.op, 0.0, tsh - 0.2, 0.4)
        S.cam(tsh - 0.2, 0.9, C.sine, zoom=4.3, pin=C.desk_pt(LAM, -14.0, 70.0), screen=(0.0, C.CORE[1]))
        groups = [(W.rings(W.is_greenland, min_pts=30), W.GREENLAND_C),
                  (scandi_rings(), (18.0, 64.0))]
        pairs = []
        for rs, cen in groups:
            pairs += C.true_shapes(rs, cen, LAM)
        ksq, osq = T(0.0), T(0.0)
        self.add(ksq, osq)

        def shapes():
            u, o = ksq.get_value(), osq.get_value()
            g = m.Group()
            for tru, lam in pairs:
                p = (1 - u) * (tru + [0, 0, 0.02]) + u * lam
                g.add(W.flat_fill(p, "#DDF6FF", 0.35 * o), W.glow_tube(p, "#E8FBFF", 0.009, closed=True, opacity=o))
            return g

        self.add(m.always_redraw(shapes))
        d.val(osq, 1.0, tsh + 0.1, 0.25)
        tq = b.w("squashed")
        d.val(ksq, 1.0, tq, 0.55, C.sine)
        sq = m.Group()
        for lon, hw in ((-41.0, 0.22), (18.0, 0.16)):
            c = C.desk_pt(LAM, lon, 70.0, 0.03)
            ytop = R_ * 1.0
            for dx in (-hw, 0.0, hw):
                sq.add(W.glow_arrow(np.array([c[0] + dx, ytop + 0.22, c[2]]), np.array([c[0] + dx, ytop + 0.03, c[2]]), VIO,
                                    radius=0.006, head=0.04, head_r=0.016))
        C.hide(sq)
        self.add(sq)
        C.fade(d, sq, 1.0, tq - 0.1, 0.2)
        d.val(hl_gt.op, 0.8, tq + 0.5, 0.3)
        self.beat("B06.1")

        # ── B06.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B06.2")
        t0 = b.t0
        d.val(hl_gt.op, 0.0, t0, 0.35)
        d.val(osq, 0.0, t0, 0.35)
        C.fade(d, sq, 0.0, t0, 0.3)
        mm = C.Morph(S, MERC, off=(-12.0, MERC_Y))
        merc = C.Earth(mm, W.world_texture(C.X["globe_tex"]), material=C.mat("paper"))
        self.add(merc.group)
        d.val(mm.off[0], 0.0, t0, 0.7, C.out_cubic)
        pin2 = (0.0, 3.8, W.DESK_Z)
        S.cam(t0, 1.0, C.sine, zoom=0.75, pin=pin2, screen=scr1)
        S.lamp(t0, 1.0, to=(0.0, 3.0, -1.9))
        f_lam = C.hide(W.glow_tube(W.on_desk(W.lambert(*C.map_frame(LAM, "").T), (0, 0), W.MAP_LIFT + 0.012),
                                   C.Q("area"), 0.03, closed=True))
        f_mer = C.hide(W.glow_tube(W.on_desk(W.mercator(*C.map_frame(MERC, "").T), (0, MERC_Y), W.MAP_LIFT + 0.012),
                                   C.Q("stretch"), 0.03, closed=True))
        self.add(f_lam, f_mer)
        ce2 = (12, -90, 0.75, 22, pin2, np.r_[scr1, 0])
        lsz, lsh, msz, msh = C.scorecard()
        place_scorecard(lsz, lsh, msz, msh, ce2)
        for x in (lsz, lsh, msz, msh):
            C.hide(x)
        C.pinned(self, lsz, lsh, msz, msh)
        tz, tp = b.w("sizes"), b.w("shapes")  # (word cues: B06.2 has no [spans] since Gate D)
        C.fade(d, f_lam, 1.0, tz, 0.3)
        C.pop(d, lsz, tz, 0.25, 1.3)
        C.pop(d, msz, tz + 0.08, 0.25, 1.3)
        C.fade(d, f_mer, 1.0, tp, 0.3)
        C.pop(d, msh, tp, 0.25, 1.3)
        C.pop(d, lsh, tp + 0.08, 0.25, 1.3)
        self.beat("B06.2")

        self.save_state(**S.state(merc_y=MERC_Y))


def on(kind, lon, lat, y0=0.0):
    return W.on_desk(W.FLAT[kind](lon, lat), (0.0, y0), W.MAP_LIFT + 0.02)


def place_scorecard(lsz, lsh, msz, msh, ce2):
    C.place_scorecard(lsz, lsh, msz, msh, ce2, MERC_Y)
