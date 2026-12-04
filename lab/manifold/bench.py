"""Build cost vs resolution, laziness, .npz cache round trip, cap tagging by original ID.
  .\\.venv\\Scripts\\python.exe lab\\manifold\\bench.py"""

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from manifold3d import Manifold

import meshlab as ml


def ms(f, reps=5):
    best = 1e9
    for _ in range(reps):
        t = time.perf_counter()
        out = f()
        best = min(best, time.perf_counter() - t)
    return best * 1000, out


print("segments | boolean+to_mesh | trim+arrays(30deg)+unweld | tris | MeshMobject()")
import manimgx as m

for n in (64, 128, 256, 512, 1024, 2048):
    t_build, s = ms(lambda: ml.steinmetz(1.0, n).to_mesh())
    solid = ml.steinmetz(1.0, n)
    solid.num_tri()  # force

    def cut():
        V, F = ml.arrays(solid.trim_by_plane((0, 0, -1), -0.3), 30.0)
        cap = ml.plane_faces(V, F, (0, 0, 1), 0.3)
        return ml.unweld(V, F, cap)

    t_cut, (V, F) = ms(cut)
    t_mob, _ = ms(lambda: m.MeshMobject(V, F), reps=3)
    print(f"{n:8d} | {t_build:13.1f} ms | {t_cut:23.1f} ms | {len(F):6d} | {t_mob:.1f} ms")

# laziness: the boolean itself returns at once, the work lands on the first eager call
t = time.perf_counter(); s = ml.steinmetz(1.0, 1024); t1 = time.perf_counter()
s.num_tri(); t2 = time.perf_counter()
print(f"lazy: steinmetz() {1000*(t1-t):.2f} ms, first num_tri() {1000*(t2-t1):.1f} ms")

# segments: not a multiple of 4 -> no vertices on the axes, bbox shrinks
for n in (30, 32):
    bb = ml.steinmetz(1.0, n).bounding_box()
    print(f"segments {n}: bbox x {bb[0]:.4f}..{bb[3]:.4f} z {bb[2]:.4f}..{bb[5]:.4f}")

# slice() -> 2D polygon, square check
cs = ml.steinmetz(1.0, 256).slice(0.5)
poly = cs.to_polygons()[0]
print("slice(0.5): area", round(cs.area(), 4), "exact", 3.0, "| verts", len(poly),
      "| simplify(1e-6) verts", len(cs.simplify(1e-6).to_polygons()[0]),
      "| bounds", np.round(cs.bounds(), 4), "exact half-side", round(np.sqrt(0.75), 4))

# .npz round trip
V, F = ml.arrays(ml.steinmetz(1.0, 256), 30.0)
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "x.npz"
    t = time.perf_counter(); np.savez_compressed(p, V=V.astype(np.float32), F=F.astype(np.uint32)); t1 = time.perf_counter()
    with np.load(p) as z:  # NpzFile holds the file open on Windows until closed
        V2, F2 = z["V"].astype(float), z["F"].astype(np.int64)
    t2 = time.perf_counter()
    print(f"npz: save {1000*(t1-t):.1f} ms load {1000*(t2-t1):.1f} ms size {p.stat().st_size/1024:.0f} KB "
          f"max err {np.abs(V2 - V).max():.2e}")

# cap tagging: is the cut face separable by run_original_id when cutting with a cube?
solid = ml.steinmetz(1.0, 128).as_original()
cutter = Manifold.cube((4, 4, 4), center=True).translate((0, 0, 0.3 - 2)).as_original()
piece = solid ^ cutter
mesh = piece.to_mesh()
print("cube cut: solid id", solid.original_id(), "cutter id", cutter.original_id(),
      "| runs", list(mesh.run_original_id), "run_index", list(mesh.run_index))
for i, oid in enumerate(mesh.run_original_id):
    tri = mesh.tri_verts[mesh.run_index[i] // 3: mesh.run_index[i + 1] // 3]
    z = mesh.vert_properties[tri][:, :, 2]
    print(f"  run {i} id {oid}: {len(tri)} tris, z range {z.min():.3f}..{z.max():.3f}")
top, bot = solid.split_by_plane((0, 0, 1), 0.3)
mb = bot.to_mesh()
print("split_by_plane: runs", list(mb.run_original_id), "(the cap is NOT tagged: find it by geometry)")
