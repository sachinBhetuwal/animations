"""S07 · Real cities (B07.1-B07.5): does it happen in real cities? Stories: Stuttgart (1969 textbook),
New York's 42nd Street on Earth Day 1990, Seoul's Cheonggye overpass torn down for a stream; then the
2008 model of Boston, London and New York. Starts on S06's last frame (the drawing and the chip).
Photos are prints on the paper (credits in assets/media/CREDITS.md) with ink drawn over them.
Calm camera (memory calm-camera): one slow move per idea, plain dissolves.
"""

import heapq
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
import s06_springs as S6
import signs
import toy
from common import AMB, ease, lerp
from layer import HERO, Item, Keys, fade, stamp
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
NAR, EXP, SC = PP.PA["narrow"], PP.PA["express"], PP.PA["shortcut"]
MEDIA = K.VD / "assets" / "media"
pl, fillet = S6.pl, S6.fillet


def pose(e, t, f):
    return (np.asarray(e, float), np.asarray(t, float), float(f))


def mix(a, b, k):
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k), a[2] + (b[2] - a[2]) * k)


# ── prints ───────────────────────────────────────────────────────────────────────────────────
def photo(name, maxw, maxh, grade=None):
    """A photo as a print: the image, and its white border as a frame stroke (images draw under
    every vector shape, so the border cannot be a filled card)."""
    from PIL import Image, ImageEnhance
    im = Image.open(MEDIA / name).convert("RGB")
    if grade == "warm":
        im = ImageEnhance.Color(im).enhance(0.8)
        a = np.asarray(im, np.float32)
        a = a * np.array([1.06, 1.0, 0.88])
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.thumbnail((1600, 1600))
    rgba = np.dstack([np.asarray(im, np.uint8), np.full(im.size[::-1], 255, np.uint8)])
    img = m.ImageMobject(rgba)
    ar = im.width / im.height
    w = min(maxw, maxh * ar)
    img.scale_to_fit_width(w)
    h = w / ar
    shadow = m.Rectangle(width=w + 0.34, height=h + 0.34).set_fill(opacity=0).set_stroke("#000000", 14, opacity=0.14).shift([0.1, -0.12, 0])
    card = m.Rectangle(width=w + 0.17, height=h + 0.17).set_fill(opacity=0).set_stroke("#FFFFFF", 16)
    return m.VGroup(shadow, card), img, w, h


class Print:
    """A photo print on the paper: slides in, settles, pushes in slowly; maps photo fractions
    (u right, v down) to the screen so ink can be drawn on it."""

    def __init__(self, scene, I, name, maxw, maxh, at, grade=None):
        fr, img, self.w, self.h = photo(name, maxw, maxh, grade)
        self.fr, self.img = I(fr), I(img)
        self.at = np.array([at[0], at[1], 0.0])
        self.c, self.k, self.a = self.at.copy(), 1.0, 0.0

    def pose(self, t, t_in, push_dur, t_out=1e9, from_x=9.0, out_x=-16.0, push=0.05):
        k = ease((t - t_in) / 0.7)
        o = ease((t - t_out) / 0.7)
        self.c = self.at + np.array([from_x * (1 - k) + out_x * o, 0.0, 0.0])
        self.k = 1.0 + push * ease((t - t_in - 0.5) / push_dur)
        self.on = t >= t_in and o < 0.999

    def show(self, a=1.0):
        if not self.on or a < 0.01:
            self.fr.show(None)
            self.img.show(None)
            return
        self.fr.show(self.c, self.k)
        self.img.show(self.c, self.k)
        self.img.mob.set_opacity(a)
        if abs(a - self.a) > 0.01:
            fade([self.fr.mob], a)
            self.a = a

    def xy(self, u, v):
        return self.c + np.array([(u - 0.5) * self.w * self.k, (0.5 - v) * self.h * self.k, 0.0])

    def line(self, uv):
        return np.array([self.xy(u, v)[:2] for u, v in uv])


def barrier_mark(c, ang, s, a):
    """A flat striped barrier mark (red and white bars) centred at c."""
    out = []
    d = np.array([np.cos(ang), np.sin(ang)])
    for i in range(4):
        p0 = c[:2] + d * s * (-0.4 + 0.2 * i)
        p1 = p0 + d * s * 0.2
        out.append(pl([p0, p1], JAM if i % 2 == 0 else "#FFFFFF", 12 * s, a))
    out.insert(0, pl([c[:2] - d * s * 0.43, c[:2] + d * s * 0.43], INK, 16 * s, a))
    return out


def run_dots(path, n, t, speed, a, phase=0.0, bunch=0.0, r=0.06, color=INK):
    """n dots running along a path (screen points); bunch 0..1 squeezes them together, slowed."""
    p = np.asarray(path, float)
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    L = seg[-1]
    out = []
    for j in range(n):
        s0 = (t * speed + j * L / n + phase) % L
        if bunch > 0:
            s0 = s0 * (1 - 0.55 * bunch) + 0.45 * L * bunch
        xy = np.array([np.interp(s0, seg, p[:, 0]), np.interp(s0, seg, p[:, 1])])
        out.append(m.Dot([xy[0], xy[1], 0], radius=r, color=color).set_opacity(a))
    return out


# ── the 2008 model: three simplified networks (our own drawings) ─────────────────────────────
def network(kind):
    """Nodes and edges in a 3.6 box; a start and an end."""
    if kind == "nyc":
        xs, ys = np.linspace(-1.5, 1.5, 6), np.linspace(-1.5, 1.5, 7)
        nodes = [(x, y) for x in xs for y in ys]
        idx = {p: i for i, p in enumerate(nodes)}
        E = []
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                if i + 1 < len(xs):
                    E.append((idx[(x, y)], idx[(xs[i + 1], y)]))
                if j + 1 < len(ys):
                    E.append((idx[(x, y)], idx[(x, ys[j + 1])]))
        # Broadway: a diagonal across the grid
        bw = [idx[(xs[i], ys[i])] for i in range(6)]
        E += list(zip(bw, bw[1:]))
        return np.array(nodes), E, idx[(xs[0], ys[0])], idx[(xs[5], ys[6])]
    if kind == "london":
        nodes, E = [(0.0, 0.0)], []
        rings = (0.75, 1.5)
        n = 8
        for r in rings:
            for k in range(n):
                q = 2 * np.pi * k / n + np.pi / 8
                nodes.append((r * np.cos(q), r * np.sin(q)))
        for k in range(n):
            a1, a2 = 1 + k, 1 + n + k
            E += [(0, a1), (a1, a2), (a1, 1 + (k + 1) % n), (a2, 1 + n + (k + 1) % n)]
        return np.array(nodes), E, 1 + n + 4, 1 + n + 0
    rng = np.random.default_rng(4)  # boston: an irregular web
    xs, ys = np.linspace(-1.5, 1.5, 5), np.linspace(-1.5, 1.5, 5)
    nodes = [(x + rng.uniform(-0.22, 0.22), y + rng.uniform(-0.22, 0.22)) for x in xs for y in ys]
    E = []
    for i in range(5):
        for j in range(5):
            a_ = i * 5 + j
            if i < 4 and rng.random() > 0.12:
                E.append((a_, a_ + 5))
            if j < 4 and rng.random() > 0.12:
                E.append((a_, a_ + 1))
            if i < 4 and j < 4 and rng.random() > 0.6:
                E.append((a_, a_ + 6))
    return np.array(nodes), E, 0, 24


def shortest(nodes, E, s, e, banned=()):
    adj = {}
    for a_, b_ in E:
        if (a_, b_) in banned or (b_, a_) in banned:
            continue
        d = float(np.linalg.norm(nodes[a_] - nodes[b_]))
        adj.setdefault(a_, []).append((b_, d))
        adj.setdefault(b_, []).append((a_, d))
    dist, prev, h = {s: 0.0}, {}, [(0.0, s)]
    while h:
        d, u = heapq.heappop(h)
        if u == e:
            break
        if d > dist.get(u, 1e9):
            continue
        for v, w in adj.get(u, []):
            if d + w < dist.get(v, 1e9):
                dist[v], prev[v] = d + w, u
                heapq.heappush(h, (d + w, v))
    path, u = [e], e
    while u != s:
        u = prev[u]
        path.append(u)
    return path[::-1]


CITY_X = {"boston": -4.6, "london": 0.0, "nyc": 4.6}
CITY_NAME = {"boston": "Boston", "london": "London", "nyc": "New York"}
NET_Y = 0.15


def city_parts(kind):
    nodes, E, s, e = network(kind)
    r1 = shortest(nodes, E, s, e)
    mid = len(r1) // 2
    closed = (r1[mid - 1], r1[mid])
    r2 = shortest(nodes, E, s, e, banned=(closed,))
    reds = [closed, (r1[1], r1[2]) if len(r1) > 3 else closed, (r1[-3], r1[-2]) if len(r1) > 3 else closed]
    return nodes, E, r1, r2, closed, reds


CITIES = {k: city_parts(k) for k in CITY_X}


def city_draw(kind, t, v, a):
    """One network: drawn in, the trip, red streets, the closed one, the quicker trip, its dial."""
    nodes, E, r1, r2, closed, reds = CITIES[kind]
    ox = np.array([CITY_X[kind], NET_Y])
    P = lambda i: nodes[i] + ox
    out = []
    f = v["net"]
    n = len(E)
    for i, (a_, b_) in enumerate(E):
        fi = min(1.0, max(0.0, f * 1.4 - i / n * 0.4))
        if fi > 0:
            out.append(pl([P(a_), P(b_)], INK, 3, a * 0.85, fi))
    if f < 0.99:
        return out
    # red streets, one by one; the closed one gets a barrier and greys
    for j, (a_, b_) in enumerate(reds):
        rk = min(1.0, max(0.0, v["red"] * 3 - j))
        if rk > 0:
            col = "#B9B2A5" if (v["shut"] > 0.5 and (a_, b_) == closed) else JAM
            out.append(pl([P(a_), P(b_)], col, 7, a * rk))
    if v["shut"] > 0:
        c = (P(closed[0]) + P(closed[1])) / 2
        d = P(closed[1]) - P(closed[0])
        out += barrier_mark(np.r_[c, 0], np.arctan2(d[1], d[0]) + np.pi / 2, 0.55 * min(1.0, v["shut"] * 1.3), a)
    for i in (r1[0], r1[-1]):
        out.append(m.Dot([*P(i), 0], radius=0.09, color=INK).set_opacity(a))
    # the trip: a white dot with an ink ring runs start -> end; the dial hand sweeps its time
    run, route, sweep = None, None, 0.0
    if v["trip1"] > 0 and v["trip2"] <= 0:
        run, route, sweep = v["trip1"], r1, 290.0
    elif v["trip2"] > 0:
        run, route, sweep = v["trip2"], r2, 215.0
    dc = np.array([CITY_X[kind], -2.45])
    out.append(m.Circle(radius=0.34).move_to([*dc, 0]).set_fill("#FBF8F0", a).set_stroke(INK, 3, a))
    if run is not None:
        pts = np.array([P(i) for i in route])
        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        s = seg[-1] * min(1.0, run)
        xy = np.array([np.interp(s, seg, pts[:, 0]), np.interp(s, seg, pts[:, 1])])
        out.append(pl(pts, AMB, 5, a * 0.5, min(1.0, run)))
        out.append(m.Dot([*xy, 0], radius=0.11, color="#FFFFFF").set_stroke(INK, 3, a).set_opacity(a))
        q = np.radians(sweep * min(1.0, run))
        arc = [dc + 0.26 * np.array([np.sin(x), np.cos(x)]) for x in np.linspace(0, q, 30)]
        if len(arc) > 1 and q > 0.01:
            out.append(pl(arc, JAM if v["trip2"] <= 0 else SC, 5, a))
        out.append(pl([dc, dc + 0.28 * np.array([np.sin(q), np.cos(q)])], INK, 3, a))
    return out


class S07Cities(ks.Short3D):
    def construct(self):
        self.load_state("S06Springs")
        st5 = self.load_state("S05Close")
        K.setup_camera(self)
        L = K.Lights(self)
        toy.REGION, toy.SUN = None, K.LIGHT["morning"][0]
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        self.add(toy.scenery(True), K.paints(), K.sky_ring(), signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520))
        tr = K.Traffic.load(st5["traffic"], rate=0.95)
        tr.closed, tr.barrier = {"shortcut"}, {"shortcut"}
        tr.share = {"top": 0.5, "bot": 0.5}
        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)
        stage = LY.Stage(live)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "pose": None, "segs": {}, "a_paper": None, "ch": {"s": 0.0}}
        paper_a = Keys(1.0)

        # ── paper ───────────────────────────────────────────────────────────────────────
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

        pr_st = Print(self, I, "stuttgart_konrad_adenauer.jpg", 9.8, 6.2, (0.0, 0.45), grade="warm")
        pr_ny = Print(self, I, "nyc_fifth_42nd.jpg", 9.8, 6.2, (0.0, 0.45))
        pr_sb = Print(self, I, "seoul_cheonggye_overpass_1969.jpg", 9.8, 6.2, (0.0, 0.45))
        pr_sa = Print(self, I, "seoul_cheonggyecheon_2024.jpg", 9.8, 6.2, (0.0, 0.45))
        tag_y = -3.25
        tags = {k: I(PP.T(s, "#5A544A", 26, bold=False)) for k, s in (
            ("st", "Stuttgart · a story from a 1969 German textbook"), ("ny", "New York · 42nd Street, Earth Day 1990"),
            ("sb", "Seoul · the Cheonggye overpass (1969 photo)"), ("sa", "Seoul · the same place today, a stream"))}
        clip = I(m.VGroup(
            m.Rectangle(width=4.6, height=1.9).set_fill("#ECE7DA", 1).set_stroke("#B9B2A5", 2),
            PP.T("Street closed,", "#222222", 34).shift([0, 0.42, 0]),
            PP.T("traffic flowed better", "#222222", 34).shift([0, -0.08, 0]),
            PP.T("New York Times, 1990 (our paraphrase)", "#6A6458", 18, bold=False).shift([0, -0.62, 0])))
        names = {k: I(PP.T(CITY_NAME[k], INK, 34)) for k in CITY_X}
        year = I(PP.T("a computer model, 2008", MUTED, 26, bold=False))
        self.pin(*[it.mob for it in items])
        draw = m.VGroup()
        self.pin(draw)
        paper_static = [sheet]

        # S06's last frame: the after-drawing (road colours) on the left, the chip on the right
        D6 = {"a": 1.0, "k": 1.0, "snipped": 1.0, "cm": (1.0, 1.0, 1.0), "pulse": (0.0, 0.0)}

        keys = {n: Keys(0.0) for n in ("s6", "net", "red", "shut", "trip1", "trip2", "fewer")}
        keys["s6"] = Keys(1.0)

        # ── camera (3D, B07.1) ────────────────────────────────────────────────────────────
        segs = []

        def seg(t0, fn):
            segs.append((t0, fn))

        def camera(t):
            fn = None
            for t0, f_ in segs:
                if t >= t0:
                    fn = f_
            p = fn(t) if fn else pose((-6.0, -16.0, 9.0), (-1.0, 0.0, 0.0), 44)
            st["pose"] = p
            K.place(self, *p)

        # ── per frame ───────────────────────────────────────────────────────────────────
        def paper(t, dt):
            a = float(paper_a(t)[0])
            if st["a_paper"] != round(a, 3):
                st["a_paper"] = round(a, 3)
                fade(paper_static, a)
            kids = []
            v = {n: float(f(t)[0]) for n, f in keys.items()}
            s6 = a * v["s6"]
            if s6 > 0.01:  # S06's end, fading with the first dissolve
                D6["a"] = s6
                kids += S6.diagram(D6, -3.4)
                st["ch"]["dt"] = dt
                kids += S6.channels(t, 1.0, s6, 1.0, 1.0, 0.0, st["ch"])
            # the prints
            pr_st.pose(t, E("st_in"), 9.0, t_out=E("ny_in") + 0.7, out_x=0.0)
            pr_ny.pose(t, E("ny_in"), 8.0, t_out=E("sb_in") + 0.7, out_x=0.0)
            pr_sb.pose(t, E("sb_in"), 4.0, t_out=E("sa_in") + 1.2, out_x=0.0)
            pr_sa.pose(t, E("sa_in") - 0.01, 12.0, t_out=E("off"), out_x=-16.0, from_x=0.0)
            # the after print appears in place, under the before print as it fades (a cross-dissolve)
            sa_a = a * min(1.0, max(0.0, (t - E("sa_in")) / 1.2))
            sb_a = a * (1.0 - min(1.0, max(0.0, (t - E("sa_in")) / 1.2)))
            # an older print fades as the next one slides over it (its border would draw over the new photo)
            pr_st.show(a * (1.0 - ease((t - E("ny_in")) / 0.7)))
            pr_ny.show(a * (1.0 - ease((t - E("sb_in")) / 0.7)))
            pr_sb.show(sb_a)
            pr_sa.show(sa_a)
            for key, pr, t0, t1 in (("st", pr_st, E("st_tag"), E("ny_in")), ("ny", pr_ny, E("ny_tag"), E("sb_in")),
                                    ("sb", pr_sb, E("sb_in") + 0.6, E("sa_in")), ("sa", pr_sa, E("sa_in") + 0.8, E("off"))):
                ta = a * min(1.0, max(0.0, (t - t0) / 0.4)) * (1.0 - min(1.0, max(0.0, (t - t1) / 0.4)))
                it = tags[key]
                if ta > 0.01:
                    it.show([pr.c[0], tag_y, 0.0])
                    if getattr(it, "_a", None) != round(ta, 2):
                        it._a = round(ta, 2)
                        fade([it.mob], ta)
                else:
                    it.show(None)
            # Stuttgart: the new road in green ink, traffic bunching on it, then part of it closed
            if pr_st.on and t < E("ny_in") + 0.7:
                road = pr_st.line([(0.36, 1.0), (0.46, 0.87), (0.56, 0.77), (0.64, 0.69), (0.70, 0.62), (0.76, 0.555)])
                fr = min(1.0, max(0.0, (t - E("st_road")) / 1.0))
                if fr > 0:
                    shut = t >= E("st_shut")
                    if shut:
                        cut_at = 0.55
                        pts = fillet(road, 0.2)
                        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
                        i = int(np.searchsorted(seg, seg[-1] * cut_at))
                        kids.append(pl(pts[:i + 1], SC, 7, a))
                        kids.append(m.DashedVMobject(pl(pts[i:], "#B9B2A5", 7, a), num_dashes=7).set_stroke("#B9B2A5", 7, a))
                        c = pts[i]
                        kb = stamp(t, E("st_shut"), 0.16, 0.3)
                        d = pts[min(i + 2, len(pts) - 1)] - pts[max(i - 2, 0)]
                        kids += barrier_mark(np.r_[c, 0], np.arctan2(d[1], d[0]) + np.pi / 2, 0.8 * kb, a)
                        kids += run_dots(pts[:i + 1], 6, t, 0.9, a, color="#FFFFFF", r=0.07)
                    else:
                        kids.append(pl(fillet(road, 0.2), SC, 7, a, fr))
                        if t >= E("st_worse"):
                            b = min(1.0, (t - E("st_worse")) / 1.2)
                            kids += run_dots(fillet(road, 0.2), 10, t, 0.9 * (1 - 0.8 * b), a, bunch=b, color="#FFFFFF", r=0.07)
            # New York: the street closed with two barriers, then the clipping
            if pr_ny.on and t < E("sb_in") + 0.7:
                for j, (u, vv) in enumerate(((0.26, 0.9), (0.62, 0.9))):
                    kb = stamp(t, E("ny_closed") + 0.2 * j, 0.16, 0.3)
                    if kb:
                        kids += barrier_mark(pr_ny.xy(u, vv), 0.0, 1.1 * kb, a)
                ck = ease((t - E("ny_clip")) / 0.6)
                if ck > 0.001:
                    clip.show(pr_ny.c + np.array([2.6 + 6 * (1 - ck), -1.75, 0.0]))
                    if t >= E("ny_better"):
                        u = min(1.0, (t - E("ny_better")) / 0.5)
                        x0 = clip.mob.get_center()[0]
                        y = clip.mob.get_center()[1] - 0.36
                        kids.append(pl([[x0 - 1.95, y], [x0 + 1.95, y]], JAM, 4, a, u))
                else:
                    clip.show(None)
            else:
                clip.show(None)
            # Seoul before: the elevated road traced, then its outline breaks and falls away
            if pr_sb.on and sb_a > 0.01:
                deck = pr_sb.line([(0.0, 0.36), (0.12, 0.46), (0.25, 0.55), (0.45, 0.625), (0.65, 0.69), (0.85, 0.745), (1.0, 0.775)])
                fr = min(1.0, max(0.0, (t - E("sb_trace")) / 0.8))
                if fr > 0:
                    pts = fillet(deck, 0.3)
                    if t < E("sb_tear"):
                        kids.append(pl(pts, JAM, 7, sb_a, fr))
                    else:
                        n = 8
                        seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
                        for j in range(n):
                            tj = t - E("sb_tear") - 0.15 * j
                            if tj > 0.8:
                                continue
                            lo, hi = seg[-1] * j / n, seg[-1] * (j + 1) / n
                            q = pts[(seg >= lo) & (seg <= hi)]
                            if len(q) < 2:
                                continue
                            dy = -3.0 * max(0.0, tj) ** 2
                            kids.append(pl(q + np.array([0.0, dy]), JAM, 7, sb_a * (1 - max(0.0, tj) / 0.8)))
            # Seoul after: the stream traced; traffic fear, then flow; buses; fewer cars
            if pr_sa.on and sa_a > 0.01:
                stream = pr_sa.line([(0.47, 0.52), (0.47, 0.62), (0.455, 0.75), (0.42, 0.88), (0.40, 1.0)])
                fr = min(1.0, max(0.0, (t - E("sa_trace")) / 1.0))
                if fr > 0:
                    kids.append(pl(fillet(stream, 0.3), EXP, 6, sa_a * (1 - min(1.0, max(0.0, (t - E("sa_gridlock")) / 0.5)) * 0.6), fr))
                if t >= E("sa_gridlock"):
                    left = pr_sa.line([(0.30, 0.56), (0.18, 0.60), (0.02, 0.66)])
                    right = pr_sa.line([(0.62, 0.56), (0.78, 0.60), (0.98, 0.64)])
                    flow = min(1.0, max(0.0, (t - E("sa_never")) / 1.0))
                    b = min(1.0, (t - E("sa_gridlock")) / 0.8) * (1 - flow)
                    few = min(1.0, max(0.0, (t - E("sa_fewer")) / 0.8))  # fewer people drove: some dots fade
                    for pth, ph in ((left, 0.0), (right, 0.5)):
                        ds = run_dots(pth, 9, t, 0.15 + 0.9 * flow, sa_a, phase=ph, bunch=b, color="#FFFFFF", r=0.07)
                        for j in (1, 4, 7):
                            ds[j].set_opacity(sa_a * (1 - few))
                        kids += ds
                if t >= E("sa_buses"):
                    bk = ease((t - E("sa_buses")) / 0.5)
                    bx, by = pr_sa.xy(0.86, 0.86)[:2]
                    bus = m.RoundedRectangle(width=1.5 * bk, height=0.62 * bk, corner_radius=0.1).move_to([bx, by, 0])
                    kids.append(bus.set_fill("#3F6E9E", sa_a).set_stroke("#FFFFFF", 4, sa_a))
                    for wx in (-0.42, 0.42):
                        kids.append(m.Circle(radius=0.12 * bk).move_to([bx + wx * bk, by - 0.32 * bk, 0]).set_fill(INK, sa_a).set_stroke("#FFFFFF", 2, sa_a))
                    for wx in (-0.5, -0.17, 0.17, 0.5):
                        kids.append(m.Rectangle(width=0.24 * bk, height=0.2 * bk).move_to([bx + wx * bk, by + 0.1 * bk, 0]).set_fill("#DCEBF5", sa_a).set_stroke(width=0))
            # B07.5: three networks
            if t >= E("nets"):
                na = a * min(1.0, (t - E("nets")) / 0.4)
                for k_ in CITY_X:
                    kids += city_draw(k_, t, v, na)
                    names[k_].show([CITY_X[k_], 2.55, 0.0])
                    if getattr(names[k_], "_a", None) != round(na, 2):
                        names[k_]._a = round(na, 2)
                        fade([names[k_].mob], na)
                ya = a * min(1.0, max(0.0, (t - E("y2008")) / 0.4))
                if ya > 0.01:
                    year.show([0.0, 3.3, 0.0])
                    if getattr(year, "_a", None) != round(ya, 2):
                        year._a = round(ya, 2)
                        fade([year.mob], ya)
            else:
                for it in list(names.values()) + [year]:
                    it.show(None)
            draw.remove(*draw.submobjects)
            kids = [k_ for k_ in kids if k_ is not None]
            if kids:
                draw.add(*kids)

        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            covered = float(paper_a(t)[0]) > 0.999
            warp = 1.0 + 7.0 * ease((t - E("still")) / 0.8) * (1 - ease((t - E("keep")) / 0.8))
            if step > 0 and not covered:
                tr.run(step * warp)
            if not covered:
                fleet.update(tr.poses())
                kids = [memo(PR.booms, 0.0, 0.0, False)]
                stage.show(kids)
                camera(t)
            else:
                K.place(self, (0.0, 0.0, 2.0), (0.0, 0.001, 100.0), 27)
            paper(t, step)
            st["last"] = t

        # ── B07.1: out over the town ─────────────────────────────────────────────────────
        w = self._words("B07.1")
        paper_a.to(w[0] + 0.1, 1.2, 0.0)
        keys["s6"].to(w[0] + 0.1, 1.2, 0.0)
        ev.update(still=w[15], keep=w[21])
        seg(0.0, lambda t: pose(lerp((-6.0, -16.0, 9.0), (-9.0, -26.0, 16.0), ease(t / (w[-1] + 0.5))), (0.0, 1.0, 0.0), 42))
        paper_a.to(w[21], 1.0, 1.0)
        ev["st_in"] = w[23]
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B07.1")

        # ── B07.2: Stuttgart ────────────────────────────────────────────────────────────
        w = self._words("B07.2")
        ev.update(st_tag=w[5], st_road=w[10], st_worse=w[16], st_shut=w[27])
        self.beat("B07.2")

        # ── B07.3: New York ─────────────────────────────────────────────────────────────
        w = self._words("B07.3")
        ev.update(ny_in=w[0] - 0.2, ny_tag=w[1], ny_closed=w[4], ny_clip=w[10], ny_better=w[17])
        self.beat("B07.3")

        # ── B07.4: Seoul ────────────────────────────────────────────────────────────────
        w = self._words("B07.4")
        ev.update(sb_in=w[10], sb_trace=w[15], sb_tear=w[19] + 0.2, sa_in=w[22], sa_trace=w[24] + 0.3,
                  sa_gridlock=w[30], sa_never=w[34], sa_buses=w[44], sa_fewer=w[52])
        self.beat("B07.4")

        # ── B07.5: the 2008 model ───────────────────────────────────────────────────────
        w = self._words("B07.5")
        ev.update(off=w[0] - 0.3, nets=w[3], y2008=w[8])
        keys["net"].to(w[10], 1.8, 1.0)
        keys["trip1"].to(w[24], 1.6, 1.0)
        keys["red"].to(w[33], 0.9, 1.0)
        keys["shut"].to(w[38], 0.4, 1.0)
        keys["trip2"].to(w[45], 1.1, 1.0)
        self.beat("B07.5")
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), light="morning")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
