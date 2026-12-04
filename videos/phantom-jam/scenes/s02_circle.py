"""S02 · The circle (B02.1-B02.3).

B02.1  the empty stadium; a line-marking cart lays [a big circle]. A 2D card: the lap unrolls and
       three football fields drop in beside it. Back on the empty lane, skimming low, three road
       signs pop up and are struck out: no lights, no corners, nothing in the way.
B02.2  [25 identical cars] stream out of GATE 3, the board counting 1 -> 25. A designed checklist
       (the drivers' rule) is ticked off: slow and steady, safely.
B02.3  low behind one car as they flow; then the real 25-car sim: a car eases off and the three
       behind brake less and less. A meter over the road shows how hard each braked, fading out.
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
from common import (AM, L_PATH, R, RING_HIGH, U_MOUTH, Cam, Ring, Stage, Words, Warp, car, ccw, ease_in,  # noqa: E402
                    ease_out, gate_car, paint_upto, path_at, pose, ramp, ring_pt, smooth)

GATE_3Q = pose(ring_pt(np.radians(-108), 7.4, 2.5), W.gate_spot(-1.2, 2.5) + [0, 0, 1.4], 64, (520, 900))
LAP_HIGH = pose((0.0, -23.0, 31.0), (0.0, -0.6, 0.0), 62, (540, 940))  # the whole lap as it is painted
RUN25 = RS.Spec(n=25)
V25 = RS.eq_speed(RS.L_RING / 25 - RS.L_CAR)  # m/s
ME, TAP = 23, 0  # the car we follow, and the one two ahead that taps


def cart(p, yaw, lamp=True):
    """The line-marking cart: a low yellow-grey machine with a paint tank and a beacon."""
    G = W.G
    f = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    z = np.array([0, 0, 1.0])
    body = G.box(p + z * 0.17, (0.62, 0.38, 0.14), yaw=yaw)
    tank = G.cyl(p - f * 0.1 + z * 0.35, 0.15, 0.24, n=20)
    seat = G.box(p - f * 0.28 + z * 0.32, (0.08, 0.24, 0.2), yaw=yaw)
    side = np.array([-f[1], f[0], 0.0])
    wheels = [G.box(p + f * dx + side * dy + z * 0.09, (0.17, 0.07, 0.17), yaw=yaw)
              for dx in (-0.2, 0.2) for dy in (-0.22, 0.22)]
    nozzle = G.box(p + f * 0.36 + z * 0.06, (0.06, 0.95, 0.04), yaw=yaw)
    out = [G.solid([body, nozzle], "#C9CED4", roughness=0.45, metallic=0.3), G.solid([tank], "#EDEDE6", roughness=0.4),
           G.solid([seat], "#2A2F36"), G.solid(wheels, "#101114", roughness=0.8),
           G.solid([G.cyl(p + z * 0.52, 0.05, 0.08, n=12)], "#FFB21A", lit=False)]
    return out


class S02Circle(ks.Short3D):
    def construct(self):
        t0 = self.time
        clock = lambda: self.time - t0  # noqa: E731
        self.load_state("S01Hook")
        wd = Words(self, [("B02.1", None), ("B02.2", None), ("B02.3", None)])

        # ── B02.1 ──
        t_marked = wd("B02.1", "marked")
        t_circle = wd("B02.1", "circle", end=True)
        t_three = wd("B02.1", "three")
        t_with = wd("B02.1", "with")
        t_signs = (wd("B02.1", "lights"), wd("B02.1", "corners"), wd("B02.1", "nothing"))
        lap0, lap1 = t_marked - 0.15, t_circle - 0.1
        cart_out = lap0 - 0.9
        field_in, field_out = t_circle + 0.3, t_with
        skim0 = field_in + 0.5  # the 3D changes under the card

        def cart_state(t):
            """(position, yaw, painted fraction)."""
            if t < lap0:
                u = L_PATH * smooth((t - cart_out) / (lap0 - cart_out)) if t > cart_out else 0.0
                p, yaw = path_at(max(u, U_MOUTH - 2.0))
                return (p, yaw, 0.0) if t > cart_out else (None, 0, 0.0)
            if t < skim0:
                k = min(1.0, (t - lap0) / (lap1 - lap0))
                a = AM + 2 * np.pi * k
                return ring_pt(a), a + np.pi / 2, k
            return None, 0, 1.0

        # ── B02.2 ──
        t_then = wd("B02.2", "Then")
        t_25 = wd("B02.2", "25")
        t_gave = wd("B02.2", "gave")
        t_slow, t_steady = wd("B02.2", "slow"), wd("B02.2", "steady")
        t_drive2 = wd("B02.2", "drive", nth=2)
        t_safe = wd("B02.2", "safely")
        rules_in = wd("B02.2", "the") - 0.05

        # ── B02.3: the sim anchor ──
        tb3 = wd("B02.3")
        t_now = wd("B02.3", "Now")
        t_ease = wd("B02.3", "eased")
        t_after = wd("B02.3", "after")
        rules_out = tb3 - 0.15
        warp = Warp((t_ease, 30.0), (t_ease + 1.0, 31.0), (t_after, 36.4))
        run = Ring(RUN25)
        # a0: the followed car stands at angle -80 deg when B02.3 starts
        s0 = run.run.at(warp(tb3))[0][ME]
        run.a0 = np.radians(-84) - s0 / (W.X["M"] * R)

        # cars leave the gate as one convoy, SPACING apart, and each eases into its slot on the moving
        # flow. Soft-min of two evenly separated trains keeps every pair at least SPACING apart, and
        # the last car is past the join long before the first comes round to it.
        t_go = t_25 - 0.2
        SPACING, SPEED, EASE = 1.6, 18.0, 0.4
        U_start = U_MOUTH - 1.4
        t_sim_all = rules_in + 0.45  # from here (under the checklist) the sim's own positions
        a_ref = run.at(warp(t_sim_all))[0]
        order = np.argsort([-ccw(AM, a) for a in a_ref])  # the farthest slot leaves first
        rank = np.empty(25, int)
        rank[order] = np.arange(25)

        def fill_car(i, t):
            """(car or None, counted) for car i while the ring fills."""
            u_t = max(0.0, t - t_go)
            gone = SPEED * (u_t * u_t / (2 * EASE) if u_t < EASE else u_t - EASE / 2)
            lead = U_start + gone - rank[i] * SPACING
            moved = np.angle(np.exp(1j * (float(run.at(warp(t))[0][i]) - a_ref[i])))
            slot = L_PATH + (ccw(AM, a_ref[i]) + moved) * R
            u = float(-0.6 * np.logaddexp(-lead / 0.6, -slot / 0.6))
            if u < U_start:
                return None, False
            if u >= L_PATH:
                return car(AM + (u - L_PATH) / R), True
            return gate_car(u), u > U_MOUTH + 2.0

        CHAIN = (TAP, 24, 23, 22, 21)  # the car that eases off, and the four behind it

        def frame(t):
            f = {"lamps": False, "door": 0.0, "paint": [T.road()], "extra": []}
            if t < t_then - 0.1:
                p, yaw, frac = cart_state(t)
                f["paint"] = paint_upto(AM, frac) if frac > 0.03 else []
                f["door"] = 1.0 if t < skim0 else 0.0
                f["lamps"] = cart_out - 0.2 < t < lap0 + 0.4
                if p is not None:
                    f["extra"] += [mob.scale(0.72, about_point=p) for mob in cart(p, yaw)]
                f["count"] = "CARS 0" if t < cart_out else None
                return f
            f["door"] = smooth((t - t_then) / 0.6) if t < tb3 else 0.0
            f["lamps"] = t_then < t < t_sim_all
            cars, br = [], []
            n_on = 0
            if t < t_sim_all:
                for i in range(25):
                    c, counted = fill_car(i, t)
                    n_on += counted
                    if c is not None:
                        cars.append(c)
                        br.append(0.0)
            else:
                a, v, b = run.at(warp(t))
                for i in range(25):
                    on = i in CHAIN and t >= t_now and b[i] > 0.1
                    k = float(min(1.0, b[i] * 1.25)) if on else 0.0
                    paint = "#FFA928" if i == TAP and t >= t_now - 0.1 else None  # amber, as on the meter
                    if i in CHAIN and t >= t_now:  # the patch lingers, so each tap can be seen
                        k = float(min(1.0, 1.25 * max(run.run.at(warp(t) - d)[2][i] for d in (0.0, 0.3, 0.6, 0.9))))
                        k = k if k > 0.12 else 0.0
                        on = k > 0
                    cars.append(car(a[i], 1.0 if on else 0.0, color=paint, pitch=-0.045 * k))
                    br.append(k)
                    if k > 0.05:  # a red patch under it, as long and strong as the braking
                        f["extra"].append(T.strip(a[i] - 0.9 / R, a[i] - 0.1 / R, 0.35 + 0.5 * k))
                n_on = 25
            f.update(cars=cars, brakes=br)
            f["count"] = f"CARS {n_on}" if n_on and t < tb3 else None
            return f

        Stage(self, clock, frame)

        # ── camera ──
        def lane_skim(t):
            a = np.radians(-196) + (3.2 / R) * (t - skim0)
            return pose(ring_pt(a, R - 0.35, 0.75), ring_pt(a + 5.0 / R, R, 0.2), 62, (540, 1120))

        def angle(i, t):
            return float(run.at(warp(t))[0][i])

        def chase(t):
            a = angle(ME, t)
            return pose(ring_pt(a - 2.1 / R, R + 0.55, 0.85), ring_pt(a + 2.6 / R, R - 0.15, 0.2), 54, (520, 960))

        def tap_view(t):
            """Above and outside the lane, the four cars of the chain in one column under the meter."""
            # look down the line at whichever car is braking now, as the dip travels back
            ts = warp(t + 0.25)
            k = float(np.interp(ts, [31.4, 32.7, 33.9, 35.2], [1.0, 2.0, 3.0, 4.0]))
            i = min(int(k), 3)
            a0_, a1_ = angle(CHAIN[i], t), angle(CHAIN[i + 1], t)
            a = a0_ + float(np.angle(np.exp(1j * (a1_ - a0_)))) * (k - i)
            return pose(ring_pt(a - 3.7 / R, R + 1.6, 2.3), ring_pt(a + 1.2 / R, R - 0.1, 0.1), 52, (500, 1150))

        cam = Cam(self, clock, RING_HIGH)
        cam.move(0.2, t_marked + 0.8, LAP_HIGH)
        cam.cut(skim0, lane_skim)
        cam.cut(t_then - 0.1, GATE_3Q)
        cam.cut(rules_in + 0.45, chase)
        cam.cut(t_now - 0.1, tap_view)

        # ── the 2D graphics ──
        def sheet_y(t_in, t_out):
            """Slides up to cover from t_in, drops away at t_out."""
            def y(t):
                if t < t_out:
                    return 1.0 - ramp(t, t_in, t_in + 0.32, ease_out)
                return ramp(t, t_out, t_out + 0.3, ease_in)
            return y

        def q(t, t0, dur):
            return round(ramp(t, t0, t0 + dur, lambda x: x), 2)

        def field_state(t):
            return (q(t, field_in + 0.3, max(0.4, t_three - field_in - 0.3)),
                    *(q(t, t_three + 0.42 * k, 0.32) for k in range(3)))

        I.Card(self, clock, I.field_card, field_state, sheet_y(field_in, field_out))

        def signs_state(t):
            out = []
            for k, t0 in enumerate(t_signs):
                out += [q(t, t0 - 0.2, 0.3), q(t, t0 + 0.18, 0.22)]
            return tuple(out)

        def signs_y(t):
            return 0.0 if t_signs[0] - 0.25 <= t < t_then - 0.1 else 1.0

        I.Card(self, clock, I.signs_overlay, signs_state, signs_y)

        def rules_state(t):
            return (q(t, t_slow - 0.6, 0.35), q(t, t_steady + 0.1, 0.35),
                    q(t, t_drive2 - 0.1, 0.35), q(t, t_safe + 0.3, 0.35))

        I.Card(self, clock, I.rules_card, rules_state, sheet_y(rules_in, rules_out))

        def ripple_state(t):
            """Each car's hardest braking so far, from the sim."""
            bars = []
            ts = warp(t)
            for i in CHAIN:
                if t < t_now or ts <= 29.9:
                    bars.append(0.0)
                    continue
                peak = max(float(run.run.at(x)[2][i]) for x in np.arange(29.9, ts + 1e-6, 0.05))
                bars.append(round(min(1.0, peak), 2))
            return (*bars, q(t, t_after + 0.15, 0.7))

        def ripple_y(t):
            return 1.0 - ramp(t, t_now + 0.1, t_now + 0.4, ease_out)

        I.Card(self, clock, I.ripple_overlay, ripple_state, ripple_y)

        wd.play("B02.1", "B02.2", "B02.3")
        end = clock()
        self.save_state(cam=cam.state(end), a0=run.a0, ts=warp(end))
