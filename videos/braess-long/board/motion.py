"""Gate C step 2: the hook in motion (0-9.5 s of the approved voice), in the approved look.

    cd videos/braess-long && PYTHONPATH=../.. <manimgx python> -m manimgx render board/motion.py HookPreview \
        -r 1280x720 --fps 30 -o board/motion_hook.mp4

Shots (word times from the paced take):
  0.00-2.05  behind your white car, rolling toward the trip board (20 + 45 = 65); traffic moves
  2.05-3.75  'sixty five minutes': low under the gantry, the trip board's 65 fills the frame as your car passes
  3.75-7.30  'Then one day the city opens a brand-new shortcut': aerial crane on the plaza, the
             booms swing up on 'brand', the green lines draw along the new road on 'shortcut'
  7.30-9.50  'and that sounds like great news': low at the shortcut's mouth, booms up, dolly in along the new road
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(HERE), str(VD / "world"), str(VD), str(VD.parents[1])]

import manimgx as m
import numpy as np

import heroes as Hh
import cars as C
import shapes as G
import signs
import toy
from kit import three
from look import LOOK

X = LOOK.extra
CUTS = (2.05, 3.75, 7.30, 9.50)
T_WIPE, T_BOOM, T_LINES, T_ZERO = (3.9, 4.7), (4.6, 5.35), (5.3, 6.2), 6.35
T_BOARD_ON, T_BOARD_PULSE = 2.45, 3.2
V_N, A_N, W_N, PHASE = 0.42, 0.4, 2 * np.pi / 1.9, 0.55  # stop-go on the narrow streets: mean, swing, rate, lag per car
SPEED_X = 1.7
TURNERS = (6.55, 7.0, 7.75)  # times cars enter the new road at A


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def place(scene, eye, target, fov):
    """Camera at `eye` looking at `target`, `fov` degrees across the frame's height (no updater)."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    phi, theta = np.arccos(d[2] / f), np.arctan2(d[1], d[0])
    scene.set_camera_orientation(phi=phi, theta=theta, zoom=4.0 / (f * np.tan(np.radians(fov) / 2)), focal_distance=f)
    scene.camera.frame.move_to(target)


def stopgo(s0, i, t):
    """Position and braking of the i-th car back in a stop-and-go queue."""
    ph = W_N * t - PHASE * i
    s = s0 + V_N * t + A_N / W_N * (np.sin(ph) + np.sin(PHASE * i))
    return s, np.sin(ph) > 0.35  # braking while its speed falls


def traffic_at(t):
    """Everyone before the shortcut (split), stop-and-go on the narrow streets with a brake-light
    ripple running back up each queue; your white car in the top queue; cars turning onto the new road."""
    out, n = [], 0
    you_s = None
    for name in ("narrow_top", "narrow_bot"):
        r = toy.ROADS[name]
        slots = list(np.arange(r.length - 1.6, 1.4, -0.95))  # front of the queue first
        for i, s0 in enumerate(slots):
            s, brake = stopgo(s0, i, t)
            s = 1.4 + (s - 1.4) % (r.length - 2.8)
            if name == "narrow_top" and i == 7:
                you_s = s
                out.append(Hh.T.car(name, s, 0, color=X["you"], kind="sedan", brake=brake))
                continue
            out.append(Hh.T.car(name, s, n, brake=brake)); n += 1
    for name in ("express_top", "express_bot"):
        r = toy.ROADS[name]
        rng = np.random.default_rng(len(name))
        for s0 in np.arange(1.8, r.length - 1.6, 2.1):
            lane = rng.choice([-0.7, -0.25, 0.25, 0.7])
            s = 1.5 + (s0 + rng.uniform(-0.3, 0.3) + SPEED_X * t - 1.5) % (r.length - 3.0)
            out.append(Hh.T.car(name, s, n, lane=lane)); n += 1
    r = toy.ROADS["shortcut"]
    for j, t0 in enumerate(TURNERS):
        if t > t0:
            s = 0.6 + 1.5 * (t - t0)
            if s < r.length - 0.6:
                out.append(Hh.T.car("shortcut", s, 3 + j, lane=0.3, kind=("hatch", "suv", "sedan")[j]))
    return out, you_s


def cover(frac):
    """Plaza paving still lying over the new road's far part (the asphalt wipes in from A)."""
    r = toy.ROADS["shortcut"]
    lo, hi = toy.JUNCTION_R + 0.05, r.length - toy.JUNCTION_R - 0.05
    s0 = lo + (hi - lo) * frac
    if frac >= 0.999:
        return m.Group()
    idx = (r.s >= s0) & (r.s <= hi)
    p = r.p[idx]
    if len(p) < 3:
        return m.Group()
    L, R = toy._offset(p, r.half + 0.09), toy._offset(p, -r.half - 0.09)
    n = len(p)
    V = np.vstack([np.c_[L, np.full(n, 0.02)], np.c_[R, np.full(n, 0.02)]])
    a = np.arange(n - 1)
    F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
    g = m.Group(G.solid((V, F), toy.INK["plaza"], roughness=0.9))
    for side in (L, R):  # a kerb edge so it reads as paving with thickness
        e = np.vstack([np.c_[side, np.full(n, 0.0)], np.c_[side, np.full(n, 0.021)]])
        g.add(G.solid((e, F), "#B99A78", roughness=0.9))
    for q in np.arange(s0 + 0.25, hi, 0.35):  # paving joints
        x, y, yaw = r.at(q)
        nv = np.array([-np.sin(yaw), np.cos(yaw)]) * (r.half + 0.09)
        g.add(G.solid(G.beam((x - nv[0], y - nv[1], 0.022), (x + nv[0], y + nv[1], 0.022), 0.02, 0.004), "#C9A985", lit=False))
    x, y, _ = r.at(s0)  # dust at the wipe front
    rng = np.random.default_rng(int(frac * 40))
    puffs = [(G.join([G.cyl((x + rng.normal(0, 0.25), y + rng.normal(0, 0.25), 0.15 + 0.2 * k), 0.12 + 0.06 * k, 0.18, n=8)]), "#E8DCC4")
             for k in range(5)]
    g.add(G.coloured(puffs, opacity=0.55, lit=False))
    return g


_BOARDS = {}


def board(t):
    """The trip board: dark, then the 65 lights (2.45 s), a flash on 3.2 s, then steady."""
    if t < T_BOARD_ON:
        key = "dark"
        row = signs.trip_row("20", "45", "65", Hh.AMB, Hh.BLU, None)
    elif T_BOARD_PULSE < t < T_BOARD_PULSE + 0.35:
        key = "flash"
        row = signs.trip_row("20", "45", "65", Hh.AMB, Hh.BLU, "#FFD27A")
    else:
        key = "on"
        row = signs.trip_row("20", "45", "65", Hh.AMB, Hh.BLU, Hh.WHT)
    if key not in _BOARDS:
        _BOARDS[key] = Hh.trip_board((row,))
    return _BOARDS[key]


class HookPreview(m.ThreeDScene):
    def construct(self):
        kind = "morning"
        toy.REGION, toy.SUN = None, Hh.LIGHT[kind][0]
        cam = self.camera
        cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "linear", 1.0, 0.02, 0.6
        Hh.light(self, kind)
        self.add(toy.scenery(True), Hh.paints(),
                 Hh.sky_wall(0.0, kind, radius=42.0, centre=(0.0, 0.0), spread=180.0))
        for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
            self.add(toy.role_lines(name))
        self.add(Hh.street_sign("narrow_top", 20, 3))
        r = toy.ROADS["shortcut"]
        zx, zy, _ = r.at(r.length / 2)
        zero = signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520)

        live = m.Group()
        self.add(live)
        state = {"t": 0.0}

        def tick(mob, dt):
            t = state["t"]
            cars, you_s = traffic_at(t)
            boom = ease((t - T_BOOM[0]) / (T_BOOM[1] - T_BOOM[0]))
            lines = ease((t - T_LINES[0]) / (T_LINES[1] - T_LINES[0]))
            wipe = ease((t - T_WIPE[0]) / (T_WIPE[1] - T_WIPE[0]))
            kids = [C.fleet(cars), Hh.car_shadows(cars, Hh.LIGHT[kind][0]), toy.barriers(boom), board(t), cover(wipe)]
            lamps, glows = [], []
            for c in cars:
                if not c.brake:
                    continue
                cy_, sy_ = np.cos(c.yaw), np.sin(c.yaw)
                back = np.array([c.x, c.y]) - np.array([cy_, sy_]) * c.length * 0.52
                side = np.array([-sy_, cy_]) * c.length * 0.17
                for sg in (-1, 1):
                    q = back + sg * side
                    lamps.append((G.box((q[0], q[1], c.length * 0.27), (0.05, 0.05, 0.035)), "#FF2A1F"))
                g0 = back - np.array([cy_, sy_]) * 0.22
                glows.append((G.box((g0[0], g0[1], 0.004), (0.34, 0.3, 0.002)), "#FF3A2A"))
            if lamps:
                kids.append(G.coloured(lamps, lit=False))
                kids.append(G.coloured(glows, opacity=0.35, lit=False))
            if lines > 0.01:
                kids.append(toy.role_lines("shortcut", lines))
            if t > T_ZERO:
                kids.append(zero)
            mob.remove(*mob.submobjects)
            mob.add(*kids)
            if t < CUTS[0]:  # behind your car, the camera nearly holding while the queue stops and goes
                r_ = toy.ROADS["narrow_top"]
                you_mean = list(np.arange(r_.length - 1.6, 1.4, -0.95))[7] + V_N * t  # your car's mean place
                x0, y0, yaw = toy.place("narrow_top", you_mean)
                eye = np.array([x0 - 3.1, y0 - 0.3, 1.05])
                place(self, eye, (x0 + 3.2, y0 + 0.05, 0.45), 38)
            elif t < CUTS[1]:  # drivers' side under the board: the 65 lights up, flashes
                k = ease((t - CUTS[0]) / (CUTS[1] - CUTS[0]))
                place(self, (-9.7 + 0.3 * k, 1.5, 0.42), (-7.6, 2.0, 1.62), 36)
            elif t < CUTS[2]:  # the plaza close from above: wipe, booms, lines, the 0, the first car
                k = ease((t - CUTS[1]) / (CUTS[2] - CUTS[1]))
                eye = np.array([-2.6, -7.0, 6.2]) * (1 - k) + np.array([-1.6, -5.6, 4.6]) * k
                place(self, eye, (0.0, 0.1, 0.0), 40)
            else:  # just inside the new road, higher lens: cars turn in past the camera
                k = ease((t - CUTS[2]) / (CUTS[3] - CUTS[2]))
                ax, ay = toy.A
                d = (np.array(toy.B) - np.array(toy.A)) / np.linalg.norm(np.array(toy.B) - np.array(toy.A))
                eye = np.array([ax, ay]) + d * (2.25 + 0.6 * k) + np.array([d[1], -d[0]]) * -0.3
                place(self, (*eye, 1.2 - 0.08 * k), (toy.B[0] + d[0] * 3.0, toy.B[1] + d[1] * 3.0, 0.75), 46)
            state["t"] += dt

        live.add_updater(tick)
        tick(live, 0.0)
        self.add_sound(str(VD / "build" / "hook_voice.wav"))
        self.wait(CUTS[3])
