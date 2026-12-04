"""Tiny single-aisle boarding model (the one the video's animation will run on).

Cabin: ROWS rows x 6 seats (A-C left, D-F right), one aisle cell per row, door in front of row 1.
Each tick a passenger moves one aisle cell forward if the cell ahead is free. At their row they
block the aisle for `stow` ticks (bag), plus `SEAT_PENALTY` ticks per already-seated person they
must pass on their side (seat interference). Then they sit and free the cell.

Not a claim about real minutes: used for ranking methods and for the picture.
"""

from __future__ import annotations

import random

ROWS = 30
SEAT_PENALTY = 3   # ticks per person who must stand up to let you in


def seats():
    return [(r, s) for r in range(1, ROWS + 1) for s in "ABCDEF"]


def depth(s: str) -> int:  # 0 = aisle seat, 2 = window
    return {"C": 0, "D": 0, "B": 1, "E": 1, "A": 2, "F": 2}[s]


def order_random(rng):
    q = seats()
    rng.shuffle(q)
    return q


def order_back_to_front(rng, zones: int = 5):
    q = []
    per = ROWS // zones
    for z in range(zones):
        hi = ROWS - z * per
        block = [p for p in seats() if hi - per < p[0] <= hi]
        rng.shuffle(block)
        q += block
    return q


def order_front_to_back(rng, zones: int = 5):
    return list(reversed(order_back_to_front(rng, zones)))


def order_wilma(rng):
    q = []
    for d in (2, 1, 0):
        group = [p for p in seats() if depth(p[1]) == d]
        rng.shuffle(group)
        q += group
    return q


def order_steffen(rng):
    """Window first, one side at a time, every other row, back to front (Steffen 2008)."""
    q = []
    for cols in (("F", "A"), ("E", "B"), ("D", "C")):
        for c in cols:
            for parity in (0, 1):
                q += [(r, c) for r in range(ROWS, 0, -1) if (ROWS - r) % 2 == parity]
    return q


def simulate(order, rng, stow_range=(4, 12)) -> int:
    """Return ticks until everyone is seated."""
    waiting = list(order)
    aisle = [None] * (ROWS + 1)          # aisle[i] = passenger dict at row i (0 = door cell)
    seated: set[tuple[int, str]] = set()
    t = 0
    done = 0
    n = len(order)
    while done < n:
        t += 1
        # process from the back so the queue advances in one tick
        for i in range(ROWS, -1, -1):
            p = aisle[i]
            if p is None:
                continue
            row, seat = p["seat"]
            if i == row:
                if p["left"] is None:
                    side = "ABC" if seat in "ABC" else "DEF"
                    blockers = sum(1 for s in side if (row, s) in seated and depth(s) < depth(seat))
                    p["left"] = rng.randint(*stow_range) + SEAT_PENALTY * blockers
                p["left"] -= 1
                if p["left"] <= 0:
                    seated.add(p["seat"])
                    aisle[i] = None
                    done += 1
            elif aisle[i + 1] is None:
                aisle[i + 1] = p
                aisle[i] = None
        if aisle[0] is None and waiting:
            aisle[0] = {"seat": waiting.pop(0), "left": None}
    return t


METHODS = {
    "front-to-back": order_front_to_back,
    "back-to-front (5 zones)": order_back_to_front,
    "random (assigned seats)": order_random,
    "window-middle-aisle": order_wilma,
    "Steffen": order_steffen,
}


def run(trials: int = 200, seed: int = 1) -> dict[str, float]:
    rng = random.Random(seed)
    return {
        name: sum(simulate(f(rng), rng) for _ in range(trials)) / trials
        for name, f in METHODS.items()
    }


if __name__ == "__main__":
    res = run()
    base = res["random (assigned seats)"]
    for name, ticks in sorted(res.items(), key=lambda kv: -kv[1]):
        print(f"{name:26s} {ticks:7.1f} ticks  ({ticks / base:5.2f} x random)")
