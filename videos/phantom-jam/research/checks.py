r"""Numeric checks for every number the video may state.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/research/checks.py  (exit 1 on failure)"""

import math
import sys

ok = True


def check(name: str, cond: bool) -> None:
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}")


def kmh(m_per_s: float) -> float:
    return m_per_s * 3.6


# F1: 2008 ring, 22 cars on 230 m -> about 10.5 m of road per car; 30 km/h lap ~28 s
per_car_08 = 230 / 22
check(f"F1 2008 ring: 230 m / 22 cars = {per_car_08:.2f} m per car (~10.5)", abs(per_car_08 - 10.45) < 0.01)
lap_08 = 230 / (30 / 3.6)
check(f"F1 one lap at 30 km/h takes {lap_08:.1f} s (under half a minute)", lap_08 < 30)

# F2: 2013 ring is 314 m round = a 50 m radius circle
circ = 2 * math.pi * 50
check(f"F2 50 m radius -> {circ:.1f} m circumference (~314)", abs(circ - 314) < 0.5)
# critical density between N=25 (0.080 /m) and N=28 (0.089 /m)
d25, d28 = 25 / 314, 28 / 314
check(f"F2 density 25 cars = {d25:.4f}/m (~0.08), 28 cars = {d28:.4f}/m (~0.09)",
      round(d25, 2) == 0.08 and round(d28, 2) == 0.09)

# F3: road and gap per car, 25 vs 30 cars, car length 3.885 m
car = 3.885
road25, road30 = 314 / 25, 314 / 30
gap25, gap30 = road25 - car, road30 - car
check(f"F3 25 cars: {road25:.2f} m road per car, gap {gap25:.2f} m (say 12.6 / 8.7)",
      round(road25, 1) == 12.6 and round(gap25, 1) == 8.7)
check(f"F3 30 cars: {road30:.2f} m road per car, gap {gap30:.2f} m (say 10.5 / 6.6)",
      round(road30, 1) == 10.5 and round(gap30, 1) == 6.6)
lost = gap25 - gap30
check(f"F3 five more cars take {lost:.2f} m from each gap (say 'about 2 m')", 1.9 < lost < 2.2)
check(f"F3 gap shrinks by {100 * lost / gap25:.0f}% (about a quarter)", 0.2 < lost / gap25 < 0.3)

# F4/F5: a jam moving back at 20 km/h vs highway 15 km/h; 15 km/h ~ 9.3 mph ("about 10 mph")
check(f"F5 15 km/h = {15 / 1.609344:.1f} mph, 20 km/h = {20 / 1.609344:.1f} mph ('about 10 mph')",
      9 < 15 / 1.609344 < 13.0 and 20 / 1.609344 < 13)

# F6: Kerner-Rehborn: 13.1 km in ~50 min -> implied speed is in the 15-20 km/h band
v_kr = 13.1 / (50 / 60)
check(f"F6 13.1 km in 50 min = {v_kr:.1f} km/h (consistent with F5's 15-20)", 14 < v_kr < 20)

# Angle C toy: jam born 30 min ago, wave at 15 km/h; culprit drove on at 100 km/h
born_min = 30
check(f"C the jam has crawled back {15 * born_min / 60:.1f} km from where it was born",
      15 * born_min / 60 == 7.5)
check(f"C culprit has driven {100 * born_min / 60:.0f} km since (at 100 km/h)", 100 * born_min / 60 == 50)

# F7: highway tipping point 25 cars/km per lane = one car every 40 m;
# 3x the speed needs ~3x the headway: 0.085/m / 3 ~ 0.028/m ~ 25-30 per km
check("F7 25 cars per km = one car every 40 m", 1000 / 25 == 40)
scaled = 0.085 / 3 * 1000
check(f"F7 ring critical 0.08-0.09/m scaled by 40->120 km/h = {scaled:.0f} cars/km (~25)", 25 <= scaled <= 30)

# F11: Gunter: 6 mph lead slowdown amplified to 25 mph; ~4x
amp = 25 / 6
check(f"F11 6 mph -> 25 mph is x{amp:.1f} (say 'four times bigger')", 4 <= amp < 4.5)
check(f"F11 25 mph = {25 * 1.609344:.0f} km/h, 6 mph = {6 * 1.609344:.0f} km/h", round(25 * 1.609344) == 40)

# F15: 314 m vs an American football field (100 yards = 91.44 m)
fields = 314 / 91.44
check(f"F15 314 m = {fields:.1f} football fields ('about three' is a slight understatement)", 3 <= fields < 3.6)

# F16: 2.09 m lost is about half of a 3.885 m car
half = (314 / 25 - 314 / 30) / 3.885
check(f"F16 2 m lost = {half:.2f} of a car length ('about half a car')", 0.45 <= half <= 0.6)

sys.exit(0 if ok else 1)
