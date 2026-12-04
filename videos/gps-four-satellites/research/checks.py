r"""Numeric checks for every number or equation the video states.
Run: .venv\Scripts\python.exe videos\gps-four-satellites\research\checks.py  (exit 1 on failure)"""

import sys

import numpy as np
import sympy as sp

ok = True


def check(name: str, good: bool, info: str = "") -> None:
    global ok
    good = bool(good)
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}" + (f"   ({info})" if info else ""))


c = 299_792_458.0           # m/s, exact (SI)
GM = 3.986004418e14         # m^3/s^2, Earth (WGS 84)
R = 6_371_000.0             # m, mean Earth radius
h = 20_200_000.0            # m, nominal GPS altitude
a = R + h                   # ~26,571 km (IS-GPS-200 nominal semi-major axis 26,559.7 km)
day = 86_400.0

# C1 one microsecond of clock error = ~300 m of range
check("C1 c * 1 us ~ 300 m", abs(c * 1e-6 - 300) < 1, f"{c * 1e-6:.1f} m")

# G3 travel time straight down ~ 1/15 s; near the horizon ~ 86 ms
t_zen = h / c
slant = np.sqrt(a**2 - R**2)
check("G3a 20,200 km / c ~ 0.067 s ~ a fifteenth of a second", abs(t_zen - 1 / 15) < 0.002, f"{t_zen * 1e3:.1f} ms")
check("G3b horizon slant range / c ~ 86 ms", 84e-3 < slant / c < 88e-3, f"{slant / 1e3:.0f} km, {slant / c * 1e3:.1f} ms")

# G1 period ~ 11 h 58 min (half a sidereal day), speed ~ 3.9 km/s
a_nom = 26_559_700.0
T = 2 * np.pi * np.sqrt(a_nom**3 / GM)
v = np.sqrt(GM / a_nom)
check("G1a period ~ 11 h 58 min", abs(T / 3600 - (11 + 58 / 60)) < 0.02, f"{T / 3600:.3f} h")
check("G1b orbital speed ~ 3.9 km/s (~14,000 km/h)", abs(v - 3874) < 20, f"{v:.0f} m/s = {v * 3.6:.0f} km/h")
check("G1c orbit radius ~ 4.2 Earth radii (true-scale drawing)", abs(a_nom / R - 4.17) < 0.02, f"{a_nom / R:.3f}")

# C5 relativity: GR gain ~ +45.7 us/day, SR loss ~ -7.2 us/day, net ~ +38.5 us/day
gr = GM / c**2 * (1 / R - 1 / a_nom) * day
sr = -(v**2) / (2 * c**2) * day
check("C5a gravity: satellite clock gains ~ 45.7 us/day", abs(gr * 1e6 - 45.7) < 0.3, f"{gr * 1e6:.2f} us")
check("C5b speed: satellite clock loses ~ 7.2 us/day", abs(-sr * 1e6 - 7.2) < 0.2, f"{sr * 1e6:.2f} us")
check("C5c net ~ +38 us/day", abs((gr + sr) * 1e6 - 38.5) < 0.5, f"{(gr + sr) * 1e6:.2f} us")
f0 = sp.Rational(1023, 100)                       # 10.23 MHz
f_set = sp.Rational(1022999999543, 10**11)        # 10.22999999543 MHz
frac = (f0 - f_set) / f0
check("C5d 10.22999999543 MHz is ~4.465e-10 low (= ~38.6 us/day; Ashby: 4.4647e-10)", abs(float(frac) - 4.4647e-10) < 0.005e-10,
      f"{float(frac):.4e}, {float(frac) * day * 1e6:.2f} us/day")

# C6 38 us/day of clock drift = ~11 km of light travel per day ("over ten kilometres")
drift = (gr + sr) * c
check("C6 38 us x c > 10 km", drift > 10_000, f"{drift / 1e3:.1f} km")

# C3/C4 geometry: a numeric world (km). User on the surface, 4 satellites at GPS radius.
rng = np.random.default_rng(4)
Rk, ak = R / 1e3, a_nom / 1e3
user = Rk * np.array([0.0, 0.0, 1.0])


def sat(el_deg, az_deg):
    """A satellite at GPS radius seen from `user` at elevation/azimuth (local ENU at the north pole)."""
    el, az = np.radians(el_deg), np.radians(az_deg)
    d = np.array([np.cos(el) * np.sin(az), np.cos(el) * np.cos(az), np.sin(el)])
    # solve |user + s d| = ak for s > 0
    b = 2 * user @ d
    s = (-b + np.sqrt(b * b - 4 * (user @ user - ak**2))) / 2
    return user + s * d


S = np.array([sat(70, 20), sat(40, 140), sat(35, 260), sat(55, 320)])
r_true = np.linalg.norm(S - user, axis=1)


def trilat3(P, r):
    """Both intersection points of three spheres (centres P[0..2], radii r)."""
    ex = (P[1] - P[0]) / np.linalg.norm(P[1] - P[0])
    i = ex @ (P[2] - P[0])
    ey = P[2] - P[0] - i * ex
    ey /= np.linalg.norm(ey)
    ez = np.cross(ex, ey)
    d = np.linalg.norm(P[1] - P[0])
    j = ey @ (P[2] - P[0])
    x = (r[0] ** 2 - r[1] ** 2 + d**2) / (2 * d)
    y = (r[0] ** 2 - r[2] ** 2 + i**2 + j**2) / (2 * j) - i / j * x
    z2 = r[0] ** 2 - x**2 - y**2
    z = np.sqrt(max(z2, 0.0))
    base = P[0] + x * ex + y * ey
    return base + z * ez, base - z * ez, z2


p1, p2, _ = trilat3(S[:3], r_true[:3])
near = min((p1, p2), key=lambda p: np.linalg.norm(p - user))
far = max((p1, p2), key=lambda p: np.linalg.norm(p - user))
check("C3a three true spheres meet in two points, one is the user", np.linalg.norm(near - user) < 1e-6)
check("C3b the other point is far off Earth's surface (out in space)",
      abs(np.linalg.norm(far) - Rk) > 1000, f"|p| = {np.linalg.norm(far):.0f} km vs R = {Rk:.0f}")

bias_km = c * 10e-6 / 1e3  # receiver clock 10 us off -> every range ~3 km too long
rho = r_true + bias_km
q1, q2, z2 = trilat3(S[:3], rho[:3])
q = min((q1, q2), key=lambda p: np.linalg.norm(p - user))
check("C4a three biased spheres still meet (a solution exists)", z2 > 0)
check("C4b ...but at the wrong place, with no warning", np.linalg.norm(q - user) > 0.5, f"{np.linalg.norm(q - user):.2f} km off")
miss = abs(np.linalg.norm(S[3] - q) - rho[3])
check("C4c the fourth biased sphere misses that point (the gap = clock error made visible)", miss > 0.1, f"{miss:.2f} km")

# C4d solving 4 pseudoranges for x, y, z, b recovers the user and the clock offset
X = np.array([0.0, 0.0, 6000.0, 0.0])
for _ in range(20):
    d = np.linalg.norm(S - X[:3], axis=1)
    res = rho - (d + X[3])
    J = np.hstack([-(S - X[:3]) / d[:, None], np.ones((4, 1))])
    X += np.linalg.lstsq(J, res, rcond=None)[0]
check("C4d 4 pseudoranges -> x, y, z and clock offset (all spheres shrink by the same amount)",
      np.linalg.norm(X[:3] - user) < 1e-6 and abs(X[3] - bias_km) < 1e-9,
      f"offset {X[3] / (c / 1e3) * 1e6:.3f} us")

sys.exit(0 if ok else 1)
