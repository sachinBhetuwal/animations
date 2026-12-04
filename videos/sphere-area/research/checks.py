r"""Numeric and symbolic checks for every number or equation the video states.
Run: .venv\Scripts\python.exe videos\sphere-area\research\checks.py  (exit 1 on failure)"""

import sys

import sympy as sp

r, h, z, theta, a, b = sp.symbols("r h z theta a b", positive=True)
ok = True


def check(name: str, expr: sp.Expr) -> None:
    global ok
    good = sp.simplify(expr) == 0
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}")


# F1 sphere zone between heights a<b (|a|,|b|<=r): area = 2*pi*r*(b-a), the same as the can band
zone = sp.integrate(2 * sp.pi * sp.sqrt(r**2 - z**2) * r / sp.sqrt(r**2 - z**2), (z, a, b))
check("F1 zone(a,b) == can band 2*pi*r*(b-a)", zone - 2 * sp.pi * r * (b - a))

# F2 the cancellation: band at latitude theta has circumference 2*pi*r*cos(theta) (smaller by cos)
# and slant width dh/cos(theta) (wider by 1/cos); product = 2*pi*r*dh
circ = 2 * sp.pi * r * sp.cos(theta)
check("F2 cos(theta) * 1/cos(theta) cancels", circ * (h / sp.cos(theta)) - 2 * sp.pi * r * h)

# F3 whole sphere = can side: 2*pi*r * 2r = 4*pi*r^2
check("F3 2*pi*r*2r == 4*pi*r^2", 2 * sp.pi * r * 2 * r - 4 * sp.pi * r**2)

# F3b standard surface integral of the sphere
S = sp.integrate(sp.integrate(r**2 * sp.sin(theta), (theta, 0, sp.pi)), (sp.Symbol("phi"), 0, 2 * sp.pi))
check("F3b surface integral == 4*pi*r^2", S - 4 * sp.pi * r**2)

# F4 sphere area = 4 great circles (Prop. 33)
check("F4 4*pi*r^2 == 4 * (pi*r^2)", 4 * sp.pi * r**2 - 4 * (sp.pi * r**2))

# F6 the tomb ratios: sphere : cylinder = 2 : 3 in volume and in total surface
check("F6a volume 4/3 pi r^3 : pi r^2 2r = 2/3", (sp.Rational(4, 3) * sp.pi * r**3) / (sp.pi * r**2 * 2 * r) - sp.Rational(2, 3))
check("F6b area 4 pi r^2 : (2pi r 2r + 2 pi r^2) = 2/3", 4 * sp.pi * r**2 / (4 * sp.pi * r**2 + 2 * sp.pi * r**2) - sp.Rational(2, 3))

sys.exit(0 if ok else 1)
