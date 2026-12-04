"""The hand: MakeHuman's base mesh (CC0), right arm cut at mid-forearm, posed with its own rig
weights, smoothed by Catmull-Clark and painted per vertex.

`hand(pose)` returns (V, F, C) in "hand space": centimetres, the index fingertip at the origin.
Rest axes are MakeHuman's (y up, x the figure's left); the caller turns it with `orient`.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

MH = Path(__file__).resolve().parent / "assets" / "media" / "makehuman"
CM = 10.0  # MakeHuman's unit is a decimetre

FINGERS = {n: [f"finger{n}-{k}.R" for k in (1, 2, 3)] for n in range(1, 6)}
CHAIN = ["lowerarm01.R", "lowerarm02.R", "wrist.R"] + [f"metacarpal{i}.R" for i in range(1, 5)]
ARM = CHAIN + [b for f in FINGERS.values() for b in f]


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def axis_rot(axis, ang):
    x, y, z = unit(np.asarray(axis, float))
    c, s = np.cos(ang), np.sin(ang)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


@lru_cache(None)
def _source():
    V, F, grp = [], [], None
    for line in (MH / "base.obj").read_text().splitlines():
        if line.startswith("v "):
            V.append([float(a) for a in line.split()[1:4]])
        elif line.startswith("g "):
            grp = line.split()[1]
        elif line.startswith("f ") and grp == "body":
            F.append([int(a.split("/")[0]) - 1 for a in line.split()[1:]])
    V = np.array(V)
    skel = json.loads((MH / "default.mhskel").read_text())
    weights = json.loads((MH / "default_weights.mhw").read_text())["weights"]
    joint = {k: V[v].mean(0) for k, v in skel["joints"].items()}
    bones = {k: dict(head=joint[b["head"]], tail=joint[b["tail"]], parent=b["parent"]) for k, b in skel["bones"].items()}
    return V, F, bones, weights


def _extract(keep_forearm: float):
    """The right hand and forearm as a quad mesh with weights (n, bones)."""
    V, F, bones, weights = _source()
    W = np.zeros((len(V), len(ARM)))
    for j, b in enumerate(ARM):
        for i, w in weights.get(b, []):
            W[i, j] = w
    elbow, wrist = bones["lowerarm01.R"]["head"], bones["wrist.R"]["head"]
    d = unit(wrist - elbow)
    along = (V - elbow) @ d / np.linalg.norm(wrist - elbow)  # 0 at the elbow, 1 at the wrist
    keep = (W.sum(1) > 0.6) & (along > 1 - keep_forearm)
    quads = np.array([f for f in F if len(f) == 4 and keep[f].all()])
    used = np.unique(quads)
    remap = -np.ones(len(V), int)
    remap[used] = np.arange(len(used))
    w = W[used] / W[used].sum(1, keepdims=True)
    return V[used], remap[quads], w, bones


def _palm_frame(bones):
    w = bones["wrist.R"]["head"]
    i = bones["finger2-1.R"]["head"]
    l = bones["finger5-1.R"]["head"]
    n = unit(np.cross(i - w, l - w))
    if (bones["finger1-3.R"]["tail"] - w) @ n < 0:  # the thumb sits on the palm side
        n = -n
    return n


def _transforms(bones, rot):
    """World transform (R, t) of each arm bone for per-bone rotations about the bone's head."""
    out = {}

    def solve(b):
        if b in out:
            return out[b]
        p = bones[b]["parent"]
        Rp, tp = solve(p) if p in ARM else (np.eye(3), np.zeros(3))
        h = bones[b]["head"]
        R = rot.get(b, np.eye(3))
        out[b] = (Rp @ R, Rp @ (h - R @ h) + tp)
        return out[b]

    for b in ARM:
        solve(b)
    return out


def _skin(V, W, T):
    out = np.zeros_like(V)
    for j, b in enumerate(ARM):
        R, t = T[b]
        out += W[:, j:j + 1] * (V @ R.T + t)
    return out


def _flex(bones, b, n, ang):
    d = unit(bones[b]["tail"] - bones[b]["head"])
    return axis_rot(np.cross(d, n), ang * np.pi / 180)


# flexion in degrees at the three joints of each finger
POSES = {
    # index straight and relaxed, the rest curled into the palm
    "point": {2: (-8, 4, 3), 3: (84, 92, 50), 4: (88, 94, 50), 5: (90, 90, 50), "thumb_to": (3, 2, 0.55, 1.5)},
    # thumb and index closing on something thin (a beam, a pair of laces)
    "pinch": {2: (22, 32, 20), 3: (50, 70, 40), 4: (62, 78, 40), 5: (68, 78, 40), "thumb_to": (2, 3, 0.55, 0.9)},
    # a hard grab: every finger clenched, the thumb locked over the first two
    "fist": {2: (74, 96, 58), 3: (80, 98, 60), 4: (84, 98, 58), 5: (86, 96, 54), "thumb_to": (2, 2, 0.75, 1.3)},
    "relaxed": {2: (10, 18, 10), 3: (18, 26, 14), 4: (24, 30, 14), 5: (28, 32, 14), "thumb_to": None},
}


def _pose_rotations(bones, name):
    spec = POSES[name]
    n = _palm_frame(bones)
    rot = {}
    for f in (2, 3, 4, 5):
        for b, a in zip(FINGERS[f], spec[f]):
            rot[b] = _flex(bones, b, n, a)
    if spec["thumb_to"]:
        finger, seg, frac, clear = spec["thumb_to"]
        T = _transforms(bones, rot)
        b = FINGERS[finger][seg - 1]
        R, t = T[b]
        p = bones[b]["head"] + frac * (bones[b]["tail"] - bones[b]["head"])
        target = R @ p + t + n * clear * 0.1
        tip = bones["finger1-3.R"]["tail"]
        th = FINGERS[1]
        side = unit(bones["finger2-1.R"]["head"] - bones["finger5-1.R"]["head"])

        def rots(x):
            r = dict(rot)
            r[th[0]] = axis_rot(n, x[0]) @ axis_rot(side, x[1]) @ axis_rot(unit(bones[th[0]]["tail"] - bones[th[0]]["head"]), x[2])
            r[th[1]] = _flex(bones, th[1], n, np.degrees(x[3]))
            r[th[2]] = _flex(bones, th[2], n, np.degrees(x[4]))
            return r

        def cost(x):
            R, t = _transforms(bones, rots(x))[th[2]]
            return np.sum((R @ tip + t - target) ** 2) + 0.012 * np.sum(x[:3] ** 2) + 0.02 * np.sum((x[3:] - 0.35) ** 2)

        best = min((minimize(cost, x0, method="BFGS") for x0 in
                    ([0, 0, 0, .3, .3], [.6, .3, 0, .3, .3], [-.6, -.3, 0, .3, .3], [0, .7, .4, .3, .3], [0, -.7, -.4, .3, .3])),
                   key=lambda r: r.fun)
        rot = rots(best.x)
    return rot


def subdivide(V, Q, A):
    """One Catmull-Clark step on a quad mesh with open boundaries; A: per-vertex attributes."""
    X = np.concatenate([V, A], 1)
    nv, nf = len(X), len(Q)
    E = np.sort(np.stack([Q, np.roll(Q, -1, 1)], -1).reshape(-1, 2), 1)
    edges, ei, count = np.unique(E, axis=0, return_inverse=True, return_counts=True)
    ei = ei.reshape(nf, 4)
    ne = len(edges)
    face = X[Q].mean(1)
    mid = X[edges].mean(1)
    fsum = np.zeros((ne, X.shape[1]))
    np.add.at(fsum, ei.ravel(), np.repeat(face, 4, 0))
    inner = count == 2
    ept = np.where(inner[:, None], (mid * 2 + fsum) / 4, mid)
    F_s, F_n = np.zeros_like(X), np.zeros(nv)
    np.add.at(F_s, Q.ravel(), np.repeat(face, 4, 0))
    np.add.at(F_n, Q.ravel(), 1)
    R_s, R_n = np.zeros_like(X), np.zeros(nv)
    np.add.at(R_s, edges.ravel(), np.repeat(mid, 2, 0))
    np.add.at(R_n, edges.ravel(), 1)
    n = R_n[:, None]
    new = (F_s / np.maximum(F_n, 1)[:, None] + 2 * R_s / np.maximum(n, 1) + (n - 3) * X) / np.maximum(n, 1)
    be = edges[~inner]
    B_s, B_n = np.zeros_like(X), np.zeros(nv)
    np.add.at(B_s, be.ravel(), np.repeat(mid[~inner], 2, 0))
    np.add.at(B_n, be.ravel(), 1)
    onb = B_n > 0
    new[onb] = (X[onb] * 2 + B_s[onb]) / (2 + B_n[onb])[:, None]
    out = np.concatenate([new, ept, face])
    e = nv + ei
    f = nv + ne + np.arange(nf)
    Q2 = np.concatenate([np.stack([Q[:, k], e[:, k], f, e[:, k - 1]], 1) for k in range(4)])
    return out[:, :3], Q2, out[:, 3:]


def normals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    vn = np.zeros_like(V)
    for k in range(3):
        np.add.at(vn, F[:, k], fn)
    return unit(vn)


def _noise(P, scale, seed):
    r = np.random.default_rng(seed)
    k = unit(r.normal(size=(24, 3))) * r.uniform(0.7, 1.6, (24, 1)) / scale
    return np.sin(P @ k.T * 2 * np.pi + r.uniform(0, 2 * np.pi, 24)).sum(1) / np.sqrt(12)


def _hex(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])


@lru_cache(None)
def hand(pose: str = "point", levels: int = 2, forearm: float = 0.55, skin: str = "#C58B6F",
         nail: str = "#D8A097", blush: str = "#B4604F"):
    V, Q, W, bones = _extract(forearm)
    rot = _pose_rotations(bones, pose)
    T = _transforms(bones, rot)
    n_palm = _palm_frame(bones)

    # per-vertex paint masks, measured in the rest pose and carried through the subdivision
    tris = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    rest_n = normals(V, tris)
    if np.mean(np.sum((V - V.mean(0)) * rest_n, 1)) < 0:
        rest_n = -rest_n
    nail_m, tip_m, joint_m, crease_m = (np.zeros(len(V)) for _ in range(4))
    for f, chain in FINGERS.items():
        last = chain[2]
        h, t = bones[last]["head"], bones[last]["tail"]
        d, L = unit(t - h), np.linalg.norm(t - h)
        wl = W[:, ARM.index(chain[1])] * 0 + W[:, ARM.index(last)]
        s = (V - h) @ d / L
        dorsal = -n_palm if f > 1 else unit(-n_palm + 1.3 * unit(bones["finger1-1.R"]["head"] - bones["finger3-1.R"]["head"]))
        dorsal = unit(dorsal - d * (dorsal @ d))
        nail_m = np.maximum(nail_m, np.clip((rest_n @ dorsal - 0.55) / 0.25, 0, 1) * np.clip((s - 0.22) / 0.2, 0, 1) * (wl > 0.55))
        tip_m = np.maximum(tip_m, np.exp(-np.sum((V - t) ** 2, 1) / (0.17 ** 2)))
        for b in chain[0 if f > 1 else 1:]:
            r2 = np.sum((V - bones[b]["head"]) ** 2, 1)
            near = np.exp(-r2 / (0.10 ** 2))
            joint_m = np.maximum(joint_m, near * np.clip(rest_n @ -n_palm, 0, 1))
            along = (V - bones[b]["head"]) @ unit(bones[b]["tail"] - bones[b]["head"])
            crease_m = np.maximum(crease_m, np.exp(-(along / 0.025) ** 2) * (r2 < 0.14 ** 2) * np.clip(rest_n @ n_palm, 0, 1))
    A = np.stack([nail_m, tip_m, joint_m, crease_m], 1)

    P = _skin(V, W, T)
    for _ in range(levels):
        P, Q, A = subdivide(P, Q, A)
    F = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])

    nm, tm, jm, cm = A.T
    base = np.tile(_hex(skin), (len(P), 1))
    mix = lambda c, a: base * (1 - a[:, None]) + c * a[:, None]
    base = mix(_hex(blush), np.clip(0.42 * tm + 0.28 * jm + 0.18 * cm, 0, 0.55))
    base *= (1 + 0.03 * _noise(P, 0.16, 1) + 0.022 * _noise(P, 0.05, 2))[:, None]
    base = mix(_hex(blush), np.clip(0.08 * _noise(P, 0.35, 3), 0, 0.14))
    nm = np.clip((nm - 0.28) * 2.4, 0, 1)
    nail_c = _hex(nail) * (1 - 0.25 * tm[:, None]) + np.array([0.93, 0.82, 0.76]) * 0.25 * tm[:, None]
    base = base * (1 - nm[:, None]) + nail_c * nm[:, None]
    C = np.clip(np.concatenate([base, np.ones((len(P), 1))], 1), 0, 1)

    Ri, ti = T["finger2-3.R"]
    tip = Ri @ bones["finger2-3.R"]["tail"] + ti
    wristR, wt = T["wrist.R"]
    thumb_tip = T["finger1-3.R"][0] @ bones["finger1-3.R"]["tail"] + T["finger1-3.R"][1]
    frame = dict(
        nail=nm,
        index=unit(Ri @ (bones["finger2-3.R"]["tail"] - bones["finger2-1.R"]["head"])),
        palm=unit(wristR @ n_palm),
        arm=unit((T["lowerarm02.R"][0] @ (bones["lowerarm01.R"]["head"] - bones["wrist.R"]["head"]))),
    )
    # the mesh's own farthest point along the finger is the real tip
    own = np.sum((V - bones["finger2-3.R"]["head"]) ** 2, 1) < 0.35 ** 2
    cand = _skin(V[own], W[own], T)
    tip = cand[np.argmax(cand @ frame["index"])]
    frame["thumb"] = (thumb_tip - tip) * CM  # from the index tip to the thumb tip
    at = lambda b, k: T[b][0] @ bones[b][k] + T[b][1]
    inside = [at(f"finger{f}-{s}.R", "head") for f in (2, 3, 4, 5) for s in (1, 2, 3)]
    frame["fist"] = (np.mean(inside, 0) - tip) * CM                   # the middle of a closed hand
    frame["radial"] = unit(at("finger2-1.R", "head") - at("finger5-1.R", "head"))  # toward the thumb side
    return (P - tip) * CM, F, C, frame


def orient(frame, finger_to, palm_to):
    """Rotation taking the posed hand's index direction to `finger_to`, the palm toward `palm_to`."""
    def basis(a, b):
        a = unit(np.asarray(a, float))
        b = np.asarray(b, float)
        b = unit(b - a * (a @ b))
        return np.stack([a, b, np.cross(a, b)], 1)

    return basis(finger_to, palm_to) @ basis(frame["index"], frame["palm"]).T


@lru_cache(None)
def body(levels: int = 1):
    """The whole base mesh as a swimmer: skin, trunks and hair painted per vertex.
    Returns (V, F, C) in decimetres, y up, facing +z."""
    V, F, bones, weights = _source()
    eyes, grp = [], None
    for line in (MH / "base.obj").read_text().splitlines():
        if line.startswith("g "):
            grp = line.split()[1]
        elif line.startswith("f ") and grp in ("helper-l-eye", "helper-r-eye"):
            eyes.append([int(a.split("/")[0]) - 1 for a in line.split()[1:]])
    arm = np.zeros(len(V))
    for b, ws in weights.items():
        if any(k in b for k in ("arm", "wrist", "finger", "metacarpal")):
            for i, w in ws:
                arm[i] += w
    quads = np.array([f for f in F if len(f) == 4] + [f for f in eyes if len(f) == 4])
    used = np.unique(quads)
    remap = -np.ones(len(V), int)
    remap[used] = np.arange(len(used))
    P, Q = V[used], remap[quads]
    x, y, z = P.T
    trunks = ((y > -1.7) & (y < 1.45) & (arm[used] < 0.3)).astype(float)
    hair = ((y > 7.75) | ((y > 6.75) & (z < 0.45))).astype(float)
    eye = np.zeros(len(P))
    eye[remap[np.unique(np.array([f for f in eyes if len(f) == 4]))]] = 1
    A = np.stack([trunks, hair, eye], 1)
    for _ in range(levels):
        P, Q, A = subdivide(P, Q, A)
    C = np.tile(_hex("#C58B6F"), (len(P), 1))
    for mask, col in ((A[:, 0], "#D8432E"), (A[:, 1], "#3A2418"), (A[:, 2], "#2A1A12")):
        k = np.clip((mask - 0.3) * 2.5, 0, 1)[:, None]
        C = C * (1 - k) + _hex(col) * k
    F_ = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
    return P, F_, np.c_[C, np.ones(len(P))]
