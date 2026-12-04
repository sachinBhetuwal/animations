# manifold3d 3.5.5 with ManimGX 0.1.1

How to build solids with manifold3d and show them with `m.MeshMobject`. Written 2026-11-21 from the
**installed** package first (`manifold3d.pyi`, docstrings, `dir()`), online docs second; every claim
marked *measured* was run on 2026-11-21 on an integrated Radeon GPU (scripts in
`lab/manifold/`); re-measure on Linux if timings matter.
Paths and commands here are Linux (Fedora).

## 0. Installed vs online docs (trust the installed one)

- The Python API page (`manifoldcad.org/docs/python/manifold3d.html`) was **404**; the C++ Doxygen
  says "Manifold 3.0". The real reference is `manifold3d.pyi` next to the compiled module.
- C++ names map to snake_case: `GetMeshGL` → `to_mesh`, `SplitByPlane` → `split_by_plane`,
  `MeshGL` → `Mesh`, `MeshGL64` → `Mesh64`.
- GitHub master has things 3.5.5 does **not**: `set_relative_precision` / `get_relative_precision`,
  `Manifold.winding_number`, `CrossSection.even_odd` / `non_zero`, `Mesh.merge(tolerance=)`. The
  repo's `examples/all_apis.py` will not run as-is.
- No `union()` / `difference()` / `intersection()` methods: only operators and `batch_boolean`.
  **`^` is intersection**, not symmetric difference.
- `to_mesh(normal_idx)` with an explicit index is legacy: call `calculate_normals(0, angle)` first,
  then `to_mesh()` with no argument.

## 1. API by task

All `Manifold` methods return a new object. Transforms and booleans are **lazy**: work happens at
the first eager call (`to_mesh`, `num_tri`, `volume`, `status`), so time that, not the boolean.

**Primitives (z-up, same as ManimGX)**

| Call | Notes |
|---|---|
| `Manifold.cube(size, center=False)` | first octant unless `center=True` |
| `Manifold.cylinder(height, radius_low, radius_high=-1, circular_segments=0, center=False)` | along +z; `radius_high=0` is a cone |
| `Manifold.sphere(radius, circular_segments=0)` | segments rounded up to ×4 |
| `Manifold.extrude(cs, height, n_divisions, twist_degrees, scale_top)` | along +z |
| `Manifold.revolve(cs, circular_segments, revolve_degrees)` | revolves the 2D section about its **Y** axis, which becomes **Z**; only x > 0 is used |
| `Manifold.level_set(sdf, bounds, edgeLength, level=0)` | SDF > 0 is **inside**; cost scales with (size/edgeLength)³ |
| `hull_points`, `hull()`, `batch_hull` | convex hulls |
| `Manifold(mesh)` | an empty solid plus an error in `status()` if the mesh is not an oriented 2-manifold |

2D (`CrossSection`, Clipper2): `square`, `circle`, `CrossSection([contours], FillRule.Positive)` (CCW
solid, CW hole), `offset`, `+ - ^`, `hull`, `simplify(eps)`, `to_polygons()`, `area()`, `bounds()`.

**Transforms:** `translate((x,y,z))` needs a 3-vector; `rotate((rx,ry,rz))` is in **degrees**,
about global x, then y, then z; `scale`, `mirror`, `transform(3×4)`, `warp(f)` / `warp_batch(f)`
(same topology; overlap not checked).

**Booleans:** `a + b`, `a - b`, `a ^ b`, `Manifold.batch_boolean([...], OpType.Add|Subtract|Intersect)`
(faster for many), `a.split(cutter)` → `(a ∩ cutter, a − cutter)`. *Measured:* bicylinder R=1, 512
segments: volume 5.3331 [exact 5.3333], area 15.9997 [16]; tricylinder 4.6861 [4.6863].

**Cutting and slicing:** `split_by_plane(normal, offset)` returns both capped sides;
`trim_by_plane(normal, offset)` keeps the +normal side (**keep z ≤ h: `trim_by_plane((0,0,-1), -h)`**);
`slice(z)` gives a `CrossSection`; `project()` gives the xy shadow. The cut face is a **new run with a
fresh `run_original_id`** in `to_mesh()`.

**Smooth and refine:** `smooth_out`, `smooth`, `smooth_by_normals` only **set tangents**; nothing
moves until `refine(n)`, `refine_to_length(L)` or `refine_to_tolerance(tol)`. Without tangents,
`refine*` subdivides flat, which gives **evenly spaced vertices** before a `warp` or morph (manifold
merges flat facets into long slivers: a 128-segment bicylinder has only 310 triangles).

**Resolution: set it every time.** The default is very coarse (8 segments at r=1, 32 at r=5). Pass
`circular_segments=` per call; use multiples of 4 so vertices sit on the axes (30 segments gives
z extent ±0.9945, 32 gives ±1.0000). `set_circular_segments` is process-wide and leaks into later
builds in the same render.

**Vertices and triangles out**

```python
mesh = solid.to_mesh()                                # float32 / uint32, read-only views
V = np.asarray(mesh.vert_properties[:, :3], float)    # (n, 3 + num_prop)
F = np.asarray(mesh.tri_verts, np.int64)              # (m, 3), CCW seen from outside
runs, ids = mesh.run_index, mesh.run_original_id      # run_index counts tri_verts entries (3 per triangle)
```

Winding is CCW from outside (signed volume +5.333 measured); ManimGX normals point outward, no flip
needed. `num_prop()` counts properties beyond xyz. `calculate_normals(0, min_sharp_angle=52.5)`
writes normals and **duplicates vertices across every edge sharper than the angle**: that split is
the "unweld" we want.

## 2. Into ManimGX: `MeshMobject`

```python
m.MeshMobject(vertices (n,3), triangles (m,3), *, vertex_colors=(n,4) RGBA 0..1,
              uvs=(n,2), texture=(h,w,4) uint8 | Camera, **style)
```

- **Lighting:** `mob.set_material(m.Material(metallic, roughness, reflectance))` in a `ThreeDScene`;
  without a material it keeps flat Manim shading. Fill colour is the base colour; a material is per
  mobject, not per vertex.
- **Normals cannot be supplied:** the engine makes each vertex's normal the area-weighted sum of its
  faces'. So shading is topology: shared vertex → smooth, split vertex → crisp edge.
- **Morphs:** `Transform(a, b)` between meshes with **identical triangles** works cleanly (measured:
  bicylinder → inscribed sphere). With different topology the mesh **shreds** mid-way. Never morph
  across a boolean; rebuild per frame.
- **Rebuild per frame** with `m.always_redraw(lambda: MeshMobject(...))`; uploads are keyed by
  content digest, so a static mesh uploads once; rigid motion is a matrix, not a re-upload.
- `Create` draws triangle by triangle in `F` order, which is not spatial. No mesh-specific layout QA.

**Crisp cut faces on a smooth shell (the recipe):** (1) `solid.calculate_normals(0, 30)` splits real
creases; (2) find the cap (triangles on the plane with normal ∥ plane normal, or the runs whose
`run_original_id` was not in the input); (3) **unweld the cap anyway**, because near the top the
shell meets the cap below 30° (above h = 0.87 R) and the edge smears; (4) colour by vertex so the
unwelded cap takes a hard-edged colour. Splitting everything (flat-shaded facets) suits polyhedra,
not curved shells.

## 3. Limits and gotchas

- **Manifoldness:** an open triangle gives `Error.NotManifold` and an *empty* solid, no exception.
  Check `status()` after building from meshes. Primitives and booleans are always manifold.
- **Empty is silent:** a non-overlapping intersection is empty with `Error.NoError`; check
  `is_empty()` before making a mobject.
- **Precision:** `Mesh` is float32 (about 1e-7 relative). Compute overlay positions from the same
  formulas, not from the mesh.
- **Cylinder axes:** `cylinder` is along z. For square horizontal slices both cylinders must be
  horizontal (`rotate([0,90,0])`, `rotate([90,0,0])`); z ∩ x gives a circle ∩ strip slice.
- **Faceting:** area-weighted normals over a 128-gon show faint stripes on large shiny metal at
  1080p; use 256 for heroes.
- **Threads:** heavy ops release the GIL and use TBB; on Python < 3.13.8 join worker threads before
  exit. We are on 3.14: no issue.

**Performance (measured, best of 5):** bicylinder boolean + `to_mesh` takes 3.5 ms at 64 segments,
6.5 ms at 128, 13.7 ms at 256, 19.9 ms at 512, 40 ms at 1024, 78.6 ms at 2048 (158 to 4,894
triangles). `MeshMobject(V, F)` itself 0.1–0.2 ms. Rebuilding a moving cut **every frame** costs
1.9 ms per frame at 128 segments, about 6% of a 30 fps budget, so a 60 s draft spends about 3.5 s in
manifold. Caching matters for the stills/QA loop, not for render time.

## 4. `kit.meshes` (built 2026-11-21; `kit/meshes.py`)

Tests: `lab/manifold/test_meshes.py` (43 checks against exact volumes and areas, 0.6 s, no GPU).

| Function | Gives |
|---|---|
| `cut(solid, z, keep="below"\|"above", sharp=30) -> Mesh` | groups `cap` (already unwelded) and `shell`; `cut_plane(solid, normal, offset)` for any plane |
| `live_cut(solid, z, color, cap_color, material, keep, sharp, opacity)` | `z` is a `ValueTracker` or callable; rebuilt per frame |
| `slab(solid, z0, z1)` | groups `top`, `bottom` (unwelded), `shell` |
| `unweld(mesh, group)` / `facet(mesh)` | own vertices for a group (name or mask, required) / flat-shade everything |
| `cached(name, builder, at=__file__, **params)` | `<name>-<16 hex>.npz` in that video's `assets/meshes`; key is **sha256** of name, params and versions |
| `Mesh.volume()`, `Mesh.area(group)`, `Mesh.empty`, `SEGMENTS = 128`, `SHARP = 30.0`, `VERSION = 1` | |

Look notes: slabs stacked **touching** show faint seam lines where two caps coincide; show the whole
solid until the slices separate, or start them a hair apart. A tiny bright speck can appear at a
bicylinder's poles where four creases meet: keep poles off the key highlight or turn the camera.
**Never rescale geometry:** build at true size; framing is the camera's job.
