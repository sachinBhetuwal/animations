"""Shared 2D-layer tools for the scenes after S02 (S02 keeps its own copies so its approved render
stays valid): pinned items, fades, ink stamps, keyframed values, the paper twin of the traffic."""

import manimgx as m
import numpy as np

import common as K
import paper as PP
from common import ease


class Keys:
    """A value eased from one key to the next: keys are added in time order."""

    def __init__(self, v0):
        self.v0, self.k = np.atleast_1d(np.asarray(v0, float)), []

    def to(self, t0, dur, v):
        self.k.append((t0, max(dur, 1e-3), np.atleast_1d(np.asarray(v, float))))

    def __call__(self, t):
        v = self.v0
        for t0, dur, w in self.k:
            if t < t0:
                break
            v = v + (w - v) * ease((t - t0) / dur)
        return v


def fade(mobs, a):
    """Opacity a of every mob relative to how it was built. Never exactly 0: the engine forgets a
    shape that draws nothing, and errors when it is shown again ('unknown shape', 2026-11-30)."""
    a = max(a, 0.004)
    for mob in mobs:
        if isinstance(mob, m.ImageMobject):
            mob.set_opacity(a)
            continue
        for sub in mob.family_members_with_points():
            if not hasattr(sub, "_o"):
                sub._o = (sub.get_fill_opacity(), sub.get_stroke_opacity())
            sub.set_fill(opacity=sub._o[0] * a, family=False)
            sub.set_stroke(opacity=sub._o[1] * a, family=False)


class Item:
    """A pinned 2D mob shown at a screen point with a scale, or parked off screen."""

    def __init__(self, mob):
        self.mob, self.k = mob, 1.0
        self.home = mob.get_center().copy()
        mob.move_to([60.0, 0.0, 0.0])

    def show(self, p, k=1.0):
        if p is None or k <= 0:
            self.mob.move_to([60.0, 0.0, 0.0])
            return
        if abs(k - self.k) > 1e-6:
            self.mob.scale(max(k, 1e-3) / self.k)
            self.k = max(k, 1e-3)
        self.mob.move_to(p)


def stamp(t, t0, dur=0.16, over=0.3):
    """Ink stamp: a size from 1 + over down to 1, or 0 before t0."""
    if t < t0:
        return 0.0
    return 1.0 + over * (1 - ease((t - t0) / dur))


def paper_xy(route, s):
    """A spot on a route, on the paper: the route line, pulled into the node dots at junctions."""
    x, y = K.RT[route].xy(s)
    p = np.array([x, y])
    d = np.hypot(*(K.NODES - p).T)
    i = int(np.argmin(d))
    if d[i] < K.APPROACH:
        p = K.NODES[i] + (p - K.NODES[i]) * (d[i] / K.APPROACH) ** 2
    return PP.P(p)


HERO = (0.6, -2.75, 0.0)  # the paper view with the map left and the sums right (approved hero_s02)


def hero_to_paper(p):
    """A screen point of the hero layout, as a point printed on the paper."""
    z, ox, oy = HERO
    return np.array([(p[0] - ox) / z, (p[1] - oy) / z, 0.0])


class Stage:
    """Shows a changing set of cached meshes without ever removing one from the scene: unused ones
    sink 80 under the ground. (The engine frees shapes that leave the scene when the encoder is
    behind; a cached mesh added back later is then an 'unknown shape', seen 2026-11-30.)"""

    def __init__(self, group):
        self.g, self.all, self.up = group, {}, set()

    def show(self, mobs):
        want = {id(x): x for x in mobs}
        for k, x in want.items():
            if k not in self.all:
                self.all[k] = x
                self.g.add(x)
                self.up.add(k)
            elif k not in self.up:
                x.shift([0.0, 0.0, 80.0])
                self.up.add(k)
        for k in list(self.up):
            if k not in want:
                self.all[k].shift([0.0, 0.0, -80.0])
                self.up.discard(k)
