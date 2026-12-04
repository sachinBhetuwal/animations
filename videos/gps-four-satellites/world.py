"""One world model for the whole video (boards, look-dev, scenes, checks).

Units: 1 scene unit = 1000 km. Earth centre at the origin, true radius; satellites at the true
GPS orbit radius (26,560 km). Every sphere, circle and point drawn is computed here, so the
geometry on screen is the real geometry (satellites themselves are drawn at icon size).

Clock error: the receiver clock is off by BIAS_US microseconds, so every measured range
("pseudorange") is C_KM_PER_US * BIAS_US too long: all spheres swell by the same amount.
"""

from __future__ import annotations

import numpy as np

R = 6.371                 # Earth radius (1000 km)
A = 26.5597               # GPS orbit radius (1000 km), IS-GPS-200 nominal semi-major axis
C_KM_PER_US = 0.2998      # km of light travel per microsecond
BIAS_US = 10.0            # the phone's clock error used on screen (microseconds)
BIAS = C_KM_PER_US * BIAS_US / 1000.0   # in scene units (1000 km): ~3 km

# where "you" are: latitude / longitude on the textured globe (degrees). Western Europe at dusk.
USER_LATLON = (41.0, -3.0)
# the Sun's direction in the world (unit vector); the user sits just inside the evening terminator
SUN_DIR = None  # set below from the user position


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def latlon_to_xyz(lat, lon, r=R):
    la, lo = np.radians(lat), np.radians(lon)
    return r * np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


# The scene frame puts YOU at the top of the globe: user = (0, 0, R), east = +x, north = +y,
# up = +z, so a camera with gamma 0 keeps "up" up. Q maps geographic ECEF -> scene frame; the
# textured Earth mesh is rotated by Q (textures and the night mask are baked in ECEF).
_geo_user = latlon_to_xyz(*USER_LATLON)
_geo_up = unit(_geo_user)
_geo_east = unit(np.cross([0, 0, 1.0], _geo_up))
_geo_north = np.cross(_geo_up, _geo_east)
Q = np.stack([_geo_east, _geo_north, _geo_up])   # rows: scene axes in ECEF

USER = np.array([0.0, 0.0, R])
EAST, NORTH, UP = np.eye(3)

# Sun: 8 degrees below the user's western horizon (evening), a bit to the north-west
SUN_DIR = unit(np.cos(np.radians(-8)) * unit(-EAST * 0.9 + NORTH * 0.25) + np.sin(np.radians(-8)) * UP)
SUN_DIR_GEO = Q.T @ SUN_DIR


def sat_at(el_deg, az_deg):
    """A satellite on the GPS sphere seen from USER at elevation/azimuth (azimuth from north, east = 90)."""
    el, az = np.radians(el_deg), np.radians(az_deg)
    d = np.cos(el) * (np.sin(az) * EAST + np.cos(az) * NORTH) + np.sin(el) * UP
    b = 2 * USER @ d
    s = (-b + np.sqrt(b * b - 4 * (USER @ USER - A * A))) / 2
    return USER + s * d


# four satellites (elevation, azimuth): S1 high, S2 / S3 spread, S4 (the clock fixer) rises last
# chosen by search: S1-S3 fit one side-on frame (camera from the west, sunward), the far point is
# well out in space (~11,000 km up), and with a 10 us clock error the false fix (~10 km off) and
# S4's miss (~8 km) are the same order, so the gap reads at the same zoom as the false fix
SAT_SKY = [(70, 323), (37, 267), (53, 29), (35, 103)]
SATS = np.array([sat_at(*p) for p in SAT_SKY])
RANGES = np.linalg.norm(SATS - USER, axis=1)      # true distances (1000 km)


def pseudoranges(bias=BIAS):
    return RANGES + bias


def two_spheres_circle(P0, r0, P1, r1):
    """Circle where two spheres meet: centre, unit normal, radius."""
    d = np.linalg.norm(P1 - P0)
    n = (P1 - P0) / d
    x = (r0**2 - r1**2 + d**2) / (2 * d)
    return P0 + x * n, n, np.sqrt(max(r0**2 - x**2, 0.0))


def three_spheres(P, r):
    """Both points where three spheres meet (the one nearer the user first)."""
    ex = unit(P[1] - P[0])
    i = ex @ (P[2] - P[0])
    ey = unit(P[2] - P[0] - i * ex)
    ez = np.cross(ex, ey)
    d = np.linalg.norm(P[1] - P[0])
    j = ey @ (P[2] - P[0])
    x = (r[0] ** 2 - r[1] ** 2 + d**2) / (2 * d)
    y = (r[0] ** 2 - r[2] ** 2 + i**2 + j**2) / (2 * j) - i / j * x
    z = np.sqrt(max(r[0] ** 2 - x**2 - y**2, 0.0))
    base = P[0] + x * ex + y * ey
    a, b = base + z * ez, base - z * ez
    return (a, b) if np.linalg.norm(a - USER) < np.linalg.norm(b - USER) else (b, a)


def circle_points(centre, normal, radius, n=256):
    u = unit(np.cross(normal, [0.3, 0.2, 1.0]))
    v = np.cross(normal, u)
    t = np.linspace(0, 2 * np.pi, n)
    return centre + radius * (np.outer(np.cos(t), u) + np.outer(np.sin(t), v))


def false_fix(bias=BIAS):
    """Where three biased spheres (S1-S3) meet near the user, and how far S4's biased sphere misses it."""
    near, _ = three_spheres(SATS[:3], pseudoranges(bias)[:3])
    miss = np.linalg.norm(SATS[3] - near) - pseudoranges(bias)[3]
    return near, miss


def to_local(p):
    """World point -> local frame at the user (east, north, up) in km."""
    d = (np.asarray(p, float) - USER) * 1000.0
    return np.array([d @ EAST, d @ NORTH, d @ UP])


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("user", USER, "sun", SUN_DIR, "sun elev at user (deg)", np.degrees(np.arcsin(SUN_DIR @ UP)))
    for k, (s, r) in enumerate(zip(SATS, RANGES)):
        print(f"S{k + 1} {s}  |s|={np.linalg.norm(s):.3f}  range {r * 1000:,.0f} km  light time {r / 299.792 * 1000:.1f} ms")
    near, far = three_spheres(SATS[:3], RANGES[:3])
    print("3 true spheres: near", to_local(near), "km;  far point |p| =", np.linalg.norm(far) * 1000, "km")
    q, miss = false_fix()
    print(f"bias {BIAS_US} us = {BIAS * 1000:.2f} km: false fix at {to_local(q)} km (local ENU), S4 misses by {miss * 1000:.3f} km")
