"""The air itself: exact 2D potential flow round a Joukowski wing section (with the Kutta
condition), so every smoke line and both air pulses move as the textbook solution says.

World frame (side view): x to the right = the free stream, z up. The wing is pitched nose-up by
`alpha` about its quarter chord, which sits at the origin.

    w = Wing(alpha=8)                       # cambered; camber=-0.07 is the same wing upside down
    line = w.streamline(z0=0.4)             # Line: x, z, t (seconds of flight at U = 1 unit/s)
    top, bot = w.split_pair()               # the two lines that part at the nose

`finite` adds the downwash that a real wing of finite span leaves behind it (its tip vortices),
which a 2D section alone lets die away: angle ≈ 2·CL/(π·AR) far downstream.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cached_property

import numpy as np

B = 1.0  # Joukowski constant


@dataclass(frozen=True)
class Line:
    x: np.ndarray
    z: np.ndarray
    t: np.ndarray  # time of flight from the seed point

    def at(self, t):
        """Position(s) at time t."""
        return np.stack([np.interp(t, self.t, self.x), np.interp(t, self.t, self.z)], -1)

    def t_at_x(self, x: float) -> float:
        """The first time the line reaches x."""
        i = int(np.argmax(self.x >= x))
        return float(np.interp(x, self.x[i - 1 : i + 1], self.t[i - 1 : i + 1])) if i else float(self.t[0])


@dataclass(frozen=True)
class Wing:
    alpha: float = 8.0  # degrees, nose up
    camber: float = 0.07  # < 0: upside down
    thick: float = 0.10
    chord: float = 4.4  # world units
    finite: float = 0.11  # extra downwash far behind (radians), 0 for pure 2D

    # ── the circle that maps onto the section ────────────────────────────────────────────
    @property
    def c0(self) -> complex:
        return complex(-self.thick, self.camber)

    @property
    def radius(self) -> float:
        return abs(B - self.c0)

    @property
    def gamma(self) -> float:
        a = np.radians(self.alpha)
        beta = np.arcsin(self.camber / self.radius)
        return float(4 * np.pi * self.radius * np.sin(a + beta))

    @cached_property
    def _raw(self) -> np.ndarray:
        th = np.linspace(0, 2 * np.pi, 721)[:-1] + np.angle(B - self.c0)  # starts at the trailing edge
        z = self.c0 + self.radius * np.exp(1j * th)
        return z + B**2 / z

    @cached_property
    def scale(self) -> float:
        return self.chord / (self._raw.real.max() - self._raw.real.min())

    @cached_property
    def pivot(self) -> complex:
        """Quarter chord, in the mapped plane."""
        lo, hi = self._raw.real.min(), self._raw.real.max()
        return complex(lo + 0.30 * (hi - lo), self.camber * B)

    def to_world(self, zeta):
        return (zeta - self.pivot) * np.exp(-1j * np.radians(self.alpha)) * self.scale

    def to_map(self, p):
        return p / self.scale * np.exp(1j * np.radians(self.alpha)) + self.pivot

    @cached_property
    def profile(self) -> np.ndarray:
        """The section's outline in the world, complex x + iz, from the trailing edge over the
        top to the nose and back underneath."""
        return self.to_world(self._raw)

    @property
    def nose(self) -> complex:
        return self.profile[np.argmin(self.profile.real)]

    @property
    def tail(self) -> complex:
        return self.profile[np.argmax(self.profile.real)]

    def velocity(self, p):
        """Air velocity (complex u + iw, free stream 1) at world points p (complex)."""
        p = np.asarray(p, complex)
        zeta = self.to_map(p)
        root = np.sqrt(zeta - 2 * B) * np.sqrt(zeta + 2 * B)
        z1, z2 = (zeta + root) / 2, (zeta - root) / 2
        z = np.where(np.abs(z1 - self.c0) >= np.abs(z2 - self.c0), z1, z2)
        d = z - self.c0
        r = np.abs(d)
        d = np.where(r < self.radius * 1.0005, d / np.maximum(r, 1e-9) * self.radius * 1.0005, d)
        z = self.c0 + d
        a = np.radians(self.alpha)
        dw = np.exp(-1j * a) - self.radius**2 * np.exp(1j * a) / d**2 + 1j * self.gamma / (2 * np.pi * d)
        j = 1 - B**2 / z**2
        j = np.where(np.abs(j) < 0.02, 0.02, j)
        v = np.conj(dw / j) * np.exp(-1j * a)  # (u + iv) in the section's frame, turned to the world
        if self.finite:
            lift = np.sign(self.gamma)
            ramp = 0.5 * (1 + np.tanh((p.real - 0.55 * self.chord) / (0.45 * self.chord)))
            reach = np.exp(-(p.imag / (1.4 * self.chord)) ** 2)
            v = v - 1j * lift * self.finite * ramp * reach
        return v

    def speed(self, p):
        return np.abs(self.velocity(p))

    def streamline(self, z0: float, x0: float = -7.0, x1: float = 8.0, ds: float = 0.025) -> Line:
        return self.streamlines([z0], x0, x1, ds)[0]

    def streamlines(self, z0s, x0: float = -7.0, x1: float = 8.0, ds: float = 0.025) -> list[Line]:
        """Trace many lines at once: RK4 in arc length, time accumulated from the speed."""
        p = x0 + 1j * np.asarray(z0s, float)
        t = np.zeros(len(p))
        P, T = [p.copy()], [t.copy()]
        for _ in range(int((x1 - x0) / ds * 2.2)):
            def f(q):
                v = self.velocity(q)
                return v / np.maximum(np.abs(v), 1e-6)

            k1 = f(p)
            k2 = f(p + ds / 2 * k1)
            k3 = f(p + ds / 2 * k2)
            k4 = f(p + ds * k3)
            q = p + ds / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            t = t + ds / np.maximum(self.speed((p + q) / 2), 0.08)
            p = q
            P.append(p.copy())
            T.append(t.copy())
            if (p.real >= x1).all():
                break
        P, T = np.array(P).T, np.array(T).T
        out = []
        for row, tt in zip(P, T):
            n = int(np.argmax(row.real >= x1)) + 1 if (row.real >= x1).any() else len(row)
            out.append(Line(row.real[:n], row.imag[:n], tt[:n]))
        return out

    def split_height(self, x0: float = -7.0) -> float:
        """The seed height of the streamline that runs into the nose and parts there."""
        lo, hi = -3.0, 3.0
        x_probe = self.tail.real
        for _ in range(40):
            mid = (lo + hi) / 2
            line = self.streamline(mid, x0, x_probe, 0.03)
            i = int(np.argmin(np.abs(line.x - 0.35 * self.chord)))
            # above or below the section at mid chord?
            xs = line.x[i]
            surf = self.profile[np.abs(self.profile.real - xs) < 0.08].imag
            if line.z[i] > surf.mean():
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2

    def split_pair(self, gap: float = 0.035, x0: float = -7.0) -> tuple[Line, Line]:
        h = self.split_height(x0)
        top, bot = self.streamlines([h + gap, h - gap], x0)
        return top, bot
