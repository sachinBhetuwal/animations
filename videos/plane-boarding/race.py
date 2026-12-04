"""The boarding race as data: research/sim.py's single-aisle model run on the test cabin (12 rows,
72 seats), with every passenger's state recorded each tick, so stills and scenes place people where
the model says they are (who is stowing, who waits behind them, who has sat down).

    hist = run("btf")              # or "random", "steffen"
    people_at(hist, tick, cx)      -> [people.Person], {(side, row): glow} stow lights, {row: "wait"} path lights

One passenger keeps one seat and one shirt colour in every method (same people, same seats)."""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

import cabin as K
import people as P
from look import LOOK

ROWS = 12
SEAT_PENALTY = 3
ZONE = lambda row: "z4" if row >= 10 else "z3" if row >= 7 else "z2" if row >= 4 else "z1"


def seats():
    return [(r, s) for r in range(1, ROWS + 1) for s in "ABCDEF"]


def depth(s):
    return {"C": 0, "D": 0, "B": 1, "E": 1, "A": 2, "F": 2}[s]


def order(method: str, seed: int = 3):
    rng = random.Random(seed)
    if method == "random":
        q = seats()
        rng.shuffle(q)
        return q
    if method == "btf":  # four blocks of three rows, back first (the test's "blocks")
        q = []
        for hi in (12, 9, 6, 3):
            block = [p for p in seats() if hi - 3 < p[0] <= hi]
            rng.shuffle(block)
            q += block
        return q
    if method == "steffen":
        q = []
        for cols in (("F", "A"), ("E", "B"), ("D", "C")):
            for c in cols:
                for parity in (0, 1):
                    q += [(r, c) for r in range(ROWS, 0, -1) if (ROWS - r) % 2 == parity]
        return q
    raise ValueError(method)


@dataclass
class Snap:
    aisle: list            # aisle[i] = (seat, stow_left, stow_total) or None; i = 0 is the door cell
    waiting: list          # seats still outside, in order
    seated: list           # seats taken, in order of sitting


@lru_cache(maxsize=None)
def run(method: str, seed: int = 3, stow=(4, 12)):
    """[Snap per tick] until everyone is seated."""
    rng = random.Random(seed + 17)
    stow_time = {p: rng.randint(*stow) for p in seats()}  # the same bag time for a person in every method
    waiting = list(order(method, seed))
    aisle = [None] * (ROWS + 1)
    seated = []
    hist = [Snap(list(aisle), list(waiting), list(seated))]
    while len(seated) < len(seats()):
        for i in range(ROWS, -1, -1):
            p = aisle[i]
            if p is None:
                continue
            seat, left, total = p
            row, s = seat
            if i == row:
                if left is None:
                    side = "ABC" if s in "ABC" else "DEF"
                    blockers = sum(1 for q in side if (row, q) in seated and depth(q) < depth(s))
                    total = stow_time[seat] + SEAT_PENALTY * blockers
                    left = total
                left -= 1
                if left <= 0:
                    seated.append(seat)
                    aisle[i] = None
                else:
                    aisle[i] = (seat, left, total)
            elif aisle[i + 1] is None:
                aisle[i + 1] = p
                aisle[i] = None
        if aisle[0] is None and waiting:
            aisle[0] = (waiting.pop(0), None, None)
        hist.append(Snap(list(aisle), list(waiting), list(seated)))
    return hist


def shirt(seat):
    return LOOK.q(ZONE(seat[0]))


def seed_of(seat):
    r, s = seat
    return r * 6 + "ABCDEF".index(s)


def people_at(method: str, tick: int, cx: float, queue_max: int = 40, walk_phase: float = 0.0):
    """Passengers for a cabin centred at x = cx at a tick. Returns (people, stow lights, path lights, bags in bins)."""
    import world as W

    hist = run(method)
    sn = hist[min(tick, len(hist) - 1)]
    out, stow, path, bags = [], {}, {}, []
    for seat in sn.seated:
        x, y, _ = K.seat_pos(*seat)
        out.append(P.Person(x + cx, y + 0.08, np.pi / 2, "sit", 0, shirt(seat), seed_of(seat), bag=False))
        side = -1 if seat[1] in "ABC" else 1
        bags.append((side, seat[0], ("CBA".find(seat[1]) if side < 0 else "DEF".find(seat[1])) / 2))
    moving_rows = set()
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
        if i == seat[0] and left is not None:  # stowing: lift progress
            f = 1 - left / max(total, 1)
            side = -1 if seat[1] in "ABC" else 1
            out.append(P.Person(cx + side * 0.05, K.row_y(i) + 0.1, np.pi if side < 0 else 0.0,
                                "lift", min(1.0, f * 1.4), shirt(seat), seed_of(seat)))
            stow[(side, seat[0])] = 1.0
        else:
            nxt = sn.aisle[i + 1] if i < ROWS else None
            blocked = nxt is not None
            if blocked:
                path[i] = "wait"
            out.append(P.Person(cx, y, -np.pi / 2, "wait" if blocked else "walk",
                                (walk_phase + i * 0.37) % 1.0, shirt(seat), seed_of(seat)))
    spots = W.stair_path(cx, queue_max)
    for k, seat in enumerate(sn.waiting[:queue_max]):
        x, y, z, yaw = spots[k]
        out.append(P.Person(x, y, yaw, "wait", 0, shirt(seat), seed_of(seat), z=z))
    return out, stow, path, bags


def duration(method: str) -> int:
    return len(run(method)) - 1
