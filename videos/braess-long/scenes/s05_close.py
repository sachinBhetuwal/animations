"""S05 · Close it (B05.1-B05.3): nobody will sacrifice alone, so the city closes the shortcut; next
morning the town splits again, 20 + 45 = 65 for everyone, fifteen minutes back; Dietrich Braess, 1968.
Starts on S04's last frame (the locked Nash grid on paper). Calm camera (memory calm-camera): few,
slow moves, plain dissolves between paper and 3D.
"""

import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np
from manimgx.rendering import feed as _FEED

import common as K
import layer as LY
import paper as PP
import props as PR
import signs
import toy
from common import AMB, BLU, GRN, RED, WHT, ease, lerp
from layer import HERO, Item, Keys, fade, hero_to_paper, paper_xy, stamp
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

TOP, CUT = K.RT["top"], K.RT["cut"]
INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]
CLOSED = "#B9B2A5"
NASH = (0.5, 3.0, -0.4)


def pose(e, t, f):
    return (np.asarray(e, float), np.asarray(t, float), float(f))


def mix(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + (b[2] - a[2]) * k)


def to_paper(p, v):
    z, ox, oy = v
    return np.array([(p[0] - ox) / z, (p[1] - oy) / z, 0.0])


def narrow_sign(name, minutes):
    W, H = 83, 33
    num, unit = signs._grid(str(minutes)), signs._grid("MIN")
    nw = 2 * num.shape[1]
    x0 = (W - (nw + 4 + unit.shape[1])) // 2
    col = AMB if minutes < 36 else "#FF7A3A"
    items = [(num, col, 2, x0, 2), (unit, col, 1, x0 + nw + 4, 9)]
    icon = np.array([[c == "1" for c in row] for row in signs.CAR_ICON.split()])
    for i in range(20):
        items.append((icon, col if i < minutes // 2 else "#5E4A28", 1, 2 + 8 * (i % 10), 19 + 7 * (i // 10)))
    r = toy.ROADS[name]
    x, y, _ = r.at(r.length * 0.8)
    side = 0.75 if name == "narrow_top" else -0.75
    return signs.board((x, y + side, 1.0), 1.15, signs._lamps(W, H, tuple(items)), 82, ground=0.0, posts=1,
                       yaw=-np.pi / 2, rim=0.02, depth=0.04)


def car_glyph(color):
    return m.VGroup(m.RoundedRectangle(width=0.46, height=0.17, corner_radius=0.06).set_fill(color, 1).set_stroke(width=0),
                    m.RoundedRectangle(width=0.26, height=0.13, corner_radius=0.05).set_fill(color, 1).set_stroke(width=0).shift(m.UP * 0.12),
                    m.Dot(radius=0.05, color=color).shift(m.LEFT * 0.14 + m.DOWN * 0.1),
                    m.Dot(radius=0.05, color=color).shift(m.RIGHT * 0.14 + m.DOWN * 0.1))


def nash_grid():
    """S04's last frame: the locked grid of red 80s, the heading (in hero_s04b's screen units)."""
    g = m.VGroup()
    head = PP.T("NASH EQUILIBRIUM", INK, 40).move_to([-3.7, 3.15, 0])
    sub = PP.T("nobody gains by changing alone", "#5A544A", 26, bold=False)
    sub.move_to([-3.7 - head.width / 2 + sub.width / 2, 2.45, 0])
    g.add(head, sub)
    for i in range(20):
        r_, c_ = divmod(i, 5)
        x, y = -6.1 + c_ * 1.2, 1.25 - r_ * 1.05
        g.add(car_glyph(INK).move_to([x, y + 0.08, 0]), PP.T("80", JAM, 26).move_to([x, y - 0.3, 0]))
    x0b, x1b, y0b, y1b = -6.55, -0.75, -2.15, 1.65
    for cx, cy, sx, sy in ((x0b, y1b, 1, -1), (x1b, y1b, -1, -1), (x0b, y0b, 1, 1), (x1b, y0b, -1, 1)):
        g.add(m.VGroup(m.Line([0, 0, 0], [0.35 * sx, 0, 0]), m.Line([0, 0, 0], [0, 0.35 * sy, 0]))
              .set_stroke(INK, 3).move_to([cx + 0.175 * sx, cy + 0.175 * sy, 0]))
    return g


def title_print():
    """Braess 1968's title page, set as type on a print (our own setting; no scan is used)."""
    W, H = 7.6, 4.7
    card = m.RoundedRectangle(width=W, height=H, corner_radius=0.06).set_fill("#FFFFFF", 1).set_stroke("#D8D2C4", 1.5)
    page = m.Rectangle(width=W - 0.36, height=H - 0.36).set_fill("#FBF8F0", 1).set_stroke(width=0)
    shadow = m.RoundedRectangle(width=W, height=H, corner_radius=0.06).set_fill("#000000", 0.16).set_stroke(width=0).shift([0.1, -0.12, 0])
    journal = PP.T("1968 · vol. 12 · pp. 258–268 · English translation", "#6A6458", 20, bold=False)
    t1 = PP.T("On a", "#222222", 40)
    t2 = PP.T("Paradox", "#222222", 40)
    t3 = PP.T("of Traffic Planning", "#222222", 40)
    line1 = m.VGroup(t1, t2).arrange(m.RIGHT, buff=0.22)
    title = m.VGroup(line1, t3).arrange(m.DOWN, buff=0.16)
    by = PP.T("by D. Braess, Münster", "#3A3630", 26, bold=False)
    body = m.VGroup(*[m.Line([-3.0, 0, 0], [3.0 - 0.6 * (i % 3), 0, 0]).set_stroke("#C9C2B2", 3) for i in range(6)]).arrange(m.DOWN, buff=0.16)
    col = m.VGroup(journal, title, by, body).arrange(m.DOWN, buff=0.32)
    col.move_to(page.get_center())
    return m.VGroup(shadow, card, page, col), t2, title


def face_card():
    """Braess's photo as a print: a white-bordered portrait (Oberwolfach 2005, R. Schmid / MFO,
    CC BY-SA 2.0 de; assets/media/CREDITS.md)."""
    from PIL import Image
    src = Path(__file__).resolve().parent.parent / "assets" / "media" / "braess_oberwolfach_2005.jpg"
    im = Image.open(src).convert("RGBA").crop((190, 40, 650, 597))
    img = m.ImageMobject(np.asarray(im, dtype=np.uint8).copy())
    img.scale_to_fit_width(4.0 * 460 / 557)
    # images draw under vector shapes here, so the white border is a frame (a thick stroke), not a fill
    w0, h0 = img.width, 4.0
    shadow = m.Rectangle(width=w0 + 0.34, height=h0 + 0.34).set_fill(opacity=0).set_stroke("#000000", 14, opacity=0.14).shift([0.1, -0.12, 0])
    card = m.Rectangle(width=w0 + 0.17, height=h0 + 0.17).set_fill(opacity=0).set_stroke("#FFFFFF", 16)
    return m.VGroup(shadow, card), img


class S05Close(ks.Short3D):
    def construct(self):
        st0 = self.load_state("S04Trap")
        K.setup_camera(self)
        L = K.Lights(self)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        self.add(toy.scenery(True), K.paints(), K.sky_ring(), signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520), PR.lines_mob(1.0, 1.0))
        tr = K.Traffic.load(st0["traffic"], rate=0.95)
        tr.share = {"cut": 1.0}
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "pose": None, "segs": {}, "a_paper": None, "close_b": None}
        paper_a = Keys(1.0)
        view = Keys(NASH)
        minutes = Keys(40.0)
        warm = Keys(0.0)  # the trap rig back to the morning rig

        # ── paper: S04's end, then the 65s again ────────────────────────────────────────
        pv = PP.View()
        sheet, town = PP.sheet(w=52.0, h=17.0, cx=4.0), PP.town(x1=30.0)
        self.pin(sheet, town)
        pv.watch(sheet, town)
        items = []

        def I(mob):
            it = Item(mob)
            items.append(it)
            return it

        nums = {(n, v): I(PP.number(n, v)) for n in ("narrow_top", "narrow_bot") for v in range(20, 42, 2)}
        nums.update({(n, 45): I(PP.number(n, 45)) for n in ("express_top", "express_bot")})
        sc_line = I(PP.road_line("shortcut"))
        sc_closed = I(m.DashedVMobject(PP.road_line("shortcut", color=CLOSED), num_dashes=9))
        SC_AT = PP.P(((toy.A[0] + toy.B[0]) / 2, (toy.A[1] + toy.B[1]) / 2))
        zero_p = I(PP.T("0", SC, 38))
        ZERO_AT = PP.mid("shortcut", 0.5, (0.42, 0.12))
        bars = []
        for s_, sg in ((1.65, 1), (r_sc.length - 1.65, -1)):  # printed striped barrier marks
            x, y, yaw = r_sc.at(s_)
            nv = np.array([-np.sin(yaw), np.cos(yaw), 0.0])
            g = m.VGroup(*[m.Line(PP.P((x, y)) + nv * (0.09 * (j - 1.5)), PP.P((x, y)) + nv * (0.09 * (j - 0.5)))
                           .set_stroke(JAM if j % 2 == 0 else "#FFFFFF", 6) for j in range(4)])
            bars.append((I(g), PP.P((x, y))))
        dots = [I(m.Dot(radius=0.075, color=INK)) for _ in range(K.NSLOT)]
        leg = []
        for i, (col, text, w_) in enumerate(((NAR, "gets slower when busy (20 → 40)", 6), (EXP, "always 45", 12), (SC, "shortcut, 0", 10))):
            sw = m.Line([0, 0, 0], [0.5, 0, 0]).set_stroke(col, w_)
            leg.append(I(m.VGroup(sw, PP.T(text, INK, 26, bold=False).next_to(sw, m.RIGHT, buff=0.18))))
        LEG_AT = [np.array([1.2 + it.mob.width / 2, y, 0.0]) for it, y in zip(leg, (-3.25, -3.7, -4.15))]
        grid = I(nash_grid())
        GRID_AT = to_paper(grid.home, NASH)

        def row(parts, at, label, big=54, lab_col="#5A544A"):
            r = m.VGroup(*[PP.T(s, c, big if i == len(parts) - 1 else 46) for i, (s, c) in enumerate(parts)])
            r.arrange(m.RIGHT, buff=0.18).move_to(at)
            lab = PP.T(label, lab_col, 30, bold=False).next_to(r, m.UP, buff=0.2).align_to(r, m.LEFT)
            under = m.Line(r[-1].get_corner(m.DL) + [0, -0.12, 0], r[-1].get_corner(m.DR) + [0, -0.12, 0]).set_stroke(INK, 2.5)
            mobs = list(r) + [lab, under]
            homes_ = [hero_to_paper(x.get_center()) for x in mobs]
            return [I(x) for x in mobs], homes_, r

        top65 = row((("20", NAR), ("+", MUTED), ("45", EXP), ("=", MUTED), ("65", INK)), [4.2, 1.55, 0], "top way")
        bot65 = row((("45", EXP), ("+", MUTED), ("20", NAR), ("=", MUTED), ("65", INK)), [4.2, -0.25, 0], "bottom way")
        old80 = row((("40", MUTED), ("+", MUTED), ("0", MUTED), ("+", MUTED), ("40", MUTED), ("=", MUTED), ("80", MUTED)),
                    [4.4, -2.15, 0], "with the shortcut", lab_col=MUTED)
        r80 = old80[2]
        strike = I(m.Line(r80.get_left() + [-0.1, 0, 0], r80.get_right() + [0.1, 0, 0]).set_stroke(INK, 3))
        STRIKE_AT = hero_to_paper(r80.get_center())
        minus15 = I(PP.T("−15", SC, 44))
        M15_AT = hero_to_paper(top65[2][-1].get_center() + np.array([0.0, -0.9, 0.0]))
        # B05.3: the 1968 paper as a print on the sheet
        # images draw under every vector shape, so the photo needs clear paper: the sums and the map
        # fade away for B05.3 instead of a dim layer drawn over them
        pre_items = list(items)
        dim = I(m.Rectangle(width=0.1, height=0.1).set_fill(PP.PA["paper"], 0.0).set_stroke(width=0))
        prt, key_word, title = title_print()
        prt_it = I(prt)
        underline = I(m.Line(key_word.get_corner(m.DL) + [0, -0.07, 0], key_word.get_corner(m.DR) + [0, -0.07, 0]).set_stroke(INK, 3))
        UL_AT = key_word.get_bottom() + np.array([0.0, -0.07, 0.0])
        wash = I(m.Rectangle(width=key_word.width + 0.2, height=key_word.height + 0.16).set_fill(AMB, 0.45).set_stroke(width=0))
        WASH_AT = key_word.get_center()
        name_it = I(PP.T("Dietrich Braess", INK, 44))
        note = I(PP.T("mathematician, born 1938", "#5A544A", 26, bold=False))
        tag = I(PP.T("1968", JAM, 46))
        fc, fimg = face_card()
        face_it = I(fc)
        fimg_it = I(fimg)
        self.pin(*[it.mob for it in items])
        paper_mobs = [sheet, town] + [it.mob for it in items]

        # ── camera ────────────────────────────────────────────────────────────────────
        segs = []

        def seg(t0, fn):
            segs.append((t0, fn))

        def ease_from(key, t0, dur, goal):
            def f_(t):
                a = st["segs"].setdefault(key, st["pose"])
                g = goal(t) if callable(goal) else goal
                return mix(a, g, ease((t - t0) / dur))
            return f_

        def camera(t):
            fn = None
            for t0, f_ in segs:
                if t >= t0:
                    fn = f_
            p = fn(t) if fn else pose((-5.0, -0.6, 1.0), (-5.0, 2.0, 0.2), 38)
            st["pose"] = p
            K.place(self, *p)

        # ── per frame ───────────────────────────────────────────────────────────────────
        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            mins = float(minutes(t)[0])
            tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 20.0 / mins
            amp = 0.95 * min(1.0, max(0.0, (mins - 20) / 15))
            tr.wave = {"narrow_top": (amp, 3.2, 1.1), "narrow_bot": (amp, 3.2, 1.1)} if amp > 0.02 else {}
            if t >= E("close") - 3.0 and "shortcut" not in tr.closed:  # drivers see it closing and turn away
                tr.closed = {"shortcut"}
                tr.share = {"top": 0.5, "bot": 0.5}
            if t >= E("close"):
                tr.barrier = {"shortcut"}
                if st["close_b"] is None and not any(
                        tr.link(c) == "shortcut" and tr.local(c)[1] < r_sc.length - 1.4 for c in tr.cars):
                    st["close_b"] = t
            warp = 5.0 if E("split") - 1.0 <= t < E("drop") else 1.0
            if E("split") - 1.0 <= t and not st.get("resplit"):  # the next morning: drivers split up again
                st["resplit"] = True
                for i, c in enumerate(sorted(tr.cars, key=lambda c: c.s)):
                    r_ = K.RT[c.route]
                    if r_.link_at(c.s) == 0:
                        tr.reroute(c, "top" if i % 2 else "bot")
            if step > 0:
                tr.run(step * warp)
            covered = float(paper_a(t)[0]) > 0.999
            if not covered:
                fleet.update(tr.poses())
                kids = [memo(narrow_sign, "narrow_top", int(round(mins / 2) * 2)),
                        memo(narrow_sign, "narrow_bot", int(round(mins / 2) * 2))]
                a_open = 1 - PR.swing(t, E("close"))
                b_open = 1 - PR.swing(t, max(E("close") + 0.25, st["close_b"] or 1e9))
                lamp = E("lamps") <= t < E("b3") and int((t - E("lamps")) * 2) % 2 == 0
                kids.append(memo(PR.booms, round(a_open, 2), round(b_open, 2), bool(lamp)))
                if t < E("morning"):
                    board = K.trip_board("TRIP MINUTES", ((("80", RED),),))
                elif t < E("back65"):
                    board = K.trip_board("TRIP MINUTES", (), title_color="#5A4A2A")
                else:
                    board = K.trip_board("TRIP MINUTES", (K.sum_row(),))
                kids.append(board)
                for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
                    g = 0.2 + 0.8 * ease((t - E("split")) / 1.5) if "express" in name else 1.0
                    kids.append(memo(PR.role, name, 1.0, 0.06, round(g, 1)))
                stage.show(kids)
            w_ = float(warm(t)[0])
            e0, i0, f0 = L.base
            L.key.intensity = i0 * (0.85 + 0.15 * w_)
            L.env.intensity = e0 * (0.9 + 0.1 * w_)
            camera(t)
            if covered:
                K.place(self, (0.0, 0.0, 2.0), (0.0, 0.001, 100.0), 27)
            paper(t)
            st["last"] = t

        def paper(t):
            a = float(paper_a(t)[0])
            if st["a_paper"] != round(a, 3):
                st["a_paper"] = round(a, 3)
                fade(paper_mobs, a)
            if a < 0.005:
                return
            z, ox, oy = view(t)
            pv.set(z, (ox, oy))

            def mp(it, p, k=1.0):
                it.show(pv.to(p) if (k and p is not None) else None, z * k)

            def cp(it, p, k=1.0, base=HERO[0]):
                it.show(pv.to(p) if (k and p is not None) else None, z / base * k)

            late = t >= E("b2")  # after the handover back to paper in B05.2
            used = set()
            for c in tr.cars:
                x, y = K.RT[c.route].xy(c.s)
                if x < toy.H[0] - 0.2 or x > toy.W[0] + 0.2:
                    continue
                bump = 1.0
                if E("drivers") <= t < E("drivers") + 1.2:
                    bump += 0.5 * np.exp(-(((t - E("drivers") - 0.04 * (x + 14) - 0.1) / 0.08) ** 2))
                mp(dots[c.slot], paper_xy(c.route, c.s), bump)
                used.add(c.slot)
            for i, d in enumerate(dots):
                if i not in used:
                    d.show(None)
            mins = float(minutes(t)[0])
            for (name, v), it in nums.items():
                if "narrow" in name and v != int(round(mins / 2) * 2):
                    it.show(None)
                    continue
                n_, f_, o_ = PP.NUM_AT[name]
                mp(it, PP.mid(n_, f_, o_))
            closed = late
            mp(sc_line, SC_AT, 0 if closed else 1.0)
            mp(zero_p, ZERO_AT, 0 if closed else 1.0)
            dk = 1.0 - 0.5 * ease((t - E("less")) / 0.6)
            mp(sc_closed, SC_AT, 1.0 if closed else 0)
            if closed and st.get("dk") != round(dk, 2):
                st["dk"] = round(dk, 2)
                fade([sc_closed.mob], dk * a)
            for it, p in bars:
                mp(it, p, 1.0 if closed else 0)
            for i, it in enumerate(leg):
                mp(it, LEG_AT[i])
            cp(grid, GRID_AT, 1.0 if not late else 0, NASH[0])
            # the 65s again
            for (its, homes, _), t0_ in ((top65, E("back65")), (bot65, E("back65") + 0.2)):
                for it, h in zip(its, homes):
                    cp(it, h, stamp(t, t0_, 0.16, 0.3) if late else 0)
            its, homes, _ = old80
            for it, h in zip(its, homes):
                cp(it, h, 1.0 if late else 0)
            cp(strike, STRIKE_AT, 1.0 if t >= E("fifteen") else 0) if late else strike.show(None)
            sk = ease((t - E("fifteen")) / 0.4)
            if late and sk > 0.01:
                strike.mob.set_stroke(opacity=sk * a)
            cp(minus15, M15_AT, stamp(t, E("fifteen") + 0.4, 0.16, 0.3) if late else 0)
            # B05.3: the print of the 1968 paper
            dk_ = ease((t - E("surprised")) / 0.6)
            dim.show(None)
            if dk_ > 0.01 and st.get("dim") != round(dk_, 2):
                st["dim"] = round(dk_, 2)
                fade([town] + [it.mob for it in pre_items], 1.0 - dk_)
            if dk_ > 0.999:
                for it in pre_items:
                    it.show(None)
            if t >= E("surprised"):
                # the face card first (photo left, name lettered under it), then the paper beside it
                C = np.array([0.0, 0.45, 0.0])
                gp = 1.0 + 0.06 * ease((t - E("surprised") - 0.6) / 14.0)  # one slow push on the whole sheet
                Z = lambda q: C + (np.asarray(q, float) - C) * gp
                kf = ease((t - E("surprised")) / 0.7)
                face_it.show(Z([-4.15 - 6.0 * (1 - kf), 0.75, 0.0]), gp)
                fimg_it.show(Z([-4.15 - 6.0 * (1 - kf), 0.75, 0.0]), gp)
                ks_ = stamp(t, E("dietrich"), 0.16, 0.2)
                name_it.show(Z([-4.15, -1.95, 0.0]) if ks_ else None, 0.85 * ks_ * gp if ks_ else 0)
                ks2 = ease((t - E("german")) / 0.4)
                note.show(Z([-4.15, -2.55, 0.0]) if ks2 > 0.01 else None, 0.9 * gp)
                if ks2 > 0.01:
                    fade([note.mob], ks2)
                t_p = E("y1968") - 1.4
                if t >= t_p:
                    k = ease((t - t_p) / 0.7)
                    push = 0.98 * gp
                    at = Z([2.75 + 8.0 * (1 - k), 0.45, 0.0])
                    prt_it.show(at, push)
                    prt_it.mob.rotate(np.radians(3.0) * (1 - k) - st.get("rot", 0.0))
                    st["rot"] = np.radians(3.0) * (1 - k)
                    off = lambda q: at + np.asarray(q, float) * push
                    u = ease((t - E("slower")) / 0.6)
                    if u > 0.01:
                        underline.show(off(UL_AT), push)
                        underline.mob.set_stroke(opacity=u)
                    else:
                        underline.show(None)
                    wk = ease((t - E("paradox")) / 0.4)
                    wash.show(off(WASH_AT) if wk > 0.01 else None, push)
                    if wk > 0.01:
                        wash.mob.set_fill(opacity=0.45 * wk)
                else:
                    for it in (prt_it, underline, wash):
                        it.show(None)
                tag.show(None)
            else:
                for it in (prt_it, name_it, note, tag, underline, wash, face_it, fimg_it):
                    it.show(None)

        # ── B05.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B05.1")
        # a plain dissolve from the paper into the queue, side on; then one slow move to the shortcut's mouth
        paper_a.to(w[0] + 0.3, 1.0, 0.0)
        seg(0.0, lambda t: pose(lerp((-8.0, -4.4, 4.6), (-7.0, -3.6, 4.0), ease(t / 9.0)), (-3.0, 3.0, 0.0), 46))
        seg(w[21], ease_from("mouth", w[21], 2.4, pose((-3.1, 3.1, 0.75), (0.4, -0.4, 0.1), 44)))
        ev.update(lamps=w[19], close=w[26])
        warm.to(w[26], 2.0, 0.4)
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B05.1")

        # ── B05.2 ────────────────────────────────────────────────────────────────────
        w = self._words("B05.2")
        ev.update(morning=w[2], split=w[6], drop=w[12], back65=w[22], drivers=w[25], less=w[27], fifteen=w[34])
        warm.to(w[6], 1.5, 1.0)
        minutes.to(w[6], w[14] - w[6] + 0.6, 20.0)
        seg(w[2], lambda t: pose(lerp((-10.0, -14.0, 16.0), (-9.0, -13.0, 15.0), ease((t - w[2]) / 6.0)), (-8.0, 0.0, 0.0), 42))
        seg(w[12], lambda t: pose((-6.9, 1.55, 1.15), (-4.4, 2.75, 1.0), 30))
        paper_a.to(w[16] - 0.2, 1.0, 1.0)
        view.to(w[16] - 0.25, 0.01, HERO)
        ev["b2"] = w[16] - 0.2
        self.beat("B05.2")

        # ── B05.3 ────────────────────────────────────────────────────────────────────
        w = self._words("B05.3")
        ev.update(b3=w[0], surprised=w[3], german=w[10], dietrich=w[12], y1968=w[19], slower=w[31], paradox=w[35])
        self.beat("B05.3")
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), booms=0.0, light="morning")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
