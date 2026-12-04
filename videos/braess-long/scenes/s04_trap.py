"""S04 · Who goes first? (B04.1-B04.4): stuck in the queue beside the empty highway; you alone go
back: 40 + 45 = 85; so you return, and so does everyone; the Nash equilibrium (the approved
hero_s04b grid). Starts on S03's last frame (the jammed town in golden light).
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
from common import AMB, RED, WHT, ease, lerp
from layer import HERO, Item, Keys, fade, hero_to_paper, paper_xy, stamp
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

VD = Path(__file__).resolve().parents[1]
TOP, CUT = K.RT["top"], K.RT["cut"]
N0, N1 = TOP.starts[1] + K.APPROACH, TOP.ends[1] - K.APPROACH
TD = (np.array([0.0, -0.01, 50.0]), np.array([0.0, 0.0, 0.0]), 27.0)
INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]
NASH = (0.5, 3.0, -0.4)  # the paper view of hero_s04b: small map right, the drivers' grid left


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


def ribbon_on(route, a, b, width, color):
    return PR.ribbon(K.RT[route].P, a, b, width, color)


def car_glyph(color):
    """A little inked car, as a map symbol (board/paper_map.py)."""
    return m.VGroup(m.RoundedRectangle(width=0.46, height=0.17, corner_radius=0.06).set_fill(color, 1).set_stroke(width=0),
                    m.RoundedRectangle(width=0.26, height=0.13, corner_radius=0.05).set_fill(color, 1).set_stroke(width=0).shift(m.UP * 0.12),
                    m.Dot(radius=0.05, color=color).shift(m.LEFT * 0.14 + m.DOWN * 0.1),
                    m.Dot(radius=0.05, color=color).shift(m.RIGHT * 0.14 + m.DOWN * 0.1))


class S04Trap(ks.Short3D):
    def construct(self):
        st0 = self.load_state("S03Shortcut")
        K.setup_camera(self)
        L = K.Lights(self)
        gold = m.SunLight(np.array(K.LIGHT["golden"][0], float), color=K.LIGHT["golden"][1], intensity=1.3, shadows=False)
        self.add(gold)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        self.add(toy.scenery(True), K.paints(), K.sky_ring(),
                 signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520), PR.booms(1.0, 1.0), PR.lines_mob(1.0, 1.0))
        tr = K.Traffic.load(st0["traffic"], rate=0.95)
        tr.share = {"cut": 1.0}
        tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 0.5
        tr.wave = {"narrow_top": (0.95, 3.2, 1.1), "narrow_bot": (0.95, 3.2, 1.1)}
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "pose": None, "segs": {}, "yaw": None, "a_paper": None, "tries": []}
        paper_a = Keys(0.0)
        view = Keys((1.0, 0.0, 0.0))
        trap = Keys(0.0)  # golden -> the cooler trap rig

        # S03's last camera: its saved trackers, looking at the hero target
        f, z = st0["focal_distance"], st0["zoom"]
        ph, th = st0["phi"], st0["theta"]
        tg0 = np.array([-3.0, 1.0, 0.0])
        eye0 = tg0 + f * np.array([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)])
        P0 = pose(eye0, tg0, float(np.degrees(2 * np.arctan(4.0 / (f * z)))))
        st["pose"] = P0

        # ── paper ───────────────────────────────────────────────────────────────────────
        pv = PP.View()
        sheet, town = PP.sheet(w=52.0, h=17.0, cx=4.0), PP.town(x1=30.0)
        self.pin(sheet, town)
        pv.watch(sheet, town)
        items = []

        def I(mob):
            it = Item(mob)
            items.append(it)
            return it

        nums = {(n, v): I(PP.number(n, v)) for n, v in (("narrow_top", 40), ("narrow_bot", 40), ("express_top", 45), ("express_bot", 45))}
        sc_line = I(PP.road_line("shortcut"))
        SC_AT = PP.P(((toy.A[0] + toy.B[0]) / 2, (toy.A[1] + toy.B[1]) / 2))
        zero_p = I(PP.T("0", SC, 38))
        ZERO_AT = PP.mid("shortcut", 0.5, (0.42, 0.12))
        dots = [I(m.Dot(radius=0.075, color=INK)) for _ in range(K.NSLOT)]
        you_dot = I(m.VGroup(m.Dot(radius=0.085, color="#FFFFFF").set_stroke(INK, 2.5)))
        ring40 = I(m.Circle(radius=0.42).set_stroke(INK, 2.5))
        leg = []
        for i, (col, text, w_) in enumerate(((NAR, "gets slower when busy (20 → 40)", 6), (EXP, "always 45", 12), (SC, "shortcut, 0", 10))):
            sw = m.Line([0, 0, 0], [0.5, 0, 0]).set_stroke(col, w_)
            leg.append(I(m.VGroup(sw, PP.T(text, INK, 26, bold=False).next_to(sw, m.RIGHT, buff=0.18))))
        LEG_AT = [np.array([1.2 + it.mob.width / 2, y, 0.0]) for it, y in zip(leg, (-3.25, -3.7, -4.15))]

        def row(parts, at, label, big=54, lab_col="#5A544A"):
            r = m.VGroup(*[PP.T(s, c, big if i == len(parts) - 1 else 46) for i, (s, c) in enumerate(parts)])
            r.arrange(m.RIGHT, buff=0.18).move_to(at)
            lab = PP.T(label, lab_col, 30, bold=False).next_to(r, m.UP, buff=0.2).align_to(r, m.LEFT)
            under = m.Line(r[-1].get_corner(m.DL) + [0, -0.12, 0], r[-1].get_corner(m.DR) + [0, -0.12, 0]).set_stroke(INK, 2.5)
            mobs = list(r) + [lab, under]
            homes_ = [hero_to_paper(x.get_center()) for x in mobs]  # before Item parks them off screen
            return [I(x) for x in mobs], homes_

        everyone = row((("40", NAR), ("+", MUTED), ("0", SC), ("+", MUTED), ("40", NAR), ("=", MUTED), ("80", INK)), [4.4, 1.0, 0], "everyone")
        going = row((("40", NAR), ("+", MUTED), ("45", EXP), ("=", MUTED), ("85", JAM)), [3.95, -0.9, 0], "you, going back", big=60)
        plus5 = I(PP.T("+5", JAM, 44))
        # B04.4: the hero_s04b grid, printed beside the small map
        head = I(PP.T("NASH EQUILIBRIUM", INK, 40))
        head.home = np.array([-3.7, 3.15, 0.0])
        sub = I(PP.T("nobody gains by changing alone", "#5A544A", 26, bold=False))
        SUB_HOME = np.array([-3.7 - head.mob.width / 2 + sub.mob.width / 2, 2.45, 0.0])
        cards, nums80, nums85, reds = [], [], [], []
        homes = []
        for i in range(20):
            r_, c_ = divmod(i, 5)
            x, y = -6.1 + c_ * 1.2, 1.25 - r_ * 1.05
            homes.append(np.array([x, y, 0.0]))
            cards.append(I(car_glyph(INK)))
            nums80.append(I(PP.T("80", INK, 26)))
            reds.append(I(PP.T("80", JAM, 26)))
        trier_car = I(car_glyph(JAM))
        trier_num = I(PP.T("85", JAM, 38))
        slot_mark = I(m.DashedVMobject(m.RoundedRectangle(width=0.62, height=0.32, corner_radius=0.08), num_dashes=14).set_stroke(MUTED, 1.5))
        brackets = []
        x0b, x1b, y0b, y1b = -6.55, -0.75, -2.15, 1.65
        for cx, cy, sx, sy in ((x0b, y1b, 1, -1), (x1b, y1b, -1, -1), (x0b, y0b, 1, 1), (x1b, y0b, -1, 1)):
            g = m.VGroup(m.Line([0, 0, 0], [0.35 * sx, 0, 0]), m.Line([0, 0, 0], [0, 0.35 * sy, 0])).set_stroke(INK, 3)
            it = I(g)
            it.home = np.array([cx + 0.175 * sx, cy + 0.175 * sy, 0.0])
            brackets.append(it)
        self.pin(*[it.mob for it in items])
        paper_mobs = [sheet, town] + [it.mob for it in items]
        fade(paper_mobs, 0.0)
        st["a_paper"] = 0.0

        def you():
            return next((c for c in tr.cars if c.you), None)

        def make_you(c):
            old = you()
            if old is not None and old is not c:
                old.you, old.slot = False, tr.free_slot()
            tr.make_you(c)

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

        def behind(t, back=1.5, z_=0.75, side=0.3, ahead=3.0, fov=46, look=0.0):
            """Behind your car; `look` turns the view left (radians) toward the highway."""
            c = you()
            if c is None:
                return st["pose"]
            x, y, yaw = tr.pose(c)
            if st["yaw"] is None:
                st["yaw"] = yaw
            d = (yaw - st["yaw"] + np.pi) % (2 * np.pi) - np.pi
            st["yaw"] += d * min(1.0, max(t - st["last"], 1 / 30) / 0.35)
            u = np.array([np.cos(st["yaw"]), np.sin(st["yaw"])])
            left = np.array([-u[1], u[0]])
            e = np.r_[np.array([x, y]) - back * u + side * left, z_]
            v = np.array([np.cos(st["yaw"] + look), np.sin(st["yaw"] + look)])
            tg = np.r_[np.array([x, y]) + side * left + ahead * v, 0.15]
            return pose(e, tg, fov)

        def camera(t):
            fn = None
            for t0, f_ in segs:
                if t >= t0:
                    fn = f_
            p = fn(t) if fn else P0
            st["pose"] = p
            K.place(self, *p)

        # ── per frame ───────────────────────────────────────────────────────────────────
        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            if step > 0:
                tr.run(step)
            covered = float(paper_a(t)[0]) > 0.999
            brake_all = E("losing") <= t < E("losing") + 0.9
            if not covered:
                fleet.update(tr.poses(), brake_all=brake_all)
                kids = [memo(narrow_sign, "narrow_top", 40), memo(narrow_sign, "narrow_bot", 40)]
                blink = E("losing") <= t < E("losing") + 0.9 and int((t - E("losing")) / 0.22) % 2 == 1
                kids.append(K.trip_board("TRIP MINUTES", ((("80", None if blink else RED),),)))
                for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
                    kids.append(memo(PR.role, name, 1.0, 0.06, 0.2 if "express" in name else 1.0))
                # each driver at A weighs both ways: the shortcut flicks bright, the highway dim
                if E("picking") <= t < E("losing"):
                    k = ((t - E("picking")) % 0.7) / 0.7
                    head = round(1.0 + 4.0 * ease(min(1.0, k * 1.6)), 1)
                    kids.append(memo(ribbon_on, "cut", round(CUT.starts[2] - 0.2, 1), round(CUT.starts[2] - 0.2 + head, 1), 0.2, WHT))
                    kids.append(memo(ribbon_on, "top", round(TOP.starts[2] - 0.2, 1), round(TOP.starts[2] - 0.2 + head, 1), 0.2, "#8A8F99"))
                stage.show(kids)
            g = float(trap(t)[0])
            e0, i0, f0 = L.base
            L.key.intensity, gold.intensity = i0 * 0.85 * g, 1.3 * (1 - g)
            L.env.intensity = e0 * (0.8 + 0.1 * g)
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

            def cp(it, p, k=1.0, base=HERO[0]):  # printed in a layout's screen units
                it.show(pv.to(p) if (k and p is not None) else None, z / base * k)

            used = set()
            for c in tr.cars:
                x, y = K.RT[c.route].xy(c.s)
                if x < toy.H[0] - 0.2 or x > toy.W[0] + 0.2 or c.you:
                    continue
                bump = 1.0
                if E("else") <= t < E("else") + 1.2 and tr.link(c) == "narrow_top":
                    bump += 0.6 * np.exp(-(((t - E("else") - 0.04 * (x + 14) - 0.1) / 0.08) ** 2))
                mp(dots[c.slot], paper_xy(c.route, c.s), bump)
                used.add(c.slot)
            for i, d in enumerate(dots):
                if i not in used:
                    d.show(None)
            # your dot, alone on the old top way (B04.2)
            if E("sayit") <= t < E("b3"):
                keys = [(E("sayit"), 20.2), (E("oldway"), 21.0), (E("forty"), N1 + 0.5), (E("eightyfive") - 0.2, TOP.starts[3] - 0.6)]
                ts_, ss_ = zip(*keys)
                s = float(np.interp(t, ts_, ss_))
                pulse = 1.0 + 0.5 * np.exp(-(((t - E("sayit") - 0.15) / 0.12) ** 2))
                mp(you_dot, paper_xy("top", s), pulse)
            else:
                you_dot.show(None)
            for (name, v), it in nums.items():
                n_, f_, o_ = PP.NUM_AT[name]
                mp(it, PP.mid(n_, f_, o_))
            n_, f_, o_ = PP.NUM_AT["narrow_top"]
            r_ = ease((t - E("else") - 0.3) / 0.4)
            mp(ring40, PP.mid(n_, f_, o_), r_ if (r_ > 0.01 and t < E("b3")) else 0)
            mp(sc_line, SC_AT)
            mp(zero_p, ZERO_AT)
            for i, it in enumerate(leg):
                mp(it, LEG_AT[i])
            # the sums (B04.2)
            on2 = t < E("b4")
            its, hs = everyone
            for it, h in zip(its, hs):
                cp(it, h, 1.0 if on2 else 0)
            its, hs = going
            when = [E("forty"), E("highway"), E("highway"), E("eightyfive"), E("eightyfive"), E("forty") - 0.3, E("eightyfive") + 0.25]
            for it, h, t0_ in zip(its, hs, when):
                cp(it, h, stamp(t, t0_, 0.16, 0.45 if it is its[4] else 0.3) if on2 else 0)
            cp(plus5, hs[4] + np.array([0.0, -1.3, 0.0]), stamp(t, E("worse"), 0.16, 0.3) if on2 else 0)
            # the Nash grid (B04.4), in hero_s04b's screen units
            nz = NASH[0]
            on4 = t >= E("b4")
            cp(head, to_paper(head.home, NASH), stamp(t, E("nash"), 0.2, 0.2) if on4 else 0, nz)
            cp(sub, to_paper(SUB_HOME, NASH), stamp(t, E("nash") + 0.4, 0.2, 0.0) if on4 else 0, nz)
            trying = None
            for j, (i, t0_) in enumerate(st["tries"]):
                if t0_ <= t < t0_ + 1.0:
                    trying = (i, (t - t0_) / 1.0)
            for i in range(20):
                k = stamp(t, E("nash") + 0.3 + 0.05 * i, 0.12, 0.2) if on4 else 0
                home = homes[i]
                gp, show_card = home + np.array([0.0, 0.08, 0.0]), True
                if trying is not None and trying[0] == i:
                    show_card = False
                red = t >= E("worse4") + 0.03 * i
                cp(cards[i], to_paper(gp, NASH), k if show_card else 0, nz)
                cp(nums80[i], to_paper(home + np.array([0.0, -0.3, 0.0]), NASH), k if (show_card and not red) else 0, nz)
                cp(reds[i], to_paper(home + np.array([0.0, -0.3, 0.0]), NASH), k if (show_card and red) else 0, nz)
            if trying is not None and on4:
                i, u = trying
                a_ = to_paper(homes[i] + np.array([0.0, 0.08, 0.0]), NASH)
                b_ = paper_xy("top", TOP.starts[2] + 4.5) + np.array([0.0, 0.7, 0.0])
                k_ = np.sin(np.pi * min(1.0, u * 1.15)) if u < 0.87 else 0.0
                k_ = min(1.0, 2.2 * k_)
                mid_ = (a_ + b_) / 2 + np.array([0.0, 2.2, 0.0])
                p_ = (1 - k_) ** 2 * a_ + 2 * (1 - k_) * k_ * mid_ + k_ ** 2 * b_
                cp(trier_car, p_, 1.0, nz)
                cp(trier_num, b_ + np.array([0.0, 0.95, 0.0]), 1.0 if k_ > 0.97 else 0, nz)
                cp(slot_mark, to_paper(homes[i] + np.array([0.0, 0.08, 0.0]), NASH), 1.0, nz)
            else:
                for it in (trier_car, trier_num, slot_mark):
                    it.show(None)
            for it in brackets:
                cp(it, to_paper(it.home, NASH), stamp(t, E("stable"), 0.15, 0.4) if on4 else 0, nz)

        # ── B04.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B04.1")
        cut = w[1]
        trap.to(w[0], 1.0, 1.0)
        cands = [c for c in tr.cars if tr.link(c) == "narrow_top"]
        mine = min(cands, key=lambda c: abs(c.s - (N1 - 6.0))) if cands else None
        if mine is not None:
            make_you(mine)
        lone = tr.add("top", TOP.starts[2] + 1.6, 1.9, lane=1)  # one driver still on the highway
        ev.update(goback=w[10], first=w[13])
        seg(0.0, lambda t: P0)
        # one calm shot: a little behind and left of your car, the queue ahead, the empty highway on the left;
        # a slow push, no pans (user 2026-11-30: fewer, slower camera moves)
        seg(cut, lambda t: pose(lerp((-7.2, -3.8, 4.2), (-6.6, -3.2, 3.8), ease((t - cut) / 9.0)), (-2.6, 4.2, 0.0), 46))
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B04.1")

        # ── B04.2 ────────────────────────────────────────────────────────────────────
        w = self._words("B04.2")
        b2 = w[0]
        paper_a.to(b2, 0.9, 1.0)  # a plain cross-dissolve from the street to the map (no fly-up)
        view.to(b2 + 1.2, 1.6, HERO)
        ev.update(sayit=w[0] + 0.8, oldway=w[6], **{"else": w[16]}, forty=w[22], highway=w[28], eightyfive=w[31], worse=w[38])
        self.beat("B04.2")

        # ── B04.3 ────────────────────────────────────────────────────────────────────
        w = self._words("B04.3")
        b3 = w[0]
        paper_a.to(b3, 0.9, 0.0)
        cands = [c for c in tr.cars if tr.link(c) == "narrow_top" and not c.you]
        if cands:  # the next day: you are back in the line, near A
            mine = min(cands, key=lambda c: abs(c.s - (N1 - 0.9)))
            make_you(mine)
        ev.update(b3=b3, picking=w[23], losing=w[30])
        seg(b3, lambda t: behind(t, back=2.6, z_=1.6, side=-0.65, ahead=3.5, fov=48))
        seg(w[16], ease_from("crane3", w[16], 3.2,
                             lambda t: pose(lerp((-6.0, -18.0, 14.0), (-3.0, -18.5, 14.0), min(1.0, max(0.0, t - w[16] - 3.2) / 8.0)),
                                            (-4.0, 1.0, 0.0), 44)))
        self.beat("B04.3")

        # ── B04.4 ────────────────────────────────────────────────────────────────────
        w = self._words("B04.4")
        b4 = w[0]
        paper_a.to(b4, 0.9, 1.0)
        view.to(b4 + 1.0, 1.6, NASH)
        tries, t_ = [], w[6]
        for i in (4, 12, 7, 17, 1, 9, 14):
            if t_ + 1.0 > w[20]:
                break
            tries.append((i, t_))
            t_ += 1.1
        st["tries"] = tries
        ev.update(b4=b4, nash=w[4], stable=w[20], worse4=w[24])
        self.beat("B04.4")
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), booms=1.0, light="trap")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
