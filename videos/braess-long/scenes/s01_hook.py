"""S01 · Cold open (B01.1-B01.3): your 65-minute drive, the new shortcut, the guess; slower, 80, for
everyone; the promise (close it again, the springs). Built from the approved board/motion.py
(first 9.5 s), with whole-route traffic (common.Traffic) instead of the preview's wrap-around.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np
from collections import defaultdict

import common as K
import shapes as G
import signs
import toy
import workshop as WS
from common import AMB, GRN, RED, WHT, ease, lerp

WS_OFF = np.array([0.0, 300.0, 0.0])  # the workshop stands far from the city
WS_KEY, CITY_KEY = (4.0, -5.0, 3.0), K.LIGHT["morning"][0]


_MEMO = {}


def memo(fn, *key):
    """Rebuilt meshes are cached by (rounded) arguments: a new mesh every frame leaks."""
    k = (fn.__name__,) + key
    if k not in _MEMO:
        _MEMO[k] = fn(*key)
    return _MEMO[k]


def lines_mob(frac, glow):
    return toy.role_lines("shortcut", frac, glow=glow)


def cover(frac):
    """Plaza paving still lying over the new road's far part (the asphalt wipes in from A)."""
    r = toy.ROADS["shortcut"]
    lo, hi = toy.JUNCTION_R + 0.05, r.length - toy.JUNCTION_R - 0.05
    s0 = lo + (hi - lo) * frac
    if frac >= 0.999:
        return m.Group()
    idx = (r.s >= s0) & (r.s <= hi)
    p = r.p[idx]
    if len(p) < 3:
        return m.Group()
    L, R = toy._offset(p, r.half + 0.09), toy._offset(p, -r.half - 0.09)
    n = len(p)
    V = np.vstack([np.c_[L, np.full(n, 0.02)], np.c_[R, np.full(n, 0.02)]])
    a = np.arange(n - 1)
    F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
    g = m.Group(G.solid((V, F), toy.INK["plaza"], roughness=0.9))
    for side in (L, R):
        e = np.vstack([np.c_[side, np.full(n, 0.0)], np.c_[side, np.full(n, 0.021)]])
        g.add(G.solid((e, F), "#B99A78", roughness=0.9))
    for q in np.arange(s0 + 0.25, hi, 0.35):
        x, y, yaw = r.at(q)
        nv = np.array([-np.sin(yaw), np.cos(yaw)]) * (r.half + 0.09)
        g.add(G.solid(G.beam((x - nv[0], y - nv[1], 0.022), (x + nv[0], y + nv[1], 0.022), 0.02, 0.004), "#C9A985", lit=False))
    if 0.0 < frac:
        x, y, _ = r.at(s0)
        rng = np.random.default_rng(int(frac * 40))
        puffs = [(G.join([G.cyl((x + rng.normal(0, 0.25), y + rng.normal(0, 0.25), 0.15 + 0.2 * k), 0.12 + 0.06 * k, 0.18, n=8)]),
                  "#E8DCC4") for k in range(5)]
        g.add(G.coloured(puffs, opacity=0.55, lit=False))
    return g


def booms(open_a, open_b, lamp=False):
    """The two barrier arms at the shortcut's ends (0 = down across the road, 1 = up), with
    amber lamps on the posts."""
    r = toy.ROADS["shortcut"]
    parts, lamps = [], []
    for s, sgn, k in ((1.65, 1, open_a), (r.length - 1.65, -1, open_b)):
        x, y, yaw = r.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        post = np.array([x, y]) + side * sgn * (r.half + 0.14)
        parts.append((G.box((*post, 0.17), (0.09, 0.09, 0.34)), "#4A4F5A"))
        ang = k * np.radians(80)
        L = 2 * r.half + 0.1
        dirv = -side * sgn
        base = np.array([*post, 0.32])
        tip = np.array([*(post + dirv * L * np.cos(ang)), 0.32 + L * np.sin(ang)])
        for j in range(6):
            a, b = base + (tip - base) * j / 6, base + (tip - base) * (j + 1) / 6
            parts.append((G.beam(a, b, 0.06, 0.06), "#E8473B" if j % 2 == 0 else "#FFFFFF"))
        lamps.append((G.box((*post, 0.38), (0.07, 0.07, 0.06)), "#FFB21A" if lamp else "#5A4A2A"))
    return m.Group(G.coloured(parts, roughness=0.6), G.coloured(lamps, lit=False))


def swing(x, t0, dur=0.45):
    """0 -> 1 with a small bounce at the end (a barrier arm)."""
    k = min(max((x - t0) / dur, 0.0), 1.0)
    return ease(k) + 0.08 * np.sin(np.pi * k) * (k > 0.7)


def scissors(x, open_deg):
    """Workshop scissors, pivot at (x, -0.05, z), blades toward -x in a horizontal plane."""
    z = WS.HOOK - (WS.REST + WS.STRETCH) - WS.SHORT / 2
    piv = np.array([x, -0.05, z])
    parts = []
    for sg in (-1, 1):
        a = np.pi + sg * np.radians(open_deg / 2)
        d = np.array([np.cos(a), np.sin(a), 0.0])
        tip = piv + d * 0.42
        parts.append((G.beam(piv + np.array([0, 0, 0.006 * sg]), tip + np.array([0, 0, 0.006 * sg]), 0.05, 0.012), "#D7DCE2"))
        h = piv - d * 0.12
        ring = [h + 0.08 * np.array([np.cos(q), np.sin(q), 0]) - d * 0.08 for q in np.linspace(0, 2 * np.pi, 15)]
        parts.append((G.tube(np.array(ring), 0.022, 6), "#E3672F"))
        parts.append((G.beam(piv, h, 0.04, 0.02), "#E3672F"))
    parts.append((G.cyl(piv, 0.025, 0.04, n=10), "#8A9096"))
    g = G.coloured(parts, roughness=0.3, metallic=0.6)
    return g.shift(WS_OFF)


class S01Hook(ks.Short3D):
    def construct(self):
        K.setup_camera(self)
        L = K.Lights(self)
        K.city_set(self, shortcut=True)
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        zero = signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520)
        self.add(WS.room(chalk_z=WS.weight_bottom(0.0)).shift(WS_OFF))
        rig = WS.rig(0.0).shift(WS_OFF)
        self.add(rig)
        flash = m.Rectangle(width=30, height=20, fill_color=m.WHITE, fill_opacity=0.0, stroke_width=0)
        self.pin(flash)

        # traffic: a morning before the shortcut, warmed up so the town is full at frame 0
        tr = K.Traffic(rate=0.95)
        tr.closed = {"shortcut"}
        tr.wave = {"narrow_top": (0.95, 3.3, 1.0), "narrow_bot": (0.95, 3.3, 1.0)}
        tr.run(100)
        mine = min((c for c in tr.cars if tr.link(c) == "narrow_top"), key=lambda c: abs(tr.local(c)[1] - 3.4))
        tr.make_you(mine)
        mine.route = "top"
        fleet = K.Fleet()
        self.add(fleet.group)

        ev = defaultdict(lambda: 1e9)  # scene times of events, filled before each beat
        st = {"last": 0.0, "cam_s": mine.s, "rig_a": 0.0, "brk": {}}
        live = m.Group()
        self.add(live)
        signs_cache = {}

        def sign(name, minutes):
            key = (name, int(minutes))
            if key not in signs_cache:
                signs_cache[key] = K.street_sign(name, int(minutes))
            return signs_cache[key]

        def you():
            return next((c for c in tr.cars if c.you), None)

        def board_face(t):
            on = ev.get("board_on", 1e9)
            if t < on:
                return K.trip_board("TRIP MINUTES", (K.sum_row(cc=None),))
            if t >= ev["tomorrow"]:
                if t >= ev["slower_flash"]:
                    if t >= ev["roll"]:
                        if t >= ev["cars"]:
                            return K.trip_board("CARS", ((("+0", GRN),),))
                        n = 65 + int(min(15, max(0, (t - ev["roll"]) / 0.06)))
                        rows = (((str(n), WHT if n < 80 else "#FFE3B0"),),)
                        if t >= ev["plus15"]:
                            rows = rows + ((("+15", RED),),)
                        return K.trip_board("TRIP MINUTES", rows)
                    k = (t - ev["slower_flash"]) / 0.12
                    lit = k > 6 or int(k) % 2 == 0
                    return K.trip_board("TOMORROW", ((("SLOWER", RED if lit else None),),))
                rows = []
                for key, word in (("faster", "FASTER?"), ("same", "SAME?"), ("slower", "SLOWER?")):
                    rows.append(((word, WHT if t >= ev[key] else None),))
                return K.trip_board("TOMORROW", tuple(rows))
            flash_ = ev["board_pulse"] < t < ev["board_pulse"] + 0.35
            return K.trip_board("TRIP MINUTES", (K.sum_row(cc="#FFD27A" if flash_ else WHT),))

        def camera(t):
            c = you()
            if t < ev["cut1"]:  # behind your car, the lens nearly holding while the queue stops and goes
                if c is not None and K.RT[c.route].link_at(c.s) <= 1:
                    st["cam_s"] += (c.s - st["cam_s"]) * min(1.0, (t - st["last"] + 1e-3) / 0.9)
                x0, y0 = K.RT["top"].xy(st["cam_s"])
                K.place(self, (x0 - 3.1, y0 - 0.3, 1.05), (x0 + 3.2, y0 + 0.05, 0.45), 38)
            elif t < ev["cut2"]:  # under the gantry: the 65 lights up, flashes
                k = ease((t - ev["cut1"]) / (ev["cut2"] - ev["cut1"]))
                K.place(self, (-9.7 + 0.3 * k, 1.5, 0.42), (-7.6, 2.0, 1.7), 36)
            elif t < ev["cut3"]:  # the plaza from above: wipe, booms, lines, the 0
                k = ease((t - ev["cut2"]) / (ev["cut3"] - ev["cut2"]))
                K.place(self, lerp((-2.6, -7.0, 6.2), (-1.6, -5.6, 4.6), k), (0.0, 0.1, 0.0), 40)
            elif t < ev["orbit"]:  # just inside the new road: cars turn in past the lens
                k = ease((t - ev["cut3"]) / (ev["orbit"] - ev["cut3"]))
                d = (np.array(toy.B) - np.array(toy.A)) / np.linalg.norm(np.array(toy.B) - np.array(toy.A))
                e = np.array(toy.A) + d * (1.95 + 0.35 * k)
                K.place(self, (*e, 1.2 - 0.08 * k), (toy.B[0] + d[0] * 3.0, toy.B[1] + d[1] * 3.0, 0.75), 46)
            elif t < ev["push"]:  # slow orbit round the plaza: more road, traffic spreads, you slip through
                k = ease((t - ev["orbit"]) / (ev["right"] - ev["orbit"]))
                drift = 0.01 * max(0.0, t - ev["right"])
                K.place(self, lerp((6.0, -9.0, 8.0), (-3.0, -11.0, 10.0), min(1.0, k + drift)), (-1.0, 0.5, 0.0),
                        40 + 6 * k)
            elif t < ev["slower_flash"] + 0.9:  # push to the trip board, hold
                k = ease((t - ev["push"]) / 1.5)
                e = lerp((-3.0, -11.0, 10.0), (-10.25, 2.0, 1.42), k)
                e[2] += 3.0 * np.sin(np.pi * k) * (1 - k)
                K.place(self, e, lerp((-1.0, 0.5, 0.0), (-7.6, 2.0, 1.45), k), 46 - 16 * k)
            elif t < ev["roll"]:  # crane out to the high aerial while the town switches in fast motion
                k = ease((t - ev["slower_flash"] - 0.9) / 2.0)
                K.place(self, lerp((-10.25, 2.0, 1.42), (0.0, -14.0, 19.0), k), lerp((-7.6, 2.0, 1.45), (0.0, 0.0, 0.0), k),
                        30 + 14 * k)
            elif t < ev["for_you"]:  # the board: 65 rolls up to 80, +15
                K.place(self, (-10.25, 2.0, 1.42), (-7.6, 2.0, 1.45), 30)
            elif t < ev["aerial2"]:  # behind your car in the jam
                if c is not None:
                    x, y, yaw = tr.pose(c)
                    f = np.array([np.cos(yaw), np.sin(yaw)])
                    K.place(self, (x - 2.6 * f[0], y - 2.6 * f[1], 1.1),
                            (x + 2.5 * f[0], y + 2.5 * f[1], 0.3), 40)
            elif t < ev["crash"]:  # high aerial, slow orbit: every driver brakes
                k = (t - ev["aerial2"]) / (ev["crash"] - ev["aerial2"])
                K.place(self, lerp((0.0, -14.0, 19.0), (-6.0, -12.5, 19.0), k), (0.0, 0.0, 0.0), 44)
            elif t < ev["roadworks"]:  # no crash: a clean junction, cars crawling through
                k = (t - ev["crash"]) / (ev["roadworks"] - ev["crash"])
                K.place(self, (-10.5 + 0.3 * k, 1.75, 0.38), (-6.5, 2.0, 0.12), 50)
            elif t < ev["cars"]:  # no roadworks: clean asphalt on the other narrow road
                k = (t - ev["roadworks"]) / (ev["cars"] - ev["roadworks"])
                K.place(self, (5.5 + 0.3 * k, -2.25, 0.38), (9.5, -2.0, 0.12), 50)
            elif t < ev["added"]:  # the board: CARS +0
                K.place(self, (-10.25, 2.0, 1.42), (-7.6, 2.0, 1.45), 30)
            elif t < ev["rise"]:  # the mouth at A: booms up, the new road, slow push in
                k = t - ev["added"]
                d = (np.array(toy.B) - np.array(toy.A)) / np.linalg.norm(np.array(toy.B) - np.array(toy.A))
                e = np.array([-3.1, 3.1]) + d * 0.3 * k
                st["mouth"] = (e, k)
                K.place(self, (*e, 0.7), (0.4, -0.4, 0.1), 44)
            elif t < ev["weight"]:  # rise and track toward B; the booms come down on 'close'
                e0, _ = st["mouth"]
                k = ease((t - ev["rise"]) / max(0.3, ev.get("rise_to", ev["close"]) - ev["rise"]))
                K.place(self, lerp((*e0, 0.7), (-1.6, 1.0, 2.6), k), lerp((0.4, -0.4, 0.1), (1.2, -1.6, 0.0), k), 44)
            elif t < ev["cutting"]:  # the workshop: the weight on its two springs, crane up the rig
                k = ease((t - ev["weight"]) / (ev["cutting"] - ev["weight"]))
                tz = 0.7 + 1.9 * k
                K.place(self, WS_OFF + (0.45, -3.4, tz + 0.15), WS_OFF + (0.0, 0.0, tz), 40)
            elif t < ev["away"]:  # macro on the short string: scissors
                zc = WS.HOOK - (WS.REST + WS.STRETCH) - WS.SHORT / 2
                K.place(self, WS_OFF + (0.35, -1.25, zc + 0.35), WS_OFF + (-0.05, 0.0, zc), 30)
            else:  # the whole town, booms shut, the morning traffic split again
                k = ease((t - ev["away"]) / 3.0)
                K.place(self, (-4.0, -27.0, 14.0), (0.0, 0.5, 0.0), 44 - 4 * k)

        def tick(mob, dt):
            t = self.time
            step = t - st["last"]
            # light: the workshop has its own key from the front-left
            in_ws = ev.get("weight", 1e9) <= t < ev.get("away", 1e9)
            L.key.move_to(np.array(WS_KEY if in_ws else CITY_KEY, float))
            L.workshop(self, in_ws)
            # traffic rules over time
            if t >= ev.get("open", 1e9) and "shortcut" in tr.closed and t < ev.get("close", 1e9):
                tr.closed = set()
                tr.share = {"top": 0.42, "bot": 0.42, "cut": 0.16}
                c = you()
                if c is not None:
                    tr.reroute(c, "cut")
            if t >= ev.get("spreads", 1e9) and t < ev.get("right", 1e9):
                k = ease((t - ev["spreads"]) / 1.0)
                tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 1.0 + 0.5 * k
                tr.wave = {"narrow_top": (0.95 * (1 - k), 3.3, 1.0), "narrow_bot": (0.95 * (1 - k), 3.3, 1.0)}
            tr.halt = ease((t - ev.get("right", 1e9)) / 0.25) if t < ev.get("fast", 1e9) else 0.0
            warp = 1.0
            if ev.get("fast", 1e9) <= t < ev.get("roll", 1e9):  # everyone finds the shortcut, x8
                warp = 8.0
                if not st.get("switched"):
                    st["switched"] = True
                    tr.share = {"cut": 1.0}
                    tr.rate = 0.75
                    for c in tr.cars:
                        tr.reroute(c, "cut")
                    tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 0.55
                    tr.wave = {"narrow_top": (0.8, 3.0, 1.2), "narrow_bot": (0.8, 3.0, 1.2)}
            if t >= ev["close"]:
                tr.barrier = {"shortcut"}
                if st.get("close_b") is None and not any(
                        tr.link(c) == "shortcut" and tr.local(c)[1] < toy.ROADS["shortcut"].length - 1.4 for c in tr.cars):
                    st["close_b"] = t  # the far barrier drops once the last car is past it
            if t >= ev["close"] - 3.0 and "shortcut" not in tr.closed:  # drivers see it closing and turn away
                tr.closed = {"shortcut"}
                tr.share = {"top": 0.5, "bot": 0.5}
                tr.rate = 0.95
            if step > 0:
                tr.run(step * warp)
            # brake lights run through every car, in queue order, on 'every single driver'
            forced = set()
            if ev.get("every", 1e9) <= t < ev.get("crash", 1e9):
                order = sorted(tr.cars, key=lambda c: -c.s)
                n = int((t - ev["every"]) / 0.05)
                forced = {c.id for c in order[:n]}
            fleet.update(tr.poses(), brake_all=ev["right"] <= t < ev["fast"], forced={c.slot for c in tr.cars if c.id in forced})
            kids = []
            # the new road: paving wipes away, booms, lines, the 0
            wipe = ease((t - ev["wipe"]) / 0.8)
            a_open = swing(t, ev["booms"]) * (1 - swing(t, ev.get("close", 1e9)))
            b_open = swing(t, ev["booms"]) * (1 - swing(t, max(ev["close"] + 0.25, st.get("close_b") or 1e9)))
            lamp = (ev["booms"] < t < ev["booms"] + 0.9 and int((t - ev["booms"]) / 0.2) % 2 == 0) or \
                   (t > ev.get("close", 1e9) and int((t - ev["close"]) * 2) % 2 == 0)
            kids += [memo(booms, round(a_open, 2), round(b_open, 2), bool(lamp)), board_face(t), memo(cover, round(wipe, 2))]
            lines = ease((t - ev["lines"]) / 0.9)
            if lines > 0.01:
                pulse = 1.0 + 0.6 * np.exp(-(((t - ev.get("added", 1e9) - 0.3) / 0.25) ** 2))
                kids.append(memo(lines_mob, round(lines, 2), round(pulse, 1)))
            if t > ev["zero"]:
                kids.append(zero)
            prog = ease((t - ev.get("fast", 1e9)) / (ev.get("roll", 1e9) - ev.get("fast", 1e9) + 1e-6))
            if t > ev.get("close", 1e9):
                prog = max(0.0, 1 - ease((t - ev["close"]) / 6.0))
            kids += [sign("narrow_top", 20 + 20 * prog), sign("narrow_bot", 20 + 20 * prog)]
            mob.remove(*mob.submobjects)
            mob.add(*kids)
            # the spring rig: a gentle swing, then the snip and the first lift
            if t >= ev.get("snip", 1e9):
                k = min(1.0, (t - ev["snip"]) / 0.5) * 0.12
                new = WS.rig(k, cut=True).shift(WS_OFF)
                rig.become(new)
            else:
                a = np.radians(3.0) * np.sin(2 * np.pi * 0.7 * t)
                rig.rotate(a - st["rig_a"], axis=m.UP, about_point=WS_OFF + np.array([0, 0, WS.HOOK]))
                st["rig_a"] = a
            if ev.get("cutting", 1e9) <= t < ev.get("away", 1e9):
                k = ease((t - ev["cutting"]) / 0.5)
                op = 32 * ease((t - ev["cutting"] - 0.4) / 0.5) * (1 - ease((t - ev.get("snip", 1e9)) / 0.15))
                op *= 1 - 0.6 * ease((t - (ev["away"] - 0.4)) / 0.35)  # the blades start to close...
                mob.add(memo(scissors, round(1.3 - 1.0 * k, 2), float(round(op))))
            flash.set_fill(opacity=0.85 if ev.get("trick", 1e9) <= t < ev.get("trick", 1e9) + 2 / 30 else 0.0)
            camera(t)
            st["last"] = t

        # ── B01.1 ────────────────────────────────────────────────────────────────────
        w, end = K.cues(self, "B01.1")
        t0 = self.time
        ev.update(cut1=w[7] - 0.17, board_on=w[7] + 0.23, board_pulse=w[8] + 0.29, cut2=w[9] - 0.09,
                  wipe=w[9] + 0.06, booms=w[12] - 0.18, lines=w[14] + 0.11, zero=w[16] + 0.77, open=w[17] + 0.2,
                  cut3=w[18] - 0.13, orbit=t0 + 9.5, spreads=w[32], right=w[39], push=w[40], tomorrow=w[42],
                  faster=w[45], same=w[46], slower=w[48])
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B01.1")

        # ── B01.2 ────────────────────────────────────────────────────────────────────
        w, end = K.cues(self, "B01.2")
        ev.update(slower_flash=w[1], fast=w[1] + 0.3, roll=w[8] - 0.12, plus15=w[9], for_you=w[12], aerial2=w[14],
                  every=w[16], crash=w[25], roadworks=w[27], cars=w[29], added=w[34])
        self.beat("B01.2")

        # ── B01.3 ────────────────────────────────────────────────────────────────────
        w, end = K.cues(self, "B01.3")
        # no snip and no lift any more (user 2026-11-30: the result is the S06 guess): the scissors
        # open round the short string, start to close, and we cut back to the town first
        # and no closing either (B05.1's reveal): the camera just rises off the open shortcut
        ev.update(rise=w[0], rise_to=w[12], trick=w[12], weight=w[15], cutting=w[17], away=w[19] + 0.55)
        self.beat("B01.3", hold=0.7)
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), booms=0.0 if ev.get("close", 1e9) < 1e8 else 1.0)
