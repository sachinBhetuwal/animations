"""Tests for kit.meshes against exact formulas (no GPU, no pytest needed).
  .\\.venv\\Scripts\\python.exe lab\\manifold\\test_meshes.py"""

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np

from kit import meshes as km

R = 1.6
failures = []


def check(name, cond, detail=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  ({detail})" if detail else ""))
    if not cond:
        failures.append(name)


def close(a, b, rel):
    return abs(a - b) <= rel * abs(b)


def shared(mesh, group):
    """Vertices used both by the group and by the rest."""
    g = mesh.mask(group)
    return np.intersect1d(np.unique(mesh.F[g]), np.unique(mesh.F[~g]))


t0 = time.perf_counter()
bi = km.steinmetz(R, 2, 256)
tri = km.steinmetz(R, 3, 256)
check("bicylinder volume 16r^3/3", close(bi.volume(), 16 * R**3 / 3, 2e-4), f"{bi.volume():.5f} vs {16*R**3/3:.5f}")
check("bicylinder area 16r^2", close(bi.surface_area(), 16 * R**2, 2e-4), f"{bi.surface_area():.5f}")
check("tricylinder volume 8(2-sqrt2)r^3", close(tri.volume(), 8 * (2 - 2**0.5) * R**3, 3e-4), f"{tri.volume():.5f}")
for axis, k in (("x", 0), ("y", 1), ("z", 2)):
    bb = np.array(km.cylinder(1, 3, axis, 64).bounding_box())
    check(f"cylinder along {axis}", close(bb[3 + k] - bb[k], 3, 1e-9) and close(bb[3:] .sum() - bb[3 + k], 2, 1e-9))

welded, split = km.to_mesh(bi, None), km.to_mesh(bi)
check("to_mesh: split keeps triangles, adds vertices", len(split.F) == len(welded.F) and len(split.V) > len(welded.V),
      f"{len(welded.V)} -> {len(split.V)} verts, {len(split.F)} tris")
check("Mesh.volume (CCW outside)", close(split.volume(), bi.volume(), 1e-6), f"{split.volume():.5f}")

for z in (0.0, 0.5, 0.88 * R, -1.2):
    below, above = km.cut(bi, z), km.cut(bi, z, keep="above")
    side = 2 * np.sqrt(R**2 - z**2)
    cap = below.mask("cap")
    check(f"cut z={z:.2f}: cap is the 2-triangle square", cap.sum() == 2 and close(below.area("cap"), side**2, 1e-3),
          f"{cap.sum()} tris, area {below.area('cap'):.4f} vs {side**2:.4f}")
    check(f"cut z={z:.2f}: run-id cap == geometric cap", np.array_equal(cap, km.plane_faces(below, (0, 0, 1), z)))
    check(f"cut z={z:.2f}: cap unwelded", len(shared(below, "cap")) == 0)
    check(f"cut z={z:.2f}: below + above = whole", close(below.volume() + above.volume(), bi.volume(), 1e-6))
    check(f"cut z={z:.2f}: below volume exact", close(below.volume(), 4 * (R**2 * (z + R) - (z**3 + R**3) / 3), 5e-4))

none = km.cut(bi, R + 1)
check("cut above the top keeps everything, no cap", none.mask("cap").sum() == 0 and close(none.volume(), bi.volume(), 1e-6))  # float32 verts
check("cut below the bottom is empty", km.cut(bi, -R - 1).empty)

s = km.slab(bi, 0.2, 0.6)
exact = 4 * (R**2 * 0.4 - (0.6**3 - 0.2**3) / 3)
check("slab volume", close(s.volume(), exact, 5e-4), f"{s.volume():.5f} vs {exact:.5f}")
check("slab caps", s.mask("top").sum() == 2 and s.mask("bottom").sum() == 2
      and close(s.area("top"), 4 * (R**2 - 0.36), 1e-3) and close(s.area("bottom"), 4 * (R**2 - 0.04), 1e-3))
check("slab caps unwelded", len(shared(s, "top")) == 0 and len(shared(s, "bottom")) == 0)

u = km.unweld(welded, km.plane_faces(welded, (1, 0, 0), R) | (np.arange(len(welded.F)) < 10))
f = km.facet(split)
check("unweld keeps triangles", len(u.F) == len(welded.F) and close(u.volume(), welded.volume(), 1e-12))
check("facet: 3 vertices per triangle", len(f.V) == 3 * len(f.F) and close(f.volume(), split.volume(), 1e-12))

dense = km.to_mesh(km.refine(bi, 0.08 * R))
a, b = km.morph_pair(dense, lambda V: R * V / np.linalg.norm(V, axis=1, keepdims=True))
check("morph_pair shares F", a.F is b.F, f"{len(dense.F)} tris")
check("morph_pair target is the sphere", close(b.volume(), 4 / 3 * np.pi * R**3, 3e-3), f"{b.volume():.4f}")

with tempfile.TemporaryDirectory() as d:
    calls = []

    def build(r, segments):
        calls.append(1)
        return km.cut(km.steinmetz(r, 2, segments), 0.3)

    m1 = km.cached("cutbi", build, at=d, r=R, segments=128)
    m2 = km.cached("cutbi", build, at=d, r=R, segments=128)
    km.cached("cutbi", build, at=d, r=R, segments=64)
    check("cache: built once per params", len(calls) == 2, f"{len(calls)} builds, files {sorted(p.name for p in Path(d).iterdir())}")
    check("cache: round trip exact incl. groups", np.array_equal(m1.V, m2.V) and np.array_equal(m1.F, m2.F)
          and np.array_equal(m1.groups["cap"], m2.groups["cap"]) and m2.F.dtype == np.int64)
check("cache_dir maps a scene file to the video", km.cache_dir(r"C:\x\videos\steinmetz\scenes\s01.py")
      == Path(r"C:\x\videos\steinmetz\assets\meshes"))

import manimgx as m

mob = km.mobject(km.cut(bi, 0.4), "#D9A441", "brushed", {"cap": "#3FB8AF"})
cols = np.asarray(mob.paint.fill)
check("mobject: per-vertex colours", cols.shape == (len(mob.points), 4) and len(np.unique(cols.round(3), axis=0)) == 2)
check("mobject: material set", mob.paint.material is not None)
check("mobject: empty mesh is allowed", len(km.mobject(km.cut(bi, -5)).points) == 0)
z = m.ValueTracker(0.5)
live = km.live_cut(bi, z, material="brushed")
check("live_cut builds", len(live.points) > 0)

print(f"\n{len(failures)} failed in {time.perf_counter() - t0:.1f} s" + (f": {failures}" if failures else ""))
sys.exit(1 if failures else 0)
