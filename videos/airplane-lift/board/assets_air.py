"""Test stills of the three aircraft over the cloud sea.

    python -m kit.stills videos/airplane-lift/board/assets_air.py CessnaA end videos/airplane-lift/build/assets/cessna_a.png
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import aircraft as A
import skies
from kit import three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
DEG = m.DEGREES


class Still(m.ThreeDScene):
    phi, theta, zoom, focal = 70.0, -130.0, 1.1, 30.0
    pin = (0.0, 0.0, 0.0)
    sky = "day"
    roll = 0.0  # degrees about x

    def model(self):
        raise NotImplementedError

    def construct(self):
        cam = self.camera
        X = LOOK.extra["cam"]
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = X["exposure"], X["bloom"], X["ssao"]
        env = lambda k, d: float(os.environ.get(k, d))  # try a view without editing the file
        phi, theta, zoom = env("PHI", self.phi), env("THETA", self.theta), env("ZOOM", self.zoom)
        self.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=self.focal)
        three.pin_to_screen(self, np.array([env("PX", self.pin[0]), env("PY", self.pin[1]), env("PZ", self.pin[2])]), np.array([0.0, 0.4]))
        skies.flight_lights(self, self.sky, theta)
        self.add(skies.backdrop(self, self.sky, depth=14.0))
        mob = self.model()
        if self.roll:
            mob.rotate(self.roll * DEG, axis=m.RIGHT, about_point=m.ORIGIN)
        self.add(mob)


class CessnaA(Still):
    phi, theta, zoom, pin = 77.0, -132.0, 1.30, (0.35, 0.0, -0.15)

    def model(self):
        return A.cessna(0.9)


class CessnaB(Still):
    phi, theta, zoom, pin = 68.0, -62.0, 1.22, (0.45, 0.0, -0.1)
    sky = "warm"

    def model(self):
        return A.cessna(2.1)


class JetA(Still):
    phi, theta, zoom, pin = 60.0, -124.0, 1.22, (-0.1, 0.0, 0.15)

    def model(self):
        return A.jet()


class JetB(Still):
    """Rolled upside down: the belly."""

    phi, theta, zoom, pin = 64.0, -112.0, 1.17, (-0.2, 0.0, -0.1)
    sky = "high"
    roll = 180.0

    def model(self):
        return A.jet()


class PaperA(Still):
    phi, theta, zoom, pin = 58.0, -122.0, 1.38, (0.15, 0.0, -0.2)

    def model(self):
        return A.paper_plane()


class PaperB(Still):
    phi, theta, zoom, pin = 74.0, -50.0, 1.50, (0.4, 0.0, -0.2)
    sky = "high"

    def model(self):
        return A.paper_plane()
