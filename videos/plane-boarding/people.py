"""The passengers (Quaternius CC0 rigged people, posed per frame by glb.py) and our own roller bags:
a passenger can walk, stop, heave a bag over their head and sit. Metres, z up,
a person stands on z = 0 facing +x before `yaw` turns them. `crowd()` merges any number of people
into one mesh per material (fixed topology per pose set), like braess-paradox's `fleet()`.

Shirt colour = the passenger's zone (look.py); everything else varies per person from a seed."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import manimgx as m
import numpy as np

import glb
import shapes as G
from look import LOOK

X = LOOK.extra


@dataclass(frozen=True)
class Person:
    x: float
    y: float
    yaw: float = 0.0          # radians, 0 = facing +x
    pose: str = "stand"       # stand | walk | lift | sit | wait | reach
    phase: float = 0.0        # walk cycle 0..1, lift 0 (bag at chest) .. 1 (bag in the bin)
    shirt: str = "#888888"
    seed: int = 0
    bag: bool = True          # a roller bag (walking/standing: rolled behind; lift: overhead)
    z: float = 0.0
    glow: float = 0.0         # 0..1: a gold rim on the person (the one who is stowing)


# ── primitives ───────────────────────────────────────────────────────────────────────────
def _catmull(p, n=4):
    p = np.asarray(p, float)
    if len(p) < 3:
        return np.linspace(p[0], p[-1], 2 + n)
    c = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    out.append(c[-2])
    return np.array(out)


def limb(points, radii, sides=14, n=4):
    """A smooth tube through `points` with radius interpolated from `radii`, rounded ends."""
    P = _catmull(points, n)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s0 = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.asarray(points, float), axis=0), axis=1))]
    R = np.interp(s / s[-1], s0 / s0[-1], radii)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    ref = np.array([0, 0, 1.0]) if abs(T[0, 2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(T[0], ref)
    a /= np.linalg.norm(a)
    A = [a]
    for i in range(1, len(P)):  # parallel transport: no twist
        v = A[-1] - T[i] * (A[-1] @ T[i])
        A.append(v / np.linalg.norm(v))
    A = np.array(A)
    B = np.cross(T, A)
    t = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    ring = lambda p, r, a, b: p + r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)
    rings = []
    for k, f in ((0, 0.45), (0, 0.8)):  # rounded start
        rings.append(ring(P[0] - T[0] * R[0] * np.sqrt(1 - f * f) * 0.9, R[0] * f, A[0], B[0]))
    rings += [ring(P[i], R[i], A[i], B[i]) for i in range(len(P))]
    for f in (0.8, 0.45):  # rounded end
        rings.append(ring(P[-1] + T[-1] * R[-1] * np.sqrt(1 - f * f) * 0.9, R[-1] * f, A[-1], B[-1]))
    return G.loft(rings, caps=True)


def ellipsoid(c, r, nu=18, nv=12, keep=None):
    """An ellipsoid (rx, ry, rz) at c. `keep(dir) -> bool` drops faces (hair caps)."""
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(-np.pi / 2, np.pi / 2, nv + 1)
    D = np.array([[np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)] for b in v for a in u])
    V = D * np.asarray(r) + np.asarray(c, float)
    F = []
    for j in range(nv):
        for i in range(nu):
            a, b = j * nu + i, j * nu + (i + 1) % nu
            for tri in ([a, b, b + nu], [a, b + nu, a + nu]):
                if keep is None or keep(D[tri].mean(0)):
                    F.append(tri)
    return G.outward(V, np.array(F, np.int64)) if keep is None else (V, np.array(F, np.int64)[:, ::-1])


def rounded_block(c, size, power=5.0, n=24, rings=10, axis="z"):
    """A box with softly rounded edges (superellipse section swept along `axis`, rounded ends)."""
    w, d, h = np.asarray(size, float) / 2
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    sx = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / power)
    sy = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / power)
    out = []
    zs = np.sin(np.linspace(-np.pi / 2, np.pi / 2, rings))
    for z in zs:
        k = (1 - np.abs(z) ** power) ** (1 / power)
        out.append(np.c_[w * k * sx, d * k * sy, np.full(n, h * z)])
    V, F = G.loft([o for o in out], caps=True)
    if axis == "x":
        V = V[:, [2, 0, 1]]
    elif axis == "y":
        V = V[:, [0, 2, 1]]
    return V + np.asarray(c, float), F


def torso(base, top_z, lean=0.0, width=0.19, depth=0.115, belly=0.0):
    """The torso from the hips up: rounded-rectangle sections, chest wider, shoulders sloped."""
    stations = [(0.00, 0.165, 0.105), (0.10, 0.155 + belly * 0.3, 0.110 + belly), (0.22, 0.160 + belly * 0.2, 0.118 + belly * 0.6),
                (0.36, 0.185, 0.122), (0.46, width, 0.115), (0.52, width - 0.02, 0.10), (0.56, 0.12, 0.075), (0.58, 0.06, 0.05)]
    L = top_z - base[2]
    t = np.linspace(0, 2 * np.pi, 22, endpoint=False)
    rings = []
    for f, hw, hd in stations:
        z = base[2] + f / 0.58 * L
        px = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / 3.4)
        py = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / 3.4)
        ring = np.c_[hd * px + lean * (z - base[2]), hw * py, np.full(len(t), z)]
        rings.append(ring + [base[0], base[1], 0])
    return G.loft(rings, caps=True)


def _rot(yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _ry(a):  # rotation about y (pitch a forward-down for +x)
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


# ── the bag ──────────────────────────────────────────────────────────────────────────────
BAG = (0.24, 0.38, 0.55)  # depth (x), width (y), height (z) of a cabin roller bag


@lru_cache(maxsize=None)
def bag_model():
    """{material: [(V, F, colour or None for the bag's own colour)]}, standing on z = 0, centred."""
    d, w, h = BAG
    body = rounded_block((0, 0, h / 2 + 0.03), (d, w, h), power=5, n=32, rings=22)
    parts = {"bag": [(body, None)]}
    trim = []
    trim.append((rounded_block((0, 0, h / 2 + 0.03), (d + 0.012, w + 0.012, 0.02), power=8, n=28, rings=4), "#1C1D21"))  # zip seam
    for sy in (-1, 1):
        trim.append((G.beam((-d / 2 + 0.03, sy * 0.06, h + 0.03), (-d / 2 + 0.03, sy * 0.06, h + 0.22), 0.016, 0.016), "#9EA4AB"))
        trim.append((G.cyl((-d / 2 + 0.035, sy * (w / 2 - 0.04), 0.03), 0.03, 0.03, axis="y", n=14), "#141518"))
        trim.append((G.cyl((d / 2 - 0.035, sy * (w / 2 - 0.04), 0.03), 0.03, 0.03, axis="y", n=14), "#141518"))
    trim.append((G.beam((-d / 2 + 0.03, -0.075, h + 0.22), (-d / 2 + 0.03, 0.075, h + 0.22), 0.03, 0.026), "#2B2C30"))
    trim.append((G.beam((d / 2 + 0.004, -0.05, h * 0.7), (d / 2 + 0.004, 0.05, h * 0.7), 0.02, 0.02), "#2B2C30"))  # side grip
    parts["trim"] = trim
    return parts


def bag_parts(at, R, color):
    """World-placed bag parts: list of (V, F, rgb, material)."""
    out = []
    for mat, ps in bag_model().items():
        for (V, F), col in ps:
            out.append((V @ R.T + at, F, G.rgb(col) if col else G.rgb(color), mat))
    return out


# ── the person (downloaded rigged models, posed per frame: glb.py) ──────────────────────
MODELS = ["casual", "business_man", "hoodie", "woman_b", "woman_c", "man", "woman_dress"]
TOP = {"casual": ("LightBrown", 0.0), "business_man": ("Suit", 0.92), "hoodie": ("Purple", 0.9),
       "woman_b": ("LimeGreen", 0.0), "woman_c": ("White", 1.0), "man": ("Shirt", 0.0), "woman_dress": ("Dress", 0.0)}
SKIN = {"Skin", "Skin_Darker"}
HAIR = {"Hair", "Hair_Blond"}
CLIP = {"walk": "Walk", "idle": "Idle", "sit": None}
HUMAN = {"man": "Man_", "woman_dress": "Female_"}
WALK_STEPS = 16


def _clip(model, kind):
    pre = HUMAN.get(model)
    if pre:
        return {"walk": pre + "Walk", "idle": pre + "Idle", "sit": pre + "Sitting"}[kind]
    return {"walk": "Walk", "idle": "Idle", "sit": "Idle"}[kind]


def _traits(seed):
    rng = np.random.default_rng(seed + 101)
    return dict(model=MODELS[seed % len(MODELS)], skin=X["skin"][rng.integers(len(X["skin"]))],
                hair=X["hair"][rng.integers(len(X["hair"]))], bag=X["bags"][rng.integers(len(X["bags"]))],
                idle_t=float(rng.uniform(0, 1.5)), height=float(rng.uniform(0.95, 1.05)))


SIT_ARMS = [(-28, 45)]  # upper arm back a little, elbows bent down: hands in the lap


def _extra(model, pose, f):
    """Our own bone rotations (world axes: x forward, y left, z up) on top of the clip."""
    if pose == "lift":  # both arms forward and up, elbows bent under the bag
        up = -95 - 60 * f
        return (("UpperArm.L", (0, 1, 0), up), ("UpperArm.R", (0, 1, 0), up),
                ("UpperArm.L", (1, 0, 0), -12), ("UpperArm.R", (1, 0, 0), 12),
                ("LowerArm.L", (0, 1, 0), -35 + 25 * f), ("LowerArm.R", (0, 1, 0), -35 + 25 * f))
    if pose == "reach":
        return (("UpperArm.L", (0, 1, 0), -160), ("UpperArm.R", (0, 1, 0), -160),
                ("LowerArm.L", (0, 1, 0), -10), ("LowerArm.R", (0, 1, 0), -10))
    if pose == "sit" and model not in HUMAN:
        ua, la = SIT_ARMS[int(f) % len(SIT_ARMS)]
        return (("UpperLeg.L", (0, 1, 0), -88), ("UpperLeg.R", (0, 1, 0), -88),
                ("LowerLeg.L", (0, 1, 0), 88), ("LowerLeg.R", (0, 1, 0), 88),
                ("UpperArm.L", (0, 1, 0), ua), ("UpperArm.R", (0, 1, 0), ua),
                ("LowerArm.L", (0, 1, 0), la), ("LowerArm.R", (0, 1, 0), la))
    return ()


@lru_cache(maxsize=4096)
def _posed(model, pose, q):
    """(parts, joints) for a model in a pose; q = quantised phase / idle time."""
    if pose == "walk":
        clip = _clip(model, "walk")
        t = q / WALK_STEPS * glb.clips(model)[clip.split("|")[-1]]
        extra = ()
    elif pose == "sit":
        clip = _clip(model, "sit")
        t = 4.0 if model in HUMAN else 0.0
        extra = _extra(model, "sit", q)
    else:
        clip = _clip(model, "idle")
        t = q / 10.0
        extra = _extra(model, pose, q / 10.0 if pose == "lift" else 0)
        if pose == "lift":
            t = 0.0
    parts = glb.pose(model, clip, t, extra)
    k, c = glb.frame(model)
    joints = {n: (p - c) * k for n, p in parts["__joints__"].items()}
    out = {}
    rest = glb.pose(model, None, 0.0)
    for mat, val in parts.items():
        if mat == "__joints__":
            continue
        V, F, rgb = val
        C = np.asarray(rgb, float)
        C = np.tile(C, (len(V), 1)) if C.ndim == 1 else C
        C = np.clip(C, 0, 1) ** (1 / 2.2)
        top_mask = np.zeros(len(V), bool)
        tm, zmin = TOP[model]
        if mat == tm:
            zr = (rest[mat][0][:, 2] - c[2]) * k
            top_mask = zr >= zmin
        out[mat] = ((V - c) * k, F, C, top_mask)
    if pose == "sit":  # lower the body onto the cushion: hips to seat height
        hz = np.mean([joints[b][2] for b in joints if b.startswith("UpperLeg")])
        dz = 0.55 - hz
        out = {m_: (V + [0, 0, dz], F, C, t_) for m_, (V, F, C, t_) in out.items()}
        joints = {n: p + [0, 0, dz] for n, p in joints.items()}
    return out, joints


def _hands(joints):
    L = joints.get("Wrist.L", joints.get("Palm.L"))
    R = joints.get("Wrist.R", joints.get("Palm.R"))
    return L, R


def person_parts(p: Person):
    """[(V, F, rgb array, material)] for one passenger in world space."""
    tr = _traits(p.seed)
    model = tr["model"]
    pose = {"stand": "idle", "wait": "idle"}.get(p.pose, p.pose)
    if pose == "walk":
        q = int(round(p.phase * WALK_STEPS)) % WALK_STEPS
    elif pose == "lift":
        q = int(round(np.clip(p.phase, 0, 1) * 10))
    elif pose == "idle":
        q = int(tr["idle_t"] * 10) % 15
    else:
        q = int(p.phase) if pose == "sit" else 0
    parts, joints = _posed(model, pose if pose != "idle" else "idle", q)
    shirt = G.rgb(p.shirt)
    skin, hair = G.rgb(tr["skin"]), G.rgb(tr["hair"])
    R, T = _rot(p.yaw), np.array([p.x, p.y, p.z])
    h = tr["height"]
    out = []
    for mat, (V, F, C, top) in parts.items():
        C = C.copy()
        if top.any():
            C[top] = shirt
        if mat in SKIN:
            C[:] = skin * (0.85 if mat == "Skin_Darker" else 1.0)
        if mat in HAIR:
            C[:] = hair
        kind = "skin" if mat in SKIN else "hair" if mat in HAIR else "cloth"
        out.append(((V * h) @ R.T + T, F, C, kind))
    # the bag
    Lh, Rh = _hands(joints)
    if p.bag and pose in ("walk", "idle"):
        hand = Rh * h
        tilt = np.radians(30 if pose == "walk" else 0)
        Rb = _ry(-tilt)
        grip = np.array([-BAG[0] / 2 + 0.03, 0, BAG[2] + 0.235])
        at = hand + [-0.02, -0.06, -0.03] - Rb @ grip
        if pose != "walk":
            at = np.array([0.42, -0.06, 0.0])  # the bag stands in front of its owner
        for V, F, rgb, mat in bag_parts(at, Rb, tr["bag"]):
            out.append((V @ R.T + T, F, np.tile(rgb, (len(V), 1)), mat))
    elif p.bag and pose == "lift":
        c = (Lh + Rh) / 2 * h + [0.02, 0, 0.12]
        Rb = _ry(np.radians(90))
        at = c - Rb @ np.array([0, 0, BAG[2] / 2 + 0.03])
        for V, F, rgb, mat in bag_parts(at, Rb, tr["bag"]):
            out.append((V @ R.T + T, F, np.tile(rgb, (len(V), 1)), mat))
    return out


MATS = {"cloth": dict(metallic=0.0, roughness=0.72, reflectance=0.38),
        "skin": dict(metallic=0.0, roughness=0.5, reflectance=0.45),
        "hair": dict(metallic=0.0, roughness=0.55, reflectance=0.4),
        "trim": dict(metallic=0.15, roughness=0.5, reflectance=0.4),
        "bag": dict(metallic=0.2, roughness=0.32, reflectance=0.55)}


def merge(parts, opacity=1.0) -> m.Group:
    """[(V, F, rgb, material)] -> one MeshMobject per material."""
    by = {}
    for V, F, rgb, mat in parts:
        by.setdefault(mat, []).append((V, F, rgb))
    g = m.Group()
    for mat, items in by.items():
        Vs, Fs, Cs, off = [], [], [], 0
        for V, F, rgb in items:
            Vs.append(V)
            Fs.append(F + off)
            rgb = np.asarray(rgb, float)
            rgb = np.tile(rgb, (len(V), 1)) if rgb.ndim == 1 else rgb
            Cs.append(np.c_[np.clip(rgb, 0, 1), np.full(len(V), opacity)])
            off += len(V)
        mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
        mob.set_material(m.Material(**MATS.get(mat, MATS["cloth"])))
        g.add(mob)
    return g


def stowed(bags) -> m.Group:
    """Bags in the bins: [(at, side, colour)], each lying on its side, wheels toward the wall, `at`
    = the end of the bag against the wall, at the bag's mid height."""
    parts = []
    for at, side, color in bags:
        # bag axes: height (z) -> -side*x (from the wall in), width (y) -> z, depth (x) -> y
        R = np.array([[0, 0, -side], [1, 0, 0], [0, 1, 0]], float).T.T
        R = np.array([[0.0, 0.0, -side], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
        parts += [(V, F, rgb, mat) for V, F, rgb, mat in bag_parts(np.asarray(at, float), R, color)]
    return merge(parts)


def crowd(people: list[Person], extra_bags=()) -> m.Group:
    """Everyone as one mesh per material. `extra_bags` = [(at, yaw, colour)] bags lying in bins."""
    parts = []
    for p in people:
        parts += person_parts(p)
    for at, yaw, color in extra_bags:
        parts += bag_parts(np.asarray(at, float), _rot(yaw) @ _ry(np.radians(90)), color)
    return merge(parts)
