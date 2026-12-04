"""S03 · One driver at a time (B03.1-B03.7): the planner's drawing, the shortcut built; your drive
across it; the first switcher saves 25; copycats slow both narrow roads; 40 still beats 45, so
everyone switches; every driver now uses both narrow roads: 40 + 0 + 40 = 80, in golden light.
Starts on S02's last frame (the paper map with both 65s) and continues its traffic.
"""

import json
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np
import os

from manimgx.rendering import feed as _FEED

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # the engine's 768 MB default is
# crossed in this scene, and a pressed sweep then frees a mesh a held frame still draws ('unknown shape')

if os.environ.get("SHAPE_DEBUG"):  # trace one engine key: uploads, evictions (debugging 'unknown shape')
    from manimgx.rendering import feed as _F
    _BAD = int(os.environ["SHAPE_DEBUG"])
    _log = []

    def _wrap(name):
        orig = getattr(_F.Feeder, name)

        def f(self, *a, **k):
            r = orig(self, *a, **k)
            key = r[0] if isinstance(r, tuple) else r
            if key == _BAD:
                import traceback
                _log.append((name, self.frames, "".join(traceback.format_stack(limit=8)[-6:-1])))
                print("SHAPEDBG", name, self.frames, _log[-1][2][-900:], flush=True)
            return r
        setattr(_F.Feeder, name, f)

    for _n in ("path", "mesh", "points", "rows", "texture"):
        _wrap(_n)
    _sw = _F.Feeder.sweep

    def _sweep(self, *a, **k):
        stored, dead = self.player.stored()
        if self.frames % 30 == 0:
            print("SHAPEDBG bytes", self.frames, (stored - dead + sum(self.texture_bytes.values())) >> 20, "MB", flush=True)
        had = _BAD in self.sizes
        _sw(self, *a, **k)
        if had and _BAD not in self.sizes:
            print("SHAPEDBG evicted at frame", self.frames, flush=True)
    _F.Feeder.sweep = _sweep

import common as K
import layer as LY
import paper as PP
import props as PR
import signs
import toy
from common import AMB, BLU, RED, WHT, ease, lerp
from layer import HERO, Item, Keys, fade, hero_to_paper, paper_xy, stamp
from props import memo

VD = Path(__file__).resolve().parents[1]
TOP, CUT = K.RT["top"], K.RT["cut"]
N0, N1 = TOP.starts[1] + K.APPROACH, TOP.ends[1] - K.APPROACH
TD = (np.array([0.0, -0.01, 50.0]), np.array([0.0, 0.0, 0.0]), 27.0)  # TOPDOWN_MAP: the paper's alignment
INK, MUTED = PP.PA["ink"], PP.PA["muted"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]


def pose(e, t, f):
    return (np.asarray(e, float), np.asarray(t, float), float(f))


def mix(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + (b[2] - a[2]) * k)


# ── the planner's drawing (board/planner.py, same scale as the paper and the top-down) ───────
def planner_images():
    sys.path.insert(0, str(VD / "board"))
    import planner as PL
    from PIL import Image
    out = []
    for name, link in (("plan_a", False), ("plan_b", True)):
        f = VD / "build" / f"s03_{name}.png"
        if not f.exists():
            im, d = PL.sheet()
            PL.plan(d, shortcut="proposed" if link else None)
            if link:
                a, b = PL.Q(*toy.A), PL.Q(*toy.B)
                mid = ((a[0] + b[0]) / 2 + 70 * PL.KS, (a[1] + b[1]) / 2 - 10 * PL.KS)
                d.text(mid, "NEW LINK", font=PL.font(20), fill=(176, 110, 10), anchor="lm")
            PL.north(d)
            PL.title_block(d, ["CITY ROADS · PLAN 12", "Proposed: new link between the two", "narrow streets, across the plaza",
                               "Status: " + ("approved for construction" if link else "under review")])
            im.resize((PL.W, PL.H), Image.LANCZOS).save(f)
        img = m.ImageMobject(np.asarray(Image.open(f).convert("RGBA")))
        img.scale_to_fit_width(8.0 * 16 / 9)
        out.append(img)
    return out


# ── 3D props ───────────────────────────────────────────────────────────────────────────────
def narrow_sign(name, minutes):
    """A road's sign: its minutes and one lit car place per two minutes (10 cars = 20 MIN)."""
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


class S03Shortcut(ks.Short3D):
    def construct(self):
        st0 = self.load_state("S02Town")
        K.setup_camera(self)
        L = K.Lights(self)
        gold = m.SunLight(np.array(K.LIGHT["golden"][0], float), color=K.LIGHT["golden"][1], intensity=0.0, shadows=False)
        self.add(gold)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        scen_sc, scen_no = toy.scenery(True), toy.scenery(False)
        ground = m.Group(scen_no)
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        zero = signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520)
        self.add(ground, K.paints(), K.sky_ring())

        tr = K.Traffic.load(st0["traffic"], rate=0.95)
        tr.closed, tr.barrier = {"shortcut"}, set()
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "pose": TD, "segs": {}, "you": None, "tick": 0.0, "yaw": None, "a_paper": None,
              "a_plan": None, "rng": np.random.default_rng(5)}

        # keyed values over the whole scene
        paper_a, plan_a, link_a = Keys(1.0), Keys(0.0), Keys(0.0)
        view = Keys(HERO)
        minutes = Keys(20.0)
        cutf = Keys(0.0)  # the share of new drivers taking the shortcut
        gold_k = Keys(0.0)

        # ── the paper layer (pinned), as S02 left it ─────────────────────────────────────
        pv = PP.View()
        sheet, town = PP.sheet(w=52.0, h=17.0, cx=10.0), PP.town(x1=34.0)
        self.pin(sheet, town)
        pv.watch(sheet, town)
        items = []

        def I(mob):
            it = Item(mob)
            items.append(it)
            return it

        nums = {}
        for name in ("narrow_top", "narrow_bot"):
            for v in range(20, 42, 2):
                nums[(name, v)] = I(PP.number(name, v))
        for name in ("express_top", "express_bot"):
            nums[(name, 45)] = I(PP.number(name, 45))
        sc_line = I(PP.road_line("shortcut"))
        SC_AT = PP.P(((toy.A[0] + toy.B[0]) / 2, (toy.A[1] + toy.B[1]) / 2))
        zero_p = I(PP.T("0", SC, 38))
        ZERO_AT = PP.mid("shortcut", 0.5, (0.42, 0.12))
        dots = [I(m.Dot(radius=0.075, color=INK)) for _ in range(K.NSLOT)]
        you_dot = I(m.VGroup(m.Dot(radius=0.085, color="#FFFFFF").set_stroke(INK, 2.5)))
        ghosts = [I(m.Circle(radius=0.075).set_stroke(MUTED, 2)) for _ in range(6)]
        ring45 = I(m.Circle(radius=0.42).set_stroke(INK, 2.5))
        ring0 = I(m.Circle(radius=0.36).set_stroke(INK, 2.5))
        leg = []
        for i, (col, text, w_) in enumerate(((NAR, "gets slower when busy (20 → 40)", 6), (EXP, "always 45", 12),
                                              (SC, "shortcut, 0", 10))):
            sw = m.Line([0, 0, 0], [0.5, 0, 0]).set_stroke(col, w_)
            leg.append(I(m.VGroup(sw, PP.T(text, INK, 26, bold=False).next_to(sw, m.RIGHT, buff=0.18))))
        LEG_AT = [np.array([1.2 + it.mob.width / 2, y, 0.0]) for it, y in zip(leg, (-3.25, -3.7, -4.15))]

        def row(parts, at, label, big=54, lab_col="#5A544A"):
            """A printed sum, built in the hero layout's screen units; returns items and their paper homes."""
            r = m.VGroup(*[PP.T(s, c, big if i == len(parts) - 1 else 46) for i, (s, c) in enumerate(parts)])
            r.arrange(m.RIGHT, buff=0.18).move_to(at)
            lab = PP.T(label, lab_col, 30, bold=False).next_to(r, m.UP, buff=0.2).align_to(r, m.LEFT)
            under = m.Line(r[-1].get_corner(m.DL) + [0, -0.12, 0], r[-1].get_corner(m.DR) + [0, -0.12, 0]).set_stroke(INK, 2.5)
            mobs = list(r) + [lab, under]
            homes = [hero_to_paper(x.get_center()) for x in mobs]
            return [I(x) for x in mobs], homes

        old = [row((("20", NAR), ("+", MUTED), ("45", EXP), ("=", MUTED), ("65", INK)), [4.2, 1.0, 0], "top way"),
               row((("45", EXP), ("+", MUTED), ("20", NAR), ("=", MUTED), ("65", INK)), [4.2, -0.9, 0], "bottom way")]
        old_grey = [row((("20", MUTED), ("+", MUTED), ("45", MUTED), ("=", MUTED), ("65", MUTED)), [4.2, 1.0, 0], "top way", lab_col=MUTED),
                    row((("45", MUTED), ("+", MUTED), ("20", MUTED), ("=", MUTED), ("65", MUTED)), [4.2, -0.9, 0], "bottom way", lab_col=MUTED)]
        yours = row((("20", NAR), ("+", MUTED), ("0", SC), ("+", MUTED), ("20", NAR), ("=", MUTED), ("40", INK)),
                    [4.4, -2.8, 0], "you, by the shortcut")
        saved = I(PP.T("−25", SC, 40))
        X65 = old[0][0][4].home[0]
        divider = I(m.Line([-2.0, 0, 0], [2.0, 0, 0]).set_stroke(MUTED, 2, opacity=0.6))
        DIV_AT = hero_to_paper([4.2, 0.05, 0])
        same_box = I(m.RoundedRectangle(width=1.25, height=2.55, corner_radius=0.2).set_stroke(INK, 2.5))
        before = row((("20", MUTED), ("+", MUTED), ("45", MUTED), ("=", MUTED), ("65", MUTED)), [4.2, 1.0, 0], "before", lab_col=MUTED)
        now = row((("40", NAR), ("+", MUTED), ("0", SC), ("+", MUTED), ("40", NAR), ("=", MUTED), ("80", INK)),
                  [4.4, -0.9, 0], "with the shortcut", big=66)
        plus15 = I(PP.T("+15", PP.PA["jam"], 44))
        # B03.5's comparison, printed on a clean part of the sheet right of the map
        amb_strip = I(m.Line([19.5, 0.9, 0], [26.5, 0.9, 0]).set_stroke(NAR, 10))
        blu_strip = I(m.Line([19.5, -0.9, 0], [26.5, -0.9, 0]).set_stroke(EXP, 15))
        lab_n = I(PP.T("narrow road", MUTED, 28, bold=False))
        lab_h = I(PP.T("highway", MUTED, 28, bold=False))
        cmp_nums = {v: I(PP.T(str(v), NAR, 52)) for v in range(20, 42, 2)}
        cmp45 = I(PP.T("45", EXP, 52))
        cmp_dots = [I(m.Dot(radius=0.075, color=INK)) for _ in range(20)]
        less = [I(PP.T("40", NAR, 64)), I(PP.T("<", INK, 64)), I(PP.T("45", EXP, 64))]
        planA, planB = planner_images()
        stampmob = m.VGroup(m.RoundedRectangle(width=3.1, height=0.9, corner_radius=0.12).set_stroke("#C0392B", 6),
                            PP.T("APPROVED", "#C0392B", 48)).rotate(0.18)
        stamp_it = Item(stampmob)
        plans = [Item(planA), Item(planB)]
        self.pin(*[it.mob for it in items])
        self.pin(planA, planB, stampmob)
        paper_mobs = [sheet, town] + [it.mob for it in items]

        # where S02 left your white dot (it tried the top way on 'nobody can beat it')
        b6 = json.loads((VD / "build" / "beats" / "S02Town.json").read_text())[-1]
        tau_end = b6["end"] + 0.3 - b6["words"][58][1]
        YOU0 = paper_xy("top", N0 - 2.0 + max(0.0, tau_end - 0.5) * 2.2)

        def you():
            return next((c for c in tr.cars if c.you), None)

        # ── the camera: segments, each easing from the pose it starts at ───────────────
        segs = []

        def seg(t0, fn):
            segs.append((t0, fn))

        def start_pose(key):
            return st["segs"].setdefault(key, st["pose"])

        def chase_pose(t, lift=0.0):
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
            back, z, fov = 1.5 + 2.0 * lift, 0.75 + 2.25 * lift, 46 + 6 * lift
            e = np.r_[np.array([x, y]) - back * u + 0.3 * left * (1 - lift), z]
            tg = np.r_[np.array([x, y]) + (3.0 - 0.5 * lift) * u, 0.1]
            return pose(e, tg, fov)

        def camera(t):
            fn = None
            for t0, f in segs:
                if t >= t0:
                    fn = (t0, f)
            p = fn[1](t) if fn else TD
            st["pose"] = p
            K.place(self, *p)

        def ease_from(key, t0, dur, goal):
            """A segment that eases from wherever the camera was at t0 to `goal` (a pose or a function)."""
            def f(t):
                a = start_pose(key)
                g = goal(t) if callable(goal) else goal
                return mix(a, g, ease((t - t0) / dur))
            return f

        # ── per frame ────────────────────────────────────────────────────────────────────
        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            # traffic: shares, the switching mornings, speeds from the minutes
            f = float(cutf(t)[0])
            tr.share = {"top": (1 - f) / 2, "bot": (1 - f) / 2, "cut": f} if f > 0 else {"top": 0.5, "bot": 0.5}
            mins = float(minutes(t)[0])
            tr.speed["narrow_top"] = tr.speed["narrow_bot"] = 20.0 / mins
            amp = 0.95 * min(1.0, (mins - 20) / 15)
            tr.wave = {"narrow_top": (amp, 3.2, 1.1), "narrow_bot": (amp, 3.2, 1.1)} if amp > 0.02 else {}
            warp = 5.0 if (E("warp1") <= t < E("warp1_end") or E("warp2") <= t < E("warp2_end")) else 1.0
            if f > 0 and t - st["tick"] > 0.5:  # each 'morning', some drivers try the shortcut
                st["tick"] = t
                for c in tr.cars:
                    r = K.RT[c.route]
                    i = r.link_at(c.s)
                    if c.route != "cut" and not c.you and i == 0 and st["rng"].random() < f:
                        tr.reroute(c, "cut")
                    elif c.route == "top" and not c.you and i == 1 and st["rng"].random() < f * 0.5:
                        tr.reroute(c, "cut")
            if t >= E("long") and not st.get("second"):  # 'not for long': a second driver turns onto the shortcut
                st["second"] = True
                q = [c for c in tr.cars if c.route == "top" and tr.link(c) == "narrow_top" and not c.you]
                if q:
                    tr.reroute(max(q, key=lambda c: c.s), "cut")
            if step > 0:
                tr.run(step * warp)
            # brake lamps down the narrow_top queue on 'for everyone'
            forced = set()
            if E("everyone4") <= t < E("everyone4") + 1.5:
                q = sorted((c for c in tr.cars if tr.link(c) == "narrow_top"), key=lambda c: -c.s)
                forced = {c.slot for c in q[: int((t - E("everyone4")) / 0.05)]}
            covered = float(paper_a(t)[0]) > 0.999 or float(plan_a(t)[0]) > 0.999
            if not covered:  # hidden under the paper: no uploads (see the BUDGET note at the top)
                fleet.update(tr.poses(), forced=forced)
            # the shortcut is built
            kids = []
            if t >= E("build") and not st.get("built"):
                st["built"] = True
                ground.remove(scen_no)
                ground.add(scen_sc)
            if t >= E("build"):
                wipe = ease((t - E("build")) / 0.8)
                if wipe < 0.999:
                    kids.append(memo(PR.cover, round(wipe, 2)))
                frac = ease((t - E("build") - 0.5) / 0.6)
                glow = 1.0 + 0.8 * np.exp(-(((t - E("hold")) / 0.6) ** 2)) + 0.8 * np.exp(-(((t - E("short")) / 0.3) ** 2))
                if E("short") <= t < E("short") + 0.25:
                    frac = ease((t - E("short")) / 0.25)
                if frac > 0.01:
                    kids.append(memo(PR.lines_mob, round(frac, 2), round(glow, 1)))
                sink = 0.8 * (1 - ease((t - E("build") - 0.7) / 0.45))
                kids.append(memo(PR.booms, 1.0, 1.0, False, round(sink, 2)))
            if t >= E("zero"):
                kids.append(zero)
            # role lines: pulses where the shortcut joins; highways dim when skipped / empty
            for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
                glow = 1.0
                if name == "narrow_top":
                    glow += 0.9 * abs(np.sin(np.pi * min(2.0, max(0.0, (t - E("endtop")) / 0.35))))
                    glow += 0.8 * ease((t - E("one")) / 0.4) * (1 - ease((t - E("one") - 2.0) / 0.5))
                if name == "narrow_bot":
                    glow += 0.9 * abs(np.sin(np.pi * min(2.0, max(0.0, (t - E("startbot")) / 0.35))))
                if "narrow" in name:
                    glow += 0.8 * abs(np.sin(np.pi * min(2.0, max(0.0, (t - E("both")) / 0.3))))
                if "express" in name:
                    if E("skip") <= t < E("b3"):
                        glow = 1.0 + 0.8 * ease((t - E("skip")) / 0.3) - 1.45 * ease((t - E("skip") - 0.5) / 0.5)
                    if t >= E("everyone6"):
                        glow = 1.0 - 0.8 * ease((t - E("everyone6")) / 0.8)
                kids.append(memo(PR.role, name, 1.0, 0.06, round(max(glow, 0.2), 1)))
            # light pulses and route traces
            k = (t - E("third")) / 0.9
            if 0 <= k <= 1.25:
                head = 20.0 + 35.0 * ease(min(k, 1.0)) + 4.0 * max(0.0, k - 1.0)
                kids.append(memo(ribbon_on, "cut", round(head - 4.0, 1), round(head, 1), 0.3, WHT))
            for key, route, end in (("one", "top", 67.0), ("both", "cut", 53.5)):
                k = (t - E(key)) / 0.6
                fade_k = 1 - ease((t - E(key) - 2.2) / 0.5)
                if k >= 0 and fade_k > 0.02:
                    head = 20.0 + (end - 20.0) * ease(min(k, 1.0))
                    w_ = 0.25 * max(fade_k, 0.05)
                    kids.append(memo(ribbon_on, route, 20.0, round(head, 1), round(w_, 2), WHT))
            # signs and the trip board
            mins_i = int(round(mins / 2) * 2)
            kids += [memo(narrow_sign, "narrow_top", mins_i), memo(narrow_sign, "narrow_bot", mins_i)]
            kids.append(K.trip_board("TRIP MINUTES", ((("80", RED),),)) if t >= E("gold")
                        else K.trip_board("TRIP MINUTES", (), title_color="#5A4A2A"))
            if not covered:
                stage.show(kids)
            # golden light
            g = float(gold_k(t)[0])
            e0, i0, f0 = L.base
            L.key.intensity, gold.intensity = i0 * (1 - g), 1.3 * g
            L.env.intensity = e0 * (1 - 0.2 * g)
            camera(t)
            if covered:  # keep 3D out of the paper
                K.place(self, (0.0, 0.0, 2.0), (0.0, 0.001, 100.0), 27)
            paper(t)
            st["last"] = t

        def paper(t):
            # the planner sheet
            pa_ = float(plan_a(t)[0])
            slide = 14.3 * (1 - ease((t - E("b1")) / 0.4))
            if pa_ > 0.001:
                plans[0].show(np.array([slide, 0.0, 0.0]))
                lk = float(link_a(t)[0])
                plans[1].show(np.array([slide, 0.0, 0.0]) if lk > 0.001 else None)
                if st["a_plan"] != (round(pa_, 3), round(lk, 3)):
                    st["a_plan"] = (round(pa_, 3), round(lk, 3))
                    planA.set_opacity(max(pa_, 0.004))
                    planB.set_opacity(max(pa_ * lk, 0.004))
                    fade([stampmob], pa_)
                ks_ = stamp(t, E("approved"), 0.15, 0.6)
                stamp_it.show(np.array([4.6 + slide, -2.25, 0.0]) if ks_ else None, max(ks_, 0.01))
            else:
                for it in plans + [stamp_it]:
                    it.show(None)
            a = float(paper_a(t)[0])
            if st["a_paper"] != round(a, 3):
                st["a_paper"] = round(a, 3)
                fade(paper_mobs, a)
            if a < 0.001:
                return
            z, ox, oy = view(t)
            pv.set(z, (ox, oy))
            col = z / HERO[0]  # the sums column was built at the hero zoom

            def mp(it, p, k=1.0):  # a map item at paper point p
                it.show(pv.to(p) if (k and p is not None) else None, z * k)

            def cp(it, p, k=1.0):  # a column item (sums) printed at paper point p
                it.show(pv.to(p) if (k and p is not None) else None, col * k)

            # traffic dots
            used = set()
            for c in tr.cars:
                x, y = K.RT[c.route].xy(c.s)
                if x < toy.H[0] - 0.2 or x > toy.W[0] + 0.2 or (c.you and E("b3") <= t):
                    continue
                bump = 1.0
                if E("twice") <= t < E("twice") + 1.2 and tr.link(c) in ("narrow_top", "narrow_bot"):
                    bump += 0.6 * np.exp(-(((t - E("twice") - 0.04 * (x + 14) - 0.1) / 0.08) ** 2))
                if E("crowd") <= t < E("crowd") + 1.2 and tr.link(c) in ("narrow_top", "narrow_bot"):
                    bump += 0.6 * np.exp(-(((t - E("crowd") - 0.04 * (x + 14) - 0.1) / 0.08) ** 2))
                mp(dots[c.slot], paper_xy(c.route, c.s), bump)
                used.add(c.slot)
            for i, d in enumerate(dots):
                if i not in used:
                    d.show(None)
            # your white dot: as S02 left it, then the zig-zag in B03.3
            if t < E("b1") + 0.4:
                mp(you_dot, YOU0)
            elif E("first") <= t:
                keys = [(E("first"), 20.0), (E("twenty"), CUT.starts[2]), (E("then") + 0.25, CUT.starts[3]),
                        (E("saved"), CUT.starts[4] - 0.4)]
                ts_, ss_ = zip(*keys)
                s = float(np.interp(t, ts_, ss_))
                p = paper_xy("cut", s)
                bounce = 0.0
                if E("saved") <= t < E("saved") + 0.5:
                    bounce = 0.12 * np.sin(np.pi * (t - E("saved")) / 0.5)
                mp(you_dot, p + np.array([0.0, bounce, 0.0]))
            else:
                you_dot.show(None)
            # printed numbers
            mins = float(minutes(t)[0])
            twitch = 1.0 + (0.08 * np.sin(40 * (t - E("long"))) if E("long") <= t < E("long") + 0.8 else 0.0)
            for (name, v), it in nums.items():
                if "narrow" in name:
                    want = int(round(mins / 2) * 2)
                    if v != want:
                        it.show(None)
                        continue
                    k = max(stamp(t, E("forty7"), 0.2, 0.35), 1.0) * twitch
                else:
                    k = 1.0
                n_, f_, o_ = PP.NUM_AT[name]
                mp(it, PP.mid(n_, f_, o_), k)
            n_, f_, o_ = PP.NUM_AT["express_top"]
            mp(ring45, PP.mid(n_, f_, o_))
            built = t >= E("paper_sc")
            mp(sc_line, SC_AT, 1.0 if built else 0)
            mp(zero_p, ZERO_AT, 1.0 if built else 0)
            r0 = ease((t - E("jams") - 0.2) / 0.4) * (1 + 0.25 * np.sin(np.pi * min(1.0, max(0.0, (t - E("strange")) / 0.25))))
            mp(ring0, ZERO_AT, r0 if r0 > 0.01 else 0)
            for i, gh in enumerate(ghosts):  # cars across the shortcut: its 0 never moves
                k = (t - E("jams") - 0.15 * i) / 0.7
                mp(gh, paper_xy("cut", CUT.starts[2] + (CUT.starts[3] - CUT.starts[2]) * k) if 0 <= k <= 1 else None)
            for i, it in enumerate(leg):
                k = 1.0 if i < 2 else stamp(t, E("legend3"), 0.16, 0.15)
                mp(it, LEG_AT[i], k)
            # the sums column
            grey = t >= E("forty3")
            swap = t >= E("b7")
            for j, ((its, homes), (gits, ghomes)) in enumerate(zip(old, old_grey)):
                for it, h in zip(its, homes):
                    cp(it, h, 0 if (grey or swap) else 1.0)
                for it, h in zip(gits, ghomes):
                    cp(it, h, 1.0 if (grey and not swap) else 0)
            cp(divider, DIV_AT, 0 if swap else 1.0)
            cp(same_box, hero_to_paper([X65, 0.05, 0]), 0 if t >= E("b1") + 0.4 else 1.0)
            its, homes = yours
            when = [E("twenty"), E("then") - 0.1, E("then") - 0.1, E("more"), E("more"), E("forty3"), E("forty3"),
                    E("twenty") - 0.3, E("forty3") + 0.2]
            for it, h, t0_ in zip(its, homes, when):
                cp(it, h, 0 if swap else stamp(t, t0_, 0.16, 0.3 if it is not its[7] else 0.0))
            cp(saved, homes[6] + np.array([0.0, -1.0, 0.0]), 0 if swap else stamp(t, E("saved"), 0.16, 0.3))
            its, homes = before
            for it, h in zip(its, homes):
                cp(it, h, 1.0 if swap else 0)
            its, homes = now
            when = [E("trip40"), E("plus40"), E("plus40"), E("plus40"), E("plus40"), E("eighty"), E("eighty"),
                    E("trip40") - 0.3, E("eighty") + 0.25]
            for it, h, t0_ in zip(its, homes, when):
                cp(it, h, stamp(t, t0_, 0.16, 0.45 if it is its[6] else 0.3))
            cp(plus15, homes[6] + np.array([0.0, -1.25, 0.0]), stamp(t, E("fifteen"), 0.16, 0.3))
            # B03.5: the comparison strips
            on = E("keep") <= t
            mp(amb_strip, np.array([23.0, 0.9, 0.0]), 1.0 if on else 0)
            mp(lab_n, np.array([19.5 + 0.9, 1.45, 0.0]), 1.0 if on else 0)
            on_b = E("worse") <= t
            mp(blu_strip, np.array([23.0, -0.9, 0.0]), 1.0 if on_b else 0)
            mp(lab_h, np.array([19.5 + 0.6, -0.35, 0.0]), 1.0 if on_b else 0)
            mp(cmp45, np.array([27.5, -0.9, 0.0]), 1.0 if on_b else 0)
            n_eff = 10 + 10 * ease((t - E("packed")) / 1.2)
            n_show = int(np.ceil(n_eff - 1e-6)) if on else 0
            for i, d in enumerate(cmp_dots):
                if i < n_show:
                    bump = 1.0 + 0.6 * np.exp(-(((t - E("town") - 0.04 * i - 0.1) / 0.08) ** 2))
                    mp(d, np.array([19.5 + 7.0 * (i + 0.5) / n_eff, 0.9, 0.0]), bump)
                else:
                    d.show(None)
            v = int(round(n_eff)) * 2
            for vv, it in cmp_nums.items():
                k = (1.0 + 0.35 * ease((t - E("forty5")) / 0.2) - 0.0) if vv == 40 else 1.0
                mp(it, np.array([27.5, 0.9, 0.0]), k if (on and vv == v) else 0)
            for i, it in enumerate(less):
                mp(it, np.array([22.0 + 1.05 * i, -2.55, 0.0]), stamp(t, E("beats") + 0.12 * i, 0.15, 0.3) if t < E("b6") else 0)

        # ── B03.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.1")
        b1 = w[0]
        ev.update(b1=b1, approved=w[4] + 0.55, build=w[6], endtop=w[10], startbot=w[18], short=w[24], zero=w[31],
                  hold=w[37], paper_sc=w[37] + 1.4, jams=w[45], legend3=1e9, strange=w[51])
        plan_a.to(b1, 0.01, 1.0)
        paper_a.to(b1 + 0.4, 0.01, 0.0)
        view.to(b1 + 0.42, 0.01, (1.0, 0.0, 0.0))
        link_a.to(w[4], 0.5, 1.0)
        plan_a.to(w[4] + 0.95, 0.5, 0.0)
        seg(0.0, lambda t: TD)
        seg(w[4] + 1.45, ease_from("dive", w[4] + 1.45, 1.4, pose((4.5, -6.5, 3.2), (0, 0, 0.2), 42)))
        seg(w[10], ease_from("A", w[10], 0.9, pose((0.2, 1.4, 1.2), (-5.0, 2.0, 0.1), 44)))
        seg(w[18], ease_from("B", w[18], 1.0, pose((-0.2, -1.4, 1.2), (5.0, -2.0, 0.1), 44)))
        seg(w[23], ease_from("mouth", w[23], 0.9, pose((-3.1, 3.1, 0.7), (0.4, -0.4, 0.1), 44)))
        seg(w[37], ease_from("rise1", w[37], 1.3, TD))
        paper_a.to(w[37] + 1.35, 0.55, 1.0)
        view.to(w[45] - 0.2, 0.8, (1.4, 0.0, 0.0))
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B03.1")

        # ── B03.2 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.2")
        b2 = w[0]
        view.to(b2 - 0.7, 0.6, (1.0, 0.0, 0.0))
        paper_a.to(b2, 0.6, 0.0)
        ev.update(b2=b2, third=w[4], skip=w[22])
        tr.closed = set()
        target = N1 + 0.5 - 0.9 * (w[11] - b2)
        cands = [c for c in tr.cars if c.route == "top" and tr.link(c) == "narrow_top"]
        if cands:
            mine = min(cands, key=lambda c: abs(c.s - target))
            tr.make_you(mine)
            tr.reroute(mine, "cut")
        seg(b2, lambda t: TD)
        seg(b2 + 0.6, ease_from("spiral", b2 + 0.6, 1.3, lambda t: chase_pose(t)))
        seg(w[22], ease_from("lift", w[22], 0.9, lambda t: chase_pose(t, 1.0)))
        seg(w[25], ease_from("drop", w[25], 0.8, lambda t: chase_pose(t)))
        self.beat("B03.2")

        # ── B03.3 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.3")
        b3 = w[0]
        ev.update(b3=b3, first=w[3], crowd=w[13], twenty=w[18], then=w[20], more=w[21], forty3=w[23], saved=w[30],
                  long=w[41], legend3=w[17])
        seg(b3, ease_from("rise3", b3, 1.0, TD))
        paper_a.to(b3 + 0.9, 0.5, 1.0)
        view.to(w[15] - 0.4, 1.0, HERO)
        self.beat("B03.3")
        # 'not for long': a second driver turns onto the shortcut behind you (B03.4 counts it)

        # ── B03.4 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.4")
        b4 = w[0]
        view.to(b4, 0.7, (1.0, 0.0, 0.0))
        paper_a.to(b4 + 0.7, 0.5, 0.0)
        cutf.to(b4, 0.5, 0.12)
        cutf.to(w[15], w[33] - w[15], 0.5)
        minutes.to(w[15], w[33] - w[15], 30.0)
        ev.update(b4=b4, warp1=w[15], warp1_end=w[33], everyone4=w[35])
        seg(b4, lambda t: TD)
        seg(b4 + 1.2, ease_from("jA", b4 + 1.2, 1.3, pose((-1.0, -5.5, 9.0), (-0.6, 1.2, 0.0), 40)))
        seg(w[15], ease_from("signs", w[15], 2.2, pose((-15.5, -7.5, 7.0), (2.5, -0.2, 0.6), 44)))
        seg(w[31], lambda t: pose((-1.5, 5.0, 0.5), (-4.0, 2.0, 0.2), 48))
        self.beat("B03.4")

        # ── B03.5 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.5")
        b5 = w[0]
        ev.update(b5=b5, keep=w[4], worse=w[8], packed=w[17], town=w[20], forty5=w[29], beats=w[33])
        seg(b5, ease_from("rise5", b5, 1.0, TD))
        paper_a.to(b5 + 0.85, 0.45, 1.0)
        view.to(w[4], 1.2, (1.0, -23.0, 0.0))
        view.to(w[38] - 0.6, 1.0, (1.0, 0.0, 0.0))
        paper_a.to(w[38] + 0.45, 0.5, 0.0)
        cutf.to(w[38], 1.0, 0.75)
        minutes.to(w[38], 2.0, 34.0)
        seg(w[38] + 0.4, lambda t: TD)
        seg(w[38] + 0.95, ease_from("lowA", w[38] + 0.95, 1.4, pose((-4.2, 2.6, 0.5), (-1.2, 1.2, 0.15), 46)))
        self.beat("B03.5")

        # ── B03.6 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.6")
        b6_ = w[0]
        ev.update(b6=w[0], everyone6=w[3], warp2=w[3], warp2_end=w[9], one=w[18], both=w[26])
        cutf.to(w[3], 0.3, 1.0)
        minutes.to(w[3], 1.5, 40.0)
        seg(w[3], ease_from("high", w[3], 1.3, pose((0.0, -16.0, 34.0), (0.0, 0.0, 0.0), 40)))
        seg(w[9], ease_from("queue6", w[9], 1.4,
                            lambda t: pose((-11.4 + 0.5 * max(0.0, t - w[9] - 1.4), -0.2, 0.95),
                                           (-10.4 + 0.5 * max(0.0, t - w[9] - 1.4), 2.0, 0.2), 38)))
        seg(w[18], lambda t: pose((-4.0, -27.0, 14.0), (0.0, 0.5, 0.0), 44))
        self.beat("B03.6")
        for c in tr.cars:  # everyone has switched
            if c.route != "cut":
                tr.reroute(c, "cut")

        # ── B03.7 ────────────────────────────────────────────────────────────────────
        w = self._words("B03.7")
        b7 = w[0]
        ev.update(b7=b7, twice=w[5], forty7=w[13], trip40=w[22], plus40=w[23], eighty=w[25], fifteen=w[27], gold=w[30])
        seg(b7, ease_from("rise7", b7, 1.0, TD))
        paper_a.to(b7 + 0.85, 0.45, 1.0)
        view.to(w[18] - 1.2, 1.0, HERO)
        view.to(w[29] + 0.1, 0.8, (1.0, 0.0, 0.0))
        paper_a.to(w[29] + 0.9, 0.5, 0.0)
        gold_k.to(w[29] + 0.9, 1.2, 1.0)
        seg(w[29] + 0.85, lambda t: TD)
        seg(w[29] + 1.4, ease_from("hero", w[29] + 1.4, 1.5,
                                   lambda t: pose(lerp((-14.0, -12.0, 8.0), (-12.0, -11.0, 7.0), min(1.0, max(0.0, t - w[29] - 2.9) / 6.0)),
                                                  (-3.0, 1.0, 0.0), 42)))
        self.beat("B03.7")
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), booms=1.0, light="golden")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
