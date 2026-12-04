"""Props shared by the scenes after S01: the shortcut's booms, its paving cover and role lines
(the same builders as s01_hook.py, kept apart so S01's render cache stays valid), and a memo
cache for meshes rebuilt over time (a new mesh every frame leaks GPU memory)."""

import manimgx as m
import numpy as np

import shapes as G
import toy
from common import ease

_MEMO = {}


def memo(fn, *key):
    k = (fn.__name__,) + key
    if k not in _MEMO:
        _MEMO[k] = fn(*key)
    return _MEMO[k]


def lines_mob(frac, glow):
    return toy.role_lines("shortcut", frac, glow=glow)


def role(name, frac, width, glow):
    return toy.role_lines(name, frac, width=width, glow=glow)


def cover(frac):
    """Plaza paving lying over the shortcut's far part: frac 1 = none, 0 = all of it."""
    r = toy.ROADS["shortcut"]
    lo, hi = toy.JUNCTION_R + 0.05, r.length - toy.JUNCTION_R - 0.05
    s0 = lo + (hi - lo) * frac
    if frac >= 0.999:
        return m.Group()
    idx = (r.s >= s0) & (r.s <= hi)
    p = r.p[idx]
    if len(p) < 3:
        return m.Group()
    L, R = toy._offset(p, r.half + 0.09), toy._offset(p, -r.half - 0.09)
    n = len(p)
    V = np.vstack([np.c_[L, np.full(n, 0.02)], np.c_[R, np.full(n, 0.02)]])
    a = np.arange(n - 1)
    F = np.concatenate([np.stack([a, a + n, a + n + 1], 1), np.stack([a, a + n + 1, a + 1], 1)])
    g = m.Group(G.solid((V, F), toy.INK["plaza"], roughness=0.9))
    for side in (L, R):
        e = np.vstack([np.c_[side, np.full(n, 0.0)], np.c_[side, np.full(n, 0.021)]])
        g.add(G.solid((e, F), "#B99A78", roughness=0.9))
    for q in np.arange(s0 + 0.25, hi, 0.35):
        x, y, yaw = r.at(q)
        nv = np.array([-np.sin(yaw), np.cos(yaw)]) * (r.half + 0.09)
        g.add(G.solid(G.beam((x - nv[0], y - nv[1], 0.022), (x + nv[0], y + nv[1], 0.022), 0.02, 0.004), "#C9A985", lit=False))
    return g


def booms(open_a, open_b, lamp=False, sink=0.0):
    """The two barrier arms at the shortcut's ends (0 = down across the road, 1 = up); `sink`
    lowers the whole barrier into the ground (0.8 = gone)."""
    r = toy.ROADS["shortcut"]
    parts, lamps = [], []
    for s, sgn, k in ((1.65, 1, open_a), (r.length - 1.65, -1, open_b)):
        x, y, yaw = r.at(s)
        side = np.array([-np.sin(yaw), np.cos(yaw)])
        post = np.array([x, y]) + side * sgn * (r.half + 0.14)
        parts.append((G.box((*post, 0.17), (0.09, 0.09, 0.34)), "#4A4F5A"))
        ang = k * np.radians(80)
        L = 2 * r.half + 0.1
        dirv = -side * sgn
        base = np.array([*post, 0.32])
        tip = np.array([*(post + dirv * L * np.cos(ang)), 0.32 + L * np.sin(ang)])
        for j in range(6):
            a, b = base + (tip - base) * j / 6, base + (tip - base) * (j + 1) / 6
            parts.append((G.beam(a, b, 0.06, 0.06), "#E8473B" if j % 2 == 0 else "#FFFFFF"))
        lamps.append((G.box((*post, 0.38), (0.07, 0.07, 0.06)), "#FFB21A" if lamp else "#5A4A2A"))
    g = m.Group(G.coloured(parts, roughness=0.6), G.coloured(lamps, lit=False))
    return g.shift([0, 0, -sink]) if sink else g


def swing(x, t0, dur=0.45):
    """0 -> 1 with a small bounce at the end (a barrier arm)."""
    k = min(max((x - t0) / dur, 0.0), 1.0)
    return ease(k) + 0.08 * np.sin(np.pi * k) * (k > 0.7)


def ribbon(P, a, b, width=0.16, color="#FFFFFF", z=0.03):
    """A glowing strip along polyline P (N x 2) between arc lengths a and b (unlit)."""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    a, b = max(a, 0.0), min(b, s[-1])
    if b - a < 0.05:
        return m.Group()
    q = np.linspace(a, b, max(3, int((b - a) / 0.1)))
    p = np.c_[np.interp(q, s, P[:, 0]), np.interp(q, s, P[:, 1])]
    L, R = toy._offset(p, width / 2), toy._offset(p, -width / 2)
    n = len(p)
    V = np.vstack([np.c_[L, np.full(n, z)], np.c_[R, np.full(n, z)]])
    i = np.arange(n - 1)
    F = np.concatenate([np.stack([i, i + n, i + n + 1], 1), np.stack([i, i + n + 1, i + 1], 1)])
    c = np.tile(np.r_[G.rgb(color), 1.0], (len(V), 1))
    k = np.r_[np.linspace(0.15, 1.0, n)] ** 1.5  # a comet: bright head, fading tail
    c[:, :3] *= np.r_[k, k][:, None]
    return m.MeshMobject(V, F, vertex_colors=c)
