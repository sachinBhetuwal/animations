"""Shared world for every GPS scene: one persistent, tracker-driven 3D world.

Everything that changes is a ValueTracker in `scene.T` (camera, every object's visibility, the
receiver clock bias, wavefront radii...). Geometry is rebuilt from trackers by cheap holders, so:
- a scene's end state is just the tracker values (saved -> next scene starts identical: seams exact);
- boards/animatic stills are the same code with trackers set (no separate board drawings);
- every animation is a tween of trackers (Lerp), cued on words (beat(..., at=[(word, anim)])).

Camera = trackers ex,ey,ez (eye direction from the target), tx,ty,tz (target), lz (log zoom),
fd (focal distance), sx,sy (screen point the target is pinned to). Views are named in VIEWS.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import manimgx as m
import numpy as np
from manimgx import AnimationGroup, Succession, Wait

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import scenery as S  # noqa: E402
import world as W  # noqa: E402
from kit import captions, layout  # noqa: E402
from look import LOOK  # noqa: E402

X = LOOK.extra
SATC = [LOOK.q("s1"), LOOK.q("s2"), LOOK.q("s3"), LOOK.q("s4")]
GOLD, BLUE, RED, CREAM = LOOK.q("time"), LOOK.q("you"), LOOK.q("error"), LOOK.highlight
FONT = LOOK.font
DEG = m.DEGREES
STAGE_BOX = ((-3.6, 3.0), (-1.6, 6.2))
TOPY = layout.TOP.center[1]
DIAL_Y = layout.STAGE.units[3] - 0.62  # just under TOP


# ── camera views ────────────────────────────────────────────────────────────────────────────
def fit(points, eye_dir, box=STAGE_BOX, margin=0.92):
    """Near-orthographic framing: dict(target, zoom, screen) so `points` fill `box` (screen units)
    seen from eye_dir. Never rescales geometry: only the camera."""
    d = W.unit(eye_dir)
    th = np.arctan2(d[1], d[0])
    ph = np.arccos(np.clip(d[2], -1, 1))
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(ph) * np.cos(th), -np.cos(ph) * np.sin(th), np.sin(ph)])
    P = np.asarray(points, float)
    sx, sy = P @ right, P @ up
    (bx0, bx1), (by0, by1) = box
    zoom = margin * min((bx1 - bx0) / max(np.ptp(sx), 1e-6), (by1 - by0) / max(np.ptp(sy), 1e-6))
    cx, cy = (sx.max() + sx.min()) / 2, (sy.max() + sy.min()) / 2
    target = cx * right + cy * up + (P.mean(0) @ d) * d
    return dict(eye=d, target=target, zoom=zoom, screen=((bx0 + bx1) / 2, (by0 + by1) / 2))


def view(eye, target, zoom, fd, screen=(-0.45, -0.4)):
    return dict(eye=W.unit(eye), target=np.asarray(target, float), zoom=float(zoom), fd=float(fd),
                screen=tuple(screen))


HOOK = ([0.85, -0.35, 0.40], 9.5, 0.42, 160, 1.0)  # eye dir, target height over you, zoom, fd, screen y


def _views():
    P, R = W.SATS, W.RANGES
    near, far = W.three_spheres(P[:3], R[:3])
    c12, n12, _ = W.two_spheres_circle(P[0], R[0], P[1], R[1])
    q, _ = W.false_fix()
    V = {}
    # S01 hook: night side, city lights, satellites above the limb
    # over the night side (east), looking down-west: evening Europe at the bottom, satellites above
    V["hook"] = view(HOOK[0], W.USER + W.UP * HOOK[1], HOOK[2], HOOK[3], (-0.45, HOOK[4]))
    # S02 constellation: pull far back, day side
    e_con = W.unit([-0.35, -1.0, 0.5])
    f = fit([[-31, 0, 0], [31, 0, 0], [0, 0, 31], [0, 0, -31]], e_con, box=((-3.7, 3.1), (-4.2, 6.2)))
    V["constellation"] = view(e_con, [0, 0, 0], f["zoom"], 220, (f["screen"][0], 0.2))
    # S02 satellite close-up
    e_s1 = W.unit(W.SATS[0] - W.USER + np.array([-6, -9, 0.0]))
    V["sat1"] = view(e_s1, W.SATS[0] + np.array([0, 0, -0.2]), 0.85, 30, (-0.45, 0.4))
    # S02/S03 S1 + you
    e_r1 = W.unit([-1.0, -0.25, 0.1])
    f = fit([P[0], W.USER, W.USER - W.UP * 1.0], e_r1, box=((-3.6, 3.0), (-2.2, 3.2)))
    V["range1"] = view(e_r1, f["target"], f["zoom"] * 0.8, 200, f["screen"])
    f = fit([P[0] + np.array([0, R[0], 0]), P[0] - np.array([0, R[0], 0]), P[0] + np.array([0, 0, R[0]]),
             P[0] - np.array([0, 0, R[0]])], e_r1, box=((-3.8, 3.2), (-3.4, 6.4)))
    V["sphere1"] = view(e_r1, f["target"], f["zoom"], 200, f["screen"])
    # S04 meet: eye near the circle-1-2 normal, tilted
    e_m = W.unit(n12 + np.array([0.0, 0.0, 0.35]) - 0.6 * W.unit(np.cross(n12, [0, 0, 1.0])))
    if e_m[0] > 0:  # keep the sunlit side
        e_m = W.unit([-abs(e_m[0]), e_m[1], e_m[2]])
    f = fit([*P[:3], far, W.USER, W.USER - W.UP * W.R], e_m, box=((-3.6, 3.0), (-3.0, 6.2)))
    V["meet"] = view(e_m, f["target"], f["zoom"], 200, f["screen"])
    # local map table: dusk horizon at the top, the dot/false fix in STAGE_CORE
    e_g = W.unit([0.25, -1.0, 0.42])
    V["ground"] = view(e_g, W.USER, 300.0, 0.2, (-0.45, -0.6))
    V["gap"] = view(e_g, W.USER + (q - W.USER) * 0.5, 330.0, 0.2, (-0.45, -0.3))
    V["approach"] = view(W.unit(e_g + np.array([0, 0, 0.8])), W.USER, 3.5, 12.0, (-0.45, -0.6))  # dive waypoint
    V["fix"] = view(e_g, W.USER, 420.0, 0.2, (-0.45, -0.4))
    V["micro"] = view(e_g, W.USER, 3000.0, 0.02, (-0.45, -0.4))  # 300 m bracket
    # bonus: back up over the night side
    V["bonus"] = view(W.unit([0.6, 0.55, 0.6]), W.USER + W.UP * 1.2, 0.95, 40, (-0.45, -0.6))
    # relativity: S1 large, Earth's limb below (a gentle three-quarter view from below the orbit)
    e_rel = W.unit(W.unit(W.SATS[0]) * 0.35 + np.array([-0.55, -0.85, -0.15]))
    V["relativity"] = view(W.unit(e_s1 + np.array([0.3, 0.2, -0.15])), W.SATS[0] + np.array([0, 0, -0.4]), 0.7, 30, (-0.45, 1.2))
    return V


VIEWS = _views()


# ── trackers ────────────────────────────────────────────────────────────────────────────────
DEFAULTS = dict(
    ex=0.0, ey=0.0, ez=1.0, tx=0.0, ty=0.0, tz=W.R, lz=0.0, fd=60.0, sx=-0.45, sy=-0.4,
    earth_lights=1.0, local=0.0, others=0.0, rings=0.0, you=1.0, you_ghost=0.0,
    bias=0.0, ring12=0.0, pts=0.0, far=0.0, fix=0.0, gap=0.0, check=0.0, qmark=0.0,
    altbar=0.0, line1=0.0, axes=0.0, threads=0.0, drift=0.0, orbit=0.0,
    clock_atomic=0.0, clock_phone=0.0, phone_lock=0.0, phone_hand=0.0, wobble=1.0,
)
for k in range(1, 5):
    DEFAULTS.update({f"sat{k}": 0.0, f"wf{k}": 0.0, f"wfa{k}": 0.0, f"sph{k}": 0.0, f"tr{k}": 0.0,
                     f"dim{k}": 1.0})


DEFAULTS.update(arc1=0.0, bracket=0.0, flare=0.0)
CAM_INTERNAL = ("phi", "theta", "zoom", "focal_distance")


def make_trackers(scene, state: dict | None = None):
    T = {}
    for k, v in DEFAULTS.items():
        T[k] = m.ValueTracker(float((state or {}).get(k, v)))
    for k, v in (state or {}).items():  # overlay trackers saved by the previous scene (top_*, ...)
        if k not in T and k not in CAM_INTERNAL and isinstance(v, (int, float)):
            T[k] = m.ValueTracker(float(v))
    scene.T = T
    scene.add(*T.values())
    return T


def tracker_state(scene) -> dict:
    return {k: float(t.get_value()) for k, t in scene.T.items()}


def view_values(name_or_view) -> dict:
    v = VIEWS[name_or_view] if isinstance(name_or_view, str) else name_or_view
    e, t = v["eye"], v["target"]
    return dict(ex=e[0], ey=e[1], ez=e[2], tx=t[0], ty=t[1], tz=t[2], lz=np.log(v["zoom"]), fd=v["fd"],
                sx=v["screen"][0], sy=v["screen"][1])


# ── camera from trackers ────────────────────────────────────────────────────────────────────
def camera_rig(scene):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["exposure"]
    cam.bloom = X["bloom"]
    cam.ambient_occlusion = X["ssao"]
    T = scene.T

    def follow(frame):
        e = W.unit([T["ex"].get_value(), T["ey"].get_value(), T["ez"].get_value()])
        drift = T["drift"].get_value()
        if drift:
            a = drift * scene.time * DEG
            c, s = np.cos(a), np.sin(a)
            e = np.array([c * e[0] - s * e[1], s * e[0] + c * e[1], e[2]])
        phi, theta = float(np.arccos(np.clip(e[2], -1, 1))), float(np.arctan2(e[1], e[0]))
        z = float(np.exp(T["lz"].get_value()))
        cam.phi_tracker.set_value(phi)
        cam.theta_tracker.set_value(theta)
        cam.zoom_tracker.set_value(z)
        cam.focal_distance_tracker.set_value(T["fd"].get_value())
        right = np.array([-np.sin(theta), np.cos(theta), 0.0])
        up = np.array([-np.cos(phi) * np.cos(theta), -np.cos(phi) * np.sin(theta), np.sin(phi)])
        tgt = np.array([T["tx"].get_value(), T["ty"].get_value(), T["tz"].get_value()])
        frame.move_to(tgt - (T["sx"].get_value() * right + T["sy"].get_value() * up) / z)

    follow(cam.frame)
    cam.frame.add_updater(follow)
    scene.add(cam.frame)
    scene.add(m.EnvironmentLight(intensity=X["env"]),
              m.SunLight(10 * W.SUN_DIR, color=X["sun_color"], intensity=X["sun_i"]))


def eye_pos(scene):
    return S.camera_position(scene)


# ── tweens ──────────────────────────────────────────────────────────────────────────────────
class Lerp(m.UpdateFromAlphaFunc):
    """Move trackers to targets; start values captured when the animation's window opens."""

    def __init__(self, pairs, stagger: float = 0.0, **kw):
        self.pairs = [(t, float(v)) for t, v in pairs]
        self.stagger = stagger
        self.starts = None
        super().__init__(m.Mobject(), lambda mob, a: None, **kw)

    def begin(self) -> None:
        self.starts = [t.get_value() for t, _ in self.pairs]
        super().begin()

    def interpolate_mobject(self, alpha: float) -> None:
        if self.starts is None:
            self.starts = [t.get_value() for t, _ in self.pairs]
        n = len(self.pairs)
        st = self.stagger if n > 1 else 0.0
        for i, ((t, v), s) in enumerate(zip(self.pairs, self.starts)):
            local = np.clip((alpha - i * st) / max(1 - (n - 1) * st, 1e-6), 0, 1) if st else alpha
            a = self.rate_func(float(local))
            t.set_value(s + a * (v - s))


def to(scene, run_time=1.0, rate_func=m.smooth, stagger=0.0, **values):
    return Lerp([(scene.T[k], v) for k, v in values.items()], stagger=stagger, run_time=run_time,
                rate_func=rate_func)


class CamMove(m.UpdateFromAlphaFunc):
    """Camera to a view: eye slerp, target lerp, log-zoom lerp, fd lerp in log space."""

    def __init__(self, scene, v, run_time=1.5, rate_func=m.smooth, **over):
        self.scene_ = scene
        self.goal = {**view_values(v), **over}
        self.starts = None
        super().__init__(m.Mobject(), lambda mob, a: None, run_time=run_time, rate_func=rate_func)

    def begin(self):
        self.starts = {k: self.scene_.T[k].get_value() for k in self.goal}
        super().begin()

    def interpolate_mobject(self, alpha):
        if self.starts is None:
            self.begin()
        a = self.rate_func(float(alpha))
        T, s, g = self.scene_.T, self.starts, self.goal
        e0 = W.unit([s["ex"], s["ey"], s["ez"]])
        e1 = W.unit([g["ex"], g["ey"], g["ez"]])
        om = np.arccos(np.clip(e0 @ e1, -1, 1))
        e = e0 if om < 1e-6 else (np.sin((1 - a) * om) * e0 + np.sin(a * om) * e1) / np.sin(om)
        for k, val in zip(("ex", "ey", "ez"), e):
            T[k].set_value(float(val))
        for k in ("tx", "ty", "tz", "lz", "sx", "sy"):
            T[k].set_value(s[k] + a * (g[k] - s[k]))
        T["fd"].set_value(float(np.exp(np.log(s["fd"]) + a * (np.log(g["fd"]) - np.log(s["fd"])))))


def set_view(scene, v):
    for k, val in view_values(v).items():
        scene.T[k].set_value(float(val))


# ── holders: geometry rebuilt from trackers ─────────────────────────────────────────────────
def holder(scene, build, key, pinned=False):
    g = m.Group()
    state = {"k": ("never",)}

    def upd(h):
        k = key()
        if k == state["k"]:
            return
        state["k"] = k
        h.remove(*h.submobjects)
        new = build()
        if new is not None:
            if pinned:
                scene.camera.add_fixed_in_frame_mobjects(new)
            h.add(new)

    upd(g)
    g.add_updater(upd)
    if pinned:
        scene.camera.add_fixed_in_frame_mobjects(g)
    scene.add(g)
    return g


def q(v, step=0.02):
    return round(float(v) / step)


def v_(scene, k):
    return float(scene.T[k].get_value())


# ── the world ───────────────────────────────────────────────────────────────────────────────
def unlit(mob):
    mob.set_shade_in_3d(False) if hasattr(mob, "set_shade_in_3d") else None
    return mob


def dot(center, r, color, opacity=1.0):
    d = m.Sphere(center=np.asarray(center, float), radius=r, resolution=(20, 10))
    d.set_fill(color, opacity=opacity).set_stroke(width=0)
    return unlit(d)


def _constellation():
    """27 other satellites on 6 planes (55 deg), small markers; S1-S4 are separate."""
    pts = []
    for p in range(6):
        raan = np.radians(60 * p + 12)
        inc = np.radians(55)
        for k in range(5 if p < 3 else 4):
            u = np.radians(360 / (5 if p < 3 else 4) * k + 23 * p)
            x = np.array([np.cos(u), np.sin(u) * np.cos(inc), np.sin(u) * np.sin(inc)])
            rot = np.array([[np.cos(raan), -np.sin(raan), 0], [np.sin(raan), np.cos(raan), 0], [0, 0, 1]])
            pts.append(W.A * (rot @ x))
    return np.array(pts[:27])


OTHERS = _constellation()


def _ring_pts(p):
    raan, inc = np.radians(60 * p + 12), np.radians(55)
    t = np.linspace(0, 2 * np.pi, 200)
    x = np.c_[np.cos(t), np.sin(t) * np.cos(inc), np.sin(t) * np.sin(inc)]
    rot = np.array([[np.cos(raan), -np.sin(raan), 0], [np.sin(raan), np.cos(raan), 0], [0, 0, 1]])
    return W.A * x @ rot.T


class World:
    """Builds every object once and wires it to the trackers."""

    def __init__(self, scene, state: dict | None = None):
        self.s = scene
        T = make_trackers(scene, state)
        camera_rig(scene)
        scene.add(S.stars())
        earth = S.earth(day_gain=X["day_gain"])
        self.earth_day, self.earth_lights = earth.submobjects[0], earth.submobjects[1]
        scene.add(self.earth_day, S.atmosphere())
        holder(scene, self._lights, lambda: q(v_(scene, "earth_lights"), 0.05))
        # local map table (dives)
        self.local_parts = None
        holder(scene, self._local, lambda: q(v_(scene, "local"), 0.05))
        # constellation + rings
        holder(scene, self._others, lambda: (q(v_(scene, "others"), 0.05), q(v_(scene, "orbit"), 0.01)))
        holder(scene, self._rings, lambda: q(v_(scene, "rings"), 0.05))
        # satellites S1..S4
        self.models = [S.satellite(W.SATS[k], scale=1.1) for k in range(4)]
        for k in range(4):
            holder(scene, lambda k=k: self._sat(k), lambda k=k: (q(v_(scene, f"sat{k + 1}"), 0.04),
                                                                 q(v_(scene, f"dim{k + 1}"), 0.05)))
        # spheres: wavefronts (growing) + frozen range spheres, each with a live rim
        holder(scene, self._spheres, lambda: (scene.time, tuple(q(v_(scene, f"{n}{k}"), 0.002) for k in range(1, 5)
                                                              for n in ("wf", "wfa", "sph", "dim")),
                                              q(v_(scene, "bias"), 0.01)))
        holder(scene, self._ring12, lambda: (q(v_(scene, "ring12"), 0.01), q(v_(scene, "pts"), 0.05),
                                             q(v_(scene, "far"), 0.05)))
        holder(scene, self._traces, lambda: (q(v_(scene, "bias"), 0.002), tuple(q(v_(scene, f"tr{k}"), 0.05)
                                                                              for k in range(1, 5)),
                                             q(v_(scene, "gap"), 0.02), q(v_(scene, "fix"), 0.05)))
        holder(scene, self._you, lambda: (q(v_(scene, "you"), 0.05), q(v_(scene, "you_ghost"), 0.05),
                                          q(v_(scene, "local"), 0.1), round(scene.time * 4)))
        holder(scene, self._altbar, lambda: q(v_(scene, "altbar"), 0.01))
        holder(scene, self._line1, lambda: q(v_(scene, "line1"), 0.01))
        holder(scene, self._axes, lambda: q(v_(scene, "axes"), 0.02))
        holder(scene, self._threads, lambda: q(v_(scene, "threads"), 0.02))
        holder(scene, self._arc1, lambda: q(v_(scene, "arc1"), 0.01))
        holder(scene, self._bracket, lambda: q(v_(scene, "bracket"), 0.02))
        holder(scene, self._flare, lambda: q(v_(scene, "flare"), 0.02))

    def _arc1(self):
        a = v_(self.s, "arc1")
        if a < 0.01:
            return None
        s1 = W.SATS[0]
        u = W.unit(s1)
        # orbit plane through S1 with 55 deg inclination: normal n, n.u = 0, n_z = cos 55
        cz = np.cos(np.radians(55))
        h = W.unit(np.cross([0, 0, 1.0], u))
        k = np.cross(u, h)
        # n = cos(t) h + sin(t) k with n_z = cz
        t = np.arcsin(np.clip(cz / max(abs(k[2]), 1e-6), -1, 1)) * np.sign(k[2])
        n = W.unit(np.cos(t) * h + np.sin(t) * k)
        v = np.cross(n, u)
        ang = np.linspace(-np.pi * 0.35 * a, np.pi * 0.35 * a, 120)
        pts = W.A * (np.outer(np.cos(ang), u) + np.outer(np.sin(ang), v))
        return S.tube(pts, SATC[0], radius=0.05, opacity=0.8, taper=0.25)

    def _bracket(self):
        a = v_(self.s, "bracket")
        if a < 0.02:
            return None
        o = W.USER + W.UP * 4e-5 + W.NORTH * -0.00012
        L = 0.0003 * min(a, 1.0)
        tick = W.NORTH * 0.00006
        r = 0.000012
        return m.Group(S.tube([o, o + W.EAST * L], CREAM, radius=r),
                       S.tube([o - tick, o + tick], CREAM, radius=r),
                       S.tube([o + W.EAST * L - tick, o + W.EAST * L + tick], CREAM, radius=r))

    def _flare(self):
        a = v_(self.s, "flare")
        if a < 0.02:
            return None
        loc = v_(self.s, "local")
        r = 0.0016 * loc + 0.4 * (1 - loc)
        return m.Group(dot(W.USER, r * a, CREAM, 0.35 * (1 - a) + 0.1), dot(W.USER, r * 0.4, CREAM, 0.8 * a))

    # each builder returns a Mobject (or None)
    def _lights(self):
        a = v_(self.s, "earth_lights") * (1 - v_(self.s, "local"))
        if a < 0.02:
            return None
        self.earth_lights.set_fill(m.WHITE, opacity=a)
        return self.earth_lights

    def _local(self):
        a = v_(self.s, "local")
        if a < 0.02:
            return None
        if self.local_parts is None:
            self.local_parts = (S.dusk_sky(), S.ground_local(half_km=120, step_km=5), S.city_lights_local())
        g = m.Group(*self.local_parts)
        for mob in g.family_members_with_points() if hasattr(g, "family_members_with_points") else g.submobjects:
            try:
                mob.set_opacity(a)
            except Exception:
                pass
        return g

    def _others(self):
        a = v_(self.s, "others")
        if a < 0.02:
            return None
        ang = v_(self.s, "orbit")
        c, s = np.cos(ang), np.sin(ang)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        g = [dot(p @ R.T, 0.32, "#DCE6F5", 0.9 * a) for p in OTHERS]
        return m.Group(*g)

    def _rings(self):
        a = v_(self.s, "rings")
        if a < 0.02:
            return None
        return m.Group(*[S.tube(_ring_pts(p), "#8FA6C8", radius=0.05, opacity=0.35 * a, closed=True)
                         for p in range(6)])

    def _sat(self, k):
        a, d = v_(self.s, f"sat{k + 1}"), v_(self.s, f"dim{k + 1}")
        if a < 0.02:
            return None
        z = float(np.exp(v_(self.s, "lz")))
        bfade = float(np.clip((0.7 - z) / 0.4, 0, 1))  # halos only in wide shots
        g = m.Group()
        if bfade > 0.02:
            g.add(S.beacon(W.SATS[k], SATC[k], 1.8 * min(1.0, a * 1.3), 0.5 * a * d * bfade))
        if a > 0.5:
            g.add(self.models[k])
        return g

    def _spheres(self):
        sc = self.s
        cam = eye_pos(sc)
        bias_u = W.C_KM_PER_US * v_(sc, "bias") / 1000.0
        out = []
        for k in range(4):
            c = W.SATS[k]
            d = v_(sc, f"dim{k + 1}")
            # growing wavefront
            f, fa = v_(sc, f"wf{k + 1}"), v_(sc, f"wfa{k + 1}")
            if fa > 0.02 and f > 0.003:
                r = f * W.RANGES[k]
                out.append(S.shell(c, r, SATC[k], opacity=0.018 * fa * d, res=(64, 32)))
                ring = S.silhouette_ring(c, r, cam)
                if ring is not None:
                    out.append(S.tube(ring, SATC[k], radius=self._rim_w(c), opacity=0.95 * fa * d, closed=True))
            # frozen range sphere (pseudorange: true range + bias)
            a = v_(sc, f"sph{k + 1}")
            if a > 0.02:
                r = W.RANGES[k] + bias_u
                if v_(sc, "local") < 0.98:
                    out.append(S.shell(c, r, SATC[k], opacity=0.022 * a * d, res=(96, 48)))
                ring = S.silhouette_ring(c, r, cam)
                if ring is not None and v_(sc, "local") < 0.6:
                    out.append(S.tube(ring, SATC[k], radius=self._rim_w(c), opacity=0.9 * a * d, closed=True))
        return m.Group(*out) if out else None

    def _rim_w(self, c):
        # rim width ~ constant on screen: 0.11 u at the wide views' zoom 0.3
        z = float(np.exp(v_(self.s, "lz")))
        return float(np.clip(0.033 / z, 0.0003, 0.4))

    def _ring12(self):
        sc = self.s
        a, p, fa = v_(sc, "ring12"), v_(sc, "pts"), v_(sc, "far")
        out = []
        if a > 0.005:
            c, n, r = W.two_spheres_circle(W.SATS[0], W.RANGES[0], W.SATS[1], W.RANGES[1])
            pts = W.circle_points(c, n, r, 240)
            # start drawing at the user so the ring visibly passes through you
            i0 = int(np.argmin(np.linalg.norm(pts - W.USER, axis=1)))
            pts = np.roll(pts, -i0, axis=0)
            k = max(2, int(len(pts) * min(a, 1.0)))
            out.append(S.tube(pts[:k] if a < 1 else pts, CREAM, radius=self._rim_w(c) * 0.9,
                              closed=a >= 1, opacity=min(1.0, a * 3)))
        if p > 0.02:
            near, far = W.three_spheres(W.SATS[:3], W.RANGES[:3])
            out.append(dot(far, 0.32, CREAM, p * max(fa, 0.0)))
        return m.Group(*out) if out else None

    def _traces(self):
        sc = self.s
        rho = W.pseudoranges(W.C_KM_PER_US * v_(sc, "bias") / 1000.0)
        qf, _ = W.false_fix(W.C_KM_PER_US * max(v_(sc, "bias"), 1e-6) / 1000.0)
        out = []
        for k in range(4):
            a = v_(sc, f"tr{k + 1}")
            if a > 0.02:
                out.append(S.tube(S.ground_trace(W.SATS[k], rho[k], half_km=26, around=W.USER + (qf - W.USER) * 0.5),
                                  SATC[k], radius=0.00014, opacity=a, taper=0.3))
        g = v_(sc, "gap")
        if g > 0.01:
            tr = S.ground_trace(W.SATS[3], rho[3], half_km=26, around=qf, n=500)
            hit = tr[np.argmin(np.linalg.norm(tr - qf, axis=1))]
            end = qf + (hit - qf) * min(g, 1.0)
            out.append(S.tube([qf + W.UP * 3e-5, end + W.UP * 3e-5], RED, radius=0.00011))
        f = v_(sc, "fix")
        if f > 0.02:
            out.append(dot(qf + W.UP * 2e-5, 0.00045, CREAM, f))
        return m.Group(*out) if out else None

    def _you(self):
        sc = self.s
        a, gh, loc = v_(sc, "you"), v_(sc, "you_ghost"), v_(sc, "local")
        out = []
        r = 0.09 * (1 - loc) + 0.0004 * loc
        pulse = 1 + 0.15 * np.sin(sc.time * 2 * np.pi * 0.8)
        if a > 0.02:
            out.append(dot(W.USER + W.UP * r * 0.3, r * pulse, BLUE, a))
            out.append(dot(W.USER + W.UP * r * 0.3, r * 2.2 * pulse, BLUE, 0.18 * a))
        if gh > 0.02:
            t = np.linspace(0, 2 * np.pi, 64)
            ring = W.USER + W.UP * 3e-5 + r * 2.0 * np.c_[np.cos(t), np.sin(t), 0 * t]
            out.append(S.tube(ring, BLUE, radius=r * 0.18, opacity=gh, closed=True))
        return m.Group(*out) if out else None

    def _altbar(self):
        a = v_(self.s, "altbar")
        if a < 0.01:
            return None
        top = W.SATS[0] - W.unit(W.SATS[0]) * 0.8
        base = W.unit(W.SATS[0]) * W.R
        return S.tube([base, base + (top - base) * min(a, 1.0)], CREAM, radius=0.07, opacity=0.9)

    def _line1(self):
        a = v_(self.s, "line1")
        if a < 0.01:
            return None
        return S.tube([W.SATS[0], W.SATS[0] + (W.USER - W.SATS[0]) * min(a, 1.0)], SATC[0], radius=0.06)

    def _axes(self):
        a = v_(self.s, "axes")
        if a < 0.02:
            return None
        L = 0.004 * min(a, 1.0)
        o = W.USER + W.UP * 2e-5
        return m.Group(*[S.tube([o, o + d * L], CREAM, radius=0.00009) for d in (W.EAST, W.NORTH, W.UP)])

    def _threads(self):
        a = v_(self.s, "threads")
        if a < 0.02:
            return None
        rng = np.random.default_rng(8)
        out = []
        for k in range(7):
            lat, lon = rng.uniform(-6, 14), rng.uniform(-8, 22)
            p = W.Q @ W.latlon_to_xyz(W.USER_LATLON[0] + lat, W.USER_LATLON[1] + lon)
            s = W.SATS[k % 4]
            out.append(S.tube([p, p + (s - p) * min(a, 1.0) * 0.35], GOLD, radius=0.012, opacity=0.5, taper=0.15))
            out.append(dot(p, 0.06, GOLD, 0.9))
        return m.Group(*out)


# ── 2D overlays (pinned) ────────────────────────────────────────────────────────────────────
def text(s, size=56, color=None, weight="BOLD"):
    t = m.Text(s, font=FONT, font_size=size, color=color or LOOK.text, weight=weight)
    return t


class Dial(m.VGroup):
    """A clock dial: ring + 12 ticks + hand. angle tracker in turns."""

    def __init__(self, color, radius=0.55, label=None, alpha=1.0):
        super().__init__()
        face = m.Circle(radius=radius, stroke_width=0).set_fill("#05070D", opacity=0.55 * alpha)
        ring = m.Circle(radius=radius, stroke_width=5, stroke_color=color, stroke_opacity=alpha).set_fill(opacity=0)
        ticks = m.VGroup(*[m.Line(radius * 0.80 * np.array([np.sin(a), np.cos(a), 0]),
                                  radius * 0.94 * np.array([np.sin(a), np.cos(a), 0]),
                                  stroke_width=3, stroke_color=color, stroke_opacity=alpha)
                           for a in np.linspace(0, 2 * np.pi, 12, endpoint=False)])
        self.hand = m.Line(m.ORIGIN, radius * 0.8 * m.UP, stroke_width=6, stroke_color=LOOK.text, stroke_opacity=alpha)
        hub = m.Dot(radius=0.04, color=color).set_fill(opacity=alpha)
        self.add(face, ring, ticks, self.hand, hub)
        if label:
            lab = text(label, 26, color, "MEDIUM").set_opacity(alpha)
            self.add(lab.next_to(ring, m.DOWN, buff=0.12))
        self.radius = radius

    def set_angle(self, turns):
        c = self[0].get_center()
        a = 2 * np.pi * turns
        self.hand.put_start_and_end_on(c, c + self.radius * 0.8 * np.array([np.sin(a), np.cos(a), 0]))


def clocks(scene):
    """Two pinned dials in TOP: gold atomic (left), phone (right). Driven by clock_* trackers."""
    T = scene.T

    def build():
        a, p = v_(scene, "clock_atomic"), v_(scene, "clock_phone")
        if a < 0.02 and p < 0.02:
            return None
        g = m.VGroup()
        t = scene.time
        # dials live just under TOP (upper-left of STAGE); TOP itself is for text only
        y0 = DIAL_Y
        if a > 0.02:
            d = Dial(GOLD, radius=0.42, label="atomic", alpha=a)
            d.move_to(np.array([-3.05, y0, 0]))
            d.set_angle(t / 4.0)
            g.add(d)
        if p > 0.02:
            d = Dial(BLUE, radius=0.42, label="your phone", alpha=p)
            lock = v_(scene, "phone_lock")
            wob = v_(scene, "wobble") * (1 - lock)
            ang = t / 4.0 * (1 - 0.12 * wob) + wob * 0.05 * np.sin(t * 5.1) + v_(scene, "phone_hand")
            d.move_to(np.array([-1.3, y0, 0]))
            d.set_angle(ang * (1 - lock) + (t / 4.0) * lock)
            g.add(d)
        return g

    return holder(scene, build, lambda: (round(scene.time * 30), q(v_(scene, "clock_atomic"), 0.05),
                                         q(v_(scene, "clock_phone"), 0.05)), pinned=True)


def fade_text(scene, mob, key):
    """Pinned text whose opacity follows tracker `key` (added to T if missing)."""
    if key not in scene.T:
        scene.T[key] = m.ValueTracker(0.0)
        scene.add(scene.T[key])

    def build():
        a = v_(scene, key)
        if a < 0.02:
            return None
        c = mob.copy()
        c.set_opacity(a)
        return c

    return holder(scene, build, lambda: q(v_(scene, key), 0.03), pinned=True)


def screen_of(scene, p):
    return S.project(scene, p)


def top(scene, key, s, color=None, size=60, dy=0.0, dx=0.0):
    """A TOP text on a soft dark plate; opacity follows tracker `key` (0..1)."""
    t = text(s, size, color or LOOK.highlight).move_to(layout.TOP.center + np.array([dx, dy - 0.1, 0]))
    if key not in scene.T:
        scene.T[key] = m.ValueTracker(0.0)
        scene.add(scene.T[key])

    def build():
        a = v_(scene, key)
        if a < 0.02:
            return None
        plate = m.RoundedRectangle(width=t.width + 0.36, height=t.height + 0.22, corner_radius=0.12,
                                   stroke_width=0).set_fill("#03050B", opacity=0.42 * a).move_to(t)
        c = t.copy().set_opacity(a)
        return m.VGroup(plate, c)

    holder(scene, build, lambda: q(v_(scene, key), 0.03), pinned=True)
    return key


def stopwatch(scene, key="ms", src="wf1", full=68.3):
    """Pinned 'NN.N ms' readout in TOP: value = tracker src x full; opacity tracker `key`."""
    if key not in scene.T:
        scene.T[key] = m.ValueTracker(0.0)
        scene.add(scene.T[key])

    def build():
        a = v_(scene, key)
        if a < 0.02:
            return None
        val = min(v_(scene, src), 1.0) * full
        t = text(f"{val:4.1f} ms", 72, GOLD).move_to(layout.TOP.center + m.DOWN * 0.1)
        t.set_opacity(a)
        return t

    return holder(scene, build, lambda: (q(v_(scene, key), 0.05), round(v_(scene, src) * full, 1)), pinned=True)


def mark(scene, key, s, color, at_point, offset=(0.35, 0.35), size=72):
    """A pinned glyph (✓ / ?) next to the projected world point; opacity tracker `key`."""
    if key not in scene.T:
        scene.T[key] = m.ValueTracker(0.0)
        scene.add(scene.T[key])

    def build():
        a = v_(scene, key)
        if a < 0.02:
            return None
        p = at_point() if callable(at_point) else at_point
        sp = screen_of(scene, p)
        t = text(s, size, color).move_to(sp + np.array([offset[0], offset[1], 0]))
        t.set_opacity(a)
        return t

    return holder(scene, build, lambda: (q(v_(scene, key), 0.05), round(scene.time * 30)), pinned=True)


def photo_card(path, credit, height=2.1):
    """Framed photo + small credit, pinned (slides in/out: ImageMobjects can't alpha-fade)."""
    im = m.ImageMobject(str(path))
    im.scale(height / im.height)
    frame = m.RoundedRectangle(width=im.width + 0.12, height=im.height + 0.12, corner_radius=0.08,
                               stroke_color="#F3E6C8", stroke_width=5).set_fill(opacity=0)
    frame.move_to(im)
    cr = text(credit, 20, "#C8CEDA", "MEDIUM").next_to(frame, m.DOWN, buff=0.08)
    return m.Group(im, frame, cr)


def wt(scene, beat_id, key):
    """Word time (s from the beat start) of `key` in the beat's voiced speech."""
    b = scene.script.beats[beat_id]
    return word_time(scene.speech(b.text, b.voice(scene.base_voice)), key)


def dur(scene, beat_id):
    """Spoken length of a beat (s): background moves must not outlast it (dead air)."""
    b = scene.script.beats[beat_id]
    return float(scene.speech(b.text, b.voice(scene.base_voice)).words[-1].end)


def span(scene, beat_id, k0, k1, *anims_factory):
    """(start, duration) between two word keys of a beat."""
    s, e = wt(scene, beat_id, k0), wt(scene, beat_id, k1)
    return s, max(e - s, 0.2)


def start(scene, prev: str | None, **override):
    """Every scene: the previous scene's end state (or the hook's frame 0), the world, the clocks."""
    st = scene.load_state(prev) if prev else {}
    st.update(override)
    world = World(scene, st)
    clocks(scene)
    return world


# ── beats with word cues (from perlin-minecraft/common.py) ──────────────────────────────────
def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w.lower())


def word_time(speech, key) -> float:
    if isinstance(key, (int, float)):
        return float(key)
    off = 0.0
    if isinstance(key, tuple):
        key, off = key
    end = key.endswith("$")
    target = [_norm(t) for t in key.rstrip("$").split()]
    words = [_norm(w.text) for w in speech.words]
    for i in range(len(words) - len(target) + 1):
        if words[i: i + len(target)] == target:
            w = speech.words[i + len(target) - 1] if end else speech.words[i]
            return (w.end if end else w.start) + off
    raise KeyError(f"cue {key!r} not in {[w.text for w in speech.words]}")


def beat(scene, beat_id: str, *anims, at=(), hold: float | None = None):
    from manimgx.audio import spans, times

    b = scene.script.beats[beat_id]
    _, found = spans(b.script)
    if len(found) != len(anims):
        raise ValueError(f"{beat_id}: {len(found)} [spans] in the script, {len(anims)} animations given")
    voice = b.voice(scene.base_voice)
    speech = scene.speech(b.text, voice)
    t0 = scene.time
    scene._register_captions(speech, t0)
    parts = [speech]
    for anim, span in zip(anims, found):
        s, e = times(speech, span)
        anim.run_time = max(anim.run_time, e - s)
        parts.append(Succession(Wait(s), anim) if s > 1e-6 else anim)
    for key, anim in (at.items() if isinstance(at, dict) else at):
        s = word_time(speech, key)
        parts.append(Succession(Wait(s), anim) if s > 1e-6 else anim)
    scene.play(AnimationGroup(*parts))
    scene.beat_log.append({"beat": beat_id, "start": round(t0, 3), "end": round(scene.time, 3),
                           "words": [[w.text, round(t0 + w.start, 3), round(t0 + w.end, 3)] for w in speech.words]})
    h = scene.hold if hold is None else hold
    if h > 0:
        scene.wait(h)
    return speech


def later(t: float, anim):
    return Succession(Wait(t), anim) if t > 1e-6 else anim
