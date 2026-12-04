"""The podcast corner at night: the speaker at a wooden table with the mic and the 4:00 clock,
acoustic foam and an ON AIR box behind, and in the dark the people nobody interviews."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np

import figures as P
import world as W

PHI, THETA, ZOOM, FD = 82.0, -90.0, 1.28, 20.0
PIN = np.array([0.0, 0.0, 1.85])
EYE = tuple(PIN + FD * np.array([0.0, -np.sin(np.radians(PHI)), np.cos(np.radians(PHI))]))
FRONT = -13.0  # the table's front edge, below the frame


@lru_cache(maxsize=None)
def grille_texture(size: int = 512) -> np.ndarray:
    """Perforated steel: rows of punched holes."""
    yy, xx = np.mgrid[0:size, 0:size].astype(float)
    pitch = size / 26
    row = np.floor(yy / (pitch * 0.866))
    dx = np.mod(xx + (row % 2) * pitch / 2, pitch) - pitch / 2
    dy = np.mod(yy, pitch * 0.866) - pitch * 0.433
    r = np.sqrt(dx**2 + dy**2) / pitch
    hole = np.clip((0.34 - r) * 14, 0, 1)
    rim = np.exp(-((r - 0.39) / 0.05) ** 2)
    col = W.rgb("#9CA2AE")[None, None] * (1 - hole)[..., None] + W.rgb("#101218")[None, None] * hole[..., None]
    col = np.clip(col + 0.22 * rim[..., None], 0, 1)
    return W.frozen((np.dstack([col, np.ones_like(r)]) * 255).astype(np.uint8))


def microphone(tip, toward, s=0.8) -> m.Group:
    """A broadcast mic on a boom: its grille's tip at `tip`, pointing at `toward`."""
    tip = np.asarray(tip, float)
    ax = tip - np.asarray(toward, float)  # from the mouth back along the mic
    ax /= np.linalg.norm(ax)
    e1 = np.cross(ax, [0, 0, 1.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(ax, e1)
    n = 48
    t = np.linspace(0, 2 * np.pi, n)
    ring = lambda d, r: tip + s * (ax * d + r * (np.cos(t)[:, None] * e1 + np.sin(t)[:, None] * e2))
    profile = [(0.0, 0.02), (0.015, 0.12), (0.05, 0.21), (0.12, 0.265), (0.24, 0.285), (0.36, 0.285), (0.46, 0.275)]
    V = np.vstack([ring(d, r) for d, r in profile])
    uv = np.vstack([np.c_[t / (2 * np.pi) * 2.0, np.full(n, k / (len(profile) - 1) * 0.8)] for k in range(len(profile))])
    F = np.array([f for k in range(len(profile) - 1) for i in range(n - 1) for f in
                  ([k * n + i, k * n + i + 1, (k + 1) * n + i + 1], [k * n + i, (k + 1) * n + i + 1, (k + 1) * n + i])])
    grille = W.textured(V, F, np.mod(uv, 1.0001), grille_texture(), roughness=0.38, metallic=0.75, reflectance=0.7)
    body = W.loft([ring(d, r)[:-1] for d, r in ((0.46, 0.31), (0.54, 0.31), (0.60, 0.255), (1.22, 0.215), (1.36, 0.12))])
    metal = dict(metallic=0.85, roughness=0.34)
    parts = [grille, W.solid(body, "#23262E", **metal),
             W.solid([W._tube_mesh(ring(d, 0.318), 0.028 * s) for d in (0.47, 0.68)], "#C9A45C", **metal)]
    mount = tip + s * ax * 1.0
    elbow = mount + np.array([-0.55, 0.15, -0.95])
    foot = np.array([elbow[0] - 1.5, elbow[1] + 0.1, P.TABLE + 0.05])
    arm = [W._tube_mesh([mount + [0, 0, -0.2 * s], elbow], 0.05 * s),
           W._tube_mesh([mount + [-0.1 * s, 0, -0.34 * s], elbow + [-0.13, 0, -0.07]], 0.028 * s),
           W._tube_mesh([elbow, foot], 0.05 * s)]
    parts.append(W.solid(arm, "#3A3E48", **metal))
    parts += [W.solid(W.revolve_x(tuple(q), [(-0.09 * s, 0.11 * s), (0.09 * s, 0.11 * s)]), "#C9A45C", **metal)
              for q in (elbow, mount + [0, 0, -0.26 * s])]
    return m.Group(*parts)


def table(tex) -> m.Group:
    """A wooden table top with a thick front edge."""
    w = 17.0
    top = W.quad(w, 20.0, tex, (0, FRONT + 10.0, P.TABLE), roughness=0.34, ny=10)
    z0, z1 = P.TABLE - 0.34, P.TABLE
    V = np.array([[-w / 2, FRONT, z1], [w / 2, FRONT, z1], [w / 2, FRONT, z0], [-w / 2, FRONT, z0]])
    edge = W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 0.05], [0, 0.05]], float), tex, roughness=0.28)
    lip = W.solid(W._tube_mesh([[-w / 2, FRONT, z1], [w / 2, FRONT, z1]], 0.035), "#B07A48", metallic=0.3, roughness=0.35)
    return m.Group(top, edge, lip)


def mug(x, y) -> m.Group:
    z = P.TABLE
    outer = W.revolve_z((x, y, z), [(0.0, 0.25), (0.03, 0.285), (0.62, 0.30), (0.66, 0.285), (0.64, 0.262), (0.45, 0.255)])
    t = np.linspace(0, 2 * np.pi, 33)[:-1]
    V = np.vstack([np.c_[x + 0.258 * np.cos(t), y + 0.258 * np.sin(t), np.full(32, z + 0.50)], [x, y, z + 0.50]])
    F = np.array([[i, (i + 1) % 32, 32] for i in range(32)])
    a = np.linspace(-1.35, 1.35, 20)
    handle = np.c_[x + 0.29 + 0.20 * np.cos(a), np.full(20, y), z + 0.34 + 0.21 * np.sin(a)]
    return m.Group(W.solid(outer, "#C7CBD3", roughness=0.22, reflectance=0.7), W.solid((V, F), "#2A1409", roughness=0.15),
                   W.solid(W._tube_mesh(handle, 0.048), "#C7CBD3", roughness=0.22, reflectance=0.7),
                   W.quad(1.1, 0.75, W.shadow_texture(), (x - 0.05, y - 0.05, z + 0.008), lit=False))


@lru_cache(maxsize=None)
def notes_texture() -> np.ndarray:
    """A sheet of show notes: ruled lines of scribble."""
    h, w = 512, 400
    a = np.tile(np.array([214, 206, 188, 255], np.uint8), (h, w, 1))
    rng = np.random.default_rng([W.SEED, 33])
    for y in range(60, h - 40, 34):
        x = 40
        while x < w - 60 - (y % 3) * 40:
            ln = int(rng.integers(14, 52))
            a[y:y + 7, x:x + ln, :3] = (96, 90, 104)
            x += ln + 12
    return W.frozen(a)


def papers(x, y, turn=0.25) -> m.Group:
    z = P.TABLE
    sheet = W.quad(1.35, 1.75, notes_texture(), (0, 0, 0), roughness=0.8)
    sheet.rotate(turn, axis=m.OUT, about_point=m.ORIGIN).shift([x, y, z + 0.015])
    pen = [[x - 0.35, y - 0.55, z + 0.06], [x + 0.55, y + 0.2, z + 0.06]]
    return m.Group(sheet, W.solid(W._tube_mesh(pen, 0.04), "#1B2A4A", metallic=0.7, roughness=0.3))


def on_air(x, y, z) -> m.Group:
    sign = W.quad(1.9, 0.66, W.on_air_texture(), (0, 0, 0), lit=False).rotate(90 * m.DEGREES, axis=m.RIGHT, about_point=m.ORIGIN)
    sign.shift([x, y - 0.12, z])
    case = W.loft(list(W.box(x, y, z, 2.12, 0.18, 0.86, 0.04)))
    return m.Group(W.solid(case, "#14151C", metallic=0.6, roughness=0.35), sign,
                   W.billboard((x, y - 0.3, z), 3.8, 2.0, W.glow_texture("#FF5A40", 0.38), PHI, THETA))


@lru_cache(maxsize=None)
def veil_texture() -> np.ndarray:
    n = 128
    v = np.linspace(1, 0, n)
    a = np.clip(1 - v, 0, 1) ** 1.2 * 0.5
    col = np.tile(W.rgb("#0D1230"), (n, 8, 1))
    return W.frozen((np.dstack([col, np.tile(a[:, None], (1, 8))]) * 255).astype(np.uint8))


def veil(y, z0, z1) -> m.MeshMobject:
    V = np.array([[-11, y, z1], [11, y, z1], [11, y, z0], [-11, y, z0]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), veil_texture(), lit=False)


@lru_cache(maxsize=None)
def shade_texture() -> np.ndarray:
    """Darkness gathering toward the ceiling."""
    n = 128
    v = np.linspace(1, 0, n)  # 1 at the top row
    a = np.clip((v - 0.15) / 0.75, 0, 1) ** 1.1 * 0.93
    col = np.tile(W.rgb("#05060E"), (n, 8, 1))
    return W.frozen((np.dstack([col, np.tile(a[:, None], (1, 8))]) * 255).astype(np.uint8))


def gloom() -> m.MeshMobject:
    V = np.array([[-12, 9.0, 10.5], [12, 9.0, 10.5], [12, 9.0, 1.8], [-12, 9.0, 1.8]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), shade_texture(), lit=False)


def audience() -> list:
    """Three rows, each higher and dimmer than the one before; the middle is left to the speaker."""
    front = [(-3.15, 3.4, 2.10, 0.95), (-2.0, 3.9, 2.42, 0.92), (2.15, 3.6, 2.30, 0.97), (3.35, 3.2, 1.90, 0.93)]
    middle = [(x, 5.8 + 0.25 * (i % 2), h, 1.0) for i, (x, h) in enumerate(
        ((-3.9, 2.95), (-2.65, 3.20), (-1.25, 3.02), (0.55, 3.42), (1.75, 3.0), (3.0, 3.25), (4.25, 2.9)))]
    back = [(x, 8.1 + 0.2 * (i % 3), h, 1.02) for i, (x, h) in enumerate(
        ((-4.8, 3.75), (-3.35, 3.95), (-2.0, 3.7), (-0.6, 4.05), (0.9, 3.8), (2.35, 4.0), (3.8, 3.7), (5.1, 3.95)))]
    spots = [[(*q, far) for q in row] for row, far in ((back, 1.0), (middle, 0.55), (front, 0.0))]
    return [P.crowd(spots[0], EYE, seed=11), veil(7.2, 0.4, 5.2), P.crowd(spots[1], EYE, seed=12), veil(4.8, 0.4, 4.2),
            P.crowd(spots[2], EYE, seed=13)]


def lights(scene) -> None:
    scene.add(m.EnvironmentLight(intensity=0.16),
              m.SunLight(np.array([-2.0, -6.0, 5.0]), color="#8FA6FF", intensity=0.12, shadows=False),
              m.SpotLight((-3.6, -3.2, 5.2), toward=(-1.0, -1.6, P.TABLE), color="#FFB66A", intensity=80, radius=15, angle=0.62, softness=0.75),
              m.SpotLight((3.6, -1.0, 4.4), toward=(1.2, -2.0, P.TABLE), color="#7F9CFF", intensity=12, radius=11, angle=0.7, softness=0.8, shadows=False),
              m.PointLight((-3.4, 7.6, 5.4), color="#5D6CFF", intensity=9, radius=9),
              m.PointLight((4.2, 7.8, 4.2), color="#4F6AC8", intensity=5, radius=8),
              m.PointLight((0.2, 2.0, 4.6), color="#FFB060", intensity=3.0, radius=3.5))


def room(wood) -> m.Group:
    at = np.array([0.35, 0.1, 0.0])
    mouth = at + [-0.36, -0.12, 2.76]
    mic = microphone(mouth + [-0.27, -0.10, -0.03], mouth, 0.76)
    return m.Group(
        W.sky_dome(night=0.9), W.foam_wall(9.8, 24, -1.5, 13), gloom(), *audience(),
        W.billboard(at + [0.35, 1.5, 2.75], 4.6, 4.4, W.glow_texture("#FFA95C", 0.62), PHI, THETA),
        P.speaker(at, EYE), table(wood),
        W.contact((0.35, -0.55, P.TABLE + 0.006), 3.6, 1.7), mic,
        W.contact((-1.55, -1.85, P.TABLE + 0.01), 2.1, 1.0), W.alarm_clock(-1.55, -1.85, P.TABLE, 0.98, lit=True),
        mug(1.75, -2.35), papers(0.15, -2.9), on_air(1.75, 2.6, 4.75))
