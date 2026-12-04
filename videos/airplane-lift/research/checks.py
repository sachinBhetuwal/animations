r"""Numeric and symbolic checks for every quantitative/physical claim in airplane-lift.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/airplane-lift/research/checks.py  (exit 1 on failure)"""

import sys
import sympy as sp

ok = True


def check_eq(name: str, expr: sp.Expr) -> None:
    global ok
    good = sp.simplify(expr) == 0
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}")


def check_bool(name: str, cond: bool) -> None:
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


rho, U, c, alpha, alpha0 = sp.symbols("rho U c alpha alpha0", real=True, positive=True)

# F1a: Kutta-Joukowski lift per unit span L' = rho * U * Gamma.
# If equal transit held over equal top/bottom paths, circulation Gamma = integral(v_top - v_bot) ds = 0 -> zero lift.
Gamma = sp.Symbol("Gamma", real=True)
L_prime = rho * U * Gamma
check_eq("F1a zero circulation (equal transit on equal paths) implies zero lift", L_prime.subs(Gamma, 0))

# F1b: Even with a 2% longer top path (v_top/v_bot = 1.02), equal-transit Bernoulli Cp = 1 - (v_top/v_bot)^2
# gives |Delta Cp| ~ 0.04, more than 10x smaller than real cruising lift coefficients (0.4 to 1.5).
cp_equal_transit = (sp.Rational(102, 100) ** 2 - 1)
check_bool("F1b 2% equal-transit speed ratio yields tiny Cp (~0.04) << real Cl (0.5)", 0 < float(cp_equal_transit) < 0.05)

# F2: Thin airfoil theory for symmetric airfoil (alpha_0 = 0): Cl = 2 * pi * alpha.
# At alpha = 5 deg, Cl > 0.5 despite 0% path-length difference between top and bottom.
alpha_5deg = 5 * sp.pi / 180
cl_sym_5deg = float(2 * sp.pi * alpha_5deg)
check_bool("F2 symmetric airfoil at 5 deg AoA gives Cl ~ 0.55 > 0.5 with zero path difference", cl_sym_5deg > 0.5)

# F3: Inverted flight symmetry: reversing wing orientation and pitching to -5 deg (nose up relative to wind)
# produces equal magnitude upward lift |Cl(-alpha)| == |Cl(alpha)|.
cl_upright = 2 * sp.pi * alpha
cl_inverted = -2 * sp.pi * (-alpha)
check_eq("F3 inverted symmetric wing at matching AoA gives equal lift magnitude", cl_upright - cl_inverted)

# F4: Momentum flux (Newton 2nd/3rd law): Lift = m_dot * v_downwash.
# For a 1,000 kg light plane (L = 9,800 N) with v_downwash = 3 m/s, m_dot = 3,267 kg/s (> 3 metric tons/s).
mass_plane = sp.Integer(1000)
g = sp.Rational(98, 10)
v_down = sp.Integer(3)
m_dot = (mass_plane * g) / v_down
check_bool("F4 1-ton plane at 3 m/s downwash deflects > 3,000 kg/s (> 3 tons/s)", float(m_dot) > 3000)

# F5: Real Bernoulli-Newton consistency: for Cl = 0.5 and v_bot ~ U, (v_top/U)^2 - 1 = Cl -> v_top/U ~ 1.225
# (22.5% faster over top, far exceeding a ~2% geometric path difference, so top air arrives first).
v_ratio = float(sp.sqrt(1 + sp.Rational(1, 2)))
check_bool("F5 Cl=0.5 requires ~22% top speed excess >> 2% path difference (top air arrives first)", v_ratio > 1.20)

sys.exit(0 if ok else 1)
