r"""Checks for every physical claim in plane-upside-down (thin-airfoil and momentum models).
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/plane-upside-down/research/checks.py  (exit 1 on failure)"""

import sys
import sympy as sp

ok = True


def check(name: str, cond) -> None:
    global ok
    cond = bool(cond)
    ok &= cond
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


a = sp.symbols("alpha", real=True)
deg = sp.pi / 180
# Thin-airfoil theory: Cl = 2*pi*(alpha - alpha0). Cambered wing upright: alpha0 = -3 deg (lifts at zero angle).
alpha0 = -3 * deg
cl_up = lambda al: 2 * sp.pi * (al - alpha0)
cl_flip = lambda al: 2 * sp.pi * (al + alpha0)   # flipped camber: zero-lift angle becomes +3 deg

# F2: flipped cambered wing held level (alpha = 0) pushes down.
check("F2 flipped curved wing at 0 deg gives negative lift", float(cl_flip(0)) < 0)

# F3: lift L = Cl * rho * V^2 / 2 * A. Fixed flipped attitude: doubling speed makes the downward push 4x.
rho, A, V = sp.symbols("rho A V", positive=True)
L = lambda cl, v: cl * rho * v**2 / 2 * A
check("F3 flipped level wing: 2x speed -> 4x downward push", sp.simplify(L(cl_flip(0), 2 * V) / L(cl_flip(0), V)) == 4
      and float(cl_flip(0)) < 0)

# F4: tilting the flipped wing into the air restores lift; it needs more tilt than the upright wing
# for the same Cl (here Cl = 0.5): alpha_flip - alpha_up = 2*|alpha0| = 6 deg.
need_up = sp.solve(sp.Eq(cl_up(a), sp.Rational(1, 2)), a)[0]
need_flip = sp.solve(sp.Eq(cl_flip(a), sp.Rational(1, 2)), a)[0]
check("F4 flipped curved wing lifts once tilted (Cl=0.5 at ~7.6 deg)", float(need_flip / deg) > 0)
check("F4 flipped curved wing needs 6 deg more tilt than upright", abs(float((need_flip - need_up) / deg) - 6) < 1e-9)

# F5: symmetric wing (alpha0 = 0) gives the same lift either way up at the same tilt.
cl_sym = lambda al: 2 * sp.pi * al
check("F5 symmetric wing: same lift either way up", sp.simplify(cl_sym(5 * deg) - (-cl_sym(-5 * deg))) == 0)

# F7: for Cl = 0.5 the top air must be ~22% faster than the free stream (Bernoulli, flat bottom ~U),
# far more than a ~2% longer top path: the top puff arrives first.
v_ratio = float(sp.sqrt(1 + sp.Rational(1, 2)))
check("F7 Cl=0.5 needs ~22% faster top air >> 2% path difference", v_ratio > 1.20)

# F9: flat plate (no camber) tilted 5 deg: Cl ~ 0.55.
check("F9 flat wing tilted 5 deg lifts (Cl > 0.5)", float(cl_sym(5 * deg)) > 0.5)

# F10: lift = mass flow x downwash speed. 1,000 kg plane, 3 m/s downwash -> ~3,270 kg of air per second.
m_dot = 1000 * 9.81 / 3
check(f"F10 1-tonne plane at 3 m/s downwash throws {m_dot:,.0f} kg/s (~3 tonnes)", 3000 < m_dot < 3500)

sys.exit(0 if ok else 1)
