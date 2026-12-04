"""The approved hook (board/motion.py, Gate C 2026-11-30): B01.1's designed trajectories, copied
as they were approved. Five cars roll out of GATE 3 and merge, the count ticks 25 -> 30, the knot's
front car brakes on 'and the' (3.15 s) and the nearest car halts on 'stopped' (4.11 s).
Times are seconds from the start of B01.1. `world_at(t)` -> (cars, brakes, merged, line span)."""

from __future__ import annotations

import numpy as np

import world as W
import cars as C
from look import LOOK

X = LOOK.extra
R, L_CAR = W.R, W.CAR_L
V = 4.0  # ring speed, units/s (time-compressed)
T_END = 5.08
CIRC = 2 * np.pi * R


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


A_CAM = np.radians(-140)
NEAR = A_CAM + 1.3 / R
AM = W.GATE_A + 8.0 / R
S_M = R * AM
# the approved camera (board/toy/motion.py): from beside the ring to the knot
EYE0, TGT0, FOV0 = np.array([-12.2, 0.0, 3.0]), np.array([-7.9, -10.7, 0.5]), 68.0
EYE1 = W.ring_pt(A_CAM - 0.4 / R, R - 1.5, 0.95) + np.array([0.0, 0.0, 0.5])
TGT1, FOV1 = np.array([-5.45, -13.1, -0.15]), 56.0
AT = (520, 960)


def brake_traj(P, b, D):
    def s(t):
        if t <= b:
            return P - V * D / 2 - V * (b - t)
        u = min(t - b, D)
        return P - V * D / 2 + V * u - V * u * u / (2 * D)
    return s


def free_traj(P_end):
    return lambda t: P_end - V * (T_END - t)


KNOT_SHIFT = 1.3  # (2.1 let the last newcomer merge through the knot's front car)
P = [R * NEAR + KNOT_SHIFT + 1.3 * k for k in range(7)]
KB = [3.15 + (6 - k) * 0.1 for k in range(7)]
KD = [0.36 + 0.04 * k for k in range(7)]
ring = [dict(s=brake_traj(P[k], KB[k], KD[k]), b=KB[k], knot=k, stop=P[k], t_stop=KB[k] + KD[k]) for k in range(7)]
for j in range(4):
    Pb = P[0] - 3.8 - 3.0 * j
    bj = 3.95 + 0.15 * j
    ring.append(dict(s=brake_traj(Pb, bj, 0.5), b=bj, knot=None, stop=Pb, t_stop=bj + 0.5))
lead_end = P[6] - V * KD[6] / 2 + V * (T_END - KB[6]) + 1.62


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
U_MOUTH = 4.6
U0 = [U_MOUTH + 1.2 - 1.3 * j for j in range(5)]
T_MERGE = [(L_PATH - u0) / V for u0 in U0]
U_TICK = U_MOUTH + 2.0
GATE_END = [S_M + V * (T_END - t) for t in T_MERGE]
_k = 0
while lead_end + 1.62 * _k <= GATE_END[-1] - 1.62:
    ring.append(dict(s=free_traj(lead_end + 1.62 * _k), b=None, knot=None, stop=None))
    _k += 1
first_ring = GATE_END[0] + 1.62
for k in range(14 - _k):
    ring.append(dict(s=free_traj(first_ring + 2.2 * k), b=None, knot=None, stop=None))


def gate_u(j, t):
    return U0[j] + V * t


def path_at(u):
    i = np.clip(np.searchsorted(PU, u) - 1, 0, len(PU) - 2)
    f = (u - PU[i]) / max(PU[i + 1] - PU[i], 1e-9)
    p = PATH[i] + (PATH[i + 1] - PATH[i]) * f
    d = PATH[i + 1] - PATH[i]
    return p, float(np.arctan2(d[1], d[0]))


def m_car(p, yaw, color=None, brake=False):
    return C.Car(p[0], p[1], 0.02, yaw, 1.05, color or X["pearl"], kind="sedan", brake=brake, girth=1.1)


def positions(t):
    """Arc positions s (units) of every ring car and the five newcomers (None while on the lane),
    and the lane distance u of the newcomers. Used by the scenes to continue the hook."""
    ss = [c["s"](t) for c in ring]
    us = [gate_u(j, t) for j in range(5)]
    return ss, us


def nod(t, t0):
    """The nose dips as a car halts at t0 and rebounds (radians, nose up positive)."""
    u = t - t0
    if u < -0.15 or u > 0.7:
        return 0.0
    if u < 0:
        return float(-0.11 * smooth((u + 0.15) / 0.15))
    return float(-0.11 * np.exp(-u / 0.18) * np.cos(2 * np.pi * u / 0.45))


def world_at(t):
    cars, br = [], []
    for c in ring:
        s = c["s"](t)
        b = 0.0 if c["b"] is None else float(smooth((t - c["b"]) / 0.08))
        cars.append(W.car_at(s / R, b, pitch=nod(t, c["t_stop"]) if c["knot"] == 0 else 0.0))
        br.append(b)
    merged = 0
    for j in range(5):
        uu = gate_u(j, t)
        merged += uu >= U_TICK
        if uu >= L_PATH:
            car = W.car_at((S_M + uu - L_PATH) / R)
        else:
            p, yaw = path_at(uu)
            car = m_car(p, yaw)
        cars.append(car)
        br.append(0.0)
    line = None
    braking = [c["knot"] for c in ring if c["knot"] is not None and t >= c["b"]]
    if braking:
        rear = min(braking)
        line = (P[6] / R + 0.4 / R, ring[rear]["s"](t) / R + 0.4 / R)
    return cars, br, merged, line
