"""Mesh and texture helpers for this video's two models. Every builder returns (V, F)."""

from __future__ import annotations

from pathlib import Path

import manimgx as m
import manimgx_fonts
import numpy as np
from PIL import Image

SEED = 42
FONTS = Path(manimgx_fonts.__file__).parent


def font_file() -> str:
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


# ── solids ───────────────────────────────────────────────────────────────────────────────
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
            if hard_caps:  # its own ring: a crisp edge round the end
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
    """Eight corners (bottom ring then top ring, counter-clockwise seen from above), flat faces."""
    C = np.asarray(corners, float)
    V = np.concatenate([C[list(q)] for q in _QUADS])
    F = np.concatenate([np.array([[0, 1, 2], [0, 2, 3]]) + 4 * i for i in range(6)])
    return V, F


def box(center, size, yaw: float = 0.0):
    cx, cy, cz = center
    w, d, h = np.asarray(size, float) / 2
    ring = np.array([[-w, -d], [w, -d], [w, d], [-w, d]])
    c, s = np.cos(yaw), np.sin(yaw)
    ring = ring @ np.array([[c, s], [-s, c]])
    lo = np.c_[ring + [cx, cy], np.full(4, cz - h)]
    hi = np.c_[ring + [cx, cy], np.full(4, cz + h)]
    return hexahedron(np.vstack([lo, hi]))


def beam(p, q, w: float, h: float):
    """A square-section bar from p to q."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    t = (q - p) / np.linalg.norm(q - p)
    ref = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(ref, t)
    a /= np.linalg.norm(a)
    b = np.cross(t, a)
    ring = [(-a * w - b * h) / 2, (a * w - b * h) / 2, (a * w + b * h) / 2, (-a * w + b * h) / 2]
    V, F = hexahedron([p + r for r in ring] + [q + r for r in ring])
    return V, F


def cyl(center, r: float, length: float, axis: str = "z", n: int = 16, r1: float | None = None):
    r1 = r if r1 is None else r1
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = []
    for off, rad in ((-length / 2, r), (length / 2, r1)):
        a, b, o = rad * np.cos(t), rad * np.sin(t), np.full(n, off)
        pts = {"z": (a, b, o), "y": (a, o, b), "x": (o, a, b)}[axis]
        rings.append(np.stack(pts, 1) + np.asarray(center, float))
    V, F = loft(rings, caps=True, hard_caps=True)
    return V, F


def arch(center, r: float, thick: float, depth: float, n: int = 14):
    """A half ring over a wheel, in the xz plane."""
    cx, cy, cz = center
    t = np.linspace(0, np.pi, n)
    rings = []
    for a in t:
        c, s = np.cos(a), np.sin(a)
        rings.append(np.array([[cx + (r - thick / 2) * c, cy - depth / 2, cz + (r - thick / 2) * s],
                               [cx + (r + thick / 2) * c, cy - depth / 2, cz + (r + thick / 2) * s],
                               [cx + (r + thick / 2) * c, cy + depth / 2, cz + (r + thick / 2) * s],
                               [cx + (r - thick / 2) * c, cy + depth / 2, cz + (r - thick / 2) * s]]))
    return loft(rings, caps=True, hard_caps=True)


def tube(points, radius: float, sides: int = 6):
    p = np.asarray(points, float)
    tan = np.gradient(p, axis=0)
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-12
    ref = np.where(np.abs(tan[:, 2:3]) < 0.9, [[0, 0, 1.0]], [[1.0, 0, 0]])
    a = np.cross(tan, ref)
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(tan, a)
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    rings = [p[i] + radius * (np.cos(t)[:, None] * a[i] + np.sin(t)[:, None] * b[i]) for i in range(len(p))]
    return loft(rings, caps=True)


# ── mobjects ─────────────────────────────────────────────────────────────────────────────
def solid(parts, color, roughness=0.7, metallic=0.0, reflectance=0.4, opacity=1.0, lit=True):
    V, F = join(parts) if isinstance(parts, list) else parts
    mob = m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[rgb(color), opacity], (len(V), 1)))
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def coloured(parts_colors, roughness=0.8, metallic=0.0, reflectance=0.35, opacity=1.0, lit=True):
    """[((V, F), colour), …] as one mesh."""
    V, F = join([p for p, _ in parts_colors])
    C = np.concatenate([np.tile(np.r_[rgb(c), opacity], (len(p[0]), 1)) for p, c in parts_colors])
    mob = m.MeshMobject(V, F, vertex_colors=C)
    if lit:
        mob.set_material(m.Material(metallic=metallic, roughness=roughness, reflectance=reflectance))
    return mob


def textured(V, F, uv, tex, roughness=0.85, reflectance=0.3, metallic=0.0, lit=True):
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


# ── the sky ──────────────────────────────────────────────────────────────────────────────
def sky_dome(radius=90.0, horizon="#E8D9C4", mid="#9CC2E4", top="#4E82C0", clouds=0.8, seed=7) -> m.MeshMobject:
    """A morning sky: warm horizon to blue, with soft cloud banks painted on its vertices."""
    nu, nv = 241, 120
    us = np.linspace(0, 2 * np.pi, nu)
    vs = np.radians(np.r_[np.linspace(-30, -4, 6), np.linspace(-3, 40, nv - 20), np.linspace(42, 90, 14)])
    U, V_ = np.meshgrid(us, vs, indexing="ij")
    P = np.stack([np.cos(V_) * np.cos(U), np.cos(V_) * np.sin(U), np.sin(V_)], -1) * radius
    deg = np.degrees(V_)
    stops = [(-30, horizon), (0, horizon), (6, mix(horizon, mid, 0.7)), (16, mid), (45, top), (90, mix(top, "#1B3A6B", 0.5))]
    el = [s[0] for s in stops]
    col = np.stack([np.interp(deg, el, [rgb(s[1])[c] for s in stops]) for c in range(3)], -1)
    n1 = fbm(len(vs), nu * 3, 22, seed, 5)[:, ::3].T  # stretched sideways
    n2 = fbm(len(vs), nu * 2, 9, seed + 9, 4)[:, ::2].T
    k = np.clip((n1 * 0.75 + n2 * 0.25 - 0.52) * 3.6, 0, 1) * np.clip((deg - 2) / 6, 0, 1) * clouds
    cloud = rgb("#FFF3E2")
    col = col * (1 - k[..., None]) + cloud * k[..., None]
    a = (np.arange(nu - 1)[:, None] * len(vs) + np.arange(len(vs) - 1)[None]).ravel()
    nvs = len(vs)
    F = np.concatenate([np.stack([a, a + nvs, a + nvs + 1], 1), np.stack([a, a + nvs + 1, a + 1], 1)])
    return m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(nu * nvs)])
