"""phantom-jam shared scene parts.

Everything on screen is a function of the scene's own clock (seconds since the scene began):
`Words` turns "the word 'stopped' in B01.1" into a clock time, `Cam` is a camera track built from
moves and follows, and `Stage` draws the stadium once and the moving world (cars, lamps, pools,
lines, gate, counts) every frame from a `frame(t)` function the scene supplies. Beats are played
with `self.beat(id, hold=...)` and no span animations: the clock drives the motion, the words
drive the clock.

1 unit = 4 m (world.py). Sim runs (ring_sim.py) are in metres: ring angle = a0 + s / 50.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

import world as W  # (kit.short.configure put the video folder on sys.path)
import cars as C
import manimgx as m
from look import LOOK
from kit.narrate import _norm

import ring_sim as RS
import toy as T

X, Q = LOOK.extra, LOOK.q
R, CAR_L, M = W.R, W.CAR_L, X["M"]
DEG = np.pi / 180
HOLD = 0.25  # kit.short's default hold after a beat (the take's own gaps were trimmed)


# ── easing ───────────────────────────────────────────────────────────────────────────────
def clamp01(x):
    return float(np.clip(x, 0.0, 1.0))


def smooth(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def smoother(x):
    x = clamp01(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def ease_in(x):
    return clamp01(x) ** 3


def ease_out(x):
    return 1 - (1 - clamp01(x)) ** 3


def ramp(t, t0, t1, ease=smooth):
    """0 before t0, 1 after t1, eased between."""
    if t1 <= t0:
        return 1.0 if t >= t0 else 0.0
    return ease((t - t0) / (t1 - t0))


def lerp(a, b, k):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * k


def blip(t, t0, rise, hold, fall):
    """0 -> 1 -> 0: up over `rise`, held `hold`, down over `fall`."""
    if t < t0:
        return 0.0
    if t < t0 + rise:
        return smooth((t - t0) / rise)
    if t < t0 + rise + hold:
        return 1.0
    return 1.0 - smooth((t - t0 - rise - hold) / fall)


# ── words -> clock ───────────────────────────────────────────────────────────────────────
class Words:
    """Scene-clock times of the beats and their words, from the cached take (so a re-cut of the
    voice moves every cue with it). `beats` = [(id, hold)] in the order the scene plays them."""

    def __init__(self, scene, beats):
        self.s = scene
        self.start, self.dur, self.words, self.hold = {}, {}, {}, {}
        t = 0.0
        for bid, hold in beats:
            b = scene.script.beats[bid]
            sp = scene.speech(b.text, b.voice(scene.base_voice))
            self.start[bid] = t
            self.dur[bid] = float(sp.duration)
            self.hold[bid] = HOLD if hold is None else hold
            self.words[bid] = [(_norm(w.text), float(w.start), float(w.end)) for w in sp.words]
            t += self.dur[bid] + self.hold[bid]
        self.end = t

    def __call__(self, bid, word=None, nth=1, end=False, dt=0.0):
        if word is None:
            return self.start[bid] + dt
        key, n = _norm(word), 0
        for w, a, e in self.words[bid]:
            if w == key:
                n += 1
                if n == nth:
                    return self.start[bid] + (e if end else a) + dt
        raise KeyError(f"{bid}: word {word!r} #{nth} not found in {[w for w, _, _ in self.words[bid]]}")

    def stop(self, bid):
        return self.start[bid] + self.dur[bid]

    def play(self, *bids):
        for bid in bids:
            self.s.beat(bid, hold=self.hold[bid])


# ── camera ───────────────────────────────────────────────────────────────────────────────
def pose(eye, tgt, fov, at=(540, 960)):
    return (np.asarray(eye, float), np.asarray(tgt, float), float(fov), np.asarray(at, float))


def _val(p, t):
    return p(t) if callable(p) else p


def blend(p, q, k, lead=1.0):
    """`lead` > 1: the aim point (and its screen spot) arrives before the eye, so a long move
    keeps the subject in frame."""
    kt = smooth(min(1.0, k * lead)) if lead != 1.0 else k
    return (lerp(p[0], q[0], k), lerp(p[1], q[1], kt), p[2] * (q[2] / p[2]) ** k, lerp(p[3], q[3], kt))


class Cam:
    """A camera track. Start at a pose (or a pose function of t); `move(t0, t1, pose)` eases from
    whatever the track gives at that moment to `pose` (fixed or moving) and stays on it; layered,
    so a move onto a chase pose keeps following the car afterwards."""

    def __init__(self, scene, clock, start):
        self.s, self.clock = scene, clock
        self.segs = [("set", -1e9, -1e9, start, None, 1.0)]
        self.pin = {"tgt": np.zeros(3), "at": np.array([540.0, 960.0])}
        self.exposure = None
        cam = scene.camera
        self._apply(self.at(0.0))

        def follow(frame):
            z = cam.zoom_tracker.get_value()
            right, up = W.three.camera_basis(cam.phi_tracker.get_value(), cam.theta_tracker.get_value())
            sx, sy, _ = W.screen(*self.pin["at"])
            frame.move_to(self.pin["tgt"] - (sx * right + sy * up) / z)

        follow(cam.frame)
        self.follow = follow
        cam.frame.add_updater(follow)
        scene.add(cam.frame)
        rig = m.Dot().set_opacity(0)
        rig.add_updater(lambda _: self._apply(self.at(self.clock())))
        scene.add(rig)

    def move(self, t0, t1, to, ease=smooth, lead=1.0):
        self.segs.append(("move", t0, t1, to, ease, lead))
        return self

    def cut(self, t0, to):
        self.segs.append(("move", t0, t0, to, smooth, 1.0))
        return self

    def at(self, t):
        p = _val(self.segs[0][3], t)
        for kind, t0, t1, to, ease, lead in self.segs[1:]:
            if t < t0:
                break
            k = 1.0 if t1 <= t0 else ease((t - t0) / (t1 - t0))
            p = blend(p, _val(to, t), k, lead) if k < 1 else _val(to, t)
        return p

    def _apply(self, p):
        eye, tgt, fov, at = p
        v = W.shot(eye, tgt, fov, tuple(at))
        cam = self.s.camera
        cam.phi_tracker.set_value(max(v["phi"], 0.05) * DEG)
        th = v["theta"] * DEG
        cur = cam.theta_tracker.get_value()
        cam.theta_tracker.set_value(th + 2 * np.pi * round((cur - th) / (2 * np.pi)))
        cam.zoom_tracker.set_value(v["zoom"])
        cam.focal_distance_tracker.set_value(v["focal"])
        self.pin["tgt"][:] = tgt
        self.pin["at"][:] = at
        if hasattr(self, "follow"):
            self.follow(cam.frame)  # now, not on the frame's next tick (a fast move would lag a frame)
        if self.exposure is not None:
            cam.exposure = float(self.exposure(self.clock()))

    def state(self, t):
        eye, tgt, fov, at = self.at(t)
        return {"eye": eye.tolist(), "tgt": tgt.tolist(), "fov": fov, "at": at.tolist()}


def pose_from(st):
    return pose(st["eye"], st["tgt"], st["fov"], st["at"])


# the whole ring from high over the near stands (the approved wide still)
RING_HIGH = (np.array([0.0, -28.0, 27.0]), np.array([0.0, -1.2, 0.0]), 68.0, np.array([540.0, 940.0]))


def project(p, view):
    """Where world point p is drawn (1080×1920 reference pixels) from the camera pose `view`."""
    eye, tgt, fov, at = view
    f = (tgt - eye) / np.linalg.norm(tgt - eye)
    r = np.cross(f, [0.0, 0.0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    d = np.asarray(p, float) - eye
    k = 960.0 / np.tan(np.radians(fov) / 2) / float(d @ f)
    return float(at[0] + k * (d @ r)), float(at[1] - k * (d @ u))


# ── ring geometry helpers ───────────────────────────────────────────────────────────────
def ring_pt(a, r=R, z=0.0):
    return W.ring_pt(a, r, z)


def car_pose_at(a, back=2.2, up=0.7, look=6.0, side=0.0, fov=40, at=(500, 980), look_r=R, look_z=0.12):
    """Chase pose behind a car at ring angle a."""
    eye = ring_pt(a - back / R, R + side, up)
    tgt = ring_pt(a + look / R, look_r, look_z)
    return pose(eye, tgt, fov, at)


# ── sim playback ────────────────────────────────────────────────────────────────────────
class Ring:
    """A ring-sim run seen in the stadium: ring angle = a0 + s / 50 m."""

    def __init__(self, spec: RS.Spec, a0: float = 0.0):
        self.run = RS.run(spec)
        self.a0 = a0
        self.n = spec.n

    def at(self, ts):
        s, v, b = self.run.at(ts)
        return self.a0 + s / (M * R), v, b

    def car_angle(self, i, ts):
        return self.at(ts)[0][i]


# ── the moving world, drawn per frame ────────────────────────────────────────────────────
def car(a, brake=0.0, color=None, r=R, dz=0.0, pitch=0.0):
    return W.car_at(a, brake, color, r, dz, pitch)


def free_car(p, yaw, color=None, brake=0.0):
    return C.Car(p[0], p[1], 0.02, yaw, T.CAR_DRAW, color or T.WHITE, kind="sedan", brake=brake > 0.5, girth=1.1)


def brake_lines(angles, brakes, thr=0.12, r=R):
    """The red band under every run of consecutive braking cars, from the front car's nose back to
    the last braking car's tail, as strong as the braking."""
    order = np.argsort(np.mod(angles, 2 * np.pi))
    a = np.asarray(angles)[order]
    b = np.asarray(brakes)[order]
    n = len(a)
    on = b > thr
    if not on.any():
        return []
    if on.all():
        runs = [list(range(n))]
    else:
        start = int(np.argmin(on))  # begin scanning at a car that is not braking
        runs, cur = [], []
        for k in range(1, n + 1):
            i = (start + k) % n
            if on[i]:
                cur.append(i)
            elif cur:
                runs.append(cur)
                cur = []
        if cur:
            runs.append(cur)
    out = []
    half = T.CAR_DRAW * 0.5 / R
    for run in runs:
        ang = np.unwrap(a[run])
        k = float(np.clip(b[run].max() / 0.5, 0, 1))
        out.append(T.strip(ang[0] - half, ang[-1] + half, 0.72 * k))
    return out


_seen_hits = set()


def report_overlaps(cars, t, name="scene"):
    """Log (once per pair and second) any two drawn cars whose footprints cross, to
    build/overlaps_<scene>.log (the render swallows what a scene prints)."""
    if len(cars) < 2:
        return
    P = np.array([[c.x, c.y] for c in cars])
    F = np.array([[np.cos(c.yaw), np.sin(c.yaw)] for c in cars])
    S = np.c_[-F[:, 1], F[:, 0]]
    i, j = np.nonzero(np.triu(np.sum((P[:, None] - P[None]) ** 2, -1) < 1.4 ** 2, 1))
    for a, b in zip(i, j):
        d = P[b] - P[a]
        apart = False
        for ax in (F[a], S[a], F[b], S[b]):
            reach = sum(abs(ax @ F[k]) * cars[k].length * 0.505 + abs(ax @ S[k]) * cars[k].length * 0.30 for k in (a, b))
            if abs(ax @ d) > reach:
                apart = True
                break
        key = (int(a), int(b), int(t))
        if not apart and key not in _seen_hits:
            _seen_hits.add(key)
            with open(W.BUILD / f"overlaps_{name}.log", "a") as fh:
                fh.write(f"OVERLAP t={t:.2f} cars {a} and {b} at {np.round(P[a], 1)}\n")


def world_group(cars, brakes, extra=()):
    """The lane decals, the cars, their contact shadows and the glow of the braking ones."""
    cars = list(cars)
    back = [(C.Car(c.x - 0.045 * np.cos(c.yaw), c.y - 0.045 * np.sin(c.yaw), 0.0, c.yaw, c.length, c.color), b)
            for c, b in zip(cars, brakes)]
    return m.Group(*extra, W.contact(cars), W.fleet(cars), W.halos(back, 0.7))


# ── entry lane from the gate (motion.py) ────────────────────────────────────────────────
AM = W.GATE_A + 8.0 / R  # where the entry lane joins the ring
U_MOUTH = 4.6


def _entry_path():
    a = W.gate_spot(4.6)
    b = W.gate_spot(-1.0)
    p3 = W.ring_pt(AM, R)
    c1 = W.gate_spot(-2.8)
    c2 = p3 - W.ahead(AM) * 1.9
    line = a + (b - a) * np.linspace(0, 1, 60)[:, None]
    t = np.linspace(0, 1, 200)[:, None]
    bez = (1 - t) ** 3 * b + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * p3
    pts = np.vstack([line, bez[1:]])
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    return pts, u


PATH, PU = _entry_path()
L_PATH = float(PU[-1])


def path_at(u):
    """Point and yaw `u` units along the entry lane (0 = 4.6 units deep in the tunnel); past its
    end the car is on the ring at AM + (u - L_PATH) / R."""
    if u >= L_PATH:
        a = AM + (u - L_PATH) / R
        return W.ring_pt(a, R), a + np.pi / 2
    u = max(u, 0.0)
    i = int(np.clip(np.searchsorted(PU, u) - 1, 0, len(PU) - 2))
    f = (u - PU[i]) / max(PU[i + 1] - PU[i], 1e-9)
    p = PATH[i] + (PATH[i + 1] - PATH[i]) * f
    d = PATH[i + 1] - PATH[i]
    return p, float(np.arctan2(d[1], d[0]))


def gate_car(u, color=None, brake=0.0):
    p, yaw = path_at(u)
    return free_car(p, yaw, color, brake)


# ── stadium furniture that changes ──────────────────────────────────────────────────────
@lru_cache(maxsize=64)
def gate_mob(lamps: bool, door: float):
    return W.gate(lamps, door)


@lru_cache(maxsize=None)
def statics():
    """Ground, stands, wall and sky; the lane, gate, cars and signs are drawn per frame."""
    return m.Group(T.ground(), W.stands(), W.wall(), T.sky())


def paint_upto(a_from, frac):
    return T.road_upto(a_from, frac)


class Stage:
    """The stadium for one scene: lights, the fixed parts, and a per-frame layer.

    `frame(t)` returns dict(cars=[...], brakes=[...], extra=[...], count='CARS 30' | None,
    door=0..1, lamps=bool, paint=[lane mobs] | None, over=[...])."""

    def __init__(self, scene, clock, frame, gate=True, infield=True):
        self.s, self.clock, self.frame = scene, clock, frame
        T.keep_shapes(scene)
        T.look_camera(scene.camera)
        T.lights(scene, lambda: float(scene.camera.theta_tracker.get_value() / DEG) + 180.0)
        scene.add(statics())

        def now():
            f = frame(self.clock())
            parts = []
            if gate:
                parts.append(gate_mob(bool(f.get("lamps", True)), round(float(f.get("door", 1.0)), 2)))
            paint = f.get("paint")
            parts += [T.road()] if paint is None else list(paint)
            if f.get("count"):
                if T.gate_sign_faces(scene.camera):
                    parts.append(T.gate_sign(f["count"]))
                cam_ = scene.camera
                if infield and cam_.phi_tracker.get_value() > 25 * DEG and np.sin(cam_.theta_tracker.get_value()) < -0.3:
                    parts.append(T.field_sign(f["count"]))
            report_overlaps(list(f.get("cars", [])), self.clock(), type(self.s).__name__)
            parts.append(world_group(f.get("cars", []), f.get("brakes", []), f.get("extra", ())))
            parts += list(f.get("over", ()))
            return m.Group(*parts)

        scene.add(live(now))


def live(make):
    """Like always_redraw, but swaps children instead of `become` (which needs the same family
    every frame: brake lamps, pools and lines come and go)."""
    holder = m.Group(make())

    def upd(h):
        h.remove(*h.submobjects)
        h.add(make())

    holder.add_updater(upd)
    return holder


def grade_rect(color="#9FD8FF"):
    """A full-frame tint, pinned to the screen (the 'imagined' cool grade)."""
    r = m.Rectangle(width=W.layout.FRAME_W + 0.2, height=W.layout.FRAME_H + 0.2).set_stroke(width=0)
    r.set_fill(color, opacity=0.0)
    return r


def vignette_img(h=256, w=144, strength=0.75):
    y = np.linspace(-1, 1, h)[:, None]
    x = np.linspace(-1, 1, w)[None]
    a = np.clip((np.sqrt(x ** 2 + y ** 2 * 0.8) - 0.55) / 0.6, 0, 1) ** 1.6 * strength
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return rgba


# ── leaving through the gate (the entry lane mirrored about the gate's axis) ────────────
def _mirror_path():
    n = np.array([-np.sin(W.GATE_A), np.cos(W.GATE_A), 0.0])
    p = PATH - 2 * np.outer(PATH @ n, n)
    return p[::-1]


EXIT = _mirror_path()
EU = np.r_[0, np.cumsum(np.linalg.norm(np.diff(EXIT, axis=0), axis=1))]
AX = W.GATE_A - 8.0 / R  # where the exit lane leaves the ring
L_EXIT = float(EU[-1])


def exit_at(u):
    """u units past the exit point (negative: still on the ring); the lane ends deep in the tunnel."""
    if u <= 0:
        a = AX + u / R
        return W.ring_pt(a, R), a + np.pi / 2
    u = min(u, L_EXIT - 1e-6)
    i = int(np.clip(np.searchsorted(EU, u) - 1, 0, len(EU) - 2))
    f = (u - EU[i]) / max(EU[i + 1] - EU[i], 1e-9)
    p = EXIT[i] + (EXIT[i + 1] - EXIT[i]) * f
    d = EXIT[i + 1] - EXIT[i]
    return p, float(np.arctan2(d[1], d[0]))


EXIT_GONE = L_EXIT - 1.2  # past this a leaving car is inside the dark of the tunnel


def entering(u, color=None, brake=0.0):
    """A car u units along the way in (entry lane, then ring), or None while deep in the tunnel."""
    if u < U_MOUTH - 2.2:
        return None
    return gate_car(u, color, brake)


def leaving(u, color=None, brake=0.0):
    if u > EXIT_GONE:
        return None
    p, yaw = exit_at(u)
    return free_car(p, yaw, color, brake)


def ccw(a_from, a_to):
    """Counter-clockwise angle from a_from to a_to, in [0, 2π)."""
    return np.mod(a_to - a_from, 2 * np.pi)


def near(a, ref):
    """`a` shifted by whole turns to be nearest `ref`."""
    return ref + np.angle(np.exp(1j * (a - ref)))


def match(old, new):
    """Pair ring angles keeping ring order: returns idx with new[idx[i]] for old[i], the cyclic
    shift with the least total travel (len(new) == len(old))."""
    n = len(old)
    io = np.argsort(np.mod(old, 2 * np.pi))
    jo = np.argsort(np.mod(new, 2 * np.pi))
    costs = [np.sum(np.abs(np.angle(np.exp(1j * (new[jo[(np.arange(n) + s) % n]] - old[io])))))
             for s in range(n)]
    s = int(np.argmin(costs))
    out = np.empty(n, int)
    out[io] = jo[(np.arange(n) + s) % n]
    return out


class Warp:
    """Scene time -> sim time, piecewise linear through (t, ts) keys (extrapolated 1:1 at the ends)."""

    def __init__(self, *keys):
        self.t = np.array([k[0] for k in keys], float)
        self.ts = np.array([k[1] for k in keys], float)

    def __call__(self, t):
        if t < self.t[0]:
            return float(self.ts[0] + (t - self.t[0]))
        if t > self.t[-1]:
            return float(self.ts[-1] + (t - self.t[-1]))
        return float(np.interp(t, self.t, self.ts))


# ── floor marks ─────────────────────────────────────────────────────────────────────────
def glows(angles, brakes, size=1.9, k=0.75):
    """The old far-view patches: the red band already reads from high up."""
    return []


def arc_line(a0, a1, r, color, width=0.05, z=0.02, alpha=0.9, head=False):
    """A thin glowing arc on the floor from a0 to a1 (an abstract line), optionally with a head."""
    if abs(a1 - a0) * r < 0.05:
        return []
    n = max(8, int(abs(a1 - a0) * r / 0.15))
    aa = np.linspace(a0, a1, n)
    out = [W.G.solid([W.G.tube(np.c_[r * np.cos(aa), r * np.sin(aa), np.full(n, z)], width, sides=6)], color,
                     lit=False, opacity=alpha)]
    if head:
        s = np.sign(a1 - a0)
        tip = W.ring_pt(a1 + s * 0.55 / r, r, z)
        for dr in (-0.38, 0.38):
            base = W.ring_pt(a1 - s * 0.1 / r, r + dr, z)
            out.append(W.G.solid([W.G.tube(np.linspace(base, tip, 10), width, sides=6)], color, lit=False,
                                 opacity=alpha))
    return out
