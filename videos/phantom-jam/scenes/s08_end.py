"""S08 · Five less (B08.1-B08.2).

B08.1  over the 30-car jam: five cars are picked out and lifted away, the count drops to 25 and the
       rest even out: [flows again]. A 2D card: a slow fill is crossed out; the loaded plank of S07
       tips: [it tips].
B08.2  'who caused the jam?': the lens settles on the hook's first framing; one car flicks its
       brake lamps, tagged 'braked?'; the five nose out of GATE 3, tagged 'joined?'. The last frame
       is the video's first, so it loops.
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
import ring_sim as RS  # noqa: E402
import toy as T  # noqa: E402
import world as W  # noqa: E402
from common import (R, X, Cam, Ring, Stage, Words, blip, brake_lines, car, ccw, ease_in, ease_out,  # noqa: E402
                    match, near, pose, project, ramp, ring_pt, smooth)

HOOK_LOW = pose(H.EYE0, H.TGT0, H.FOV0, H.AT)  # frame 0 of the video
RUN30 = RS.Spec(n=30)


class S08End(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        self.load_state("S07Road")
        wd = Words(self, [("B08.1", None), ("B08.2", 0.0)])
        t_end = wd.end
        t_away = wd("B08.1", "five")
        t_flows = wd("B08.1", "flows")
        t_road = wd("B08.1", "A")
        t_slowly = wd("B08.1", "slowly")
        t_tips = wd("B08.1", "It")
        tb2 = wd("B08.2")
        t_who = wd("B08.2", "who")
        t_braked = wd("B08.2", "braked")
        t_five = wd("B08.2", "five")
        card_in, card_out = t_road - 0.15, tb2 + 0.05
        under = card_in + 0.35  # from here the card covers the stadium

        run = Ring(RUN30)
        ts0 = 75.0
        s = run.run.jam_front(ts0, vmax=2.0)
        run.a0 = np.radians(-84) - s / (X["M"] * R)

        def jam_state(t):
            return run.at(ts0 + 1.2 * t)

        a_ref = jam_state(t_away)[0]
        order = np.argsort(np.mod(a_ref, 2 * np.pi))
        leave = [int(order[q]) for q in (2, 8, 14, 20, 26)]
        stay = [i for i in range(30) if i not in leave]
        # the 25 even out: the same cars in the same order, spread round the ring and flowing
        t_m0, t_m1 = t_away + 0.55, t_flows + 0.7
        w_flow = H.V * 0.9 / R
        even0 = np.radians(-84) + 2 * np.pi * np.arange(25) / 25
        a_m0 = jam_state(t_m0)[0][stay]
        idx = match(np.asarray(a_m0), even0)

        def home(t):  # the hook's ring cars, their positions run back from frame 0
            return np.array([c["s"](t - t_end) / R for c in H.ring])

        tap = {"car": 0}  # the car that taps: chosen below, in the foreground of the closing view

        def gate_cars(t):
            """The five back at the mouth: waiting deep, rolling up, exactly the hook's frame 0 at the end."""
            out = []
            t_roll = tb2 + 0.4
            for j in range(5):
                u_end = H.U0[j]
                wait = u_end - 3.0
                u = wait
                if t > t_roll:  # ease from rest into the hook's speed, landing on U0 at the end
                    span = t_end - t_roll
                    k = (t - t_roll) / span
                    u = wait + (u_end - wait) * k ** (H.V * span / (u_end - wait))
                if u > H.U_MOUTH - 2.2:
                    p, yaw = H.path_at(max(u, 0.0))
                    out.append(H.m_car(p, yaw))
            return out

        def lifted(t):
            """(height of each leaving car, how many are gone)."""
            z = [7.0 * ease_in((t - (t_away + 0.1 + 0.13 * q)) / 0.9) for q in range(5)]
            return z, sum(h > 0.4 for h in z)

        def frame(t):
            if under <= t < card_out:  # fully covered: see-through 3D parts would draw over the card
                return {"cars": [], "brakes": [], "paint": [T.road()], "door": 1.0, "lamps": False, "count": None}
            if t >= under:  # the 25 of the opening, and the five waiting in the gate
                a = home(t)
                b = np.zeros(25)
                b[tap["car"]] = blip(t, t_braked - 0.1, 0.08, 0.55, 0.3)
                cars = [car(a[i], b[i]) for i in range(25)] + gate_cars(t)
                br = list(b) + [0.0] * (len(cars) - 25)
                return {"cars": cars, "brakes": br, "extra": brake_lines(a, b, thr=0.07), "paint": [T.road()],
                        "door": 1.0, "lamps": True, "count": "CARS 25" if t >= tb2 else None}
            a_j, _, b_j = jam_state(t)
            k = ramp(t, t_m0, t_m1)
            cars, br, over = [], [], []
            angles, brakes = np.empty(25), np.empty(25)
            for n_, i in enumerate(stay):
                even = even0[idx[n_]] + w_flow * (t - t_m0)
                a = a_j[i] + (near(even, a_j[i]) - a_j[i]) * k
                b = float(b_j[i]) * (1 - ramp(t, t_m0, t_flows))
                angles[n_], brakes[n_] = a, b
                cars.append(car(a, b))
                br.append(b)
            z, _ = lifted(t)
            for q, i in enumerate(leave):
                col = "#FFA928" if t >= t_away - 0.15 else None
                if z[q] <= 0.0:
                    cars.append(car(a_j[i], float(b_j[i]), col))
                    br.append(0.0)
                elif z[q] < 6.8:  # taken away: straight up and out
                    over.append(W.fleet([car(a_ref[i] if t > t_away + 0.1 else a_j[i], 0.0, col, dz=z[q])]))
            return {"cars": cars, "brakes": br, "extra": brake_lines(angles, brakes, thr=0.12), "over": over,
                    "paint": [T.road()], "door": 0.0, "lamps": False, "count": None}

        Stage(self, clock, frame)

        def above(t):
            k = ramp(t, 0.0, under, ease=lambda x: x)
            a = np.radians(-88)
            return pose(ring_pt(a - np.radians(16), R + 13.0 - 1.5 * k, 18.0 - 2.0 * k), ring_pt(a, R - 2.5, 0.0), 56,
                        (520, 1060))

        def settle(t):  # close behind the frame-0 view, so the last move is a slow one
            eye = H.EYE0 + np.array([-0.9, 1.3, 1.1])
            return pose(eye, H.TGT0, 66.0, H.AT)

        cam = Cam(self, clock, above)
        cam.cut(under, settle)
        cam.move(tb2 + 0.3, t_end - 0.25, HOOK_LOW)

        view = cam.at(t_braked + 0.2)

        def from_spot(i):  # how far car i is drawn from the lower middle of the frame, while it brakes
            p = ring_pt(home(t_braked + 0.2)[i], R, 0.3)
            if (p - view[0]) @ (view[1] - view[0]) <= 0:
                return 1e9
            x, y = project(p, view)
            return (x - 540) ** 2 + (y - 1230) ** 2

        tap["car"] = min(range(25), key=from_spot)

        # the match-dissolve: the highway's last frame fades off the jam
        last = self.vdir / "build" / "s07_last.png"
        if last.exists():
            from PIL import Image
            arr = np.asarray(Image.open(last).convert("RGBA")).copy()
            arr.setflags(write=False)
            im = m.ImageMobject(arr).scale_to_fit_height(W.layout.FRAME_H + 0.02)
            im.add_updater(lambda x: x.set_opacity(1 - smooth(clock() / 0.45)))
            self.add_fixed_in_frame_mobjects(im)

        # ── the 2D graphics ──
        def q(t, t0_, d):
            return round(ramp(t, t0_, t0_ + d, lambda x: min(1.0, max(0.0, x))), 2)

        def chip_state(t):
            return (30 - lifted(t)[1], q(t, 0.35, 0.3), q(t, t_flows, 0.3))

        I.Card(self, clock, I.flow_chip, chip_state, lambda t: 0.0 if 0.35 <= t < under else 1.0)

        def tips_state(t):
            return (q(t, under, t_slowly - under + 0.1), q(t, t_slowly + 0.2, 0.45), q(t, t_tips - 0.35, 0.3),
                    q(t, t_tips + 0.12, 0.35))

        def tips_y(t):
            if t < card_out:
                return 1.0 - ramp(t, card_in, card_in + 0.32, ease_out)
            return ramp(t, card_out, card_out + 0.3, ease_in)

        I.Card(self, clock, I.tips_card, tips_state, tips_y)

        gone = t_end - 0.3  # the tags and the question leave before the loop point

        def who_state(t):
            if not t_who - 0.15 <= t < gone:
                return (0.0, 0.0, 0, 0, 0.0, 0, 0)

            def at(p):
                x, y = project(p, cam.at(t))
                return int(round(np.clip(x, 210, 870) / 4) * 4), int(round(y / 4) * 4)

            xa, ya = at(ring_pt(home(t)[tap["car"]], R, 0.55))
            p, _ = H.path_at(max(H.U0[1] - 1.0, 0.0))
            xb, yb = at(p + np.array([0.0, 0.0, 0.6]))
            fade = 1 - ramp(t, gone - 0.2, gone)
            return (round(q(t, t_who - 0.15, 0.3) * fade, 2), round(q(t, t_braked - 0.15, 0.3) * (1 - ramp(t, t_five - 0.3, t_five - 0.05)), 2),
                    xa, ya,
                    round(q(t, t_five - 0.1, 0.3) * fade, 2), xb, yb)

        I.Card(self, clock, I.who_overlay, who_state, lambda t: 0.0 if t_who - 0.15 <= t < gone else 1.0)

        wd.play("B08.1", "B08.2")
        self.save_state(done=1.0)
