"""The hardest assets first, each at the closest camera it will have and against its real set."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import cars as C
import city
import stage
import town
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
ENV = stage.env_hdr(HERE.parent / "build" / "env_morning.hdr")
ENV_CITY = stage.env_hdr(HERE.parent / "build" / "env_city.hdr", ((0.16, 0.13, 0.12), (0.42, 0.34, 0.28)))


class CityA(m.ThreeDScene):
    sign = ((-1.75, -0.2, 0), 2.35, 1.7)

    def construct(self):
        v = stage.camera(self, "city_hook")
        stage.lights(self, ENV_CITY, "city")
        self.add(city.ground(), city.towers(), C.fleet(city.traffic(gap_at_barrier=0.0)), city.barrier_row(city.BARRIER_Y, drop=0.9),
                 city.street_sign(*self.sign, v["phi"]))
        self.wait(0.1)


class CityB(CityA):
    """Barriers landed, the far lanes emptied, closer and lower."""

    def construct(self):
        v = stage.camera(self, "city_hook", phi=58, zoom=1.35, focal=18)
        stage.lights(self, ENV_CITY, "city")
        self.add(city.ground(), city.towers(), C.fleet(city.traffic(far="empty", side="flow")),
                 city.barrier_row(city.BARRIER_Y), city.street_sign(*self.sign, v["phi"]))
        self.wait(0.1)


class TownA(m.ThreeDScene):
    view = "town_wide"

    def construct(self):
        stage.camera(self, self.view)
        stage.lights(self, ENV)
        cars = []
        colors = LOOK.extra["cars"]
        for road in ("bridge_l", "long_l", "long_r", "bridge_r"):
            L = town.ROADS[road].length
            for i in range(4):
                x, y, z, yaw, pitch = town.place(road, L * (0.16 + 0.22 * i), 0.0 if road.startswith("bridge") else 0.15)
                cars.append(C.Car(x, y, z, yaw, 0.52, colors[(len(cars) * 3) % len(colors)], pitch=pitch))
        self.add(town.scenery(), C.fleet(cars))
        for name in ("bridge_l", "bridge_r"):
            self.add(town.strips(name, LOOK.q("bridge")))
        for name in ("long_l", "long_r"):
            self.add(town.strips(name, LOOK.q("long")))
        self.wait(0.1)


class TownB(TownA):
    view = "bridge_close"
