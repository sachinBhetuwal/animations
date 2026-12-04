"""Recompute every number the video states. Exit 1 on failure.
Run: ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/research/checks.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sim  # noqa: E402

ok = True


def check(name: str, good: bool, detail: str = "") -> None:
    global ok
    ok &= bool(good)
    print(f"{'PASS' if good else 'FAIL'}  {name}  {detail}")


def s(mmss: str) -> int:
    m, sec = mmss.split(":")
    return int(m) * 60 + int(sec)


# F1 / F2: Steffen & Hotchkiss 2012 measured times
t = {k: s(v) for k, v in {"blocks": "6:54", "b2f": "6:11", "random": "4:44",
                          "wilma": "4:13", "steffen": "3:36"}.items()}
check("F1 ranking blocks > b2f > random > wilma > steffen",
      t["blocks"] > t["b2f"] > t["random"] > t["wilma"] > t["steffen"])
check("F2 random beats blocks by 130 s (over two minutes)", t["blocks"] - t["random"] == 130,
      f"{t['blocks'] - t['random']} s")
check("F2 random beats strict b2f by 87 s", t["b2f"] - t["random"] == 87)
check("F2 Steffen almost 2x faster than blocks", 1.8 < t["blocks"] / t["steffen"] < 2.0,
      f"{t['blocks'] / t['steffen']:.2f}x")

# F3 / F7: Steffen 2008 simulation (Fig. 5 counts)
c = {"optimal": 1312, "wilma": 2750, "random": 2846, "blocks": 4727, "b2f": 6276, "f2b": 6373}
check("F3 strict b2f second worst", sorted(c, key=c.get)[-2] == "b2f")
check("F3 random faster than b2f", c["random"] < c["b2f"], f"{c['b2f'] / c['random']:.2f}x")
check("F7 optimal nearly 5x faster than worst", 4.5 < c["f2b"] / c["optimal"] < 5,
      f"{c['f2b'] / c['optimal']:.2f}x")
check("F7 optimal more than 2x faster than random", c["random"] / c["optimal"] > 2,
      f"{c['random'] / c['optimal']:.2f}x")

# F5: ~5 s per aisle blockage (71 blockages in ~360 s)
check("F5 ~5 s per blockage", 4.5 < 360 / 71 < 5.5, f"{360 / 71:.1f} s")

# F8: MythBusters
m = {"b2f": s("24:29"), "random": s("17:15"), "open": s("14:07"), "wilma": s("14:55")}
check("F8 b2f slowest, open seating fastest",
      max(m, key=m.get) == "b2f" and min(m, key=m.get) == "open")

# F13: our animation model gives the same ranking
r = sim.run(trials=100)
order = sorted(r, key=r.get, reverse=True)
want = ["front-to-back", "back-to-front (5 zones)", "random (assigned seats)",
        "window-middle-aisle", "Steffen"]
check("F13 sim ranking matches literature", order == want,
      ", ".join(f"{k.split(' ')[0]} {v:.0f}" for k, v in r.items()))

sys.exit(0 if ok else 1)
