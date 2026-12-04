"""Posed meshes from the downloaded rigged people (Quaternius, CC0: assets/CREDITS.md).

ManimGX draws static meshes only, so each frame we pose the skeleton ourselves: sample an
animation clip at a time, add our own bone rotations (arms up for a bag), skin the vertices
(linear blend skinning), and hand back one triangle soup per material in our axes:
metres, z up, facing +x, feet on z = 0.  glTF is y up, facing +z: ours (x, y, z) = (z, x, y)."""

from __future__ import annotations

import json
import struct
from functools import lru_cache
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent / "assets" / "models" / "quaternius"
_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


@lru_cache(maxsize=None)
def _load(name: str):
    b = (ROOT / f"{name}.glb").read_bytes()
    jl = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + jl])
    off = 20 + jl
    bl = struct.unpack("<I", b[off:off + 4])[0]
    blob = b[off + 8:off + 8 + bl]
    return j, blob


def _acc(j, blob, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    dt = np.dtype(_CT[a["componentType"]])
    n = _N[a["type"]]
    start = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = v.get("byteStride", 0) or dt.itemsize * n
    raw = np.frombuffer(blob, np.uint8, count=stride * (a["count"] - 1) + dt.itemsize * n, offset=start)
    arr = np.lib.stride_tricks.as_strided(raw, shape=(a["count"], dt.itemsize * n), strides=(stride, 1)).copy()
    out = arr.view(dt).reshape(a["count"], n)
    if a.get("normalized"):
        out = out.astype(float) / np.iinfo(dt).max
    return out


def _qmat(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def _slerp(a, b, t):
    d = float(np.dot(a, b))
    if d < 0:
        b, d = -b, -d
    if d > 0.9995:
        q = a + t * (b - a)
        return q / np.linalg.norm(q)
    th = np.arccos(d)
    return (np.sin((1 - t) * th) * a + np.sin(t * th) * b) / np.sin(th)


def _trs(node):
    M = np.eye(4)
    if "matrix" in node:
        return np.array(node["matrix"], float).reshape(4, 4).T
    t = node.get("translation", [0, 0, 0])
    r = node.get("rotation", [0, 0, 0, 1])
    s = node.get("scale", [1, 1, 1])
    M[:3, :3] = _qmat(np.array(r, float)) * np.array(s, float)
    M[:3, 3] = t
    return M


def clips(name: str) -> dict[str, float]:
    j, blob = _load(name)
    out = {}
    for a in j.get("animations", []):
        tmax = max(float(_acc(j, blob, s["input"]).max()) for s in a["samplers"])
        out[a["name"].split("|")[-1]] = tmax
    return out


def _local_pose(name: str, clip: str | None, t: float):
    """Per node: (T, R quat, S) after sampling `clip` at time t (seconds, wraps)."""
    j, blob = _load(name)
    pose = []
    for n in j["nodes"]:
        pose.append([np.array(n.get("translation", [0, 0, 0]), float), np.array(n.get("rotation", [0, 0, 0, 1]), float),
                     np.array(n.get("scale", [1, 1, 1]), float)])
    if clip:
        anim = next(a for a in j["animations"] if a["name"].split("|")[-1] == clip)
        tmax = max(float(_acc(j, blob, s["input"]).max()) for s in anim["samplers"])
        tt = t % tmax if tmax > 0 else 0.0
        for ch in anim["channels"]:
            s = anim["samplers"][ch["sampler"]]
            ts = _acc(j, blob, s["input"]).ravel()
            vs = _acc(j, blob, s["output"]).astype(float)
            k = int(np.clip(np.searchsorted(ts, tt) - 1, 0, len(ts) - 1))
            k2 = min(k + 1, len(ts) - 1)
            f = 0.0 if k2 == k else float(np.clip((tt - ts[k]) / (ts[k2] - ts[k]), 0, 1))
            if s.get("interpolation") == "CUBICSPLINE":
                vs = vs[1::3]
            path = ch["target"]["path"]
            node = ch["target"]["node"]
            if path == "rotation":
                pose[node][1] = _slerp(vs[k], vs[k2], f)
            elif path == "translation":
                pose[node][0] = vs[k] * (1 - f) + vs[k2] * f
            elif path == "scale":
                pose[node][2] = vs[k] * (1 - f) + vs[k2] * f
    return pose


def _qaxis(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    h = np.radians(deg) / 2
    return np.r_[a * np.sin(h), np.cos(h)]


def _qmul(a, b):
    x1, y1, z1, w1 = a
    x2, y2, z2, w2 = b
    return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2,
                     w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])


def bones(name: str) -> list[str]:
    j, _ = _load(name)
    return [n.get("name", "") for n in j["nodes"]]


@lru_cache(maxsize=512)
def pose(name: str, clip: str | None = "Idle", t: float = 0.0, extra: tuple = ()) -> dict:
    """{material name: (V, F, rgb)} posed. `extra` = ((bone name, axis in the bone's parent-local
    glTF frame as a tuple, degrees), …), applied after the clip (world-axis rotation of that bone)."""
    j, blob = _load(name)
    P = _local_pose(name, clip, t)
    parent = {}
    for i, n in enumerate(j["nodes"]):
        for c in n.get("children", []):
            parent[c] = i
    names = [n.get("name", "") for n in j["nodes"]]
    order = []
    seen = set()

    def visit(i):
        if i in seen:
            return
        if i in parent:
            visit(parent[i])
        seen.add(i)
        order.append(i)

    for i in range(len(j["nodes"])):
        visit(i)

    def world_mats(P):
        G = [None] * len(j["nodes"])
        for i in order:
            t_, r, s = P[i]
            M = np.eye(4)
            M[:3, :3] = _qmat(r) * s
            M[:3, 3] = t_
            G[i] = M if i not in parent else G[parent[i]] @ M
        return G

    G = world_mats(P)
    for bone, axis, deg in extra:  # rotate the bone about a WORLD axis (ours: x fwd, y left, z up)
        i = names.index(bone)
        ax = np.array(axis, float)
        ax_g = np.array([ax[1], ax[2], ax[0]])  # ours -> glTF
        # world rotation q_w applied at the bone: local r' = (Pw^-1 q_w Pw) r, Pw = parent world rotation
        Rp = G[parent[i]][:3, :3] if i in parent else np.eye(3)
        Rp = Rp / np.linalg.norm(Rp, axis=0)
        ax_local = Rp.T @ ax_g
        P[i][1] = _qmul(_qaxis(ax_local, deg), P[i][1])
        G = world_mats(P)
    out = {"__joints__": {nm: G[i][:3, 3][[2, 0, 1]].copy() for i, nm in enumerate(names)
                          if nm and (nm.startswith(("Wrist", "Palm", "UpperLeg", "Head", "Hips", "LowerArm", "Hand", "LowerLeg", "Foot")))}}
    mats = j.get("materials", [])
    for ni, n in enumerate(j["nodes"]):
        if "mesh" not in n:
            continue
        mesh = j["meshes"][n["mesh"]]
        skin = j["skins"][n["skin"]] if "skin" in n else None
        if skin:
            IBM = _acc(j, blob, skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            JM = np.array([G[jn] @ IBM[k] for k, jn in enumerate(skin["joints"])])
        for prim in mesh["primitives"]:
            at = prim["attributes"]
            V = _acc(j, blob, at["POSITION"]).astype(float)
            F = _acc(j, blob, prim["indices"]).astype(np.int64).reshape(-1, 3) if "indices" in prim else \
                np.arange(len(V)).reshape(-1, 3)
            if skin and "JOINTS_0" in at:
                J = _acc(j, blob, at["JOINTS_0"]).astype(int)
                W = _acc(j, blob, at["WEIGHTS_0"]).astype(float)
                W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
                Vh = np.c_[V, np.ones(len(V))]
                acc = np.zeros((len(V), 4))
                for c in range(4):
                    acc += W[:, c:c + 1] * np.einsum("nij,nj->ni", JM[J[:, c]], Vh)
                V = acc[:, :3]
            else:
                V = (G[ni] @ np.c_[V, np.ones(len(V))].T).T[:, :3]
            mi = prim.get("material")
            mname = mats[mi]["name"] if mi is not None else "default"
            rgb = np.array(mats[mi].get("pbrMetallicRoughness", {}).get("baseColorFactor", [0.8, 0.8, 0.8, 1])[:3]) \
                if mi is not None else np.array([0.8, 0.8, 0.8])
            if mi is not None and "baseColorTexture" in mats[mi].get("pbrMetallicRoughness", {}) and "TEXCOORD_0" in at:
                rgb = _tex_colours(j, blob, mats[mi], _acc(j, blob, at["TEXCOORD_0"]))
            ours = V[:, [2, 0, 1]]
            if mname in out:
                V0, F0, C0 = out[mname]
                C1 = rgb if np.ndim(rgb) == 2 else np.tile(rgb, (len(ours), 1))
                C0 = C0 if np.ndim(C0) == 2 else np.tile(C0, (len(V0), 1))
                out[mname] = (np.vstack([V0, ours]), np.vstack([F0, F + len(V0)]), np.vstack([C0, C1]))
            else:
                out[mname] = (ours, F, rgb)
    return out


def _tex_colours(j, blob, mat, uv):
    """Per-vertex colour sampled from a base-colour texture (flat-shaded low-poly atlases)."""
    import io

    from PIL import Image

    ti = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    img = j["images"][j["textures"][ti]["source"]]
    v = j["bufferViews"][img["bufferView"]]
    data = blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
    im = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"), float) / 255
    h, w = im.shape[:2]
    x = np.clip((uv[:, 0] % 1) * (w - 1), 0, w - 1).astype(int)
    y = np.clip((uv[:, 1] % 1) * (h - 1), 0, h - 1).astype(int)
    return im[y, x] ** 2.2  # sRGB -> linear, like baseColorFactor


@lru_cache(maxsize=None)
def frame(name: str):
    """Scale and offset that make the rest pose 1.72 m tall with feet on z = 0, centred."""
    parts = pose(name, None, 0.0)
    V = np.vstack([v for key, (v, _, _) in ((k_, p_) for k_, p_ in parts.items() if k_ != "__joints__")])
    lo, hi = V.min(0), V.max(0)
    k = 1.72 / (hi[2] - lo[2])
    c = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
    return k, c
