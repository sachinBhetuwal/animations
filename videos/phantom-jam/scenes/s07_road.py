"""S07 · Your road (B07.1-B07.2).

B07.1  a 2D plank: cars are set on it until the last one tips it. The highway: a big clock reads
       7:40 over flowing lanes ('flowing'), runs to 7:50 as a jam forms ('stop and go'); amber cars
       join from the ramp and a bar of how full the road is crosses its tipping line.
B07.2  down to the ramp meter: your blue car waits at the red, goes on a green, one car at a time;
       the same bar stays just under the line.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import highway as Hw  # noqa: E402
import inserts as I  # noqa: E402
import toy as T  # noqa: E402
import world as W  # noqa: E402
import cars as C  # noqa: E402
from common import (X, Cam, Words, ease_in, ease_out, live, pose, pose_from, project, ramp,  # noqa: E402
                    report_overlaps, smooth)

DT = 1 / 60
V = 5.0  # free speed, units/s
HIGH = pose((-4.0, -6.4, 2.2), (12.0, -0.6, 0.5), 44, (470, 900))
HIGH2 = pose((-3.3, -6.1, 2.1), (12.0, -0.6, 0.5), 42, (470, 900))


def merge_y(x):
    k = smooth((x + 7.0) / 6.0)
    return float(Hw.ramp_y(x) * (1 - k) + Hw.NEAR[2] * k)


RAMP_IN = -9.0  # where a joining car takes its place in the near lane's queue


class Traffic:
    """Three near lanes with car-following round a 90-unit loop, a slow zone (the jam) and ramp
    merges; precomputed at DT."""

    def __init__(self, t_end, t_jam, t_widen, t_clear, t_land):
        rng = np.random.default_rng(4)
        lanes = []
        i = 0
        for lane in range(3):
            xs, x = [], 42.0 - rng.uniform(0, 2)
            while x > -44:
                xs.append([x, i, V])
                x -= 3.1 + rng.uniform(0, 0.9)
                i += 1
            lanes.append(xs)
        # a car joins by driving down the ramp: it enters the near lane's queue only where there is
        # room, so the cars behind give way to it and nothing is dropped on top of another
        merges = [t_widen - 1.2 + 0.4 * k for k in range(8)] if t_widen < t_end else []
        self.frames = []
        self.joined = set()  # the cars that came on from the ramp
        n = int(t_end / DT) + 2
        mi = 0
        for s in range(n):
            t = s * DT
            if mi < len(merges) and t >= merges[mi]:
                xs = lanes[2]
                if all(abs(c[0] - RAMP_IN) > 1.5 for c in xs):
                    j = next((k for k, c in enumerate(xs) if c[0] < RAMP_IN), len(xs))
                    xs.insert(j, [RAMP_IN, i, V * 0.7])
                    self.joined.add(i)
                    i += 1
                    mi += 1
            jam = ramp(t, t_jam - 0.5, t_jam + 0.5) * (1 - ramp(t, t_clear, t_clear + 0.8))
            front = 17.0
            rear = 11.0 - 4.2 * max(0.0, min(t, t_clear) - t_jam) - 5.0 * ramp(t, t_widen, t_widen + 1.0)
            rear = max(rear, -6.0)
            for xs in lanes:
                lead = None
                for c in xs:
                    x = c[0]
                    inside = smooth((x - rear + 2.0) / 2.0) * (1 - smooth((x - front) / 1.5))
                    vd = V * (1 - 0.95 * jam * inside)
                    v = c[2] + np.clip(vd - c[2], -22 * DT, 6 * DT)
                    nx = x + v * DT
                    if lead is not None and nx > lead - 1.28:
                        nx = max(x, lead - 1.28) if x <= lead - 1.28 else x + max(0.0, v - 2.5) * DT
                        v = max(0.0, (nx - x) / DT)
                    c[2] = v
                    c[0] = nx
                    lead = nx
                if xs and xs[0][0] > 44.0:
                    c = xs.pop(0)
                    c[0] = min(-44.0, xs[-1][0] - 3.2)
                    xs.append(c)
            self.frames.append([[(c[0], lane, c[1], c[2]) for c in xs] for lane, xs in enumerate(lanes)])

    def cars(self, t):
        f = self.frames[int(np.clip(t / DT, 0, len(self.frames) - 1))]
        out = []
        for lane, xs in enumerate(f):
            for x, ln, i, v in xs:
                c = Hw.car(x, Hw.NEAR[ln], brake=v < 0.55 * V, i=i, color="#FFA928" if i in self.joined else None)
                if i in self.joined and x < -1.0:  # still coming off the ramp
                    y = merge_y(x)
                    yaw = float(np.arctan2(merge_y(x + 0.1) - merge_y(x - 0.1), 0.2))
                    c = C.Car(x, y, 0.0, yaw, c.length, c.color, kind=c.kind, brake=c.brake, girth=c.girth)
                out.append(c)
        return out


class S07Road(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        st = self.load_state("S06Drivers")
        wd = Words(self, [("B07.1", None), ("B07.2", None)])
        t_tip = wd("B07.1", "tipping")
        t_point = wd("B07.1", "point")
        t_thats = wd("B07.1", "That's")
        t_flow = wd("B07.1", "flow")
        t_and = wd("B07.1", "and", nth=2)
        t_stop = wd("B07.1", "stop")
        t_750 = wd("B07.1", "by", end=True)
        t_just = wd("B07.1", "Just")
        t_edge = wd("B07.1", "over")
        tb2 = wd("B07.2")
        t_light = wd("B07.2", "traffic")
        t_few = wd("B07.2", "few")
        t_keep = wd("B07.2", "keep")
        t_under = wd("B07.2", "under")
        card_out = t_thats - 0.2
        t_land = card_out
        traffic = Traffic(wd.end + 0.5, t_stop, t_just, 1e9, t_land)
        calm = Traffic(wd.end + 0.5, 1e9, 1e9, 1e9, t_land)  # the road by the ramp meter, flowing

        T.lights(self, lambda: float(self.camera.theta_tracker.get_value() * 180 / np.pi) + 180.0)
        T.look_camera(self.camera)
        hw_static = [Hw.scenery(), Hw.road(), Hw.ramp()]
        ramp_x_stop = Hw.RAMP_STOP[0]
        meters = {s_: Hw.ramp_meter(s_) for s_ in ("red", "green")}

        # ── the ramp: two cars ahead of yours, yours, one behind ──
        g1 = (tb2 + 0.15, tb2 + 0.85)  # the two ahead go
        g_me = t_few - 0.05
        g_next = t_few + 1.1
        greens = [(tb2 + 0.05, tb2 + 0.45), (tb2 + 0.75, tb2 + 1.15), (g_me, g_me + 0.5), (g_next, g_next + 0.5)]

        def signal(t):
            return "green" if any(a <= t < b for a, b in greens) else "red"

        STOP = ramp_x_stop - 0.55

        def go(t, t_go, x0, acc=7.0, vmax=V):
            u = t - t_go
            if u <= 0:
                return x0
            ta = vmax / acc
            return x0 + (acc * u * u / 2 if u < ta else acc * ta * ta / 2 + vmax * (u - ta))

        def arrive(t, t_a, t_b, x_from, x_to):
            return x_from + (x_to - x_from) * (1 - (1 - np.clip((t - t_a) / (t_b - t_a), 0, 1)) ** 2)

        def ramp_cars(t):
            out = []
            # the two ahead
            out.append((go(t, g1[0], STOP), 2, False, None))
            x2 = arrive(t, tb2 + 0.3, g1[1], STOP - 1.5, STOP)
            out.append((go(t, g1[1], x2), 5, False, None))
            # yours
            x_me = arrive(t, tb2 - 0.1, t_light + 0.7, STOP - 5.2, STOP)
            xm = go(t, g_me + 0.08, x_me, acc=4.5)
            out.append((xm, 0, t_light + 0.2 < t < g_me, X["you"]))
            # the one behind: waits a car length back, pulls up, goes on the next green
            xb = arrive(t, tb2 + 0.4, t_light + 1.2, STOP - 7.5, STOP - 1.5)
            xb = arrive(t, g_me + 0.25, g_next - 0.1, xb, STOP) if t > g_me + 0.25 else xb
            xb = go(t, g_next + 0.08, xb, acc=4.5)
            out.append((xb, 3, t_light + 1.0 < t < g_me or g_me + 0.9 < t < g_next, None))
            cars = []
            for x, i, brake, col in out:
                if x > 20:
                    continue
                y = merge_y(x)
                dy = merge_y(x + 0.1) - merge_y(x - 0.1)
                cars.append(C.Car(x, y, 0.0, float(np.arctan2(dy, 0.2)), 1.0, col or X["highway_cars"][i],
                                  kind="sedan", brake=brake, girth=1.0))
            return cars

        def covered(t):
            return t < card_out + 0.3

        def road_now(t):
            if t < tb2:
                cars, rc = traffic.cars(t), []
            else:  # the near lane is left to the cars the light lets on
                cars = [c for c in calm.cars(t) if abs(c.y - Hw.NEAR[2]) > 0.1]
                rc = ramp_cars(t)
            for k, lane in enumerate(Hw.FAR):  # the far carriageway, flowing the other way
                for j in range(14):
                    x = ((j * 6.4 + 2.1 * k - V * t) % 90.0) - 45.0
                    cars.append(Hw.car(x, lane, i=j + 3 * k))
            cars += rc
            if not covered(t):
                report_overlaps(cars, t, "S07Road")
            # painted glows are drawn over the 2D sheets: none under a card or behind a top panel
            panel = card_out <= t < tb2 or t >= t_keep - 0.35
            cb = [(c, 1.0 if c.brake and not covered(t) and not (
                panel and project((c.x, c.y, 0.25), cam.at(t))[1] < 820) else 0.0) for c in cars]
            return [*hw_static, meters[signal(t)] if t >= tb2 - 0.5 else meters["red"], W.fleet(cars), W.pools([(c, 0.6 * b) for c, b in cb]), W.halos(cb)]

        def ramp_low(t):
            return pose((STOP - 2.7, Hw.ramp_y(STOP - 2.7) - 0.95, 1.4), (STOP + 2.2, Hw.ramp_y(STOP) + 0.45, 0.15),
                        60, (520, 1050))

        HIGH = pose((-14.0, -7.8, 6.4), (0.5, -2.4, 0.0), 48, (500, 1130))
        NEARER = pose((-12.0, -7.2, 5.6), (1.5, -2.4, 0.0), 47, (500, 1130))
        KNOT = pose((-5.0, -6.4, 3.3), (4.0, -2.4, 0.0), 46, (500, 1180))
        cam = Cam(self, clock, HIGH)
        cam.move(card_out, t_stop, NEARER, ease=lambda x: x)
        cam.move(t_just - 0.5, t_edge + 0.2, KNOT)
        cam.cut(tb2, ramp_low)
        cam.exposure = lambda t: 0.95
        self.add(live(lambda: m.Group(*road_now(clock()))))

        # ── the 2D graphics ──
        def q(t, t0_, d):
            return round(ramp(t, t0_, t0_ + d, lambda x: min(1.0, max(0.0, x))), 2)

        def tip_state(t):
            drops = [q(t, 0.3 + 0.24 * i, 0.22) for i in range(4)] + [q(t, t_tip - 0.05, 0.26)]
            return (*drops, q(t, t_point, 0.4))

        def tip_y(t):
            if t < card_out:
                return 1.0 - ramp(t, 0.02, 0.32, ease_out)
            return ramp(t, card_out, card_out + 0.3, ease_in)

        I.Card(self, clock, I.tipping_card, tip_state, tip_y)

        c0, c1 = card_out + 0.2, t_just - 0.05

        def clock_state(t):
            jam = t >= t_and
            if t < t_and:
                minute, word = 40, q(t, t_flow - 0.1, 0.3)
            else:
                minute = 40 + int(round(10 * ramp(t, t_and, t_750 - 0.35, lambda x: min(1.0, max(0.0, x)))))
                word = q(t, t_stop - 0.05, 0.3)
            return (q(t, c0, 0.3), minute, word, jam)

        I.Card(self, clock, I.clock_overlay, clock_state, lambda t: 0.0 if c0 <= t < c1 else 1.0)

        def over_state(t):
            f = 0.62 + 0.2 * ramp(t, t_just, t_edge + 0.15, lambda x: min(1.0, max(0.0, x)))
            return (q(t, c1, 0.3), round(f, 2), q(t, t_edge, 0.3), "over the edge")

        I.Card(self, clock, I.fill_overlay, over_state, lambda t: 0.0 if c1 <= t < tb2 + 0.05 else 1.0)

        y0, y1 = t_light + 0.45, t_few - 0.2

        def you_state(t):
            if not y0 <= t < y1:
                return (0.0, 0, 0)
            me = next((c for c in ramp_cars(t) if c.color == X["you"]), None)
            if me is None:
                return (0.0, 0, 0)
            x, y = project((me.x, me.y, 0.55), cam.at(t))
            return (q(t, y0, 0.3), int(round(np.clip(x, 190, 890) / 4) * 4), int(round(y / 4) * 4))

        I.Card(self, clock, I.you_tag, you_state, lambda t: 0.0 if y0 <= t < y1 else 1.0)

        u0 = t_keep - 0.35

        def under_state(t):
            # each car let on nudges it up; the road drains it again: it stays under the line
            f = 0.64
            for g in (g_me, g_next, t_keep + 0.5, t_keep + 1.3):
                if t > g:
                    f += 0.06 * min(1.0, (t - g) / 0.25) * np.exp(-max(0.0, t - g - 0.25) / 0.6)
            return (q(t, u0, 0.3), round(float(min(f, 0.7)), 2), q(t, t_under - 0.05, 0.3), "just under")

        I.Card(self, clock, I.fill_overlay, under_state, lambda t: 0.0 if t >= u0 else 1.0)

        T.keep_shapes(self, budget=3 << 29, every=120)
        # at final size the budget forces evictions, which can drop a texture the held frame still
        # needs ("unknown texture"): textures are few, so they are marked as shown before every sweep
        feeder = self.film.feeder
        evict = feeder.sweep

        def keep_textures(pinned=(), *, pressed=False):
            for key in feeder.texture_bytes:
                feeder.last_used[key] = feeder.frames
            evict(pinned, pressed=pressed)

        feeder.sweep = keep_textures

        wd.play("B07.1", "B07.2")
        end = clock()
        self.save_state(cam=cam.state(end))
