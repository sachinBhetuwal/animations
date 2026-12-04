"""S04 · It jams (B04.1-B04.2).

B04.1  'It jams': the quiz settles on C and is stamped. Behind your blue car on the 30-car sim:
       it stops, rolls on, stops again, a live trace of your speed above. 'nothing on the road':
       the clean lane ahead of the knot, the struck-out signs of S02 again.
B04.2  a 2D ring drawn from the same sim: cars go one way, the red knot slides the other; then the
       same ring in the stadium, from above, round and round.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import numpy as np  # noqa: E402

import inserts as I  # noqa: E402
import ring_sim as RS  # noqa: E402
import toy as T  # noqa: E402
from common import (R, X, Cam, Ring, Stage, Words, Warp, arc_line, brake_lines, car, ease_in, ease_out,  # noqa: E402
                    near, pose, ramp, ring_pt)

RUN30 = RS.Spec(n=30)
ME = 24  # in the sim this car stops at 136 s, rolls on, and stops again at 143 s
FLOW_VIEW = pose((0.0, -25.0, 43.0), (0.0, -0.6, 0.0), 62, (540, 880))


class S04Jam(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        self.load_state("S03More")
        wd = Words(self, [("B04.1", None), ("B04.2", None)])
        t_cars = wd("B04.1", "Cars")
        t_stop1 = wd("B04.1", "stop")
        t_roll = wd("B04.1", "roll")
        t_stop2 = wd("B04.1", "stop", nth=2)
        t_noth = wd("B04.1", "nothing")
        tb2 = wd("B04.2")
        t_fwd = wd("B04.2", "forward")
        t_knot = wd("B04.2", "knot")
        t_round = wd("B04.2", "round")
        end_t = wd.end

        ring_in, ring_out = tb2 - 0.2, t_round - 0.2
        # scene time -> sim time. The two stretches are cut apart under the 2D ring.
        street = Warp((0.0, 132.2), (t_cars, 134.6), (t_stop1, 136.6), (t_roll, 137.8), (t_stop2, 142.9),
                      (t_noth, 143.8), (ring_in + 0.35, 146.0))
        loop = Warp((ring_in, 43.0), (ring_out + 0.3, 59.0), (end_t, 66.0))
        run = Ring(RUN30)
        run.a0 = 0.0
        # in the street shots, your car makes its first stop on the near side of the ring
        a0_street = np.radians(-92) - float(run.run.at(136.6)[0][ME]) / (X["M"] * R)

        def under_loop(t):
            return t >= ring_in + 0.35

        def state(t):
            if under_loop(t):
                return run.at(loop(t))
            a, v, b = run.at(street(t))
            return a + a0_street, v, b

        def me_angle(t):
            return float(state(t)[0][ME])

        # the knot's path, smoothed to its steady backward crawl
        def knot_angle(ts):
            a, v, _ = run.at(ts)
            w = (v < 1.5).astype(float)
            return None if w.sum() == 0 else float(np.angle(np.sum(w * np.exp(1j * a))))

        # the knot's path, smoothed to its steady backward crawl
        tss = np.linspace(43.0, 60.0, 120)
        ks_ = []
        for ts in tss:
            k = knot_angle(ts)
            ks_.append(ks_[-1] if k is None else near(k, ks_[-1]) if ks_ else k)
        slope, base = np.polyfit(tss, ks_, 1)

        def frame(t):
            a, _, b = state(t)
            lit = b > 0.2
            cars = [car(a[i], 1.0 if lit[i] else 0.0, X["you"] if i == ME else None,
                        pitch=-0.03 * float(b[i])) for i in range(30)]
            br = [float(min(1.0, b[i] * 1.2)) if lit[i] else 0.0 for i in range(30)]
            if ring_in <= t < ring_out + 0.3 or t_cars - 0.2 > t:
                br = [0.0] * 30  # painted glows would show through a moving sheet
            f = {"cars": cars, "brakes": br, "paint": [T.road()], "count": None, "lamps": False, "door": 0.0}
            f["extra"] = brake_lines(a, b, thr=0.3) if t >= ring_out + 0.3 else []
            if t >= ring_out + 0.3:  # an arrow outside the lane rides the knot the way it crawls
                k = float(base + slope * loop(t))
                g = ramp(t, ring_out + 0.3, ring_out + 0.9)
                f["extra"] += arc_line(k + 0.4, k + 0.4 - 0.95 * g, R + 1.75, "#FF3B30", width=0.17, alpha=0.95,
                                       head=g > 0.5)
            return f

        Stage(self, clock, frame)

        # ── camera ──
        # the moments your car halts, for the jolt
        grid = np.arange(0.0, t_noth, 1 / 30)
        speed = np.array([float(run.run.at(street(t))[1][ME]) for t in grid])
        halts = [float(grid[i]) for i in range(1, len(grid)) if speed[i] < 0.4 <= speed[i - 1]]

        def chase(t):
            a = me_angle(t)
            jolt = sum(0.09 * np.exp(-(t - h) / 0.13) * np.sin(2 * np.pi * (t - h) / 0.19) for h in halts if t >= h)
            return pose(ring_pt(a - 2.5 / R, R + 0.75, 1.35 + jolt), ring_pt(a + 1.3 / R, R - 0.1, 0.2 + 0.4 * jolt),
                        56, (520, 1190))

        # the clean road ahead of the knot: from above its front car, looking on
        a_n, v_n, _ = run.at(street(t_noth))
        front = ME
        while v_n[(front + 1) % 30] < 2.0 and front - ME < 8:
            front += 1
        a_front = float(a_n[front % 30]) + a0_street

        def ahead(t):
            k = ramp(t, t_noth - 0.2, tb2, ease=lambda x: x)
            a = a_front + (0.2 + 0.9 * k) / R
            return pose(ring_pt(a - 0.4 / R, R + 0.35, 1.7), ring_pt(a + 5.0 / R, R - 0.2, 0.1), 60, (540, 1080))

        def above(t):
            k = ramp(t, ring_out, end_t, ease=lambda x: x)
            return pose(FLOW_VIEW[0] * (1.0 - 0.05 * k), FLOW_VIEW[1], FLOW_VIEW[2], FLOW_VIEW[3])

        cam = Cam(self, clock, chase)
        cam.cut(t_noth - 0.2, ahead)
        cam.cut(ring_in + 0.35, above)

        # ── the 2D graphics ──
        def q(t, t0, d):
            return round(ramp(t, t0, t0 + d, lambda x: x), 2)

        quiz_end = t_cars - 0.15

        def verdict_state(t):
            lane = round(round((7.0 + t) * 15) / 15, 3)
            return (1.0, 1.0, 1.0, 1.0, lane, 2, q(t, 0.0, 0.75))

        def verdict_y(t):
            return ramp(t, quiz_end - 0.1, quiz_end + 0.25, ease_in)

        I.Card(self, clock, I.verdict_overlay, verdict_state, verdict_y)

        tr0, tr1 = quiz_end + 0.2, t_noth - 0.2
        STEP = 1 / 15
        total = int((tr1 - tr0) / STEP) + 1

        def kmh(t):
            return round(float(run.run.at(street(t))[1][ME]) * 3.6, 1)

        full = [kmh(tr0 + i * STEP) for i in range(total)]
        marks, last = [], -99
        for i in range(1, total):
            if full[i] < 1.5 <= full[i - 1] and i - last > 8:
                marks.append(i)
                last = i

        def trace_state(t):
            n = int(np.clip((t - tr0) / STEP + 1, 0, total))
            return (q(t, tr0, 0.3), tuple(full[:n]), total, tuple(i for i in marks if i < n))

        I.Card(self, clock, I.trace_overlay, trace_state, lambda t: 0.0 if tr0 <= t < tr1 else 1.0)

        def signs_state(t):
            out = []
            for k in range(3):
                out += [q(t, t_noth - 0.15 + 0.22 * k, 0.28), q(t, t_noth + 0.12 + 0.22 * k, 0.2)]
            return tuple(out)

        I.Card(self, clock, I.signs_overlay, signs_state,
               lambda t: 0.0 if t_noth - 0.15 <= t < ring_in + 0.35 else 1.0)

        def ring_state(t):
            tq = round(round(max(t, ring_in) * 15) / 15, 4)
            ts = loop(min(tq, ring_out + 0.3))
            a, v, b = run.at(ts)
            show = max(ts, loop(t_knot - 0.2))
            return (tuple(np.round(a, 3).tolist()), tuple(bool(x) for x in (b > 0.5)), ME,
                    round(float(base + slope * loop(t_knot - 0.2)), 3), round(float(base + slope * show), 3),
                    q(t, t_fwd - 0.5, 0.45), q(t, t_knot - 0.2, 0.45))

        def ring_y(t):
            if t < ring_out:
                return 1.0 - ramp(t, ring_in, ring_in + 0.32, ease_out)
            return ramp(t, ring_out, ring_out + 0.3, ease_in)

        I.Card(self, clock, I.ring_card, ring_state, ring_y)

        wd.play("B04.1", "B04.2")
        end = clock()
        self.save_state(cam=cam.state(end), a0=run.a0, ts=loop(end), me=ME)
