"""Look-dev frame for Gate C: the hero block mountain lit in 3D, the yellow noise line on its cut,
the four octave colours, a slope arrow, the three map hues, a TOP title and a real caption chunk.

    python -m kit.stills videos/perlin-minecraft/board/lookdev.py LookDev end videos/perlin-minecraft/board/lookdev.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]  # the video (look.py, world.py) and the workspace (kit)

import manimgx as m
import numpy as np

import world as W
from kit import captions, layout, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X = LOOK.extra
Q = LOOK.q
b = X["block"]


def hero():
    """The hero terrain cut open along HERO_ROW (the B01.2 → S02 bridge): the back half stands,
    its cut face toward the camera, and the yellow noise line runs along the cut's skyline."""
    hs = W.hero_heights()
    r = W.HERO_ROW
    back = hs[:, r:]
    n = hs.shape[0]
    V, F, C = W.voxel_mesh(np.pad(back, ((0, 0), (0, n - back.shape[1]))), hmax=int(hs.max()))
    # voxel_mesh centres an n × n field; the padded zero columns add no faces
    V[:, 1] += r * b  # rows r… stay where they are in the full field
    keep = ~np.all(np.isclose(V[F][:, :, 2], 0), axis=1)  # drop zero-height tops of the padding
    mob = m.MeshMobject(V, F[keep], vertex_colors=C)
    mob.set_material(three.material(X["material"]["name"], roughness=X["material"]["roughness"]))
    off = n * b / 2
    pts = []
    for i in range(n):
        h = (hs[i, r] + 0.04) * b
        pts += [[i * b - off, r * b - off - 0.01, h], [(i + 1) * b - off, r * b - off - 0.01, h]]
    line = m.VMobject(stroke_color=Q("noise"), stroke_width=7).set_points_as_corners(pts)
    return mob, line


def legend():
    """One example of each colour role, as a row of small labelled chips."""
    items = [("noise", Q("noise")), ("slope", Q("slope")), ("1", Q("oct1")), ("2", Q("oct2")), ("3", Q("oct3")),
             ("4", Q("oct4"))]
    row1 = m.VGroup(*[m.VGroup(m.Line(m.LEFT * 0.18, m.RIGHT * 0.18, color=c, stroke_width=7),
                               m.Text(t, font=LOOK.font, font_size=24, color=c)).arrange(m.RIGHT, buff=0.08)
                      for t, c in items]).arrange(m.RIGHT, buff=0.22)
    maps = [("continent", Q("cont")), ("erosion", Q("erosion")), ("ridges", Q("pv")), ("stone", Q("stone")),
            ("fails", LOOK.accent)]
    row2 = m.VGroup(*[m.VGroup(m.Square(0.22, fill_color=c, fill_opacity=1, stroke_width=0),
                               m.Text(t, font=LOOK.font, font_size=24, color=LOOK.muted)).arrange(m.RIGHT, buff=0.08)
                      for t, c in maps]).arrange(m.RIGHT, buff=0.22)
    g = m.VGroup(row1, row2).arrange(m.DOWN, buff=0.15, aligned_edge=m.LEFT)
    if g.width > layout.STAGE_CORE.width:  # a key, not geometry: it may shrink to the region
        g.scale_to_fit_width(layout.STAGE_CORE.width)
    x0, y0, x1, y1 = layout.STAGE_CORE.units
    g.move_to([layout.STAGE_CORE.center[0], y0 + 0.1 + g.height / 2, 0])
    return g


class LookDev(m.ThreeDScene):
    def construct(self) -> None:
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = X["exposure"]
        cam.bloom = X["bloom"]
        cam.ambient_occlusion = X["ssao"]
        c = X["camera"]
        self.set_camera_orientation(phi=c["phi"] * m.DEGREES, theta=c["theta"] * m.DEGREES,
                                    focal_distance=c["focal_distance"], zoom=c.get("zoom", 1.0))
        three.rig(self, "studio", key=X["key"], env=X["env"])
        # the mountain's middle (half its peak height) sits a little above the STAGE_CORE centre
        three.pin_to_screen(self, [0, 1.4, 1.2], layout.STAGE_CORE.center + np.array([0, 0.45, 0]))

        mob, line = hero()
        self.add(mob, line)

        title = m.Text("Perlin noise", font=LOOK.font, font_size=LOOK.type_scale["title"], color=Q("noise"))
        layout.place(title, "TOP")
        cap = captions.chunk_mobject("Layer two: the same noise,".split(), None, LOOK.captions)
        self.add_fixed_in_frame_mobjects(title, legend(), cap)
        self.wait(0.5)


class LookDevSafe(LookDev):
    """The same frame with the platform UI zones drawn over it."""

    def construct(self) -> None:
        super().construct()
        self.add_fixed_in_frame_mobjects(layout.overlay())
        self.wait(0.1)
