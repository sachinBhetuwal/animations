r"""Numeric and symbolic checks for every number or equation the video states.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/research/checks.py  (exit 1 on failure)"""

import sys

import sympy as sp

T = sp.Symbol("T", positive=True)
ok = True


def check(name: str, cond: bool) -> None:
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


# Classic network parameters: 4,000 drivers
N = 4000
t_var = T / 100
t_const = 45

# F2: Without A->B shortcut, symmetric split T1 = T2 = N/2 = 2000
t_before = sp.simplify(t_var.subs(T, N // 2) + t_const)
check("F2 before shortcut (2000 each): 2000/100 + 45 == 65 min", t_before == 65)

# F2b: Verify symmetric split is Nash equilibrium without shortcut
# If one route has x drivers and the other has 4000-x, equal at x = 2000
x = sp.Symbol("x", nonnegative=True)
eq_before = sp.solve((x / 100 + 45) - ((N - x) / 100 + 45), x)
check("F2b unique equilibrium without shortcut is x == 2000", eq_before == [2000])

# F2c: the bridge time the video states for half the cars, and twice the cars = twice the time
check("F2c a bridge with half the cars: 2000/100 == 20 min", t_var.subs(T, N // 2) == 20)
check("F2c twice the cars, twice the bridge time", sp.simplify(t_var.subs(T, 2 * T) - 2 * t_var) == 0)

# F3: With 0-min A->B shortcut, max time on Start->A or B->End is 4000/100 = 40 < 45
t_max_var = t_var.subs(T, N)
check("F3 max variable leg (4000/100 == 40) < constant leg (45)", t_max_var == 40 and t_max_var < t_const)

# F3b: Total time when all 4,000 take Start->A->B->End is 40 + 0 + 40 = 80 min (15 min worse)
t_after = t_max_var + 0 + t_max_var
check("F3b after shortcut: 40 + 40 == 80 min (15 min slower)", t_after == 80 and t_after - t_before == 15)

# F4: at the all-shortcut equilibrium a lone driver who goes back crosses one bridge that still
# carries all 4,000 cars (theirs included) and one constant road: 85 > 80
t_defect = t_max_var + t_const
check("F4 a driver going back takes 40 + 45 == 85 min > 80", t_defect == 85 and t_defect > t_after)

# F7: cars on each congested leg (bridge): half without the shortcut, all of them with it
load_before, load_after = N // 2, N
check("F7 each bridge carries twice the cars with the shortcut (2000 -> 4000)", load_after == 2 * load_before)

sys.exit(0 if ok else 1)
