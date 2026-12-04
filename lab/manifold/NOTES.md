# manifold3d lab: friction log (2026-11-21)

Tags as in videos\sphere-area\NOTES.md: [plan] wrong assumption, [missing] helper we lacked,
[slow] slow step, [env] machine/environment, [manimgx] engine behaviour, [manifold] library.

- [env] Online Python docs are gone (manifoldcad.org/docs/python 404, PyPI blocks fetches); the
  C++ Doxygen says 3.0. `manifold3d.pyi` in site-packages is the real reference and is good.
- [manifold] master's `examples/all_apis.py` uses names 3.5.5 lacks (`CrossSection.even_odd`,
  `set_relative_precision`, `winding_number`, `Mesh.merge(tolerance)`): don't copy from it blindly.
- [manifold] Default circle resolution is 8 segments at r = 1. Always pass `circular_segments`.
- [manifold] `^` is intersection. No named boolean methods.
- [manifold] Ops are lazy: timing a boolean shows ~0 ms; the cost lands on `to_mesh`.
- [plan] My first probe intersected z- and x-cylinders: horizontal slices are then circle ∩ strip,
  not squares. Squares need both cylinders horizontal (x and y). Put it in the skill.
- [manimgx] MeshMobject cannot take normals (feed.py uploads none; engine = area-weighted face
  sums). Crisp edges only by splitting vertices. `calculate_normals(0, angle)` does the split for
  us; its normals are discarded.
- [manimgx] A 30° split is not enough for cut caps near the top/bottom of a curved solid (edge
  angle acos(h/R) < 30° when h > 0.87 R): gold bled into the teal cap. Fix: always unweld caps.
- [manimgx] `Transform` across different topologies shreds into triangle soup (MorphCut.png).
  Same-F morphs are clean (MorphWarp.png). Rebuild per frame for cuts.
- [manifold] Flat cylinder facets are merged into long slivers (310 tris for a 128-seg
  bicylinder): radial warp of that mesh gave a lumpy "sphere" and blotchy welded shading.
  `refine_to_length` first.
- [manimgx] Faint stripes on refined shiny metal at 128 segments (the facets are still flat). Use
  256 for hero shots.
- [env] `np.load(.npz)` keeps the file locked on Windows: `with np.load(...)`.
- [slow] Nothing slow. Per-frame trim + split + unweld + MeshMobject ≈ 1.9 ms at 128 segments;
  renders at 540×960 were 0.3–1.7 s per 2–3.5 s scene.
- kit.meshes built (kit\meshes.py; 43 tests in test_meshes.py; KitHero/Cut/Slabs/Morph.png).
  Deviations from the proposal: sha256 instead of xxh3 (no xxhash in the venv); `cut` returns a
  ready Mesh with groups instead of (Manifold, id).
- [manifold] Cutting above the top returns the whole solid plus an *empty* extra run: test cap
  masks with `.any()`, not by counting runs.
- [manimgx] Touching slabs show seam lines (coincident caps); a speck can appear at the
  bicylinder's poles. Look notes in the reference §4.
- [env] No pytest in the venv: tests are a plain script with exit code 1 on failure.
- [missing] (was) kit.meshes. Also `kit.stills.grab`
  re-renders the whole scene for stills, so run_smoke renders each scene twice (cheap here).
- [missing] The stacked test in SteinmetzCut shows sun shadows from one piece on the next; when
  comparing variants side by side in 3D, space them sideways or turn shadows off.
