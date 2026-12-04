"""Dotted distance lines (the user's pick over an orbit arc, 2026-11-29)."""

from __future__ import annotations

import numpy as np

import manimgx as m
import world as W
from common import NP

_D, _UV, _F = NP.sphere_grid(6, 10)


def dots(points, radii, color, opacity=1.0):
    """Small unlit balls at `points`, each with its own radius."""
    if len(points) == 0 or opacity <= 0.01:
        return m.Group()
    V = (np.asarray(points)[:, None, :] + _D[None] * np.asarray(radii)[:, None, None]).reshape(-1, 3)
    F = (_F[None] + (np.arange(len(points)) * len(_D))[:, None, None]).reshape(-1, 3)
    return NP.mesh(V, F, colors=np.r_[W.rgb(color), opacity], lit=False)


def seen_line(eye, a, b, n, k_r, color, upto=1.0, opacity=1.0):
    """n dots from a to b, evenly spaced and equally big as seen from `eye` (for a line that runs far
    away from the viewer). k_r = dot radius per unit of distance; upto = how far it has drawn."""
    eye, a, b = (np.asarray(v, float) for v in (eye, a, b))
    da, db = np.linalg.norm(a - eye), np.linalg.norm(b - eye)
    ua, ub = (a - eye) / da, (b - eye) / db
    s = np.linspace(0, 1, n)[: max(0, int(round(n * upto)))]
    dist = da * (db / da) ** s
    u = ua + (ub - ua) * s[:, None]
    u /= np.linalg.norm(u, axis=1)[:, None]
    return dots(eye + u * dist[:, None], k_r * dist, color, opacity)
