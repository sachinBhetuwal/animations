r"""Numeric checks for every number the video states (modern values; Newton's own in comments).
Run: .venv\Scripts\python.exe videos\newton-moon\research\checks.py  (exit 1 on failure)"""

import math
import sys

ok = True


def check(name: str, value: float, target: float, rtol: float) -> None:
    global ok
    good = abs(value - target) <= rtol * abs(target)
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}: {value:.6g} vs {target:.6g} (rtol {rtol})")


g = 9.80665                 # m/s^2, standard gravity
R_E = 6.371e6               # m, mean Earth radius
d_moon = 3.844e8            # m, mean Earth-Moon distance (centre to centre)
T_sid = 27.321661 * 86400   # s, sidereal month

# M1 the Moon is about 60 Earth radii away
ratio = d_moon / R_E
check("M1 d_moon / R_earth ~ 60", ratio, 60, 0.02)

# M2 inverse square: 60^2 = 3600 times weaker
check("M2 60^2 == 3600", 60**2, 3600, 0)

# M3a the apple falls ~4.9 m in its first second: s = g t^2 / 2
s_apple = g * 1**2 / 2
check("M3a apple falls 4.9 m in 1 s", s_apple, 4.9, 0.01)

# M3b the Moon's actual centripetal acceleration from its orbit: a = 4 pi^2 d / T^2
a_moon = 4 * math.pi**2 * d_moon / T_sid**2
# ...and the inverse-square prediction g / (d/R)^2 agree within ~1% (the "moon test")
a_pred = g / ratio**2
check("M3b orbit a_moon ~ g/(d/R)^2 (moon test)", a_moon, a_pred, 0.02)
print(f"      a_moon = {a_moon*1000:.3f} mm/s^2, predicted = {a_pred*1000:.3f} mm/s^2")

# M3c the Moon falls ~1.4 mm in one second (off the straight line)
s_moon_1s = a_moon * 1**2 / 2
check("M3c moon falls ~1.4 mm in 1 s", s_moon_1s * 1000, 1.36, 0.03)

# M3d in one minute the Moon falls about what the apple falls in one second
s_moon_60s = a_moon * 60**2 / 2
check("M3d moon in 60 s ~ apple in 1 s (4.9 m)", s_moon_60s, s_apple, 0.03)

# M3e the same fall from geometry alone: drop below the tangent after 1 s, d(1 - cos(w t))
w = 2 * math.pi / T_sid
drop = d_moon * (1 - math.cos(w * 1))
check("M3e geometric drop in 1 s == a t^2/2", drop, s_moon_1s, 1e-4)  # 1 - cos loses digits in float64

# M4 the Moon's sideways speed ~1 km/s, which is why it keeps missing
v_moon = 2 * math.pi * d_moon / T_sid
check("M4 orbital speed ~1.02 km/s", v_moon, 1022, 0.01)

# M6 cannonball: low-orbit speed sqrt(g R) ~ 7.9 km/s
v_orbit = math.sqrt(g * R_E)
check("M6 circular speed at the surface ~7.9 km/s", v_orbit, 7900, 0.01)

sys.exit(0 if ok else 1)
