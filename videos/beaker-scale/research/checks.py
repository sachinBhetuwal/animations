"""Checks for every number or equation behind the beaker-scale video.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/beaker-scale/research/checks.py  (exit 1 on failure)"""

import math
import sys

import sympy as sp

ok = True


def check(name: str, good: bool, extra: str = "") -> None:
    global ok
    ok &= bool(good)
    print(f"{'PASS' if good else 'FAIL'}  {name}{'  ' + extra if extra else ''}")


def zero(expr) -> bool:
    return sp.simplify(expr) == 0


# water mass M, water density rho, g, glass inner area A, ball volume V, masses of ping-pong (m) and hung ball (ms)
M, rho, g, A, V, m, ms = sp.symbols("M rho g A V m ms", positive=True)

h = (M / rho + V) / A            # both glasses: same water, same submerged volume -> same level
bottom = rho * g * h * A         # pressure force on a flat bottom (straight sides)
tether = rho * V * g - m * g     # thread tension: buoyancy minus the ping-pong ball's weight (pulls the bottom UP)

left_inside = bottom - tether            # forces inside: pressure down, thread up
left_system = (M + m) * g                # whole-system weight (all other forces internal)
right_inside = bottom                    # nothing else touches the right glass
right_system = M * g + rho * V * g       # glass contents + reaction to buoyancy (Newton's third law)

check("F4 left: bottom pressure - thread == weight of water + ball", zero(left_inside - left_system))
check("F3 right: bottom pressure == water weight + weight of displaced water", zero(right_inside - right_system))
check("F1 right - left == weight of displaced water - weight of ping-pong ball",
      zero((right_system - left_system) - (rho * V - m) * g))
check("F6 hung ball's own mass does not appear in either reading",
      ms not in right_system.free_symbols and ms not in left_system.free_symbols)

# thread cut, ball floating at rest: it displaces its own mass m
h_float = (M / rho + m / rho) / A
check("F9 thread cut, at rest: left reading unchanged", zero(rho * g * h_float * A - left_system))

# numbers (d = 40 mm table-tennis ball)
d = 4.0                          # cm
vol = math.pi * d**3 / 6         # cm^3
water = vol * 1.00               # g (water 1.00 g/cm^3)
pp = 2.7                         # g
steel = vol * 7.85               # g
check("F8a ball volume 33.5 cm^3 (a ball of water ~34 g)", abs(vol - 33.51) < 0.05, f"{vol:.2f} cm^3, {water:.1f} g")
check("F8b solid 40 mm steel ball ~263 g", abs(steel - 263) < 3, f"{steel:.0f} g")
check("F8c steel / ping-pong 'almost a hundred times'", 90 < steel / pp < 100, f"{steel / pp:.1f}x")
check("F1n right side heavier by ~31 g with real ball masses", abs((water - pp) - 30.8) < 0.3, f"{water - pp:.1f} g")

# worked glass: 500 g of water, inner diameter 10 cm
area = math.pi * 5.0**2
level = (500 + vol) / area
check("F5 worked glass: same level both sides, left = 502.7 g, right = 533.5 g",
      abs((level * area - (water - pp)) - 502.7) < 0.1 and abs(level * area - 533.5) < 0.1,
      f"level {level:.2f} cm, L {level * area - (water - pp):.1f} g, R {level * area:.1f} g")

sys.exit(0 if ok else 1)
