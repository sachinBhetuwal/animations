"""The city block: B01 (from the approved motion preview, board/motion.py) and the return in B05.

`k` (0 = the city stands, 1 = it has sunk into the ground) comes from the director."""

from __future__ import annotations

import numpy as np

import cars as C
import city
import horizon as H
import marks as K
import shapes as G
import signs
import town
from common import CLOCK as T
from common import HIDDEN, Fleet, Puff, Ribbon, X, moved, smooth, soft_texture, window
from look import LOOK

BY = city.BARRIER_Y
b13, b52, b53 = T.b("B01.3"), T.b("B05.2"), T.b("B05.3")
BUT = T.w("B01.3", "but")  # the city starts to sink
RETURN = T.w("B05.2", "42nd") - 0.1  # and comes back
t_slam, t_better = T.w("B01.1", "closed"), T.w("B01.1", "got")
t2, t_ask = T.b("B01.2"), T.w("B01.2", "how")
LIFT = T.w("B05.3", "less") + 0.15  # the barriers go up as the line lands, for the loop
CURE = T.w("B05.3", "cure")
# cabs and cars that pour along the near cross avenue while the last line plays: lane, first
# arrival at the middle, speed; the last is through before the barriers lift
STREAM = [(lane, CURE - 0.35 + 0.34 * i + 0.17 * k, 4.6) for k, lane in enumerate((-0.32, 0.32)) for i in range(10)]
# the street sign: post on the pavement, height, width, turn, reach (the approved stills')
STREET = ((-1.44, 0.75, 0), 2.05, 1.05, 24, 0.62)


def barrier_height(t: float, i: int, slam: float) -> float:
    """Out of sight overhead, then the slam on the word and one bounce (the approved preview's)."""
    t = t - 0.06 * i
    fall, high = 0.38, 5.2
    if t < slam - fall:
        return high
    if t < slam:
        k = (t - (slam - fall)) / fall
        return high * (1 - k * k)
    a = t - slam
    return 0.13 * abs(np.sin(a * np.pi / 0.24)) * np.exp(-a * 8) if a < 0.55 else 0.0


def _cast():
    """Every car of the preview, in its frame-0 place (the loop's first and last frame)."""
    start = city.traffic(near="jam", far="jam", side="slow", gap_at_barrier=1.45)
    rng = np.random.default_rng(11)
    for i, lx in enumerate(city.LANES):
        for j, y in enumerate((BY - 0.55, BY + 0.5)):
            kind, color = ("cab", X["cab"]) if (i + j) % 3 else ("sedan", X["cars"][i + 3 * j])
            start.append(C.Car(lx, y + 0.12 * (i % 2), 0.0, np.pi / 2, city.CAR_L, color, kind))
    start = [c for c in start if abs(c.y - city.AVENUES[1]) > 0.5 or abs(np.sin(c.yaw)) > 0.9]
    start = [c for c in start if not on_side(c)] + [
        c for c in city.traffic(near="empty", far="empty", side="queue", cross=False) if on_side(c)]
    return start


def on_side(c):
    return abs(abs(c.x) - city.SIDE_X) < city.SIDE_HALF and abs(np.sin(c.yaw)) > 0.9


def in_middle(c):
    return abs(c.x) < city.MAIN and abs(np.sin(c.yaw)) > 0.9


START = _cast()
FINISH = T.end + 0.85  # the last instant of the video is frame 0 again

_g = np.arange(b13, b13 + 8.0, 1 / 240)
_squeeze_speed = 6.1 + (0.15 - 6.1) * np.array([smooth(b13 + 0.2, b13 + 1.9, t) for t in _g])
_squeeze_spread = 1 + 1.5 * (1 - np.array([smooth(b13 + 0.4, b13 + 2.4, t) for t in _g]))
_squeeze = np.r_[0.0, np.cumsum((_squeeze_speed / _squeeze_spread)[1:] / 240)]

_h = np.arange(b52 - 1.0, FINISH + 1 / 240, 1 / 240)
_back_spread = 1 + 1.5 * (1 - np.array([smooth(FINISH - 1.9, FINISH - 0.15, t) for t in _h]))
_back_speed = 5.0 * (1 - np.array([smooth(FINISH - 1.3, FINISH, t) for t in _h]))
_back = np.r_[0.0, np.cumsum((_back_speed / _back_spread)[1:] / 240)]
_back -= _back[-1]  # counted back from the last frame


def _pose(x, y, z, yaw, brake=False):
    return dict(x=x, y=y, z=z, yaw=yaw, brake=brake)


def opening(t: float) -> list:
    """S01: the preview's motion, then the parallel streets squeeze up as you would expect."""
    out = []
    for c in START:
        if in_middle(c):
            if c.y < BY - 1.2:
                brake = 0.35
                u = min(t, t_slam)
                creep = 0.7 * (u - max(0.0, u - (t_slam - brake)) ** 2 / (2 * brake))
                out.append(_pose(c.x, c.y + creep, c.z, c.yaw, t > t_slam - brake))
            else:
                begin, ramp, top = t_slam + 0.1, 0.9, 9.0
                d = max(t - begin, 0.0)
                y = c.y + 1.7 * t + 0.5 * (top - 1.7) / ramp * min(d, ramp) ** 2 + (top - 1.7) * max(d - ramp, 0.0)
                out.append(_pose(c.x, y, c.z, c.yaw) if y < 25.0 else None)
        elif on_side(c):
            lag = 0.04 * (c.x > 0)

            def gone(u):
                after = max(u - t_better, 0.0)
                return 0.1 * u + 6.0 * (after - 0.22 * (1 - np.exp(-after / 0.22)))

            if t < b13:
                u = t + lag
                spread = 1 + 1.5 * smooth(t_better, t_better + 0.55, u)
                y = -9.0 + ((c.y + 9.0) * spread + gone(u)) % (33.5 * spread)
                brake = t < t_better
            else:
                u0 = ((c.y + 9.0) * 2.5 + gone(b13 + lag)) / 2.5
                spread = float(np.interp(t, _g, _squeeze_spread))
                u0 += 21.0 * smooth(b13, b13 + 1.5, t)  # the break in the line goes by before the camera arrives
                y = -9.0 + (u0 + float(np.interp(t, _g, _squeeze))) % 33.5 * spread
                brake = t > b13 + 1.5
            out.append(_pose(c.x, y, c.z, c.yaw, brake) if y < 25.0 else None)
        else:
            d = np.cos(c.yaw)
            out.append(_pose(-7.6 + (c.x + 7.6 + d * 0.8 * t) % 15.2, c.y, c.z, c.yaw))
    return out


def closing(t: float) -> list:
    """S05: the street closed and clear, the others flowing; after the line the barriers lift and
    the cabs rush back, so the last frame is the first."""
    out = []
    rush = float(np.clip((t - (LIFT + 0.25)) / (FINISH - LIFT - 0.25), 0, 1))
    for c in START:
        if in_middle(c):
            y = c.y - 15.0 * (1 - rush) ** 2.2
            out.append(_pose(c.x, y, c.z, c.yaw) if rush > 0 and y > -9.0 else None)
        elif on_side(c):
            spread = float(np.interp(t, _h, _back_spread))
            y = -9.0 + (c.y + 9.0 + float(np.interp(t, _h, _back))) % 33.5 * spread
            out.append(_pose(c.x, y, c.z, c.yaw, t > FINISH - 0.5) if y < 25.0 else None)
        else:
            d = np.cos(c.yaw)
            out.append(_pose(-7.6 + (c.x + 7.6 + d * 0.8 * (t - FINISH)) % 15.2, c.y, c.z, c.yaw))
    return out


class City:
    def __init__(self, scene):
        self.scene = scene
        self.fleet = Fleet([dict(kind=c.kind, color=c.color, length=c.length, girth=c.girth) for c in START])
        self.stream = Fleet([dict(kind="cab" if i % 3 else ("sedan", "suv", "hatch")[i % 9 // 3], girth=1.0,
                                  color=X["cab"] if i % 3 else X["cars"][i % len(X["cars"])],
                                  length=city.CAR_L * 0.86) for i in range(len(STREAM))])
        ground, towers, far = city.ground(), city.towers(), None
        self.far = [H.skyline(), H.sky(90.0, centre=(0, 6))]
        lamps = [town.prop("roads", "light_curved", side * (city.MAIN + 0.12), y, 0.0 if side < 0 else np.pi, 1.9)
                 for side in (-1, 1) for y in (-3.4, 1.6, 8.0)]
        base, height, width, turn, reach = STREET
        self.sign = city.street_sign(base, height, width, 90, yaw=np.radians(turn), reach=reach)
        self.sign_alpha = 1.0

        # barriers: each its own piece, so each falls a beat after its neighbour
        each = 2 * city.MAIN / 3
        self.rows, self.shades, self.puffs, self.lamps = [], [], [], []
        texture = soft_texture((226, 208, 180))
        for i in range(3):
            x = -city.MAIN + each * (i + 0.5)
            row = city.barrier_row(BY, half=each / 2, n=1, center=(x, BY))
            self.lamps.append((row[2], np.array(row[2].paint.fill)))
            self.rows.append((row, moved(row)))
            shade = K.band([[x - each * 0.45, BY, 0.012], [x + each * 0.45, BY, 0.012]], 0.2, "#07090C", 0.34)
            self.shades.append(shade)
            rng = np.random.default_rng(31 + i)
            for _ in range(9):
                px = x + rng.uniform(-0.45, 0.45)
                land, size = 0.06 * i + rng.uniform(0, 0.05), rng.uniform(0.16, 0.3)
                self.puffs.append((Puff(texture), px, land, size, rng.uniform(-0.5, 0.5)))

        self.strips = {}
        for sx in (-city.SIDE_X, city.SIDE_X):
            for dx in (-city.SIDE_HALF + 0.05, city.SIDE_HALF - 0.05):
                y = np.linspace(-8.0, 22.0, 90)
                x = np.full_like(y, sx + dx)
                self.strips[(sx, dx)] = Ribbon(np.c_[x, y, np.full_like(y, 0.03)], 0.045)

        self.paint = signs.paint((0.0, 2.55, 0.013), 2.15, "?")
        self.paint_full, self.paint_uv = np.array(self.paint.points), np.array(self.paint.uvs)

        self.floor, self.floor_alpha = ground, 1.0
        self.ground = [ground, *lamps, *[r for r, _ in self.rows]]
        self.towers = [towers, *self.far]
        self.marks = [*self.shades, *[s.mob for s in self.strips.values()], self.paint]
        self.all = [*self.ground, *self.towers, self.sign, *self.marks, self.fleet.mob, self.stream.mob,
                    *[p[0].mob for p in self.puffs]]
        self.sink_lamps = [moved(x) for x in lamps]
        self.sink_marks = [moved(x) for x in self.marks]
        self.sink_floor = moved(ground)
        self.sink_towers = [moved(x) for x in self.towers]
        self.sink_sign = moved(self.sign)
        self.shown = False

    def show(self, on: bool):
        if on != self.shown:
            self.shown = on
            (self.scene.add if on else self.scene.remove)(*self.all)

    def update(self, t: float, k: float):
        """k: how far the city has sunk into the ground."""
        self.show(k < 0.999)
        if not self.shown:
            return
        first = t < b52
        # towers go first, then the cars drop under the street, then the street itself clears,
        # with the town still wholly below it
        tall = -7.5 * smooth(0.0, 0.3, k)
        low = -1.8 * smooth(0.02, 0.11, k)
        alpha = 1 - smooth(0.08, 0.36, k)
        if abs(alpha - self.floor_alpha) > 1e-3:
            self.floor_alpha = alpha
            self.floor.set_opacity(alpha)
        for move in (*self.sink_marks, *self.sink_lamps):
            move((0, 0, low))
        self.sink_floor((0, 0, -6.0 if alpha <= 0.02 else 0.0))  # gone: it must not shade the town
        for move in self.sink_towers:
            move((0, 0, tall))
        self.sink_sign((0, 0, tall * 0.7))

        # the street sign fades as the camera leaves it in the opening, and is back for the return
        alpha = 1 - smooth(t2 - 0.2, t2 + 0.1, t) if first else 1.0
        if abs(alpha - self.sign_alpha) > 1e-3:
            self.sign_alpha = alpha
            self.sign.set_opacity(alpha)

        poses = opening(t) if first else closing(t)
        for p in poses:
            if p:
                p["z"] = p["z"] + low
        if k > 0.11:  # the street is clearing: no cars left hanging under or beyond it
            poses = [None] * len(poses)
        self.fleet.update(poses)
        passing = []
        for lane, arrive, speed in STREAM:
            d = -np.sign(lane)  # eastbound on the south side
            x = d * speed * (t - arrive)
            passing.append(_pose(x, city.AVENUES[0] + lane, low, 0.0 if d > 0 else np.pi)
                           if not first and k <= 0.11 and abs(x) < 7.5 else None)
        self.stream.update(passing)

        # barriers
        for i, (row, move) in enumerate(self.rows):
            if first:
                h = barrier_height(t, i, t_slam)
            else:
                h = 5.2 * smooth(LIFT + 0.06 * i, LIFT + 0.55 + 0.06 * i, t) ** 2
            move((0, 0, h + low))
            shade = self.shades[i]
            shade.set_opacity(0.42 * float(np.clip(1 - h / 2.2, 0, 1)) * float(np.clip(h / 0.25 if first else 1.0, 0, 1)))
        flash = (t2 < t < t2 + 1.0 and int((t - t2) * 7) % 2 == 0) or (
            T.w("B05.3", "one") < t < LIFT and int((t - T.w("B05.3", "one")) * 6) % 2 == 0)
        for mob, base_fill in self.lamps:
            fill = base_fill.copy()
            if flash:
                fill[:, :3] = (1.0, 0.97, 0.82)
            mob.paint = mob.paint.but(fill=fill)

        for puff, px, land, size, drift in self.puffs:
            a = t - (t_slam + land)
            if first and 0 <= a < 0.4:
                puff.update((px + drift * a, BY - 0.2, 0.08 + 0.5 * a + low), size * (0.6 + 1.6 * a),
                            0.75 * (1 - a / 0.4) ** 1.3)
            else:
                puff.update()

        # the side streets: green as they free up, red as they fill again
        for (sx, dx), strip in self.strips.items():
            if first and t < b13:
                top = smooth(t_better + 0.25, t_better + 0.85, t)
                op = 0.7 * window(t, t_better + 0.2, t2 + 0.3, 0.45)
                strip.update(0.0, top, LOOK.q("clear"), op)
            elif first:
                top = smooth(T.w("B01.3", "more") - 0.15, T.w("B01.3", "more") + 0.55, t)
                op = 0.9 * (1 - smooth(BUT - 0.55, BUT - 0.05, t))
                strip.update(0.0, top, LOOK.q("jam"), op if top > 0 else 0.0)
            else:
                op = 0.7 * window(t, RETURN + 0.9, FINISH - 1.7, 0.6)
                strip.update(0.0, 1.0, LOOK.q("clear"), op)

        # the question, painted on from the top down
        brush = smooth(t_ask - 0.05, t_ask + 0.65, t) if first else 0.0
        alpha = 1 - smooth(b13 + 0.35, b13 + 0.9, t)
        pts, uv = self.paint_full.copy(), self.paint_uv.copy()
        if brush <= 0.001 or alpha <= 0.01 or not first:
            pts = np.tile(HIDDEN, (len(pts), 1))
        else:
            top = pts[:, 1].max()
            under = pts[:, 1] < top - 1e-6
            pts[under, 1] = top - (top - pts[under, 1]) * brush
            uv[under, 1] = uv[under, 1] * brush
            pts[:, 2] += low - 0.05 * (1 - alpha)
        self.paint.points = pts
        self.paint.uvs = uv
        self.paint.set_opacity(alpha)
