"""Shared mesh, texture and camera helpers for every set in this video (z up).

loft/join build (vertices, triangles); solid/unlit/textured/quad/tube turn them into MeshMobjects.
cam_basis/billboard: camera-facing geometry (angles in degrees).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image

import manimgx as m
import manimgx_fonts

FONTS = Path(manimgx_fonts.__file__).parent
SEED = 1903


def rgb(c) -> np.ndarray:
    return np.array(m.ManimColor(c).to_rgb(), float)


def noise(h: int, w: int, cell: int, seed: int) -> np.ndarray:
    """Smooth value noise in 0..1 (bicubic upsampled random grid)."""
    r = np.random.default_rng([SEED, seed]).random((h // cell + 3, w // cell + 3))
    im = Image.fromarray((r * 255).astype(np.uint8)).resize(((w // cell + 3) * cell, (h // cell + 3) * cell), Image.BICUBIC)
    return np.asarray(im, float)[:h, :w] / 255


def fbm(h, w, cell, seed, octaves=5):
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


# ── mesh helpers ──────────────────────────────────────────────────────────────────────────
def loft(rings: list[np.ndarray], closed: bool = True, caps: bool = True):
    """Join equal-length point rings into a surface. Returns (V, F) wound outward."""
    n = len(rings[0])
    V = np.concatenate(rings)
    F = []
    for i in range(len(rings) - 1):
        for k in range(n if closed else n - 1):
            a, b = i * n + k, i * n + (k + 1) % n
            F += [[a, b, b + n], [a, b + n, a + n]]
    if caps:
        for i, flip in ((0, True), (len(rings) - 1, False)):
            c = len(V)
            V = np.vstack([V, rings[i].mean(0)])
            for k in range(n if closed else n - 1):
                a, b = i * n + k, i * n + (k + 1) % n
                F.append([c, b, a] if not flip else [c, a, b])
    F = np.array(F, np.int64)
    vol = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum()
    if vol < 0:
        F = F[:, ::-1]
    return V, F


def join(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        V.append(v)
        F.append(f + off)
        off += len(v)
    return np.concatenate(V), np.concatenate(F)


def solid(parts, color, metallic=0.0, roughness=0.6, reflectance=0.4, opacity=1.0, lit=True):
    V, F = join(parts) if isinstance(parts, list) else parts
    mob = m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[rgb(color), opacity], (len(V), 1)))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def unlit(parts, color, opacity=1.0, lift=1.0):
    V, F = join(parts) if isinstance(parts, list) else parts
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[np.clip(rgb(color) * lift, 0, 1), opacity], (len(V), 1)))


def textured(V, F, uvs, tex, roughness=0.6, reflectance=0.4, metallic=0.0, lit=True):
    mob = m.MeshMobject(V, F, uvs=uvs, texture=frozen(tex))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def quad(w, h, tex, center=(0, 0, 0), roughness=0.8, lit=True, nx=2, ny=2):
    """A textured rectangle in the xy plane."""
    xs, ys = np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, ny)
    X_, Y_ = np.meshgrid(xs, ys, indexing="xy")
    V = np.stack([X_, Y_, np.zeros_like(X_)], -1).reshape(-1, 3) + np.asarray(center, float)
    uv = np.stack([X_ / w + 0.5, 0.5 - Y_ / h], -1).reshape(-1, 2)
    F = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            F += [[a, a + 1, a + nx + 1], [a, a + nx + 1, a + nx]]
    return textured(V, np.array(F), uv, tex, roughness=roughness, lit=lit)


def _tube_mesh(points, radius, sides=8):
    p = np.asarray(points, float)
    p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9]]
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1]], [[1, 0, 0]])
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tan, a)
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = [p[i] + radius * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(p))]
    return loft(rings, caps=False)


def tube(points, color, radius=0.02, sides=8, opacity=1.0, lift=1.0):
    return unlit(_tube_mesh(points, radius, sides), color, opacity, lift)


# ── camera helpers ────────────────────────────────────────────────────────────────────────
def cam_basis(phi, theta):
    """Camera right, up and forward (angles in degrees)."""
    p, t = np.radians(phi), np.radians(theta)
    right = np.array([-np.sin(t), np.cos(t), 0.0])
    up = np.array([-np.cos(p) * np.cos(t), -np.cos(p) * np.sin(t), np.sin(p)])
    return right, up, -np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])


def billboard(center, w, h, tex, phi, theta):
    r, u, _ = cam_basis(phi, theta)
    c = np.asarray(center, float)
    V = np.array([c - r * w / 2 + u * h / 2, c + r * w / 2 + u * h / 2, c + r * w / 2 - u * h / 2, c - r * w / 2 - u * h / 2])
    uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)
