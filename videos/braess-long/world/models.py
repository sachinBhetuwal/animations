"""The downloaded models (Kenney, CC0: assets/CREDITS.md) as coloured meshes in our units.

OBJ files are y up with the front along +z; here z is up and the front is +x. Each material or
paint swatch becomes a named part, so a video colour can replace it without touching the shape."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "assets" / "models"


def _materials(path: Path) -> dict:
    out, name = {}, None
    if path.exists():
        for line in path.read_text().splitlines():
            t = line.split()
            if not t:
                continue
            if t[0] == "newmtl":
                name = t[1]
                out[name] = {"Kd": np.ones(3), "map": None}
            elif t[0] == "Kd":
                out[name]["Kd"] = np.array(t[1:4], float)
            elif t[0] == "map_Kd":
                out[name]["map"] = path.parent / " ".join(t[1:])
    return out


@lru_cache(maxsize=None)
def _picture(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"), float) / 255


@lru_cache(maxsize=None)
def load(kit: str, name: str) -> tuple:
    """(V, F, C, part, group): vertices (z up, front +x), triangles, a colour per vertex, each
    vertex's material name and object group. Vertices are split where the file's normals differ,
    so hard edges stay hard."""
    path = ROOT / kit / f"{name}.obj"
    pos, uvs, mats = [], [], {}
    V, C, part, grp, F = [], [], [], [], []
    seen: dict = {}
    mat, group = "", ""
    for line in path.read_text().splitlines():
        t = line.split()
        if not t:
            continue
        if t[0] == "mtllib":
            mats = _materials(path.parent / t[1])
        elif t[0] == "v":
            pos.append((float(t[3]), float(t[1]), float(t[2])))
        elif t[0] == "vt":
            uvs.append((float(t[1]), float(t[2])))
        elif t[0] == "g" or t[0] == "o":
            group = t[1]
        elif t[0] == "usemtl":
            mat = t[1]
        elif t[0] == "f":
            ids = []
            for corner in t[1:]:
                bits = (corner.split("/") + ["", ""])[:3]
                key = (bits[0], bits[1], bits[2], mat, group)
                if key not in seen:
                    seen[key] = len(V)
                    V.append(pos[int(bits[0]) - 1])
                    m = mats.get(mat, {"Kd": np.ones(3), "map": None})
                    if m["map"] is not None and bits[1]:
                        im = _picture(m["map"])
                        u, v = uvs[int(bits[1]) - 1]
                        h, w = im.shape[:2]
                        C.append(im[int(np.clip((1 - v % 1.0) * h, 0, h - 1)), int(np.clip((u % 1.0) * w, 0, w - 1))])
                    else:
                        C.append(m["Kd"])
                    part.append(mat)
                    grp.append(group)
                ids.append(seen[key])
            F += [(ids[0], ids[i], ids[i + 1]) for i in range(1, len(ids) - 1)]
    V = np.array(V, float)
    V[:, :2] -= (V[:, :2].max(0) + V[:, :2].min(0)) / 2  # centred on its footprint
    V[:, 2] -= V[:, 2].min()  # standing on z = 0
    return V, np.array(F, np.int64), np.array(C, float), np.array(part), np.array(grp)


def _hue(c: np.ndarray):
    """Hue (turns), saturation and value of colours (n, 3)."""
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn + 1e-9
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return h, (mx - mn) / (mx + 1e-9), mx


@lru_cache(maxsize=None)
def body_mask(kit: str, name: str) -> np.ndarray:
    """Which vertices carry the car's paint: the swatch that covers most of the body, not counting
    wheels, glass or trim."""
    V, F, C, _, grp = load(kit, name)
    area = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1)
    h, s, v = _hue(C)
    fc, fh = F[:, 0], h[F[:, 0]]
    ok = np.array(["wheel" not in g for g in grp[fc]]) & (s[fc] > 0.28) & (v[fc] > 0.3)
    if not ok.any():  # a white or grey body: the commonest pale colour
        ok = np.array(["wheel" not in g for g in grp[fc]]) & (v[fc] > 0.55)
        key = np.round(C[fc] * 12).astype(int)
        uniq, inv = np.unique(key[ok], axis=0, return_inverse=True)
        top = uniq[np.bincount(inv, weights=area[ok]).argmax()]
        return (np.abs(np.round(C * 12) - top).max(1) <= 1) & np.array(["wheel" not in g for g in grp])
    bins = (fh * 36).astype(int) % 36
    top = np.bincount(bins[ok], weights=area[ok], minlength=36).argmax()
    dist = np.abs((h * 36 - (top + 0.5) + 18) % 36 - 18)
    return (dist <= 1.6) & (s > 0.25) & (v > 0.25) & np.array(["wheel" not in g for g in grp])


def repaint(C: np.ndarray, mask: np.ndarray, color: np.ndarray) -> np.ndarray:
    """The masked colours replaced by `color`, keeping their light and shade."""
    out = C.copy()
    if mask.any():
        v = C[mask].max(1)
        out[mask] = np.clip(color[None] * (v / np.median(v))[:, None], 0, 1)
    return out
