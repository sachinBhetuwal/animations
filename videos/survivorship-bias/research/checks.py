"""Numeric checks for every number the video may state (Wald, CNA CRC 432, Part V, pp. 62-65).
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/survivorship-bias/research/checks.py
(exit 1 on failure)"""

import sys

import sympy as sp

ok = True


def check(name: str, good: bool) -> None:
    global ok
    ok &= bool(good)
    print(f"{'PASS' if good else 'FAIL'}  {name}")


# Inputs as printed in the memo (hypothetical data)
N, back = 400, 359
returned_by_hits = {0: 240, 1: 68, 2: 29, 3: 12, 4: 10}
area = {"engines": 35, "fuselage": 45, "fuel": 20, "other": 30}  # sq ft
hits = {"engines": 39, "fuselage": 78, "fuel": 31, "other": 54}  # on survivors
printed_down = {"engines": 0.39, "fuselage": 0.05, "fuel": 0.15, "other": 0.02}

check("F4 400 sent, 359 back, so 41 lost", sum(returned_by_hits.values()) == back and N - back == 41)

total = sum(n * k for n, k in returned_by_hits.items())
check("F5 survivors carry 202 hits (by count and by part)", total == 202 == sum(hits.values()))

gamma = {p: sp.Rational(a, sum(area.values())) for p, a in area.items()}
delta = {p: sp.Rational(h, total) for p, h in hits.items()}
check("F6 engines: 26.9% of area, 19.3% of hits",
      round(float(gamma["engines"]), 3) == 0.269 and round(float(delta["engines"]), 3) == 0.193)

expected = float(gamma["engines"] * total)
check("F7 equal danger would put about 54 hits on engines (39 seen)", round(expected) == 54)

# Single-hit survival q0 (memo eq. 84): sum a_i / q^i = 1 - a_0
q = sp.symbols("q", positive=True)
poly = sum(sp.Rational(returned_by_hits[i], N) / q**i for i in range(1, 5)) - (1 - sp.Rational(240, N))
q0 = float(sp.nsolve(poly, q, 0.85))
check(f"F8a overall survival per hit q0 = {q0:.4f}, about 0.85", abs(q0 - 0.85) < 0.005)

# Part survival q_i = (delta_i / gamma_i) * q0. The memo rounds q0 to .850 first.
down = {p: 1 - float(delta[p] / gamma[p]) * 0.850 for p in area}
check("F8b downed per hit, memo rounding: .39 / .05 / .15 / .02",
      all(round(down[p], 2) == printed_down[p] for p in area))
full = {p: 1 - float(delta[p] / gamma[p]) * q0 for p in area}
check("F8c unrounded agrees within 0.01 and keeps the ranking",
      all(abs(full[p] - printed_down[p]) < 0.011 for p in area)
      and sorted(area, key=full.get) == sorted(area, key=printed_down.get))
check("F8d 'about 2 in 5' and 'about 1 in 20' are fair",
      abs(full["engines"] - 0.4) < 0.02 and abs(full["fuselage"] - 0.05) < 0.01)

# F9 (our derivation) share of lost planes whose fatal hit was on an engine:
# gamma_e (1 - q_e) / (1 - q0)
share = float(gamma["engines"]) * full["engines"] / (1 - q0)
check(f"F9 share of lost planes downed by an engine hit = {share:.3f}, about 7 in 10",
      0.65 < share < 0.75)

check("F10 raw counts: fuel system (31) has fewer hits than engines (39)",
      hits["fuel"] < hits["engines"] == 39)

sys.exit(0 if ok else 1)
