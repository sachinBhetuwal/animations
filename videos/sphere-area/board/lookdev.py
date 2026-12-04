"""Look-dev frame for Gate C: the hero objects lit, one band pair, formula, a caption chunk."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]  # the video (look.py) and the workspace (kit)

import manimgx as m
import numpy as np

from kit import captions, layout, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X = LOOK.extra


def hero(R: float):
    g = X["gold"]
    ball = m.Sphere(radius=R, resolution=(96, 48), checkerboard_colors=False)
    ball.set_fill(g["color"], opacity=1).set_stroke(width=0)
    ball.set_material(three.material("gold", roughness=g["roughness"]))
    gl = X["glass"]
    wall = three.open_tube(R * 1.015, -R, R, gl["color"], gl["opacity"])
    wall.set_material(three.material("glass", roughness=gl["roughness"], reflectance=gl["reflectance"]))
    rims = m.VGroup(three.ring(R * 1.015, R, gl["rim"], 2.5, 0.9), three.ring(R * 1.015, -R, gl["rim"], 2.5, 0.6))
    return ball, wall, rims


class LookDev(m.ThreeDScene):
    def construct(self) -> None:
        R = X["R"]
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = X["exposure"]
        cam.bloom = X["bloom"]
        cam.ambient_occlusion = X["ssao"]
        c = X["camera"]
        self.set_camera_orientation(phi=c["phi"] * m.DEGREES, theta=c["theta"] * m.DEGREES,
                                    focal_distance=c["focal_distance"])
        three.rig(self, "studio", key=X["key"], env=X["env"])
        three.pin_to_screen(self, m.ORIGIN, layout.STAGE_CORE.center)

        ball, wall, rims = hero(R)
        z0, z1 = 0.35 * R, 0.6 * R
        bg = X["band_gold"]
        sband = three.sphere_zone(R * 1.004, z0, z1, bg["color"], bg["opacity"])
        bt = X["band_teal"]
        cband = m.VGroup(three.open_tube(R * 1.03, z0, z1, bt["color"], bt["opacity"]),
                         three.ring(R * 1.03, z0, bt["color"], bt["edge"]),
                         three.ring(R * 1.03, z1, bt["color"], bt["edge"]))
        self.add(ball, sband, wall, cband, rims)

        # HUD: formula in TOP, counters, a caption chunk
        f = m.MathTex(r"4\pi r^2", font_size=LOOK.type_scale["formula"], color=LOOK.highlight)
        layout.place(f, "TOP")
        a1 = m.MathTex(r"2\pi r h", font_size=LOOK.type_scale["label"], color=LOOK.q("ball_area"))
        eq = m.MathTex("=", font_size=LOOK.type_scale["label"], color=LOOK.highlight)
        a2 = m.MathTex(r"2\pi r h", font_size=LOOK.type_scale["label"], color=LOOK.q("can_area"))
        counters = m.VGroup(a1, eq, a2).arrange(m.RIGHT, buff=0.25)
        x0, y0, x1, y1 = layout.STAGE.units
        counters.move_to([layout.STAGE.center[0], y0 + 0.45, 0])
        cap = captions.chunk_mobject(["have", "the", "same"], 1, LOOK.captions)
        self.add_fixed_in_frame_mobjects(f, counters, cap)
        self.wait(0.5)


class LookDevSafe(LookDev):
    """The same frame with the platform UI zones drawn over it."""

    def construct(self) -> None:
        super().construct()
        ov = layout.overlay()
        self.add_fixed_in_frame_mobjects(ov)
        self.wait(0.1)
