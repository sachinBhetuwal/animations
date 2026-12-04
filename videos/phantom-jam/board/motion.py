"""Motion preview (Gate C, step 2): the hook, B01.1 (5.1 s). From the workspace root:

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render videos/phantom-jam/board/motion.py MotionPreview -o videos/phantom-jam/build/motion_preview.mp4
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/motion.py

B01.1 "Scientists in Japan [added five cars to a circle], and the traffic [stopped]."
  0-3 s   frame 0 on the ring at speed, the gate in view: five pearl cars roll out of GATE 3 one
          after another (0.4 s apart) and merge; the LED ribbon counts CARS 25 -> 30, one per merge.
  3.15 s  ('and the') the knot's front car brakes; the brake lights run back car by car.
  4.11 s  ('stopped') the car nearest the lens halts. Empty road ahead of the knot.
  camera  one slow move from the gate view to the approved hero_s01 framing, landing on 'stopped'.
Kinematic preview (designed trajectories, not the IDM sim, which comes with Build).
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import numpy as np

import world as W  # noqa: E402  (before configure: it imports look)
import cars as C
import kit.short as ks
from kit import three

ks.configure(__file__, os.environ.get("VID_PROFILE", "final"))

import manimgx as m  # noqa: E402

from look import LOOK  # noqa: E402

BEATS = ["B01.1"]
X = LOOK.extra
R, L_CAR = W.R, W.CAR_L
V = 4.0  # ring speed, units/s (time-compressed)
T_END = 5.08
CIRC = 2 * np.pi * R


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ── the hero framing (lookdev.hero_s01) ─────────────────────────────────────────────────
A_CAM = np.radians(-140)
NEAR = A_CAM + 1.3 / R
EYE1 = W.ring_pt(A_CAM - 0.4 / R, R - 1.5, 0.95)
TGT1 = W.ring_pt(NEAR + 4.6 / R, R + 1.6, 0.25)
FOV1 = 50.0
AM = W.GATE_A + 8.0 / R  # where the entry lane joins the ring (downstream of the knot front)
S_M = R * AM
# frame 0: a little further back and higher, turned toward the gate and the merge
EYE0 = W.ring_pt(A_CAM - 1.6 / R, R - 2.2, 1.35)
TGT0 = W.gate_spot(-1.6) + np.array([0, 0, 0.45])  # frame 0 aims at the gate mouth
FOV0 = 56.0
AT = (520, 960)


# ── trajectories: s(t) = arc length along the ring (s = R * angle) ────────────────────────
def brake_traj(P, b, D):
    """Free at V, brakes at time b, stops at P after D seconds (constant deceleration)."""
    def s(t):
        if t <= b:
            return P - V * D / 2 - V * (b - t)
        u = min(t - b, D)
        return P - V * D / 2 + V * u - V * u * u / (2 * D)
    return s


def free_traj(P_end):
    return lambda t: P_end - V * (T_END - t)


KNOT_SHIFT = 2.1  # review C-motion #1: the nearest car halts whole, left of the button rail
P = [R * NEAR + KNOT_SHIFT + 1.3 * k for k in range(7)]  # the knot (k=0 nearest the lens, 6 = front)
KB = [3.15 + (6 - k) * 0.1 for k in range(7)]  # brake starts: the wave runs back 0.1 s a car
KD = [0.36 + 0.04 * k for k in range(7)]  # the nearest stops at 3.75 + 0.36 = 4.11
ring = [dict(s=brake_traj(P[k], KB[k], KD[k]), b=KB[k], knot=k) for k in range(7)]
for j in range(4):  # behind the lens: they arrive and stop later
    Pb = P[0] - 3.8 - 3.0 * j
    bj = 3.95 + 0.15 * j
    ring.append(dict(s=brake_traj(Pb, bj, 0.5), b=bj, knot=None))
lead_end = P[6] - V * KD[6] / 2 + V * (T_END - KB[6]) + 1.62  # the car ahead of the knot's front at 3.15



# ── the entry lane: tunnel -> floor -> ring (arc-length table) ─────────────────────────────
def _entry_path():
    a = W.gate_spot(4.6)
    b = W.gate_spot(-1.0)
    p3 = W.ring_pt(AM, R)
    c1 = W.gate_spot(-2.8)
    c2 = p3 - W.ahead(AM) * 1.9
    line = a + (b - a) * np.linspace(0, 1, 60)[:, None]
    t = np.linspace(0, 1, 200)[:, None]
    bez = (1 - t) ** 3 * b + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * p3
    pts = np.vstack([line, bez[1:]])
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return pts, u


PATH, PU = _entry_path()
L_PATH = PU[-1]
U_MOUTH = 4.6  # the path starts 4.6 units into the tunnel
# the five newcomers: one column at speed, the first nosing out of the lit gate at frame 0
# (review C-motion 2 #2), four queued behind it in the tunnel
U0 = [U_MOUTH + 1.2 - 1.3 * j for j in range(5)]  # two out on the floor, three in the lit mouth
T_MERGE = [(L_PATH - u0) / V for u0 in U0]
U_TICK = U_MOUTH + 2.0  # the count ticks as each car passes this point on the apron
T_GATE = [max(0.0, (U_TICK - u0) / V) for u0 in U0]
GATE_END = [S_M + V * (T_END - t) for t in T_MERGE]
# ring cars between the knot's front and the newcomers, then the rest of the ring ahead of them
_k = 0
while lead_end + 1.62 * _k <= GATE_END[-1] - 1.62:
    ring.append(dict(s=free_traj(lead_end + 1.62 * _k), b=None, knot=None))
    _k += 1
first_ring = GATE_END[0] + 1.62
for k in range(14 - _k):
    ring.append(dict(s=free_traj(first_ring + 2.2 * k), b=None, knot=None))


def gate_traj(j):
    """u(t): distance along the entry path, continuing onto the ring past L_PATH."""
    return (lambda t: U0[j] + V * t), 0.0


GATES = [gate_traj(j) for j in range(5)]


def path_at(u):
    i = np.clip(np.searchsorted(PU, u) - 1, 0, len(PU) - 2)
    f = (u - PU[i]) / max(PU[i + 1] - PU[i], 1e-9)
    p = PATH[i] + (PATH[i + 1] - PATH[i]) * f
    d = PATH[i + 1] - PATH[i]
    return p, float(np.arctan2(d[1], d[0]))


def m_car(p, yaw, color=None, brake=False):
    return C.Car(p[0], p[1], 0.0, yaw, L_CAR, color or X["pearl"], kind="hatch", brake=brake, girth=1.0)


def world_at(t):
    """(cars, [(car, brake 0..1)], merged count, slowdown span or None) at time t."""
    cars, cb = [], []
    for c in ring:
        s = c["s"](t)
        b = 0.0 if c["b"] is None else float(smooth((t - c["b"]) / 0.08))
        a = s / R
        car = W.car_at(a, b)
        cars.append(car)
        cb.append((car, b))
    merged = 0
    for (u, _S), Tm in zip(GATES, T_MERGE):
        uu = u(t)
        merged += uu >= U_TICK
        if uu >= L_PATH:
            car = W.car_at((S_M + uu - L_PATH) / R)
        else:
            p, yaw = path_at(uu)
            if uu < U_MOUTH - 1.6:  # still deep in the tunnel: keep it, the tunnel hides it
                pass
            car = m_car(p, yaw)
        cars.append(car)
        cb.append((car, 0.0))
    line = None
    braking = [c["knot"] for c in ring if c["knot"] is not None and t >= c["b"]]
    if braking:
        rear = min(braking)
        line = (P[6] / R + 0.4 / R, ring[rear]["s"](t) / R + 0.4 / R)
    return cars, cb, merged, line


def check_gaps():
    """Every pair of consecutive cars on the ring keeps at least one car length + a little."""
    worst = 99.0
    for t in np.linspace(0, T_END, 120):
        ss = [c["s"](t) for c in ring]
        for (u, _S) in GATES:
            if u(t) >= L_PATH:
                ss.append(S_M + u(t) - L_PATH)
        ss = np.sort(np.mod(ss, CIRC))
        gaps = np.diff(np.r_[ss, ss[0] + CIRC])
        worst = min(worst, gaps.min())
        us = [u(t) for (u, _S) in GATES]
        worst = min(worst, min(us[j - 1] - us[j] for j in range(1, 5)))
    return worst


def build(self, clock):
    if True:
        print("min gap (units):", round(check_gaps(), 3), "merges at", [round(x, 2) for x in T_MERGE],
              "starts", [round(S, 2) for _u, S in GATES])
        W.lights(self, "stadium")
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = 0.85
        cam.bloom = X["cam"]["bloom"]
        cam.ambient_occlusion = X["cam"]["ssao"]
        self.add(W.stadium(True, True, None, None))
        ribbons = [W.ribbon(f"CARS {n}") for n in range(25, 31)]
        for rb in ribbons[1:]:
            rb.set_opacity(0)
        self.add(*ribbons)
        state = {"shown": 0}

        def scene_now():
            t = clock()
            cars, cb, merged, line = world_at(t)
            if merged != state["shown"]:
                ribbons[state["shown"]].set_opacity(0)
                ribbons[merged].set_opacity(1)
                state["shown"] = merged
            fl, ha = W.fleet(cars), W.halos(cb)
            parts = [W.mirrored(m.Group(fl, ha)), W.cast(cars), W.contact(cars), fl, W.pools(cb), ha]
            if line is not None:
                parts.append(W.slowdown_line(line[0], line[1], (0.85, 0.1)))
            return m.Group(*parts)

        # the camera: one slow move, gate view -> hero framing, landing on 'stopped' (4.11 s)
        pin = {"tgt": TGT0.copy()}

        def cam_at(t):
            k = smooth((t - 0.2) / 3.9)
            eye = EYE0 + (EYE1 - EYE0) * k
            tgt = TGT0 + (TGT1 - TGT0) * k
            fov = FOV0 + (FOV1 - FOV0) * k
            v = W.shot(eye, tgt, fov, AT)
            cam.phi_tracker.set_value(v["phi"] * W.DEG)
            th = v["theta"] * W.DEG
            cur = cam.theta_tracker.get_value()
            cam.theta_tracker.set_value(th + 2 * np.pi * round((cur - th) / (2 * np.pi)))
            cam.zoom_tracker.set_value(v["zoom"])
            cam.focal_distance_tracker.set_value(v["focal"])
            pin["tgt"][:] = tgt

        cam_at(0.0)
        three.pin_to_screen(self, lambda: pin["tgt"], W.screen(*AT))
        rig = m.Dot().set_opacity(0)
        rig.add_updater(lambda _: cam_at(clock()))
        self.add(rig, m.always_redraw(scene_now))



class MotionPreview(ks.Short3D):
    def construct(self):
        t0 = self.time
        build(self, lambda: min(self.time - t0, T_END))
        idle = [m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), lambda *_: None) for _ in range(2)]
        self.beat("B01.1", *idle, hold=0.0)
        self.wait(max(0.0, T_END + 0.4 - (self.time - t0)))


class Frame(ks.Short3D):
    """One frame at MT seconds (framing checks): manimgx render ... Frame -o x.png style."""

    def construct(self):
        t = float(os.environ.get("MT", "0"))
        build(self, lambda: t)
        self.wait(1 / 30)


def finish():
    """After the render: the caption layer, then the filmstrip."""
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    if cfg:
        beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
        video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK,
                        cfg.get("keywords", []), int(m.config.frame_rate))
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=4,scale=270:-1,tile=6x4",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
