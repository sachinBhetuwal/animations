"""S03 · Mercator's choice (B03.1–B03.4), shot plan v2: the globe unwraps into Mercator's map;
a brass ship sails one straight line and identical heading wedges stamp at every meridian; one
gold coin carried north swells (gauge 1× → 4×) and four equator coins pour into it; a
true-size Greenland swells on its way home, Africa's copy fits; the sheet curls back into the
globe and five equal coins land on it ('keep sizes honest?')."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C
import world as W

MERC = "mercator"
CREAMY = "#FFF1D6"
COIN_LON, COIN_R = 20.0, 8.0
COINS = [(39.0, la) for la in (-30.0, 0.0, 30.0, 60.0, 75.0)]  # B03.4: the globe's equal coins


def resample(p, n):
    p = np.asarray(p, float)
    seg = np.linalg.norm(np.diff(np.r_[p, p[:1]], axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    q = np.linspace(0, s[-1], n, endpoint=False)
    pp = np.r_[p, p[:1]]
    return np.stack([np.interp(q, s, pp[:, k]) for k in range(3)], -1)


class S03Mercator(ks.Short3D):
    def construct(self):
        st = self.load_state("S02Flat")
        S = C.Stage(self, st)
        d = S.d
        T = m.ValueTracker
        mo = C.Morph(S, "sphere")
        earth = C.earth(mo, opacity=st["earth_op"])
        hl_a = C.highlight(mo, "africa", C.Q("africa"))
        hl_g = C.highlight(mo, "greenland", C.Q("greenland"))
        self.add(earth.group, hl_a.group, hl_g.group)

        # S02's end: the flat stretched peel, its heated grid, the glass (0.35), the candidates
        V, F, Sk = C.peel_mesh(1.0, 1.0)
        peel = m.MeshMobject(V, F, vertex_colors=C.peel_colors(Sk), shade_in_3d=True)
        peel.set_material(C.mat("peel"))
        plate = C.glass_plate()
        for p in plate:
            p.shift([C.PEEL_C[0], C.PEEL_C[1], W.DESK_Z + 0.03])
        C.set_op(plate, st["plate_op"])
        pg = m.Group(peel, C.peel_grid(1.0, 1.0, 0.0, 1.0), plate)
        self.add(pg)
        cands = C.candidates(self, op=1.0)

        # ── B03.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B03.1")
        C.move(d, pg, pg.get_center() + np.array([-6.0, 0, 0]), b.t0, 0.7, C.sine)
        C.fade(d, pg, 0.0, b.t0 + 0.2, 0.5)
        for j, (grp, _, _) in enumerate(cands):
            C.fade(d, grp, 0.0, b.t0 + 0.05 * j, 0.3)
        d.val(earth.op, 1.0, b.t0, 0.5)
        tm = b.w("mercator")
        mo.go(d, MERC, b.t0 + 0.15, tm + 0.1 - b.t0, C.linear)
        cam1 = dict(phi=14.0, theta=-90.0, zoom=2.0, pin=C.desk_pt(MERC, -48.0, 42.0), screen=C.CORE[:2])
        S.cam(b.t0 + 0.2, tm + 0.3 - b.t0, C.sine, **cam1)
        S.lamp(b.t0, 1.4, to=C.X["lamp_to"])
        # Mercator's portrait (a lettered placeholder until the print is saved: CREDITS.md)
        card = C.portrait_card("mercator_hogenberg_1574.jpg", "Gerardus Mercator", "engraving, 1574")
        home = card.get_center().copy()
        card.shift(1.2 * m.LEFT)  # (never parked off-screen: pinned mobjects out of frame leave a dot)
        C.hide(card)
        C.pinned(self, card)
        C.move(d, card, home, tm, 0.45, C.out_cubic)
        C.fade(d, card, 1.0, tm, 0.3)
        tsa = b.w("sailors")
        C.move(d, card, home + np.array([-1.2, 0, 0]), tsa, 0.4, C.sine)
        C.fade(d, card, 0.0, tsa, 0.35)

        # the ship: sets down at Chesapeake, sails the straight line; the compass rides along
        lift = 0.016
        p0, p1 = C.desk_pt(MERC, -75.0, 38.0, lift), C.desk_pt(MERC, -5.0, 49.0, lift)
        hd = (p1 - p0) / np.linalg.norm(p1 - p0)
        heading = float(np.arctan2(hd[1], hd[0]))
        ship, sbase = C.ship_mesh(0.5)
        self.add(ship)
        u, bob, sop = T(0.0), T(0.25), T(0.0)
        self.add(u, bob, sop)
        course = C.Grow(self, [(np.linspace(p0, p1, 120), CREAMY, 0.011, 0.0)])
        nrm = np.array([-hd[1], hd[0], 0.0])
        th = np.linspace(0, 2 * np.pi, 49)
        rose0 = m.Group(W.glow_tube(np.c_[0.13 * np.cos(th), 0.13 * np.sin(th), 0 * th], CREAMY, 0.006, closed=True),
                        W.glow_arrow([0, -0.1, 0], [0, 0.17, 0], C.Q("lie"), radius=0.008, head=0.06, head_r=0.025),
                        W.glow_arrow(-0.08 * hd, 0.17 * hd, C.Q("area"), radius=0.008, head=0.06, head_r=0.025))
        rbase = [x.points.copy() for x in rose0.get_family() if isinstance(x, m.MeshMobject)]
        rparts = [x for x in rose0.get_family() if isinstance(x, m.MeshMobject)]
        self.add(rose0)
        C.hide(rose0, ship)
        sk = {}

        def ride():
            key = (round(u.get_value(), 5), round(bob.get_value(), 5), round(sop.get_value(), 4))
            if key == sk.get("k"):
                return
            sk["k"] = key
            pos = p0 + (p1 - p0) * key[0]
            C.place_ship(ship, sbase, pos, heading, key[1])
            for mob, b0 in zip(rparts, rbase):
                mob.points = b0 + pos - 0.32 * nrm + [0, 0, 0.004]
            C.set_op(ship, key[2])
            C.set_op(rose0, key[2])

        d.after.append(ride)
        d.val(sop, 1.0, tsa - 0.1, 0.2)
        d.val(bob, 0.0, tsa - 0.1, 0.4, C.out_back)
        tl = b.w("a straight")
        th_ = b.we("heading")
        dur = th_ - tl + 0.1
        d.val(u, 1.0, tl, dur, C.linear)
        d.val(course.g[0], 1.0, tl, dur, C.linear)
        S.cam(tl, dur, C.linear, pin=C.desk_pt(MERC, -28.0, 46.0))
        S.lamp(tl, dur, to=tuple(C.desk_pt(MERC, -30.0, 45.0)))
        # identical heading wedges at every meridian the ship crosses
        items = []
        for L in (-60.0, -45.0, -30.0, -15.0):
            q = p0 + (p1 - p0) * ((L + 75.0) / 70.0)
            ang = np.linspace(np.pi / 2, heading, 24)
            arc = q + 0.22 * np.c_[np.cos(ang), np.sin(ang), 0 * ang]
            items.append((np.linspace(q, q + [0, 0.34, 0], 12), CREAMY, 0.009, 0.0))
            items.append((arc, C.Q("area"), 0.015, 0.0))
        wedges = C.Grow(self, items)
        for k, L in enumerate((-60.0, -45.0, -30.0, -15.0)):
            tk = tl + dur * (L + 75.0) / 70.0
            d.val(wedges.g[2 * k], 1.0, tk, 0.15)
            d.val(wedges.g[2 * k + 1], 1.0, tk + 0.05, 0.2)
        ce = (14, -90, 2.0, 22, C.desk_pt(MERC, -28.0, 46.0), np.r_[C.CORE[:2], 0])
        hl = C.tag("one heading", C.Q("area"), 44).move_to(C.proj(C.desk_pt(MERC, -38.0, 62.0), *ce))
        C.hide(hl)
        C.pinned(self, hl)
        C.pop(d, hl, b.w("compass"), 0.3, 1.3)
        self.beat("B03.1")

        # ── B03.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B03.2")
        for x in (ship, rose0, hl):
            C.fade(d, x, 0.0, b.t0, 0.35)
        d.val(sop, 0.0, b.t0, 0.35)
        d.val(course.op, 0.0, b.t0, 0.35)
        d.val(wedges.op, 0.0, b.t0, 0.35)
        lat, cop = T(0.0), T(0.0)
        self.add(lat, cop)

        def coin_pts(la):
            return W.outline_points(W.small_circle((COIN_LON, la), COIN_R, 120), MERC, lift=0.02)

        def coin():
            o = cop.get_value()
            p = coin_pts(lat.get_value())
            return m.Group(W.flat_fill(p, C.Q("area"), 0.8 * o), W.glow_tube(p, "#FFF6C8", 0.014, closed=True, opacity=o))

        coin_m = m.always_redraw(coin)
        self.add(coin_m)
        S.cam(b.t0, 0.8, C.sine, zoom=2.2, pin=C.desk_pt(MERC, COIN_LON, 0.0), screen=C.CORE[:2] + [0.0, -0.1])
        S.lamp(b.t0, 0.8, to=tuple(C.desk_pt(MERC, COIN_LON, 20.0)))
        d.val(cop, 1.0, b.t0 + 0.2, 0.25)
        tland, tfour = b.w("the land"), b.w("four")
        d.val(lat, 60.0, tland, tfour - tland, C.linear)
        d.fn(tland, tfour - tland, lambda a: [tr.set_value(v) for tr, v in zip(S.pin, C.desk_pt(MERC, COIN_LON, lat.get_value()))],
             C.linear)
        S.cam(tland, tfour - tland, C.linear, zoom=1.8)
        # trail stamps (left where the coin passed)
        trail = []
        for k, la in enumerate((15.0, 30.0, 45.0)):
            p = coin_pts(la)
            g = m.Group(W.flat_fill(p, C.Q("area"), 0.22), W.glow_tube(p, "#FFF6C8", 0.008, closed=True, opacity=0.55))
            C.hide(g)
            self.add(g)
            trail.append(g)
            C.fade(d, g, 1.0, tland + (tfour - tland) * la / 60.0, 0.15)
        # the gauge: area factor sec² φ, lettered beside the coin
        gl = [0.0, 17.5, 28.7, 37.8, 45.0, 52.5, 60.0]
        gt = dict(zip(gl, ["1.0×", "1.1×", "1.3×", "1.6×", "2×", "2.7×", "4×"]))
        gpos = np.r_[C.CORE[:2] + [1.55, 0.95], 0.0]

        def gmake(v):
            return C.tag(gt[v], C.Q("lie") if v >= 60 else "#F3E6CF", 66 if v >= 60 else 56)

        gauge = C.Ticker(self, d, gl, gmake, lambda t: t.move_to(gpos))
        gword = C.tag("area", "#F3E6CF", 30)
        gword.next_to(gauge.mobs[0], m.DOWN, buff=0.06)
        C.hide(gword)
        C.pinned(self, gword)
        d.val(lat, 0.0, tland - 0.01, 0.005)
        d.fn(tland - 0.05, 0.01, lambda a: gauge.v.set_value(lat.get_value() if a < 1 else 0.0), C.linear)
        C.fade(d, gword, 1.0, tland, 0.2)
        d.fn(tland, tfour - tland + 0.05, lambda a: gauge.v.set_value(lat.get_value()), C.linear)
        # four equator coins pour into the 60° coin, one quadrant each (same area, 4×)
        big = resample(coin_pts(60.0), 160)
        cB = big.mean(0)
        ang = np.arctan2(big[:, 1] - cB[1], big[:, 0] - cB[0])
        small = resample(coin_pts(0.0), 160)
        small = small - small.mean(0)
        r0 = float(np.abs(small[:, 0]).max())
        quads, starts = [], []
        for q in range(4):
            a0 = np.pi / 2 * q - np.pi
            sel = ((ang - a0) % (2 * np.pi)) < np.pi / 2
            arc = big[sel]
            arc = arc[np.argsort((np.arctan2(arc[:, 1] - cB[1], arc[:, 0] - cB[0]) - a0) % (2 * np.pi))]
            poly = np.r_[[cB], arc]
            quads.append(resample(poly, 160))
            starts.append(cB + [(-1.5 + q) * 2.15 * r0, 2.0 * r0 * 2.6, 0.01] + small)
        qk = [T(0.0) for _ in range(4)]
        qo = [T(0.0) for _ in range(4)]
        self.add(*qk, *qo)
        qcol = ["#FFE27A", "#F7D560", "#FFE9A0", "#F2C84B"]

        def pour():
            g = m.Group()
            for q in range(4):
                k, o = qk[q].get_value(), qo[q].get_value()
                st_ = starts[q]
                mid = st_ + 0  # (no extra lift on the desk)
                pts = (1 - k) * mid + k * (quads[q] + [0, 0, 0.012])
                g.add(W.flat_fill(pts, qcol[q], 0.95 * o), W.glow_tube(pts, "#FFF6C8", 0.008, closed=True, opacity=o))
            return g

        self.add(m.always_redraw(pour))
        for q in range(4):
            tq = tfour + 0.12 * q
            d.val(qo[q], 1.0, tq - 0.05, 0.12)
            d.val(qk[q], 1.0, tq + 0.18, 0.35, C.smooth)
        d.val(cop, 0.35, tfour + 0.3, 0.3)  # the big coin's own fill steps back under the quarters
        # the 60° parallel, lettered
        tsx = b.w("sixty")
        par = C.Grow(self, [(np.linspace(C.desk_pt(MERC, -60.0, 60.0, 0.02), C.desk_pt(MERC, 100.0, 60.0, 0.02), 80),
                             "#F3E6CF", 0.01, 0.0)])
        par.draw(d, tsx, 0.5, ease=C.linear)
        ce2 = (14, -90, 1.8, 22, C.desk_pt(MERC, COIN_LON, 60.0), np.r_[C.CORE[:2] + [0.0, -0.1], 0])
        l60 = C.tag("60° N", "#F3E6CF", 44).move_to(C.proj(C.desk_pt(MERC, -18.0, 64.5), *ce2))
        C.hide(l60)
        C.pinned(self, l60)
        C.fade(d, l60, 1.0, tsx + 0.1, 0.3)
        self.beat("B03.2")

        # ── B03.3 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B03.3")
        d.val(cop, 0.0, b.t0, 0.3)
        for q in range(4):
            d.val(qo[q], 0.0, b.t0, 0.3)
        for g in trail + [gword, l60]:
            C.fade(d, g, 0.0, b.t0, 0.3)
        d.val(gauge.op, 0.0, b.t0, 0.3)
        d.val(par.op, 0.0, b.t0, 0.3)
        S.cam(b.t0, 0.7, C.sine, zoom=1.45, pin=C.desk_pt(MERC, -14.0, 40.0), screen=C.CORE[:2] + [0.0, -0.1])
        S.lamp(b.t0, 0.8, to=C.X["lamp_to"])
        # a true-size Greenland slides from the equator up to its home, swelling on the way
        gc = C.Copies(self, 1, MERC, lift=0.05, radius=0.01, dst=[(-28.0, 2.0)])
        tg = b.w("greenland")
        d.val(gc.op[0], 1.0, tg - 0.25, 0.2)
        gc.go(d, 0, W.GREENLAND_C, tg, 0.95, C.sine)
        d.val(hl_g.op, 1.0, tg + 0.9, 0.2)
        d.val(gc.op[0], 0.0, tg + 1.0, 0.25)
        glow_g = C.hide(C.coast_glow(MERC, W.is_greenland, "#DDF6FF", radius=0.01))
        glow_a = C.hide(C.coast_glow(MERC, W.is_africa, "#FFD2A6", radius=0.01))
        self.add(glow_g, glow_a)
        C.pulse(d, glow_g, tg + 0.9, 0.45, lo=0.0, hi=1.0)
        # Africa: its true-size copy drops onto it from the north and fits
        ta, tdn = b.w("africa"), b.w("doesnt")
        ac = C.Copies(self, 1, MERC, pred=lambda p: p.get("CONTINENT") == "Africa" and p.get("ADM0_A3") != "MDG",
                      src=(17.0, 2.0), fill=0.0, edge="#FFF1D6", radius=0.009, lift=0.06, dst=[(17.0, 14.0)])
        d.val(hl_a.op, 0.7, ta, 0.3)
        d.val(ac.op[0], 1.0, ta, 0.2)
        ac.go(d, 0, (17.0, 2.0), ta + 0.1, tdn - ta - 0.1, C.sine)
        d.val(hl_a.op, 1.0, tdn, 0.15)
        C.pulse(d, glow_a, tdn, 0.45, lo=0.0, hi=1.0)
        d.val(ac.op[0], 0.0, tdn + 0.25, 0.3)
        self.beat("B03.3")

        # ── B03.4 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B03.4")
        th = b.w("honest")
        d.val(hl_a.op, 0.0, b.t0, 0.3)
        d.val(hl_g.op, 0.0, b.t0, 0.3)
        mo.go(d, "sphere", b.t0 + 0.1, 1.5, C.linear)
        S.cam(b.t0 + 0.4, 1.4, C.sine, phi=72.0, theta=-66.0, zoom=2.0, pin=(0.0, 0.0, 0.05), screen=C.CORE[:2])
        discs = [C.Disc(mo, c, 6.0, lift=0.35) for c in COINS]
        for x in discs:
            self.add(x.group)
        tk = b.w("keep")
        for j, x in enumerate(discs):
            d.val(x.op, 1.0, tk + 0.08 * j, 0.15)
            d.val(x.lift, 0.008, tk + 0.08 * j, 0.3, C.out_back)
        ring = C.hide(C.equator_ring())
        self.add(ring)
        C.fade(d, ring, 1.0, th, 0.4)
        for x in discs:
            d.fn(th + 0.1, 0.4, lambda a, x=x: x.op.set_value(1 - 0.5 * C.bump(a)), C.linear)
        S.drift = 0.0
        d.at(th, lambda: setattr(S, "drift", 0.03))
        self.beat("B03.4")

        self.save_state(**S.state(drift=0.03, coins=1.0))
