"""3D rework look-dev (pending approval): the PBR "strata" look and three hero test stills.

    python -m kit.stills videos/perlin-minecraft/board/lookdev3d.py LookDev3D end videos/perlin-minecraft/board/lookdev3d.png
    ... HeroHook / HeroS04 / HeroS06 -> board/hero_hook.png, hero_s04.png, hero_s06.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import blocks as B
import world as W
from kit import captions, layout
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
P = X["pbr"]
b = X["block"]
N, R = W.GRID, W.HERO_ROW
OFF = N * b / 2
HS = W.hero_heights()
HMAX = int(HS.max())
DEG = m.DEGREES
CORE = layout.STAGE_CORE.center


def setup(scene, phi, theta, zoom, focal, pin, screen):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = P["exposure"]
    cam.bloom = P["bloom"]
    cam.ambient_occlusion = P["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    scene.add(m.EnvironmentLight(intensity=P["env"]),
              m.SunLight(10 * B.moon_dir(), color="#FFE2B8", intensity=P["key_i"]),
              m.SunLight(np.array(P["rim"], float), color="#9CC0FF", intensity=P["rim_i"], shadows=False))
    from kit import three
    three.pin_to_screen(scene, pin, np.asarray(screen, float))
    scene.add(B.sky_dome(), B.ground_disc(), B.moon(), *B.far_mountains().values())


def caption(text):
    return captions.chunk_mobject(text.split(), None, LOOK.captions)


def skyline_pts(hs_row, y):
    pts = []
    for i, h in enumerate(hs_row):
        z = h * b + 0.01
        pts += [[i * b - OFF, y, z], [(i + 1) * b - OFF, y, z]]
    return B.round_corners(pts, 0.03)


def hook_field(rows=(0, N), water=True):
    kind = B.column_kinds(HS, hmax=HMAX)
    kind[:, : rows[0]] = B.AIR
    kind[:, rows[1]:] = B.AIR
    if water:
        sea = B.add_water(kind, P["sea"])
        sea[:, : rows[0]] = B.AIR
        sea[:, rows[1]:] = B.AIR
        kind = sea
    return B.voxels(kind, b, (-OFF, -OFF, 0.0))


class LookDev3D(m.ThreeDScene):
    """The look-dev frame: the hook's back half cut open, strata on the cut face, sea, the
    glowing noise line along the cut's skyline, title, caption."""

    def construct(self):
        setup(self, 62, -58, 0.95, 24, [0.15, 1.4, 1.2], CORE + np.array([0, 0.45, 0]))
        parts = hook_field(rows=(R, N))
        self.add(B.ground_slab(N * b + 0.5, (N - R) * b + 0.5, P["plinth"]).shift([0, (R + (N - R) / 2) * b - OFF, 0]))
        self.add(*parts.values())
        y = R * b - OFF - 0.02
        self.add(B.tube(skyline_pts(HS[:, R], y), Q("noise"), P["line_r"]))
        title = m.Text("Perlin noise", font=LOOK.font, font_size=LOOK.type_scale["title"], color=Q("noise"))
        layout.place(title, "TOP")
        self.add_fixed_in_frame_mobjects(title, caption("Layer two: the same noise,"))
        self.wait(0.2)


class HeroHook(m.ThreeDScene):
    """B01.1 end: the whole field, all four octaves, sea level, four lit octave dots."""

    def construct(self):
        setup(self, 60, -52, 0.8, 22, [0, 0, 1.0], CORE + np.array([0, 0.1, 0]))
        self.add(B.ground_slab(N * b + 0.6, N * b + 0.6, P["plinth"]))
        self.add(*hook_field().values())
        dots = m.VGroup(*[m.Dot(radius=0.1, color=Q(f"oct{k + 1}")) for k in range(4)]).arrange(m.RIGHT, buff=0.42)
        dots.move_to(layout.TOP.center)
        self.add_fixed_in_frame_mobjects(dots, caption("stacked four times."))
        self.wait(0.2)


class HeroS04(m.ThreeDScene):
    """B04.4 'Layer four: tiny bumps. Rocks.': the cut row as a real 3-deep block row seen
    almost side-on; the four octave lines float behind it as glowing tubes in depth, the
    yellow sum rides the skyline."""

    def construct(self):
        setup(self, 80, -74, 1.0, 30, [0, 0.4, 2.0], CORE + np.array([0, -0.2, 0]))
        kind = B.column_kinds(HS, hmax=HMAX)
        keep = np.zeros(N, bool); keep[R: R + 3] = True
        kind[:, ~keep] = B.AIR
        self.add(*B.voxels(kind, b, (-OFF, -OFF, 0.0)).values())
        y0 = R * b - OFF - 0.02
        self.add(B.tube(skyline_pts(HS[:, R], y0), Q("noise"), P["line_r"]))
        xs, _ = W.profile([0])
        top = (HMAX + 3) * b
        for k in range(4):
            _, ys = W.profile([k])
            yk = (R + 4) * b - OFF + 0.5 * k  # each layer a step further back
            zk = top + 0.55 * (3 - k)
            pts = np.c_[xs * b - OFF, np.full_like(xs, yk), zk + 0.35 * ys * b]
            self.add(B.tube(pts, Q(f"oct{k + 1}"), 0.026))
            # a faint glass rail under each strip: its zero line
            self.add(B.tube([[-OFF, yk, zk], [OFF, yk, zk]], Q(f"oct{k + 1}"), 0.008, opacity=0.35))
        self.add_fixed_in_frame_mobjects(caption("Layer four: tiny bumps."))
        self.wait(0.2)


class HeroS06(m.ThreeDScene):
    """B06.5 'cliffs and overhangs': a 3D cutaway of the density volume as real blocks (one block
    = one 4 × 4-block cell), stone under meadow and snow, sea in the air below Y 63, the cut face
    toward the camera, the ground line glowing along the front face."""

    def construct(self):
        cell = 4 * b  # true size: one cell = 4 blocks
        cols, rows, depth = 72, 96, 10
        c0, c1 = 14, 58  # the part of the slice the push-in frames
        r1 = 70  # up to Y ≈ 216
        dens = np.stack([W.slice_density(cols, rows, off=(W.SLICE_OFF[0] + 0.035 * d, W.SLICE_OFF[1] + 0.02 * d))
                         for d in range(depth)], 0)  # (depth, rows, cols)
        solid = (dens > 0).transpose(2, 0, 1)[c0:c1, :, :r1]  # (x, y=depth, z)
        Ys = W.Y_MIN + (np.arange(rows) + 0.5) / rows * (W.Y_MAX - W.Y_MIN)
        Yz = Ys[None, None, :r1]
        kind = np.where(solid, B.STONE, B.AIR).astype(np.int8)
        above = np.zeros_like(solid); above[:, :, :-1] = solid[:, :, 1:]
        surf = solid & ~above
        kind[surf & (Yz >= 63)] = B.MEADOW
        kind[surf & (Yz >= 150)] = B.ROCK
        kind[surf & (Yz >= 190)] = B.SNOW
        kind[(~solid) & (Yz < 63)] = B.WATER
        w = (c1 - c0) * cell
        org = (-w / 2, 0.0, 0.0)
        self.add(*B.voxels(kind, cell, org).values())
        # the ground line along the front face: top of each front column's top solid run
        pts = []
        for i in range(c1 - c0):
            col = solid[i, 0]
            ks = np.nonzero(col)[0]
            z = (ks.max() + 1) * cell + 0.03 if len(ks) else 0.0
            pts += [[org[0] + i * cell, -0.05, z], [org[0] + (i + 1) * cell, -0.05, z]]
        self.add(B.tube(B.round_corners(pts, 0.12), Q("noise"), 0.09))
        z63 = (np.searchsorted(Ys, 63)) * cell
        setup(self, 66, -60, 0.19, 60, [0, depth * cell / 2, z63 + 4], CORE + np.array([0, 1.0, 0]))
        self.add_fixed_in_frame_mobjects(caption("cliffs and overhangs."))
        self.wait(0.2)
