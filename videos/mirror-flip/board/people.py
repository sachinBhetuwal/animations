"""Sculpted people: smooth-blended signed-distance shapes, meshed with manifold3d and cached.
A person is about 3 units tall, feet on z = 0, facing +y, seen from the camera's side."""
import hashlib
import json
import sys
from math import sqrt
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CACHE = HERE.parent / "assets" / "people"
VERSION = 2


def round_cone(a, b, ra, rb, squash=1.0):
    """Capsule from a to b whose radius goes ra -> rb; squash < 1 flattens it front to back."""
    ax, ay, az = a
    dx, dy, dz = b[0] - ax, (b[1] - ay) / squash, b[2] - az
    L2 = dx * dx + dy * dy + dz * dz or 1e-9

    def f(x, y, z):
        px, py, pz = x - ax, (y - ay) / squash, z - az
        t = (px * dx + py * dy + pz * dz) / L2
        t = 0.0 if t < 0 else 1.0 if t > 1 else t
        qx, qy, qz = px - dx * t, py - dy * t, pz - dz * t
        return (sqrt(qx * qx + qy * qy + qz * qz) - (ra + (rb - ra) * t)) * min(squash, 1.0)

    ext = max(ra, rb)
    f.box = [min(a[i], b[i]) - ext for i in range(3)] + [max(a[i], b[i]) + ext for i in range(3)]
    return f


def ellipsoid(c, r):
    def f(x, y, z):
        px, py, pz = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
        k0 = sqrt(px * px + py * py + pz * pz)
        qx, qy, qz = px / r[0], py / r[1], pz / r[2]
        k1 = sqrt(qx * qx + qy * qy + qz * qz) or 1e-9
        return k0 * (k0 - 1) / k1

    f.box = [c[i] - r[i] for i in range(3)] + [c[i] + r[i] for i in range(3)]
    return f


def mesh(parts, k, edge, key):
    """Blend `parts` (smooth minimum, radius k) into one smooth mesh (V, F), cached by `key`."""
    from manifold3d import Manifold

    path = CACHE / (hashlib.sha1(json.dumps([VERSION, k, edge, key]).encode()).hexdigest()[:16] + ".npz")
    if path.exists():
        z = np.load(path)
        return z["V"], z["F"]

    def solid(x, y, z):
        d = 1e9
        for f in parts:
            e = f(x, y, z)
            h = k - abs(d - e)
            d = (d if d < e else e) - (h * h * 0.25 / k if h > 0 else 0.0)
        return -d  # manifold: positive inside

    lo = [min(f.box[i] for f in parts) - k - edge for i in range(3)]
    hi = [max(f.box[i + 3] for f in parts) + k + edge for i in range(3)]
    m = Manifold.level_set(solid, [*lo, *hi], edge).to_mesh()
    V = np.array(m.vert_properties[:, :3], float)
    F = np.array(m.tri_verts, np.int64)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, V=V, F=F)
    return V, F


def hand(wrist, along, up, point=False):
    """Palm, thumb and four fingers. along: the way the fingers go; up: the thumb side."""
    w = np.array(wrist, float)
    a = np.array(along, float) / np.linalg.norm(along)
    u = np.array(up, float) - a * np.dot(up, a)
    u /= np.linalg.norm(u)
    n = np.cross(a, u)
    P = lambda s, t, r=0.0: tuple(float(v) for v in w + a * s + u * t + n * r)
    parts = [round_cone(P(0.0, 0), P(0.11, 0.0), 0.058, 0.072),
             round_cone(P(0.06, 0.04), P(0.15, 0.052), 0.036, 0.030),
             round_cone(P(0.06, -0.035), P(0.15, -0.045), 0.040, 0.030),
             round_cone(P(0.03, 0.055), P(0.095, 0.125, 0.02), 0.036, 0.027),  # thumb
             round_cone(P(0.095, 0.125, 0.02), P(0.16, 0.14, 0.035), 0.027, 0.022)]
    if point:
        parts.append(round_cone(P(0.12, 0.048), P(0.31, 0.056), 0.031, 0.023))  # index out
        for t in (0.005, -0.038, -0.074):
            parts.append(round_cone(P(0.15, t), P(0.15, t, 0.07), 0.026, 0.022))  # curled
    else:
        for t, ln in ((0.05, 0.27), (0.012, 0.29), (-0.028, 0.27), (-0.066, 0.235)):
            parts.append(round_cone(P(0.13, t), P(ln, t * 1.06, 0.012), 0.024, 0.019))
    return parts


def person(left=None, right=None):
    """{name: (V, F)} for a person. left/right: {"elbow", "wrist", "along", "up", "point"} or None (arm down)."""
    shirt = [round_cone((0, 0, 1.50), (0, 0.0, 2.05), 0.285, 0.33, 0.66),
             round_cone((-0.30, 0, 2.15), (0.30, 0, 2.15), 0.145, 0.145, 0.82),
             round_cone((0, 0, 2.13), (0, 0.005, 2.31), 0.19, 0.115, 0.8)]
    skin, hands, cuffs = [], [], []
    for side, pose in ((-1, left), (1, right)):
        s = (side * 0.39, 0.0, 2.14)
        pose = pose or {"elbow": (side * 0.50, -0.02, 1.70), "wrist": (side * 0.55, 0.03, 1.30),
                        "along": (side * 0.08, 0.05, -1.0), "up": (0, 1, 0)}
        e, wr = tuple(pose["elbow"]), tuple(pose["wrist"])
        shirt += [round_cone(s, e, 0.128, 0.096), round_cone(e, wr, 0.096, 0.070)]
        hands += hand(wr, pose["along"], pose["up"], pose.get("point", False))
    trousers = [round_cone((-0.10, 0, 1.50), (0.10, 0, 1.50), 0.17, 0.17, 0.74)]
    shoes = []
    for side in (-1, 1):
        hip, knee, ankle = (side * 0.125, 0, 1.44), (side * 0.175, 0.008, 0.80), (side * 0.20, -0.01, 0.17)
        trousers += [round_cone(hip, knee, 0.145, 0.112), round_cone(knee, ankle, 0.112, 0.090)]
        shoes += [round_cone((side * 0.20, -0.04, 0.10), (side * 0.215, 0.22, 0.08), 0.115, 0.085),
                  round_cone((side * 0.20, -0.02, 0.19), (side * 0.20, -0.03, 0.10), 0.095, 0.11)]
    skin = [ellipsoid((0, 0.01, 2.66), (0.215, 0.235, 0.265)), round_cone((0, 0.0, 2.28), (0, 0.01, 2.50), 0.093, 0.088),
            ellipsoid((-0.212, 0.0, 2.63), (0.035, 0.055, 0.07)), ellipsoid((0.212, 0.0, 2.63), (0.035, 0.055, 0.07)),
            ellipsoid((0, 0.238, 2.615), (0.028, 0.032, 0.052))]
    hair = [ellipsoid((0, -0.025, 2.72), (0.243, 0.262, 0.245)), ellipsoid((0, -0.10, 2.64), (0.225, 0.19, 0.22)),
            ellipsoid((0.03, 0.09, 2.87), (0.19, 0.17, 0.10))]
    cut = lambda x, y, z: (2.60 + 1.15 * y - z) * 0.65  # keep the hair above a line sloping up to the brow

    def trimmed(f, cut=cut):
        g = lambda x, y, z: max(f(x, y, z), cut(x, y, z))
        g.box = f.box
        return g

    hem = lambda x, y, z: 1.43 - z  # a straight shirt hem over the trousers
    shirt = [trimmed(f, hem) for f in shirt]
    eyes = [ellipsoid((s * 0.078, 0.222, 2.665), (0.026, 0.020, 0.033)) for s in (-1, 1)]
    brows = [round_cone((s * 0.045, 0.232, 2.735), (s * 0.125, 0.205, 2.742), 0.012, 0.010) for s in (-1, 1)]
    mouth = [round_cone((-0.05, 0.215, 2.525), (0.0, 0.228, 2.512), 0.010, 0.012),
             round_cone((0.0, 0.228, 2.512), (0.05, 0.215, 2.525), 0.012, 0.010)]
    key = lambda n: [n, repr((left, right))]
    return {"shirt": mesh(shirt, 0.045, 0.022, key("shirt")),
            "eyes": mesh(eyes, 0.004, 0.006, ["eyes"]), "brows": mesh(brows, 0.006, 0.005, ["brows"]),
            "mouth": mesh(mouth, 0.006, 0.005, ["mouth"]),
            "trousers": mesh(trousers, 0.045, 0.022, ["trousers"]),
            "shoes": mesh(shoes, 0.04, 0.016, ["shoes"]),
            "skin": mesh(skin, 0.035, 0.014, ["skin"]),
            "hands": mesh(hands, 0.022, 0.009, key("hands")),
            "hair": mesh([trimmed(f) for f in hair], 0.04, 0.015, ["hair"])}


LOOKS = {"you": {"shirt": "#3F74B5", "trousers": "#2E3646", "shoes": "#F2EFE8", "skin": "#D9A07C", "hands": "#D9A07C",
                 "hair": "#3A2A22", "eyes": "#1B1512", "brows": "#3A2A22", "mouth": "#9C5A4E"},
         "other": {"shirt": "#7B5BC9", "trousers": "#2E3646", "shoes": "#F2EFE8", "skin": "#D9A07C", "hands": "#D9A07C",
                   "hair": "#3A2A22", "eyes": "#1B1512", "brows": "#3A2A22", "mouth": "#9C5A4E"}}


def model(at=(0.0, 0.0), yaw=0.0, scale=1.0, look="you", mirrored=False, marked=None, **pose):
    """The person as a ManimGX group. yaw 180: facing the camera. marked: 1 or -1 colours that side's hand
    amber (+1 = the person's own right, facing +y)."""
    import manimgx as m

    from kit import three

    a = np.radians(yaw)
    R = np.array(((np.cos(a), -np.sin(a), 0), (np.sin(a), np.cos(a), 0), (0, 0, 1)))
    out = []
    for name, (V, F) in person(**pose).items():
        pieces = [(F, LOOKS[look][name])]
        if name == "hands" and marked:
            sel = V[F][:, :, 0].mean(1) * marked > 0
            pieces = [(F[sel], "#FF9A0E"), (F[~sel], LOOKS[look][name])]
        for faces, color in pieces:
            if not len(faces):
                continue
            used, inv = np.unique(faces, return_inverse=True)
            v = (V[used] * scale) @ R.T + (at[0], at[1], 0.0)
            f = inv.reshape(-1, 3)
            if mirrored:
                v = v * (1, -1, 1)
                f = f[:, ::-1]
            mat = three.material("matte" if name in ("shirt", "trousers", "hair") else "satin")
            out.append(m.MeshMobject(v, f, fill_color=color, material=mat))
    return m.Group(*out)
