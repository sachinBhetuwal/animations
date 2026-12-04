"""The approved look (2026-11-30, board/toy/motion.py): world.py's stadium bowl open to a braess
sky, mown grass, asphalt, a low warm sun that stays behind the lens, white sedans, LED signs."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np

import world as W  # puts braess-paradox on the path
import horizon as H
import shapes as G
import signs as SG
import stage as bstage
import town

R, HALF = W.R, 0.7
CAR_DRAW = 1.05  # drawn length; the sim's geometry keeps world.CAR_L
WHITE, YOU = "#F6F3EA", "#2D62E8"
BRAKE = "#FF4A47"
EXPOSURE = 0.9


def keep_shapes(scene, budget=1 << 40, every=45):
    """ManimGX 0.1.1: a forced eviction while the film sends the held frame can drop shapes the next
    frame needs ("unknown shape"). Evict only what has gone unshown, never everything at once."""
    from manimgx.rendering import feed

    # no all-at-once eviction; stale shapes go often instead, which also holds memory under the cap
    # the highway (S07) is the other way round: it runs the GPU out unless a budget also applies
    feed.BUDGET, feed.SWEEP, feed.KEEP = budget, every, every
    feeder = scene.film.feeder
    sweep = feeder.sweep
    feeder.sweep = lambda pinned=(), *, pressed=False: sweep(pinned, pressed=False)


def look_camera(cam):
    cam.tone_mapping = "agx"
    cam.background_color = H.TOP
    cam.exposure = EXPOSURE
    cam.bloom, cam.ambient_occlusion = 0.05, 0.6


def _dir(az, horizontal, z):
    a = np.radians(az)
    return np.array([horizontal * np.cos(a), horizontal * np.sin(a), z])


def lights(scene, view_az):
    """Adds sun, fill and sky light; `view_az()` (degrees) is where the camera looks, and the sun
    is turned to stay behind it. Returns the mobjects (to remove them again)."""
    env = bstage.env_hdr(W.BUILD / "env_braess.hdr")
    amb = m.EnvironmentLight(env, intensity=0.34)
    az = view_az()
    sun = m.SunLight(_dir(az + 187, 6.9, 5.5), color="#FFC878", intensity=3.2, shadows=True)
    fill = m.SunLight(_dir(az + 40, 6.8, 2.5), color="#9FC0FF", intensity=0.6, shadows=False)
    sun.add_updater(lambda s: s.move_to(_dir(view_az() + 187, 6.9, 5.5)))
    fill.add_updater(lambda s: s.move_to(_dir(view_az() + 40, 6.8, 2.5)))
    scene.add(amb, sun, fill)
    return [amb, sun, fill]


@lru_cache(maxsize=None)
def ground():
    """Mown grass inside the ring, a clay warning track to the wall, meadow outside."""
    n, E = 4096, 44.0
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xs / n * 2 - 1) * E, (1 - ys / n * 2) * E
    r = np.hypot(x, y)
    broad, mid, fine = G.fbm(n, n, 300, 1, 4), G.fbm(n, n, 60, 3, 3), G.noise(n, n, 3, 2)
    a, b = G.rgb("#4E7A2E").astype(np.float32), G.rgb("#7DA63F").astype(np.float32)
    grass = a + (b - a) * np.clip((broad * 0.75 + mid * 0.25 - 0.3) * 2.1, 0, 1)[..., None]
    stripe = 0.5 + 0.5 * np.sign(np.sin((x * 0.8 + y * 0.6) * 2 * np.pi / 2.2))
    grass *= (0.92 + 0.14 * stripe)[..., None]
    clay = G.rgb("#C08A55") * (0.88 + 0.2 * mid + 0.08 * (fine - 0.5))[..., None]
    col = np.where(((r > 14.6) & (r < 17.5))[..., None], clay, grass) * (0.95 + 0.1 * fine)[..., None]
    q = G.quad_parts([(-E, E, -0.01), (E, E, -0.01), (E, -E, -0.01), (-E, -E, -0.01)])
    return G.textured(*q, G.rgba8(col), roughness=0.95, reflectance=0.2)


@lru_cache(maxsize=None)
def road_arc(a0, a1):
    """The asphalt lane and its kerbs between two ring angles."""
    n = max(3, int(np.ceil((a1 - a0) / (2 * np.pi) * 960)))
    V, F = W.annulus(R - HALF, R + HALF, a0, a1, 0.012, n)
    v = np.linspace(0, 1, n)
    U = np.r_[np.c_[np.zeros(n), v], np.c_[np.ones(n), v]]
    kerbs = [W.annulus(R - HALF - 0.17, R - HALF, a0, a1, 0.006, n), W.annulus(R + HALF, R + HALF + 0.17, a0, a1, 0.006, n)]
    return m.Group(G.solid(kerbs, "#CFC3A4", roughness=0.95),
                   G.textured(V, F, U, town.asphalt("plain"), roughness=0.9, reflectance=0.25))


SECTORS = 40


@lru_cache(maxsize=None)
def road():
    return m.Group(*[road_arc(2 * np.pi * k / SECTORS, 2 * np.pi * (k + 1) / SECTORS) for k in range(SECTORS)])


def road_upto(a_from, frac):
    """The lane laid from ring angle `a_from` counter-clockwise over `frac` of the ring."""
    if frac <= 0:
        return []
    if frac >= 1:
        return [road()]
    step = 2 * np.pi / SECTORS
    n = int(2 * np.pi * frac / step)
    out = [road_arc(a_from + step * k, a_from + step * (k + 1)) for k in range(n)]
    rest = 2 * np.pi * frac - n * step
    if rest > 1e-3:
        out.append(road_arc(a_from + step * n, a_from + step * n + rest))
    return out


@lru_cache(maxsize=None)
def sky(radius=60.0, centre_az=-62.0):
    """braess horizon.sky all round, its clouds faded out towards the top edge so it meets the
    camera's background blue without a line. No lid: a mesh overhead would shade the sun."""
    nu, nv = 360, 240
    az = np.radians(np.linspace(centre_az - 180, centre_az + 180, nu))
    z = np.linspace(-3, 34, nv) * 1.0
    A, Z = np.meshgrid(az, z, indexing="ij")
    P = np.stack([radius * np.cos(A), radius * np.sin(A), Z], -1)
    el = np.degrees(np.arctan2(Z, 60.0))  # the same bands whatever the radius
    top = np.degrees(np.arctan2(34.0, 60.0))
    stops = [(-9, H.HORIZON), (0.4, H.HORIZON), (5, G.mix(H.HORIZON, H.MID, 0.65)), (12, H.MID), (top - 1, H.TOP),
             (90, H.TOP)]
    col = np.stack([np.interp(el, [s[0] for s in stops], [G.rgb(s[1])[c] for s in stops]) for c in range(3)], -1)
    n1 = G.fbm(nv, nu, 15, 7, 5).T
    n2 = G.fbm(nv, nu, 5, 16, 4).T
    k = np.clip((n1 * 0.74 + n2 * 0.26 - 0.52) * 3.6, 0, 1) * np.clip((el - 2.0) / 3.5, 0, 1)
    k = k * np.clip((top - 2.0 - el) / 9.0, 0, 1)
    col = col * (1 - k[..., None]) + G.rgb("#FFF6EA") * k[..., None]
    a = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    return m.MeshMobject(P.reshape(-1, 3), F,
                         vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(nu * nv)])


def strip(a0, a1, opacity=0.72, color=BRAKE):
    """The flat red band on the lane between two ring angles."""
    lo, hi = min(a0, a1), max(a0, a1)
    n = max(6, int((hi - lo) * R / 0.12))
    return G.solid([W.annulus(R - HALF + 0.05, R + HALF - 0.05, lo, hi, 0.016, n)], color, lit=False,
                   opacity=float(opacity))


def _face(text):
    """'CARS 30  ·  RUN 2' -> CARS / 30 / RUN 2 on a dot board."""
    parts = [p.strip() for p in text.split("·")]
    head, num = parts[0].split(" ", 1)
    lines = [(head, SG.AMBER, 1), (num, SG.AMBER, 2)]
    for p in parts[1:]:
        lines += [(w, SG.AMBER, 1) for w in (p.split() if len(p) > 7 else [p])]
    return W.led_face(lines)


# the board beside GATE 3 faces the hook's first camera; the infield board faces south
HOOK_EYE = np.array([-12.2, 0.0, 3.0])


def gate_sign_faces(camera):
    """False once the camera is behind the gate board (its back would read as a dark slab)."""
    th = camera.theta_tracker.get_value()
    p = W.gate_spot(-1.5, 3.5)
    d = HOOK_EYE - p
    return float(d[0] * np.cos(th) + d[1] * np.sin(th)) > 0.0


@lru_cache(maxsize=96)
def gate_sign(text):
    p = W.gate_spot(-1.5, 3.5)
    to_cam = HOOK_EYE - p
    yaw = float(np.arctan2(to_cam[1], to_cam[0])) + np.pi / 2
    face = _face(text)
    width = min(2.5, 2.9 * face.shape[1] / face.shape[0])  # a taller face stays the same height
    return SG.board((p[0], p[1], 2.5), width, face, phi=82, posts=2, ground=0.0, yaw=yaw)


@lru_cache(maxsize=96)
def field_sign(text):
    face = _face(text)
    width = min(4.4, 5.0 * face.shape[1] / face.shape[0])
    return SG.board((0.0, 4.5, 3.0), width, face, phi=80, posts=2, ground=0.0)
