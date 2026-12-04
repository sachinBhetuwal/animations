"""Recompute every number the video may say. Exit 1 on any failure (run by `vid qa`)."""

import sys

ok = True


def check(name, passed, detail):
    global ok
    ok &= bool(passed)
    print(f"{'PASS' if passed else 'FAIL'}  {name}  {detail}")


round_trip = 2 * 384_400 / 299_792.458
check("F2", abs(round_trip - 2.5) < 0.1, f"laser there and back: {round_trip:.2f} s (said: about 2.5 s)")

nail_cm = 3.5 * 12 / 10
check("F4", 0.8 < 3.83 / nail_cm < 1.2, f"nails {nail_cm:.1f} cm/yr against Moon 3.8 cm/yr")

moved = 3.83 * (2026 - 1969) / 100
check("F5", 1.9 < moved < 2.4, f"moved since 1969: {moved:.2f} m (said: about 2 m)")

check("F16", 25 < 27.322 < 31, "orbit 27.3 days (said: about a month)")

sys.exit(0 if ok else 1)
