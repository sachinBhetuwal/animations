"""The town: its static model, the shortcut that drops in, the cars (routes.py), the coloured
strips, the thin marks, the road signs and the barriers on the shortcut."""

from __future__ import annotations

import manimgx as m
import numpy as np

import city
import horizon as H
import marks as K
import routes as R
import shapes as G
import signs
import stage
import town
import views as W
from common import CLOCK as T
from common import Arrow, Fleet, Puff, Q, Ribbon, Ring, moved, smooth, soft_texture

b, w = T.b, T.w
b21, b22, b23, b24 = (b(f"B02.{i}") for i in range(1, 5))
b31, b32, b33, b34 = (b(f"B03.{i}") for i in range(1, 5))
b41, b42, b43, b44, b45, b46 = (b(f"B04.{i}") for i in range(1, 7))
b51, b52 = b("B05.1"), b("B05.2")

LAND = w("B03.1", "shortcut") + 0.45  # the new road hits the ground
LINK = w("B03.1", "one")
b23, b24 = R.b23, R.b24
PACKED = R.ENTER[-1] + 0.05  # the sixth car is on: the left bridge is full (B02.3)
CLEARED = b24 + 0.9
NOW = w("B04.2", "now")
JAM = w("B04.3", "becomes")  # 20 becomes 40: the decks turn red
CLOSE = w("B05.1", "close")
GREEN = w("B05.1", "split") + 0.9
FALL = 1.25  # seconds the new road is seen coming down
EIGHTY = w("B04.4", "80")
RETURN = w("B05.2", "42nd") - 0.1  # the town starts to give way to the city (director.TO_CITY)

# where the approved sign stills stand their signs (board/signs_v4.py)
BRIDGE_AT = {"bridge_l": (-1.36, 2.12), "bridge_r": (1.36, -1.98)}  # in the river, outer side
BRIDGE_SIGN_W, BRIDGE_LEAN = 0.86, 45
# the trip billboard behind the village: (centre, width, bearing of the view it faces)
BILL_ONE = ((0.34, 5.89, 1.40), 6.76, -90)  # B02.4
BILL_TWO = ((-0.28, 5.2, 1.84), 6.2, -87)  # B04.4-6, one board between the 80 and 85 stills' places
BILL_BACK = ((0.39, 6.92, 1.34), 6.37, -84)  # B05.1
# the time painted on each long road: middle of the lettering, along the road
ROAD_45 = {"long_r": 2.05, "long_l": 7.75}


def between(t, on, off, fade=0.3):
    return smooth(on, on + fade, t) * (1 - smooth(off - fade, off, t))


# ── signs: boards that stand up out of the ground and sink back ──────────────────────────
def facing(v):
    return dict(phi=min(v["phi"], 88), yaw=np.radians(v["theta"] + 90))


def placed(v, face, px, py, width_px, posts=2, dist=1.0, **kw):
    """A board seen at pixel (px, py), `width_px` wide, in the view v."""
    from kit import layout

    phi, th = np.radians(v["phi"]), np.radians(v["theta"])
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
    out = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
    f, zoom = v["focal"], v["zoom"]
    ax, ay = layout.to_units(*v["at"])
    eye = np.asarray(v["pin"], float) - (ax * right + ay * up) / zoom + f * out
    ux, uy = layout.to_units(px, py)
    D = f * dist
    for _ in range(40):
        k = D / (f * zoom)
        centre = eye - out * D + (right * ux + up * uy) * k
        width = width_px / layout.UNIT * k
        height = width * face.shape[0] / face.shape[1]
        if centre[2] > height / 2 + 0.12:
            break
        D *= 0.93
    return signs.board(centre, width, face, posts=posts, **facing(v), **kw)


class Sign:
    def __init__(self, board, shows, face_at=None, turn=None):
        """shows: ((on, off), …); face_at(t) → (key, texture) for a face that changes.
        turn: (x, y, theta) of a post the board swivels on, to keep facing a moving camera."""
        self.mob, self.shows, self.face_at, self.key = board, shows, face_at, None
        top = max(float(x.points[:, 2].max()) for x in board.get_family() if isinstance(x, m.MeshMobject))
        self.drop = top + 0.4
        self.turn = turn
        self.leaves = [x for x in board.get_family() if isinstance(x, m.MeshMobject)]
        self.home = [np.array(x.points) for x in self.leaves]
        self.placed = None
        self.move(-self.drop - 2)

    def move(self, z, angle=0.0):
        key = (round(float(z), 5), round(float(angle), 4))
        if key == self.placed:
            return
        self.placed = key
        c, s = np.cos(angle), np.sin(angle)
        rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        for leaf, p in zip(self.leaves, self.home):
            if self.turn:
                pivot = np.array([self.turn[0], self.turn[1], 0.0])
                p = (p - pivot) @ rot.T + pivot
            leaf.points = p + (0.0, 0.0, z)

    def update(self, t, view, dz=0.0):
        up = 0.0
        for on, off in self.shows:
            if on <= t < off + 0.35:
                k = float(np.clip((t - on) / 0.4, 0, 1))
                rise = 1 + 2.2 * (k - 1) ** 3 + 1.2 * (k - 1) ** 2  # a small overshoot
                up = max(up, rise * (1 - smooth(off, off + 0.35, t)))
        angle = np.radians(view["theta"] - self.turn[2]) if self.turn and up > 0 else 0.0
        self.move(-self.drop * (1 - up) + dz if up > 0 else -self.drop - 2, angle)
        if self.face_at and up > 0:
            key, texture = self.face_at(t)
            if key != self.key:
                self.key = key
                face = self.mob[1]
                face.paint = face.paint.but(texture=texture())


def widened(face, width):
    """A lamp face given more unlit columns at both sides, to the width of another."""
    more = (width - face.shape[1]) // 12
    column = face[:, :12]
    left = more // 2
    out = np.concatenate([column] * left + [face] + [column] * (more - left), axis=1)
    return G.frozen(out)


def roll(old, new, k):
    """The lamps change row by row from the top."""

    def make():
        out = old.copy()
        cut = int(k * out.shape[0])
        out[:cut] = new[:cut]
        return G.frozen(out)

    return make


def keyed(keys, make, ramp=0.28):
    """A face that changes at given moments: keys = ((t, what make() takes), …)."""
    times = [k[0] for k in keys]

    def face_at(t):
        i = max(int(np.searchsorted(times, t, "right")) - 1, 0)
        a = round(float(np.clip((t - times[i]) / ramp, 0, 1)) * 6) / 6 if i else 1.0
        if a < 1:
            return (i, a), roll(make(*keys[i - 1][1]), make(*keys[i][1]), a)
        return (i, 1.0), lambda: make(*keys[i][1])

    return face_at


def lamp_sign(road, shows, keys) -> Sign:
    """A bridge's sign: keys = ((t, (minutes, cars, colour)), …)."""
    x, y = BRIDGE_AT[road]
    face = signs.bridge_face(*keys[0][1])
    z = BRIDGE_SIGN_W * face.shape[0] / face.shape[1] / 2 + 0.16
    board = signs.board((x, y, z), BRIDGE_SIGN_W, face, BRIDGE_LEAN, ground=town.BED_Z, posts=2, rim=0.045)
    return Sign(board, shows, keyed(keys, signs.bridge_face), turn=(x, y, -90))


def billboard(place, shows, keys) -> Sign:
    """The trip sign: keys = ((t, (row, …)), …), each row from signs.trip_row."""
    centre, width, theta = place
    face = signs.sum_face(keys[0][1])
    board = signs.board(centre, width, face, 36, posts=2, yaw=np.radians(theta + 90))
    return Sign(board, shows, keyed(tuple((t, (rows,)) for t, rows in keys), signs.sum_face))


def bridge_signs() -> list[Sign]:
    amber, red, clear, bright = signs.AMBER, Q("jam"), Q("clear"), "#FFD0C4"
    minutes = lambda n, color=amber: (int(round(40 * n / 6)), n, color)  # noqa: E731
    out = []

    # B02.3 the number climbs with the cars; B02.4 half of them stay: 20
    climb = [(b23 + 4.55, minutes(1))]
    climb += [(R.ENTER[j] + 0.02, minutes(j + 1, red if j == 5 else amber)) for j in range(1, 6)]
    climb += [(b24 + 0.5 + 0.4 * k, minutes(5 - k)) for k in range(3)]
    out.append(lamp_sign("bridge_l", ((b23 + 4.55, b31 + 0.2),), tuple(climb)))
    out.append(lamp_sign("bridge_r", ((w("B02.4", "half") + 0.1, b31 + 0.2),), ((b24, minutes(3)),)))

    # B03.3 every car in town on one bridge: 40, not yet called a jam
    # (it sinks before the camera drops to the fork, where it would stand in front of your car)
    out.append(lamp_sign("bridge_l", ((b33 + 0.35, b33 + 6.8),),
                         ((b33, minutes(4)), (b33 + 1.8, minutes(5)), (w("B03.3", "40") - 0.25, minutes(6)))))

    # B04.3 on: the places fill with "twice the cars", then 20 becomes 40; B05.1 back to 20
    twice, flash = w("B04.3", "twice"), w("B04.5", "40")
    for road in ("bridge_l", "bridge_r"):
        keys = [(b43, (20, 3, amber))]
        keys += [(twice + 0.25 + 0.9 * k, (20, 4 + k, amber)) for k in range(3)]
        keys += [(JAM, (40, 6, red))]
        if road == "bridge_l":
            keys += [(flash + 0.3 * k, (40, 6, red if k % 2 else bright)) for k in range(4)]
        keys += [(w("B05.1", "20") - 0.05, (20, 3, clear))]
        # down while the camera is low on the closing shortcut, where they would stand in front of it
        shows = ((b43, b51 + 0.02), (w("B05.1", "split") + 0.45, b52 + 0.1))
        out.append(lamp_sign(road, shows, tuple(keys)))
    return out


def billboards() -> list[Sign]:
    gold, blue, white = signs.BRIDGE_INK, signs.ROAD_INK, signs.TOTAL_INK
    red, clear, row = Q("jam"), Q("clear"), signs.trip_row
    old = row("20", "45", "65", gold, blue, white)
    dim = row("20", "45", "65", "#B07C16", "#3E87B0", "#B8AE9C", "#B8AE9C")
    eighty = row("40", "40", "80", red, red, red)
    unlit65 = row("20", "45", "65", gold, blue, "#4A453C", white)

    def new(a=None, b_=None, c=None):
        return row("40", "40", "80", a, b_, c)

    def back(a=None, b_=None, c=None):
        return row("40", "45", "85", a, b_, c)

    first = w("B02.4", "20", 1)
    one = billboard(BILL_ONE, ((first - 0.5, b31 + 0.2),), (
        (b24, (row("20", "45", "65"),)),
        (first, (row("20", "45", "65", gold),)),
        (w("B02.4", "45"), (row("20", "45", "65", gold, blue),)),
        (w("B02.4", "65"), (old,))))
    # down while the camera is close on the bridge, and again once the choice is being made
    two = billboard(BILL_TWO, ((b44, b45 + 0.75), (b45 + 3.35, b46 + 3.1)), (
        (b44, (dim, new())),
        (b44 + 0.35, (dim, new(red))),
        (w("B04.4", "40"), (dim, new(red, red))),
        (w("B04.4", "that"), (old, new(red, red))),  # then the 65 blinks twice through the pause
        (w("B04.4", "that") + 0.45, (unlit65, new(red, red))), (w("B04.4", "that") + 0.85, (old, new(red, red))),
        (w("B04.4", "that") + 1.45, (unlit65, new(red, red))), (w("B04.4", "that") + 1.85, (old, new(red, red))),
        (EIGHTY, (dim, eighty)),
        (b45 + 2.0, (eighty, back())),
        (w("B04.5", "40"), (eighty, back(red))),
        (w("B04.5", "45"), (eighty, back(red, blue))),
        (w("B04.6", "85"), (eighty, back(red, blue, red)))))
    last = billboard(BILL_BACK, ((w("B05.1", "back") - 0.9, b52 + 0.35),), (
        (b51, (row("20", "45", "65", clear, blue),)),
        (w("B05.1", "65"), (row("20", "45", "65", clear, blue, clear),))))
    return [one, two, last]


def build_signs() -> list[Sign]:
    home_cam, w95 = W.HOME, W.W95
    before_v = W.BEFORE
    out = []

    def green(lines, v, px, py, width, shows, dist=1.15):
        out.append(Sign(placed(v, signs.green(lines), px, py, width, posts=1, dist=dist, frame="#E8EDE8", glow=True,
                               rim=0.012), shows))

    green((("HOME", 150),), home_cam, 760, 330, 300, ((b21 + 0.1, b21 + 2.2),))
    for name, on in (("home", b21 + 3.2), ("work", b21 + 3.35)):
        x, y = town.SIGN_SITES[name]
        out.append(Sign(signs.board((x, y, 0.7), 1.3, signs.green(((name.upper(), 150),)), w95["phi"], posts=1,
                                    yaw=np.radians(w95["theta"] + 90), frame="#E8EDE8", glow=False, rim=0.015),
                        ((on, b22 + 0.55),)))

    word = lambda text, color=signs.AMBER: signs.dots(((text, color, 2),))  # noqa: E731
    before_face = word("BEFORE")
    now_face = widened(word("NOW", Q("shortcut")), before_face.shape[1])

    def then_now(t):
        k = round(float(np.clip((t - NOW + 0.1) / 0.35, 0, 1)) * 7) / 7
        return k, roll(before_face, now_face, k)

    out.append(Sign(signs.board((-0.2, 5.6, 1.0), 2.4, before_face, **facing(before_v)),
                    ((b42 + 0.15, b43 - 0.35),), then_now))
    out += bridge_signs() + billboards()
    out.append(Sign(signs.board((0.2, 4.2, 2.55), 3.0, signs.green((("BRAESS'S", 190), ("PARADOX", 190))),
                                frame="#E8EDE8", glow=True, rim=0.02, **facing(W.NAME)),
                    ((w("B05.2", "braess's") - 0.05, RETURN - 0.55),)))
    return out


class Lettering:
    """A painted time that wipes on along its road."""

    def __init__(self, road, s, text, height, color, flip=False):
        self.group = signs.road_paint(road, s, text, 0, height, color, flip=flip)
        self.cover, self.ink = self.group[0], self.group[1]
        self.points, self.uvs = np.array(self.ink.points), np.array(self.ink.uvs)
        self.base = np.array(self.cover.points)
        self.key = None
        self.update(0.0)

    def update(self, f, opacity=1.0, dz=0.0):
        if opacity <= 0.01:
            f = 0.0
        key = (round(float(f), 3), round(float(opacity), 3), round(float(dz), 4))
        if key == self.key:
            return
        self.key = key
        if f <= 0.004:
            self.ink.points = self.points + (0.0, 0.0, -3.0)
            self.cover.points = self.base + (0.0, 0.0, -3.0)
            return
        n = len(self.points) // 2
        u = np.linspace(0, 1, n)
        cut = np.minimum(u, f)
        pts = np.concatenate([np.stack([np.interp(cut, u, edge[:, k]) for k in range(3)], -1)
                              for edge in (self.points[:n], self.points[n:])])
        uv = self.uvs.copy()
        uv[:, 0] = np.r_[cut, cut]
        self.ink.points = pts + (0.0, 0.0, dz)
        self.ink.uvs = uv
        self.ink.set_opacity(opacity)
        self.cover.points = self.base + (0.0, 0.0, dz)


# ── the town ─────────────────────────────────────────────────────────────────────────────
class Town:
    def __init__(self, scene, span):
        self.scene = scene
        self.span = span
        self.groups = R.town_groups()
        static, bridges = self._scenery()
        self.static_move = moved(static)
        self.hop_moves = [moved(x) for x in bridges]  # the pylons, so they can hop on their word
        self.static = static

        self.short = m.Group(town.culvert(), town.kerb("short"), town.road("short"))
        self.short_move = moved(self.short)
        under = town.ribbon("short", 0.15, town.ROADS["short"].length - 0.15, town.WIDTH["short"] / 2, lift=0.004)
        V_, F = town._strip(*under)
        self.shadow = m.MeshMobject(V_, F, vertex_colors=np.tile(np.r_[G.rgb("#101C10"), 1.0], (len(V_), 1)))

        # strips along the roads' edges, and washes on the bridge decks
        self.strips, self.decks, self.dims = {}, {}, {}
        for name in ("bridge_l", "bridge_r", "long_l", "long_r", "short"):
            path = town.ROADS[name]
            trim = 0.24 if name.startswith("bridge") else 0.2 if name == "short" else 0.36
            pair = []
            for sgn in (-1, 1):
                L, _ = town.ribbon(name, trim, path.length - trim, 0.0,
                                   offset=lambda s, name=name, sgn=sgn: sgn * (town.half_at(name, s) + 0.03),
                                   lift=0.012, n=140)
                pair.append(Ribbon(L, 0.0225, 140))
            self.strips[name] = pair
        for name in ("bridge_l", "bridge_r"):
            path = town.ROADS[name]
            L, Rr = town.ribbon(name, 0.2, path.length - 0.2, 0.0, lift=0.006, n=120)
            self.decks[name] = Ribbon(L, town.WIDTH[name] / 2 - 0.01, 120)
        path = town.ROADS["short"]
        L, _ = town.ribbon("short", 0.2, path.length - 0.2, 0.0, lift=0.007, n=40)
        self.wash = Ribbon(L, town.WIDTH["short"] / 2 - 0.02, 40)
        for name in ("long_l", "long_r"):
            path = town.ROADS[name]
            L, _ = town.ribbon(name, 0.55, path.length - 0.55, 0.0, lift=0.008, n=140)
            self.dims[name] = Ribbon(L, town.WIDTH[name] / 2 + 0.07, 140)

        self._marks()
        long_ink = "#7FD2FF"
        self.paint45 = {n: Lettering(n, at, "45", 0.66, long_ink) for n, at in ROAD_45.items()}
        self.paint0 = Lettering("short", town.ROADS["short"].length / 2, "0", 0.36, "#F2FFFA")
        self.paint0_back = Lettering("short", town.ROADS["short"].length / 2, "0", 0.36, "#F2FFFA", flip=True)
        self.glow = {}
        for name, at in ROAD_45.items():  # a wash round the 45 while it is the thing being said
            half_len = 1.35
            L, _ = town.ribbon(name, at - half_len, at + half_len, 0.0, lift=0.009, n=60)
            self.glow[name] = Ribbon(L, 0.44, 60)
        self.tinted = K.deck_tinted("bridge_l", Q("jam"))
        self.tinted_move = moved(self.tinted)
        self.tinted_move((0, 0, -3))
        self.fleets = {}
        for name, g in self.groups.items():
            if g.off > span[0] and g.on < span[1]:
                self.fleets[name] = Fleet(g.cast, ghost="#EAF4FF" if name == "ghost" else None)
        self.signs = [s for s in build_signs()
                      if any(off + 0.4 > span[0] and on < span[1] for on, off in s.shows)]
        self._barriers()

        self.country = H.country()
        self.sky = H.sky(90.0, spread=44)
        self.sky_home = np.array(self.sky.points)
        self.sky_az = 90.0

        self.core = [self.static, self.short, self.shadow,
                     *[r.mob for p in self.strips.values() for r in p], *[r.mob for r in self.decks.values()],
                     *[r.mob for r in self.dims.values()], self.wash.mob, *self.mark_mobs, *[f.mob for f in self.fleets.values()],
                     *[s.mob for s in self.signs], *self.barrier_mobs, *[p.group for p in self.paint45.values()],
                     self.paint0.group, self.paint0_back.group, *[g.mob for g in self.glow.values()], self.tinted]
        self.shown = False
        self.shown_far = [False, False]

    @staticmethod
    def _scenery():
        """town.scenery(), and the two bridge structures inside it."""
        made, build = [], town.bridge_structure

        def keep(*args, **kw):
            made.append(build(*args, **kw))
            return made[-1]

        town.bridge_structure = keep
        try:
            return town.scenery(), made
        finally:
            town.bridge_structure = build

    def _marks(self):
        self.rings = {k: Ring() for k in ("you", "ghost", "end_a", "end_b", "race_a", "race_b", "red", "pick", "pad")}
        self.trace = Ribbon(K.route([("bridge_l", 0, 1), ("short", 0, 1), ("bridge_r", 0, 1)], 0.42), 0.045, 200)
        low = 0.035  # arrows painted on the road, so a car drives over them
        route = K.route
        self.arrows = {
            "would_cut": Arrow(route([("bridge_l", 0.86, 1.0), ("short", 0.0, 0.2)], low), Q("shortcut"), 0.06, 0.26),
            "would_long": Arrow(route([("long_l", 0.0, 0.2)], low)[4:], Q("long"), 0.07, 0.34),
            "take": Arrow(route([("short", 0.8, 1.0), ("bridge_r", 0.0, 0.2)], low), Q("shortcut"), 0.07, 0.3),
            "old": Arrow(route([("bridge_l", 0.7, 1.0), ("long_l", 0.0, 0.24)], low), "#FFFFFF", 0.045, 0.26),
            "all0": Arrow(route([("bridge_l", 0.55, 0.95)], 0.42), Q("shortcut"), 0.045, 0.24),
            "all1": Arrow(route([("short", 0.1, 0.9)], 0.42), Q("shortcut"), 0.045, 0.24),
            "all2": Arrow(route([("bridge_r", 0.05, 0.45)], 0.42), Q("shortcut"), 0.045, 0.24),
        }
        self.ways = [Ribbon(route([("bridge_l", 0, 1), ("long_l", 0, 1)], 0.2), 0.045, 160),
                     Ribbon(route([("long_r", 0, 1), ("bridge_r", 0, 1)], 0.2), 0.045, 160)]
        self.trails = {
            "ghost": Ribbon(route([("bridge_l", 0, 1), ("long_l", 0, 1)], 0.14), 0.07, 160),
            "now": Ribbon(route([("bridge_l", 0, 1), ("short", 0, 1), ("bridge_r", 0, 1)], 0.14), 0.09, 160),
            "ahead": Ribbon(route([("bridge_l", 0, 1), ("short", 0, 1), ("bridge_r", 0, 1)], 0.1), 0.05, 200),
        }
        self.puffs = [Puff(soft_texture((214, 196, 166))) for _ in range(28)]
        self.fumes = [Puff(soft_texture((176, 178, 184), seed=191)) for _ in range(8)]
        self.mark_mobs = [*[r.mob for r in self.rings.values()], *[a.mob for a in self.arrows.values()],
                          *[r.mob for r in self.ways], *[r.mob for r in self.trails.values()],
                          self.trace.mob, *[p.mob for p in self.puffs],
                          *[p.mob for p in self.fumes]]

    def _barriers(self):
        """The street's barriers across both ends of the shortcut and its middle, as big as the
        road is wide (the approved closed-shortcut still)."""
        path = town.ROADS["short"]
        self.barriers, self.barrier_mobs = [], []
        for s in (0.24, path.length / 2, path.length - 0.24):
            p, yaw = path.at(s)
            row = city.barrier_row(0.0, half=0.30, n=1, yaw=yaw + np.radians(90), center=(p[0], p[1]), scale=0.9,
                                   lit=False)
            self.barriers.append(moved(row))
            self.barrier_mobs.append(row)
        for move in self.barriers:
            move((0, 0, -3))

    # ── per frame ────────────────────────────────────────────────────────────────────────
    def show(self, on: bool):
        if on != self.shown:
            self.shown = on
            (self.scene.add if on else self.scene.remove)(*self.core)
            if not on:
                self.scene.remove(self.country, self.sky)
                self.shown_far = [False, False]

    def update(self, t: float, view: dict, dz: float, present: bool):
        self.show(present)
        if not present:
            return
        self.static_move((0, 0, dz))
        hop = 0.0
        for k, on in enumerate((w("B02.2", "narrow"), w("B02.2", "narrow") + 0.18)):
            a = t - on
            if 0 <= a < 0.5:
                h = 0.15 * np.sin(np.pi * min(a / 0.3, 1)) + (0.03 * np.sin(np.pi * (a - 0.3) / 0.2) if a > 0.3 else 0)
            else:
                h = 0.0
            if k < len(self.hop_moves):
                self.hop_moves[k]((0, 0, dz + h))
        self._far(t, view, dz)
        self._shortcut(t, dz)
        self._roads(t, dz)
        poses = self._cars(t, dz)
        self._draw_marks(t, poses)
        self._paint(t, dz, view)
        self._puff(t, poses)
        for s in self.signs:
            s.update(t, view, dz)
        self._drop_barriers(t, dz)

    def _far(self, t, view, dz):
        """The sky and the country past the painted ground, only where the camera sees them."""
        sky = stage.sky_in(view) and dz > -0.05
        far = (sky or stage.top_angle(view) > 60 or abs(view["theta"] + 90) > 4) and dz > -0.05
        for i, (want, mob) in enumerate(((far, self.country), (sky, self.sky))):
            if want != self.shown_far[i]:
                self.shown_far[i] = want
                (self.scene.add if want else self.scene.remove)(mob)
        if sky:
            az = (view["theta"] + 180) % 360
            if 150 < az < 250:  # never between the sun and the town
                az = 150 if az < 200 else 250
            if abs((az - self.sky_az + 180) % 360 - 180) > 0.05:
                self.sky_az = az
                a = np.radians(az - 90)
                rot = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
                self.sky.points = self.sky_home @ rot.T

    def _shortcut(self, t, dz):
        start = LAND - FALL
        k = float(np.clip((t - start) / FALL, 0, 1))
        if t < start:
            self.short_move((0, 0, -3))
        else:  # it appears in view, hangs a moment, and drops
            self.short_move((0, 0, 1.7 * (1 - k**3) + dz))
        self.shadow.set_opacity(0.45 * (0.35 + 0.65 * k) if start <= t < LAND else 0.0)

    def _roads(self, t, dz):
        gold, red, clear = Q("bridge"), Q("jam"), Q("clear")
        narrow, long_ = w("B02.2", "narrow"), w("B02.2", "long")
        fade = 1 - smooth(RETURN - 0.6, RETURN, t)
        jammed = max(between(t, b41 + 1.35, b42 + 0.25), between(t, JAM - 0.05, GREEN + 0.2, 0.2))
        cleared = between(t, GREEN, b52 + 1.0, 0.3)
        flash = 1.0
        for at in (w("B04.1", "look"), w("B04.2", "just"), w("B04.2", "both")):
            if at < t < at + 0.8:
                flash = 0.35 if int((t - at) * 5) % 2 else 1.0
        for i, name in enumerate(("bridge_l", "bridge_r")):
            frac = smooth(narrow + 0.18 * i, narrow + 0.18 * i + 0.7, t)
            j = max(jammed, between(t, PACKED, CLEARED + 0.3)) if name == "bridge_l" else jammed
            color = red if j > 0.5 else clear if cleared > 0.5 else gold
            width = 0.0225 + 0.015 * max(j, cleared)
            # seen close, a full deck is the road's own asphalt tinted, with its rails lit
            close = name == "bridge_l" and (PACKED <= t < CLEARED or b45 + 0.5 <= t < b45 + 3.3)
            for r in self.strips[name]:
                r.update(0.0, frac, color, fade * (flash if color == gold else 1.0) if frac > 0 and not close else 0.0,
                         width)
            # B04.2: a deck lights as the car in question has crossed it
            if name == "bridge_l":
                crossed = max(between(t, w("B04.2", "just") - 0.1, NOW - 0.25), between(t, NOW + 0.55, b43 - 0.05))
            else:
                crossed = between(t, w("B04.2", "both") - 0.15, b43 - 0.05)
            if close:
                self.decks[name].update(0.0, 1.0, red, 0.0)
            elif crossed > 0:
                self.decks[name].update(0.0, 1.0, gold, 0.6 * crossed)
            elif cleared > j:
                self.decks[name].update(0.0, 1.0, clear, 0.4 * cleared * fade)
            else:
                self.decks[name].update(0.0, 1.0, red, 0.5 * j * fade)
            if name == "bridge_l":
                self.tinted_move((0, 0, dz) if close else (0, 0, -3))
        for i, name in enumerate(("long_l", "long_r")):
            frac = smooth(long_, long_ + 0.9, t)
            on = (1 - smooth(b41 + 0.3, b41 + 0.9, t)) if t < b45 else 0.0
            if name == "long_l":
                drive = w("B04.5", "drive")
                on = max(on, between(t, drive - 0.5, b46 + 3.4))
                if b45 <= t < b46 + 3.4:
                    frac = smooth(drive - 0.5, drive + 0.5, t)
            if t >= GREEN - 0.1:
                on, frac = smooth(GREEN, GREEN + 0.4, t), 1.0
            for r in self.strips[name]:
                r.update(0.0, frac, Q("long"), on * fade if frac > 0 else 0.0)
            skip = w("B03.2", "skip")
            self.dims[name].update(0.0, 1.0, "#6F7A62", 0.55 * between(t, skip, b33 + 0.3))
        # mint: from the link, off while "before" is shown, back on "now", gone when it closes
        mint = (1 - smooth(b42, b42 + 0.3, t) + smooth(NOW, NOW + 0.3, t)) * (1 - smooth(CLOSE, CLOSE + 0.25, t))
        frac = smooth(LINK, LINK + 0.9, t)
        for r in self.strips["short"]:
            r.update(0.0, frac, Q("shortcut"), min(mint, 1.0) if frac > 0 else 0.0, 0.03)
        self.wash.update(0.0, frac, Q("shortcut"), 0.45 * min(mint, 1.0) if frac > 0 else 0.0)

    def _paint(self, t, dz, view):
        skip = w("B03.2", "skip")
        th = np.radians(view["theta"])
        ahead = -np.array([np.cos(th), np.sin(th)])  # the way the camera looks, on the ground

        def upright(road, at):
            """Painted figures fade out where the camera would read them upside down."""
            yaw = town.ROADS[road].at(at)[1]
            top = np.array([-np.sin(yaw), np.cos(yaw)]) * (1 if np.cos(yaw) >= 0 else -1)
            return smooth(-0.25, 0.15, float(top @ ahead))

        on = smooth(w("B02.3", "always"), w("B02.3", "45") + 0.15, t)
        for name, paint in self.paint45.items():
            paint.update(on, (1 - 0.55 * between(t, skip, b33 + 0.3)) * upright(name, ROAD_45[name]), dz)
        mint = (1 - smooth(b42, b42 + 0.3, t) + smooth(NOW, NOW + 0.3, t)) * (1 - smooth(CLOSE, CLOSE + 0.25, t))
        zero = smooth(w("B03.1", "almost"), w("B03.1", "no") + 0.25, t)
        ahead_of_it = upright("short", town.ROADS["short"].length / 2) > 0.5
        self.paint0.update(zero if ahead_of_it else 0.0, min(mint, 1.0), dz)
        self.paint0_back.update(0.0 if ahead_of_it else zero, min(mint, 1.0), dz)
        said = {"long_r": w("B03.3", "45"), "long_l": w("B02.3", "45")}
        for name, wash in self.glow.items():
            at = said[name]
            k = between(t, at - 0.2, at + 1.5, 0.3)
            if name == "long_l":
                k = max(k, between(t, w("B04.5", "45") - 0.15, w("B04.5", "45") + 1.6, 0.3))
            wash.update(0.0, 1.0, Q("long"), 0.38 * k)

    def _cars(self, t, dz):
        narrow = w("B02.2", "narrow")
        shown = {}
        for name, fleet in self.fleets.items():
            g = self.groups[name]
            poses = g.poses(t)
            for p in poses:
                if p:
                    seg = p["route"].segment(p["s"])[0]
                    p["z"] += dz
                    if seg.startswith("bridge"):
                        a = t - narrow - (0.18 if seg == "bridge_r" else 0.0)
                        if 0 <= a < 0.3:
                            p["z"] += 0.15 * np.sin(np.pi * a / 0.3)
            op = g.opacity(t)
            fleet.update(poses, op)
            shown[name] = poses if op > 0.2 else [None] * len(poses)
        return shown

    def _draw_marks(self, t, poses):
        def one(name, i=0):
            p = poses.get(name, [None] * (i + 1))[i]
            return None if p is None else np.array([p["x"], p["y"], p["z"]])

        rings = self.rings
        you = one("you")
        pulse = 1 + 0.09 * np.sin((t - b33) * 9) if b33 + 8.4 < t < b34 + 0.4 else 1.0
        jump = w("B04.6", "so")
        ring_you = you if (b32 < t < b41 + 0.3 or NOW + 0.35 < t < b43 or b45 + 0.5 < t < jump) else None
        if ring_you is None:
            ring_you = one("you24")
        # it lets go as the crane rises over the stream: your car leaves the frame at its right edge
        keep = 1 - between(t, b34 + 2.7, b41 + 1.0, 0.5)
        rings["you"].update(ring_you, 0.46 * pulse, "#FFFFFF", 0.026, keep)
        slower = w("B04.6", "even")
        rings["red"].update(you if slower < t < jump else None, 0.58, Q("jam"), 0.032, between(t, slower, jump, 0.2))
        pick = one("queue2", 2) if jump <= t < b46 + 6.8 else None
        rings["pick"].update(pick, 0.46 * (1 + 0.5 * (1 - smooth(jump, jump + 0.3, t))), "#FFFFFF", 0.03,
                             between(t, jump, b46 + 6.8, 0.2))
        ghost = one("ghost")
        rings["ghost"].update(ghost, 0.55, "#EAF4FF", 0.032, 0.9 * self.groups["ghost"].opacity(t))
        for key, p in (("end_a", town.A), ("end_b", town.B)):
            k = between(t, LINK, LINK + 1.9, 0.25)
            rings[key].update((p[0], p[1], 0.02) if k > 0 else None, 0.5 * (1 + 0.12 * np.sin((t - LINK) * 8)),
                              Q("bridge"), 0.06, k)
        k = between(t, b33 + 0.5, b33 + 7.0, 0.25)
        rings["race_a"].update(one("race", 0) if k > 0 else None, 0.46, "#FFE08A", 0.04, k)
        rings["race_b"].update(one("race", 6) if k > 0 else None, 0.46, Q("long"), 0.04, k)
        packed = w("B04.5", "packed")
        k = between(t, packed - 0.5, packed + 0.9, 0.25)
        rings["pad"].update(you if k > 0 else None, 0.42 * (1 + 0.06 * np.sin(t * 12)), Q("jam"), 0.42, 0.4 * k)

        would = w("B03.3", "would")
        k = between(t, would - 0.15, b34 + 0.5, 0.2)
        blink = int(max(t - would, 0) * 2.6) % 2
        draw = smooth(would - 0.15, would + 0.4, t)
        self.arrows["would_cut"].update(draw, k * (1.0 if blink == 0 else 0.4))
        self.arrows["would_long"].update(draw, k * (1.0 if blink == 1 else 0.4))
        take = w("B03.4", "shortcut") - 0.1
        self.arrows["take"].update(smooth(take, take + 0.7, t), between(t, take, b34 + 3.0, 0.25))
        go = w("B04.5", "go")
        self.arrows["old"].update(smooth(go + 0.5, go + 1.4, t), between(t, go + 0.5, b45 + 3.3, 0.25))
        first = w("B04.6", "quickest")
        for i in range(3):
            on = first + 0.42 * i
            self.arrows[f"all{i}"].update(smooth(on, on + 0.35, t), between(t, on, b51 + 0.3, 0.2))

        two = w("B02.1", "two")
        for i, r in enumerate(self.ways):
            on = two + 0.4 * i
            r.update(0.0, smooth(on, on + 0.6, t), "#FFFFFF", 0.85 * (1 - smooth(b22 + 0.2, b22 + 0.7, t))
                     if t > on else 0.0)

        g = self.groups
        found = g["ghost"]._poses(t)[0] if found_in(g["ghost"], t) else None
        trail = self.trails["ghost"]
        if found and g["ghost"].opacity(t) > 0:
            end = (found["s"] - found["route"].start("bridge_l") - 0.35) / trail.s[-1]
            trail.update(0.0, float(np.clip(end, 0, 1)), "#FFFFFF", 0.8 * g["ghost"].opacity(t), fade=True)
        else:
            trail.update(opacity=0.0)
        trail = self.trails["now"]
        mine = g["you"]._poses(t)[0] if found_in(g["you"], t) else None
        if mine and NOW < t < b43:
            end = (mine["s"] - mine["route"].start("bridge_l") - 0.35) / trail.s[-1]
            trail.update(0.0, float(np.clip(end, 0, 1)), Q("shortcut"), 0.95 * (1 - smooth(b43 - 0.35, b43, t)), fade=True)
        else:
            trail.update(opacity=0.0)
        trail = self.trails["ahead"]
        skip = w("B03.2", "skip")
        k = between(t, w("B03.2", "one") - 0.6, skip + 0.4, 0.3)
        if mine and k > 0:
            s = mine["s"] - mine["route"].start("bridge_l")
            lo, hi = (s + 0.45) / trail.s[-1], (s + 3.0) / trail.s[-1]
            # the band's clear end leads: it is drawn from far to near
            trail.update(float(np.clip(lo, 0, 1)), float(np.clip(hi, 0, 1)), Q("shortcut"), 0.9 * k)
        else:
            trail.update(opacity=0.0)

        # B04.4: the way one car now goes, drawn as the two 40s light
        k = between(t, b44 + 0.04, b44 + 3.0, 0.3)
        self.trace.update(0.0, smooth(b44 + 0.04, b44 + 1.5, t), "#FFFFFF", 0.9 * k)

    def _puff(self, t, poses):
        # dust: where the shortcut will join, where it lands, where the barriers land
        spots = []
        for p in (town.A, town.B):
            spots.append((b31 + 0.15, p, 0.5, 6))
            spots.append((LAND, p, 0.8, 5))
        path = town.ROADS["short"]
        mid = path.at(path.length / 2)[0]
        spots.append((LAND, mid, 0.8, 6))
        live = []
        for i, (at, p, spread, n) in enumerate(spots):
            rng = np.random.default_rng(300 + i)
            for _ in range(n):
                dx, dy, size, late = rng.uniform(-1, 1), rng.uniform(-0.5, 0.5), rng.uniform(0.14, 0.26), rng.uniform(0, 0.1)
                a = t - at - late
                if 0 <= a < 0.55:
                    live.append(((p[0] + dx * (0.15 + spread * a), p[1] + dy * 0.5, 0.12 + 0.5 * a), size * (0.7 + 1.5 * a),
                                 0.7 * (1 - a / 0.55) ** 1.3))
        for k, (px, py) in enumerate(((town.ROADS["short"].at(0.5)[0]), (town.ROADS["short"].at(path.length - 0.5)[0]))):
            a = t - CLOSE
            if 0 <= a < 0.5:
                for j in range(5):
                    live.append(((px + (j - 2) * (0.12 + 0.3 * a), py - 0.18 + 0.05 * (j % 2), 0.08 + 0.4 * a),
                                 0.12 * (0.7 + 1.5 * a), 0.7 * (1 - a / 0.5) ** 1.3))
        for puff, item in zip(self.puffs, live + [None] * len(self.puffs)):
            if item:
                puff.update(*item)
            else:
                puff.update()
        # exhaust while the jam idles
        queue = [p for name in ("queue0", "queue1") for p in poses.get(name, []) if p]
        for i, puff in enumerate(self.fumes):
            if b44 < t < b45 + 0.3 and i < len(queue):
                p = queue[i]
                a = ((t - b44) * 1.15 + 0.37 * i) % 1.0
                back = 0.28 + 0.22 * a
                puff.update((p["x"] - back * np.cos(p["yaw"]), p["y"] - back * np.sin(p["yaw"]) - 0.12,
                             p["z"] + 0.12 + 0.3 * a), 0.07 + 0.13 * a, 0.55 * np.sin(np.pi * a))
            else:
                puff.update()

    def _drop_barriers(self, t, dz):
        for i, move in enumerate(self.barriers):
            at = CLOSE + 0.07 * i
            if t < at - 0.38:
                move((0, 0, -3))
                continue
            if t < at:
                k = (t - (at - 0.38)) / 0.38
                h = 2.6 * (1 - k * k)
            else:
                a = t - at
                h = 0.07 * abs(np.sin(a * np.pi / 0.24)) * np.exp(-a * 8) if a < 0.55 else 0.0
            move((0, 0, h + dz))


def found_in(group, t) -> bool:
    return group.on <= t < group.off
