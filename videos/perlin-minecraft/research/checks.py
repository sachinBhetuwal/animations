r"""Numeric and symbolic checks for every number or equation the video states.
Run: .venv\Scripts\python.exe videos\perlin-minecraft\research\checks.py  (exit 1 on failure)"""

import sys

import sympy as sp

t, u, v, n = sp.symbols("t u v n", real=True)
ok = True


def check(name: str, good: bool) -> None:
    global ok
    good = bool(good)
    ok &= good
    print(f"{'PASS' if good else 'FAIL'}  {name}")


def zero(expr) -> bool:
    return sp.simplify(expr) == 0


# P3 gradient noise is exactly 0 at every grid point, whatever the gradients are
fade = 6 * t**5 - 15 * t**4 + 10 * t**3
F = lambda s: fade.subs(t, s)
g0, g1 = sp.symbols("g0 g1", real=True)
n1 = (1 - F(u)) * g0 * u + F(u) * g1 * (u - 1)
check("P3a 1D noise(0) == 0 and noise(1) == 0 for any gradients", zero(n1.subs(u, 0)) and zero(n1.subs(u, 1)))

G = {c: sp.symbols(f"gx{c[0]}{c[1]} gy{c[0]}{c[1]}", real=True) for c in [(0, 0), (1, 0), (0, 1), (1, 1)]}
dot = {c: G[c][0] * (u - c[0]) + G[c][1] * (v - c[1]) for c in G}
lerp = lambda a, b, s: a + F(s) * (b - a)
n2 = lerp(lerp(dot[(0, 0)], dot[(1, 0)], u), lerp(dot[(0, 1)], dot[(1, 1)], u), v)
check("P3b 2D noise == 0 at all four cell corners", all(zero(n2.subs({u: a, v: b})) for a in (0, 1) for b in (0, 1)))

# P4 fade curves: old 3t^2-2t^3 has nonzero 2nd derivative at the ends, new 6t^5-15t^4+10t^3 has zero
old = 3 * t**2 - 2 * t**3
d = lambda f, k, at: sp.diff(f, t, k).subs(t, at)
check("P4a old fade: s(0)=0, s(1)=1, s'(0)=s'(1)=0", d(old, 0, 0) == 0 and d(old, 0, 1) == 1 and d(old, 1, 0) == 0 and d(old, 1, 1) == 0)
check("P4b old fade: s''(0)=6, s''(1)=-6 (the 2002 flaw)", d(old, 2, 0) == 6 and d(old, 2, 1) == -6)
check("P4c new fade: f(0)=0, f(1)=1, f'=f''=0 at both ends",
      d(fade, 0, 0) == 0 and d(fade, 0, 1) == 1 and all(d(fade, k, e) == 0 for k in (1, 2) for e in (0, 1)))
check("P4d Java form t^3(t(6t-15)+10) == 6t^5-15t^4+10t^3", zero(sp.expand(t**3 * (t * (t * 6 - 15) + 10)) - fade))
grads = {(a, b, 0) for a in (-1, 1) for b in (-1, 1)} | {(a, 0, b) for a in (-1, 1) for b in (-1, 1)} | {(0, a, b) for a in (-1, 1) for b in (-1, 1)}
check("P4e 12 gradients (cube edge midpoints), each of length sqrt(2)",
      len(grads) == 12 and all(x * x + y * y + z * z == 2 for x, y, z in grads))

# P6 octaves: amplitudes 1, 1/2, 1/4 ... sum to 2 - 2^(1-n) < 2
k = sp.symbols("k", integer=True, nonnegative=True)
S = sp.summation(sp.Rational(1, 2) ** k, (k, 0, n - 1))
check("P6a sum_{k<n} (1/2)^k == 2 - 2^(1-n)", zero(sp.simplify(S - (2 - 2 ** (1 - n)))))
check("P6b limit is 2 (never reached)", sp.limit(2 - 2 ** (1 - n), n, sp.oo) == 2)
check("P6c 8 octaves: 255/128", S.subs(n, 8) == sp.Rational(255, 128))

# P7 classic 2D range with unit gradients: max sqrt(1/2) at the cell centre (not 1)
c = sp.sqrt(2) / 4  # each corner: |offset| = sqrt(2)/2, unit gradient pointing at centre
check("P7 2D classic peak at cell centre == sqrt(2)/2 ~ 0.707", zero(4 * sp.Rational(1, 4) * 2 * c - sp.sqrt(2) / 2))

# M3 peaks-and-valleys fold: wiki form 1-|3|W|-2| == vanilla data form -3(||W|-2/3|-1/3)
w = sp.symbols("w", real=True)
pv_wiki = 1 - sp.Abs(3 * sp.Abs(w) - 2)
pv_data = -3 * (sp.Abs(sp.Abs(w) - sp.Rational(2, 3)) - sp.Rational(1, 3))
check("M3a PV fold: wiki formula == data-file formula (sampled on [-1,1])",
      all(sp.nsimplify(pv_wiki.subs(w, x) - pv_data.subs(w, x)) == 0 for x in [sp.Rational(i, 60) for i in range(-60, 61)]))
# (a subagent claimed valleys also at |W|=1: wrong, PV(1) = 0)
check("M3b PV peak (=1) at |W|=2/3, valley (=-1) only at W=0, PV(+-1)=0",
      pv_wiki.subs(w, sp.Rational(2, 3)) == 1 and pv_wiki.subs(w, 0) == -1
      and pv_wiki.subs(w, 1) == 0 and pv_wiki.subs(w, -1) == 0
      and all(pv_wiki.subs(w, sp.Rational(i, 300)) > -1 for i in range(-300, 301) if i != 0))

# M2 octave weights normalised: lowest of n octaves gets 2^(n-1)/(2^n-1); all n weights sum to 1
nn = 9
wts = [sp.Rational(2 ** (nn - 1 - i), 2**nn - 1) for i in range(nn)]
check("M2a 9 normalised octave weights halve each step and sum to 1", sum(wts) == 1 and all(wts[i + 1] * 2 == wts[i] for i in range(nn - 1)))
check("M2b NormalNoise second copy scale 337/331 ~ 1.0181", abs(sp.Rational(337, 331) - sp.Float("1.0181")) < sp.Float("0.0001"))

# M5 one density sample per 4 x 8 x 4 cell = 128 blocks
check("M5 cell 4*8*4 == 128 blocks", 4 * 8 * 4 == 128)

# M6 world height: Y -64 .. 319 inclusive = 384 blocks, 64 more at top and bottom than 0..255
check("M6 world 1.18+: 319-(-64)+1 == 384 == 256+64+64", 319 - (-64) + 1 == 384 == 256 + 64 + 64)

# M1 vertical gradient in depth: linear +1.5 at Y=-64 to -1.5 at Y=320, zero at Y=128
y = sp.symbols("y", real=True)
grad = sp.Rational(3, 2) - 3 * (y + 64) / 384
check("M1 Y-gradient +1.5 at -64, -1.5 at 320, crosses 0 at Y=128",
      grad.subs(y, -64) == sp.Rational(3, 2) and grad.subs(y, 320) == -sp.Rational(3, 2) and sp.solve(grad, y) == [128])

sys.exit(0 if ok else 1)
