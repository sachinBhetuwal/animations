"""S08 · How far does it go? (B08.1-B08.3): not every new road is a trap (a third way of its own
spreads the cars; a link between the narrow streets funnels them); not induced demand (same drivers,
same trips, all slower); and the limit: for roads like ours, never more than a third slower than the
best plan, and our town at 80 instead of 65 was most of the way there.
Starts on S07's last frame (the three city networks). Calm camera (memory calm-camera).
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
import s05_close as S5
import s06_springs as S6
import s07_cities as S7
import signs
import toy
from common import AMB, RED, WHT, ease, lerp
from layer import HERO, Item, Keys, fade, stamp
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]
GOLD = "#D9A520"
pl = S6.pl


def pose(e, t, f):
    return (np.asarray(e, float), np.asarray(t, float), float(f))


# ── B08.1: two plans for our town ────────────────────────────────────────────────────────────
MS = 0.62
MAP_C = {"L": np.array([-3.7, -0.45]), "R": np.array([3.7, -0.45])}
THIRD = np.array([toy.H, (-14.0, 11.0), (17.0, 11.0), (17.0, -2.0), toy.W], float)  # a third way round the top


def mxy(side, xy):
    """A world point on one of the two plan maps."""
    return PP.P(xy)[:2] * MS + MAP_C[side]


def plan_map(side):
    g = m.VGroup()
    for n in ("narrow_top", "express_top", "express_bot", "narrow_bot"):
        v = PP.road_line(n)
        v.apply_function(lambda p, s=side: np.r_[mxy(s, np.asarray(p[:2]) / PP.K), 0.0])
        v.set_stroke(width=v.get_stroke_width() * 0.75)
        g.add(v)
    for p in (toy.H, toy.W):
        g.add(m.Dot([*mxy(side, p), 0], radius=0.09, color=INK))
    for p in (toy.A, toy.B):
        g.add(m.Dot([*mxy(side, p), 0], radius=0.055, color=INK))
    g.add(PP.T("home", INK, 24).next_to([*mxy(side, toy.H), 0], m.DOWN, buff=0.12))
    g.add(PP.T("work", INK, 24).next_to([*mxy(side, toy.W), 0], m.DOWN, buff=0.12))
    return g


def route_pts(side, name):
    if name == "third":
        P = S6.fillet(THIRD, 1.5)
    else:
        r = K.RT[name]
        s0, s1 = S6.route_span(name)
        keep = (r.s >= s0) & (r.s <= s1)
        P = r.P[keep][::4]
    return np.array([mxy(side, p) for p in P])


def flow(side, names, n, t, speed, a, r=0.055):
    out = []
    per = [n // len(names) + (1 if i < n % len(names) else 0) for i in range(len(names))]
    for name, k in zip(names, per):
        pts = route_pts(side, name)
        out += S7.run_dots(pts, k, t, speed, a, phase=0.3 * len(name), r=r, color=INK)
    return out


# ── B08.2: lanes filling up (a paper sketch) ─────────────────────────────────────────────────
def induced(t, v, a, t0):
    """A road seen from above: two lanes of light traffic; a third lane draws in; houses pop up
    beyond it; the new cars fill all three lanes again."""
    out = []
    y0, x0, x1 = -0.6, -6.4, 6.4
    lanes = 2 + v["lane"]
    w = 0.55
    top = y0 + w * lanes
    out.append(m.Rectangle(width=x1 - x0, height=w * lanes).move_to([0, y0 + w * lanes / 2, 0])
               .set_fill("#8C8883", a * 0.35).set_stroke(INK, 3, a))
    for k in range(1, int(np.ceil(lanes))):
        yy = y0 + w * k
        out.append(m.DashedLine([x0, yy, 0], [x0 + (x1 - x0) * (min(1.0, lanes - k) if k >= 2 else 1.0), yy, 0], dash_length=0.25)
                   .set_stroke("#FFFFFF", 3, a))
    # houses beyond the road, popping up
    for j in range(8):
        hk = min(1.0, max(0.0, v["houses"] * 8 - j))
        if hk <= 0:
            continue
        s = ease(hk) * (1 + 0.15 * np.sin(np.pi * hk))
        cx, cy = -5.4 + j * 1.55, top + 1.0
        body = m.Rectangle(width=0.7 * s, height=0.5 * s).move_to([cx, cy - 0.05, 0])
        roof = m.Polygon([cx - 0.45 * s, cy + 0.2 * s, 0], [cx + 0.45 * s, cy + 0.2 * s, 0], [cx, cy + 0.6 * s, 0])
        out.append(body.set_fill(["#F2C14E", "#7FB2DA", "#E58A5E", "#9BCB7A"][j % 4], a).set_stroke(INK, 2, a))
        out.append(roof.set_fill(JAM, a).set_stroke(INK, 2, a))
        if v["houses"] > 0.99:  # a driveway down to the road
            out.append(pl([[cx, cy - 0.3], [cx, top]], MUTED, 2, a * 0.7))
    # cars: light, then the jam comes back
    jam = v["jam"]
    n_lane = int(5 + 9 * jam)
    for k in range(int(np.floor(lanes + 0.01))):
        yy = y0 + w * (k + 0.5)
        sp = 1.4 * (1 - 0.85 * jam) * (1 if k % 2 else -1)
        L = x1 - x0 - 0.6
        for j in range(n_lane):
            x = x0 + 0.3 + ((t - t0) * sp + j * L / n_lane + 0.37 * k) % L
            out.append(m.RoundedRectangle(width=0.42, height=0.24, corner_radius=0.06).move_to([x, yy, 0])
                       .set_fill(["#FFFFFF", "#F2C14E", "#C94F3D", "#3E7BD8"][(j + k) % 4], a)
                       .set_stroke(INK, 1.5, a))
            if jam > 0.6 and j % 2 == 0:
                out.append(m.Dot([x - 0.21 * np.sign(sp), yy, 0], radius=0.045, color=RED).set_opacity(a * (jam - 0.6) / 0.4))
    return out


# ── B08.3: the limit bar ─────────────────────────────────────────────────────────────────────
# three trip bars from zero minutes, 5-minute blocks you can count; the limit line across them
X0, PER = -5.9, 11.9 / 130.0
X = lambda mins: X0 + mins * PER
WALL = 65.0 * 4.0 / 3.0
ROW_Y = {"best": 1.55, "twice": -0.05, "town": -1.65}
BH = 0.5


def blocks_bar(y, m0, m1, col, a, dashed=False, stroke=None):
    """A bar of 5-minute blocks from m0 to m1 minutes (the last block may be partial)."""
    out = []
    mm = m0
    while mm < m1 - 0.05:
        e = min(mm + 5.0, m1)
        xa, xb = X(mm) + 0.025, X(e) - 0.025
        r = m.Rectangle(width=max(xb - xa, 0.01), height=BH).move_to([(xa + xb) / 2, y, 0])
        if dashed:
            out.append(r.set_fill(opacity=0).set_stroke(stroke or col, 2.5, a))
        else:
            out.append(r.set_fill(col, a).set_stroke(width=0))
        mm = e
    return out


def car_icon(x, y, a, col="#FFFFFF"):
    """Your car, as on the paper map: a small rounded car with an ink outline."""
    body = m.RoundedRectangle(width=0.62, height=0.32, corner_radius=0.1).move_to([x, y, 0])
    cab = m.RoundedRectangle(width=0.32, height=0.2, corner_radius=0.06).move_to([x - 0.02, y + 0.2, 0])
    out = [cab.set_fill(col, a).set_stroke(INK, 3, a), body.set_fill(col, a).set_stroke(INK, 3, a)]
    for wx in (-0.18, 0.18):
        out.append(m.Circle(radius=0.075).move_to([x + wx, y - 0.17, 0]).set_fill(INK, a).set_stroke(width=0))
    return out


class S08Limits(ks.Short3D):
    def construct(self):
        self.load_state("S07Cities")
        st4 = self.load_state("S04Trap")
        K.setup_camera(self)
        L = K.Lights(self)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        self.add(toy.scenery(True), K.paints(), K.sky_ring(), PR.lines_mob(1.0, 1.0))
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        self.add(signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520))
        tr = K.Traffic.load(st4["traffic"], rate=0.95)
        tr.share = {"cut": 1.0}
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "a_paper": None}
        paper_a = Keys(1.0)

        pv = PP.View()
        sheet = PP.sheet(w=52.0, h=17.0, cx=4.0)
        self.pin(sheet)
        pv.watch(sheet)
        pv.set(HERO[0], (HERO[1], HERO[2]))
        items = []

        def I(mob):
            it = Item(mob)
            items.append(it)
            return it

        names = {k: I(PP.T(S7.CITY_NAME[k], INK, 34)) for k in S7.CITY_X}
        year = I(PP.T("a computer model, 2008", MUTED, 26, bold=False))
        mapL, mapR = I(plan_map("L")), I(plan_map("R"))
        ttl = {"L": I(PP.T("a third way of its own", INK, 30)), "R": I(PP.T("a link between the narrow streets", INK, 30))}
        lab = {k: I(PP.T(s, c, fs, bold=b)) for k, s, c, fs, b in (
            ("r_best", "the best possible plan", MUTED, 28, False), ("r_twice", "could a new road make it twice as slow?", MUTED, 28, False),
            ("r_town", "our town, with the shortcut", MUTED, 28, False),
            ("65", "65", INK, 40, True), ("130", "130?", MUTED, 40, True), ("87", "87", JAM, 40, True),
            ("80", "80", JAM, 40, True), ("limit", "never more than", JAM, 32, True), ("limit2", "a third slower", JAM, 32, True),
            ("kind", "for roads that slow down", MUTED, 22, False), ("kind2", "steadily as they fill", MUTED, 22, False))}
        self.pin(*[it.mob for it in items])
        draw = m.VGroup()
        self.pin(draw)

        keys = {n: Keys(0.0) for n in ("s7", "maps", "thirdway", "link", "linkfill", "red", "ind", "lane", "houses", "jam",
                                       "best", "ghost", "wall", "cut", "town", "town80", "shade", "rows")}
        keys["s7"] = Keys(1.0)
        V7 = {"net": 1.0, "red": 1.0, "shut": 1.0, "trip1": 1.0, "trip2": 1.0}
        rng = np.random.default_rng(8)
        burst = []
        for j in range(12):
            kind = list(S7.CITY_X)[j % 3]
            nodes, Ed = S7.CITIES[kind][0], S7.CITIES[kind][1]
            e_ = Ed[int(rng.integers(len(Ed)))]
            c = (nodes[e_[0]] + nodes[e_[1]]) / 2 + np.array([S7.CITY_X[kind], S7.NET_Y])
            d = nodes[e_[1]] - nodes[e_[0]]
            burst.append((c, np.arctan2(d[1], d[0]) + np.pi / 2))

        def show_label(it, p, a, k=1.0):
            if a > 0.01 and p is not None:
                it.show(p, k)
                if getattr(it, "_a", None) != round(a, 2):
                    it._a = round(a, 2)
                    fade([it.mob], a)
            else:
                it.show(None)

        # ── per frame ───────────────────────────────────────────────────────────────────
        def paper(t, dt):
            a = float(paper_a(t)[0])
            if st["a_paper"] != round(a, 3):
                st["a_paper"] = round(a, 3)
                fade([sheet], a)
            v = {n: float(f(t)[0]) for n, f in keys.items()}
            kids = []
            # S07's networks, then a burst of closures, then they fade
            a7 = a * v["s7"]
            for k_ in S7.CITY_X:
                show_label(names[k_], [S7.CITY_X[k_], 2.55, 0.0], a7)
            show_label(year, [0.0, 3.3, 0.0], a7)
            if a7 > 0.01:
                for k_ in S7.CITY_X:
                    kids += S7.city_draw(k_, t, V7, a7)
                for j, (c, ang) in enumerate(burst):
                    kb = stamp(t, E("burst") + 0.07 * j, 0.12, 0.4)
                    if kb:
                        kids += S7.barrier_mark(np.r_[c, 0], ang, 0.5 * kb, a7)
            # B08.1: the two plans
            ma = a * v["maps"]
            show_label(mapL, mapL.home if ma > 0.01 else None, ma)
            show_label(mapR, mapR.home if ma > 0.01 else None, ma)
            for s_ in "LR":
                show_label(ttl[s_], [MAP_C[s_][0], 2.75, 0.0], ma)
            if ma > 0.01:
                tw = v["thirdway"]
                if tw > 0:
                    pts = route_pts("L", "third")
                    kids.append(pl(pts, GOLD, 7, ma, tw))
                if t >= E("spread"):
                    names_ = ("top", "bot", "third")
                    kids += flow("L", names_, 20, t, 1.1, ma)
                if v["link"] > 0:
                    lk = [mxy("R", toy.A), mxy("R", toy.B)]
                    if v["linkfill"] < 0.5:
                        kids.append(m.DashedLine([*lk[0], 0], [*(lk[0] + (lk[1] - lk[0]) * v["link"]), 0], dash_length=0.1).set_stroke(GOLD, 6, ma))
                    else:
                        kids.append(pl(lk, GOLD, 7, ma))
                if v["red"] > 0:
                    for n in ("narrow_top", "narrow_bot"):
                        pts = np.array([mxy("R", p) for p in toy.ROADS[n].p[::3]])
                        kids.append(pl(pts, JAM, 6 + 5 * v["red"], ma * v["red"]))
                if t >= E("funnel"):
                    kids += flow("R", ("cut",), 20, t, 0.55, ma)
                elif t >= E("spread"):
                    kids += flow("R", ("top", "bot"), 20, t, 1.1, ma)
            # B08.2 (first half): new lanes filling up, on paper
            ia = a * v["ind"]
            if ia > 0.01:
                kids += induced(t, v, ia, E("ind0"))
            # B08.3: three trip bars and the limit
            ba = a * v["rows"]
            if ba > 0.01:
                for key, y in ROW_Y.items():
                    show_label(lab["r_" + key], [X0 + lab["r_" + key].mob.width / 2, y + 0.52, 0.0] if v[{"best": "best", "twice": "ghost", "town": "town"}[key]] > 0 else None, ba)
                # a faint minute ruler under everything
                for mins in range(0, 131, 10):
                    kids.append(pl([[X(mins), -2.35], [X(mins), -2.2]], MUTED, 2, ba * 0.7))
                kids.append(pl([[X(0), -2.35], [X(130), -2.35]], MUTED, 2, ba * 0.7))
                # the best plan: 65
                bk = v["best"]
                if bk > 0:
                    kids += blocks_bar(ROW_Y["best"], 0, 65 * bk, INK, ba * 0.8)
                    kids += car_icon(X(65 * bk) - 0.3, ROW_Y["best"] + 0.5, ba)
                show_label(lab["65"], [X(65) + 0.45, ROW_Y["best"] + 0.52, 0.0] if bk > 0.99 else None, ba)
                # twice as slow? a dashed ghost to 130, cut back to the limit
                gk = v["ghost"]
                ck = v["cut"]
                if gk > 0:
                    end = 65 + 65 * gk
                    if ck > 0:
                        end = 130 - (130 - WALL) * ck
                    kids += blocks_bar(ROW_Y["twice"], 0, 65, INK, ba * 0.25)
                    kids += blocks_bar(ROW_Y["twice"], 65, end, MUTED, ba, dashed=True)
                    if ck > 0.99:
                        kids += blocks_bar(ROW_Y["twice"], 65, WALL, JAM, ba * 0.75)
                show_label(lab["130"], [X(130) - 0.45, ROW_Y["twice"] + 0.55, 0.0] if gk > 0.99 and ck < 0.3 else None, ba)
                show_label(lab["87"], [X(WALL) + 0.6, ROW_Y["twice"], 0.0] if ck > 0.99 else None, ba)
                # the limit: one red line through all three rows
                wk = v["wall"]
                if wk > 0:
                    xw = X(WALL)
                    kids.append(pl([[xw, 2.45], [xw, 2.45 - 4.9 * wk]], JAM, 6, ba))
                for key, y in (("limit", 1.75), ("limit2", 1.33), ("kind", 0.93), ("kind2", 0.65)):
                    show_label(lab[key], [X(WALL) + 0.25 + lab[key].mob.width / 2, y, 0.0] if wk > 0.99 else None, ba)
                # our town: 65, then 80; most of the way to the line
                tk, t8 = v["town"], v["town80"]
                if tk > 0:
                    m_ = 65 * tk + 15 * t8
                    kids += blocks_bar(ROW_Y["town"], 0, min(m_, 65), INK, ba * 0.8)
                    if m_ > 65:
                        kids += blocks_bar(ROW_Y["town"], 65, m_, AMB, ba)
                    kids += car_icon(X(m_) - 0.3, ROW_Y["town"] + 0.5, ba)
                show_label(lab["80"], [X(80) - 1.05, ROW_Y["town"] + 0.52, 0.0] if t8 > 0.99 else None, ba)
                sk = v["shade"]
                if sk > 0:  # the room left to the line, outlined: most of the way is already used
                    kids += blocks_bar(ROW_Y["town"], 80, WALL, JAM, ba * sk, dashed=True)
                    y = ROW_Y["town"] - 0.48
                    kids.append(pl([[X(65), y + 0.1], [X(65), y], [X(80), y], [X(80), y + 0.1]], AMB, 4, ba * sk))
                    kids.append(pl([[X(65), y - 0.12], [X(65), y - 0.22], [X(WALL), y - 0.22], [X(WALL), y - 0.12]], JAM, 3, ba * sk))
            else:
                for it in lab.values():
                    it.show(None)
            draw.remove(*draw.submobjects)
            kids = [k_ for k_ in kids if k_ is not None]
            if kids:
                draw.add(*kids)

        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            covered = float(paper_a(t)[0]) > 0.999
            if step > 0 and not covered:
                tr.run(step)
            if not covered:
                fleet.update(tr.poses())
                if t < E("slower"):
                    board = K.trip_board("TRIP MINUTES", ((("65", WHT),),))
                else:
                    board = K.trip_board("TRIP MINUTES", ((("65", "#8A8478"), ("80", RED)),))
                kids = [memo(PR.booms, 1.0, 1.0, False), board,
                        memo(S5.narrow_sign, "narrow_top", 40), memo(S5.narrow_sign, "narrow_bot", 40)]
                glow = 0.2 + 0.8 * ease((t - E("trips")) / 0.6) * (1 - ease((t - E("trips") - 2.5) / 0.8))
                for name in ("narrow_top", "narrow_bot"):
                    kids.append(memo(PR.role, name, 1.0, 0.08, round(glow, 1)))
                stage.show(kids)
                k = ease((t - E("town")) / 14.0)
                K.place(self, lerp((-9.5, -17.0, 12.5), (-8.0, -15.0, 11.0), k), (-3.5, 0.5, 0.0), 42)
            else:
                K.place(self, (0.0, 0.0, 2.0), (0.0, 0.001, 100.0), 27)
            paper(t, step)
            st["last"] = t

        # ── B08.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B08.1")
        ev.update(burst=w[4], spread=w[12], funnel=w[24])
        keys["s7"].to(w[7], 0.5, 0.0)
        keys["maps"].to(w[8], 0.6, 1.0)
        keys["thirdway"].to(w[10], 1.0, 1.0)
        keys["link"].to(w[17], 0.8, 1.0)
        keys["linkfill"].to(w[22], 0.3, 1.0)
        keys["red"].to(w[25], 0.6, 1.0)
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B08.1")

        # ── B08.2: new lanes fill up (paper); then our town: same drivers, same trips ────────
        w = self._words("B08.2")
        keys["maps"].to(w[0], 0.5, 0.0)
        keys["ind"].to(w[1], 0.6, 1.0)
        ev["ind0"] = w[1]
        keys["lane"].to(w[15], 0.8, 1.0)
        keys["houses"].to(w[18], 1.0, 1.0)
        keys["jam"].to(w[22], 1.4, 1.0)
        paper_a.to(w[27] - 0.1, 1.0, 0.0)
        keys["ind"].to(w[27] + 0.9, 0.01, 0.0)
        ev.update(town=w[27], trips=w[39], slower=w[44])
        self.beat("B08.2")

        # ── B08.3: the limit ───────────────────────────────────────────────────────────
        w = self._words("B08.3")
        paper_a.to(w[0] - 0.1, 1.0, 1.0)
        keys["rows"].to(w[0] + 0.3, 0.5, 1.0)
        keys["best"].to(w[1], 1.2, 1.0)
        keys["ghost"].to(w[10], 1.3, 1.0)
        keys["wall"].to(w[27], 0.6, 1.0)
        keys["cut"].to(w[28], 0.8, 1.0)
        keys["town"].to(w[47], 1.0, 1.0)
        keys["town80"].to(w[51], 1.0, 1.0)
        keys["shade"].to(w[57], 0.6, 1.0)
        self.beat("B08.3")
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), light="morning")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
