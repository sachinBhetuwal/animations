"""S06 · Not the drivers (B06.1).

'careless?'  a 2D card: phone, coffee, dozing; 'No.' strikes them out.
'told to drive safely...'  head-on beside the flowing cars, a panel ticks both instructions and
             draws their steady speed: 'and they did'.
'someone taps'  low behind one car: its lamps flick once, tagged 'tap'.
'with 25 / with 30'  the same tap on each run from above: 25 swallows it; with 30 the lens drops
             onto the knot of stopped cars. All cars are the ring sim (tap on car 0 at 30 s).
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
from common import (R, X, Cam, Ring, Stage, Words, Warp, brake_lines, car, ease_in, ease_out, near, pose,  # noqa: E402
                    pose_from, project, ramp, ring_pt)

RUN25 = RS.Spec(n=25)
RUN30 = RS.Spec(n=30)
FOLLOW = 27  # the car the 'steady speed' panel rides with


class S06Drivers(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        st = self.load_state("S05Why")
        wd = Words(self, [("B06.1", None)])
        t_no = wd("B06.1", "No")
        t_they = wd("B06.1", "They")
        t_safe = wd("B06.1", "safely")
        t_speed = wd("B06.1", "speed")
        t_did = wd("B06.1", "did")
        t_some = wd("B06.1", "Someone")
        t_taps = wd("B06.1", "taps")
        t25 = wd("B06.1", "With")
        t_noticed = wd("B06.1", "noticed")
        t30 = wd("B06.1", "With", nth=2)
        t_whole = wd("B06.1", "whole")
        end_t = wd.end

        cut_told, cut_tap, cut25, cut30 = t_they - 0.2, t_some - 0.05, t25 - 0.1, t30 - 0.1
        prev, calm = Ring(RUN30, a0=st["a0"]), Ring(RUN30)
        r25, r30 = Ring(RUN25), Ring(RUN30)
        calm.a0 = np.radians(-80) - float(calm.run.at(30.0)[0][0]) / (X["M"] * R)
        r25.a0 = np.radians(-80) - float(r25.run.at(30.0)[0][0]) / (X["M"] * R)
        r30.a0 = 0.0
        w_calm = Warp((cut_told, 24.6), (cut_tap, 28.5), (t_taps + 0.05, 30.0), (cut25, 31.1))
        w25 = Warp((cut25, 29.3), (t25 + 0.45, 30.0), (cut30, 39.0))
        w30 = Warp((cut30, 38.0), (t_whole, 46.0), (end_t, 54.0))

        def now(t):
            """(run, sim time) on screen."""
            if t < 0.45:
                return prev, st["ts"] + t
            if t < cut25:
                return calm, w_calm(max(t, cut_told))
            if t < cut30:
                return r25, w25(t)
            return r30, w30(t)

        def angle(i, t):
            run, ts = now(t)
            return float(run.at(ts)[0][i % run.n])  # the camera track asks old shots too

        def frame(t):
            run, ts = now(t)
            a, _, b = run.at(ts)
            if t >= cut_tap:  # each braking stays lit a moment, so it can be seen
                hold = 2.0 if t >= cut30 else 0.7
                b = np.max([run.at(ts - d)[2] for d in np.linspace(0, hold, 6)], axis=0)
            lit = b > 0.2
            if t < cut_tap:
                lit = lit & (t < 0.1)  # nobody brakes while they hold a steady speed
            cars, br = [], []
            for i in range(run.n):
                col = "#FFA928" if i == 0 and cut_tap <= t < cut30 else None
                cars.append(car(a[i], 1.0 if lit[i] else 0.0, col, pitch=-0.04 * float(b[i]) if lit[i] else 0.0))
                br.append(float(min(1.0, b[i] * 1.2)) if lit[i] else 0.0)
            ex = brake_lines(a, b, thr=0.2) if t >= cut25 else []
            return {"cars": cars, "brakes": br, "extra": ex, "paint": [T.road()], "count": None, "lamps": False,
                    "door": 0.0}

        Stage(self, clock, frame)

        # ── camera ──
        def head_on(t):  # beside and ahead of one car, looking back at the steady line
            a = angle(FOLLOW, t)
            k = ramp(t, cut_told, cut_tap, ease=lambda x: x)
            return pose(ring_pt(a + (3.3 - 0.7 * k) / R, R + 1.7, 1.15), ring_pt(a - 0.7 / R, R - 0.1, 0.25), 52,
                        (500, 1290))

        def behind(t):
            a = angle(0, t)
            k = ramp(t, cut_tap, cut25, ease=lambda x: x)
            return pose(ring_pt(a - (2.5 - 0.5 * k) / R, R + 0.75, 1.15), ring_pt(a + 0.8 / R, R - 0.08, 0.25), 54,
                        (520, 1150))

        def over25(t):
            a = np.radians(-87)
            return pose(ring_pt(a - np.radians(14), R + 9.0, 11.0), ring_pt(a, R - 0.5, 0.0), 52, (520, 1050))

        grid = np.linspace(cut30, end_t, 40)
        knot = []
        for g in grid:
            a, v, _ = r30.at(w30(g))
            slow = v < 2.0
            k = float(np.angle(np.exp(1j * a[slow]).mean()))
            knot.append(near(k, knot[-1]) if knot else k)
        slope, base = np.polyfit(grid, knot, 1)

        def high30(t):
            k = base + slope * t
            return pose(ring_pt(k - np.radians(22), R + 14.0, 19.0), ring_pt(k, R - 2.0, 0.0), 56, (520, 1020))

        def onto_knot(t):
            k = base + slope * t
            return pose(ring_pt(k - 4.2 / R, R + 2.6, 2.5), ring_pt(k + 0.3 / R, R - 0.1, 0.2), 52, (500, 1060))

        cam = Cam(self, clock, pose_from(st["cam"]))
        cam.cut(cut_told, head_on)
        cam.cut(cut_tap, behind)
        cam.cut(cut25, over25)
        cam.cut(cut30, high30)
        cam.move(t30 + 0.5, t_whole + 0.55, onto_knot, lead=1.4)

        # ── the 2D graphics ──
        def q(t, t0, d):
            return round(ramp(t, t0, t0 + d, lambda x: min(1.0, max(0.0, x))), 2)

        def careless_state(t):
            u = t - (t_no + 0.22)
            shake = int(round(24 * np.exp(-u / 0.13) * np.sin(2 * np.pi * u / 0.11))) if 0 <= u < 0.6 else 0
            return (q(t, 0.45, 0.3), q(t, 0.8, 0.3), q(t, 1.15, 0.3), q(t, t_no + 0.05, 0.25), q(t, t_no, 0.24), shake)

        def careless_y(t):
            if t < cut_told:
                return 1.0 - ramp(t, 0.05, 0.37, ease_out)
            return ramp(t, cut_told, cut_told + 0.3, ease_in)

        I.Card(self, clock, I.careless_card, careless_state, careless_y)

        p0, p1 = cut_told + 0.2, cut_tap
        STEP = 1 / 10
        total = int((p1 - p0) / STEP) + 1
        speeds = [round(float(calm.run.at(w_calm(p0 + i * STEP))[1][FOLLOW]) * 3.6, 1) for i in range(total)]

        def told_state(t):
            n = int(np.clip((t - p0) / STEP + 1, 0, total))
            return (q(t, p0, 0.3), q(t, t_safe - 0.05, 0.35), q(t, t_speed - 0.05, 0.35), tuple(speeds[:n]), total,
                    q(t, t_did - 0.15, 0.3))

        I.Card(self, clock, I.told_overlay, told_state, lambda t: 0.0 if p0 <= t < p1 else 1.0)

        g0 = t_taps - 0.05

        def tag_state(t):
            if not g0 <= t < cut25:
                return (0.0, 0, 0)
            a = angle(0, t)
            x, y = project(ring_pt(a, R, 0.5), cam.at(t))
            return (q(t, g0, 0.3), int(round(np.clip(x, 190, 890) / 4) * 4), int(round(y / 4) * 4))

        I.Card(self, clock, I.tap_tag, tag_state, lambda t: 0.0 if g0 <= t < cut25 else 1.0)

        def chip_state(t):
            if t >= cut30:
                return (30, q(t, cut30 + 0.05, 0.3), q(t, t_whole + 0.1, 0.3))
            return (25 if t >= cut25 else 0, q(t, cut25 + 0.05, 0.3), q(t, t_noticed - 0.15, 0.3))

        I.Card(self, clock, I.run_chip, chip_state, lambda t: 0.0 if t >= cut25 else 1.0)

        wd.play("B06.1")
        end = clock()
        self.save_state(cam=cam.state(end), ts25=w25(cut30), ts30=w30(end), a025=r25.a0, a030=r30.a0, a0=r30.a0,
                        ts=w30(end))
