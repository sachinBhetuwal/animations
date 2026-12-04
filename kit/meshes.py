"""Procedural solids for 3D shots: manifold3d
builds, numpy arrays travel, ManimGX draws. Notes and measurements: reference\\manifold3d.md.

    from kit import meshes
    solid = meshes.steinmetz(1.6, segments=256)              # manifold3d.Manifold
    mesh  = meshes.cut(solid, 0.5)                           # Mesh, groups "shell" + "cap"
    mob   = meshes.mobject(mesh, "#D9A441", "brushed", group_colors={"cap": "#3FB8AF"})
    live  = meshes.live_cut(solid, z_tracker, "#D9A441", "#3FB8AF", "brushed")
    hero  = meshes.cached("bicyl", lambda r, segments: meshes.to_mesh(meshes.steinmetz(r, 2, segments)),
                          at=__file__, r=1.6, segments=256)

Rules this module keeps (learned in lab\\manifold):
- Shading is topology. ManimGX takes no normals: each vertex's is the area-weighted sum of its
  triangles'. Shared vertex = smooth, split vertex = crisp edge. `to_mesh(sharp=…)` splits along
  creases; cut faces are always split from the shell (a 30° split misses shallow cap edges).
- Morph only meshes with the same triangles (`morph_pair`); across a boolean, rebuild per frame.
- Geometry is built at true size, z-up; framing is the camera's job.
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

VERSION = 1
"""Bump when a builder's output changes: it is part of every cache key."""

SEGMENTS = 128
"""Default circular segments (manifold's own default is 8 at r = 1). 256 for hero shots."""

SHARP = 30.0
"""Default crease angle (degrees) above which vertices are split."""


# ── the record ───────────────────────────────────────────────────────────────────────────
@dataclass(frozen=True, eq=False)
class Mesh:
    """Triangles ready for ManimGX: V (n,3) float64 scene units, F (m,3) int64 CCW seen from
    outside, groups = named boolean masks over F ("shell", "cap", "top", …)."""

    V: np.ndarray
    F: np.ndarray
    groups: dict[str, np.ndarray] = field(default_factory=dict)

    def mask(self, group: str | np.ndarray) -> np.ndarray:
        return self.groups[group] if isinstance(group, str) else np.asarray(group, bool)

    @property
    def empty(self) -> bool:
        return len(self.F) == 0

    def volume(self) -> float:
        V, F = self.V, self.F
        return float(np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6)

    def area(self, group: str | np.ndarray | None = None) -> float:
        F = self.F if group is None else self.F[self.mask(group)]
        V = self.V
        return float(np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / 2)


# ── build (Manifold in, Manifold out) ────────────────────────────────────────────────────
def cylinder(r: float, h: float, axis: str = "z", segments: int = SEGMENTS, center: bool = True):
    """A closed cylinder of radius r and length h along x, y or z."""
    from manifold3d import Manifold

    c = Manifold.cylinder(h, r, circular_segments=segments, center=center)
    return {"z": c, "x": c.rotate([0, 90, 0]), "y": c.rotate([90, 0, 0])}[axis]


def steinmetz(r: float, n: int = 2, segments: int = SEGMENTS):
    """Steinmetz solid of radius r, centred on the origin. n=2: the bicylinder (x ∩ y, so
    every horizontal slice is a square of side 2√(r²−z²), volume 16r³/3). n=3: the
    tricylinder (x ∩ y ∩ z, volume 8(2−√2)r³)."""
    from manifold3d import Manifold, OpType

    if n not in (2, 3):
        raise ValueError("n is 2 (bicylinder) or 3 (tricylinder)")
    parts = [cylinder(r, 4 * r, a, segments) for a in "xyz"[:n]]
    return Manifold.batch_boolean(parts, OpType.Intersect)


def refine(solid, length: float):
    """Even vertex spacing (manifold merges flat facets into long slivers): do it before a
    warp or a vertex morph."""
    return solid.refine_to_length(length)


# ── convert ──────────────────────────────────────────────────────────────────────────────
def to_mesh(solid, sharp: float | None = SHARP, groups: dict[str, int] | None = None) -> Mesh:
    """A Manifold as a Mesh. `sharp`: split vertices along edges sharper than this many degrees
    (None: fully welded). `groups`: name -> run_original_id to turn into a triangle mask."""
    V, F, ids = _arrays(solid, sharp)
    return Mesh(V, F, {name: ids == oid for name, oid in (groups or {}).items()})


def _arrays(solid, sharp: float | None):
    """V, F and each triangle's run_original_id (runs survive calculate_normals)."""
    if sharp is not None and not solid.is_empty():
        solid = solid.calculate_normals(0, sharp)  # the split we want; its normals are dropped
    mesh = solid.to_mesh()
    V = np.array(mesh.vert_properties[:, :3], dtype=float).reshape(-1, 3)
    F = np.array(mesh.tri_verts, dtype=np.int64).reshape(-1, 3)
    ids = np.empty(len(F), np.int64)
    start = list(mesh.run_index)
    for i, oid in enumerate(mesh.run_original_id):
        ids[start[i] // 3 : start[i + 1] // 3] = oid
    return V, F, ids


def _empty(*groups: str) -> Mesh:
    return Mesh(np.zeros((0, 3)), np.zeros((0, 3), np.int64), {g: np.zeros(0, bool) for g in groups})


def plane_faces(mesh: Mesh, normal, offset: float, tol: float = 1e-5) -> np.ndarray:
    """Mask of triangles lying in the plane normal·x = offset (either facing): a cut face found
    by geometry. `cut` finds caps by run id; this is the fallback and the test oracle."""
    V, F = mesh.V, mesh.F
    n = np.asarray(normal, float) / np.linalg.norm(normal)
    on = np.abs(V[F] @ n - offset).max(axis=1) < tol
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-300)
    return on & (np.abs(fn @ n) > 1 - 1e-6)


def unweld(mesh: Mesh, group: str | np.ndarray) -> Mesh:
    """Give a group's triangles their own vertices: a crisp edge (shading and colour) around the
    group, while the group stays smooth inside. Same triangles, same groups."""
    mask = mesh.mask(group)
    sel = np.unique(mesh.F[mask])
    remap = np.arange(len(mesh.V))
    remap[sel] = len(mesh.V) + np.arange(len(sel))
    F = mesh.F.copy()
    F[mask] = remap[F[mask]]
    return Mesh(np.vstack([mesh.V, mesh.V[sel]]), F, mesh.groups)


def facet(mesh: Mesh) -> Mesh:
    """Every triangle its own three vertices: flat-shaded, for polyhedra."""
    return Mesh(mesh.V[mesh.F].reshape(-1, 3), np.arange(3 * len(mesh.F)).reshape(-1, 3), mesh.groups)


def cut_plane(solid, normal, offset: float, sharp: float | None = SHARP) -> Mesh:
    """Keep the side of `solid` the normal points to from the plane normal·x = offset.
    Groups: "cap" (the cut face, unwelded) and "shell" (the rest)."""
    base = solid.as_original()  # one known run id for everything that is not the cap
    kept = base.trim_by_plane(tuple(float(c) for c in normal), float(offset))
    if kept.is_empty():
        return _empty("cap", "shell")
    V, F, ids = _arrays(kept, sharp)
    mesh = Mesh(V, F)
    cap = ids != base.original_id()
    if not cap.any():  # run ids lost: fall back to geometry (none at all: plane missed the solid)
        n = np.asarray(normal, float)
        cap = plane_faces(mesh, n, float(offset) / np.linalg.norm(n))
    mesh = Mesh(V, F, {"cap": cap, "shell": ~cap})
    return unweld(mesh, "cap") if cap.any() else mesh


def cut(solid, z: float, keep: str = "below", sharp: float | None = SHARP) -> Mesh:
    """The part of `solid` below (or above) the horizontal plane at height z, with its cut face
    as group "cap" (unwelded) and the rest as "shell"."""
    if keep == "below":
        return cut_plane(solid, (0, 0, -1), -z, sharp)
    if keep == "above":
        return cut_plane(solid, (0, 0, 1), z, sharp)
    raise ValueError("keep is 'below' or 'above'")


def slab(solid, z0: float, z1: float, sharp: float | None = SHARP) -> Mesh:
    """The slice z0 <= z <= z1 of `solid`: groups "top", "bottom" (both unwelded) and "shell".
    For "slice it thin" stacks."""
    if not z0 < z1:
        raise ValueError("need z0 < z1")
    base = solid.as_original()
    piece = base.trim_by_plane((0, 0, 1), float(z0)).trim_by_plane((0, 0, -1), -float(z1))
    if piece.is_empty():
        return _empty("top", "bottom", "shell")
    V, F, ids = _arrays(piece, sharp)
    new = ids != base.original_id()
    zc = V[F][:, :, 2].mean(axis=1)
    top, bottom = new & (np.abs(zc - z1) < 1e-5), new & (np.abs(zc - z0) < 1e-5)
    mesh = Mesh(V, F, {"top": top, "bottom": bottom, "shell": ~(top | bottom)})
    for g in ("top", "bottom"):
        if mesh.groups[g].any():
            mesh = unweld(mesh, g)
    return mesh


def morph_pair(mesh: Mesh, warp: Callable[[np.ndarray], np.ndarray]) -> tuple[Mesh, Mesh]:
    """(mesh, warped mesh) with the same triangles, safe for m.Transform. `warp` maps (n,3)
    vertices to (n,3). Refine the solid first if its triangles are long slivers."""
    W = np.asarray(warp(mesh.V.copy()), float)
    if W.shape != mesh.V.shape:
        raise ValueError(f"warp returned {W.shape}, expected {mesh.V.shape}")
    return mesh, Mesh(W, mesh.F, mesh.groups)


# ── draw ─────────────────────────────────────────────────────────────────────────────────
def _material(material):
    if material is None or not isinstance(material, str):
        return material
    from kit import three

    return three.material(material)


def _rgba(color, opacity: float) -> np.ndarray:
    import manimgx as m

    return np.array([*m.ManimColor(color).to_rgb(), opacity])


def mobject(mesh: Mesh, color="#D9A441", material=None, group_colors: dict[str, str] | None = None,
            opacity: float = 1.0):
    """A MeshMobject. `material`: a kit.three name ("gold", "brushed", …) or an m.Material
    (lit in a ThreeDScene; None keeps flat Manim shading). `group_colors` paints the vertices of
    those groups; an unwelded group gets a hard colour edge, a welded one blends."""
    import manimgx as m

    if mesh.empty:
        mob = m.MeshMobject()
    elif group_colors:
        cols = np.tile(_rgba(color, opacity), (len(mesh.V), 1))
        for g, c in group_colors.items():
            if g in mesh.groups:
                cols[np.unique(mesh.F[mesh.groups[g]])] = _rgba(c, opacity)
        mob = m.MeshMobject(mesh.V, mesh.F, vertex_colors=cols)
    else:
        mob = m.MeshMobject(mesh.V, mesh.F)
        mob.set_fill(color, opacity=opacity)
    mat = _material(material)
    if mat is not None:
        mob.set_material(mat)
    return mob


def live_cut(solid, z, color="#D9A441", cap_color="#3FB8AF", material=None, keep: str = "below",
             sharp: float | None = SHARP, opacity: float = 1.0):
    """A mobject rebuilt every frame: `solid` cut at height z (a ValueTracker or a function
    of no arguments), its cap in `cap_color`. About 2 ms a frame at 128 segments."""
    import manimgx as m

    height = z.get_value if hasattr(z, "get_value") else z
    mat = _material(material)

    def draw():
        return mobject(cut(solid, float(height()), keep, sharp), color, mat, {"cap": cap_color}, opacity)

    return m.always_redraw(draw)


# ── cache ────────────────────────────────────────────────────────────────────────────────
def cache_dir(at: str | os.PathLike) -> Path:
    """Where meshes are cached: a scene file (or any path) inside videos\\<slug>\\ maps to
    videos\\<slug>\\assets\\meshes; any other directory is used as given."""
    p = Path(at).resolve()
    parts = [s.lower() for s in p.parts]
    if "videos" in parts:
        i = len(parts) - 1 - parts[::-1].index("videos")
        slug_is_file = i + 1 == len(parts) - 1 and p.is_file()
        if i + 1 < len(parts) and not slug_is_file:
            return Path(*p.parts[: i + 2]) / "assets" / "meshes"
    if p.is_file():
        raise ValueError(f"{p} is not inside videos\\<slug>\\: pass a directory to cache in")
    return p


def _key(name: str, params: dict) -> str:
    from importlib.metadata import version

    def norm(v):
        if isinstance(v, float):
            return round(v, 9)
        if isinstance(v, (list, tuple)):
            return [norm(x) for x in v]
        if isinstance(v, dict):
            return {k: norm(x) for k, x in sorted(v.items())}
        if isinstance(v, (np.integer, np.floating)):
            return norm(v.item())
        return v

    blob = json.dumps([name, norm(params), VERSION, version("manifold3d")], sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def cached(name: str, builder: Callable[..., Mesh], at: str | os.PathLike, **params) -> Mesh:
    """builder(**params) -> Mesh, cached as <cache_dir(at)>\\<name>-<hash>.npz. The hash covers
    name, params (JSON-able), kit.meshes.VERSION and the manifold3d version; a change to the
    builder's *code* needs a new name or a VERSION bump."""
    path = cache_dir(at) / f"{name}-{_key(name, params)}.npz"
    if path.exists():
        with np.load(path) as z:  # NpzFile keeps the file open on Windows until closed
            groups = {k[2:]: z[k].astype(bool) for k in z.files if k.startswith("G_")}
            return Mesh(z["V"].astype(float), z["F"].astype(np.int64), groups)
    mesh = builder(**params)
    if not isinstance(mesh, Mesh):
        raise TypeError(f"builder returned {type(mesh).__name__}, expected kit.meshes.Mesh")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, V=mesh.V, F=mesh.F.astype(np.uint32), **{f"G_{k}": v for k, v in mesh.groups.items()})
    os.replace(tmp, path)
    return mesh
