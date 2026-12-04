"""Probe the installed manifold3d: what exists, what shapes come out, how long things take.
Run: .\\.venv\\Scripts\\python.exe lab\\manifold\\probe_api.py"""

import time

import numpy as np
import manifold3d as mf
from manifold3d import CrossSection, Manifold, OpType

from importlib.metadata import version

print("manifold3d", version("manifold3d"))
for name in ["set_relative_precision", "get_relative_precision"]:
    print(f"module.{name}:", hasattr(mf, name))
for name in ["winding_number", "ray_cast", "calculate_normals", "split_by_plane"]:
    print(f"Manifold.{name}:", hasattr(Manifold, name))
for name in ["even_odd", "non_zero", "square", "circle"]:
    print(f"CrossSection.{name}:", hasattr(CrossSection, name))
print("Mesh.merge doc:", Manifold.__doc__ is not None, mf.Mesh.merge.__doc__.split("\n")[0][:60])

# circular-segment defaults
for r in (0.5, 1, 2, 5):
    print(f"default segments r={r}:", mf.get_circular_segments(r))

# Steinmetz bicylinder: z-axis cylinder ^ x-axis cylinder, R = 1
R, H = 1.0, 3.0
for n in (32, 64, 128, 256, 512):
    t = time.perf_counter()
    a = Manifold.cylinder(H, R, circular_segments=n, center=True)          # along z
    b = a.rotate([0, 90, 0])                                               # along x
    s = a ^ b
    mesh = s.to_mesh()
    dt = time.perf_counter() - t
    print(f"n={n:4d} build {dt*1000:7.1f} ms  verts {s.num_vert():6d} tris {s.num_tri():6d} "
          f"vol {s.volume():.5f} (exact 16/3={16/3:.5f}) area {s.surface_area():.4f} (exact 16)"
          f"  status {s.status()}  genus {s.genus()}")

mesh = s.to_mesh()
print("vert_properties", mesh.vert_properties.shape, mesh.vert_properties.dtype,
      "tri_verts", mesh.tri_verts.shape, mesh.tri_verts.dtype,
      "writable", mesh.vert_properties.flags.writeable)
print("run_index", mesh.run_index[:5], "run_original_id", mesh.run_original_id[:5],
      "face_id len", len(mesh.face_id))

# winding: are triangles CCW seen from outside? signed volume via divergence theorem
V, F = mesh.vert_properties[:, :3].astype(float), mesh.tri_verts.astype(int)
sv = np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6
print("signed volume from triangles:", round(sv, 5), "(positive = CCW from outside)")

# normals through calculate_normals
sn = (a ^ b).calculate_normals(0, 30)
mn = sn.to_mesh()
print("with normals: numProp", sn.num_prop(), "vert_properties", mn.vert_properties.shape,
      "num_vert", sn.num_vert(), "num_prop_vert", sn.num_prop_vert())

# slicing
cs = s.slice(0.5)
print("slice z=0.5: area", round(cs.area(), 5), "exact", 4 * (1 - 0.25), "contours", cs.num_contour(),
      "poly shapes", [p.shape for p in cs.to_polygons()])
top, bot = s.split_by_plane((0, 0, 1), 0.5)
print("split_by_plane: top vol", round(top.volume(), 4), "bot vol", round(bot.volume(), 4),
      "sum", round(top.volume() + bot.volume(), 4))
tb = s.trim_by_plane((0, 0, -1), -0.5)   # keep z < 0.5
print("trim_by_plane((0,0,-1), -0.5) vol", round(tb.volume(), 4), "bbox", np.round(tb.bounding_box(), 3))

# ops on the side
print("hull of bicylinder vol", round(s.hull().volume(), 4))
print("batch_boolean intersect of 3 cylinders (tricylinder) vol",
      round(Manifold.batch_boolean([a, b, a.rotate([90, 0, 0])], OpType.Intersect).volume(), 4),
      "exact 8(2-sqrt2)=", round(8 * (2 - 2 ** 0.5), 4))
sq = CrossSection.square((1, 1), center=True)
print("extrude square", Manifold.extrude(sq, 2).volume(), "| method form", sq.extrude(2).volume())
print("revolve circle offset: torus vol", round(CrossSection.circle(0.3, 64).translate((1, 0)).revolve(128).volume(), 4),
      "exact", round(2 * np.pi ** 2 * 1 * 0.09, 4))
print("sphere(1, 64) tris", Manifold.sphere(1, 64).num_tri(),
      "smooth_out+refine(4) tris", Manifold.cube(center=True).smooth_out().refine(4).num_tri())
print("empty intersection status", (Manifold.cube().translate((5, 0, 0)) ^ Manifold.cube()).status(),
      "is_empty", (Manifold.cube().translate((5, 0, 0)) ^ Manifold.cube()).is_empty())

# a non-manifold input mesh
bad = mf.Mesh(np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0]], np.float32), np.array([[0, 1, 2]], np.uint32))
print("open triangle -> status", Manifold(bad).status())
try:
    Manifold.cylinder(1, 1).translate([0, 0])
except Exception as e:
    print("translate with 2 numbers ->", type(e).__name__, str(e)[:70])
