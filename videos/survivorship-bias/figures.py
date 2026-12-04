"""People as silhouettes: smooth bodies built from blended distance fields (no joints, no
seams), meshed by surface nets, then lit by hand: nearly black, with a cool edge from one side
and a warm one from the other. The light is baked into vertex colours, so it is exact.

Heads face -y (toward the camera) before any turn; z is up; the table top is at TABLE."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np

import world as W

TABLE = 0.45


# ── distance fields (negative inside) ───────────────────────────────────────────
def ellipsoid(p, c, r):
    q = p - np.asarray(c, float)
    r = np.asarray(r, float)
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / r**2, axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def cone(p, a, b, ra, rb):
    """A capsule that tapers from radius ra at a to rb at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)


def chain(p, points, radii, k=0.04):
    d = cone(p, points[0], points[1], radii[0], radii[1])
    for i in range(1, len(points) - 1):
        d = blend(d, cone(p, points[i], points[i + 1], radii[i], radii[i + 1]), k)
    return d


def rounded_box(p, c, half, r):
    q = np.abs(p - np.asarray(c, float)) - (np.asarray(half, float) - r)
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r


def blend(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def turned(p, degrees, pivot=(0.0, 0.05)):
    """Sample a field as if its part had been turned `degrees` about the vertical axis."""
    a = np.radians(-degrees)
    q = p.copy()
    x, y = p[..., 0] - pivot[0], p[..., 1] - pivot[1]
    q[..., 0] = pivot[0] + x * np.cos(a) - y * np.sin(a)
    q[..., 1] = pivot[1] + x * np.sin(a) + y * np.cos(a)
    return q


# ── surface nets ────────────────────────────────────────────────────────────────
def mesh(field, lo, hi, step):
    """(vertices, triangles, normals) of the surface field = 0 inside the box lo..hi."""
    axes = [np.arange(lo[k], hi[k] + step, step) for k in range(3)]
    P = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
    D = np.concatenate([field(P[i : i + 24]) for i in range(0, len(axes[0]), 24)])
    shape = np.array(D.shape)
    cells = tuple(shape - 1)
    acc, count = np.zeros(cells + (3,)), np.zeros(cells)
    for a in range(3):
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[a], s1[a] = slice(0, -1), slice(1, None)
        d0, d1 = D[tuple(s0)], D[tuple(s1)]
        cross = (d0 < 0) != (d1 < 0)
        t = np.where(cross, d0 / np.where(cross, d0 - d1, 1), 0)
        X = P[tuple(s0)].copy()
        X[..., a] += t * step
        X *= cross[..., None]
        u, v = [k for k in range(3) if k != a]
        for du in (0, 1):
            for dv in (0, 1):
                s = [slice(None)] * 3
                s[u], s[v] = slice(du, du + cells[u]), slice(dv, dv + cells[v])
                acc += X[tuple(s)]
                count += cross[tuple(s)]
    active = count > 0
    index = -np.ones(cells, int)
    index[active] = np.arange(active.sum())
    V = acc[active] / count[active][:, None]
    F = []
    for a in range(3):
        u, v = (a + 1) % 3, (a + 2) % 3
        s0 = [slice(None)] * 3
        s1 = [slice(None)] * 3
        s0[a], s1[a] = slice(0, -1), slice(1, None)
        s0[u] = s1[u] = slice(1, -1)
        s0[v] = s1[v] = slice(1, -1)
        d0, d1 = D[tuple(s0)], D[tuple(s1)]
        where = np.argwhere((d0 < 0) != (d1 < 0))
        if not len(where):
            continue
        outward = d0[tuple(where.T)] < 0
        base = where.copy()
        base[:, u] += 1
        base[:, v] += 1
        corner = []
        for du, dv in ((-1, -1), (0, -1), (0, 0), (-1, 0)):
            c = base.copy()
            c[:, u] += du
            c[:, v] += dv
            corner.append(index[tuple(c.T)])
        q = np.stack(corner, 1)
        q[~outward] = q[~outward, ::-1]
        F.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]))
    F = np.concatenate(F)

    def gradient(Q):
        e = step * 0.4
        return np.stack([field(Q + np.eye(3)[k] * e) - field(Q - np.eye(3)[k] * e) for k in range(3)], -1) / (2 * e)

    g = gradient(V)
    V = V - (field(V) / np.maximum((g**2).sum(-1), 1e-9))[:, None] * g  # settle onto the surface
    N = gradient(V)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return V, F, N


# ── the light, by hand ──────────────────────────────────────────────────────────
def shaded(V, F, N, eye=(0.0, -20.0, 4.9), base="#070810", cool=("#6F9CFF", 1.0), warm=("#FFAE5C", 1.0),
           front=0.07, fog=None, fog_k=0.0, sharp=2.4):
    view = np.asarray(eye, float) - V
    view /= np.linalg.norm(view, axis=1, keepdims=True)
    graze = np.clip(1 - np.abs((N * view).sum(1)), 0, 1)
    col = np.tile(W.rgb(base), (len(V), 1))

    def edge(direction, color, strength, power, floor_):
        L = np.asarray(direction, float)
        L = L / np.linalg.norm(L)
        facing = np.clip(N @ L + 0.1, 0, 1) / 1.1
        return W.rgb(color)[None] * (strength * facing * (floor_ + (1 - floor_) * graze**power))[:, None]

    col += edge((0.9, 0.40, 0.35), cool[0], cool[1], sharp, 0.035)
    col += edge((-0.75, 0.45, 0.55), warm[0], warm[1], sharp, 0.03)
    col += W.rgb("#7A4A2C")[None] * (front * np.clip(N @ (np.array([-0.55, -0.72, 0.42])), 0, 1) ** 2)[:, None]
    if fog is not None:
        col = col * (1 - fog_k) + W.rgb(fog)[None] * fog_k
    return m.MeshMobject(V, F, vertex_colors=np.c_[np.clip(col, 0, 1), np.ones(len(V))])


# ── the speaker ─────────────────────────────────────────────────────────────────
BODY_TURN, HEAD_TURN = -22.0, -66.0


def _head(p):
    skull = ellipsoid(p, (0, 0.06, 3.07), (0.37, 0.43, 0.45))
    face = ellipsoid(p, (0, -0.10, 2.90), (0.29, 0.33, 0.34))
    d = blend(skull, face, 0.12)
    d = blend(d, chain(p, [(0, 0.0, 2.70), (0, -0.25, 2.66), (0, -0.34, 2.665)], [0.17, 0.11, 0.085]), 0.10)  # jaw, chin
    d = blend(d, cone(p, (-0.17, -0.34, 3.09), (0.17, -0.34, 3.09), 0.065, 0.065), 0.07)  # brow
    d = blend(d, chain(p, [(0, -0.39, 3.05), (0, -0.50, 2.90), (0, -0.505, 2.865), (0, -0.40, 2.85)], [0.035, 0.05, 0.05, 0.04], 0.025), 0.035)
    d = blend(d, ellipsoid(p, (0, -0.395, 2.785), (0.10, 0.065, 0.032)), 0.025)  # lips
    d = blend(d, ellipsoid(p, (0, -0.385, 2.730), (0.095, 0.062, 0.030)), 0.02)
    hair = blend(ellipsoid(p, (0, 0.10, 3.28), (0.40, 0.46, 0.31)), ellipsoid(p, (0.02, -0.20, 3.42), (0.24, 0.25, 0.14)), 0.12)
    hair = blend(hair, ellipsoid(p, (0, 0.28, 3.0), (0.34, 0.25, 0.34)), 0.12)
    return blend(d, hair, 0.04)


def _speaker(p):
    b = turned(p, BODY_TURN)
    chest = ellipsoid(b, (0, 0.10, 1.66), (0.74, 0.43, 0.66))
    belly = ellipsoid(b, (0, 0.14, 0.82), (0.56, 0.38, 0.72))
    d = blend(chest, belly, 0.32)
    for s in (-1, 1):
        d = blend(d, chain(b, [(s * 0.12, 0.13, 2.43), (s * 0.55, 0.12, 2.17), (s * 0.82, 0.09, 1.99)], [0.17, 0.19, 0.23], 0.1), 0.17)  # shoulder slope
        upper = chain(b, [(s * 0.86, 0.08, 1.93), (s * 1.06, -0.04, 1.37), (s * 1.17, -0.34, 0.70)], [0.245, 0.205, 0.17], 0.06)
        fore = chain(b, [(s * 1.17, -0.34, 0.70), (s * 0.80, -0.72, 0.64), (s * 0.30, -1.00, 0.60)], [0.185, 0.14, 0.092], 0.05)
        d = blend(d, blend(upper, fore, 0.05), 0.075)
    palm = ellipsoid(b, (0.02, -1.08, 0.605), (0.25, 0.17, 0.125))  # hands clasped
    for s in (-1, 1):
        palm = blend(palm, chain(b, [(s * 0.24, -1.03, 0.62), (s * 0.05, -1.15, 0.70), (-s * 0.07, -1.18, 0.67)], [0.085, 0.06, 0.045]), 0.035)
    d = blend(d, palm, 0.05)
    neck = cone(b, (0, 0.09, 2.30), (0, 0.04, 2.80), 0.215, 0.175)
    d = blend(d, neck, 0.09)
    hood = ellipsoid(b, (0, 0.36, 2.25), (0.46, 0.26, 0.27))
    d = blend(d, hood, 0.12)
    ang = np.linspace(0, 2 * np.pi, 60)
    collar = np.stack([0.27 * np.cos(ang), 0.09 + 0.25 * np.sin(ang), 2.40 + 0.07 * np.sin(ang)], 1)
    d = blend(d, np.min([cone(b, collar[i], collar[i + 1], 0.062, 0.062) for i in range(len(collar) - 1)], axis=0), 0.045)
    d = np.maximum(d, (TABLE - 0.1) - p[..., 2])  # nothing below the table top
    return blend(d, _head(turned(p, HEAD_TURN)), 0.04)


def _chair(p):
    b = turned(p, BODY_TURN)
    back = rounded_box(b, (0, 0.78, 1.22), (0.86, 0.13, 0.98), 0.13)
    arm = np.minimum(*[rounded_box(b, (s * 1.0, 0.40, 0.75), (0.09, 0.52, 0.40), 0.08) for s in (-1, 1)])
    return np.maximum(np.minimum(back, arm), (TABLE - 0.1) - p[..., 2])


def _headset(p):
    h = turned(p, HEAD_TURN)
    t = np.linspace(0.02, np.pi - 0.02, 90)
    band = np.stack([0.47 * np.cos(t), np.full(len(t), 0.09), 3.01 + 0.62 * np.sin(t)], 1)
    d = np.min([cone(h, band[i], band[i + 1], 0.047, 0.047) for i in range(len(band) - 1)], axis=0)
    for s in (-1, 1):
        d = blend(d, ellipsoid(h, (s * 0.44, 0.08, 2.97), (0.13, 0.19, 0.235)), 0.03)
    return d


@lru_cache(maxsize=None)
def _speaker_meshes(step: float = 0.024):
    return (mesh(_speaker, (-1.7, -1.5, 0.32), (1.7, 1.0, 3.75), step),
            mesh(_chair, (-1.5, -0.7, 0.32), (1.5, 1.4, 2.35), 0.04),
            mesh(_headset, (-0.8, -0.8, 2.65), (0.8, 0.8, 3.75), 0.018))


def speaker(at=(0.0, 0.0, 0.0), eye=(0.0, -20.0, 4.9)) -> m.Group:
    body, chair, phones = _speaker_meshes()
    shift = np.asarray(at, float)
    return m.Group(
        shaded(chair[0] + shift, chair[1], chair[2], eye, base="#0A0A12", cool=("#5A7FE0", 0.55), warm=("#E0904A", 0.45), front=0.03),
        shaded(body[0] + shift, body[1], body[2], eye, cool=("#86ADFF", 2.2), warm=("#FFB262", 2.7), front=0.13, sharp=1.7),
        shaded(phones[0] + shift, phones[1], phones[2], eye, base="#141722", cool=("#A9C4FF", 1.5), warm=("#FFD39A", 1.5), front=0.35))


# ── the others ──────────────────────────────────────────────────────────────────
def _listener(kind: int):
    """Head and shoulders of one standing person; the head is centred near z = 0."""
    width = (0.74, 0.62, 0.80, 0.66, 0.70)[kind]
    head_r = (0.33, 0.31, 0.34, 0.30, 0.32)[kind]

    def f(p):
        d = ellipsoid(p, (0, 0.0, 0.02), (head_r * 0.9, head_r, head_r * 1.2))
        d = blend(d, ellipsoid(p, (0, -0.07, -0.16), (head_r * 0.68, head_r * 0.75, head_r * 0.62)), 0.1)
        for s in (-1, 1):
            d = blend(d, ellipsoid(p, (s * head_r * 0.9, 0.0, -0.01), (0.05, 0.08, 0.1)), 0.03)  # ears
        if kind == 0:  # short crop
            d = blend(d, ellipsoid(p, (0.02, 0.03, 0.20), (head_r * 0.98, head_r * 1.05, head_r * 0.75)), 0.04)
        elif kind == 1:  # bob
            d = blend(d, ellipsoid(p, (0, 0.06, 0.06), (head_r * 1.32, head_r * 1.1, head_r * 1.22)), 0.05)
        elif kind == 2:  # cap
            d = blend(d, ellipsoid(p, (0, 0.0, 0.23), (head_r * 1.05, head_r * 1.1, head_r * 0.6)), 0.03)
            d = blend(d, ellipsoid(p, (0.20, -0.2, 0.20), (head_r * 0.85, head_r * 0.5, 0.05)), 0.03)
        elif kind == 3:  # bun
            d = blend(d, ellipsoid(p, (0.0, 0.05, 0.14), (head_r * 1.05, head_r * 1.08, head_r * 0.9)), 0.04)
            d = blend(d, ellipsoid(p, (0.03, 0.14, 0.48), (0.17, 0.17, 0.15)), 0.04)
        else:  # long hair
            d = blend(d, ellipsoid(p, (0, 0.05, 0.12), (head_r * 1.18, head_r * 1.12, head_r * 1.0)), 0.05)
            for s in (-1, 1):
                d = blend(d, cone(p, (s * head_r * 0.85, 0.08, 0.0), (s * head_r * 1.2, 0.08, -0.62), 0.15, 0.10), 0.09)
        d = blend(d, cone(p, (0, 0.03, -0.18), (0, 0.04, -0.55), head_r * 0.45, head_r * 0.55), 0.07)
        for s in (-1, 1):
            d = blend(d, chain(p, [(s * 0.1, 0.05, -0.50), (s * width * 0.62, 0.05, -0.72), (s * width, 0.04, -0.98)], [0.17, 0.2, 0.24], 0.1), 0.17)
            d = blend(d, chain(p, [(s * width, 0.04, -1.02), (s * (width + 0.08), 0.02, -1.9), (s * (width + 0.02), 0.0, -2.7)], [0.24, 0.18, 0.13], 0.06), 0.09)
        d = blend(d, ellipsoid(p, (0, 0.06, -1.35), (width * 0.92, 0.36, 0.66)), 0.2)
        d = blend(d, ellipsoid(p, (0, 0.08, -2.2), (width * 0.74, 0.32, 0.9)), 0.3)
        return np.maximum(d, -2.9 - p[..., 2])

    return f


@lru_cache(maxsize=None)
def _listener_mesh(kind: int):
    return mesh(_listener(kind), (-1.35, -0.65, -2.95), (1.35, 0.75, 0.75), 0.034)


def crowd(spots, eye=(0.0, -20.0, 4.9), seed=9) -> m.Group:
    """spots = (x, y, head height, scale, depth 0..1); each gets its own shape, turn and tilt."""
    rng = np.random.default_rng([W.SEED, seed])
    out = []
    for k, (x, y, z, s, far) in enumerate(spots):
        V, F, N = _listener_mesh(int(k * 3 + k // 5) % 5)
        a, tilt = rng.normal(0, 0.32), rng.normal(0, 0.06)
        Rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        Ry = np.array([[np.cos(tilt), 0, np.sin(tilt)], [0, 1, 0], [-np.sin(tilt), 0, np.cos(tilt)]])
        R = Ry @ Rz
        out.append(shaded(V @ R.T * s + [x, y, z], F, N @ R.T, eye, base="#06070E",
                          cool=("#5F86E8", 0.95 - 0.45 * far), warm=("#C98852", 0.55 - 0.35 * far), front=0.015,
                          fog="#141B3C", fog_k=0.55 * far))
    return m.Group(*out)
