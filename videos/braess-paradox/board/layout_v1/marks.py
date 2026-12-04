"""The marks drawn on the model: your ring, arrows, trails, deck colours. Thin unlit lines."""

from __future__ import annotations

import manimgx as m
import numpy as np

import shapes as G
import town


def _flat(parts, color, opacity=1.0, lift=1.0):
    V, F = G.join(parts) if isinstance(parts, list) else parts
    c = np.clip(G.rgb(color) * lift, 0, 1)
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[c, opacity], (len(V), 1)))


def ring(x, y, z, r=0.36, color="#FFFFFF", width=0.035, opacity=1.0):
    t = np.linspace(0, 2 * np.pi, 73)
    inner = np.c_[x + (r - width) * np.cos(t), y + (r - width) * np.sin(t), np.full_like(t, z + 0.03)]
    outer = np.c_[x + r * np.cos(t), y + r * np.sin(t), np.full_like(t, z + 0.03)]
    return _flat(town._strip(outer, inner), color, opacity)


def route(legs, z_lift=0.2):
    """Points along (road, from, to) legs, distances as shares of each road."""
    pts = []
    for name, a, b in legs:
        path = town.ROADS[name]
        for k in np.linspace(a, b, max(4, int(abs(b - a) * path.length / 0.05))):
            s = k * path.length
            p, _ = path.at(s)
            pts.append([p[0], p[1], town.deck_z(name, s) + z_lift])
    p = np.array(pts)
    return p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-4]]


def band(points, half, color, opacity=1.0, fade=False):
    """A flat ribbon along points; `fade` makes its tail clear."""
    p = np.asarray(points, float)
    d = np.gradient(p[:, :2], axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    side = np.c_[-d[:, 1], d[:, 0], np.zeros(len(p))]
    V, F = town._strip(p + side * half, p - side * half)
    a = np.linspace(0, 1, len(p)) ** 1.4 if fade else np.ones(len(p))
    C = np.c_[np.tile(G.rgb(color), (len(V), 1)), np.r_[a, a] * opacity]
    return m.MeshMobject(V, F, vertex_colors=C)


def arrow(points, color, half=0.055, head=0.28, opacity=0.96):
    """A thin line with a pointed head, with a dark edge under it so it reads on grass and road."""
    p = np.asarray(points, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    cut = max(int(np.searchsorted(s, s[-1] - head * 0.9)), 2)
    tip = p[-1]
    base = p[cut - 1]
    d = (tip - base)[:2] / np.linalg.norm((tip - base)[:2])
    side = np.r_[-d[1], d[0], 0]

    def point(grow, dz):
        V = np.array([tip + np.r_[d, 0] * grow * 2, base + side * (head * 0.55 + grow), base - side * (head * 0.55 + grow)])
        return V + [0, 0, dz]

    under = m.Group(band(p[:cut] - [0, 0, 0.012], half + 0.028, "#0E1A24", 0.6),
                    _flat((point(0.035, -0.012), np.array([[0, 1, 2]])), "#0E1A24", 0.6))
    return m.Group(under, band(p[:cut], half, color, opacity), _flat((point(0, 0), np.array([[0, 1, 2]])), color, opacity))


def deck(name, color, opacity=0.5):
    """A wash of colour on a bridge deck: jammed or clear."""
    path = town.ROADS[name]
    L, R = town.ribbon(name, 0.36, path.length - 0.36, town.WIDTH[name] / 2 - 0.01, lift=0.006)
    return _flat(town._strip(L, R), color, opacity)


def dim(name, opacity=0.55):
    """A road greyed out."""
    path = town.ROADS[name]
    L, R = town.ribbon(name, 0.3, path.length - 0.3, town.WIDTH[name] / 2 + 0.07, lift=0.008)
    return _flat(town._strip(L, R), "#6F7A62", opacity)
