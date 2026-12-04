"""Poster cover plates: the closed street (huge barrier) with the traffic running past it.
    python board/thumb.py <variant> [width]      -> build/thumb/plate_<variant>.png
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

CAB = "#F5C400"  # deeper than the film's cab: AgX pales it at poster size
CAB_COVER = "#E0A200"
north, east = np.pi / 2, 0.0


def car(x, y, yaw, kind="cab", color=CAB, size=1.0):
    return C.Car(x, y, 0.0, yaw, city.CAR_L * size, color, kind)


def streaks(c, length=1.3, opacity=0.5):
    """Thin speed lines behind a moving car."""
    d = np.array([np.cos(c.yaw), np.sin(c.yaw), 0.0])
    right = np.array([d[1], -d[0], 0.0])
    out = []
    for side, z, k in ((-0.2, 0.12, 1.0), (0.2, 0.2, 0.75), (0.02, 0.34, 0.55)):
        a = np.array([c.x, c.y, z]) - d * c.length * 0.55 + right * side
        out.append(K.band([a, a - d * length * k], 0.016, "#FFF4D8", opacity))
    return out


def flowing(sides=True):
    """Loosely spaced cars driving north on both side streets."""
    rng = np.random.default_rng(5)
    out = []
    for sx in (-city.SIDE_X, city.SIDE_X):
        for lane in (-0.27, 0.27):
            y = -3.0 + rng.uniform(0, 1.4)
            while y < 20:
                kind = "cab" if rng.random() < 0.6 else ("sedan", "hatch", "suv")[rng.integers(3)]
                out.append(car(sx + lane, y, north, kind,
                               CAB if kind == "cab" else LOOK.extra["cars"][rng.integers(8)], 0.86))
                y += rng.uniform(1.9, 2.8)
    return out if sides else []


# eye, target, fov, screen point of the target, hero cars (x, y, yaw, size), barrier scale
V = {
    # low and close: the barrier huge across the empty street, a cab sweeping across in front
    "a": ((1.5, -5.3, 1.05), (0.0, -1.0, 0.85), 50, (540, 1150), ((-0.85, -2.45, east, 1.15),), 1.55),
    # higher: barrier in front, the empty street behind it, both side streets flowing
    "b": ((0.5, -7.4, 4.6), (0.0, 0.6, 0.3), 52, (540, 1060), ((-3.0, -3.1, north, 1.0), (3.0, -1.9, north, 1.0)), 1.7),
    # from the corner: the barrier on a slant, two cabs racing past it
    "c": ((3.4, -4.3, 1.35), (-0.2, -0.8, 0.7), 48, (520, 1140), ((1.05, -2.5, east, 1.1), (-1.9, -2.1, east, 1.1)), 1.5),
    # at the corner: the barrier on 42nd, cabs streaming along the avenue in front of it
    "d": ((1.25, -9.6, 2.5), (0.0, -4.35, 0.9), 55, (540, 1175),
          ((-1.2, -5.85, east, 1.05), (0.62, -6.02, east, 1.05), (-0.35, -5.2, np.pi, 0.9), (1.6, -5.2, np.pi, 0.9)), 1.55),
    "e": ((2.7, -9.0, 1.75), (-0.1, -4.5, 0.85), 44, (540, 1150),
          ((-0.9, -5.95, east, 1.05), (1.25, -5.9, east, 1.05), (0.2, -5.2, np.pi, 0.95), (-2.1, -5.25, np.pi, 0.95)), 1.55),
}
BAR_Y = {"d": -4.4, "e": -4.4}  # staged for the cover: the barrier at the corner


def scene_for(key):
    eye, target, fov, at, hero, scale = V[key]

    class Poster(m.ThreeDScene):
        def construct(self):
            v = L.S(eye, target, fov, at)
            stage.aim(self, v, "city")
            self.camera.exposure *= 0.94
            stage.lights(self, L.ENV_CITY, "city")
            cars = flowing()
            mine = [car(x, y, yaw, size=s, color=CAB_COVER) for x, y, yaw, s in hero]
            self.add(city.ground(), city.towers(), H.skyline(), H.sky(v["theta"] + 180, centre=(0, 6)))
            self.add(C.fleet(cars + mine))
            by = BAR_Y.get(key, city.BARRIER_Y)
            row = city.barrier_row(by, half=city.MAIN / scale * 1.02, n=2, center=(0.0, by), scale=scale)
            self.add(row)
            for c in mine:
                self.add(*streaks(c))
            for sx in (-city.SIDE_X, city.SIDE_X):  # the video's green: these streets flow
                for dx in (-city.SIDE_HALF + 0.05, city.SIDE_HALF - 0.05):
                    y = np.linspace(-8, 22, 120)
                    self.add(K.band(np.c_[np.full_like(y, sx + dx), y, np.full_like(y, 0.03)], 0.04,
                                    LOOK.q("clear"), 0.9))
            for side in (-1, 1):
                for y in (1.6, 8.0):
                    self.add(town.prop("roads", "light_curved", side * (city.MAIN + 0.12), y,
                                       0.0 if side < 0 else np.pi, 1.9))
            base, height, width, turn, reach = L.STREET
            if key in BAR_Y:
                base = (-1.18, BAR_Y[key] + 0.45, 0)
            self.add(city.street_sign(base, height * (0.9 if key in BAR_Y else 1.12), width * 1.2, 90, yaw=np.radians(turn), reach=reach))
            self.wait(0.1)

    return Poster


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(scene_for(key), [0.0])[0.0].convert("RGB").save(out / f"plate_{key}.png")
    print(out / f"plate_{key}.png")
