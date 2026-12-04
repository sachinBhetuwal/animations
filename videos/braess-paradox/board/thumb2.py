"""Second round of cover plates, two other ideas:
    drop: one giant barrier slamming down on a street packed with cabs, seen from low down
    town: the model town, a huge barrier shutting the shortcut
    python board/thumb2.py <drop|town> [width]      -> build/thumb/plate_<name>.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import lookdev as L  # noqa: E402  (sets m.config: import before anything renders)
import cars as C
import city
import horizon as H
import marks as K
import stage
import town
from kit.stills import grab
from look import LOOK

north = np.pi / 2


def jam():
    """Cabs bumper to bumper on the three lanes."""
    rng = np.random.default_rng(8)
    out = []
    for i, lx in enumerate(city.LANES):
        y = -4.6 + 0.35 * i
        while y < 18:
            cab = rng.random() < 0.8
            out.append(C.Car(lx + rng.normal(0, 0.03), y, 0.0, north + rng.normal(0, 0.04), city.CAR_L,
                             "#E0A200" if cab else LOOK.extra["cars"][rng.integers(8)],
                             "cab" if cab else ("sedan", "suv")[rng.integers(2)], brake=True))
            y += rng.uniform(1.05, 1.2)
    return out


class Drop(m.ThreeDScene):
    def construct(self):
        v = L.S((0.5, -8.6, 0.95), (0.0, -2.0, 2.15), 56, (540, 960))
        stage.aim(self, v, "city")
        self.camera.exposure *= 0.95
        stage.lights(self, L.ENV_CITY, "city")
        self.add(city.ground(), city.towers(), H.skyline(), H.sky(v["theta"] + 180, centre=(0, 6)))
        self.add(C.fleet(jam()))
        # the barrier in mid-fall, tipped, far bigger than life
        row = city.barrier_row(-2.6, half=1.5, n=1, center=(0.0, -2.6), scale=2.7)
        row.rotate(-13 * m.DEGREES, axis=np.array([0.0, 1.0, 0.0]), about_point=np.array([0.0, -2.6, 0.7]))
        row.shift(np.array([0.0, 0.0, 1.02]))
        self.add(row)
        for x, z, k in ((-1.0, 3.2, 1.0), (-0.45, 3.5, 0.7), (0.35, 3.25, 0.85), (0.95, 3.0, 0.65)):
            self.add(K.band([[x, -2.55, z], [x + 0.3, -2.55, z + 1.3 * k]], 0.022, "#FFF4D8", 0.75))
        self.wait(0.1)


class Town(m.ThreeDScene):
    def construct(self):
        p, yaw = town.ROADS["short"].at(town.ROADS["short"].length / 2)
        mid = np.array([p[0], p[1], 0.0])
        v = L.S(mid + [-1.85, -2.05, 1.6], mid + [0.05, 0.05, 0.55], 58, (540, 1200))
        stage.aim(self, v, "town")
        stage.lights(self, L.ENV, "town", sun=1.05, warm=True)
        self.add(town.scenery(), H.country(), H.sky(v["theta"] + 180, spread=40))
        self.add(m.Group(town.kerb("short"), town.road("short")))
        self.add(city.barrier_row(0.0, half=0.55, n=1, yaw=np.radians(-48), center=(p[0], p[1]), scale=1.5,
                                  lit=False))
        cars = [L.car(road, share, i, length=0.54) for i, (road, share) in enumerate(
            (r, s) for r in L.ROADS4 for s in (0.18, 0.46, 0.74))]
        self.add(C.fleet(cars))
        for road in L.ROADS4:
            self.add(town.strips(road, LOOK.q("clear"), 0.9))
        self.wait(0.1)


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    if key == "drop":
        m.config.background_color = "#5A8CD2"  # above the sky dome's edge
    grab({"drop": Drop, "town": Town}[key], [0.0])[0.0].convert("RGB").save(out / f"plate_{key}.png")
    print(out / f"plate_{key}.png")
