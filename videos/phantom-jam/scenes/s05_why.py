"""S05 · Why (B05.1-B05.4). Every panel's numbers come from the same ring sim as the cars (one tap
on car 0 at sim 30 s).

B05.1  behind your car; then a 2D tape measure: your gap with 25 cars closes to the gap with 30,
       [about two metres], and [half a car] is laid into the missing stretch.
B05.2  behind your car on the 25-car run: pedal traces show you braking [a moment late]; the room
       bar stays long; each car brakes less than the one before: [fades out].
B05.3  the 30-car run, same tap: your room bar against the 25-car one, then each car braking
       [harder] than with 25, the camera running back to the one that [has to stop].
B05.4  'bit by bit' drawn and crossed out; two rings, the same tap: 25 swallows it, 30 turns it
       into a jam; the jam in the stadium.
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
import world as W  # noqa: E402
from common import (CAR_L, R, X, Cam, Ring, Stage, Words, Warp, arc_line, brake_lines, car, ccw,  # noqa: E402
                    ease_in, ease_out, pose, ramp, ring_pt)

RUN25 = RS.Spec(n=25)
RUN30 = RS.Spec(n=30)
ME25, ME30 = 24, 29  # you are the car right behind the one that taps (car 0)
ABOVE = pose((0.0, -25.0, 43.0), (0.0, -0.6, 0.0), 62, (540, 880))


class S05Why(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        self.load_state("S04Jam")
        wd = Words(self, [("B05.1", None), ("B05.2", None), ("B05.3", None), ("B05.4", 1.2)])
        t_each = wd("B05.1", "Each")
        t_about = wd("B05.1", "about")
        t_half = wd("B05.1", "half")
        t_thats = wd("B05.1", "That's")
        tb2 = wd("B05.2")
        t_slows = wd("B05.2", "slows")
        t_late = wd("B05.2", "late")
        t_room = wd("B05.2", "room")
        t_ease = wd("B05.2", "ease")
        t_fades = wd("B05.2", "fades")
        tb3 = wd("B05.3")
        t_same3 = wd("B05.3", "same")
        t_late3 = wd("B05.3", "late")
        t_closes = wd("B05.3", "closes")
        t_so = wd("B05.3", "so")
        t_harder = wd("B05.3", "harder")
        t_driver = wd("B05.3", "driver")
        t_still = wd("B05.3", "still")
        t_few = wd("B05.3", "few")
        t_stop = wd("B05.3", "stop")
        tb4 = wd("B05.4")
        t_bit = wd("B05.4", "bit")
        t_below = wd("B05.4", "Below")
        t_tap = wd("B05.4", "tap")
        t_dies = wd("B05.4", "dies")
        t_past = wd("B05.4", "Past")
        t_same = wd("B05.4", "same")
        t_jam = wd("B05.4", "jam", end=True)
        end_t = wd.end

        run25, run30 = Ring(RUN25), Ring(RUN30)
        w2 = Warp((0.0, 24.0), (tb2, 27.4), (t_slows, 30.0), (t_late, 31.45), (t_ease, 32.7), (t_fades + 0.6, 37.8),
                  (tb3, 38.6))
        w3 = Warp((tb3, 28.4), (t_same3, 30.0), (t_late3, 30.95), (t_closes + 0.6, 31.6), (t_harder, 32.1),
                  (t_driver, 32.8), (t_still, 33.9), (t_few, 35.8), (t_stop, 37.8), (tb4 + 0.5, 38.6))
        split_out = t_jam + 0.25
        w_end = Warp((split_out - 0.2, 48.0), (end_t, 53.0))
        a_view = np.radians(-84)
        run25.a0 = a_view - float(run25.run.at(30.0)[0][ME25]) / (X["M"] * R)
        run30.a0 = a_view - float(run30.run.at(30.0)[0][ME30]) / (X["M"] * R)
        run_end = Ring(RUN30, a0=0.0)
        three = tb3 - 0.05  # from here the 30-car run

        def now(t):
            """(run, sim time, your index) of the cars on screen."""
            if t >= split_out - 0.2:
                return run_end, w_end(t), None
            if t >= three:
                return run30, w3(t), ME30
            return run25, w2(t), ME25

        def angle(i, t):
            run, ts, _ = now(t)
            return float(run.at(ts)[0][i])

        def gap_m(run, ts, me):
            s = run.run.at(ts)[0]
            return float((s[0] - s[me]) % RS.L_RING - RS.L_CAR)

        t_chain3 = t_so - 0.15

        def covered(t):  # a full 2D sheet hides the stadium
            return t_each - 0.35 <= t < tb2 + 0.1 or tb4 + 0.15 <= t < split_out + 0.3

        def frame(t):
            run, ts, me = now(t)
            a, _, b = run.at(ts)
            n = run.n
            if t >= t_chain3 and t < tb4 + 0.5:  # each tap stays lit a moment, so it can be followed
                b = np.max([run.at(ts - d)[2] for d in (0.0, 0.3, 0.6, 0.9)], axis=0)
            lit = b > 0.2
            cars, br = [], []
            for i in range(n):
                col = X["you"] if i == me else None
                if me is not None and i == 0:
                    col = "#FFA928"  # the car that taps, as on the panels
                cars.append(car(a[i], 1.0 if lit[i] else 0.0, col, pitch=-0.04 * float(b[i])))
                br.append(float(min(1.0, b[i] * 1.2)) if lit[i] and not covered(t) else 0.0)
            ex = []
            if me is not None and not covered(t) and tb2 - 0.1 <= t < t_chain3 + 1.0:  # the room in front
                half = CAR_L / 2 / R
                tail = a[me] + ccw(a[me], a[0]) - half - 0.03
                g = gap_m(run, ts, me)
                ex.append(W.gap_strip(a[me] + half + 0.03, tail, color="#FF3B30" if g < 6.0 else "#FFC93C",
                                      opacity=0.8, width=0.5))
            if t >= split_out + 0.3:
                ex = brake_lines(a, b, thr=0.2)
                slow = run.at(ts)[1] < 2.0  # a red arc outside the lane spans the cars at a crawl
                if slow.any():
                    mid = float(np.angle(np.exp(1j * a[slow]).mean()))
                    off = np.angle(np.exp(1j * (a[slow] - mid)))
                    g = ramp(t, split_out + 0.3, split_out + 0.8)
                    ex += arc_line(mid + (off.min() - 0.12) * g, mid + (off.max() + 0.12) * g, R + 1.75, "#FF3B30",
                                   width=0.2, alpha=0.95)
            return {"cars": cars, "brakes": br, "extra": ex, "paint": [T.road()], "count": None, "lamps": False,
                    "door": 0.0}

        Stage(self, clock, frame)

        # ── camera ──
        def behind(t):
            me = now(t)[2]
            a = angle(me if me is not None else 0, t)
            return pose(ring_pt(a - 2.9 / R, R + 0.9, 1.75), ring_pt(a + 1.5 / R, R - 0.1, 0.15), 56, (520, 1250))

        def down_line(t):
            """Back along the line, looking on the car that is braking now, as far as the one that stops."""
            ts = w3(t + 0.2)
            k = float(np.interp(ts, [32.0, 32.7, 33.9, 34.8, 35.8, 36.8, 37.8], [1, 2, 3, 4, 5, 6, 6]))
            i = int(min(k, 5))
            a0 = angle((0 - i) % 30, t)
            a1 = angle((0 - i - 1) % 30, t)
            a = a0 + float(np.angle(np.exp(1j * (a1 - a0)))) * (k - i)
            return pose(ring_pt(a - 3.2 / R, R + 1.5, 2.2), ring_pt(a + 1.0 / R, R - 0.1, 0.1), 52, (500, 1230))

        cam = Cam(self, clock, behind)
        cam.move(t_driver - 0.6, t_driver + 0.5, down_line)
        cam.cut(split_out - 0.2, ABOVE)

        # ── the 2D graphics ──
        def q(t, t0, d):
            return round(ramp(t, t0, t0 + d, lambda x: x), 2)

        def sheet_y(t_in, t_out):
            def y(t):
                if t < t_out:
                    return 1.0 - ramp(t, t_in, t_in + 0.32, ease_out)
                return ramp(t, t_out, t_out + 0.3, ease_in)
            return y

        def shown(a, b):
            return lambda t: 0.0 if a <= t < b else 1.0

        # B05.1
        def measure_state(t):
            u = t - (t_about + 0.55)  # the lost stretch beats twice while the metres are said
            swell = int(round(16 * abs(np.sin(np.pi * u / 0.55)))) if 0 <= u < 1.1 else 0
            return (q(t, t_each + 0.1, t_about - t_each + 0.35), q(t, t_about + 0.35, 0.35),
                    q(t, t_thats - 0.05, 0.7), swell)

        I.Card(self, clock, I.measure_card, measure_state, sheet_y(t_each - 0.35, tb2 - 0.2))

        # B05.2: the pedals
        STEP = 0.08  # sim seconds per point
        grid = np.arange(29.5, 33.3, STEP)
        ahead = [round(float(run25.run.at(x)[2][0]), 2) for x in grid]
        mine = [round(float(run25.run.at(x)[2][ME25]), 2) for x in grid]
        i0 = next(i for i, v in enumerate(ahead) if v > 0.2)
        i1 = next(i for i, v in enumerate(mine) if v > 0.12)
        p0, p1 = tb2 + 1.9, wd("B05.2", "With") - 0.05

        def late_state(t):
            n = int(np.clip((w2(t) - grid[0]) / STEP + 1, 0, len(grid)))
            return (q(t, p0, 0.3), tuple(ahead[:n]), tuple(mine[:n]), len(grid), i0, i1,
                    q(t, t_late - 0.1, 0.35) if n > i1 else 0.0)

        I.Card(self, clock, I.late_overlay, late_state, shown(p0, p1))

        # 'with room in front, that's fine'
        r0, r1 = p1, t_ease - 0.15

        def room25_state(t):
            return (q(t, r0, 0.25), round(gap_m(run25, w2(t), ME25), 1), -1, "plenty left" if t >= t_room + 0.5 else "")

        I.Card(self, clock, I.room_bars, room25_state, shown(r0, r1))

        def peaks(run, ts, n):
            out = []
            for k in range(n):
                i = (0 - k) % run.n
                if ts < 29.9:
                    out.append(0.0)
                    continue
                hi = max(float(run.run.at(x)[2][i]) for x in np.arange(29.9, min(ts, 30.5 + 1.25 * k + 1.5) + 1e-6, 0.05))
                out.append(round(min(1.0, hi), 2))
            return tuple(out)

        def fade_state(t):
            return (q(t, r1, 0.25), peaks(run25, w2(t), 5), (), q(t, t_fades - 0.1, 0.55), 0.0)

        I.Card(self, clock, I.chain_overlay, fade_state, shown(r1, tb3 - 0.05))

        # B05.3: the same tap with less room
        s0, s1 = tb3 + 0.25, t_chain3

        def rooms_state(t):
            ts = w3(t)
            return (q(t, s0, 0.3), round(gap_m(run25, ts, ME25), 1), round(gap_m(run30, ts, ME30), 1),
                    "less room left" if t >= t_closes + 0.2 else "")

        I.Card(self, clock, I.room_bars, rooms_state, shown(s0, s1))
        with25 = peaks(run25, 60.0, 7)

        def chain_state(t):
            return (q(t, s1, 0.25), peaks(run30, w3(t), 7), with25, 0.0, q(t, t_stop - 0.45, 0.25))

        I.Card(self, clock, I.chain_overlay, chain_state, shown(s1, tb4 + 0.15))

        # B05.4
        def bit_state(t):
            return (q(t, tb4 + 0.35, t_bit - tb4 - 0.2), q(t, t_bit + 0.45, 0.45))

        I.Card(self, clock, I.bit_card, bit_state, sheet_y(tb4 + 0.15, t_below - 0.1))
        # the two rings keep their own clocks: each taps as its sentence says it
        top = Warp((t_below, 27.5), (t_tap, 30.0), (t_dies + 0.6, 40.0), (end_t, 46.0))
        bot = Warp((t_past, 28.0), (t_same + 0.25, 30.0), (t_jam, 46.0), (end_t, 50.0))

        def ring_of(run, ts, hold):
            a = run.at(ts)[0]
            b = np.max([run.at(ts - d)[2] for d in np.linspace(0, hold, 6)], axis=0)
            b = np.where(ts >= 29.9, b, 0.0)
            return tuple(np.round(a, 2).tolist()), tuple(np.round(b, 1).tolist())

        def twin_state(t):
            tq = round(max(t, t_below - 0.1) * 15) / 15
            a1, b1 = ring_of(run25, top(tq), 1.2)
            a2, b2 = ring_of(run30, bot(tq) if t >= t_past else 28.0, 2.0)
            if t >= t_dies + 0.5:
                b1 = tuple(0.0 for _ in b1)
            return (a1, b1, t >= t_tap, q(t, t_dies + 0.15, 0.3), a2, b2, t >= t_same + 0.25, q(t, t_jam - 0.45, 0.3))

        def twin_y(t):
            if t < split_out:
                return 1.0 - ramp(t, t_below - 0.1, t_below + 0.22, ease_out)
            return ramp(t, split_out, split_out + 0.3, ease_in)

        I.Card(self, clock, I.twin_card, twin_state, twin_y)

        wd.play("B05.1", "B05.2", "B05.3", "B05.4")
        end = clock()
        self.save_state(cam=cam.state(end), a0=run_end.a0, ts=w_end(end))
