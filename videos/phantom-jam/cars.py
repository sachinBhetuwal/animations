"""phantom-jam copy of videos/braess-paradox/cars.py (same cars; side mirrors remodelled as wedge
housings with a dark glass face, 2026-11-30 Gate C review).

Our own cars (no downloads): smooth lofted bodies, glass cabins with painted pillars, round wheels
with hubcaps, lamps. Eight body styles from one kit of parts. A car is one unit long for a sedan,
nose to +x, standing on z = 0. `fleet()` merges any number of cars into one mesh per material, so a
moving fleet keeps a fixed topology."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

import manimgx as m
import numpy as np

import shapes as G


LAMP_OFF = "#3E1513"  # a tail lamp with the foot off the brake

@dataclass(frozen=True)
class Car:
    x: float
    y: float
    z: float = 0.0
    yaw: float = 0.0  # radians, 0 = driving to +x
    length: float = 0.4
    color: str | None = "#E9E4D8"
    kind: str = "sedan"  # sedan | hatch | cab | sports | suv | luxury | van | delivery | truck
    brake: bool = False
    pitch: float = 0.0  # radians, nose up positive (ramps)
    girth: float = 1.0  # wider and taller than true, so a small car still reads


def _smooth_stations(stations, n: int = 4):
    """More rings between the given ones, along a smooth curve, so highlights run unbroken."""
    c = np.asarray(stations, float)
    c = np.vstack([c[0], c, c[-1]])
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            v = 0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2 + (3 * p1 - p0 - 3 * p2 + p3) * t**3)
            v[0] = p1[0] + (p2[0] - p1[0]) * t  # stations stay in order along the car
            out.append(v)
    out.append(c[-2])
    return out


def _body(stations, power=4.2, n=32):
    """(x, half width, bottom, top) rings of rounded-rectangle section."""
    rings = []
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ct, st = np.cos(t), np.sin(t)
    for x, hw, zb, zt in _smooth_stations(stations):
        y = hw * np.sign(ct) * np.abs(ct) ** (2 / power)
        z = (zb + zt) / 2 + (zt - zb) / 2 * np.sign(st) * np.abs(st) ** (2 / power)
        rings.append(np.c_[np.full_like(y, x), y, z])
    return G.loft(rings, caps=True, hard_caps=True)


def _cabin(stations, lift: float = 0.0):
    """A greenhouse with rounded roof edges: (x, half width at the sill, at the roof, sill z, top z)."""
    rings = []
    for x, wb, wt, zb, zt in stations:
        zt = zt + lift
        k = min(0.03, (zt - zb) * 0.45)
        pts = [(-wb, zb), (-wt - 0.008, zt - k), (-wt + 0.006, zt - k * 0.35), (-wt + 0.03, zt),
               (wt - 0.03, zt), (wt - 0.006, zt - k * 0.35), (wt + 0.008, zt - k), (wb, zb)]
        rings.append(np.array([[x, y, z] for y, z in pts]))
    return G.loft(rings, caps=True, hard_caps=True)


def _wheel(x, y, r, w, sgn):
    """A rounded tyre, a bright disc, five dark slots and a hub cap."""
    n = 28
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    rings = []
    for off, rad in ((-0.5, 0.80), (-0.42, 0.95), (-0.22, 1.0), (0.22, 1.0), (0.42, 0.95), (0.5, 0.80)):
        rings.append(np.c_[x + r * rad * np.cos(t), np.full(n, y + off * w), r + r * rad * np.sin(t)])
    rubber = [(G.loft(rings, caps=True, hard_caps=True), "#141518")]
    face = y + sgn * w * 0.5
    metal = [(G.cyl((x, face + sgn * 0.003, r), r * 0.62, 0.008, axis="y", n=28), "#D5DAE0"),
             (G.cyl((x, face + sgn * 0.009, r), r * 0.2, 0.012, axis="y", n=16), "#8E959C")]
    for k in range(5):
        a = 2 * np.pi * k / 5 + 0.3
        rubber.append((G.cyl((x + r * 0.41 * np.cos(a), face + sgn * 0.008, r + r * 0.41 * np.sin(a)), r * 0.095, 0.006,
                             axis="y", n=10), "#3A3E44"))
    return rubber, metal


# body: (x, half width, bottom, top). cabin: (x, half width sill, half width roof, sill, top).
# roof: the stretch of the cabin that is painted. pillars: (x, width) of the painted uprights.
_SEDAN = dict(
    body=[(-0.50, 0.165, 0.100, 0.200), (-0.475, 0.212, 0.072, 0.248), (-0.38, 0.229, 0.062, 0.262),
          (-0.18, 0.232, 0.062, 0.256), (0.17, 0.232, 0.062, 0.250), (0.33, 0.226, 0.062, 0.228),
          (0.455, 0.212, 0.068, 0.196), (0.50, 0.165, 0.100, 0.156)],
    cabin=[(-0.35, 0.200, 0.186, 0.235, 0.252), (-0.25, 0.209, 0.170, 0.235, 0.386), (-0.10, 0.212, 0.172, 0.235, 0.404),
           (0.045, 0.210, 0.168, 0.235, 0.390), (0.20, 0.200, 0.186, 0.235, 0.252)],
    roof=(1, 3), pillars=((-0.105, 0.030), (-0.24, 0.045)), wheels=(-0.30, 0.305), r=0.094)
STYLES = {
    "sedan": _SEDAN,
    "cab": _SEDAN,
    "hatch": dict(_SEDAN, cabin=[(-0.465, 0.196, 0.178, 0.238, 0.262), (-0.40, 0.208, 0.170, 0.235, 0.384),
                                 (-0.12, 0.212, 0.172, 0.235, 0.402), (0.045, 0.210, 0.168, 0.235, 0.388),
                                 (0.20, 0.200, 0.186, 0.235, 0.252)],
                  pillars=((-0.115, 0.030), (-0.39, 0.040))),
    "sports": dict(
        body=[(-0.50, 0.185, 0.090, 0.215), (-0.46, 0.226, 0.062, 0.245), (-0.30, 0.240, 0.052, 0.246),
              (-0.05, 0.232, 0.052, 0.222), (0.20, 0.232, 0.052, 0.215), (0.38, 0.226, 0.052, 0.182),
              (0.47, 0.205, 0.060, 0.150), (0.50, 0.160, 0.085, 0.122)],
        cabin=[(-0.33, 0.200, 0.180, 0.215, 0.238), (-0.20, 0.206, 0.150, 0.210, 0.326), (-0.07, 0.208, 0.152, 0.208, 0.338),
               (0.02, 0.206, 0.148, 0.208, 0.326), (0.22, 0.196, 0.180, 0.200, 0.216)],
        roof=(1, 3), pillars=((-0.16, 0.05),), wheels=(-0.30, 0.30), r=0.082),
    "suv": dict(
        body=[(-0.50, 0.185, 0.120, 0.270), (-0.475, 0.228, 0.090, 0.305), (-0.36, 0.242, 0.080, 0.312),
              (0.05, 0.242, 0.080, 0.305), (0.30, 0.238, 0.080, 0.285), (0.455, 0.222, 0.088, 0.250),
              (0.50, 0.175, 0.120, 0.205)],
        cabin=[(-0.475, 0.205, 0.188, 0.290, 0.320), (-0.43, 0.218, 0.184, 0.290, 0.468), (-0.15, 0.222, 0.186, 0.290, 0.482),
               (0.02, 0.220, 0.182, 0.290, 0.470), (0.19, 0.208, 0.196, 0.288, 0.305)],
        roof=(1, 3), pillars=((-0.09, 0.034), (-0.30, 0.034), (-0.425, 0.04)), wheels=(-0.31, 0.31), r=0.108),
    "van": dict(
        body=[(-0.50, 0.195, 0.115, 0.285), (-0.48, 0.232, 0.085, 0.300), (-0.20, 0.240, 0.078, 0.298),
              (0.20, 0.240, 0.078, 0.292), (0.40, 0.232, 0.082, 0.268), (0.485, 0.215, 0.095, 0.238),
              (0.515, 0.170, 0.125, 0.200)],
        cabin=[(-0.49, 0.222, 0.204, 0.280, 0.470), (-0.455, 0.232, 0.208, 0.280, 0.520), (0.12, 0.232, 0.206, 0.280, 0.520),
               (0.24, 0.226, 0.196, 0.280, 0.495), (0.39, 0.208, 0.196, 0.270, 0.285)],
        roof=(1, 3), pillars=((0.10, 0.032), (-0.15, 0.20), (-0.43, 0.06)), wheels=(-0.31, 0.33), r=0.105),
    "truck": dict(
        body=[(-0.52, 0.200, 0.110, 0.245), (-0.49, 0.232, 0.085, 0.262), (-0.10, 0.234, 0.080, 0.262),
              (0.10, 0.240, 0.080, 0.290), (0.34, 0.238, 0.080, 0.282), (0.465, 0.222, 0.090, 0.250),
              (0.51, 0.175, 0.120, 0.205)],
        cabin=[(-0.095, 0.212, 0.198, 0.270, 0.290), (-0.06, 0.222, 0.188, 0.270, 0.455), (0.07, 0.224, 0.188, 0.270, 0.466),
               (0.16, 0.220, 0.182, 0.270, 0.455), (0.30, 0.208, 0.198, 0.270, 0.290)],
        roof=(1, 3), pillars=((-0.055, 0.04),), wheels=(-0.33, 0.32), r=0.108),
    "delivery": dict(
        body=[(-0.54, 0.200, 0.100, 0.190), (-0.50, 0.220, 0.085, 0.200), (0.10, 0.220, 0.085, 0.200),
              (0.18, 0.236, 0.082, 0.285), (0.38, 0.236, 0.082, 0.278), (0.49, 0.222, 0.090, 0.248),
              (0.535, 0.180, 0.120, 0.205)],
        cabin=[(0.16, 0.224, 0.205, 0.270, 0.440), (0.19, 0.228, 0.202, 0.270, 0.490), (0.27, 0.228, 0.200, 0.270, 0.488),
               (0.34, 0.222, 0.192, 0.270, 0.470), (0.44, 0.208, 0.198, 0.262, 0.280)],
        roof=(0, 3), pillars=((0.19, 0.03),), wheels=(-0.34, 0.36), r=0.105),
}
STYLES["luxury"] = STYLES["suv"]


@lru_cache(maxsize=None)
def model(kind: str):
    """{material: [(mesh, colour or None for body paint), …]}."""
    st = STYLES[kind]
    paint = [(_body(st["body"]), None)]
    cabin = st["cabin"]
    glass = [(_cabin(cabin), "#142133")]
    lo, hi = st["roof"]
    roof = [(x, wt - 0.012, wt - 0.022, zt - 0.014, zt) for x, wb, wt, zb, zt in cabin[lo:hi + 1]]
    paint.append((_cabin(roof, lift=0.007), None))
    xs = np.array([c[0] for c in cabin])
    for x, w in st["pillars"]:  # painted uprights, flush with the glass
        wb, wt, zb, zt = (float(np.interp(x, xs, [c[k] for c in cabin])) for k in (1, 2, 3, 4))
        for sgn in (-1, 1):  # a thin slab leaning in with the glass, `w` along the car
            lo_, hi_ = sgn * (wb + 0.001), sgn * (wt + 0.003)
            corners = [(x - w / 2, lo_ - 0.006, zb), (x + w / 2, lo_ - 0.006, zb), (x + w / 2, lo_ + 0.006, zb),
                       (x - w / 2, lo_ + 0.006, zb), (x - w / 2, hi_ - 0.006, zt - 0.026), (x + w / 2, hi_ - 0.006, zt - 0.026),
                       (x + w / 2, hi_ + 0.006, zt - 0.026), (x - w / 2, hi_ + 0.006, zt - 0.026)]
            paint.append((G.hexahedron(corners), None))
    rubber, metal, lamps = [], [], []
    r = st["r"]
    at = [s[0] for s in st["body"]]
    tops = [s[3] for s in st["body"]]
    nose, tail = at[-1], at[0]
    half = max(s[1] for s in st["body"])
    sill = float(np.interp(0.0, at, tops))
    front_wheel, rear_wheel = st["wheels"][1], st["wheels"][0]
    for x in st["wheels"]:
        for sgn in (-1, 1):
            tyre, discs = _wheel(x, sgn * (half - 0.026), r, 0.082, sgn)
            rubber += tyre
            metal += discs
            rubber.append((G.arch((x, sgn * (half - 0.004), r), r + 0.018, 0.022, 0.014, n=24), "#1A1B1F"))
    front = float(np.interp(nose - 0.012, at, tops))
    rear = float(np.interp(tail + 0.02, at, tops))
    for sgn in (-1, 1):
        lamps.append((G.cyl((nose - 0.004, sgn * 0.112, front - 0.012), 0.027, 0.016, axis="x", n=16), "#FFF4CF"))
        lamps.append((G.box((tail + 0.001, sgn * 0.128, rear - 0.045), (0.014, 0.062, 0.032)), "tail"))
        mx, mz = cabin[-1][0] - 0.03, sill + 0.03
        # side mirror: a short arm at the A-pillar base, a tapered wedge housing, a dark glass face
        rubber.append((G.beam((mx, sgn * (half - 0.02), mz - 0.004), (mx - 0.004, sgn * (half + 0.01), mz), 0.014, 0.008),
                       "#24262C"))
        o = sgn * (half + 0.01)
        w = sgn * 0.034
        paint.append((G.hexahedron([(mx - 0.006, o, mz - 0.013), (mx + 0.016, o, mz - 0.01), (mx + 0.012, o + w, mz - 0.008),
                                    (mx - 0.006, o + w, mz - 0.011), (mx - 0.006, o, mz + 0.017), (mx + 0.016, o, mz + 0.014),
                                    (mx + 0.012, o + w, mz + 0.012), (mx - 0.006, o + w, mz + 0.015)][::1]), None))
        rubber.append((G.box((mx - 0.0075, o + w / 2, mz + 0.002), (0.003, abs(w) * 0.85, 0.024)), "#141A22"))
        for x in (rear_wheel + 0.2, front_wheel - 0.2):  # door handles
            metal.append((G.box((x, sgn * (half + 0.001), sill - 0.045), (0.042, 0.008, 0.011)), "#B9C0C7"))
        rubber.append((G.box(((rear_wheel + front_wheel) / 2, sgn * (half - 0.004), 0.083),
                             (front_wheel - rear_wheel - 2 * r - 0.03, 0.012, 0.03)), "#24262C"))  # sills
    for x, sgn in ((nose - 0.006, 1), (tail + 0.006, -1)):  # bumpers and plates
        rubber.append((G.box((x, 0.0, 0.118), (0.022, half * 1.42, 0.036)), "#25272E"))
        lamps.append((G.box((x + sgn * 0.012, 0.0, 0.122), (0.004, 0.09, 0.026)), "#E9ECEF"))
    rubber.append((G.box((nose - 0.002, 0.0, front - 0.03), (0.012, 0.12, 0.03)), "#1C1E24"))  # grille
    if kind == "cab":
        paint.append((G.box((-0.09, 0.0, 0.44), (0.085, 0.20, 0.052)), "#FBF3DA"))
        for sgn in (-1, 1):  # a two-row checker band along the doors
            rubber.append((G.box((-0.005, sgn * (half - 0.0005), 0.196), (0.40, 0.003, 0.044)), "#F4F1E6"))
            for i in range(16):
                for row in range(2):
                    if (i + row) % 2 == 0:
                        rubber.append((G.box((-0.1925 + i * 0.025, sgn * (half + 0.0015), 0.185 + row * 0.022),
                                             (0.025, 0.002, 0.022)), "#17181C"))
    if kind == "delivery":
        paint.append((G.box((-0.185, 0.0, 0.40), (0.66, 0.48, 0.40)), "#EDE8DC"))
        for sgn in (-1, 1):  # a stripe in its own colour
            paint.append((G.box((-0.185, sgn * 0.2415, 0.40), (0.62, 0.004, 0.09)), None))
        rubber.append((G.box((-0.517, 0.0, 0.40), (0.004, 0.012, 0.36)), "#8D8A82"))
    if kind == "truck":
        for sgn in (-1, 1):  # the walls of the bed
            paint.append((G.box((-0.30, sgn * 0.208, 0.292), (0.38, 0.034, 0.07)), None))
        paint.append((G.box((-0.488, 0.0, 0.292), (0.026, 0.44, 0.07)), None))
        rubber.append((G.box((-0.30, 0.0, 0.262), (0.36, 0.37, 0.008)), "#2E3036"))
    return {"paint": paint, "glass": glass, "rubber": rubber, "metal": metal, "lamps": lamps}


MATS = {"paint": dict(metallic=0.18, roughness=0.28, reflectance=0.6),
        "glass": dict(metallic=0.55, roughness=0.08, reflectance=0.85),
        "rubber": dict(metallic=0.0, roughness=0.85, reflectance=0.3),
        "metal": dict(metallic=0.8, roughness=0.28, reflectance=0.5),
        "lamps": None}


def fleet(cars: list[Car], lift: float = 1.0, ghost: str | None = None, opacity: float = 1.0) -> m.Group:
    """All the cars as one MeshMobject per material. `ghost` draws them as pale unlit shapes of one
    colour (a car that is only remembered)."""
    out = {k: ([], [], []) for k in MATS}
    off = {k: 0 for k in MATS}
    for car in cars:
        cy, sy, cp, sp = np.cos(car.yaw), np.sin(car.yaw), np.cos(car.pitch), np.sin(car.pitch)
        R = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]])
        T = np.array([car.x, car.y, car.z])
        for mat, parts in model(car.kind).items():
            for (V, F), col in parts:
                if ghost:
                    c = G.rgb(ghost) * (0.6 if mat in ("glass", "rubber") else 1.0)
                elif col is None:
                    c = np.clip(G.rgb(car.color or "#E9E4D8") * lift, 0, 1)
                elif col == "tail":
                    c = G.rgb("#FF2A1F" if car.brake else LAMP_OFF)
                else:
                    c = G.rgb(col)
                Vs, Fs, Cs = out[mat]
                Vs.append(V * car.length * np.array([1.0, car.girth, car.girth]) @ R.T + T)
                Fs.append(F + off[mat])
                Cs.append(np.tile(np.r_[c, opacity], (len(V), 1)))
                off[mat] += len(V)
    group = m.Group()
    for mat, (Vs, Fs, Cs) in out.items():
        if not Vs:
            continue
        mob = m.MeshMobject(np.concatenate(Vs), np.concatenate(Fs), vertex_colors=np.concatenate(Cs))
        if MATS[mat] and not ghost:
            mob.set_material(m.Material(**MATS[mat]))
        group.add(mob)
    return group
