"""S03 · Five more (B03.1-B03.2).

B03.1  a film clapper snaps shut on RUN 2. At GATE 3 [five more cars] drive into the gap left for
       them on the standing circle, the board counting 25 -> 30; the fifth is blue and the camera
       settles behind it as a tag says YOU. All 30 set off; a panel squeezes the room in front of
       every driver from the 25-car gap to the 30-car one.
B03.2  behind your car, flowing: three answer cards slide in, each with its own little road
       (slower / the same / everyone stops), then pulse in turn while the viewer guesses.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import inserts as I  # noqa: E402
import ring_sim as RS  # noqa: E402
import toy as T  # noqa: E402
import world as W  # noqa: E402
from common import (AM, L_PATH, R, U_MOUTH, X, Cam, Ring, Stage, Words, car, ccw, ease_in, ease_out,  # noqa: E402
                    gate_car, pose, pose_from, project, ramp, ring_pt, smooth)

RUN25 = RS.Spec(n=25)
RUN30 = RS.Spec(n=30)
V30 = RS.eq_speed(RS.L_RING / 30 - RS.L_CAR) / X["M"]  # units/s
GATE_3Q = pose(ring_pt(np.radians(-108), 7.4, 2.5), W.gate_spot(-1.2, 2.5) + [0, 0, 1.4], 64, (520, 900))


class S03More(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        st = self.load_state("S02Circle")
        wd = Words(self, [("B03.1", None), ("B03.2", None)])
        run25 = Ring(RUN25, a0=st["a0"])
        v25 = float(run25.at(st["ts"])[1].mean()) / X["M"]
        A0 = run25.at(st["ts"])[0]

        t_again = wd("B03.1", "again")
        t_five = wd("B03.1", "with")
        t_pic = wd("B03.1", "Picture")
        t_go = wd("B03.1", "still")
        t_less = wd("B03.1", "less")
        tb2 = wd("B03.2")
        t_what = wd("B03.2", "what")
        t_opts = (wd("B03.2", "a", dt=-0.15), wd("B03.2", "stay", dt=-0.1), wd("B03.2", "or", dt=0.05))
        t_stop = wd("B03.2", "stop", end=True)

        clap_out = t_five - 0.05
        under = 0.36  # the clapper covers the frame: the second run is set up behind it
        slots = AM + 2 * np.pi * np.arange(30) / 30  # slot 0 at the join, newcomers take 0-4

        # newcomers: one convoy out of the gate, 1.5 units apart, each easing to a halt in its own slot
        # (the first goes farthest; the fifth is blue)
        t_roll, speed, ramp_up, spacing, brake_in = 0.9, 9.5, 0.5, 1.5, 1.6
        t_blue = t_five + 0.6  # the blue car shows in the gate about now (camera cue)
        U_start = U_MOUTH - 1.4
        final = [L_PATH + ccw(AM, slots[4 - j]) * R for j in range(5)]
        # The way in runs beside the ring for some 5 units before it joins, so the standing 25 leave
        # that stretch clear: they wait a little closer together and spread out as everyone sets off.
        stand = np.linspace(slots[5], AM + 2 * np.pi - 5.9 / R, 25)

        def new_car(j, t):
            u_t = max(0.0, t - t_roll)
            run = speed * (u_t * u_t / (2 * ramp_up) if u_t < ramp_up else u_t - ramp_up / 2)
            u = U_start + run - j * spacing
            if u < U_start:
                return None, False
            if u > final[j] - brake_in:
                u = final[j] - brake_in * np.exp(-(u - final[j] + brake_in) / brake_in)
            col = X["you"] if j == 4 else None
            if u >= L_PATH:
                return car(AM + (u - L_PATH) / R, 0.0, col), True
            return gate_car(u, col), u > U_MOUTH + 1.2

        # after 'plenty of room' all 30 set off; distance travelled d(t)
        acc = 1.2

        def dist30(t):
            u = t - t_go
            if u <= 0:
                return 0.0
            if u < acc:
                return V30 * u * u / (2 * acc)
            return V30 * (u - acc / 2)

        # hand over to the 30-car sim: even flow, me = the car on slot 0
        run30 = Ring(RUN30)
        ME = 0
        t_h = t_go + acc
        ts_h = 12.0  # sim seconds at the hand-over (the tap comes at 30)

        def sim_ts(t):
            return ts_h + (t - t_h)

        run30.a0 = slots[0] + dist30(t_h) / R - float(run30.run.at(ts_h)[0][ME]) / (X["M"] * R)

        def me_angle(t):
            if t < t_h:
                return slots[0] + dist30(t) / R
            return float(run30.at(sim_ts(t))[0][ME])

        def full30(t):
            if t < t_h:
                return slots + dist30(t) / R
            return run30.at(sim_ts(t))[0]

        def frame(t):
            f = {"paint": [T.road()], "extra": [], "lamps": False, "door": 0.0}
            if t < under:  # the end of the first run, as S02 left it
                a = run25.at(st["ts"] + t)[0]
                f.update(cars=[car(ai) for ai in a], brakes=[0.0] * 25, count=None)
                return f
            f["door"] = smooth((t - under) / 0.5) if t < t_go + 0.2 else 1 - smooth((t - t_go - 0.2) / 0.8)
            f["lamps"] = t_five - 0.4 < t < t_go
            if t < t_go:
                cars = [car(a) for a in stand]
                n_on = 25
                for j in range(5):
                    c, counted = new_car(j, t)
                    n_on += counted
                    if c is not None:
                        cars.append(c)
            else:
                a = np.array(full30(t), float)
                a[5:] += (stand - slots[5:]) * (1 - smooth((t - t_go) / (acc + 0.8)))
                n_on = 30
                cars = [car(a[i], 0.0, X["you"] if i == ME else None) for i in range(30)]
            f.update(cars=cars, brakes=[0.0] * len(cars))
            f["count"] = f"CARS {n_on}  ·  RUN 2" if t < t_pic + 0.75 else None
            return f

        Stage(self, clock, frame)

        # ── camera ──
        def my_point(t):
            if t < t_go:
                c, _ = new_car(4, t)
                if c is not None:
                    return np.array([c.x, c.y, 0.0]), c.yaw - np.pi / 2
            a = me_angle(t)
            return ring_pt(a), a

        def you_chase(t):
            p, _ = my_point(t)
            a = float(np.arctan2(p[1], p[0])) if t < t_go else me_angle(t)
            return pose(ring_pt(a - 2.6 / R, R + 0.9, 1.35), ring_pt(a + 1.3 / R, R - 0.1, 0.2), 54, (520, 990))

        def beside(t):  # the cars side on, under the panel
            a = me_angle(t)
            k = ramp(t, t_less - 0.5, tb2, ease=lambda x: x)
            return pose(ring_pt(a - (4.6 - 1.0 * k) / R, R + 3.0, 3.0), ring_pt(a + 0.3 / R, R, 0.2), 46, (520, 1300))

        def guess_view(t):
            a = me_angle(t)
            k = ramp(t, tb2, tb2 + 6.5, ease=lambda x: x)
            return pose(ring_pt(a - (2.3 - 0.4 * k) / R, R + 0.5, 1.35), ring_pt(a + 0.55 / R, R - 0.05, 0.3), 56,
                        (540, 1330))

        def follow_you(t):  # from the gate view, the lens pans with the blue car
            p, _ = my_point(t)
            return pose(GATE_3Q[0], p + np.array([0.0, 0.0, 0.35]), 50, (540, 1040))

        cam = Cam(self, clock, pose_from(st["cam"]))
        cam.cut(under, GATE_3Q)
        cam.move(t_blue + 0.5, t_blue + 1.15, follow_you, lead=1.5)
        cam.move(t_pic + 0.45, t_pic + 1.5, you_chase, lead=1.4)
        cam.cut(t_less - 0.55, beside)
        cam.cut(tb2, guess_view)

        # ── the 2D graphics ──
        def q(t, t0, d):
            return round(ramp(t, t0, t0 + d, lambda x: x), 2)

        def clap_state(t):
            u = t - t_again
            jolt = int(round(26 * np.exp(-u / 0.09) * np.sin(2 * np.pi * u / 0.13))) if 0 <= u < 0.4 else 0
            return (q(t, t_again - 0.18, 0.18), jolt)

        def clap_y(t):
            if t < clap_out:
                return 1.0 - ramp(t, 0.0, 0.32, ease_out)
            return ramp(t, clap_out, clap_out + 0.28, ease_in)

        I.Card(self, clock, I.clapper_card, clap_state, clap_y)

        t_tag0, t_tag1 = t_blue + 0.95, t_less - 0.6

        def tag_state(t):
            if not t_tag0 <= t < t_tag1:
                return (0.0, 0, 0)
            p, _ = my_point(t)
            x, y = project(p + np.array([0.0, 0.0, 0.62]), cam.at(t))
            bob = 12 * np.sin(2 * np.pi * (t - t_tag0) / 0.9)
            return (q(t, t_tag0, 0.3), int(round(np.clip(x, 190, 890) / 4) * 4), int(round((y + bob) / 4) * 4))

        I.Card(self, clock, I.you_tag, tag_state, lambda t: 0.0 if t_tag0 <= t < t_tag1 else 1.0)

        def room_state(t):
            return (q(t, t_less - 0.55, 0.35), q(t, t_less + 0.1, 0.8))

        I.Card(self, clock, I.room_overlay, room_state, lambda t: 0.0 if t_less - 0.55 <= t < tb2 else 1.0)

        def quiz_state(t):
            pulse = -1
            if t >= t_stop + 0.1:
                pulse = int((t - t_stop - 0.1) / 0.22) % 3
            else:
                for i in range(3):  # the option being read is lit
                    if t >= t_opts[i]:
                        pulse = i
            lane = round(round(max(0.0, t - t_opts[0]) * 15) / 15, 3)
            return (q(t, t_what - 0.15, 0.3), *(q(t, t0, 0.35) for t0 in t_opts), lane, pulse)

        I.Card(self, clock, I.quiz_overlay, quiz_state, lambda t: 0.0 if t >= t_what - 0.15 else 1.0)

        wd.play("B03.1", "B03.2")
        end = clock()
        self.save_state(cam=cam.state(end), a0=run30.a0, ts=sim_ts(end))
