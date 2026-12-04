"""Gate C stills in the final renderer, 1080x1920: one hero per section (its hero_moment beat in
shots.yaml). From the workspace root:

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/lookdev.py [names...]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import world as W
from kit import stills
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
SHOTS = {}


def still(name):
    def deco(fn):
        SHOTS[name] = fn
        return fn

    return deco


def ring_cars(angles, brakes=None, you=None):
    """Cars at ring angles; `brakes` {index: 0..1}; `you` the index of the orange car."""
    brakes = brakes or {}
    cars = [W.car_at(a, brakes.get(i, 0.0), X["you"] if i == you else None) for i, a in enumerate(angles)]
    return cars, [(c, brakes.get(i, 0.0)) for i, c in enumerate(cars)]


def stage(scene, view, cars_and_brakes, board=None, extra=(), gate_open=True, lamps=True, dim=1.0, exposure=None,
          count=None):
    cars, cb = cars_and_brakes
    W.lights(scene, "stadium", dim)
    fl, ha = W.fleet(cars), W.halos(cb)
    scene.add(W.mirrored(m.Group(fl, ha)), W.stadium(gate_open, lamps, board, count), W.cast(cars), W.contact(cars), fl,
              W.pools(cb), ha, *extra)
    W.aim(scene, view, exposure)


# ── test: the whole bowl ─────────────────────────────────────────────────────────────────
@still("test_wide")
def test_wide(s):
    stage(s, W.shot((0, -16.5, 6.5), (0, 4, 1), 70, (500, 900)), ring_cars(W.even(25)), board=W.cars_face(25, 1))


def gate_cars(depths, color=None):
    """Cars on the gate's entry lane, nose out toward the ring (depth > 0: inside the tunnel)."""
    yaw = W.GATE_A + np.pi
    return [m_car(W.gate_spot(d), yaw, color) for d in depths]


def m_car(p, yaw, color=None, brake=False):
    import cars as C
    return C.Car(p[0], p[1], 0.0, yaw, W.CAR_L, color or X["pearl"], kind="hatch", brake=brake, girth=1.0)


def jam_angles(a_front, n, gap=1.25, a_free=None):
    """n cars bunched behind a front car at a_front (CCW traffic: behind = smaller angle)."""
    return [a_front - k * gap / W.R for k in range(n)]


# ── S01 hook (B01.1 'stopped') ─────────────────────────────────────────────────────────
A_CAM = np.radians(-140)


@still("hero_s01")
def hero_s01(s):
    near = A_CAM + 1.3 / W.R  # the last car to stop, just ahead of the lens
    knot = [near + k * 1.3 / W.R for k in range(7)]
    flow = [knot[-1] + 2.6 / W.R + k * 2.9 / W.R for k in range(14)]
    behind = [A_CAM - 2.5 / W.R - k * 3.0 / W.R for k in range(4)]
    brakes = {i: 1.0 for i in range(7)}
    cars, cb = ring_cars(knot + flow + behind, brakes)
    gc = gate_cars([-1.6, 0.0, 1.5])
    line = W.slowdown_line(knot[-1] + 0.4 / W.R, near + 0.4 / W.R, (0.85, 0.1))
    eye = W.ring_pt(A_CAM - 0.4 / W.R, W.R - 1.5, 0.95)
    tgt = W.ring_pt(near + 4.6 / W.R, W.R + 1.6, 0.25)
    stage(s, W.shot(eye, tgt, 50, (520, 960)), (cars + gc, cb), extra=[line], exposure=0.85, count="CARS 30")


# ── S02 the circle (B02.3: with room, a tap fades) ────────────────────────────────────
@still("hero_s02")
def hero_s02(s):
    a0 = np.radians(-40)
    angles = W.even(25, a0)
    tap = 3  # the car that eased off, three ahead of the one we follow
    brakes = {tap: 0.55, tap - 1: 0.2}
    cars, cb = ring_cars(angles, brakes)
    line = W.slowdown_line(angles[tap] - 0.5 / W.R, angles[tap - 1] - 0.9 / W.R, (0.55, 0.0))
    eye = W.ring_pt(a0 - 2.6 / W.R, W.R + 0.9, 1.55)
    tgt = W.ring_pt(a0 + 9.0 / W.R, W.R - 0.6, 0.2)
    face = W.led_face([("CARS", "#FFB21A", 1), ("25", "#FFB21A", 2), ("DRIVE SAFELY", "#FFB21A", 1)])
    stage(s, W.shot(eye, tgt, 48, (520, 1060)), (cars, cb), board=face, extra=[line], count="CARS 25")


# ── S03 five more (B03.1: you, in a ring of 30) ────────────────────────────────────────
@still("hero_s03")
def hero_s03(s):
    a0 = np.radians(-38)
    angles = W.even(30, a0)
    cars, cb = ring_cars(angles, {}, you=0)
    eye = W.ring_pt(a0 - 2.4 / W.R, W.R + 0.15, 1.05)
    tgt = W.ring_pt(a0 + 3.0 / W.R, W.R - 0.2, 0.3)
    stage(s, W.shot(eye, tgt, 54, (520, 820)), (cars, cb), board=W.cars_face(30, 2), count="CARS 30 · RUN 2")


# ── S04 it jams (B04.1: the knot, nothing in the way) ───────────────────────────────────
@still("hero_s04")
def hero_s04(s):
    front = np.radians(-60)
    knot = [front - k * 1.22 / W.R for k in range(9)]
    gone = [front + 3.0 / W.R + k * 2.9 / W.R for k in range(12)]
    late = [knot[-1] - 2.6 / W.R - k * 2.2 / W.R for k in range(8)]
    angles = knot + gone + late
    brakes = {i: 1.0 for i in range(9)}
    brakes.update({len(knot) + len(gone) + j: 0.6 - 0.15 * j for j in range(3)})
    cars, cb = ring_cars(angles, brakes, you=4)
    line = W.slowdown_line(front + 0.3 / W.R, late[2] - 0.4 / W.R, (1.0, 0.5))
    mid = knot[4]
    eye = W.ring_pt(mid - 4.2 / W.R, W.R + 3.0, 0.3)
    tgt = W.ring_pt(mid + 0.6 / W.R, W.R - 0.2, 0.25)
    stage(s, W.shot(eye, tgt, 42, (520, 1060)), (cars, cb), board=W.cars_face(30, 2), extra=[line], dim=0.9,
          exposure=0.8, count="CARS 30")


# ── S05 why (B05.1: each driver lost about two metres) ──────────────────────────────────
@still("hero_s05")
def hero_s05(s):
    """Before the five join: your bumper gap with 25 cars; the 2 m you are about to lose glows gold,
    and a glass ghost car stands over it: half of it fits."""
    import cars as C
    gap25 = 314 / 25 / X["M"]
    lost = (314 / 25 - 314 / 30) / X["M"]  # 0.52 units, 2.09 m
    a_ahead = np.radians(-80)
    a_you = a_ahead - gap25 / W.R
    half = W.CAR_L / 2 / W.R
    nose = a_you + half
    strip = W.gap_strip(nose + 0.004, nose + lost / W.R, opacity=0.9, width=0.62, z=0.008)
    rest = W.gap_strip(nose + lost / W.R, a_ahead - half - 0.004, opacity=0.16, width=0.62)
    ghost_a = nose + W.CAR_L / 2 / W.R  # the ghost's rear bumper on your nose: its back half on the strip
    # half a car: the outline of one car's footprint drawn on the floor, its back half over the strip
    fa = np.linspace(-0.5, 0.5, 2) * W.CAR_L / W.R + ghost_a
    pts = []
    for a_, r_ in ((fa[0], W.R - 0.24), (fa[1], W.R - 0.24), (fa[1], W.R + 0.24), (fa[0], W.R + 0.24), (fa[0], W.R - 0.24)):
        pts.append(W.ring_pt(a_, r_, 0.014))
    seg = [W.G.tube(np.linspace(p, q, 12), 0.016, sides=6) for p, q in zip(pts, pts[1:])]
    ghost = W.G.solid(seg, "#BFE6FF", lit=False)
    others = [a_ahead + gap25 * k / W.R for k in range(1, 3)] + [a_you - gap25 * k / W.R for k in range(1, 3)]
    cars = [W.car_at(a_ahead), W.car_at(a_you, color=X["you"])] + [W.car_at(a) for a in others]
    mid = (a_you + a_ahead) / 2
    eye = W.ring_pt(a_you - 2.6 / W.R, W.R + 0.5, 5.2)
    tgt = W.ring_pt(mid + 0.1 / W.R, W.R, 0.0)
    stage(s, W.shot(eye, tgt, 40, (520, 860)), (cars, [(c, 0.0) for c in cars]), extra=[strip, rest, ghost])


# ── S06 not the drivers (B06.1: the replay on the board) ────────────────────────────────
def replay_face():
    """The LED board as a screen: RUN 1 (25 cars, the tap fades) over RUN 2 (30 cars, a knot)."""
    from PIL import Image, ImageDraw
    Wd, Hd = 64, 76  # lamps
    cell = 16
    im = Image.new("RGB", (Wd * cell, Hd * cell), (9, 9, 11))
    d = ImageDraw.Draw(im)
    lit = {}

    def ring(cy, n, knot):
        for k in range(n):
            a = np.pi / 2 + 2 * np.pi * k / n
            r = 14
            jam = knot and (k in knot)
            if knot and not jam and any((k - j) % n <= 1 or (j - k) % n <= 1 for j in knot):
                pass
            x, y = 32 + r * np.cos(a) * 1.75, cy + r * np.sin(a) * 0.7
            col = (255, 40, 30) if jam else (240, 238, 230)
            for dx in (0, 1):
                for dy in (0, 1):
                    lit[(int(round(x)) + dx, int(round(y)) + dy)] = col
        for k in range(160):  # the lane, dim
            a = 2 * np.pi * k / 160
            p = (int(round(32 + 14 * np.cos(a) * 1.75)), int(round(cy + 14 * np.sin(a) * 0.7)))
            lit.setdefault(p, (70, 60, 40))

    ring(21, 25, [])
    ring(58, 30, list(range(5, 13)))
    for (x, y), col in lit.items():
        if 0 <= x < Wd and 0 <= y < Hd:
            d.ellipse([x * cell + 2, y * cell + 2, x * cell + 14, y * cell + 14], fill=col)
    for j in range(Hd):
        for i in range(Wd):
            if (i, j) not in lit:
                d.ellipse([i * cell + 4, j * cell + 4, i * cell + 11, j * cell + 11], fill=(30, 26, 22))
    base = np.asarray(im).copy()
    for text, y in (("RUN 1 · 25", 1), ("RUN 2 · 30", 38)):
        t = W.led_face([(text, "#FFB21A", 1)])
        t = np.asarray(Image.fromarray(t).resize((t.shape[1] * 4 // 3, t.shape[0] * 4 // 3)))
        h, w = t.shape[:2]
        x0 = (base.shape[1] - w) // 2
        base[y * cell:y * cell + h, x0:x0 + w] = t[..., :3]
    return np.dstack([base, np.full(base.shape[:2], 255, np.uint8)])


@still("hero_s06")
def hero_s06(s):
    face = W.G.frozen(replay_face())
    cars, cb = ring_cars(W.even(30, np.radians(-35)), {i: 1.0 for i in range(9, 15)})
    side = {-90: face}
    eye = np.array([0.3, -10.5, 5.2])
    tgt = W.HUNG + [0, -2.6, -0.1]
    board = W.led_board(W.cars_face(30, 2), side_faces=side)
    stage(s, W.shot(eye, tgt, 33, (500, 900)), (cars, cb), extra=[board], count="CARS 30")


# ── S07 your road (B07.1: stop and go by 7:50) ──────────────────────────────────────────
@still("hero_s07")
def hero_s07(s):
    import highway as Hw
    rng = np.random.default_rng(4)
    cars, i = [], 0
    for lane in Hw.NEAR:
        x = -26.0
        while x < 30:
            jam = 0.0 < x < 16.0
            cars.append(Hw.car(x, lane + rng.normal(0, 0.03), brake=jam, i=i))
            x += (1.35 if jam else 3.2) + rng.uniform(0, 0.4)
            i += 1
    for lane in Hw.FAR:
        for x in np.arange(-28, 30, 3.6):
            cars.append(Hw.car(x + rng.uniform(0, 1.5), lane, i=i))
            i += 1
    for x in (-21.0, -17.5):
        cars.append(Hw.car(x, Hw.ramp_y(x), i=i))
        i += 1
    cb = [(c, 1.0 if c.brake else 0.0) for c in cars]
    W.lights(s, "highway")
    fl = W.fleet(cars)
    s.add(Hw.scenery(), Hw.road(), Hw.ramp(), Hw.gantry(Hw.time_face("7:50"), x=10.0), fl, W.halos(cb))
    W.aim(s, W.shot((-4.0, -6.4, 2.2), (12.0, -0.6, 0.5), 44, (470, 900)), exposure=0.95)


# ── S08 five less (B08.1: five cars back in the gate, the ring flows) ───────────────────
@still("hero_s08")
def hero_s08(s):
    cars, cb = ring_cars(W.even(25, 0.32))
    gc = gate_cars([-0.9, 0.3, 1.5, 2.7, 3.9])
    eye = W.ring_pt(np.radians(-112), 10.8, 1.6)
    tgt = W.gate_spot(-0.4) + [0, 0, 1.6]
    stage(s, W.shot(eye, tgt, 54, (480, 860)), (cars + gc, cb), board=W.cars_face(25, 2), count="CARS 25")


for _k, (_z, _at) in enumerate([(0.2, (540, 960)), (0.6, (540, 960)), (0.2, (430, 780))]):
    def _t(s, _z=_z, _at=_at):
        eye = W.ring_pt(A_CAM, W.R + 0.95, _z)
        tgt = W.ring_pt(np.radians(-122), W.R + 0.6, 0.35)
        stage(s, W.shot(eye, tgt, 52, _at), ring_cars(W.even(25)), board=W.cars_face(30, 1))
    SHOTS[f"test_low{_k}"] = _t


@still("test_ribbon")
def test_ribbon(s):
    r, z = W._row(W.RIBBON_ROW)
    stage(s, W.shot((0, -8, 2.0), (0, r, z - 0.3), 30, (540, 960)), ring_cars(W.even(25)), count="CARS 30")


def render(name):
    build = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build(self)
            self.wait(0.1)

    stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or [k for k in SHOTS if not k.startswith("test")]:
        render(n)
