"""manifold3d -> ManimGX smoke tests (540x960, studio rig from kit.three).

  A  SteinmetzPBR  bicylinder (x-cylinder ^ y-cylinder), brushed gold, slow orbit
  B  SteinmetzCut  cut at z = 0.35 R: top = welded (cap smears), bottom = unwelded cap (crisp)
  C  MovingCut     the plane sweeps down; the solid is trimmed + rebuilt every frame
  D  MorphCut      Transform from the whole solid to the cut one (topology differs)

Run all + timings: .\\.venv\\Scripts\\python.exe lab\\manifold\\run_smoke.py
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).parent)]

import numpy as np
import manimgx as m

from kit import three
import meshlab as ml

m.config.pixel_width, m.config.pixel_height = 540, 960

R = 1.6           # cylinder radius (scene units); the solid is 2R wide
SEG = 128         # circular segments (multiple of 4: vertices on the axes)
GOLD, TEAL = "#D9A441", "#3FB8AF"

with ml.timed("A build steinmetz"):
    SOLID = ml.steinmetz(R, SEG)


def setup(scene, phi=68, theta=-50, zoom=1.0):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = 1.1
    cam.bloom = 0.03
    cam.ambient_occlusion = 0.5
    scene.set_camera_orientation(phi=phi * m.DEGREES, theta=theta * m.DEGREES, zoom=zoom, focal_distance=30)
    three.rig(scene, "studio", key=(4, -3, 6), env=0.8)


def cut_pieces(h: float, sharp=30.0, unweld_cap=True):
    """Bottom piece (z <= h) with a teal cap, as arrays + colours."""
    with ml.timed("trim_by_plane"):
        bottom = SOLID.trim_by_plane((0, 0, -1), -h)
    with ml.timed("arrays (calculate_normals+to_mesh)"):
        V, F = ml.arrays(bottom, sharp)
    with ml.timed("cap mask + unweld + colours"):
        cap = ml.plane_faces(V, F, (0, 0, 1), h)
        if unweld_cap:
            V, F = ml.unweld(V, F, cap)
        cols = ml.two_tone(V, F, cap, GOLD, TEAL)
    return V, F, cols


class SteinmetzPBR(m.ThreeDScene):
    def construct(self) -> None:
        setup(self)
        with ml.timed("A arrays"):
            V, F = ml.arrays(SOLID, 30.0)
        with ml.timed("A MeshMobject"):
            mob = ml.mobject(V, F, GOLD, material=three.material("brushed"))
        self.add(mob)
        self.begin_ambient_camera_rotation(rate=0.25)
        self.wait(3)


class SteinmetzCut(m.ThreeDScene):
    def construct(self) -> None:
        # rows, top to bottom:
        #  1 fully welded (no split at all), cut at 0.35 R      -> cap edge smeared
        #  2 split at 30 deg only, cut at 0.88 R (edge ~28 deg)  -> still smeared
        #  3 split at 30 deg + cap unwelded, cut at 0.88 R       -> crisp
        setup(self, phi=58, theta=-55, zoom=0.62)
        mat = three.material("brushed")
        rows = ((4.6, 0.35, None, False), (0.0, 0.88, 30.0, False), (-4.6, 0.88, 30.0, True))
        for dz, frac, sharp, unweld_cap in rows:
            V, F, cols = cut_pieces(frac * R, sharp=sharp, unweld_cap=unweld_cap)
            mob = ml.mobject(V, F, colors=cols, material=mat).shift((dz - frac * R) * m.OUT)
            self.add(mob)
        self.wait(1)


class MovingCut(m.ThreeDScene):
    def construct(self) -> None:
        setup(self, phi=60, theta=-50, zoom=0.95)
        mat = three.material("brushed")
        h = m.ValueTracker(0.95 * R)

        def draw():
            V, F, cols = cut_pieces(h.get_value())
            with ml.timed("C MeshMobject"):
                return ml.mobject(V, F, colors=cols, material=mat)

        def plane():
            s = 2 * R + 0.8
            sq = m.Square(side_length=s).set_fill(TEAL, opacity=0.10).set_stroke(TEAL, width=2, opacity=0.8)
            return sq.shift(h.get_value() * m.OUT)

        solid = m.always_redraw(draw)
        sheet = m.always_redraw(plane)
        self.add(solid, sheet)
        self.play(h.animate.set_value(-0.95 * R), run_time=3, rate_func=m.smooth)
        self.wait(0.5)


class MorphWarp(m.ThreeDScene):
    """Same topology both ends (warp moves vertices only): Transform interpolates cleanly.
    Bicylinder -> the sphere inscribed in it (every vertex pushed out/in to radius R)."""

    def construct(self) -> None:
        setup(self, phi=60, theta=-50, zoom=0.95)
        mat = three.material("brushed")
        # manifold merges each flat cylinder facet into long sliver strips: too few vertices to
        # bend. refine_to_length gives an even mesh; the 30-degree split keeps the creases crisp
        # and both ends still share F (split vertices just move together).
        with ml.timed("E refine_to_length + arrays"):
            V, F = ml.arrays(SOLID.refine_to_length(0.08 * R), 30.0)
        S = R * V / np.linalg.norm(V, axis=1, keepdims=True)
        ml.TIMES["E tris"].append(len(F) / 1000)  # (shown as 'ms' = thousands of triangles)
        a = ml.mobject(V, F, GOLD, material=mat)
        b = ml.mobject(S, F, GOLD, material=mat)
        self.add(a)
        self.wait(0.3)
        self.play(m.Transform(a, b), run_time=2)
        self.wait(0.3)


class MorphCut(m.ThreeDScene):
    def construct(self) -> None:
        setup(self, phi=60, theta=-50, zoom=0.95)
        mat = three.material("brushed")
        V, F = ml.arrays(SOLID, 30.0)
        whole = ml.mobject(V, F, colors=ml.two_tone(V, F, np.zeros(len(F), bool), GOLD, TEAL), material=mat)
        V2, F2, c2 = cut_pieces(0.0)
        cut = ml.mobject(V2, F2, colors=c2, material=mat)
        self.add(whole)
        self.wait(0.3)
        self.play(m.Transform(whole, cut), run_time=2)
        self.wait(0.3)
