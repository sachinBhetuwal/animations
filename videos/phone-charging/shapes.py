"""Mesh and texture helpers for phone-charging. Every geometry builder returns (V, F)."""

from __future__ import annotations

from pathlib import Path

import manimgx as m
import manimgx_fonts
import numpy as np
from PIL import Image

SEED = 42
FONTS = Path(manimgx_fonts.__file__).parent


def font_file() -> str:
    bahnschrift = Path.home() / ".local/share/fonts/bahnschrift.ttf"
    if bahnschrift.exists():
        return str(bahnschrift)
    return str(next(FONTS.rglob("NotoSans[[]wght[]].ttf")))


def rgb(c) -> np.ndarray:
    return np.array(m.ManimColor(c).to_rgb(), float)


def hexa(c) -> str:
    return "#" + "".join(f"{int(np.clip(v, 0, 1) * 255 + 0.5):02X}" for v in c)


def mix(a, b, k: float) -> str:
    return hexa(rgb(a) * (1 - k) + rgb(b) * k)


def noise(h: int, w: int, cell: int, seed: int) -> np.ndarray:
    """Smooth value noise in 0..1."""
    gh, gw = h // cell + 3, w // cell + 3
    r = np.random.default_rng([SEED, seed]).random((gh, gw))
    im = Image.fromarray((r * 255).astype(np.uint8)).resize((gw * cell, gh * cell), Image.BICUBIC)
    return np.asarray(im, np.float32)[:h, :w] / 255


def fbm(h, w, cell, seed, octaves=4):
    out, amp, tot = 0, 1.0, 0.0
    for k in range(octaves):
        out = out + amp * noise(h, w, max(cell >> k, 1), seed + k)
        tot += amp
        amp *= 0.55
    return out / tot


def frozen(a: np.ndarray) -> np.ndarray:
    a = np.ascontiguousarray(a)
    a.setflags(write=False)
    return a


def rgba8(col: np.ndarray) -> np.ndarray:
    """A float (h, w, 3) picture as a frozen RGBA texture."""
    col = (np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8)
    return frozen(np.dstack([col, np.full(col.shape[:2], 255, np.uint8)]))


def outward(V, F):
    c = V - V.mean(0)
    vol = np.einsum("ij,ij->i", c[F[:, 0]], np.cross(c[F[:, 1]], c[F[:, 2]])).sum()
    return (V, F[:, ::-1]) if vol < 0 else (V, F)


def join(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def loft(rings, caps=True, hard_caps=False):
    n = len(rings[0])
    V = np.concatenate(rings).astype(float)
    F = []
    for i in range(len(rings) - 1):
        for k in range(n):
            a, b = i * n + k, i * n + (k + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
    if caps:
        for i, flip in ((0, True), (len(rings) - 1, False)):
            c = len(V)
            if hard_caps:
                V = np.vstack([V, rings[i], rings[i].mean(0)])
                base, c = c, c + n
            else:
                V = np.vstack([V, rings[i].mean(0)])
                base = i * n
            for k in range(n):
                a, b = base + k, base + (k + 1) % n
                F.append([c, b, a] if flip else [c, a, b])
    return outward(V, np.array(F, np.int64))


_QUADS = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def hexahedron(corners):
    """Eight corners (bottom ring then top ring, CCW seen from above), flat faces."""
    C = np.asarray(corners, float)
    V = np.concatenate([C[list(q)] for q in _QUADS])
    F = np.concatenate([np.array([[0, 1, 2], [0, 2, 3]]) + 4 * i for i in range(6)])
    return V, F


def box(center, size, yaw: float = 0.0, pitch: float = 0.0):
    cx, cy, cz = center
    w, d, h = np.asarray(size, float) / 2
    corners = np.array([
        [-w, -d, -h], [w, -d, -h], [w, d, -h], [-w, d, -h],
        [-w, -d,  h], [w, -d,  h], [w, d,  h], [-w, d,  h],
    ], float)
    if pitch != 0.0:
        cp, sp = np.cos(pitch), np.sin(pitch)
        Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        corners = corners @ Rp.T
    if yaw != 0.0:
        cy_, sy_ = np.cos(yaw), np.sin(yaw)
        Ry = np.array([[cy_, -sy_, 0], [sy_, cy_, 0], [0, 0, 1]])
        corners = corners @ Ry.T
    corners += np.array([cx, cy, cz])
    return hexahedron(corners)


def rounded_box(center, size, radius: float = 0.06, n_arc: int = 8, pitch: float = 0.0, yaw: float = 0.0):
    """A 3D bevelled/rounded box with crisp top and bottom caps (duplicate quadrant seam vertices removed)."""
    cx, cy, cz = center
    w, d, h = np.asarray(size, float) / 2
    r = min(radius, w * 0.45, d * 0.45)
    angles = np.linspace(0, np.pi / 2, n_arc)
    quads_xy = [
        (w - r, d - r, 0.0),
        (-w + r, d - r, np.pi / 2),
        (-w + r, -d + r, np.pi),
        (w - r, -d + r, 1.5 * np.pi),
    ]
    ring2d = []
    for qx, qy, a0 in quads_xy:
        for a in angles:
            ring2d.append([qx + r * np.cos(a0 + a), qy + r * np.sin(a0 + a)])
    ring2d = np.array(ring2d, float)
    b = min(r * 0.35, h * 0.30)
    rings = [
        np.c_[ring2d, np.full(len(ring2d), -h)],
        np.c_[ring2d, np.full(len(ring2d), h)],
    ]
    V, F = loft(rings, caps=True, hard_caps=True)
    if pitch != 0.0:
        cp, sp = np.cos(pitch), np.sin(pitch)
        Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        V = V @ Rp.T
    if yaw != 0.0:
        cy_, sy_ = np.cos(yaw), np.sin(yaw)
        Ry = np.array([[cy_, -sy_, 0], [sy_, cy_, 0], [0, 0, 1]])
        V = V @ Ry.T
    V += np.array([cx, cy, cz])
    return V, F


def beam(p, q, w: float, h: float):
    """A rectangular-section bar from p to q."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = (q - p) / (np.linalg.norm(q - p) + 1e-12)
    ref = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(ref, t)
    a /= np.linalg.norm(a) + 1e-12
    b = np.cross(t, a)
    ring = [(-a * w - b * h) / 2, (a * w - b * h) / 2, (a * w + b * h) / 2, (-a * w + b * h) / 2]
    return hexahedron([p + r for r in ring] + [q + r for r in ring])


def cyl(center, r: float, length: float, axis: str = "z", n: int = 18, r1: float | None = None):
    r1 = r if r1 is None else r1
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = []
    for off, rad in ((-length / 2, r), (length / 2, r1)):
        a, b, o = rad * np.cos(t), rad * np.sin(t), np.full(n, off)
        pts = {"z": (a, b, o), "y": (a, o, b), "x": (o, a, b)}[axis]
        rings.append(np.stack(pts, 1) + np.asarray(center, float))
    return loft(rings, caps=True, hard_caps=True)


def ring_prism(center, r_outer: float, r_inner: float, h: float, n: int = 6, yaw: float = 0.0):
    """A hollow polygonal/circular collar (e.g. hexagonal parking bay ring) centred at center."""
    cx, cy, cz = center
    t = np.linspace(0, 2 * np.pi, n, endpoint=False) + yaw
    co, so = r_outer * np.cos(t), r_outer * np.sin(t)
    ci, si = r_inner * np.cos(t), r_inner * np.sin(t)
    parts = []
    for k in range(n):
        k1 = (k + 1) % n
        corners = [
            [cx + ci[k],  cy + si[k],  cz - h / 2],
            [cx + co[k],  cy + so[k],  cz - h / 2],
            [cx + co[k1], cy + so[k1], cz - h / 2],
            [cx + ci[k1], cy + si[k1], cz - h / 2],
            [cx + ci[k],  cy + si[k],  cz + h / 2],
            [cx + co[k],  cy + so[k],  cz + h / 2],
            [cx + co[k1], cy + so[k1], cz + h / 2],
            [cx + ci[k1], cy + si[k1], cz + h / 2],
        ]
        parts.append(hexahedron(corners))
    return join(parts)


def sphere_mesh(center, r: float, nu: int = 20, nv: int = 12):
    """A UV sphere mesh (V, F) centred at center."""
    cx, cy, cz = center
    us = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    vs = np.linspace(-np.pi / 2 + 0.12, np.pi / 2 - 0.12, nv)
    rings = []
    for v in vs:
        cv, sv = np.cos(v), np.sin(v)
        rings.append(np.c_[cx + r * cv * np.cos(us), cy + r * cv * np.sin(us), np.full(nu, cz + r * sv)])
    return loft(rings, caps=True)


def tube(points, radius: float, sides: int = 10):
    p = np.asarray(points, float)
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12
    b = np.cross(tan, a)
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = [p[i] + radius * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(p))]
    return loft(rings, caps=True)


def tapered_spike(p0, p1, r0: float, r1: float = 0.008, sides: int = 6):
    """A sharp faceted crystal needle from p0 (radius r0) to p1 (radius r1)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d) + 1e-12
    t = d / L
    ref = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(t, ref)
    a /= np.linalg.norm(a) + 1e-12
    b = np.cross(t, a)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = []
    for s, rad in ((0.0, r0), (0.45, r0 * 0.68), (0.82, r0 * 0.32), (1.0, r1)):
        c = p0 + s * d
        ring = c + rad * (np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b)
        rings.append(ring)
    V, F = loft(rings, caps=True, hard_caps=True)
    # Flat-shade the facets so metallic crystal edges catch crisp specular highlights
    Vf = V[F].reshape(-1, 3)
    Ff = np.arange(3 * len(F), dtype=np.int64).reshape(-1, 3)
    return Vf, Ff


def solid(parts, color, roughness=0.5, metallic=0.0, reflectance=0.45, opacity=1.0, lit=True):
    V, F = join(parts) if isinstance(parts, list) else parts
    mob = m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[rgb(color), opacity], (len(V), 1)))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def coloured(parts_colors, roughness=0.55, metallic=0.0, reflectance=0.4, opacity=1.0, lit=True):
    """[((V, F), colour), …] as one mesh."""
    V, F = join([p for p, _ in parts_colors])
    C = np.concatenate([np.tile(np.r_[rgb(c), opacity], (len(p[0]), 1)) for p, c in parts_colors])
    mob = m.MeshMobject(V, F, vertex_colors=C)
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def textured(V, F, uv, tex, roughness=0.7, reflectance=0.35, metallic=0.0, lit=True):
    mob = m.MeshMobject(np.asarray(V, float), np.asarray(F), uvs=np.asarray(uv, float), texture=tex)
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def quad_parts(corners, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Four corners (top-left, top-right, bottom-right, bottom-left of the picture)."""
    return np.asarray(corners, float), np.array([[0, 2, 1], [0, 3, 2]]), np.asarray(uv, float)


def quads(list_of_quads, tex, **kw):
    V, F, U, off = [], [], [], 0
    for v, f, u in list_of_quads:
        V.append(v)
        F.append(f + off)
        U.append(u)
        off += len(v)
    return textured(np.concatenate(V), np.concatenate(F), np.concatenate(U), tex, **kw)
