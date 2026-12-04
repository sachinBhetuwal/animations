"""One frame of the video: which set stands, the camera, the light."""

from __future__ import annotations

import manimgx as m
import numpy as np
from manimgx import ManimColor

import stage
from common import CLOCK as T
from common import VIDEO, X, aim, smooth

b = T.b
b13, b21, b41, b45, b51, b52 = (b(x) for x in ("B01.3", "B02.1", "B04.1", "B04.5", "B05.1", "B05.2"))
TO_TOWN = T.w("B01.3", "but")  # the city starts to sink, the town to rise
TO_CITY = T.w("B05.2", "42nd") - 0.1
SWAP = 1.3


def town_share(t: float) -> float:
    """0: the city stands; 1: the town."""
    if t < b52:
        return float(np.clip((t - TO_TOWN) / SWAP, 0, 1))
    return 1 - float(np.clip((t - TO_CITY) / SWAP, 0, 1))


def _mix(a: str, b_: str, k: float):
    p, q = np.array(ManimColor(a).to_rgb()), np.array(ManimColor(b_).to_rgb())
    return ManimColor.from_rgb(tuple(p * (1 - k) + q * k))


class Director:
    def __init__(self, scene, rig, span):
        self.scene, self.rig = scene, rig
        t0, t1 = span
        self.city = self.town = None
        if t0 < TO_TOWN + SWAP or t1 > TO_CITY:
            from city_world import City

            self.city = City(scene)
        if t1 > TO_TOWN and t0 < TO_CITY + SWAP:
            from town_world import Town

            self.town = Town(scene, span)
        build = VIDEO / "build"
        env = (stage.env_hdr(build / "env_city.hdr", ((0.16, 0.13, 0.12), (0.42, 0.34, 0.28))),
               stage.env_hdr(build / "env_morning.hdr"))
        self.env = [m.EnvironmentLight(p, intensity=0.3) for p in env]
        self.key = m.SunLight(np.array((1.0, 0.0, 1.0)), shadows=True)
        self.rim = m.SunLight(np.array((0.0, 1.0, 1.0)), shadows=False)
        self.fill = m.SunLight(np.array((0.0, -1.0, 1.0)), color="#FFD3A0", intensity=0.0, shadows=False)
        self.which = None
        scene.add(self.key, self.rim, self.fill)

    def update(self, t: float):
        view = self.rig.at(t)
        aim(self.scene, view)
        k = town_share(t)
        if self.city:
            self.city.update(t, k)
        if self.town:
            dz = -1.8 * (1 - smooth(0.08, 0.66, k))
            self.town.update(t, view, dz, k > 0.08)
        self._light(t, k, view)
        # while the clearing street still lies over the town it would put the town in its shadow
        self.key.shadows = not (self.city and self.town and 0.08 < k < 0.4)

    def _light(self, t, k, view):
        kk = smooth(0.2, 0.8, k)
        which = int(k > 0.5)
        if which != self.which:
            if self.which is not None:
                self.scene.remove(self.env[self.which])
            self.scene.add(self.env[which])
            self.which = which
        city, town_ = X["light"]["city"], X["light"]["town"]

        def num(key):
            return np.array(city[key], float) * (1 - kk) + np.array(town_[key], float) * kk

        # the sun cools and drops a fifth while the jam is on
        dim = smooth(b41 + 0.25, b41 + 0.9, t) * (1 - smooth(b51 + 1.2, b51 + 3.0, t))
        self.env[which].intensity = float(num("env"))
        self.key.move_to(num("key"))
        self.key.light_color = _mix(_mix(city["color"], town_["color"], kk).to_hex(), "#CBD8F4", dim)
        self.key.intensity = float(num("i")) * (1 - 0.15 * dim)
        self.rim.move_to(num("rim"))
        self.rim.light_color = _mix(city["rim_color"], town_["rim_color"], kk)
        self.rim.intensity = float(num("rim_i"))

        # a warm kick from behind the camera while it rides behind your car
        one, skip = T.w("B03.2", "one"), T.w("B03.2", "skip")
        ride = smooth(one - 0.7, one - 0.2, t) * (1 - smooth(skip - 0.1, skip + 0.4, t))
        th = np.radians(view["theta"])
        self.fill.move_to(np.array([np.cos(th), np.sin(th), 0.7]) * 6)
        self.fill.intensity = 1.1 * ride

        cam = X["cam"]
        exposure = cam["city_exposure"] * (1 - kk) + cam["exposure"] * kk
        if b21 - 0.01 <= t < b21 + 1.2:  # the morning brightens
            exposure *= 0.93 + 0.07 * smooth(b21, b21 + 1.2, t)
        self.scene.camera.exposure = float(exposure)
