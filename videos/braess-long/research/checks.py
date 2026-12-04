r"""Numeric and symbolic checks for every number or equation the video states.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/research/checks.py  (exit 1 on failure)"""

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


# ── long-form additions ─────────────────────────────────────────────────────────────
# F8: social optimum WITH the shortcut open: a drivers on each outer route, s on the shortcut
a, s = sp.symbols("a s", nonnegative=True)
load = (a + s) / 100                       # bridge time (each bridge carries a + s)
total = 2 * a * (load + 45) + s * (2 * load)
sol = sp.solve([sp.diff(total.subs(a, (N - s) / 2), s)], [s], dict=True)
s_opt = sol[0][s]
a_opt = (N - s_opt) / 2
avg_opt = sp.nsimplify(total.subs({a: a_opt, s: s_opt}) / N)
check(f"F8 optimum with shortcut: s={s_opt}, a={a_opt}, average {float(avg_opt):.2f} min (< 65, ~64.7)",
      s_opt == 500 and a_opt == 1750 and abs(float(avg_opt) - 64.6875) < 1e-9)

# F9: price of anarchy: 80 / 65 ~ 1.23 here; Pigou example reaches the 4/3 bound for linear delays
check("F9 80/65 ~ 1.23 (about 23% worse) and below 4/3", abs(80 / 65 - 1.2308) < 1e-3 and 80 / 65 < sp.Rational(4, 3))
xx = sp.Symbol("xx", nonnegative=True)
cost = xx * xx + (1 - xx) * 1               # share xx on the x-road, rest on the 1-road
xo = sp.solve(sp.diff(cost, xx), xx)[0]
check("F9 Pigou: equilibrium 1 vs optimum 3/4 -> 4/3", xo == sp.Rational(1, 2) and sp.Rational(1) / cost.subs(xx, xo) == sp.Rational(4, 3))

# F10: Cohen & Horowitz springs (k = 1, zero natural length, weight 1/2, link 3/8, safety strings 1)
W, k, L0, Ls, Ll = sp.Rational(1, 2), 1, 0, sp.Rational(3, 8), 1
X_before = 2 * (L0 + W / k) + Ls
X_after = Ll + L0 + W / (2 * k)
slack_ok = Ll > L0 + Ls + W / k
check(f"F10 springs: before {X_before}, after {X_after}, rises {X_before - X_after} m (1/8)",
      slack_ok and X_before == sp.Rational(11, 8) and X_after == sp.Rational(5, 4) and X_before - X_after == sp.Rational(1, 8))
# animation units suggested: L0 1.0, W/k 1.2, link 0.3, safety 2.6 -> 4.7 to 4.2 (rise 0.5)
Wk, L0a, Lsa, Lla = 1.2, 1.0, 0.3, 2.6
Xb, Xa = 2 * (L0a + Wk) + Lsa, Lla + L0a + Wk / 2
check(f"F10b scene springs: {Xb:.1f} -> {Xa:.1f}, rise {Xb - Xa:.1f}, safety slack before",
      abs(Xb - 4.7) < 1e-9 and abs(Xa - 4.2) < 1e-9 and Lla > L0a + Lsa + Wk)

# F13: the first driver to try the shortcut (others still split 2000 / 2000): ~20 + 0 + ~20 = ~40 vs 65, saves ~25
first = t_var.subs(T, N // 2) + 0 + t_var.subs(T, N // 2 + 1)
check(f"F13 first driver on the shortcut: {float(first):.2f} min (about 40, saves about 25)", abs(float(first) - 40) < 0.05 and 65 - round(float(first)) == 25)
# F13b: while some still use the long roads, the shortcut way beats either old way for each driver (bridge <= 40 < 45)
check("F13b each switch is right for that driver: any bridge (<= 40) beats a long road (45)", t_var.subs(T, N) < t_const)

# F10c: the 3D workshop rig (world/workshop.py, 2026-11-29): linear springs, length = rest + stretch x load
# share; before: series (each spring carries all), after: two equal parallel paths (each carries half);
# safety strings slack before, exactly taut after; load paths vertical (x fixed), so drop = sum of lengths.
R0, S0, SH, SF, HK = 0.3, 1.6, 0.3, 2.4, 5.0
wb, wa = HK - 2 * (R0 + S0) - SH, HK - (R0 + S0 / 2) - SF
slack_green = (HK - (R0 + S0)) - wb  # bottom of spring 1 to the weight, before
slack_red = HK - ((HK - (R0 + S0)) - SH)  # hook to the top of spring 2, before
check(f"F10c workshop rig: weight top {wb:.1f} -> {wa:.1f} (rises {wa - wb:.1f}); safety strings slack before ({slack_red:.1f}, {slack_green:.1f} < {SF})",
      wa > wb and slack_red < SF and slack_green < SF and abs((HK - (R0 + S0 / 2)) - wa - SF) < 1e-9)

sys.exit(0 if ok else 1)
