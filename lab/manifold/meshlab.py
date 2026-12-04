"""Lab prototype of the proposed kit.meshes (NOT the kit: kit\\ stays untouched).

manifold3d solid -> (V, F) arrays -> unweld -> m.MeshMobject, plus a timing log.
Read by the smoke tests in this folder; see reference\\manifold3d.md for the API notes.
"""

from __future__ import annotations

import time
from collections import defaultdict

import numpy as np
from manifold3d import Manifold

TIMES: dict[str, list[float]] = defaultdict(list)  # name -> seconds, per call


class timed:
    def __init__(self, name: str):
        self.name = name

    def __enter__(self):
        self.t = time.perf_counter()

    def __exit__(self, *exc):
        TIMES[self.name].append(time.perf_counter() - self.t)


def report() -> str:
    rows = []
    for k, v in TIMES.items():
        a = np.array(v) * 1000
        rows.append(f"{k}: n={len(a)} mean {a.mean():.2f} ms  max {a.max():.2f} ms  total {a.sum():.0f} ms")
    return "\n".join(rows)


# ── geometry ─────────────────────────────────────────────────────────────────────────────
def steinmetz(r: float = 1.0, segments: int = 128) -> Manifold:
    """Bicylinder: a cylinder along x intersected with one along y (z-up), so every
    horizontal slice is a square of side 2*sqrt(r^2 - z^2)."""
    c = Manifold.cylinder(4 * r, r, circular_segments=segments, center=True)  # along z, long enough
    along_x = c.rotate([0, 90, 0])
    along_y = c.rotate([90, 0, 0])
    return along_x ^ along_y


# ── manifold -> arrays ───────────────────────────────────────────────────────────────────
def arrays(solid: Manifold, sharp_deg: float | None = 30.0) -> tuple[np.ndarray, np.ndarray]:
    """(V float64 (n,3), F int64 (m,3)). With sharp_deg, vertices are split along edges whose
    dihedral angle exceeds it (manifold's calculate_normals does the split; the normals it
    writes are dropped because ManimGX recomputes area-weighted normals from the triangles)."""
    if sharp_deg is not None:
        solid = solid.calculate_normals(0, sharp_deg)
    mesh = solid.to_mesh()
    V = np.asarray(mesh.vert_properties[:, :3], dtype=float)
    F = np.asarray(mesh.tri_verts, dtype=np.int64)
    return V, F


def face_normals(V: np.ndarray, F: np.ndarray) -> np.ndarray:
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-300)


def plane_faces(V, F, normal, offset, tol=1e-5) -> np.ndarray:
    """Mask of triangles lying in the plane normal·x = offset and facing along +normal or
    -normal (a cut face: a cap)."""
    normal = np.asarray(normal, float) / np.linalg.norm(normal)
    on = np.abs(V[F] @ normal - offset).max(axis=1) < tol
    facing = np.abs(face_normals(V, F) @ normal) > 1 - 1e-6
    return on & facing


def unweld(V, F, faces: np.ndarray | None = None):
    """Give the masked triangles (all if None) their own vertices, so ManimGX's area-weighted
    normals cannot blend them with neighbours: a crisp edge around that region. Vertices
    shared only inside the region stay shared (the region itself stays smooth)."""
    if faces is None:
        faces = np.ones(len(F), bool)
    sel = np.unique(F[faces])
    remap = np.full(len(V), -1, np.int64)
    remap[sel] = len(V) + np.arange(len(sel))
    F = F.copy()
    F[faces] = remap[F[faces]]
    return np.vstack([V, V[sel]]), F


def facet(V, F):
    """Every triangle its own three vertices: flat-shaded (faceted) look."""
    return V[F].reshape(-1, 3), np.arange(3 * len(F)).reshape(-1, 3)


def mobject(V, F, color="#D9A441", colors: np.ndarray | None = None, material=None, opacity=1.0):
    import manimgx as m

    mob = m.MeshMobject(V, F, vertex_colors=colors)
    if colors is None:
        mob.set_fill(color, opacity=opacity)
    if material is not None:
        mob.set_material(material)
    return mob


def two_tone(V, F, mask, base, cap):
    """Per-vertex RGBA: `cap` on the vertices of masked triangles (unweld them first so the
    colour edge is sharp), `base` elsewhere."""
    import manimgx as m

    def rgba(c):
        return np.array([*m.ManimColor(c).to_rgb(), 1.0])

    cols = np.tile(rgba(base), (len(V), 1))
    cols[np.unique(F[mask])] = rgba(cap)
    return cols
