"""Gate C stills in the final renderer, 1080×1920: one hero per section and a before / after pair
for every beat that moves. From the workspace root:

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/lookdev.py            # all
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/lookdev.py key_B02.1_b
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import cabin as K
import people as P
import race as RC
import shapes as G
import stage
import world as W
from kit import stills
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
Q = LOOK.q
L, R = -W.CABIN_DX, W.CABIN_DX
REAL = {"btf": 414, "random": 284, "steffen": 216}  # seconds in the 2012 test (6:54, 4:44, 3:36)
NAME = {"btf": "BACK TO FRONT", "random": "RANDOM", "steffen": "WINDOWS FIRST"}


def clock(sec):
    sec = int(round(sec))
    return f"{sec // 60}:{sec % 60:02d}"


def stands(cx):
    parts = []
    for y in (-3.5, 3.5):
        parts.append(G.box((cx, y, (W.FLOOR + K.ZC - K.RO) / 2 + 0.1), (2.2, 0.5, K.ZC - K.RO - W.FLOOR + 0.2)))
    return G.solid(G.join(parts), "#E0B12C", roughness=0.5, metallic=0.2)


S = -10.8  # the windows-first cabin


def mockup(self, cx, method=None, frac=0.0, look=None, queue=40, sign=True, clock_on=True, people=True,
           extra_people=(), clock_sec=None, done=None):
    """One cabin mock-up with its jet bridge, its race state at `frac` of its own run (0 = doors open)."""
    lk = look or K.Look(lid=False, bins="open", cut=2.1)
    ppl = list(extra_people)
    if method and people:
        tick = int(round(frac * RC.duration(method)))
        ppl_m, stow, path, bags = RC.people_at(method, tick, cx, queue)
        ppl += ppl_m
        lk.stow = {**stow, **lk.stow}
        lk.path = {**path, **lk.path}
        lk.bags = tuple(bags) + tuple(lk.bags)
    self.add(K.build(cx, 0, lk), W.stairs(cx), W.stanchions(cx), stands(cx))
    if ppl:
        self.add(P.crowd(ppl))
    if sign and method:
        t = REAL[method] * min(frac, 1.0) if clock_sec is None else clock_sec
        self.add(W.gate_sign(cx, NAME[method], clock(t) if clock_on else None, frac >= 1.0 if done is None else done))


def view(self, eye, target, fov, at=(540, 960), outside=True, spread=42.0):
    v = stage.shot(eye, target, fov, at)
    stage.aim(self, v)
    if outside:
        az = (v["theta"] + 180.0) % 360.0
        self.add(W.sky(round(az), spread), W.outside(), W.floor(), W.backdrop())
        stage.lights(self, "hangar")
    return v


def inside(self):
    stage.lights(self, "cabin")
    for y in (4.0, 1.0, -2.0, -5.0):
        self.add(m.PointLight(np.array([L, y, 2.2]), color="#FFE2BC", intensity=1.1, radius=4.0))


def tick_where(method, score, lo=0.0, hi=1.0):
    """The fraction of the run in [lo, hi] whose snapshot maximises score(snap)."""
    h = RC.run(method)
    a, b = int(lo * (len(h) - 1)), int(hi * (len(h) - 1))
    return max(range(a, b + 1), key=lambda t: score(h[t])) / (len(h) - 1)


def stowing(sn):
    return sum(1 for i, p in enumerate(sn.aisle) if p and p[1] is not None and i == p[0][0])


def knot(sn):
    """Back-to-front's jam: people standing in rows 5-12 with one stowing."""
    return sum(1 for i, p in enumerate(sn.aisle) if p and i >= 5) - 3 * abs(stowing(sn) - 1)


def spread_score(sn):
    rows = [i for i, p in enumerate(sn.aisle) if p and p[1] is not None and i == p[0][0]]
    return (max(rows) - min(rows)) if len(rows) >= 2 else -1


PINK = Q("z4")
GOLD = Q("stow")


def walkers(cx, ys, phase0=0.0, colour=PINK, seed0=60, yaw=-np.pi / 2):
    return [P.Person(cx, y, yaw, "walk", (phase0 + 0.31 * k) % 1, colour, seed0 + k) for k, y in enumerate(ys)]


def seated(cx, seats, colour=PINK, seed0=80):
    out = []
    for k, (r, sl) in enumerate(seats):
        x, y, _ = K.seat_pos(r, sl)
        out.append(P.Person(x + cx, y + 0.08, np.pi / 2, "sit", 0, colour, seed0 + k, bag=False))
    return out


SHOTS = {}


def still(name):
    def deco(fn):
        SHOTS[name] = fn
        return fn
    return deco


AISLE = ((L, 5.6, 1.15), (L, -2.0, 0.85), 62)
RACE = ((0.0, -12.5, 9.0), (0.0, 2.6, 0.2), 58, (540, 1000))
RAIL = dict(lid=False, bins="open", cut=2.1)


# ── S01 hook ─────────────────────────────────────────────────────────────────────────────
@still("key_B01.1_a")
def _(self):
    view(self, *AISLE, outside=False)
    inside(self)
    self.add(K.build(L, 0, K.Look(lid=True, open_bins={(-1, 12): 60})))
    self.add(P.crowd(walkers(L, (2.3, 0.6, -1.2, -2.9), 0.1)))


@still("key_B01.1_b")
def _(self):
    view(self, (L, 4.2, 1.2), (L, -2.2, 0.85), 62, outside=False)
    inside(self)
    self.add(K.build(L, 0, K.Look(lid=True, open_bins={(-1, 12): 70, (1, 11): 70, (-1, 10): 70}, stow={(-1, 10): 1.0})))
    ppl = seated(L, [(12, "A"), (12, "B"), (11, "F"), (11, "E")])
    ppl.append(P.Person(L - 0.05, K.row_y(10) + 0.1, np.pi, "lift", 0.85, PINK, 66))
    self.add(P.crowd(ppl))


@still("key_B01.2_a")
def _(self):
    view(self, (L - 7.5, 9.5, 4.2), (L + 1.5, -0.5, 3.0), 56)
    self.add(K.build(L, 0, K.Look(lid=True, lid_lift=2.2)), W.stairs(L), stands(L))
    self.add(P.crowd(seated(L, [(12, "A"), (12, "B"), (11, "F"), (10, "A")])))
    mockup(self, R, "random", 0.0)


@still("key_B01.2_b")
def _(self):
    view(self, *RACE)
    mockup(self, L, "btf", 0.0, extra_people=seated(L, [(12, "A"), (12, "B"), (11, "F"), (10, "A")]))
    mockup(self, R, "random", 0.0)


# ── S02 the race ─────────────────────────────────────────────────────────────────────────
@still("key_B02.1_a")
def _(self):
    view(self, *RACE)
    t = 150
    mockup(self, L, "btf", t / REAL["btf"])
    mockup(self, R, "random", t / REAL["random"])


@still("key_B02.1_b")
def _(self):
    view(self, (0.0, -11.5, 10.0), (0.0, 4.4, 1.2), 58, (540, 980))
    t = REAL["random"]
    mockup(self, L, "btf", t / REAL["btf"])
    mockup(self, R, "random", 1.0)


# ── S03 the jam (BTF cabin) ──────────────────────────────────────────────────────────────
B03K = tick_where("btf", knot, 0.0, 0.3)


@still("key_B03.1_a")
def _(self):
    view(self, (L, -2.6, 10.5), (L, -1.0, 0.0), 46, (540, 900))
    mockup(self, L, None, extra_people=walkers(L, (-1.4, -2.2, -3.0, -3.8), 0.2))


@still("key_B03.1_b")
def _(self):
    view(self, (L - 1.5, -5.4, 2.45), (L + 0.1, -2.2, 1.35), 56, (560, 900))
    ppl = [P.Person(L - 0.05, K.row_y(11) + 0.1, np.pi, "lift", 0.75, PINK, 61)]
    ppl += [P.Person(L, K.row_y(11) + 1.25 + 0.85 * k, -np.pi / 2, "wait", 0, PINK, 62 + k) for k in range(3)]
    lk = K.Look(**RAIL, stow={(-1, 11): 1.0}, path={10: "wait", 9: "wait", 8: "wait"})
    mockup(self, L, None, look=lk, extra_people=ppl)


@still("key_B03.2_a")
def _(self):
    view(self, (L - 3.4, 0.6, 5.0), (L, -2.8, 0.6), 50)
    lk = K.Look(**RAIL, seat_glow={(r, s_): PINK for r in (10, 11, 12) for s_ in "ABCDEF"})
    mockup(self, L, "btf", 0.03, look=lk, sign=False)


@still("key_B03.2_b")
def _(self):
    view(self, (L - 3.4, 0.6, 5.0), (L, -2.8, 0.6), 50)
    mockup(self, L, "btf", B03K, sign=False)


@still("key_B03.3_a")
def _(self):
    view(self, (L + 1.3, -7.6, 3.6), (L, 1.0, 0.8), 50)
    mockup(self, L, "btf", B03K, sign=False)


@still("key_B03.3_b")
def _(self):
    view(self, (L + 1.4, -2.4, 3.4), (L, 8.0, 0.6), 52)
    mockup(self, L, "btf", B03K, sign=False)


# ── S04 why random wins (RANDOM cabin) ───────────────────────────────────────────────────
B04A = tick_where("random", spread_score, 0.15, 0.5)
B04B = tick_where("random", stowing, 0.15, 0.7)


@still("key_B04.1_a")
def _(self):
    view(self, (R, -1.6, 13.0), (R, 0.0, 0.0), 44, (540, 900))
    mockup(self, R, "random", B04A, sign=False)


@still("key_B04.1_b")
def _(self):
    view(self, (R - 1.2, -5.2, 3.0), (R, 3.0, 0.7), 56)
    mockup(self, R, "random", B04A, sign=False)


@still("key_B04.2_a")
def _(self):
    view(self, (R - 4.2, 7.0, 6.4), (R, -1.8, 0.4), 50)
    mockup(self, R, "random", B04A, sign=False)


@still("key_B04.2_b")
def _(self):
    view(self, (R - 3.9, 6.4, 6.0), (R, -1.8, 0.4), 50)
    mockup(self, R, "random", B04B, sign=False)


# ── S05 the fastest way (third cabin) ────────────────────────────────────────────────────
B05A = tick_where("steffen", stowing, 0.0, 0.25)
HIGH_S = ((S + 2.8, -6.0, 11.0), (S, 0.2, 0.0), 46)


@still("key_B05.1_a")
def _(self):
    view(self, *HIGH_S)
    lk = K.Look(**RAIL, seat_glow={(r, s_): GOLD for r in range(1, 13) for s_ in "AF"})
    mockup(self, S, "steffen", 0.0, look=lk, people=False)


@still("key_B05.1_b")
def _(self):
    view(self, *HIGH_S)
    lk = K.Look(**RAIL, seat_glow={(r, "F"): GOLD for r in range(12, 0, -2)})
    mockup(self, S, "steffen", 0.0, look=lk, people=False)


@still("key_B05.2_a")
def _(self):
    view(self, (S + 0.6, 8.2, 4.4), (S, -3.0, 0.6), 54)
    mockup(self, S, "steffen", B05A, sign=False)


@still("key_B05.2_b")
def _(self):
    view(self, *HIGH_S)
    lk = K.Look(**RAIL, seat_glow={(r, s_): GOLD for r in range(1, 13) for s_ in "BE"})
    mockup(self, S, "steffen", 0.58, look=lk, sign=False)


BOARD = ((-3.6, 2.5, 6.4), (-3.6, 16.0, 6.4), 54, (480, 760))


def results(self, steffen_t, done):
    rows = (("BACK TO FRONT", "6:54", True), ("RANDOM", "4:44", True), ("WINDOWS FIRST", clock(steffen_t), done))
    self.add(W.results_board(rows, x=-3.6, y=16.0, z=6.4, width=6.4))


@still("key_B05.3_a")
def _(self):
    view(self, *BOARD)
    results(self, 130, False)
    mockup(self, S, "steffen", 130 / REAL["steffen"], sign=False)
    mockup(self, L, "btf", 1.0, sign=False)


@still("key_B05.3_b")
def _(self):
    view(self, *BOARD)
    results(self, 216, True)
    mockup(self, S, "steffen", 1.0, sign=False)
    mockup(self, L, "btf", 1.0, sign=False)


# ── S06 the catch ────────────────────────────────────────────────────────────────────────
def line_people(cx, order, swaps=()):
    order = list(order)
    for a_, b_ in swaps:
        order[a_], order[b_] = order[b_], order[a_]
    spots = W.stair_path(cx, len(order))
    return [P.Person(x, y, yaw, "wait", 0, RC.shirt(seat), RC.seed_of(seat), z=z) for (x, y, z, yaw), seat in zip(spots, order)]


SIX = ((S - 2.6, 26.0, 0.2), (S + 0.4, 17.0, -0.4), 50, (560, 1000))


@still("key_B06.1_a")
def _(self):
    view(self, *SIX)
    mockup(self, S, None, extra_people=line_people(S, RC.order("steffen")[:40]))


@still("key_B06.1_b")
def _(self):
    view(self, (S + 0.8, 27.0, 0.6), (S + 2.4, 17.0, -0.2), 54, (520, 1000))
    ppl = line_people(S, RC.order("steffen")[:40], swaps=((14, 17), (21, 25), (30, 33)))
    lane_x = S + 3.3
    y_lane = K.Y_FRONT + W.BRIDGE_L + W.STAIR_RUN
    ppl.append(P.Person(lane_x, y_lane + 1.2, -np.pi / 2, "walk", 0.3, Q("z1"), 5))
    mockup(self, S, None, extra_people=ppl)
    self.add(W.stanchions(S + 3.85, 7, 1))
    self.add(W.gate_sign(lane_x - 0.1, "PRIORITY", None, y=y_lane + 3.2, z=2.35, width=1.6, face_yaw=np.pi))


@still("key_B06.2_a")
def _(self):
    view(self, (L + 0.1, 13.4, 2.1), (L, 3.0, 0.8), 54)
    mockup(self, L, "btf", 0.0, sign=False, queue=7, extra_people=walkers(L, (2.3, 0.6, -1.2, -2.9), 0.1))


SHOTS["key_B06.2_b"] = SHOTS["key_B01.1_a"]
HEROES = {"hero_s01": "key_B01.1_a", "hero_s02": "key_B02.1_b", "hero_s03": "key_B03.2_b",
          "hero_s04": "key_B04.2_b", "hero_s05": "key_B05.2_a", "hero_s06": "key_B06.1_b"}


def render(name):
    if name in HEROES:
        import shutil
        shutil.copy(HERE / f"{HEROES[name]}.png", HERE / f"{name}.png")
        print(name, flush=True)
        return
    build = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build(self)
            self.wait(0.1)

    stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHOTS) + list(HEROES):
        render(n)
