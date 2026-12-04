"""newton-moon realistic prop benches (ManimGX only; maps from assets\\media).

    python -m kit.stills videos/newton-moon/board/propbench.py EngineTest end videos/newton-moon/board/bench_engine.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import props as P
from kit import three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = "#000000"
DEG = m.DEGREES


def dirn(az, el):
    a, e = az * DEG, el * DEG
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def ground_test(size=20.0, reps=8):
    k = 2
    g = np.linspace(-size / 2, size / 2, k)
    X, Y = np.meshgrid(g, g)
    V = np.stack([X, Y, 0 * X], -1).reshape(-1, 3)
    UV = np.stack([(X + size / 2) / size * reps, (Y + size / 2) / size * reps], -1).reshape(-1, 2)
    tex = P.image("textures/leafy_grass_diff_2k.jpg", (1024, 1024))
    return P.mesh(V, P.grid_faces(k, k), uvs=UV, texture=tex, material="matte", roughness=1.0, reflectance=0.02)


class EngineTest(m.ThreeDScene):
    DOME = True
    KEYOFF = 4.0

    def construct(self):
        O = LOOK.extra["orchard"]
        az, el = 90.0, 22.0
        md = dirn(az, el)
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = 1.3
        cam.bloom = 0.08
        cam.ambient_occlusion = 0.7
        self.set_camera_orientation(phi=74 * DEG, theta=(az + 180) * DEG, zoom=1.0, focal_distance=9)
        cam.frame.move_to(np.array([0, 5.0, 1.5]))
        self.add(m.EnvironmentLight(str(P.sky_hdr(0.5)), intensity=1.0, shadows=False),
                 m.SpotLight(md * 60, toward=[0, 4, 0], color=O["key"], intensity=2.4 * 3600,
                             radius=2000, angle=14 * DEG, softness=0.3))
        if self.DOME:
            self.add(P.sky_dome(400))
        self.add(ground_test())
        box = m.Cube(side_length=1.0).set_color("#B08A60").move_to([0.8, 4.0, 0.5])
        box.set_material(m.Material(roughness=0.8))
        self.add(box)
        self.add(P.moon(9.0, md * 380, face=-md, lit=False, gain=1.4))
        self.wait(0.1)


def orchard_rig(scene, key_az=-150.0, key_el=35.0, key_i=2.6, env=0.6, exposure=1.4, look=(0, 0, 2.6)):
    O = LOOK.extra["orchard"]
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure
    cam.bloom = 0.10
    cam.ambient_occlusion = 0.8
    kd = dirn(key_az, key_el)
    look = np.asarray(look, float)
    scene.add(m.EnvironmentLight(str(P.sky_hdr(0.5)), intensity=env, shadows=False),
              m.SpotLight(look + kd * 60, toward=look, color=O["key"], intensity=key_i * 3600,
                          radius=3000, angle=40 * DEG, softness=0.5),
              m.SunLight(dirn(60, 25), color=O["rim"], intensity=0.25, shadows=False))
    scene.add(P.sky_dome(450))


class OrchardTree(m.ThreeDScene):
    """S01-style hero: the whole apple tree under the night sky, Moon upper right."""

    def construct(self):
        self.set_camera_orientation(phi=84 * DEG, theta=-90 * DEG, zoom=0.95, focal_distance=12)
        three.pin_to_screen(self, np.array([0, 0, 2.4]), np.array([0.0, -0.6]))
        orchard_rig(self, key_i=1.7, look=(0, 0, 2.4))
        hills = lambda X, Y: 2.0 * np.clip((Y - 10) / 30, 0, 1) ** 1.3 * (0.6 + 0.4 * np.sin(X * 0.09 + 1))
        self.add(P.ground(size=(100.0, 100.0), tile=2.5, hills=hills))
        self.add(P.grass(center=(0, -3, 0), size=(16, 18), n=220000, falloff=((0, -12), 7, 17),
                         keep=lambda Q: np.hypot(Q[:, 0], Q[:, 1]) > 0.3))
        tree = P.AppleTree(root=(0, 0, 0))
        self.add(tree.mobject())
        rng = np.random.default_rng(11)
        for row, y in enumerate([10.0, 17.0, 24.0, 31.0]):
            for x in np.arange(-21, 22, 7.0) + (row % 2) * 3.5:
                if abs(x) < 4 and y < 12:
                    continue
                pos = np.array([x + rng.normal(0, 0.6), y + rng.normal(0, 0.6), hills(np.array(x), np.array(y))])
                far = P.AppleTree(root=pos, seed=int(rng.integers(1e6)), max_level=2, leaves_per_spur=10,
                                  leaf_L=0.22, n_apples=0, scale=rng.uniform(0.8, 1.05))
                self.add(far.mobject(apples=False))
        md = dirn(80, 20)
        self.add(P.moon(10.0, md * 400, face=-md, lit=False, gain=1.4))
        self.wait(0.1)


class HouseBench(m.ThreeDScene):
    """The farmhouse at ~15 m, three-quarter view, moonlit, windows glowing."""

    def construct(self):
        self.set_camera_orientation(phi=84 * DEG, theta=-62 * DEG, zoom=0.42, focal_distance=22)
        three.pin_to_screen(self, np.array([0, 0, 3.4]), np.array([0.0, 0.0]))
        orchard_rig(self, key_az=-130, key_el=35, key_i=1.7, look=(0, 0, 3.0))
        house = P.Farmhouse(center=(0, 0, 0), yaw=0.0)
        self.add(P.ground(size=(100.0, 100.0), tile=2.5))
        self.add(P.grass(center=(4, -9, 0), size=(14, 14), n=150000, falloff=((5.5, -15), 6, 14)))
        self.add(house.mobject())
        for p in house.window_points()[:3]:
            self.add(m.PointLight(p, color="#FFB874", intensity=2.0, radius=10))
        t = P.AppleTree(root=(-7.5, -6, 0), seed=5)
        t.haze = 0.0
        self.add(t.mobject())
        md = dirn(95, 30)
        self.add(P.moon(10.0, md * 400, face=-md, lit=False, gain=1.4))
        self.wait(0.1)


def space_rig(scene, target, dist=40.0, angle=7.0, exposure=1.25):
    import world as W
    S = LOOK.extra["space"]
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure
    cam.bloom = 0.12
    cam.ambient_occlusion = 0.5
    sun = P.unit(np.array(S["sun"], float))
    target = np.asarray(target, float)
    scene.add(m.EnvironmentLight(intensity=0.06),
              m.SpotLight(target + sun * dist, toward=target, color=S["sun_color"], intensity=S["sun_i"] * dist ** 2,
                          radius=10 * dist, angle=angle * DEG, softness=0.3),
              m.SunLight(np.array(S["fill"], float), color=S["fill_color"], intensity=S["fill_i"], shadows=False))
    scene.add(P.star_dome(220))
    return sun


class SpaceFire(m.ThreeDScene):
    """Cannon on Newton's mountain firing over the Earth's limb."""

    def construct(self):
        top = P.summit()
        self.set_camera_orientation(phi=78 * DEG, theta=-104 * DEG, zoom=9.0, focal_distance=14)
        three.pin_to_screen(self, top + np.array([0.12, 0, 0.0]), np.array([0.0, 0.3]))
        space_rig(self, (0, 0, 0))
        self.add(P.earth(lon0=-15))
        self.add(P.mountain())
        gun, muzzle, d = P.cannon(origin=top + [0, 0, 0], scale=0.12, recoil=0.08)
        self.add(gun)
        view = np.array([np.sin(80 * DEG) * np.cos(-100 * DEG), np.sin(80 * DEG) * np.sin(-100 * DEG), np.cos(80 * DEG)])
        self.add(P.smoke(muzzle, d, view, n=14, scale=0.12, age=0.8))
        self.add(P.sprite(muzzle + d * 0.06, 0.35, P.flash_texture(), view))
        eye = top + view * 14
        self.add(P.star_card(top - view * 30, eye, 9.0))
        self.add(m.PointLight(muzzle + d * 0.08, color="#FFB060", intensity=0.6, radius=1.0))
        self.wait(0.1)


class EngineTestNoDome(EngineTest):
    DOME = False

