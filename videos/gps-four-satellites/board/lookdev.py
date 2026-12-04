"""Look-dev and hero stills (final renderer) for the GPS video.

    python -m kit.stills videos/gps-four-satellites/board/lookdev.py HeroMeet end videos/gps-four-satellites/board/hero_s04.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import scenery as S
import world as W
from kit import captions, layout
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X = LOOK.extra
DEG = m.DEGREES
SATC = [LOOK.q("s1"), LOOK.q("s2"), LOOK.q("s3"), LOOK.q("s4")]


def aim(scene, target, eye_dir, fd, zoom, screen=(0.0, 0.0)):
    """Camera looking at `target` from direction eye_dir (unit, from target toward the eye);
    `target` lands at screen point `screen` (scene units)."""
    d = W.unit(eye_dir)
    phi, theta = np.arccos(np.clip(d[2], -1, 1)), np.arctan2(d[1], d[0])
    scene.set_camera_orientation(phi=phi, theta=theta, zoom=zoom, focal_distance=fd)
    from kit import three

    three.pin_to_screen(scene, np.asarray(target, float), np.asarray([*screen, 0.0]))


def fit(points, eye_dir, box=((-3.6, 3.0), (-1.6, 6.2))):
    """Near-orthographic framing: (target, zoom, screen) so `points` fill `box` (screen x range,
    y range in scene units) seen from eye_dir. Never rescales geometry, only the camera."""
    d = W.unit(eye_dir)
    th = np.arctan2(d[1], d[0])
    ph = np.arccos(np.clip(d[2], -1, 1))
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(ph) * np.cos(th), -np.cos(ph) * np.sin(th), np.sin(ph)])
    P = np.asarray(points, float)
    sx, sy = P @ right, P @ up
    (bx0, bx1), (by0, by1) = box
    zoom = min((bx1 - bx0) / max(np.ptp(sx), 1e-6), (by1 - by0) / max(np.ptp(sy), 1e-6))
    cx, cy = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2
    target = cx * right + cy * up + (P.mean(0) @ d) * d
    screen = ((bx0 + bx1) / 2, (by0 + by1) / 2)
    return target, zoom, screen


def setup(scene):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["exposure"]
    cam.bloom = X["bloom"]
    cam.ambient_occlusion = X["ssao"]
    scene.add(m.EnvironmentLight(intensity=X["env"]),
              m.SunLight(10 * W.SUN_DIR, color=X["sun_color"], intensity=X["sun_i"]))
    scene.add(S.stars(), S.earth(day_gain=X["day_gain"]), S.atmosphere())


def local_setup(scene):
    """Close-up on the ground: dusk sky dome, dark map-table ground with a km grid, town lights."""
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["exposure"]
    cam.bloom = X["bloom"]
    cam.ambient_occlusion = X["ssao"]
    scene.add(m.EnvironmentLight(intensity=X["env"]),
              m.SunLight(10 * W.SUN_DIR, color=X["sun_color"], intensity=X["sun_i"]))
    scene.add(S.dusk_sky(), S.ground_local(half_km=120, step_km=5), S.city_lights_local())


def caption(text):
    return captions.chunk_mobject(text.split(), None, LOOK.captions)


def rim(scene, center, radius, color, width=0.05, opacity=0.9):
    pts = S.silhouette_ring(center, radius, S.camera_position(scene))
    return S.tube(pts, color, radius=width, opacity=opacity, closed=True)


def you_dot(r=0.09):
    d = m.Sphere(center=W.USER + W.UP * 0.02, radius=r, resolution=(24, 12))
    d.set_fill(LOOK.q("you"), opacity=1).set_stroke(width=0)
    d.set_shade_in_3d(False) if hasattr(d, "set_shade_in_3d") else None
    return d


class HeroMeet(m.ThreeDScene):
    """S04/S06 hero: three satellites, their true-scale range spheres, the circle and the two points."""

    def construct(self):
        setup(self)
        P, Rr = W.SATS, W.RANGES
        near, far = W.three_spheres(P[:3], Rr[:3])
        c, n, r = W.two_spheres_circle(P[0], Rr[0], P[1], Rr[1])
        eye = W.unit(n + np.array([0.0, 0.0, 0.35]) - 0.6 * W.unit(np.cross(n, [0, 0, 1.0])))
        pts = [*P[:3], far, W.USER, W.USER - W.UP * W.R * 0.7]
        tgt, z, scr = fit(pts, eye)
        aim(self, tgt, eye, fd=200, zoom=z * 0.92, screen=scr)
        self.wait(0.02)
        for k in range(3):
            self.add(S.satellite(P[k], scale=1.1), S.beacon(P[k], SATC[k], 1.8, 0.5))
            self.add(S.shell(P[k], Rr[k], SATC[k], opacity=0.035))
            self.add(rim(self, P[k], Rr[k], SATC[k], width=0.11, opacity=0.9))
        self.add(S.tube(W.circle_points(c, n, r), LOOK.highlight, radius=0.1, closed=True))
        self.add(you_dot(0.35))
        far_dot = m.Sphere(center=far, radius=0.35, resolution=(24, 12)).set_fill(LOOK.highlight, 1).set_stroke(width=0)
        self.add(far_dot)
        self.add_fixed_in_frame_mobjects(caption("A third sphere cuts that circle").move_to(layout.CAPTION.center))
        self.wait(0.05)


class HeroGap(m.ThreeDScene):
    """S06 hero (B06.2): close on the ground; three clock-biased spheres meet at a false fix, the
    gold fourth sheet misses it; the red gap is the clock error made visible."""

    def construct(self):
        local_setup(self)
        rho = W.pseudoranges()
        q, miss = W.false_fix()
        eye = W.unit([0.25, -1.0, 0.36])
        tgt = W.USER + (q - W.USER) * 0.5
        aim(self, tgt, eye, fd=0.2, zoom=330.0, screen=(-0.45, -0.2))
        for k in range(4):
            self.add(S.tube(S.ground_trace(W.SATS[k], rho[k], half_km=22, around=q), SATC[k], radius=0.00014, taper=0.3))
        # the gap: from the false fix to the gold line, along the ground
        g = S.ground_trace(W.SATS[3], rho[3], half_km=22, around=q, n=400)
        hit = g[np.argmin(np.linalg.norm(g - q, axis=1))]
        self.add(S.tube([q + W.UP * 3e-5, hit], LOOK.q("error"), radius=0.0001))
        fx = m.Sphere(center=q, radius=0.00045, resolution=(16, 8)).set_fill(LOOK.highlight, 1).set_stroke(width=0)
        self.add(fx, m.Sphere(center=W.USER, radius=0.0004, resolution=(16, 8)).set_fill(LOOK.q("you"), 0.6).set_stroke(width=0))
        self.add_fixed_in_frame_mobjects(caption("That little gap is your clock error,").move_to(layout.CAPTION.center))
        self.wait(0.05)


class HeroHook(m.ThreeDScene):
    """S01 hero: close over the evening Earth, the blue dot, satellites glinting above."""

    def construct(self):
        setup(self)
        eye = W.unit([0.35, -1.0, 0.55])
        aim(self, W.USER, eye, fd=22, zoom=0.9, screen=(-0.4, -1.6))
        self.add(you_dot(0.06))
        for k in range(4):
            self.add(S.satellite(W.SATS[k], scale=0.9))
        self.wait(0.05)
