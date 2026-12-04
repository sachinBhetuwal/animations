"""The Moon moving away, seen along the line of sight so it only gets smaller (never sideways):
Earth low and near, the Moon beyond it, a dotted line between; a thin ring keeps the Moon's old
size and '2 m' is written beside it. Used by S02 (B02.2) and S03 (B03.1). User note 2026-11-29.
"""

from __future__ import annotations

import numpy as np

import manimgx as m
import world as W
from common import DEG, NP, Q, S, Swap
from dotted import seen_line

PHI = 15.0  # as S02's space shot
M0 = W.moon_pos(PHI)
U = W.unit(M0)
EYE = -U * 7.0 + np.array([0.0, -8.0, 0.0])
TGT = U * 4.13 + np.array([0.0, 1.6, 0.0])
POSE = (EYE, TGT, 0.95)
S_END = 1.75  # the distance from the eye after '2 m' (hugely exaggerated)


def moon_at(s):
    return EYE + (M0 - EYE) * s


def _basis(at):
    n = W.unit(EYE - at)
    up = np.array([0.0, 0.0, 1.0])
    up = W.unit(up - n * (up @ n))
    return np.cross(up, n), up, n


class Recede:
    def __init__(self, scene, w):
        self.s, self.w = scene, w
        w.key.angle = 40 * DEG  # the Sun's cone is narrow: the receding Moon went dark outside it
        self.line, self.ring, self.label = Swap(scene), Swap(scene), Swap(scene)

    def set(self, s, line=1.0, upto=1.0, ring=0.0, label=0.0):
        c = moon_at(s)
        self.w.set_moon(PHI, extra=c - M0)
        a = U * S["R"] * 1.08
        b = c - W.unit(c - a) * S["moon_r"] * 1.25
        self.line.set(seen_line(EYE, a, b, 34, 0.0026, Q("path"), upto=upto, opacity=line) if line > 0.01 else None)
        right, up, n = _basis(M0)
        if ring > 0.01:
            t = np.linspace(0, 2 * np.pi, 97)
            r = S["moon_r"] * 1.06
            pts = M0 + r * (np.cos(t)[:, None] * right + np.sin(t)[:, None] * up)
            V, F, _ = NP.tube_blocks(pts, lambda u: 0.016 + 0 * u, 8, 3.0)
            self.ring.set(NP.mesh(V, F, colors=[1.0, 1.0, 1.0, 0.85 * ring], lit=False))
        else:
            self.ring.set(None)
        if label > 0.01:
            t = m.Text("2 m", font="Noto Sans", weight=m.BOLD, color="#FFFFFF")
            t.set_fill("#FFFFFF", opacity=label).set_stroke(width=0)
            t.scale_to_fit_height(0.55)
            t.move_to(np.zeros(3))
            t.apply_matrix(np.column_stack([right, up, n]), about_point=np.zeros(3))
            t.shift(M0 + right * (S["moon_r"] + 1.15))
            self.label.set(t)
        else:
            self.label.set(None)

    def remove(self):
        for sw in (self.line, self.ring, self.label):
            sw.set(None)
