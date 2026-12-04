"""The ring: a real car-following simulation (shots.yaml `simulation`, F2/F4/F8/F9).

Intelligent Driver Model with a reaction delay (each driver acts on what the car ahead did
`TAU` seconds ago: "you notice it a moment late") and a little speed noise. 314 m ring,
3.885 m cars, desired speed 30 km/h (the experiment's instruction). Tuned so that, from the
same seeded tap, 25 cars damp it within a car or two and 30 cars grow it into a stop-and-go
wave that crawls backward (tests: `python ring_sim.py`).

Positions are in metres of arc length (counter-clockwise), times in sim seconds. Scenes play a
run through `Run.at(t)` -> (s, v, brake 0..1), sometimes time-compressed. Runs are cached as npz
in build/sim/ keyed by their parameters.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

L_RING = 2 * np.pi * 50.0  # 314.16 m
L_CAR = 3.885
V0 = 30 / 3.6  # desired speed (the instruction: 30 km/h)
HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "build" / "sim"


@dataclass(frozen=True)
class Params:
    v0: float = V0
    T: float = 0.9       # time gap, s (F9: ~0.9-1 s)
    s0: float = 1.5      # standstill gap, m
    a: float = 1.4       # comfortable acceleration, m/s^2
    b: float = 1.5       # comfortable deceleration, m/s^2
    tau: float = 0.6     # reaction delay, s (shown ~0.6 s on screen, F9 'about a second')
    noise: float = 0.0   # speed noise, m/s per sqrt(s)
    bmax: float = 7.0    # hardest braking, m/s^2


@dataclass(frozen=True)
class Tap:
    car: int = 0         # the car that taps (index; 0 is at s = 0 at the start)
    t: float = 30.0      # when, sim s
    dur: float = 0.6     # how long the foot is on the brake
    decel: float = 2.5   # how hard, m/s^2


@dataclass(frozen=True)
class Spec:
    n: int
    t_end: float = 240.0
    dt: float = 0.05
    tap: Tap | None = Tap()
    seed: int = 7
    p: Params = field(default_factory=Params)
    start: str = "flow"  # flow: even spacing at the equilibrium speed; rest: standing, even spacing


def eq_speed(gap: float, p: Params = Params()) -> float:
    """IDM equilibrium speed for a bumper gap (m)."""
    lo, hi = 0.0, p.v0
    for _ in range(60):
        v = (lo + hi) / 2
        s_star = p.s0 + v * p.T
        acc = 1 - (v / p.v0) ** 4 - (s_star / gap) ** 2
        lo, hi = (v, hi) if acc > 0 else (lo, v)
    return lo


def simulate(spec: Spec) -> dict:
    p = spec.p
    n, dt = spec.n, spec.dt
    steps = int(round(spec.t_end / dt)) + 1
    rng = np.random.default_rng(spec.seed)
    gap0 = L_RING / n - L_CAR
    s = np.arange(n) * (L_RING / n)
    v = np.full(n, eq_speed(gap0, p) if spec.start == "flow" else 0.0)
    lag = max(1, int(round(p.tau / dt)))
    hist_s = [s.copy()] * (lag + 1)
    hist_v = [v.copy()] * (lag + 1)
    S = np.zeros((steps, n), np.float32)
    Vv = np.zeros((steps, n), np.float32)
    A = np.zeros((steps, n), np.float32)
    lead = (np.arange(n) + 1) % n
    for k in range(steps):
        t = k * dt
        os_, ov = hist_s[0], hist_v[0]  # what each driver sees: the world `tau` ago
        gap = (os_[lead] - os_) % L_RING - L_CAR
        gap[gap <= 0.05] = 0.05
        # true gap now (for the safety floor)
        gap_now = (s[lead] - s) % L_RING - L_CAR
        dv = ov - ov[lead]
        s_star = p.s0 + np.maximum(0.0, ov * p.T + ov * dv / (2 * np.sqrt(p.a * p.b)))
        acc = p.a * (1 - (ov / p.v0) ** 4 - (s_star / gap) ** 2)
        if spec.tap and spec.tap.t <= t < spec.tap.t + spec.tap.dur:
            acc[spec.tap.car] = min(acc[spec.tap.car], -spec.tap.decel)
        acc = np.clip(acc, -p.bmax, p.a)
        if p.noise:
            acc += rng.normal(0, p.noise / np.sqrt(dt), n) * (v > 0.5)
        # never drive into the car ahead: the delayed driver still sees the bumper now
        v_new = np.clip(v + acc * dt, 0.0, None)
        v_safe = np.maximum(0.0, (gap_now - 0.3) / dt * 0.5 + 0.5 * v[lead])
        v_new = np.minimum(v_new, np.maximum(v_safe, 0.0))
        a_real = (v_new - v) / dt
        S[k], Vv[k], A[k] = s, v, a_real
        s = s + (v + v_new) / 2 * dt
        v = v_new
        hist_s = hist_s[1:] + [s.copy()]
        hist_v = hist_v[1:] + [v.copy()]
    return {"s": S, "v": Vv, "a": A, "dt": dt, "n": n}


def _key(spec: Spec) -> str:
    return hashlib.sha1(json.dumps(asdict(spec), sort_keys=True, default=str).encode()).hexdigest()[:12]


def run(spec: Spec) -> "Run":
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"ring_{spec.n}_{_key(spec)}.npz"
    if not f.exists():
        d = simulate(spec)
        np.savez_compressed(f, s=d["s"], v=d["v"], a=d["a"], dt=d["dt"])
    z = np.load(f)
    return Run(z["s"], z["v"], z["a"], float(z["dt"]))


class Run:
    def __init__(self, S, V, A, dt):
        self.S, self.V, self.A, self.dt = S, V, A, dt
        self.n = S.shape[1]
        # unwrap so interpolation never jumps at the ring's seam
        self.U = S.astype(np.float64).copy()
        jumps = np.diff(self.U, axis=0) < -L_RING / 2
        self.U[1:] += np.cumsum(jumps, axis=0) * L_RING
        # brake 0..1 from deceleration, smoothed a little so lamps don't flicker
        dec = np.clip(-A, 0, None)
        k = int(round(0.25 / dt))
        ker = np.ones(k) / k
        dec = np.apply_along_axis(lambda x: np.convolve(x, ker, mode="same"), 0, dec)
        self.B = np.clip((dec - 0.25) / 2.0, 0, 1)
        self.B[(self.V < 0.3)] = 1.0  # standing in a jam: foot on the brake

    @property
    def t_end(self):
        return (len(self.S) - 1) * self.dt

    def at(self, t: float):
        """(s metres, v m/s, brake 0..1) per car at sim time t (clamped)."""
        x = np.clip(t / self.dt, 0, len(self.S) - 1.000001)
        i = int(x)
        f = x - i
        s = (self.U[i] * (1 - f) + self.U[i + 1] * f) % L_RING
        v = self.V[i] * (1 - f) + self.V[i + 1] * f
        b = self.B[i] * (1 - f) + self.B[i + 1] * f
        return s, v, b

    def stats(self, t0, t1):
        i0, i1 = int(t0 / self.dt), int(t1 / self.dt)
        return float(self.V[i0:i1].min()), float(self.V[i0:i1].std()), float(self.B[i0:i1].max(axis=0).mean())

    def jam_front(self, t: float, vmax=1.5):
        """Arc position (m) of the slow cars' cluster middle, or None."""
        s, v, _ = self.at(t)
        slow = v < vmax
        if not slow.any():
            return None
        a = s[slow] / L_RING * 2 * np.pi
        return float(np.angle(np.exp(1j * a).mean()) % (2 * np.pi) / (2 * np.pi) * L_RING)


def report(n, **kw):
    spec = Spec(n=n, **kw)
    d = simulate(spec)
    V = d["v"]
    dt = d["dt"]
    out = []
    for t0 in (25, 35, 45, 60, 90, 120, 180, 230):
        i = int(t0 / dt)
        out.append(f"{t0}s min {V[i].min():4.1f} mean {V[i].mean():4.1f}")
    return out


if __name__ == "__main__":
    import sys
    for n in (25, 30):
        print(n, "gap", round(L_RING / n - L_CAR, 2), "eq", round(eq_speed(L_RING / n - L_CAR), 2))
        for line in report(n):
            print("   ", line)
