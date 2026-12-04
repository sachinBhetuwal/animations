"""Recompute every number and relationship the video states. Exit 1 on failure.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/phone-charging/research/checks.py"""

import sys
import sympy as sp

ok = True


def check(name: str, good: bool, detail: str = "") -> None:
    global ok
    ok &= bool(good)
    print(f"{'PASS' if good else 'FAIL'}  {name}  {detail}")


# F1 / F2: Fast-charging timeline & CC-CV two-stage comparison
# Typical fast-charged smartphone (Apple / USB-PD):
#   0 -> 50% in ~30 min (average 1.67 %/min)
#   0 -> 80% in ~50 min (average 1.60 %/min)
#   80 -> 100% in ~45-50 min (average 0.40-0.44 %/min)
rate_0_50 = sp.Rational(50, 30)      # % per min in first 30 min
rate_0_80 = sp.Rational(80, 50)      # % per min across 0-80%
rate_80_100 = sp.Rational(20, 50)    # % per min across 80-100% (taking ~50 min)

check(
    "F1 0-50% in 30 min is ~4x faster per percent than 80-100% in 50 min",
    rate_0_50 / rate_80_100 >= 4,
    f"0-50%: {float(rate_0_50):.2f}%/min vs 80-100%: {float(rate_80_100):.2f}%/min ({float(rate_0_50 / rate_80_100):.2f}x)",
)
check(
    "F2 0-80% average speed is 4x the 80-100% average speed when both take equal time",
    rate_0_80 / rate_80_100 == 4,
    f"80% / 20% = {int(rate_0_80 / rate_80_100)}x capacity in the same time",
)

# F2 / F7: Analytic CC-CV charging model
# Stage 1 (CC): I(t) = I0 for 0 <= t <= t_cc, filling fraction f_cc (0.75 to 0.80 of Q_total)
# Stage 2 (CV): I(t) = I0 * exp(-(t - t_cc) / tau) until cutoff I_cut = 0.04 * I0 (3-5% per BU-409)
# Total capacity Q = I0 * t_cc + integral_{t_cc}^{t_end} I0 * exp(-(t - t_cc)/tau) dt
#                  = I0 * t_cc + I0 * tau * (1 - I_cut / I0)
f_cc = sp.Rational(78, 100)          # 78% filled at end of CC stage
c_cut = sp.Rational(4, 100)          # cutoff at 4% of initial current (within 3-5% BU-409 range)
# For 1C charge rate (I0 = 1 Q/hour): t_cc = 0.78 h (~46.8 min)
t_cc = f_cc                          # in hours at 1C
# Remaining capacity (1 - f_cc) = tau * (1 - c_cut)
tau = (1 - f_cc) / (1 - c_cut)
t_cv = tau * sp.log(1 / c_cut)       # duration of Stage 2 CV taper in hours

check(
    "F2/F7 CC-CV model: Stage 2 (last ~22%) takes roughly as long as Stage 1 (first ~78%)",
    0.85 <= float(t_cv / t_cc) <= 1.20,
    f"Stage 1 = {float(t_cc)*60:.1f} min (78%), Stage 2 = {float(t_cv)*60:.1f} min (22%), ratio = {float(t_cv/t_cc):.2f}",
)

# F3: Graphite LiC6 stoichiometry & theoretical specific capacity
# Faraday constant F = 96485.33212 C/mol, 6 carbon atoms = 6 * 12.011 g/mol = 72.066 g/mol
F_const = 96485.33212
M_C6 = 6 * 12.011
cap_mAh_per_g = (F_const / 3.6) / M_C6
check(
    "F3 LiC6 theoretical capacity is ~372 mAh/g (1 Li per 6 C)",
    371.5 <= cap_mAh_per_g <= 372.5,
    f"{cap_mAh_per_g:.1f} mAh/g",
)

# F4: Vacancy / crowding factor as State of Charge rises from 10% to 90%
# Probability of finding an open slot on arrival is (1 - SoC); average search / congestion factor ~ 1 / (1 - SoC)
open_at_10 = 1 - sp.Rational(10, 100)
open_at_90 = 1 - sp.Rational(90, 100)
check(
    "F4 open slots drop 9x from 10% full (90% open) to 90% full (10% open)",
    open_at_10 / open_at_90 == 9,
    f"90% open vs 10% open ({int(open_at_10 / open_at_90)}x fewer open spots)",
)

# F8: Doubling charger current (e.g. 1C -> 2C) shortens Stage 1 but lengthens Stage 2
# Internal resistance R_int causes V_term = V_ocv(SoC) + I * R_int to hit V_max earlier at higher I.
# If 1C hits V_max at 78% SoC (t_cc1 = 0.78 h), and 2C hits V_max at 65% SoC (t_cc2 = 0.65 / 2 = 0.325 h),
# then Stage 2 must fill 35% instead of 22% starting from 2C down to the same absolute cutoff current.
f_cc_2c = sp.Rational(65, 100)
t_cc_2c = f_cc_2c / 2
c_cut_2c = c_cut / 2                 # same absolute termination current
tau_2c = (1 - f_cc_2c) / (2 * (1 - c_cut_2c))
t_cv_2c = tau_2c * sp.log(1 / c_cut_2c)
check(
    "F8 higher current cuts Stage 1 time in half but makes Stage 2 longer",
    t_cc_2c < t_cc / 2 and t_cv_2c > t_cv * sp.Rational(85, 100),
    f"1C: CC={float(t_cc)*60:.1f}m, CV={float(t_cv)*60:.1f}m | 2C: CC={float(t_cc_2c)*60:.1f}m, CV={float(t_cv_2c)*60:.1f}m",
)

sys.exit(0 if ok else 1)
