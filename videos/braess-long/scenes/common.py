"""Shared pieces of the braess-long scenes: the toy city set, lights, sky, camera, the trip board
faces, and the traffic simulation in which every car drives a whole route through the round
junctions (shots.yaml global.traffic_rule: no car ever pops in or out on screen).

Routes (driving direction):
  top: home street -> narrow_top -> A -> express_top -> W -> work street
  bot: home street -> H -> express_bot -> B -> narrow_bot -> W -> work street
  cut: home street -> narrow_top -> A -> shortcut -> B -> narrow_bot -> W -> work street
Cars are born at the far west end of the home street (x -35, off screen in every city shot) and
leave at the far east end of the work street (x +35).
"""

from __future__ import annotations

import bisect
import sys
from pathlib import Path

VD = Path(__file__).resolve().parents[1]
for p in (VD / "world", VD):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import manimgx as m
import numpy as np

import cars as C
import shapes as G
import signs
import toy
from look import LOOK

X = LOOK.extra
AMB, BLU, GRN, RED, WHT = signs.AMBER, "#5CC4FF", "#57E39A", "#FF5544", "#FFF3DC"
ENV = toy.env_hdr(VD / "build" / "env_toy.hdr")
LIGHT = {  # key direction, colour, intensity, env (same as the approved hero stills)
    "morning": ((5.0, 4.0, 2.6), "#FFE6C0", 1.15, 0.38),
    "golden": ((-6.5, 2.5, 1.5), "#FFB060", 1.25, 0.3),
    "late": ((-3.0, 6.0, 1.3), "#FF9A68", 1.25, 0.3),
}
CROWD = ["#B3202E", "#1F3F7A", "#146A63", "#5B2A6E", "#D4571E", "#2A2F38", "#C9A227", "#3F7F3A", "#8C99A6"]
KINDS = ("sedan", "hatch", "suv", "sedan", "luxury", "hatch", "van", "suv")


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return np.asarray(a, float) * (1 - k) + np.asarray(b, float) * k


# ── set, light, sky, camera ────────────────────────────────────────────────────────────
class Lights:
    """The city rig (engine shadows off: shadows are baked into the ground), with handles so a
    scene can warm, dim or re-aim it per shot."""

    def __init__(self, scene, kind="morning"):
        key, col, i, env = LIGHT[kind]
        self.env = m.EnvironmentLight(ENV, intensity=env)
        self.key = m.SunLight(np.array(key, float), color=col, intensity=i, shadows=False)
        self.fill = m.SunLight(np.array([-3.0, 6.0, 3.0]), color="#8FB4FF", intensity=0.35, shadows=False)
        self.base = (env, i, 0.35)
        scene.add(self.env, self.key, self.fill)

    def workshop(self, scene, on: bool):
        """Swap in the workshop's own reflections (steel needs a contrasty room to mirror)."""
        if getattr(self, "_ws", False) == on:
            return
        import workshop as WS
        scene.remove(self.env)
        self.env = (m.EnvironmentLight(WS.env_hdr(VD / "build" / "env_workshop.hdr"), intensity=0.55) if on
                    else m.EnvironmentLight(ENV, intensity=self.base[0]))
        scene.add(self.env)
        self._ws = on

    def scale(self, k):
        e, i, f = self.base
        self.env.intensity, self.key.intensity, self.fill.intensity = e * k, i * k, f * k


def sky_ring(kind="morning", radius=42.0):
    """A full textured sky round the city (unlit, so it never shades anything)."""
    from sky import sky_wall
    return sky_wall(0.0, kind, radius=radius, centre=(0.0, 0.0), spread=180.0)


def city_set(scene, shortcut=True, kind="morning"):
    toy.REGION, toy.SUN = None, LIGHT[kind][0]
    scene.add(toy.scenery(shortcut), paints(), sky_ring(kind))
    for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
        scene.add(toy.role_lines(name))


def setup_camera(scene, exposure=1.0):
    cam = scene.camera
    cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "linear", exposure, 0.02, 0.6


def place(scene, eye, target, fov):
    """Camera at `eye` looking at `target`, `fov` degrees across the frame's height."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    phi, theta = np.arccos(np.clip(d[2] / f, -1, 1)), np.arctan2(d[1], d[0])
    scene.set_camera_orientation(phi=phi, theta=theta, zoom=4.0 / (f * np.tan(np.radians(fov) / 2)), focal_distance=f)
    scene.camera.frame.move_to(target)


def paints():
    out = m.Group()
    for name in ("express_top", "express_bot"):
        x, y, _ = toy.ROADS[name].at(toy.ROADS[name].length * 0.5)
        out.add(signs.paint((x, y, 0.004), 0.85, "45", "#7FC4FF", 520))
    return out


def street_sign(name, minutes, color=AMB):
    """A pole sign beside a narrow street: its minutes now."""
    r = toy.ROADS[name]
    x, y, _ = r.at(r.length * 0.8)
    side = 0.75 if name == "narrow_top" else -0.75
    return signs.board((x, y + side, 0.8), 0.5, signs.dots(((str(minutes), color, 2), ("MIN", color, 1))), 82, ground=0.0,
                       posts=1, yaw=-np.pi / 2, rim=0.02, depth=0.04)  # both narrow roads run west to east: face the drivers


# ── the trip board: one fixed lamp field, so its size never jumps when its words change ──
FIELD = (116, 64)
BOARD_AT = (-7.6, toy.H[1], 1.45)
_BOARDS: dict = {}


def face(title, rows, title_color=AMB):
    """`rows` = (((text, colour), ...), ...): up to three rows of big (scale 2) lamps, each row's
    parts side by side; a colour of None keeps the part's place dark."""
    W, H = FIELD
    head = signs._grid(title)
    items = [(head, title_color, 1, (W - head.shape[1]) // 2, 3)]

    def width(row):
        return sum(2 * signs._grid(t).shape[1] for t, _ in row) + 5 * (len(row) - 1)

    ys = {1: (28,), 2: (17, 38), 3: (13, 30, 47)}[len(rows)] if rows else ()
    for row, y in zip(rows, ys):
        x = (W - width(row)) // 2
        for text, col in row:
            g = signs._grid(text)
            if col:
                items.append((g, col, 2, x, y))
            x += 2 * g.shape[1] + 5
    return signs._lamps(W, H, tuple(items))


def trip_board(title="TRIP MINUTES", rows=(), title_color=AMB):
    """The overhead gantry across the top narrow street near home, facing the drivers (west)."""
    key = (title, rows, title_color)
    if key not in _BOARDS:
        _BOARDS[key] = signs.board(BOARD_AT, 1.5, face(title, rows, title_color), 84, ground=0.0, posts=2,
                                   yaw=-np.pi / 2, rim=0.04, depth=0.06)
    return _BOARDS[key]


def sum_row(a="20", b="45", c="65", ca=AMB, cb=BLU, cc=WHT):
    return ((a, ca), ("+", WHT if cb else None), (b, cb), ("=", WHT if cc else None), (c, cc))


# ── traffic ────────────────────────────────────────────────────────────────────────────
def _dense(p, step=0.04):
    p = np.asarray(p, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    q = np.linspace(0, s[-1], max(2, int(s[-1] / step) + 1))
    return np.c_[np.interp(q, s, p[:, 0]), np.interp(q, s, p[:, 1])]


LINKS = {"home": np.array([[-35.0, toy.H[1]], toy.H]), "work": np.array([toy.W, [35.0, toy.W[1]]])}
LINKS.update({n: toy.ROADS[n].p for n in ("narrow_top", "express_top", "express_bot", "narrow_bot", "shortcut")})
LANES = {"express_top": (-0.7, -0.25, 0.25, 0.7), "express_bot": (-0.7, -0.25, 0.25, 0.7)}
ROUTES = {"top": ("home", "narrow_top", "express_top", "work"),
          "bot": ("home", "express_bot", "narrow_bot", "work"),
          "cut": ("home", "narrow_top", "shortcut", "narrow_bot", "work")}
FEEDERS = {}  # link -> the links that flow into it
for _r in ROUTES.values():
    for _a, _b in zip(_r, _r[1:]):
        FEEDERS.setdefault(_b, set()).add(_a)
SPEED = {"home": 1.5, "work": 1.6, "narrow_top": 0.9, "narrow_bot": 0.9, "express_top": 1.9, "express_bot": 1.9,
         "shortcut": 1.7}
TURN_R = 0.8  # how far before and after a node the route bends (inside the junction circle, r 1.2)


RING_R, APPROACH = 0.8, 1.35  # the lane round each junction's island (paint ring 0.5, pad 1.2)
NODES = np.array([toy.H, toy.A, toy.B, toy.W], float)


def _bez(p0, t0, p3, t3, n=24):
    L = np.linalg.norm(p3 - p0) * 0.45
    p1, p2 = p0 + t0 * L, p3 - t3 * L
    u = np.linspace(0, 1, n)[:, None]
    return (1 - u) ** 3 * p0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u**2 * p2 + u**3 * p3


class Route:
    """One route's centre line: its links joined; at each junction the car drives round the
    island counter-clockwise (keep it on the left), entering and leaving on smooth curves."""

    def __init__(self, name):
        self.name, self.links = name, ROUTES[name]
        parts = [_dense(LINKS[l]) for l in self.links]
        pts, nodes = [parts[0]], []
        for p in parts[1:]:
            nodes.append(np.asarray(p[0], float))
            pts.append(p[1:])
        P = np.vstack(pts)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]

        def at(q):
            return np.array([np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])])

        mids, starts, ends = [], [], []
        for node in nodes:
            sn = s[np.argmin(np.hypot(*(P - node).T))]
            a, b = sn - APPROACH, sn + APPROACH
            pa, pb = at(a), at(b)
            din = at(a) - at(a - 0.05); din /= np.linalg.norm(din)
            dout = at(b + 0.05) - at(b); dout /= np.linalg.norm(dout)
            a_in = np.arctan2(-din[1], -din[0]) + 0.55
            a_out = np.arctan2(dout[1], dout[0]) - 0.55
            while a_out < a_in + 0.3:
                a_out += 2 * np.pi
            ring = lambda q: node + RING_R * np.array([np.cos(q), np.sin(q)])
            tang = lambda q: np.array([-np.sin(q), np.cos(q)])
            arc = np.array([ring(q) for q in np.linspace(a_in, a_out, max(8, int((a_out - a_in) * RING_R / 0.04)))])
            path = np.vstack([_bez(pa, din, ring(a_in), tang(a_in))[:-1], arc, _bez(ring(a_out), tang(a_out), pb, dout)[1:]])
            mid = arc[len(arc) // 2]
            ends.append(pa); starts.append(pb)
            P = np.vstack([P[s < a], path, P[s > b]])
            s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
            mids.append(mid)
        self.P, self.s, self.length = P, s, float(s[-1])
        self.bounds = [0.0] + [float(s[np.argmin(np.hypot(*(P - q).T))]) for q in mids] + [self.length]
        near = lambda q: float(s[np.argmin(np.hypot(*(P - q).T))])
        # each link measured from the same place on every route: APPROACH before its first node
        self.starts = [0.0] + [near(q) - APPROACH for q in starts]
        self.ends = [near(q) + APPROACH for q in ends] + [self.length]

    def link_at(self, s):
        return min(bisect.bisect_right(self.bounds, s) - 1, len(self.links) - 1)

    def xy(self, s):
        return np.interp(s, self.s, self.P[:, 0]), np.interp(s, self.s, self.P[:, 1])


RT = {n: Route(n) for n in ROUTES}


NSLOT = 120  # fixed pools: slot 0 is your car, the rest the crowd (colour and body fixed per slot)


def slot_look(i):
    return (X["you"], "sedan") if i == 0 else (CROWD[i % len(CROWD)], KINDS[i % len(KINDS)])


class Car:
    __slots__ = ("id", "route", "s", "v", "lane", "brake", "you", "slot", "hold")

    def __init__(self, id_, route, s, v, lane, slot):
        self.id, self.route, self.s, self.v, self.lane, self.slot = id_, route, s, v, lane, slot
        self.you = slot == 0
        self.brake, self.hold = False, False

    def lane_on(self, link):
        lanes = LANES.get(link)
        return lanes[self.lane % len(lanes)] if lanes else 0.0


class Traffic:
    """A small car-following model on the route network. The scene sets, at any time:
      share = {route: weight} for new cars, rate = cars/s born, speed[link] multipliers,
      wave[link] = (amplitude, rate, k) stop-and-go on a link, halt (0..1: everyone stops),
      closed = links nobody may enter (cars that can still turn away are re-routed)."""

    G0, TH, AMAX, BMAX = 0.64, 0.75, 1.6, 3.5

    def __init__(self, share=None, rate=0.9, seed=3):
        self.cars: list[Car] = []
        self.t, self.next_id, self.acc = 0.0, 1, 0.0
        self.share = share or {"top": 0.5, "bot": 0.5}
        self.rate = rate
        self.speed = {k: 1.0 for k in SPEED}
        self.wave = {}
        self.halt = 0.0
        self.closed: set[str] = set()
        self.barrier: set[str] = set()  # links whose entry barrier is down: stop line 1.3 past the node
        self.rng = np.random.default_rng(seed)

    # car helpers
    def link(self, c):
        return RT[c.route].links[RT[c.route].link_at(c.s)]

    def local(self, c):
        r = RT[c.route]
        i = r.link_at(c.s)
        return i, c.s - r.starts[i], r.ends[i] - c.s

    def free_slot(self):
        used = {c.slot for c in self.cars}
        return next((i for i in range(1, NSLOT) if i not in used), None)

    def add(self, route, s, v=0.5, lane=None):
        slot = self.free_slot()
        if slot is None:
            return None
        c = Car(self.next_id, route, s, v, int(self.rng.integers(0, 4)) if lane is None else lane, slot)
        self.next_id += 1
        self.cars.append(c)
        return c

    def make_you(self, c):
        c.slot, c.you = 0, True

    def reroute(self, c, to):
        """Switch a car to another route that shares the links it has used so far."""
        a, b = RT[c.route], RT[to]
        i, ls, _ = self.local(c)
        if a.links[: i + 1] != b.links[: i + 1]:
            return False
        c.route, c.s = to, b.starts[i] + ls
        return True

    def vdes(self, c, link, ls):
        v = SPEED[link] * self.speed.get(link, 1.0)
        if c.id in self.inj:  # round the island at roundabout speed
            v = min(v, 0.85)
        if link in self.wave:
            amp, w, k = self.wave[link]
            v *= max(0.0, 1.0 + amp * np.sin(w * self.t + k * ls + 0.37 * c.id))
        return v * (1.0 - self.halt)

    def _junction_gaps(self):
        """For cars near a junction: the distance to the nearest car in front of them (any route)."""
        P, Hd, ids, V = [], [], [], []
        self.inj = set()
        for c in self.cars:
            r = RT[c.route]
            x, y = r.xy(c.s)
            if np.min(np.hypot(NODES[:, 0] - x, NODES[:, 1] - y)) > 2.2:
                continue
            x1, y1 = r.xy(min(c.s + 0.05, r.length))
            h = np.array([x1 - x, y1 - y]); h /= max(np.linalg.norm(h), 1e-9)
            P.append((x, y)); Hd.append(h); ids.append(c.id); V.append(c.v)
        out = {}
        self.inj = {i for i, (x, y) in zip(ids, P)
                    if np.min(np.hypot(NODES[:, 0] - x, NODES[:, 1] - y)) < APPROACH + 0.1}
        if len(P) < 2:
            return out
        P, Hd = np.array(P), np.array(Hd)
        D = P[None, :, :] - P[:, None, :]  # i -> j
        dist = np.hypot(D[..., 0], D[..., 1])
        fwd = np.einsum("ijk,ik->ij", D, Hd)
        side = np.abs(D[..., 0] * Hd[:, None, 1] - D[..., 1] * Hd[:, None, 0])
        idarr = np.array(ids)
        older = idarr[None, :] < idarr[:, None]  # j was born before i
        F = P + Hd * np.array(V)[:, None] * 0.6  # where each car will be in 0.6 s
        fdist = np.hypot(*(F[None, :, :] - F[:, None, :]).transpose(2, 0, 1))
        cone = (fwd > 0.12) & (side < 0.42) & (dist < 1.0)  # j is in front of i, in its path
        np.fill_diagonal(cone, False)
        cone &= ~(cone & cone.T & ~older)  # both in front of each other: the younger waits
        prio = (((dist < 0.62) & (fwd > -0.15)) | ((fdist < 0.58) & (dist < 1.6) & (fwd > -0.3))) & older & ~cone.T
        ahead = cone | prio
        np.fill_diagonal(ahead, False)
        for i in range(len(ids)):
            js = np.nonzero(ahead[i])[0]
            if len(js):
                out[ids[i]] = float(dist[i, js].min())
        return out

    def step(self, dt):
        self.t += dt
        # births at the far west end of the home street
        self.acc = min(self.acc + self.rate * dt, 3.0)
        first = min((c.s for c in self.cars), default=99.0)
        if self.acc >= 1.0 and first > self.G0 + 0.35 and self.halt < 0.5:
            names, w = zip(*self.share.items())
            w = np.asarray(w, float)
            route = names[int(self.rng.choice(len(names), p=w / w.sum()))]
            self.add(route, 0.0, SPEED["home"] * 0.8)
            self.acc -= 1.0
        # re-route cars heading into a closed link while they still can turn away
        for c in self.cars:
            r = RT[c.route]
            i = r.link_at(c.s)
            if any(l in self.closed for l in r.links[i + 1:]):
                ok = [alt for alt in ("top", "bot", "cut") if alt != c.route
                      and not any(l in self.closed for l in RT[alt].links[i:])
                      and RT[alt].links[: i + 1] == r.links[: i + 1] and r.bounds[i + 1] - c.s > 0.4]
                if ok:
                    self.reroute(c, ok[(c.id * 7) % len(ok)])
        # who is in front of whom, per link and lane
        info = {}
        groups: dict = {}
        for c in self.cars:
            i, ls, rem = self.local(c)
            link = RT[c.route].links[i]
            nxt = RT[c.route].links[i + 1] if i + 1 < len(RT[c.route].links) else None
            info[c.id] = (link, ls, rem, nxt)
            groups.setdefault((link, c.lane_on(link)), []).append(c)
        for g in groups.values():
            g.sort(key=lambda c: -info[c.id][1])
        heads = {}  # per link: its cars nearest the start, every lane
        for (link, lane), g in groups.items():
            heads.setdefault(link, []).append(g[-1])
        fronts = [(k, g[0]) for k, g in groups.items()]  # each lane's car nearest the end
        succ = {}
        for r in ROUTES.values():
            for a, b in zip(r, r[1:]):
                succ.setdefault(a, set()).add(b)
        near = self._junction_gaps()
        for (link, lane), g in groups.items():
            for j, c in enumerate(g):
                _, ls, rem, nxt = info[c.id]
                inj = c.id in self.inj
                if j > 0:
                    gap = 99.0 if inj or g[j - 1].id in self.inj else info[g[j - 1].id][1] - ls
                else:
                    gap = 99.0
                    # anyone who just left this link, whichever way they went (they are still
                    # in the junction right ahead), and anyone ahead on my own next link
                    for b in succ.get(link, ()):
                        for h in heads.get(b, ()):
                            same = b == nxt and h.lane_on(b) == c.lane_on(b)
                            if inj or h.id in self.inj:
                                continue
                            if same or info[h.id][1] < 1.4:
                                if b == nxt or h.lane_on(b) == c.lane_on(b) or LANES.get(link) is None:
                                    gap = min(gap, rem + info[h.id][1])
                    if nxt is not None:
                        if nxt in self.closed and rem > 0.4:
                            gap = min(gap, rem + 0.3)
                vt = min(self.vdes(c, link, ls), max(0.0, (gap - self.G0) / self.TH))
                if c.id in near:  # in a junction: nobody drives into a car ahead of it, whatever its route
                    vt = min(vt, max(0.0, (near[c.id] - 0.46) / self.TH))
                for b in self.barrier:  # nobody passes a lowered barrier
                    rr = RT[c.route]
                    if b in rr.links:
                        d = rr.starts[rr.links.index(b)] + 1.3 - c.s
                        if d > -0.05:
                            vt = min(vt, max(0.0, d / self.TH))
                bmax = self.BMAX * (3.0 if self.halt > 0 else 1.0)
                dv = float(np.clip(vt - c.v, -bmax * dt, self.AMAX * dt))
                c.brake = dv < -0.5 * dt or (c.v + dv < 0.06)
                c.v += dv
        for c in self.cars:
            c.s += c.v * dt
        self.cars = [c for c in self.cars if c.s < RT[c.route].length - 0.05]

    def run(self, seconds, dt=1 / 30):
        n = max(1, int(round(seconds / dt)))
        for _ in range(n):
            self.step(seconds / n)

    # drawing
    def pose(self, c):
        r = RT[c.route]

        def at(s):
            i = r.link_at(s)
            lane = c.lane_on(r.links[i])
            for j, b in ((i, r.bounds[i]), (i + 1, r.bounds[i + 1] if i + 1 < len(r.bounds) else 1e9)):
                if 0 < j < len(r.links) and abs(s - b) < TURN_R:  # blend lanes through the junction
                    k = ease((s - (b - TURN_R)) / (2 * TURN_R))
                    lane = c.lane_on(r.links[j - 1]) * (1 - k) + c.lane_on(r.links[j]) * k
            bx, by = r.xy(s)
            dn = float(np.min(np.hypot(NODES[:, 0] - bx, NODES[:, 1] - by)))
            lane *= ease((dn - 1.05) / 0.5)
            x0, y0 = r.xy(max(s - 0.03, 0))
            x1, y1 = r.xy(min(s + 0.03, r.length))
            yaw = np.arctan2(y1 - y0, x1 - x0)
            x, y = r.xy(s)
            return x + np.sin(yaw) * lane, y - np.cos(yaw) * lane

        xa, ya = at(max(c.s - 0.06, 0))
        xb, yb = at(min(c.s + 0.06, r.length))
        x, y = at(c.s)
        return x, y, float(np.arctan2(yb - ya, xb - xa))

    def poses(self):
        """(slot, x, y, yaw, brake) for every car."""
        return [(c.slot, *self.pose(c), c.brake) for c in self.cars]

    # continuity between scene files
    def dump(self):
        return {"t": self.t, "next": self.next_id, "acc": self.acc,
                "cars": [[c.id, c.route, c.s, c.v, c.lane, c.slot] for c in self.cars]}

    @classmethod
    def load(cls, d, **kw):
        tr = cls(**kw)
        tr.t, tr.next_id, tr.acc = d["t"], d["next"], d["acc"]
        for id_, route, s, v, lane, slot in d["cars"]:
            tr.cars.append(Car(id_, route, s, v, lane, slot))
        return tr


class Pool:
    """NSLOT copies of a small mesh in one MeshMobject; each frame every copy is moved in place
    (a new mesh per frame leaks GPU memory: 8.8 GB in 20 s, tested 2026-11-29). Hidden copies
    sink far under the ground."""

    def __init__(self, per_slot, material=None, lit=True, opacity=1.0):
        Vs, Fs, Cs, S = [], [], [], []
        off = 0
        for i, parts in enumerate(per_slot):
            for (V, F), col in parts:
                Vs.append(np.asarray(V, float)); Fs.append(np.asarray(F) + off)
                Cs.append(np.tile(np.r_[G.rgb(col), opacity], (len(V), 1))); S.append(np.full(len(V), i))
                off += len(V)
        self.local, self.slot = np.concatenate(Vs), np.concatenate(S)
        self.mob = m.MeshMobject(self.local + [0, 0, -80.0], np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
        if material:
            self.mob.set_material(m.Material(**material))

    def update(self, X_, Y_, Yaw, show):
        x, y, yaw, sh = X_[self.slot], Y_[self.slot], Yaw[self.slot], show[self.slot]
        c, s_ = np.cos(yaw), np.sin(yaw)
        L = self.local
        P = np.c_[L[:, 0] * c - L[:, 1] * s_ + x, L[:, 0] * s_ + L[:, 1] * c + y, L[:, 2] - 80.0 * (~sh)]
        self.mob.points = P


def _hull(pts):
    """Convex hull, counter-clockwise (Andrew's monotone chain)."""
    pts = sorted(map(tuple, pts))

    def half(seq):
        out = []
        for p in seq:
            while len(out) >= 2 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 0:
                out.pop()
            out.append(p)
        return out

    lo, hi = half(pts), half(pts[::-1])
    return np.array(lo[:-1] + hi[:-1])


class Fleet:
    """Every car of the town as fixed pools: bodies per material, brake lamps, glows, shadows."""

    LEN, GIRTH = 0.5, 1.15

    def __init__(self):
        k = np.array([self.LEN, self.LEN * self.GIRTH, self.LEN * self.GIRTH])
        self.pools = []
        for mat in C.MATS:
            per = []
            for i in range(NSLOT):
                colr, kind = slot_look(i)
                parts = []
                for (V, F), col in C.model(kind)[mat]:
                    col = colr if col is None else ("#9A1B16" if col == "tail" else col)
                    parts.append(((V * k, F), col))
                per.append(parts)
            self.pools.append(Pool(per, material=C.MATS[mat]))
        L = self.LEN
        lamp, glow = [], []
        for sg in (-1, 1):
            lamp.append((G.box((-L * 0.52, sg * L * 0.17, L * 0.27), (0.05, 0.05, 0.035)), "#FF2A1F"))
        glow.append((G.box((-L * 0.52 - 0.22, 0.0, 0.004), (0.34, 0.3, 0.002)), "#FF3A2A"))
        self.lamps = Pool([lamp] * NSLOT, lit=False)
        self.glows = Pool([glow] * NSLOT, lit=False, opacity=0.35)
        # shadows: one 8-point fan per slot, recomputed each frame
        n = NSLOT * 8
        F = np.array([[i * 8, i * 8 + j, i * 8 + j + 1] for i in range(NSLOT) for j in range(1, 7)])
        self.shadow = m.MeshMobject(np.zeros((n, 3)) - [0, 0, 80.0], F,
                                    vertex_colors=np.tile(np.r_[G.rgb("#141A33"), 0.5], (n, 1)))
        self.group = m.Group(*[p.mob for p in self.pools], self.lamps.mob, self.glows.mob, self.shadow)

    def update(self, poses, brake_all=False, forced=()):
        X_, Y_, Yaw = np.zeros(NSLOT), np.zeros(NSLOT), np.zeros(NSLOT)
        show, brk = np.zeros(NSLOT, bool), np.zeros(NSLOT, bool)
        for slot, x, y, yaw, b in poses:
            X_[slot], Y_[slot], Yaw[slot], show[slot] = x, y, yaw, True
            brk[slot] = b or brake_all or slot in forced
        for p in self.pools:
            p.update(X_, Y_, Yaw, show)
        for p in (self.lamps, self.glows):
            p.update(X_, Y_, Yaw, show & brk)
        # shadows: the car's box swept along the sun (Minkowski sum of a rectangle and a segment)
        sun = np.asarray(toy.SUN, float)
        sh = -sun[:2] / sun[2] * self.LEN * 0.42
        L2, W2 = self.LEN / 2, self.LEN * 0.48 / 2
        P = np.zeros((NSLOT, 8, 3))
        P[:, :, 2] = 0.006 - 80.0 * (~show)[:, None]
        rect = np.array([(L2, W2), (-L2, W2), (-L2, -W2), (L2, -W2)])
        for i in np.nonzero(show)[0]:
            c, s_ = np.cos(Yaw[i]), np.sin(Yaw[i])
            q = rect @ np.array([[c, s_], [-s_, c]]) + [X_[i], Y_[i]]
            hull = _hull(np.vstack([q, q + sh]))
            P[i, :, :2] = np.vstack([hull, np.repeat(hull[-1:], 8 - len(hull), 0)])
        self.shadow.points = P.reshape(-1, 3)

# ── word cues: absolute scene times of words in a beat about to be played ─────────────
def cues(scene, beat_id):
    """Start times (scene clock) of each word of the beat, if it starts now."""
    b = scene.script.beats[beat_id]
    sp = scene.speech(b.text, b.voice(scene.base_voice))
    t0 = scene.time
    return [t0 + w.start for w in sp.words], t0 + sp.duration
