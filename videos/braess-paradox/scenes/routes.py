"""The town's traffic as a pure function of the video's time T.

A route is home → two roads → work; a car's place on it is one number s (units along the route).
Left way = bridge then long road (LEFT), right way = long road then bridge (RIGHT), and the new
one = bridge, shortcut, bridge (CUT). Cars come in casts (one fleet mesh each) that are born once
and move: split flows (4 per road, exactly, once full), queues, your car, and the remembered car."""

from __future__ import annotations

import numpy as np
from scipy.interpolate import PchipInterpolator

import town
from common import CLOCK as T
from common import X, smooth

APPROACH = town.spline([(-1.93, 4.95), (-1.55, 4.45), (-0.8, 4.12), tuple(town.S)])  # out of the village
EXIT = town.spline(town.AVENUE)
SPACE, JAM_LEN, CAR = 0.475, 0.47, 0.54
KINDS = ("sedan", "hatch", "suv", "sedan", "luxury", "hatch", "sports", "suv")


class Route:
    def __init__(self, *roads: str):
        self.segs = ["approach", *roads, "exit"]
        lengths = [APPROACH.length] + [town.ROADS[r].length for r in roads] + [EXIT.length]
        self.cuts = np.r_[0.0, np.cumsum(lengths)]
        self.total = float(self.cuts[-1])

    def start(self, road: str) -> float:
        return float(self.cuts[self.segs.index(road)])

    def s(self, road: str, share: float) -> float:
        return self.start(road) + share * town.ROADS[road].length

    def segment(self, s: float) -> tuple[str, float]:
        i = int(np.clip(np.searchsorted(self.cuts, s, "right") - 1, 0, len(self.segs) - 1))
        return self.segs[i], s - float(self.cuts[i])

    def point(self, s: float, side: int = 1):
        """(x, y, z, yaw, pitch) at s; `side` picks one of a long road's two lanes. Where two roads
        meet, the car rounds the corner."""
        s = float(np.clip(s, 0, self.total))
        near = float(np.min(np.abs(self.cuts[1:-1] - s)))
        if near >= 0.3:
            return self._raw(s, side)
        k = 1 - near / 0.3
        a, b = self._raw(max(s - 0.28 * k - 0.01, 0), side), self._raw(min(s + 0.28 * k + 0.01, self.total), side)
        x, y, z, yaw, pitch = self._raw(s, side)
        x, y = (a[0] + 2 * x + b[0]) / 4, (a[1] + 2 * y + b[1]) / 4
        ahead, behind = self._raw(min(s + 0.26, self.total), side), self._raw(max(s - 0.26, 0), side)
        turned = float(np.arctan2(ahead[1] - behind[1], ahead[0] - behind[0]))
        swing = (turned - yaw + np.pi) % (2 * np.pi) - np.pi
        return x, y, z, yaw + swing * min(k * 1.5, 1.0), pitch

    def _raw(self, s: float, side: int):
        name, d = self.segment(float(np.clip(s, 0, self.total)))
        if name == "approach":
            p, yaw = APPROACH.at(d)
            return float(p[0]), float(p[1]), 0.022, yaw, 0.0
        if name == "exit":  # into work in two lanes: the left way keeps south, the others north
            x, y = EXIT.at(d)[0]
            yaw = EXIT.at(d)[1]
            side = (0.14 if self.segs[-2] == "long_l" else -0.14) * smooth(0.0, 0.25, d)
            return float(x + side * np.sin(yaw)), float(y - side * np.cos(yaw)), 0.022, yaw, 0.0
        lane = 0.0
        if name.startswith("long"):
            lane = side * town.LANE * town.broad(name, d)
        return town.place(name, d, lane)

    def pose(self, s: float | None, brake: bool = False, side: int = 1):
        """A car's pose, or None when it is not on the route. It comes out of home and goes into
        work growing and shrinking over a short stretch."""
        if s is None or s < 0.0 or s > self.total:
            return None
        x, y, z, yaw, pitch = self.point(s, side)
        scale = float(np.clip(min(s, self.total - s) / 0.45, 0.04, 1.0))
        return dict(x=x, y=y, z=z, yaw=yaw, pitch=pitch, brake=brake, scale=scale, route=self, s=s)


LEFT = Route("bridge_l", "long_l")
RIGHT = Route("long_r", "bridge_r")
CUT = Route("bridge_l", "short", "bridge_r")


def car(i: int, length: float, kind: str | None = None, color: str | None = None) -> dict:
    return dict(kind=kind or KINDS[i % len(KINDS)], color=color or X["town_cars"][i % len(X["town_cars"])],
                length=length, girth=1.2)


class Group:
    """A cast of cars: `poses(t)` and `opacity(t)`; alive between `on` and `off`."""

    def __init__(self, cast, poses, on: float, off: float, opacity=None):
        self.cast, self._poses, self.on, self.off = cast, poses, on, off
        self.opacity = opacity or (lambda t: 1.0)

    def poses(self, t: float) -> list:
        if not self.on <= t < self.off or self.opacity(t) <= 0.01:
            return [None] * len(self.cast)
        return self._poses(t)


# ── split flows: half the town each way ──────────────────────────────────────────────────
H = 0.95  # flow seconds between two cars on the same way
# flow time at each joint: approach, first road, second road, exit. A bridge takes three cars' worth,
# a long road six (it is the slow way to cover, however many are on it)
LEGS = (np.array([0.0, 1.0, 4.0, 10.0, 12.0]) * H, np.array([0.0, 1.0, 7.0, 10.0, 12.0]) * H)
COUNT = 13
PERIOD = COUNT * H


def flow(on: float, off: float, rate_keys, right_lead: float, stop=(None, None), opacity=None) -> Group:
    """Cars leave home one after another from `on`. `rate_keys` ((T, speed-up), …) warps the flow's
    own time; `right_lead` starts the right-hand way early (negative) or late; after `stop[way]`
    no new trip starts on that way."""
    ts = np.arange(on - 8.0, off + 1.0, 1 / 240)
    rate = np.interp(ts, [k[0] for k in rate_keys], [k[1] for k in rate_keys])
    phi = np.r_[0.0, np.cumsum(rate[1:] * np.diff(ts))]

    def clock(t):
        return float(np.interp(t, ts, phi))

    phi0 = clock(on)
    cast = [car(2 * i + r, CAR) for r in (0, 1) for i in range(COUNT)]
    lead = H / 2 if right_lead > 0 else right_lead

    def poses(t):
        out = []
        for r, route in enumerate((LEFT, RIGHT)):
            marks = [0.0, route.cuts[1], route.cuts[2], route.cuts[3], route.total]
            for i in range(COUNT):
                first = phi0 + i * H + (lead if r else 0.0)
                tau = clock(t) - first
                if tau < 0:
                    out.append(None)
                    continue
                k = np.floor(tau / PERIOD)
                phase = tau - k * PERIOD
                if (stop[r] is not None and first + k * PERIOD > clock(stop[r])) or phase >= LEGS[r][-1]:
                    out.append(None)
                    continue
                out.append(route.pose(float(np.interp(phase, LEGS[r], marks)), side=1 if i % 2 else -1))
        return out

    return Group(cast, poses, on + min(lead, 0.0), off, opacity)


# ── keyed single cars: yours, the remembered one, the scout ──────────────────────────────
class Track:
    """Pieces of (route, ((T, s), …)); the car is there from the first key to the last."""

    def __init__(self, *pieces):
        self.pieces = [(route, np.array([k[0] for k in keys]), PchipInterpolator(*zip(*keys))) for route, keys in pieces]

    def at(self, t: float):
        for route, ts, f in self.pieces:
            if ts[0] <= t <= ts[-1]:
                return route, float(f(t))
        return None

    def nearest(self, t: float):
        """The car's place at t, or where it last was or will next be (for the camera)."""
        found = self.at(t)
        if found:
            return found
        ends = [(abs(t - ts[i]), route, float(f(ts[i]))) for route, ts, f in self.pieces for i in (0, -1)]
        _, route, s = min(ends, key=lambda e: e[0])
        return route, s


def position(track: Track, t: float) -> np.ndarray:
    route, s = track.nearest(float(t))
    return np.array(route.point(s)[:3])


def heading(track: Track, t: float):
    """Position, and the direction of travel over a stretch of road."""
    route, s = track.nearest(float(t))
    a, b = np.array(route.point(s - 0.5)[:2]), np.array(route.point(s + 0.7)[:2])
    d = (b - a) / (np.linalg.norm(b - a) + 1e-9)
    return np.array(route.point(s)[:3]), np.array([d[0], d[1], 0.0])


def solo(track: Track, cast: dict, braking=lambda t: False) -> Group:
    def poses(t):
        found = track.at(t)
        return [found[0].pose(found[1], braking(t)) if found else None]

    ts = [p[1] for p in track.pieces]
    return Group([cast], poses, min(a[0] for a in ts), max(a[-1] for a in ts) + 1e-3)


b = T.b
b31, b32, b33, b34 = (b(f"B03.{i}") for i in range(1, 5))
b41, b42, b43, b44, b45, b46 = (b(f"B04.{i}") for i in range(1, 7))
b51, b52 = b("B05.1"), b("B05.2")
one, cut, other, skip = (T.w("B03.2", x) for x in ("one", "cut", "other", "skip"))
now42 = T.w("B04.2", "now")
b23, b24 = b("B02.3"), b("B02.4")
s_cut = CUT.start

YOU = Track(
    (CUT, ((b32 + 0.3, 0.5), (one, CUT.s("bridge_l", 0.42)), (cut, CUT.s("short", 0.01)), (cut + 0.65, CUT.s("short", 0.42)),
           (other, CUT.s("bridge_r", 0.02)), (skip, CUT.s("bridge_r", 0.7)), (skip + 1.2, CUT.total - 1.9),
           (b33 - 0.05, CUT.start("exit") + 0.5))),
    (CUT, ((b33 + 6.4, 0.3), (b33 + 8.6, CUT.s("bridge_l", 0.9)), (b34 + 0.1, CUT.s("bridge_l", 0.91)),
           (b34 + 0.65, CUT.s("short", 0.04)), (b34 + 1.25, CUT.s("short", 0.17)), (b34 + 2.9, CUT.s("short", 0.8)),
           (b41 + 0.2, CUT.s("bridge_r", 0.65)), (b41 + 0.7, CUT.total - 2.2), (b41 + 1.6, CUT.total - 0.05))),
    (CUT, ((now42 - 0.05, 0.3), (now42 + 0.55, CUT.s("bridge_l", 0.55)), (now42 + 1.05, CUT.s("short", 0.5)),
           # unhurried at the end of NOW: your car stays above the caption until the camera leaves
           (now42 + 1.9, CUT.s("bridge_r", 0.42)), (now42 + 2.55, CUT.s("bridge_r", 0.6)), (b43 + 0.4, CUT.total - 0.1))),
    (LEFT, ((b45 + 0.45, LEFT.s("bridge_l", 0.30)), (b45 + 3.4, LEFT.s("bridge_l", 0.36)),
            (b45 + 4.2, LEFT.s("bridge_l", 0.55)), (b45 + 4.9, LEFT.s("bridge_l", 0.85)),
            (b45 + 5.35, LEFT.s("long_l", 0.03)), (b45 + 6.5, LEFT.s("long_l", 0.30)),
            (b46 + 0.6, LEFT.s("long_l", 0.93)),
            (b46 + 2.2, LEFT.s("long_l", 1.0) + 0.02), (b46 + 3.1, LEFT.start("exit") + 0.45))),
)
GHOST = Track((LEFT, ((b42 + 0.25, 0.3), (b42 + 1.0, LEFT.s("bridge_l", 0.6)), (T.w("B04.2", "just") - 0.1, LEFT.s("long_l", 0.27)),
                      (b42 + 3.1, LEFT.total - 1.6))))
# the one car that flicks across the new road on "almost no time"
FLICK = Track((CUT, ((b31 + 5.0, 0.3), (b31 + 7.35, CUT.s("short", 0.0)), (b31 + 7.9, CUT.s("short", 1.0)),
                     (b31 + 8.9, CUT.s("bridge_r", 0.9)), (b31 + 9.7, CUT.total - 0.1))))
SCOUT = Track((LEFT, ((b31 + 6.6, 0.2), (b31 + 9.5, LEFT.s("bridge_l", 0.93)), (b32 + 0.2, LEFT.s("bridge_l", 0.95)),
                      (b32 + 1.5, LEFT.s("long_l", 0.45)), (b32 + 3.2, LEFT.total - 0.1))))


def _accel(u: float, a: float, top: float) -> float:
    """Distance gone `u` seconds after setting off."""
    u = max(u, 0.0)
    ramp = top / a
    return 0.5 * a * min(u, ramp) ** 2 + top * max(u - ramp, 0.0)


def _queue(route: Route, road: str, j: int) -> float:
    """Slot j of a queue bumper to bumper back from the far end of a bridge."""
    return route.s(road, 1.0) - 0.25 - SPACE * j


# ── S02: the long road steady, then the bridge filling up ──────────────────────────────
# when each of the six cars drives onto the left bridge (B02.3), and when it drives off again
ENTER = tuple(b23 + x for x in (4.55, 6.2, 6.55, 6.9, 7.25, 7.6))
LEAVE = tuple(b24 - 0.1 + 0.15 * j for j in range(6))


def demo() -> Group:
    cast = [car(i + 1, JAM_LEN) for i in range(6)]

    def poses(t):
        out = []
        for j in range(6):
            slot = _queue(LEFT, "bridge_l", j)
            s = min(LEFT.start("bridge_l") + 0.02 + 3.2 * (t - ENTER[j]), slot)
            held = s >= slot and t < LEAVE[j]
            s += _accel(t - LEAVE[j], 6.0, 3.8)
            out.append(LEFT.pose(s, brake=held))
        return out

    return Group(cast, poses, b23 + 2.6, b24 + 6.0)


def extra_long() -> Group:
    """Three more cars on the left road on "however many": the same speed, between the others."""
    speed = town.ROADS["long_l"].length / (6 * H)
    enters = (b23 + 1.9, b23 + 2.7, b23 + 3.5)
    cast = [car(2 * i + 4, CAR) for i in range(3)]

    def poses(t):
        return [LEFT.pose(LEFT.start("long_l") + speed * (t - at), side=-1 if i % 2 else 1)
                if t > at - 0.5 else None for i, at in enumerate(enters)]

    return Group(cast, poses, b23 + 1.4, b24 + 3.0)


# ── S03: the race, the drain, the stream that follows you ────────────────────────────────
def race() -> Group:
    cast = [car(2 * i + 3, JAM_LEN) for i in range(6)] + [car(6, CAR, "hatch", "#2D62E8")]
    end = LEFT.s("bridge_l", 1.0) - 0.25  # the front car's last place before the junction
    start = end - 0.54

    def poses(t):
        u = t - b33
        front = start + (end - start) * float(np.clip((u - 0.3) / 5.7, 0, 1))
        out = []
        for j, late in enumerate((0.0, 0.0, 0.0, 1.0, 2.0, 3.3)):  # the last three drive up and join
            s = front - SPACE * j - 2.2 * max(late - u, 0.0) + _accel(u - 6.2 - 0.07 * j, 14.0, 6.0)
            out.append(LEFT.pose(s, brake=u < 6.2))
        lo, hi = RIGHT.s("long_r", 0.25), RIGHT.s("long_r", 1.0)
        s = lo + (hi - lo) / 6.3 * float(np.clip(u - 0.3, 0, 6.3))
        out.append(RIGHT.pose(s + _accel(u - 6.8, 4.0, 2.5)))
        return out

    return Group(cast, poses, b33, b34 + 0.4, lambda t: smooth(b33, b33 + 0.3, t) * (1 - smooth(b34, b34 + 0.35, t)))


def drain() -> Group:
    cast = [car(i + 5, CAR) for i in range(3)]

    def poses(t):
        return [LEFT.pose(LEFT.s("long_l", k) + 1.6 * (t - b34 - 0.6), side=1 if i % 2 else -1)
                for i, k in enumerate((0.25, 0.52, 0.78))]

    return Group(cast, poses, b34, b41 + 0.8, lambda t: smooth(b34, b34 + 0.35, t) * (1 - smooth(b41 + 0.2, b41 + 0.8, t)))


def stream() -> Group:
    """Everyone follows you over the shortcut, and ends bumper to bumper on both bridges."""
    cast = [car(i + 2, JAM_LEN) for i in range(12)]
    first = b34 + 0.05
    slots = [_queue(CUT, "bridge_r", j) for j in range(6)] + [_queue(CUT, "bridge_l", j) for j in range(6)]

    def poses(t):
        out = []
        for k, slot in enumerate(slots):
            s = 3.2 * (t - first - 0.3 * k)
            ahead = YOU.at(t)
            if ahead and ahead[0] is CUT and t < b42:
                s = min(s, ahead[1] - SPACE * (k + 1))
            held = s >= slot
            out.append(CUT.pose(min(s, slot) + _accel(t - b42 - 0.015 * k, 14.0, 8.0), brake=held and t < b42))
        return out

    return Group(cast, poses, first, b42 + 0.7, lambda t: 1 - smooth(b42 + 0.1, b42 + 0.65, t))


# when the queues inch forward, seconds into B04.4
CREEPS = (1.3, 2.7, 4.1)


# ── S04: twice the cars; the old way; ... S05: the queues dissolve ───────────────────────
def _fill(t: float, road: str, j: int) -> float | None:
    """B04.3: three cars on the bridge close up, then three more pile on behind them."""
    slot = _queue(CUT, road, j)
    if j < 3:
        start = CUT.s(road, (0.86, 0.55, 0.24)[j])
        return start + (slot - start) * smooth(b43 + 0.25, b43 + 1.35, t)
    arrive = T.w("B04.3", "twice") + 0.25 + 0.9 * (j - 3)
    return slot - 3.2 * max(arrive - t, 0.0)


def queues() -> list[Group]:
    fade_in = lambda t: smooth(b43, b43 + 0.35, t)  # noqa: E731
    close = T.w("B05.1", "close")
    set_off = b45 + 3.4

    def leave(t, j, route, s):  # S05: the queue dissolves
        return route.pose(s + _accel(t - (close + 0.5 + 0.15 * j), 6.0, 4.0), brake=t < close + 0.5 + 0.15 * j)

    b44 = b("B04.4")

    def blink(t, j):  # brake lights flicker while the jam idles; in the long pause they go in waves
        if b44 <= t < b44 + 5.0:
            return not any(0 <= t - (b44 + at + 0.13 * j) < 0.55 for at in CREEPS)
        return int(t * 2.2 + j * 1.7) % 5 != 0

    def creep(t, j):  # both queues inch forward, one car after another
        return sum(0.11 * smooth(b44 + at + 0.13 * j, b44 + at + 0.13 * j + 0.5, t) for at in CREEPS)

    def front(t):  # the three ahead of you on the left bridge
        out = []
        for j in range(3):
            s = _fill(t, "bridge_l", j) + creep(t, j)
            go = set_off + 0.18 * j
            s += _accel(t - go, 4.0, 2.8)
            out.append(CUT.pose(s, blink(t, j) and t < go) if s < CUT.s("short", 0.75) else None)
        return out

    def rear(t):
        return [CUT.pose(_fill(t, "bridge_l", j) + creep(t, j), blink(t, j)) for j in range(3, 6)]

    def right(t):
        out = []
        edge = CUT.start("short") + 0.3  # the late ones come off the shortcut
        for j in range(6):
            s = _fill(t, "bridge_r", j) + creep(t, j)
            p = leave(t, j, CUT, s) if t > close + 0.4 else CUT.pose(s, blink(t, j + 3))
            if p and p["s"] < edge + 0.5:
                p = dict(p, scale=p["scale"] * float(np.clip((p["s"] - edge) / 0.5, 0.04, 1))) if p["s"] > edge else None
            out.append(p)
        return out

    def again(t):  # the queue that forms again behind you, then dissolves
        out = []
        for j in range(6):
            s = _queue(LEFT, "bridge_l", j) - 3.0 * max(b45 + 5.4 + 0.3 * j - t, 0.0)
            out.append(leave(t, j, LEFT, s) if t > close + 0.4 else LEFT.pose(s, blink(t, j)))
        return out

    return [
        Group([car(i, JAM_LEN) for i in range(3)], front, b43, b45 + 7.0, fade_in),
        Group([car(i + 3, JAM_LEN) for i in range(3)], rear, b43, b45 + 0.5,
              lambda t: fade_in(t) * (1 - smooth(b45, b45 + 0.45, t))),
        Group([car(i + 3, JAM_LEN) for i in range(6)], right, b43, b51 + 6.0, fade_in),
        Group([car(i + 1, JAM_LEN) for i in range(6)], again, b45 + 4.7, b51 + 6.0),
    ]


def tail() -> Group:
    """More drivers join the back of both queues: three up the street to home, two back onto the
    shortcut. They leave with the rest when it closes."""
    close = T.w("B05.1", "close")
    places = [(LEFT, "bridge_l", j) for j in (6, 7, 8)] + [(CUT, "bridge_r", j) for j in (6, 7)]
    order = (0, 3, 1, 4, 2)  # one on this side, one on that

    def poses(t):
        out = []
        for i, (route, road, j) in enumerate(places):
            arrive = b46 + 4.6 + 0.36 * order.index(i)
            slot = _queue(route, road, j)
            s = slot - 2.2 * max(arrive - t, 0.0)
            go = close + 0.5 + 0.15 * j if route is LEFT else b51 + 99.0
            p = route.pose(s + _accel(t - go, 6.0, 4.0), brake=t < go)
            if p and route is CUT and p["s"] < CUT.start("short") + 0.8:
                k = (p["s"] - CUT.start("short") - 0.3) / 0.5
                p = dict(p, scale=p["scale"] * float(np.clip(k, 0.04, 1))) if k > 0 else None
            if route is CUT and p:  # off the shortcut before it is closed
                k = 1 - smooth(b51 - 0.35, b51 + 0.15, t)
                p = dict(p, scale=p["scale"] * k) if k > 0.05 else None
            out.append(p)
        return out

    return Group([car(i + 6, JAM_LEN) for i in range(len(places))], poses, b46 + 3.7, b51 + 6.0)


def to_work() -> Group:
    """Two shortcut drivers pulling into work while you are still on the long road."""

    def poses(t):
        return [CUT.pose(CUT.total - EXIT.length + 0.45 + 1.15 * i + 1.2 * (t - b46 - 0.7)) for i in (0, 1)]

    return Group([car(1, JAM_LEN), car(4, JAM_LEN)], poses, b46 + 0.6, b46 + 3.8)


def town_groups() -> dict:
    drive, split24 = T.w("B02.1", "everyone"), T.w("B02.4", "split")
    again = T.w("B05.1", "split") - 0.4
    ghost_op = lambda t: 0.82 * smooth(b42 + 0.25, b42 + 0.6, t) * (1 - smooth(b42 + 2.7, b42 + 3.15, t))  # noqa: E731
    ghost = solo(GHOST, car(0, 0.66, "sports", X["you"]))
    ghost.opacity = ghost_op
    # The split flow's own clock is warped so that the seventh car of the left way (yours in B02.4)
    # is on the bridge at "20", nearing the painted 45 at "45" and at work at "65".
    split = flow(split24, b32 + 2.0, ((split24, 1.48), (b24 + 6.3, 1.48), (b24 + 6.5, 2.53), (b24 + 8.1, 2.53),
                                      (b24 + 8.3, 1.0), (b31, 1.0), (b31 + 0.8, 1.7)), -4.75 * H,
                 stop=(b31 + 0.15, b31 + 0.15))
    mine, plain = 6, split._poses

    def trip(t):
        return b24 + 4.4 <= t < b31

    def others(t):
        out = plain(t)
        if trip(t):
            out[mine] = None
        return out

    split._poses = others
    return {
        # the left way keeps coming until B02.3: its cars are the long road's steady stream
        "first": flow(drive, split24 + 5.0, ((drive, 2.6), (b("B02.2") - 1.2, 2.6), (b("B02.2"), 1.0)), 0.4,
                      stop=(b23, b23 - 4.1)),
        "long_more": extra_long(),
        "demo": demo(),
        "split": split,
        "you24": Group([car(0, CAR, "sports", X["you"])], lambda t: [plain(t)[mine]], b24 + 4.4, b31),
        "flick": solo(FLICK, car(5, CAR)),
        "scout": solo(SCOUT, car(3, CAR)),
        "you": solo(YOU, car(0, CAR, "sports", X["you"]), braking=lambda t: b45 + 0.8 < t < b45 + 3.4),
        "race": race(),
        "drain": drain(),
        "stream": stream(),
        **{f"queue{i}": g for i, g in enumerate(queues())},
        "work": to_work(),
        "tail": tail(),
        "home_again": flow(again, T.end + 9.0, ((again, 2.5), (b52, 2.5), (b52 + 1.0, 1.0)), -2.5 * H),
        "ghost": ghost,
    }


def on_bridge(groups: dict, t: float, road: str) -> int:
    """How many cars are on a bridge right now: what its sign shows."""
    n = 0
    for name, g in groups.items():
        if name == "ghost" or g.opacity(t) < 0.5:
            continue
        for p in g.poses(t):
            if p and p["route"].segment(p["s"])[0] == road and p["route"].segment(p["s"])[1] > 0.0:
                n += 1
    return n
