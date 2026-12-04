"""S02 · The town (B02.1-B02.6): rewind to the town before the shortcut; the two ways (each one narrow
road + one highway, opposite orders); highways always 45; narrow roads slow down as they fill
(one lane, the car in front); the paper map is born; half each way, 20 + 45 = 65 for everyone.
Starts on S01's last frame (CITY_WIDE, booms down) and continues its traffic.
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
import paper as PP
import props as PR
import signs
import toy
from common import AMB, BLU, WHT, ease, lerp
from props import memo

TOP = K.RT["top"]
N0, N1 = TOP.starts[1] + K.APPROACH, TOP.ends[1] - K.APPROACH  # narrow_top's straight on the top route
WIDE_EYE, WIDE_AT = np.array([-4.0, -27.0, 14.0]), np.array([0.0, 0.5, 0.0])
MAP_EYE, MAP_AT, MAP_FOV = np.array([0.0, -6.0, 36.0]), np.array([0.0, 0.3, 0.0]), 36.0  # B02.2: nearly straight down
CHAIN, ZIP, QUEUE = (96, 97, 98), 99, tuple(range(100, 120))  # car slots of the B02.4 street demo


def path_of(*names):
    p = np.vstack([toy.ROADS[names[0]].p] + [toy.ROADS[n].p[1:] for n in names[1:]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return p, s


def at(path, q):
    p, s = path
    q = float(np.clip(q, 0, s[-1]))
    return np.array([np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])])


GLIDE_TOP, GLIDE_BOT = path_of("narrow_top", "express_top"), path_of("express_bot", "narrow_bot")


def glide_pose(path, q, narrow_first):
    """LOW_STREET along a way: kerb height beside the narrow road, higher over the highway."""
    a, b = at(path, q), at(path, q + 0.1)
    d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    right = np.array([d[1], -d[0]])
    on_narrow = q < 12.0 if narrow_first else q > path[1][-1] - 12.0
    edge = 12.0 if narrow_first else path[1][-1] - 12.0
    k = ease((q - (edge - 1.5)) / 3.0)
    k = k if narrow_first else 1 - k  # 0 = narrow, 1 = highway
    lat, z = 0.62 * (1 - k), 0.45 + 1.15 * k
    eye = np.r_[a + right * lat, z]
    tgt = np.r_[at(path, q + 3.2) + right * lat * 0.5, 0.1]
    return eye, tgt, on_narrow


def trapezoid(x, ramp=0.18):
    """0..1 travel with eased ends: linear in the middle (a steady glide)."""
    x = min(max(x, 0.0), 1.0)
    v = 1.0 / (1.0 - ramp)
    if x < ramp:
        return 0.5 * v * x * x / ramp
    if x > 1 - ramp:
        y = 1 - x
        return 1 - 0.5 * v * y * y / ramp
    return v * (x - ramp / 2)


def chain_profile():
    """B02.4 'the car in front of it': cruise, brake hard, crawl, pull away (s vs time)."""
    tau = np.arange(-6.0, 14.0, 0.005)
    v = np.where(tau < 0, 3.0, 0.0)
    v = np.where((tau >= 0) & (tau < 0.45), 3.0 - (3.0 - 0.35) * tau / 0.45, v)
    v = np.where((tau >= 0.45) & (tau < 0.85), 0.35, v)
    v = np.where((tau >= 0.85) & (tau < 1.65), 0.35 + (4.0 - 0.35) * (tau - 0.85) / 0.8, v)
    v = np.where(tau >= 1.65, 4.0, v)
    u = np.r_[0, np.cumsum(v[1:] * 0.005)]
    u -= np.interp(0.0, tau, u)
    return tau, u, v


CH_T, CH_U, CH_V = chain_profile()


def zip_profile():
    tau = np.arange(-4.0, 10.0, 0.005)
    v = np.where(tau < 1.45, 7.5, np.maximum(1.2, 7.5 - (7.5 - 1.2) * (tau - 1.45) / 0.55))
    v = np.where(tau > 2.0, np.minimum(1.9, 1.2 + (tau - 2.0) * 1.4), v)
    u = np.r_[0, np.cumsum(v[1:] * 0.005)]
    u -= np.interp(0.0, tau, u)
    return tau, u, v


ZP_T, ZP_U, ZP_V = zip_profile()


def demo_face(minutes, places):
    """The narrow road's sign for the street demo: its minutes, and 20 car places (one lit per car)."""
    W, H = 83, 33
    num, unit = signs._grid(str(minutes)), signs._grid("MIN")
    nw = 2 * num.shape[1]
    x0 = (W - (nw + 4 + unit.shape[1])) // 2
    items = [(num, AMB, 2, x0, 2), (unit, AMB, 1, x0 + nw + 4, 9)]
    icon = np.array([[c == "1" for c in row] for row in signs.CAR_ICON.split()])
    for i in range(20):
        items.append((icon, AMB if i < places else "#5E4A28", 1, 2 + 8 * (i % 10), 19 + 7 * (i // 10)))
    return signs._lamps(W, H, tuple(items))


def demo_sign(minutes, places):
    r = toy.ROADS["narrow_top"]
    x, y, _ = r.at(r.length * 0.8)
    return signs.board((x, y + 0.75, 0.85), 0.95, demo_face(minutes, places), 82, ground=0.0, posts=1,
                       yaw=-np.pi / 2, rim=0.02, depth=0.04)


def name_sign(word, x, y, k):
    """A green district sign on two posts, popping up by k (0 -> 1, squash and stretch)."""
    g = signs.board((x, y, 0.95), 1.3, signs.green(((word, 150),)), 88, ground=0.0, posts=2, rim=0.04, depth=0.06)
    if k < 0.999:
        g.stretch(max(k, 0.02), 2, about_point=np.array([x, y, 0.0]))
    return g


def ribbon_on(route, a, b, width, color):
    return PR.ribbon(K.RT[route].P, a, b, width, color)


def fade(mobs, a):
    """Opacity a of every mob relative to how it was built (the 3D -> 2D dissolve)."""
    for mob in mobs:
        if isinstance(mob, m.ImageMobject):
            mob.set_opacity(a)
            continue
        for sub in mob.family_members_with_points():
            if not hasattr(sub, "_o"):
                sub._o = (sub.get_fill_opacity(), sub.get_stroke_opacity())
            sub.set_fill(opacity=sub._o[0] * a, family=False)
            sub.set_stroke(opacity=sub._o[1] * a, family=False)


class Item:
    """A pinned 2D mob shown at a screen point with a scale, or parked off screen."""

    def __init__(self, mob):
        self.mob, self.k = mob, 1.0
        mob.move_to([60.0, 0.0, 0.0])

    def show(self, p, k=1.0):
        if p is None:
            self.mob.move_to([60.0, 0.0, 0.0])
            return
        if abs(k - self.k) > 1e-6:
            self.mob.scale(max(k, 1e-3) / self.k)
            self.k = max(k, 1e-3)
        self.mob.move_to(p)


def stamp(t, t0, dur=0.16, over=0.3):
    """Ink stamp: a size from 1 + over down to 1, or 0 before t0."""
    if t < t0:
        return 0.0
    return 1.0 + over * (1 - ease((t - t0) / dur))


def paper_xy(tr, c):
    """A car's spot on the paper: its route line, pulled into the node dots at junctions."""
    x, y = K.RT[c.route].xy(c.s)
    p = np.array([x, y])
    d = np.hypot(*(K.NODES - p).T)
    i = int(np.argmin(d))
    if d[i] < K.APPROACH:
        p = K.NODES[i] + (p - K.NODES[i]) * (d[i] / K.APPROACH) ** 2
    return PP.P(p)


class S02Town(ks.Short3D):
    def construct(self):
        st0 = self.load_state("S01Hook")
        BOOMS_UP = (st0.get("booms") or 0.0) >= 0.5
        K.setup_camera(self)
        L = K.Lights(self)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        scen_sc, scen_no = toy.scenery(True), toy.scenery(False)
        ground = m.Group(scen_sc)
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        zero = signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520)
        paint45 = K.paints()
        bright45 = m.Group(*[signs.paint((*toy.ROADS[n].at(toy.ROADS[n].length * 0.5)[:2], 0.005), 0.85, "45", "#E4F4FF", 520)
                             for n in ("express_top", "express_bot")])
        world = [ground, paint45, K.sky_ring()]
        self.add(*world)
        street_signs = {n: K.street_sign(n, 20) for n in ("narrow_top", "narrow_bot")}

        # traffic: S01's town, still on its jammed shortcut morning
        tr = K.Traffic.load(st0["traffic"], rate=0.95)
        tr.closed, tr.barrier, tr.share = {"shortcut"}, {"shortcut"}, {"top": 0.5, "bot": 0.5}
        tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 0.55
        tr.wave = {"narrow_top": (0.8, 3.0, 1.2), "narrow_bot": (0.8, 3.0, 1.2)}
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        world += [fleet.group]

        # the paper twin: a fresh 10/10 morning, drawn as ink dots (B02.5-)
        ptr = K.Traffic(rate=0.95, seed=11)
        ptr.closed = {"shortcut"}
        ptr.run(110)

        ev = defaultdict(lambda: 1e9)
        fov0 = float(np.degrees(2 * np.arctan(4.0 / (st0["focal_distance"] * st0["zoom"]))))
        st = {"fov0": fov0, "last": 0.0, "rew": None, "chain": {}, "q": {}, "zip": None, "inj": [], "cam": None, "gone3d": False}

        # ── the paper layer (pinned, invisible until the handover) ────────────────────────
        view = PP.View()
        sheet, town = PP.sheet(), PP.town()
        self.pin(sheet, town)
        view.watch(sheet, town)
        nums = {}
        for name in ("narrow_top", "narrow_bot"):
            for v in range(20, 42, 2):
                nums[(name, v)] = Item(PP.number(name, v))
        for name in ("express_top", "express_bot"):
            nums[(name, 45)] = Item(PP.number(name, 45))
        dots = [Item(m.Dot(radius=0.075, color=PP.PA["ink"])) for _ in range(K.NSLOT)]
        extras = [Item(m.Dot(radius=0.075, color=PP.PA["ink"])) for _ in range(12)]
        you_dot = Item(m.VGroup(m.Dot(radius=0.085, color="#FFFFFF").set_stroke(PP.PA["ink"], 2.5)))
        glyph_at = PP.mid("narrow_top", 0.3)
        glyphs = {"bridge": Item(PP.bridge(np.zeros(3))), "tunnel": Item(PP.tunnel(np.zeros(3))),
                  "lights": Item(PP.lights(np.zeros(3)))}
        thick = Item(PP.road_line("narrow_top", width=11))
        ring45 = Item(m.Circle(radius=0.42).set_stroke(PP.PA["ink"], 2.5))
        fork = Item(m.VGroup(m.Line([0, 0, 0], [0.45, 0.2, 0]).set_stroke(PP.PA["ink"], 2.5),
                             m.Line([0, 0, 0], [0.2, -0.45, 0]).set_stroke(PP.PA["ink"], 2.5)))
        leg_rows = []
        for i, (col, text) in enumerate(((PP.PA["narrow"], "gets slower when busy (20 → 40)"), (PP.PA["express"], "always 45"))):
            sw = m.Line([0, 0, 0], [0.5, 0, 0]).set_stroke(col, 6 if i == 0 else 12)
            leg_rows.append(Item(m.VGroup(sw, PP.T(text, PP.PA["ink"], 26, bold=False).next_to(sw, m.RIGHT, buff=0.18))))
        LEG_AT = tuple(np.array([1.2 + it.mob.width / 2, y, 0.0]) for it, y in zip(leg_rows, (-3.25, -3.7)))
        # the sums, printed beside the map once it moves left (the approved hero_s02 layout)
        sums = []
        for label, parts, y in (("top way", (("20", PP.PA["narrow"]), ("+", PP.PA["muted"]), ("45", PP.PA["express"])), 1.0),
                                ("bottom way", (("45", PP.PA["express"]), ("+", PP.PA["muted"]), ("20", PP.PA["narrow"])), -0.9)):
            row = m.VGroup(*[PP.T(s, c, 46) for s, c in parts], PP.T("=", PP.PA["muted"], 46), PP.T("65", PP.PA["ink"], 54))
            row.arrange(m.RIGHT, buff=0.18).move_to([4.2, y, 0])
            lab = PP.T(label, "#5A544A", 30, bold=False).next_to(row, m.UP, buff=0.2).align_to(row, m.LEFT)
            homes = [p.get_center().copy() for p in row] + [lab.get_center().copy()]
            under = m.Line(row[4].get_corner(m.DL) + [0, -0.12, 0], row[4].get_corner(m.DR) + [0, -0.12, 0]).set_stroke(PP.PA["ink"], 2.5)
            sums.append(([Item(p) for p in row] + [Item(lab)], homes, Item(under), under.get_center().copy()))
        divider = Item(m.Line([-2.0, 0, 0], [2.0, 0, 0]).set_stroke(PP.PA["muted"], 2, opacity=0.6))
        same_box = Item(m.RoundedRectangle(width=1.25, height=2.55, corner_radius=0.2).set_stroke(PP.PA["ink"], 2.5))
        items = list(nums.values()) + dots + extras + [you_dot, thick, ring45, fork, divider, same_box] + \
            list(glyphs.values()) + leg_rows + [it for s in sums for it in s[0] + [s[2]]]
        self.pin(*[it.mob for it in items])
        layer = [sheet, town] + [it.mob for it in items]
        fade(layer, 0.0)

        def you():
            return next((c for c in tr.cars if c.you), None)

        # ── the street demo of B02.4: scripted cars, handed to the traffic once past A ─────
        def demo_cars(t):
            out = []
            st["on_demo"] = 0
            T = ev["chain"]
            for j, slot in enumerate(CHAIN):
                if slot in st["chain"]:
                    continue
                tau = t - T - 0.3 * j
                s = st["chain_s0"] + float(np.interp(tau, CH_T, CH_U)) - 0.72 * j
                v = float(np.interp(tau, CH_T, CH_V))
                if s < N0 - 3.0:
                    continue
                c = K.Car(-slot, "top", s, v, j, slot)
                c.brake = 0.0 <= tau < 0.85
                st["on_demo"] += int(N0 - 1.4 <= s <= N1 + 0.4)
                if s > N1 + 0.4:
                    st["chain"][slot] = True
                    c.id = tr.next_id; tr.next_id += 1; tr.cars.append(c)
                    continue
                out.append(c)
            if st["zip"] is None and t > ev["zip"] - 3.0:
                tau = t - ev["zip"]
                s = N0 + float(np.interp(tau, ZP_T, ZP_U))
                v = float(np.interp(tau, ZP_T, ZP_V))
                if s > N0 - 6.0:
                    c = K.Car(-ZIP, "top", s, v, 2, ZIP)
                    c.brake = 1.45 <= tau < 2.0
                    st["on_demo"] += int(N0 - 1.4 <= s <= N1 + 0.4)
                    if s > N1 + 0.4:
                        st["zip"] = True
                        c.id = tr.next_id; tr.next_id += 1; tr.cars.append(c)
                    else:
                        out.append(c)
            if t >= ev["queue"] - 2.2:
                dt = max(t - st["last"], 0.0)
                Tq = ev["queue"]
                creep = 0.0 if t < ev["line"] else 0.32 * (t - ev["line"]) + 0.12 * np.sin(3.1 * (t - ev["line"]))
                front = N1 - 0.25 + creep
                for i, slot in enumerate(QUEUE):
                    q = st["q"].get(slot)
                    if q == "gone":
                        continue
                    t_in = Tq + 0.2 * i  # passes H's exit then
                    if q is None:
                        start = t_in - 9.0 / 5.0
                        if t < start:
                            continue
                        q = st["q"][slot] = [N0 - 9.0, 5.0]
                    goal = front - 0.56 * i + 0.07 * np.sin(2.6 * t - 0.55 * i) * (t > ev["line"])
                    s, v = q
                    room = goal - s
                    vmax = np.sqrt(max(0.0, 2 * 6.0 * room)) + (0.35 if t > ev["line"] else 0.0)
                    v_new = min(5.0, vmax, v + 3.0 * dt)
                    q[0], q[1] = min(s + v_new * dt, max(goal, s)), v_new
                    c = K.Car(-slot, "top", q[0], q[1], i, slot)
                    c.brake = v_new < v - 0.02 or v_new < 0.3
                    if q[0] > N1 + 0.4:
                        st["q"][slot] = "gone"
                        c.id = tr.next_id; tr.next_id += 1; tr.cars.append(c)
                        continue
                    out.append(c)
            return out

        def queue_count():
            return st.get("on_demo", 0) + sum(1 for v in st["q"].values() if v == "gone" or (isinstance(v, list) and v[0] > K.RT["top"].starts[1] - 0.3))

        # ── camera ──────────────────────────────────────────────────────────────────────
        def camera(t):
            if t < ev["b2"]:  # B02.1: the whole town; widen on the rewind; look home, then work
                fov = st["fov0"] + (44 - st["fov0"]) * ease((t - ev["rewind"]) / 1.9)
                tg = WIDE_AT
                tg = lerp(tg, (-14.0, 2.0, 0.0), ease((t - ev["here"]) / 0.6))
                tg = lerp(tg, (14.0, -2.0, 0.0), ease((t - ev["there"]) / 0.5))
                K.place(self, WIDE_EYE, tg, fov)
            elif t < ev["fly_top"]:  # B02.2: rise to look nearly straight down on both ways
                k = ease((t - ev["b2"] - 0.2) / 1.4)
                e = lerp(WIDE_EYE, MAP_EYE, k)
                e[2] += 4.0 * np.sin(np.pi * k)
                K.place(self, e, lerp((14.0, -2.0, 0.0), MAP_AT, k), 44 + (MAP_FOV - 44) * k)
            elif t < ev["glide_top"]:  # fly down to kerb height at home
                k = ease((t - ev["fly_top"]) / (ev["glide_top"] - ev["fly_top"]))
                e1, t1, _ = glide_pose(GLIDE_TOP, 0.9, True)
                K.place(self, lerp(MAP_EYE, e1, k), lerp(MAP_AT, t1, k), MAP_FOV + (50 - MAP_FOV) * k)
            elif t < ev["glide_bot"]:  # glide along the top way: narrow road, then its highway
                q = 0.9 + (24.0 - 0.9) * trapezoid((t - ev["glide_top"]) / (ev["glide_bot"] - ev["glide_top"] - 0.05))
                e, tg, _ = glide_pose(GLIDE_TOP, q, True)
                K.place(self, e, tg, 50)
            elif t < ev["b3"]:  # the bottom way: its highway, then its narrow road
                q = 8.0 + (36.0 - 8.0) * trapezoid((t - ev["glide_bot"]) / (ev["b2end"] - ev["glide_bot"]))
                e, tg, _ = glide_pose(GLIDE_BOT, q, False)
                st["botcam"] = (e, tg)
                K.place(self, e, tg, 50)
            elif t < ev["b4"]:  # B02.3: lane level on the top highway, crane up, track the cars
                # one continuous move: up off the bottom narrow road, over the plaza, down beside the top highway
                e0, t0_ = st["botcam"]
                k = ease((t - ev["b3"]) / (ev["huge"] + 1.4 - ev["b3"]))
                e = lerp(e0, (3.0, 4.6, 4.2), k)
                e[2] += 3.0 * np.sin(np.pi * k)
                tg = lerp(t0_, (5.0, 8.0, 0.0), ease(min(1.0, 1.3 * k)))
                fov = 50 - 6 * k
                if t > ev["however"]:
                    dx = 1.9 * (t - ev["however"])
                    e, tg = e + (dx, 0, 0), tg + (dx, 0, 0)
                    j = ease((t - ev["minutes"] + 0.6) / 0.9)
                    e, tg = lerp(e, (7.0, 4.3, 4.0), j), lerp(tg, (8.0, 8.0, 0.0), j)
                K.place(self, e, tg, fov)
            elif t < ev["b5"]:  # B02.4: the narrow street, side on
                e, tg, fov = np.array([-11.4, -0.2, 0.95]), np.array([-10.4, 2.0, 0.2]), 38.0
                k = ease((t - ev["short"]) / 1.2)
                e, tg = e + (1.0 * k, 0, 0), tg + (1.0 * k, 0, 0)
                k = ease((t - ev["onelane"]) / 0.8)
                tg, fov = lerp(tg, tg + (0, 0, -0.15), k), fov - 4 * k
                if t >= ev["empty"]:  # follow the one car from home to A
                    zx = st.get("zip_x", -12.6)
                    goal = np.clip(zx, -12.0, -3.5)
                    st["cx"] = st.get("cx", e[0] + 1.0)
                    st["cx"] += (goal - st["cx"]) * min(1.0, (t - st["last"] + 1e-3) / 0.22)
                    k = ease((t - ev["empty"]) / 0.5)
                    e = lerp(e, (st["cx"] - 1.0, -0.2, 0.95), k)
                    tg = lerp(tg, (st["cx"], 2.0, 0.15), k)
                if t >= ev["queue"]:  # the sign in frame while the cars squeeze on
                    k = ease((t - ev["queue"]) / 1.0)
                    e, tg = lerp(e, (-9.3, -0.3, 1.2), k), lerp(tg, (-5.0, 2.45, 0.55), k)
                    fov = fov + (40 - fov) * k
                if t >= ev["line"]:  # pull back: the whole line, home to A
                    k = ease((t - ev["line"]) / 1.2)
                    e, tg = lerp(e, (-8.0, -6.5, 5.0), k), lerp(tg, (-8.0, 2.0, 0.0), k)
                    fov = fov + (44 - fov) * k
                st["b4cam"] = (e, tg, fov)
                K.place(self, e, tg, fov)
            else:  # B02.5: rise straight up to the map view
                e0, t0_, f0 = st["b4cam"]
                k = ease((t - ev["b5"]) / 1.4)
                K.place(self, lerp(e0, (0.0, -0.01, 50.0), k), lerp(t0_, (0.0, 0.0, 0.0), k), f0 + (27 - f0) * k)

        # ── the 3D world per frame ───────────────────────────────────────────────────────
        def roles(t):
            out = []
            for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
                narrow = "narrow" in name
                frac, width, glow = 1.0, 0.06, 1.0
                t_on = ev["narrow"] if narrow else ev["highway"]
                if t_on <= t < ev["settle"]:  # taught: drawn again, wide and bright
                    frac, width, glow = ease((t - t_on) / (0.6 if narrow else 0.9)), 0.22, 1.8
                    if frac < 1.0:
                        out.append(memo(PR.role, name, 1.0, 0.06, 1.0))
                first = name in ("narrow_top", "express_bot")
                tp = ev["order"] + (0.0 if first else 0.3)
                glow += 1.0 * np.exp(-(((t - tp - 0.12) / 0.14) ** 2))
                if name == "narrow_top" and ev["b4"] <= t < ev["b5"]:
                    glow = 1.0 + 0.8 * ease((t - ev["opposite"]) / 0.3)
                    glow = glow - 1.4 * ease((t - ev["opposite"] - 0.5) / 0.4) + 1.4 * ease((t - ev["onelane"]) / 0.3)
                    glow = glow - 1.0 * ease((t - ev["chain"]) / 0.6)
                    glow = max(glow, 0.4)
                if t >= ev["b5"]:
                    width, glow = 0.10, 1.0 + 0.8 * ease((t - ev["b5"]) / 0.8)
                out.append(memo(PR.role, name, round(frac, 2), width, round(glow, 1)))
            return out

        def comets(t):
            out = []
            for key, route, a, b, dur, col in (("two", "top", 20.0, 69.0, 0.9, WHT), ("two2", "bot", 20.0, 64.0, 0.9, WHT)):
                k = (t - ev[key]) / dur
                if 0 <= k <= 1.25:
                    head = a + (b - a) * ease(min(k, 1.0)) + 4.0 * max(0.0, k - 1.0)
                    out.append(memo(ribbon_on, route, round(head - 4.0, 1), round(head, 1), 0.45, col))
            k = (t - ev["long"]) / 0.8
            if 0 <= k <= 1.2:
                head = 35.5 + 31.0 * ease(min(k, 1.0))
                out.append(memo(ribbon_on, "top", round(head - 5.0, 1), round(head, 1), 0.3, BLU))
            k = (t - ev["short"]) / 0.5
            if 0 <= k <= 1.2:
                head = N0 + (N1 - N0) * ease(min(k, 1.0))
                out.append(memo(ribbon_on, "top", round(head - 2.5, 1), round(head, 1), 0.14, AMB))
            return out

        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            # ── the rewind (B02.1): everyone drives backward home, the shortcut un-builds
            T_r = ev["rewind_go"]
            if t >= T_r and st["rew"] is None:
                order = sorted(tr.cars, key=lambda c: c.s)
                n = len(order)
                slots = [19.3 - 0.68 * j for j in range(n)][::-1]  # targets, ascending
                tg = {c.id: min(c.s, q) for c, q in zip(order, slots)}
                mine = you()
                parked = sorted((c for c in order if tg[c.id] > 0.5), key=lambda c: -tg[c.id])
                if mine is not None and len(parked) > 4 and mine in parked:  # you wait fourth in line
                    other = parked[3]
                    tg[mine.id], tg[other.id] = tg[other.id], tg[mine.id]
                st["rew"] = ({c.id: c.s for c in order}, tg)
            if st["rew"] is not None and t < ev["drive"]:
                s0, tg = st["rew"]
                k = ease((t - T_r) / 1.6) ** 1.3
                for c in tr.cars:
                    c.s, c.v, c.brake = s0[c.id] + (tg[c.id] - s0[c.id]) * k, 0.0, False
                if k >= 1.0 and not st.get("parked"):
                    st["parked"] = True
                    tr.cars = [c for c in tr.cars if tg[c.id] > 0.5]
                    for j, c in enumerate(sorted(tr.cars, key=lambda c: -c.s)):
                        c.route = "top" if (c.you or j % 2 == 0) else "bot"
                        c.lane = j % 4
                    tr.closed, tr.barrier, tr.rate = {"shortcut"}, set(), 0.0
                    tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 1.0
                    tr.wave = {"narrow_top": (0.95, 3.3, 1.0), "narrow_bot": (0.95, 3.3, 1.0)}
            elif t >= ev["drive"] or st["rew"] is None:
                if t >= ev["drive"] and tr.rate == 0.0 and t < ev["b3"]:
                    tr.rate = 0.95
                if ev["b3"] <= t and not st.get("demo_prep"):  # B02.3 (off camera): clear the street for the demo
                    st["demo_prep"] = True
                    for c in tr.cars:
                        if c.route == "top" and K.RT["top"].link_at(c.s) == 0:
                            tr.reroute(c, "bot")
                    tr.rate, tr.speed["narrow_top"] = 0.0, 2.4
                    tr.wave.pop("narrow_top", None)
                if ev["however"] <= t < ev["b4"]:  # however many cars: more join the top highway
                    want = 2 * (t >= ev["however"]) + 4 * (t >= ev["however"] + 0.5) + 3 * (t >= ev["however"] + 1.0)
                    if len(st["inj"]) < want:
                        _inject(tr, st)
                if step > 0:
                    tr.run(step)
            # ── draw
            extra = demo_cars(t) if t >= ev["b4"] - 1.0 else []
            for c in extra:
                if c.slot == ZIP:
                    st["zip_x"] = tr.pose(c)[0]
            poses = tr.poses() + [(c.slot, *tr.pose(c), c.brake) for c in extra]
            forced = set()
            if t >= ev["everyone"]:  # every brake lamp in the line, front to back
                n = int((t - ev["everyone"]) / 0.015)
                order = sorted([p for p in poses if p[0] in QUEUE or p[0] in CHAIN], key=lambda p: -p[1])
                forced = {p[0] for p in order[:n]}
            if not st["gone3d"]:
                fleet.update(poses, forced=forced)
            if st["gone3d"]:
                paper(t)
                st["last"] = t
                return
            kids = []
            # the shortcut un-builds: booms up and down into their posts, lines, paving, the 0
            a_up = 1.0 if BOOMS_UP else PR.swing(t, T_r + 0.1)  # S01 may end with the shortcut still open
            sink = 0.8 * ease((t - T_r - 0.6) / 0.4)
            if sink < 0.79:
                lamp = t < T_r and int(t * 2) % 2 == 0 and not BOOMS_UP
                kids.append(memo(PR.booms, round(a_up, 2), round(a_up, 2), bool(lamp), round(sink, 2)))
            lines = 1.0 - ease((t - T_r - 0.9) / 0.5)
            if lines > 0.01:
                kids.append(memo(PR.lines_mob, round(lines, 2), 1.0))
            wipe = 1.0 - ease((t - T_r - 1.1) / 0.7)
            if t < T_r + 1.85:
                kids.append(memo(PR.cover, round(wipe, 2)))
                if wipe > 0.5:
                    kids.append(zero)
            elif not st.get("plaza"):
                st["plaza"] = True
                ground.remove(scen_sc)
                ground.add(scen_no)
            # the trip board from S01 goes dark on 'rewind'
            kids.append(K.trip_board("CARS", ((("+0", K.GRN),),)) if t < ev["dark"] else
                        K.trip_board("TRIP MINUTES", (), title_color="#5A4A2A"))
            # signs: home, work, the two narrow roads
            for key, word, x, y in (("here", "HOME", -14.0, 3.55), ("there", "WORK", 14.0, -3.55)):
                if t >= ev[key]:
                    k = min((t - ev[key]) / 0.3, 1.0)
                    sc = ease(k) * (1 + 0.18 * np.sin(np.pi * k))
                    kids.append(memo(name_sign, word, x, y, round(sc, 2)))
            if ev["b3"] <= t:
                n = queue_count()
                kids.append(memo(demo_sign, 2 * n, n))
            else:
                kids.append(street_signs["narrow_top"])
            kids.append(street_signs["narrow_bot"])
            kids += roles(t) + comets(t)
            if ev["minutes"] <= t < ev["minutes"] + 0.7 and int((t - ev["minutes"]) / 0.12) % 2 == 0:
                kids.append(bright45)
            if not st["gone3d"]:
                mob.remove(*mob.submobjects)
                mob.add(*kids)
                camera(t)
            # ── the paper layer
            if t >= ev["b5"]:
                paper(t)
            st["last"] = t

        def paper(t):
            a = ease((t - ev["b5"] - 1.4) / 0.6)
            if t >= ev["b5"] + 2.0 and not st["gone3d"]:
                st["gone3d"] = True
                fade(layer, 1.0)
                self.remove(*world)
                live.remove(*live.submobjects)
            # the paper camera: push to the narrow line for the icons, back; then left for the sums
            z, off = 1.0, np.zeros(2)
            k = ease((t - ev["push"]) / 0.8) * (1 - ease((t - ev["unpush"]) / 0.9))
            c = np.array([-2.0, 0.4]) * k
            z = 1.0 + 0.25 * k
            off = -c * z
            k2 = ease((t - ev["left"]) / 1.0)
            z, off = z + (0.6 - z) * k2, off + (np.array([-2.75, 0.0]) - off) * k2
            view.set(z, off)
            # traffic dots (the paper twin of the town)
            ptr.run(max(t - st.get("plast", t), 0.0))
            st["plast"] = t
            used = set()
            for c in ptr.cars:
                x, y = K.RT[c.route].xy(c.s)
                if x < toy.H[0] - 0.2 or x > toy.W[0] + 0.2:
                    continue
                p = paper_xy(ptr, c)
                bump = 1.0
                if ev["half"] <= t < ev["half"] + 1.2 and K.RT[c.route].links[K.RT[c.route].link_at(c.s)] == "narrow_top":
                    bump += 0.6 * np.exp(-(((t - ev["half"] - 0.05 * (x + 14) / 1.2 - 0.1) / 0.08) ** 2))
                if ev["same"] <= t < ev["same"] + 0.8:
                    bump += 0.25 * np.sin(np.pi * min(1.0, (t - ev["same"]) / 0.4))
                dots[c.slot].show(view.to(p), view.z * bump)
                used.add(c.slot)
            for i, d in enumerate(dots):
                if i not in used:
                    d.show(None)
            # extras: pile onto the narrow road, then flow on over the highway (B02.5)
            on_narrow = 0
            for i, it in enumerate(extras[:10]):
                s = _extra_s(t, i)
                if s is None or s > TOP.length - 21.5:
                    it.show(None)
                    continue
                if N0 - 1.4 <= s <= N1 + 1.2:
                    on_narrow += 1
                p = paper_xy(ptr, K.Car(0, "top", s, 0, 0, 0))
                it.show(view.to(p), view.z)
            # the two who try the busier way, and give up (B02.6)
            swerve = 0
            for i in range(2):
                p, on = _swerver(t, i)
                it = extras[10 + i]
                if p is None:
                    continue
                swerve += on
                it.show(view.to(p), view.z)
            # your dot: tries the fork, goes top (B02.6 'nobody can beat it')
            if t >= ev["beat"]:
                tau = t - ev["beat"]
                s = N0 - 2.0 + max(0.0, tau - 0.5) * 2.2
                p = paper_xy(ptr, K.Car(0, "top", s, 0, 0, 0))
                if tau < 0.5:
                    p = PP.P(toy.H) + np.array([0.08 * np.sin(tau * 40), 0.06 * np.sin(tau * 31), 0.0])
                you_dot.show(view.to(p), view.z)
            # printed numbers
            top_v = min(40, 20 + 2 * on_narrow + 2 * swerve)
            for (name, v), it in nums.items():
                want = top_v if name == "narrow_top" else (20 if "narrow" in name else 45)
                if v != want:
                    it.show(None)
                    continue
                k = 1.0
                if "narrow" in name:
                    k = max(stamp(t, ev["stamp20"] + (0.0 if name == "narrow_top" else 0.2), 0.2, 0.35), 1.0)
                if name == "express_top" and t >= ev["sametime"]:
                    k = max(stamp(t, ev["sametime"] + 0.6, 0.2, 0.25), 1.0)
                n_, f_, o_ = PP.NUM_AT[name]
                it.show(view.to(PP.mid(n_, f_, o_)), view.z * k)
            # the line thickens on 'narrow road'
            kk = np.sin(np.pi * min(1.0, max(0.0, (t - ev["nr"]) / 0.4)))
            thick.show(view.to(_line_centre("narrow_top")) if kk > 0.01 else None, view.z)
            # icons: bridge, tunnel, junction, then the plain line again
            for key, t0_, t1_ in (("bridge", ev["bridge"], ev["tunnel"]), ("tunnel", ev["tunnel"], ev["junction"]),
                                  ("lights", ev["junction"], ev["justthis"])):
                if t0_ <= t < t1_ + 0.3:
                    k = ease((t - t0_) / 0.25) * (1 - ease((t - t1_) / 0.3))
                    glyphs[key].show(view.to(glyph_at), view.z * max(k, 0.01) * 1.3)
                else:
                    glyphs[key].show(None)
            # the circle round the 45 and the legend rows
            if t >= ev["sametime"] + 0.3:
                r_ = ease((t - ev["sametime"] - 0.3) / 0.4)
                n_, f_, o_ = PP.NUM_AT["express_top"]
                ring45.show(view.to(PP.mid(n_, f_, o_)), view.z * max(r_, 0.01))
            for i, (it, key) in enumerate(zip(leg_rows, ("slower", "sametime"))):
                k = stamp(t, ev[key] + 1.2, 0.16, 0.15)
                it.show(view.to(LEG_AT[i]) if k else None, view.z * max(k, 0.01))
            # the fork mark at home while drivers split up
            fk = ev["split"] <= t < ev["split"] + 2.2 and int((t - ev["split"]) / 0.18) % 2 == 0
            fork.show(view.to(PP.P(toy.H) + [0.25, 0.0, 0.0]) if fk else None, view.z)
            # sums, in driving order; 65 for both ways
            for parts, homes, under, uhome in sums:
                when = [ev["sum20"], ev["plus"], ev["plus"], ev["eq65"], ev["eq65"], ev["sum20"] - 0.3]
                for it, home, t0_ in zip(parts, homes, when):
                    k = stamp(t, t0_, 0.16, 0.3 if it is not parts[-1] else 0.0)
                    if it is parts[4] and ev["same"] <= t < ev["same"] + 0.8:
                        k *= 1 + 0.12 * np.sin(np.pi * min(1.0, (t - ev["same"]) / 0.4))
                    it.show(home if k else None, max(k, 0.01))
                uk = ease((t - ev["eq65"] - 0.2) / 0.3)
                under.show(uhome if uk > 0 else None, 1.0)
            divider.show(np.array([4.2, 0.05, 0.0]) if t >= ev["sum20"] - 0.3 else None)
            bk = ease((t - ev["beat"] - 0.6) / 0.35)
            same_box.show(np.array([sums[0][1][4][0], 0.05, 0.0]) if bk > 0 else None, max(bk, 0.01))
            if not st["gone3d"]:
                fade(layer, a)

        def _line_centre(name):
            return PP.mid(name, 0.5)

        def _extra_s(t, i):
            """Extra dot i: from home onto the narrow road (a pile), then on over the highway."""
            t_in = ev["slower"] + 0.1 * i
            if t < t_in - 0.6:
                return None
            goal = N1 - 0.2 - 0.95 * i
            s = min(N0 - 2.5 + 9.0 * (t - t_in + 0.6), goal)
            if t > ev["drain"]:
                s = goal + 7.0 * max(0.0, t - ev["drain"] - 0.05 * i)
            return s

        def _swerver(t, i):
            """B02.6: two dots crowd onto the top way, then hop back and take the bottom way."""
            t0_ = ev["busier"] + 0.25 * i
            if t < t0_:
                return None, 0
            k_in = ease((t - t0_) / 0.6)
            s_top = N0 - 1.5 + (2.6 - 0.8 * i) * k_in
            if t < ev["switch"]:
                return paper_xy(ptr, K.Car(0, "top", s_top, 0, 0, 0)), int(s_top > N0 - 1.4)
            k_out = ease((t - ev["switch"] - 0.2 * i) / 0.6)
            if k_out < 1.0:
                s = s_top + (N0 - 1.6 - s_top) * k_out
                return paper_xy(ptr, K.Car(0, "top", s, 0, 0, 0)), int(s > N0 - 1.4)
            sb = K.RT["bot"].starts[1] - 0.2 + 2.6 * max(0.0, t - ev["switch"] - 0.2 * i - 0.6)
            if sb > K.RT["bot"].length - 21.5:
                return None, 0
            return paper_xy(ptr, K.Car(0, "bot", sb, 0, 0, 0)), 0

        # ── B02.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.1")
        ev.update(rewind=w[8], rewind_go=w[8] + 0.1, dark=w[13], drive=w[16], here=w[20], there=w[24])
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B02.1")

        # ── B02.2 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.2")
        ev.update(b2=w[0], two=w[3], two2=w[3] + 0.6, narrow=w[13], highway=w[17], order=w[23], settle=w[25],
                  fly_top=w[25] - 0.6, glide_top=w[25] + 0.7, glide_bot=w[37] - 0.05, b2end=w[-1] + 0.4)
        self.beat("B02.2")

        # ── B02.3 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.3")
        ev.update(b3=w[0], huge=w[4] - 0.1, long=w[14], however=w[16], minutes=w[24])
        self.beat("B02.3")

        # ── B02.4 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.4")
        ev.update(b4=w[0], opposite=w[5], short=w[7], onelane=w[12], chain=w[21], empty=w[27], zip=w[27] + 0.5,
                  queue=w[38], line=w[44], everyone=w[51])
        x_c = -9.6  # the chain brakes in the middle of the side view
        st["chain_s0"] = N0 + (x_c - (-12.65))
        self.beat("B02.4")

        # ── B02.5 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.5")
        ev.update(b5=w[0], nr=w[7], push=w[11] - 0.3, bridge=w[13] - 0.05, tunnel=w[15] - 0.05, junction=w[18] - 0.05,
                  justthis=w[23], unpush=w[24] + 0.2, slower=w[27], drain=w[33] - 0.4, sametime=w[35])
        self.beat("B02.5")

        # ── B02.6 ────────────────────────────────────────────────────────────────────
        w = self._words("B02.6")
        ev.update(split=w[2], busier=w[12] - 0.3, switch=w[17], half=w[22], stamp20=w[31], left=w[33] - 0.6,
                  sum20=w[37], plus=w[42], eq65=w[47], same=w[54], beat=w[58])
        self.beat("B02.6")
        live.clear_updaters()
        self.save_state(traffic=ptr.dump(), shortcut=False, booms=None)

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))


def _inject(tr, st):
    """One more car onto the top highway's long run, in the lane with the most room (B02.3)."""
    s_inj = 43.1
    best, room = None, 0.0
    for lane in range(4):
        gaps = [abs(c.s - s_inj) for c in tr.cars if c.route == "top" and c.lane % 4 == lane and abs(c.s - s_inj) < 6]
        g = min(gaps, default=9.0)
        if g > room:
            best, room = lane, g
    if best is None or room < 2.3:
        return
    c = tr.add("top", s_inj, 1.9, lane=best)
    if c is not None:
        st["inj"].append(c.id)
