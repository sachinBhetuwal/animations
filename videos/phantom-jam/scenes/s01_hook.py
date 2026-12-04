"""S01 · Hook (B01.1-B01.2).

B01.1  the approved hook (hook.py): five cars out of GATE 3, CARS 25 -> 30. On 'and the' a cut to
       the road behind the nearest car: the brake lamps come down the line toward the lens and the
       car pitches to a stop in front of it (a jolt of the camera).
B01.2  a 2D card (inserts.expect_card) slides up on 'wrong': +5 cars, a speed gauge; 'a little
       slower' the needle eases into the expected band; 'stop' it slams to zero and STOPPED is
       stamped on, the guess crossed out. 'So here's what they did': the card drops away, rewind:
       every car backs out through the gate, 30 -> 0, the lane paint wipes away. Ends on the
       empty floor from RING_HIGH (S02 starts there).
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import hook as H  # noqa: E402
import inserts as I  # noqa: E402
import toy as T  # noqa: E402
from common import (AM, L_PATH, R, RING_HIGH, U_MOUTH, Cam, Stage, Words, car, ease_in, ease_out, gate_car,  # noqa: E402
                    paint_upto, pose, ramp, ring_pt, smooth)

def hook_pose(t):
    k = smooth((t - 0.2) / 3.9)
    return pose(H.EYE0 + (H.EYE1 - H.EYE0) * k, H.TGT0 + (H.TGT1 - H.TGT0) * k, H.FOV0 + (H.FOV1 - H.FOV0) * k, H.AT)


class S01Hook(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        wd = Words(self, [("B01.1", None), ("B01.2", None)])
        tb = wd("B01.2")
        t_cut = wd("B01.1", "and") + 0.02
        t_halt = H.ring[0]["t_stop"]
        t_card = wd("B01.2", "wrong") - 0.15
        t_five, t_slow = wd("B01.2", "Five"), wd("B01.2", "little")
        t_not, t_stop = wd("B01.2", "not"), wd("B01.2", "stop")
        t_rw = wd("B01.2", "So") + 0.05
        t_end = wd.end

        # the knot as it stands at the end of the hook: the rewind starts from it
        a_stop = np.array([c["s"](tb) / R for c in H.ring]
                          + [(H.S_M + H.gate_u(j, tb) - H.L_PATH) / R for j in range(5)])

        def rewound(a_start, t):
            """Everyone backs up along the ring to the merge point and into the gate."""
            D = ease_in((t - t_rw) / (t_end - t_rw - 0.2)) * (2 * np.pi * R + L_PATH + 1.0)
            d_i = np.mod(a_start - AM, 2 * np.pi) * R
            cars, n_on = [], 0
            for a_i, di in zip(a_start, d_i):
                if D < di:
                    cars.append(car(a_i - D / R))
                    n_on += 1
                else:
                    u = L_PATH - (D - di)
                    if u > U_MOUTH - 1.4:
                        cars.append(gate_car(u))
                    if u > U_MOUTH + 2.0:
                        n_on += 1
            return cars, n_on

        under = t_card + 0.4  # from here the card covers the 3D, which changes behind it

        def frame(t):
            f = {"door": 1.0, "lamps": True}
            if t < under:
                cars, br, merged, line = H.world_at(t)
                f.update(cars=cars, brakes=br, paint=[T.road()])
                f["count"] = f"CARS {25 + merged}" if t < t_cut else None
                f["lamps"] = merged < 5
                if line is not None and t < t_cut:
                    f["extra"] = [T.strip(line[1] - 0.03, line[0] + 0.03)]
                if t >= t_card:  # the painted glows would show through the sliding card
                    f["brakes"] = [0.0] * len(cars)
                return f
            cars, n_on = rewound(a_stop, t)
            wipe = ramp(t, t_rw + 0.45, t_end - 0.1)
            f.update(cars=cars, brakes=[0.0] * len(cars), count=f"CARS {n_on}", lamps=n_on > 0 and t > t_rw,
                     paint=paint_upto(AM, 1.0 - wipe) if wipe < 0.97 else [])
            return f

        def behind(t):
            """On the road behind the nearest car, low; it jolts as that car halts."""
            a0 = H.ring[0]["s"](t) / R
            push = smooth((t - t_cut) / (t_card - t_cut))
            u = max(0.0, t - t_halt)
            jolt = 0.0 if t < t_halt else 0.11 * float(np.exp(-u / 0.13) * np.sin(2 * np.pi * u / 0.19))
            eye = ring_pt(a0 - (2.4 - 0.35 * push) / R, R + 0.85, 0.94 - 0.1 * push) + [0, 0, jolt]
            tgt = ring_pt(a0 + 1.15 / R, R - 0.32, 0.2) + [0, 0, jolt * 0.4]
            return pose(eye, tgt, 56.0, (520, 980))

        Stage(self, clock, frame)
        cam = Cam(self, clock, hook_pose)
        cam.cut(t_cut, behind)
        cam.cut(under, RING_HIGH)

        def state(t):
            new = round(5 * ramp(t, t_five, t_five + 0.9, lambda x: x), 2)
            needle = 0.86 - 0.18 * ramp(t, t_slow - 0.1, t_slow + 0.6)
            if t_slow + 0.6 < t < t_stop - 0.1:
                u = t - t_slow - 0.6
                needle += 0.012 * np.exp(-u / 0.35) * np.sin(2 * np.pi * u / 0.3)
            if t >= t_not:  # it trembles
                needle += 0.008 * np.sin(2 * np.pi * t * 7) * ramp(t, t_not, t_stop - 0.1)
            if t >= t_stop - 0.1:  # slams to zero and bounces off the pin
                u = t - (t_stop - 0.1)
                fall = ease_in(u / 0.16)
                needle = 0.68 * (1 - fall) + (0.0 if u < 0.16 else
                                              0.09 * np.exp(-(u - 0.16) / 0.16) * abs(np.sin(2 * np.pi * (u - 0.16) / 0.34)))
            hit = t - (t_stop + 0.06)
            expected = round(ramp(t, t_slow, t_slow + 0.45), 2)
            stopped = round(ramp(t, t_stop + 0.06, t_stop + 0.26, lambda x: x), 2)
            struck = round(ramp(t, t_stop + 0.45, t_stop + 0.75), 2)
            shake = int(round(22 * np.exp(-(hit - 0.2) / 0.14) * np.sin(2 * np.pi * hit / 0.11))) if 0.2 <= hit < 0.8 else 0
            return (new, round(float(needle), 3), expected, stopped, struck, shake)

        def card_y(t):
            if t < t_rw - 0.05:
                return 1.0 - ramp(t, t_card, t_card + 0.38, ease_out)
            return ramp(t, t_rw - 0.05, t_rw + 0.3, ease_in)

        I.Card(self, clock, I.expect_card, state, card_y)

        wd.play("B01.1", "B01.2")
        self.save_state(cam=cam.state(clock()), cars=0)
