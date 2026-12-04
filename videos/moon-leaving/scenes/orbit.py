"""moon-leaving S04-S06 space helpers: an atmosphere that keeps facing the camera, the spin arrow,
arcs on the orbit plane, and the Earth's spin (about the orbit's normal, +y: the Moon's sense).
"""

from __future__ import annotations

import numpy as np

import manimgx as m
import world as W
from common import NP, S, blank

Y = np.array([0.0, 1.0, 0.0])


class Atmo:
    """newton-moon's atmosphere sprite, re-aimed at the camera when it has turned > 2 deg."""

    def __init__(self, scene, C, center=lambda: np.zeros(3)):
        self.s, self.C, self.center = scene, C, center
        self.m, self.dir = None, None
        self.h = blank()
        self.h.add_updater(lambda _m: self.tick())
        scene.add(self.h)
        self.tick()

    def tick(self):
        d = W.unit(self.C.cur[0] - self.center())
        if self.dir is not None and float(d @ self.dir) > np.cos(np.radians(2)):
            return
        if self.m is not None:
            self.s.remove(self.m)
        self.m = NP.sprite(self.center() - d * 0.05, 2 * S["R"] / 0.8, NP.halo_texture(), d)
        self.dir = d
        self.s.add(self.m)

    def off(self):
        self.h.clear_updaters()
        if self.m is not None:
            self.s.remove(self.m)


def plane_arc(radius, a0_deg, a1_deg, center=(0, 0, 0), n=None):
    """Points on the orbit plane (x-z), angle from +z toward +x (the Moon's phi)."""
    n = n or max(8, int(abs(a1_deg - a0_deg) / 1.5))
    a = np.radians(np.linspace(a0_deg, a1_deg, n))
    return np.asarray(center, float) + np.stack([radius * np.sin(a), 0 * a, radius * np.cos(a)], 1)


def arc_line(radius, a0, a1, color, r=0.02, opacity=1.0, center=(0, 0, 0)):
    if abs(a1 - a0) < 0.5:
        return m.Group()
    pts = plane_arc(radius, a0, a1, center)
    V, F, U = NP.tube_blocks(pts, lambda t: r + 0 * t, 8, 3.0)
    return NP.mesh(V, F, colors=np.r_[W.rgb(color), opacity], lit=False)


def arc_arrow(radius, a0, a1, color, r=0.03, opacity=1.0, head=0.3, center=(0, 0, 0)):
    """An arrow along the orbit plane from angle a0 to a1 (head at a1)."""
    g = m.Group()
    if abs(a1 - a0) < 2:
        return g
    sgn = np.sign(a1 - a0)
    back = np.degrees(head * 0.9 / radius) * sgn
    g.add(arc_line(radius, a0, a1 - back, color, r, opacity, center))
    p = plane_arc(radius, a1, a1, center, n=2)[0]
    t = np.array([np.cos(np.radians(a1)), 0, -np.sin(np.radians(a1))]) * sgn
    g.add(NP.cone_head(p, t, head, r * 3.2, W.rgb(color), opacity=opacity))
    return g


class Spinner:
    """Turns a body about +y through the origin by an angle that only grows (deg)."""

    def __init__(self, *mobs):
        self.mobs = list(mobs)
        self.ang = 0.0

    def to(self, deg):
        d = deg - self.ang
        if abs(d) > 1e-6:
            for mob in self.mobs:
                mob.rotate(np.radians(d), axis=Y, about_point=np.zeros(3))
        self.ang = deg
