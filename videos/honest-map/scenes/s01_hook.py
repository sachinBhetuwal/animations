"""S01 · Hook (B01.1–B01.3), shot plan v2: the vote is COUNTED (165 studs light as the tally
rolls), Mercator's Greenland is laid over Africa (looks the same), shrinks to true size and 14
true-size copies fill Africa; they fly home and merge into one huge Greenland; red ink rings
mark the whole map wrong.

Frame 0 continues B07.3's last frame (the loop): the sheet finishes its morph from 60 %
Equal Earth → Mercator with the headline strip on screen. Flat maps are seen top-down.
"""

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
HEMI = C.desk_pt(MERC, -24.0, -14.0)  # the assembly lies on the South Atlantic
START = dict(phi=16 * C.DEG, theta=-90 * C.DEG, zoom=2.4, focal_distance=22.0,
             pin=list(HEMI + [-0.2, 0.25, 0.0]), screen=list(C.CORE[:2] + [0.0, -0.35]))


class S01Hook(ks.Short3D):
    def construct(self):
        S = C.Stage(self, START)
        d = S.d
        mo = C.Morph(S, "equal_earth", MERC, 0.6)  # the loop: B07.3 ends 60 % of the way back
        earth = C.earth(mo)
        north = C.mask_layer(mo, C.NORTH, C.Q("lie"), "north_lie")
        hl_a = C.highlight(mo, "africa", C.Q("africa"))
        hl_g = C.highlight(mo, "greenland", C.Q("greenland"))
        self.add(earth.group, north.group, hl_a.group, hl_g.group)
        glow_a = C.hide(C.coast_glow(MERC, W.is_africa, "#FFD2A6", radius=0.01))
        glow_g = C.hide(C.coast_glow(MERC, W.is_greenland, "#DDF6FF", radius=0.01))
        self.add(glow_a, glow_g)
        d.val(mo.s, 1.0, 0.0, 0.35, C.out_cubic)

        # the assembly: 165 brass studs on the map (our own abstract graphic)
        hemi = C.Hemicycle(self, d, HEMI[:2], W.DESK_Z + W.MAP_LIFT + 0.006)
        hemi.op.set_value(0.0)  # (S07's last frame has no studs: they fade in over the first 0.3 s)
        d.val(hemi.op, 1.0, 0.0, 0.3)

        # overlays: headline strip (on at frame 0, as S07 ends) + tally under it
        strip = C.headline_strip()
        votes, (n164, dash, n1, la, lb, rule) = C.vote_counter()
        votes.scale(0.62).next_to(strip, m.DOWN, buff=0.25).align_to(strip, m.LEFT)
        C.hide(votes)
        C.pinned(self, strip, votes)
        serif = C.X["lettering"]["font"]
        big = C.LOOK.type_scale["vote"]

        def num(v):
            t = m.Text(str(v), font=serif, weight=m.BOLD, font_size=big, color=C.Q("area"))
            t.set_stroke("#05070D", width=5, opacity=0.45, background=True)
            return t.scale(0.62)

        def at164(t):
            t.align_to(n164, m.DOWN).align_to(n164, m.RIGHT)

        tally = C.Ticker(self, d, list(range(0, 160, 4)) + [161, 163, 164], num, at164)

        # ── B01.1 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B01.1")
        S.cam(0.0, 3.9, C.linear, pin=HEMI + [0.25, 0.25, 0.0])  # frame 0 already travelling
        tu, t164, t1 = b.w("UN"), b.w("164"), b.w("1")
        C.fade(d, rule, 1.0, tu, 0.3)
        C.fade(d, dash, 1.0, tu, 0.3)
        d.val(tally.v, 164, tu, t164 - tu + 0.05, C.linear)
        d.val(hemi.lit, 164, tu, t164 - tu + 0.05, C.linear)
        C.fade(d, la, 1.0, t164, 0.3)
        S.cam(t164, 0.25, C.bump, zoom=2.4 * 1.02)  # a 2 % bump on the landing number
        S.cam(t164 + 0.25, 0.01, zoom=2.4)
        C.pop(d, n1, t1, 0.22, 1.3)
        C.fade(d, lb, 1.0, t1 + 0.1, 0.3)
        d.val(hemi.red, 1.0, t1, 0.15)
        ts = b.w("stop")
        d.val(hemi.sink, 0.06, ts, 0.5)
        d.val(hemi.op, 0.0, ts + 0.15, 0.45)
        ta = b.w("africa")
        S.cam(ts, ta - ts + 0.6, C.sine, zoom=1.5, pin=C.desk_pt(MERC, 8.0, 28.0), screen=C.CORE[:2] + [0.0, -0.4])
        d.val(hl_a.op, 1.0, ta, 0.4)
        C.fade(d, glow_a, 0.9, ta, 0.5)
        tsm = b.w("small")
        d.val(north.op, 0.45, tsm - 0.05, 0.25)
        d.val(north.op, 0.25, tsm + 0.35, 0.4)
        self.beat("B01.1")

        # ── B01.2 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B01.2")
        C.move(d, strip, strip.get_center() + [0, C.STRIP_OFF, 0], b.t0, 0.35, C.sine)
        C.fade(d, strip, 0.0, b.t0 + 0.3, 0.05)  # (pinned mobjects out of frame leave a dot)
        C.fade(d, votes, 0.0, b.t0, 0.25)
        d.val(tally.op, 0.0, b.t0, 0.25)
        d.val(north.op, 0.0, b.t0, 0.4)
        # the cartouche: lettered on the map's corner of the frame
        cart = C.tag("MERCATOR · 1569", "#EFE3C4", 44)
        x0, y0, x1, y1 = C.layout.TOP.units
        cart.move_to([x0 + cart.width / 2 + 0.1, (y0 + y1) / 2, 0])
        C.hide(cart)
        C.pinned(self, cart)
        tm = b.w("mercator")
        C.pop(d, cart, tm, 0.2, 1.15)
        tg = b.w("greenland")
        S.cam(tg - 0.75, 0.8, C.sine, zoom=1.9, pin=C.desk_pt(MERC, -40.0, 66.0), screen=C.CORE[:2] + [0.0, 0.3])
        d.val(hl_g.op, 1.0, tg, 0.3)
        C.fade(d, glow_g, 0.9, tg, 0.3)
        d.val(hl_a.op, 0.55, tg, 0.3)

        # copies: copy 0 = Mercator's own Greenland (big = 1), laid over Africa; then true size
        pack = C.africa_pack(14)
        k0 = int(np.argmin([np.hypot(p[0] - 20, p[1] - 6) for p in pack]))
        order = [k0] + [k for k in range(14) if k != k0]
        cps = C.Copies(self, 14, MERC, lift=0.05, radius=0.01, fill=0.85)
        cps.big[0].set_value(1.0)
        tl, tA = b.w("looks"), b.w("africa")
        d.val(cps.op[0], 1.0, tl - 0.1, 0.25)
        cps.go(d, 0, pack[k0], tl + 0.1, tA - tl, C.smooth)
        S.cam(tl + 0.1, tA - tl + 0.1, C.sine, zoom=1.7, pin=C.desk_pt(MERC, 16.0, 6.0), screen=C.CORE[:2] + [0.0, -0.1])
        d.val(hl_a.op, 1.0, tA, 0.25)
        C.pulse(d, glow_a, tA + 0.15, 0.45, hi=1.0)
        C.pulse(d, glow_g, tA + 0.15, 0.45, hi=1.0)
        tf = b.w("fourteen")
        # the held beat before the reveal: keep closing in, and light Africa as it is named again
        S.cam(tA + 0.2, tf - tA - 0.2, C.linear, zoom=1.82)
        C.pulse(d, glow_a, b.w("africa", 1), 0.5, hi=1.0)
        d.val(cps.big[0], 0.0, tf, 0.3, C.out_cubic)  # the visible shrink to true size
        S.cam(tf, 1.2, C.sine, zoom=2.0, pin=C.desk_pt(MERC, 18.0, 2.0))
        tfirst = tf + 0.35
        for j, k in enumerate(order[1:]):
            tj = tfirst + 0.065 * j
            cps.lon[j + 1].set_value(pack[k][0])
            cps.lat[j + 1].set_value(pack[k][1] + 7.0)
            d.val(cps.op[j + 1], 1.0, tj, 0.1)
            d.val(cps.lat[j + 1], pack[k][1], tj, 0.22, C.out_cubic)
        # the count, lettered at Africa's right
        cam_end = (16, -90, 2.0, 22, C.desk_pt(MERC, 18.0, 2.0), np.r_[C.CORE[:2] + [0.0, -0.1], 0.0])
        cpos = C.proj(C.desk_pt(MERC, 74.0, 10.0), *cam_end)
        # QA: keep the count + word clear of the button rail (shift both together)
        probe = C.tag("Greenlands", C.Q("greenland"), 34).next_to(C.tag("14", C.Q("greenland"), 76).move_to(cpos), m.DOWN, buff=0.05)
        x_was = probe.get_center()[0]
        cpos = cpos + np.array([C.keep_safe(probe).get_center()[0] - x_was, 0, 0])

        def cnum(v):
            return C.tag(str(v), C.Q("greenland"), 76)

        count = C.Ticker(self, d, range(1, 15), cnum, lambda t: t.move_to(cpos))
        word = C.tag("Greenlands", C.Q("greenland"), 34).next_to(count.mobs[-1], m.DOWN, buff=0.05)
        C.hide(word)
        C.pinned(self, word)
        d.val(count.v, 1, tf + 0.3, 0.01)
        d.val(count.v, 14, tfirst, 0.065 * 13 + 0.1, C.linear)
        C.fade(d, word, 1.0, tf + 0.3, 0.2)
        self.beat("B01.2")

        # ── B01.3 ─────────────────────────────────────────────────────────────────────
        b = C.Beat(self, "B01.3")
        C.fade(d, cart, 0.0, b.t0, 0.3)
        # the 14 fly home up the Atlantic, growing as they go, and merge into one huge Greenland
        for j in range(14):
            cps.go(d, j, W.GREENLAND_C, b.t0 + 0.05 + 0.035 * j, 0.75, C.smooth)
            d.val(cps.op[j], 0.0, b.t0 + 0.75 + 0.035 * j, 0.12)
        d.val(count.v, 0, b.t0, 0.01)
        C.fade(d, word, 0.0, b.t0, 0.2)
        S.cam(b.t0 + 0.05, 0.75, C.sine, zoom=1.7, pin=C.desk_pt(MERC, -20.0, 50.0), screen=C.CORE[:2] + [0.0, 0.0])
        C.pulse(d, glow_g, b.t0 + 0.8, 0.4, hi=1.0)
        tmost = b.w("most")
        WHOLE = np.r_[0.0, C.CORE[1]]
        cam_end = (16, -90, 1.02, 22, C.desk_pt(MERC, 15.0, 6.0), np.r_[WHOLE, 0.0])
        S.cam(tmost, 0.7, C.sine, zoom=1.02, pin=C.desk_pt(MERC, 15.0, 6.0), screen=WHOLE)
        S.cam(tmost + 0.7, b.end + b.hold - tmost - 0.7, C.linear, zoom=1.06)
        # red ink rings: the swollen giants
        z = W.DESK_Z + W.MAP_LIFT + 0.03

        def ring(lon, lat, rx, ry, seed):
            x, y = W.mercator(lon, lat)
            return C.wobble_ring(float(x), float(y), rx, ry, z, seed)

        items = [(ring(-42, 73, 0.62, 0.72, 1), C.Q("lie"), 0.03, False),
                 (ring(-98, 62, 0.85, 0.85, 2), C.Q("lie"), 0.03, False),
                 (ring(100, 64, 1.75, 0.8, 3), C.Q("lie"), 0.03, False),
                 (ring(15, -79, 3.5, 0.42, 4), C.Q("lie"), 0.03, False)]
        inks = C.Grow(self, items)
        tw = b.w("this")
        inks.draw(d, tw - 0.15, 0.22, stagger=0.11, ease=C.linear)
        lab = C.tag("this wrong?", C.Q("lie"), 58)
        lab.move_to(C.proj(C.desk_pt(MERC, -40.0, -22.0), *cam_end))
        C.hide(lab)
        C.pinned(self, lab)
        C.pop(d, lab, tw, 0.3, 1.4)
        tz = b.end + b.hold
        C.fade(d, lab, 0.0, tz - 0.35, 0.3)
        d.val(inks.op, 0.0, tz - 0.35, 0.3)
        C.fade(d, glow_a, 0.0, tz - 0.3, 0.25)
        C.fade(d, glow_g, 0.0, tz - 0.3, 0.25)
        self.beat("B01.3")

        self.save_state(**S.state(morph="mercator", hl_a=1.0, hl_g=1.0))
