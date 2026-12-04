"""kit.meshes end to end (540x960, studio rig): the same checks as smoke.py, through the kit only.

  KitHero    cached bicylinder (256 segments), orbit
  KitCut     live_cut: plane sweeps down, cap teal, rebuilt each frame
  KitSlabs   slab stack: the bicylinder as 8 square-capped slices pulled apart
  KitMorph   morph_pair: bicylinder -> inscribed sphere

  .\\.venv\\Scripts\\python.exe lab\\manifold\\run_smoke.py --kit
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))

import numpy as np
import manimgx as m

from kit import meshes, three

m.config.pixel_width, m.config.pixel_height = 540, 960

R = 1.6
GOLD, TEAL = "#D9A441", "#3FB8AF"
CACHE = HERE / "cache"
SOLID = meshes.steinmetz(R, 2, 256)


def setup(scene, phi=62, theta=-50, zoom=0.95):
    cam = scene.camera
    cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", 1.1, 0.03, 0.5
    scene.set_camera_orientation(phi=phi * m.DEGREES, theta=theta * m.DEGREES, zoom=zoom, focal_distance=30)
    three.rig(scene, "studio", key=(4, -3, 6), env=0.8)


def bicylinder(r, segments):
    return meshes.to_mesh(meshes.steinmetz(r, 2, segments))


class KitHero(m.ThreeDScene):
    def construct(self) -> None:
        setup(self, phi=68)
        mesh = meshes.cached("bicyl", bicylinder, at=CACHE, r=R, segments=256)
        self.add(meshes.mobject(mesh, GOLD, "brushed"))
        self.begin_ambient_camera_rotation(rate=0.25)
        self.wait(3)


class KitCut(m.ThreeDScene):
    def construct(self) -> None:
        setup(self)
        z = m.ValueTracker(0.95 * R)
        sheet = m.always_redraw(lambda: m.Square(side_length=2 * R + 0.8)
                                .set_fill(TEAL, opacity=0.08).set_stroke(TEAL, width=2, opacity=0.8)
                                .shift(z.get_value() * m.OUT))
        self.add(meshes.live_cut(SOLID, z, GOLD, TEAL, "brushed"), sheet)
        self.play(z.animate.set_value(-0.95 * R), run_time=3, rate_func=m.smooth)


class KitSlabs(m.ThreeDScene):
    def construct(self) -> None:
        setup(self, phi=66, zoom=0.8)
        n = 8
        edges = np.linspace(-R, R, n + 1)
        slabs = []
        for z0, z1 in zip(edges[:-1], edges[1:]):
            mesh = meshes.cached("slab", lambda z0, z1: meshes.slab(SOLID, z0, z1), at=CACHE, z0=z0, z1=z1)
            slabs.append(meshes.mobject(mesh, GOLD, "brushed", {"top": TEAL, "bottom": TEAL}))
        group = m.Group(*slabs)
        self.add(group)
        self.wait(0.3)
        self.play(*(s.animate.shift(0.35 * (i - (n - 1) / 2) * m.OUT) for i, s in enumerate(slabs)), run_time=1.5)
        self.wait(0.5)


class KitMorph(m.ThreeDScene):
    def construct(self) -> None:
        setup(self)
        dense = meshes.to_mesh(meshes.refine(SOLID, 0.06 * R))
        a, b = meshes.morph_pair(dense, lambda V: R * V / np.linalg.norm(V, axis=1, keepdims=True))
        mob = meshes.mobject(a, GOLD, "brushed")
        self.add(mob)
        self.wait(0.3)
        self.play(m.Transform(mob, meshes.mobject(b, GOLD, "brushed")), run_time=2)
        self.wait(0.3)
