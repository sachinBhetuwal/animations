"""What every scene shares. The whole video is one world, a pure function of the video's time T:
a scene file only says which beats it speaks, so joins between scenes cannot jump.

- Clock: when each beat and each spoken word happens (from the stored voice)
- Rig: the camera, a track of (T, view) keys
- Mesh helpers: a fleet, ribbons, rings and arrows whose points are rewritten every frame
- film(): what a scene does; its director updates the worlds at every frame
"""

from __future__ import annotations

import sys
from pathlib import Path

VIDEO = Path(__file__).resolve().parents[1]
ROOT = VIDEO.parents[1]
sys.path[:0] = [str(ROOT), str(VIDEO), str(VIDEO / "board"), str(VIDEO / "scenes")]

import numpy as np

import kit.short as ks

ks.configure(__file__)

import manimgx as m

import cars as C
import shapes as G
import stage
import town
from kit import layout
from kit import script as S
from kit.cli import base_voice
from look import LOOK

X, Q = LOOK.extra, LOOK.q


def _keep_queued_uploads():
    """ManimGX 0.1.1: past 768 MB of living uploads it evicts at once whatever the newest frame
    does not use, while the encoder still holds earlier frames, which then lack a shape or
    colour ("unknown shape" / "unknown brush"). Every sweep here spares the last 20 frames'
    uploads, and marking a frame's records never makes a newer upload look older."""
    from manimgx.rendering import feed

    plain = feed.Feeder.sweep
    spare = 20

    def sweep(self, pinned=(), *, pressed=False):
        self.frames -= spare
        try:
            return plain(self, pinned, pressed=pressed)
        finally:
            self.frames += spare

    def shown(self, records, last):
        used = self.last_used
        for name in (*feed.KEYS, "texture"):
            for key in records[name].tolist():
                if used.get(key, -1 << 30) < last:
                    used[key] = last
        used.pop(0, None)

    feed.Feeder.sweep, feed.Feeder.shown = sweep, shown


_keep_queued_uploads()
HOLD = ks._ShortMixin.hold
HIDDEN = np.array([0.0, 0.0, -2.5])  # under the ground


def smooth(a, b, t):
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return k * k * (3 - 2 * k)


def window(t, on, off, ramp=0.3):
    """0 → 1 from `on`, back to 0 from `off`."""
    return smooth(on, on + ramp, t) * (1 - smooth(off, off + ramp, t))


# ── time ─────────────────────────────────────────────────────────────────────────────────
class Clock:
    def __init__(self):
        from manimgx.audio import cached

        script = S.parse(VIDEO / "script" / "script.md")
        base = base_voice(VIDEO.name)
        self.start, self.dur, self.words, t = {}, {}, {}, 0.0
        for bid, b in script.beats.items():
            speech = cached(b.voice(base), b.text, VIDEO / "scenes" / "voice")
            self.start[bid], self.dur[bid] = t, speech.duration
            self.words[bid] = [(w.text.strip(".,?!").lower(), t + w.start) for w in speech.words]
            t += speech.duration + (HOLD if b.hold is None else b.hold)
        self.end = t

    def b(self, beat: str, plus: float = 0.0) -> float:
        return self.start[beat] + plus

    def w(self, beat: str, word: str, nth: int = 0) -> float:
        """The moment a word starts."""
        return [t for text, t in self.words[beat] if text == word][nth]


CLOCK = Clock()


# ── the camera ───────────────────────────────────────────────────────────────────────────
def V(eye, target, fov, at=(540, 960)):
    return (np.array(eye, float), np.array(target, float), float(fov), np.array(at, float))


def from_view(v: dict):
    """A stage view dict (phi, theta, zoom, focal, pin, at) as an (eye, target, fov, at) view."""
    phi, th = np.radians(v["phi"]), np.radians(v["theta"])
    out = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
    fov = 2 * np.degrees(np.arctan(layout.FRAME_H / 2 / (v["focal"] * v["zoom"])))
    return V(np.asarray(v["pin"], float) + v["focal"] * out, v["pin"], fov, v["at"])


def mix_views(a, b, k):
    return tuple(x * (1 - k) + y * k for x, y in zip(a, b))


def nudge(view, push: float = 0.06, rise: float = 0.0):
    """The same view a little closer: for a hold that keeps drifting."""
    eye, target, fov, at = view
    return (eye + (target - eye) * push + np.array([0, 0, rise]), target, fov, at)


class Rig:
    """Keys of (T, view or T → view); between two keys the view eases from one to the other."""

    def __init__(self, keys):
        self.keys = sorted(keys, key=lambda k: k[0])
        self.shakes: list[tuple[float, float]] = []  # (T, size)

    def at(self, T: float):
        def value(v):
            return v(T) if callable(v) else v

        keys = self.keys
        if T <= keys[0][0]:
            view = value(keys[0][1])
        elif T >= keys[-1][0]:
            view = value(keys[-1][1])
        else:
            i = next(i for i in range(len(keys) - 1) if keys[i][0] <= T < keys[i + 1][0])
            (ta, a), (tb, b) = keys[i], keys[i + 1]
            view = mix_views(value(a), value(b), smooth(ta, tb, T))
        eye, target, fov, at = view
        for t0, size in self.shakes:
            if t0 < T < t0 + 0.45:
                d = np.array([0, 0, size * np.sin((T - t0) * 55) * np.exp(-(T - t0) * 10)])
                eye, target = eye + d, target + d
        return stage.shot(eye, target, fov, tuple(at))


def aim(scene, v: dict):
    """Point the camera at a view dict, every frame."""
    cam = scene.camera
    cam.phi_tracker.set_value(v["phi"] * m.DEGREES)
    cam.theta_tracker.set_value(v["theta"] * m.DEGREES)
    cam.zoom_tracker.set_value(v["zoom"])
    cam.focal_distance_tracker.set_value(v["focal"])
    phi, th = np.radians(v["phi"]), np.radians(v["theta"])
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
    ax, ay = layout.to_units(*v["at"])
    cam.frame.move_to(np.array(v["pin"]) - (ax * right + ay * up) / v["zoom"])


# ── meshes whose points are rewritten ────────────────────────────────────────────────────
class Live:
    """A mesh (or group) built once; `to(new)` copies the points and colours of a rebuild with
    the same topology."""

    def __init__(self, mob):
        self.mob = mob

    @staticmethod
    def _leaves(mob):
        return [x for x in mob.get_family() if isinstance(x, m.MeshMobject) and len(x.points)]

    def to(self, new, colors: bool = True):
        for old, fresh in zip(self._leaves(self.mob), self._leaves(new)):
            old.points = fresh.points
            if colors:
                old.paint = old.paint.but(fill=fresh.paint.fill)


def moved(mob):
    """Remember where a group's meshes are, so it can be offset from there."""
    leaves = Live._leaves(mob)
    home = [np.array(x.points) for x in leaves]
    state = {"d": np.zeros(3)}

    def to(d):
        d = np.asarray(d, float)
        if np.allclose(d, state["d"], atol=1e-5):
            return
        state["d"] = d.copy()
        for x, p in zip(leaves, home):
            x.points = p + d

    return to


class Fleet:
    """A fixed cast of cars, one mesh per material. `update` takes a pose per car, in order:
    None (out of sight) or a dict(x, y, z, yaw, pitch, brake, scale)."""

    def __init__(self, cast: list[dict], ghost: str | None = None):
        """cast: dict(kind, color, length, girth) per car."""
        self.cast, self.ghost = cast, ghost
        template = [C.Car(0, 0, 0, 0, c["length"], c["color"], c["kind"], girth=c.get("girth", 1.0)) for c in cast]
        self.mob = C.fleet(template, ghost=ghost)
        braking = C.fleet([C.Car(0, 0, 0, 0, c.length, c.color, c.kind, brake=True, girth=c.girth) for c in template],
                          ghost=ghost)
        self.mats = [k for k in C.MATS if any(C.model(c.kind)[k] for c in template)]
        self.local, self.off, self.on, self.span = {}, {}, {}, {}
        for mat, a, b in zip(self.mats, self.mob, braking):
            sizes = [sum(len(V_) for (V_, _), _c in C.model(c.kind)[mat]) for c in template]
            ends = np.cumsum(sizes)
            self.span[mat] = list(zip(ends - sizes, ends))
            parts = []
            for c in template:
                vs = [V_ * c.length * np.array([1.0, c.girth, c.girth]) for (V_, _), _c in C.model(c.kind)[mat]]
                parts.append(np.concatenate(vs) if vs else np.zeros((0, 3)))
            self.local[mat] = parts
            self.off[mat], self.on[mat] = np.array(a.paint.fill), np.array(b.paint.fill)
        self._colors = None

    def update(self, poses: list, opacity: float = 1.0):
        brakes = tuple(bool(p and p.get("brake")) for p in poses)
        colors = (brakes, round(opacity, 3))
        for mat, mob in zip(self.mats, self.mob):
            pts = []
            for p, local in zip(poses, self.local[mat]):
                if p is None:
                    pts.append(local * 0.02 + HIDDEN)
                    continue
                cy, sy = np.cos(p["yaw"]), np.sin(p["yaw"])
                cp, sp = np.cos(p.get("pitch", 0.0)), np.sin(p.get("pitch", 0.0))
                R = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]])
                pts.append(local * p.get("scale", 1.0) @ R.T + (p["x"], p["y"], p["z"]))
            mob.points = np.concatenate(pts)
            if colors != self._colors:
                fill = self.off[mat].copy()
                for on, (a, b) in zip(brakes, self.span[mat]):
                    if on:
                        fill[a:b] = self.on[mat][a:b]
                fill[:, 3] *= opacity
                mob.paint = mob.paint.but(fill=fill)
        self._colors = colors


def flat(V_, F, color, alpha):
    c = G.rgb(color)
    a = np.broadcast_to(alpha, (len(V_),))
    return m.MeshMobject(V_, F, vertex_colors=np.c_[np.tile(c, (len(V_), 1)), a])


class Ribbon:
    """A flat band along a line, drawn from `a` to `b` (shares of its length)."""

    def __init__(self, points, half: float, n: int = 90):
        p = np.asarray(points, float)
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        self.p, self.s, self.half, self.n = p, s, half, n
        L, R = self._edges(0.0, 1.0, half)
        V_, self.F = town._strip(L, R)
        self.mob = flat(V_, self.F, "#FFFFFF", 0.0)
        self._key = None

    def _edges(self, a, b, half):
        s = np.linspace(a, max(b, a + 1e-4), self.n) * self.s[-1]
        p = np.stack([np.interp(s, self.s, self.p[:, k]) for k in range(3)], -1)
        d = np.gradient(p[:, :2], axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        side = np.c_[-d[:, 1], d[:, 0], np.zeros(self.n)] * half
        return p + side, p - side

    def update(self, a=0.0, b=1.0, color="#FFFFFF", opacity=1.0, half=None, fade=False):
        if b - a < 1e-3:
            opacity = 0.0
        key = (round(a, 4), round(b, 4), color, round(opacity, 3), half, fade)
        if key == self._key:
            return
        self._key = key
        if opacity <= 0.003:
            self.mob.points = np.zeros((2 * self.n, 3)) + HIDDEN
        else:
            L, R = self._edges(a, b, half or self.half)
            self.mob.points = np.concatenate([L, R])
        al = np.linspace(0, 1, self.n) ** 1.4 if fade else np.ones(self.n)
        self.mob.paint = self.mob.paint.but(
            fill=np.c_[np.tile(G.rgb(color), (2 * self.n, 1)), np.r_[al, al] * max(opacity, 0.0)])


class Ring:
    def __init__(self, n: int = 72):
        t = np.linspace(0, 2 * np.pi, n + 1)
        self.c, self.s = np.cos(t), np.sin(t)
        V_, F = town._strip(np.c_[self.c, self.s, 0 * t], np.c_[self.c * 0.9, self.s * 0.9, 0 * t])
        self.mob = flat(V_ + HIDDEN, F, "#FFFFFF", 0.0)
        self._color = None

    def update(self, centre=None, r=0.46, color="#FFFFFF", width=0.026, opacity=1.0):
        if centre is None or opacity <= 0.003:
            centre, opacity = HIDDEN, 0.0
        x, y, z = centre
        outer = np.c_[x + r * self.c, y + r * self.s, np.full_like(self.c, z + 0.03)]
        inner = np.c_[x + (r - width) * self.c, y + (r - width) * self.s, np.full_like(self.c, z + 0.03)]
        self.mob.points = np.concatenate([outer, inner])
        key = (color, round(opacity, 3))
        if key != self._color:
            self._color = key
            self.mob.paint = self.mob.paint.but(fill=np.tile(np.r_[G.rgb(color), opacity], (len(outer) * 2, 1)))


class Arrow:
    """A thin line with a pointed head and a dark edge under it, drawn on along its path."""

    def __init__(self, points, color: str, half: float = 0.05, head: float = 0.28):
        self.color, self.head, self.half = color, head, half
        self.under = Ribbon(np.asarray(points, float) - [0, 0, 0.025], half + 0.028)  # apart, or they flicker
        self.line = Ribbon(points, half)
        tri = np.array([[0, 1, 2]])
        self.tip_u = flat(np.tile(HIDDEN, (3, 1)), tri, "#0E1A24", 0.0)
        self.tip = flat(np.tile(HIDDEN, (3, 1)), tri, color, 0.0)
        self.mob = m.Group(self.under.mob, self.tip_u, self.line.mob, self.tip)

    def update(self, frac=1.0, opacity=0.96, color=None):
        color = color or self.color
        total = self.line.s[-1]
        end = max(frac * total, 0.0)
        if end < self.head * 1.1 or opacity <= 0.003:
            end, opacity = self.head * 1.1, 0.0
        cut = (end - self.head * 0.9) / total
        self.under.update(0.0, cut, "#0E1A24", 0.6 * opacity)
        self.line.update(0.0, cut, color, opacity)

        def at(s):
            return np.array([np.interp(s, self.line.s, self.line.p[:, k]) for k in range(3)])

        tip, base = at(end), at(cut * total)
        d = (tip - base)[:2] / (np.linalg.norm((tip - base)[:2]) + 1e-9)
        side = np.r_[-d[1], d[0], 0.0]
        for mob, grow, dz, col, a in ((self.tip_u, 0.035, -0.012, "#0E1A24", 0.6), (self.tip, 0.0, 0.004, color, 1.0)):
            pts = np.array([tip + np.r_[d, 0] * grow * 2, base + side * (self.head * 0.55 + grow),
                            base - side * (self.head * 0.55 + grow)]) + [0, 0, dz]
            mob.points = pts if opacity > 0 else np.tile(HIDDEN, (3, 1))
            mob.paint = mob.paint.but(fill=np.tile(np.r_[G.rgb(col), a * opacity], (3, 1)))


# ── soft puffs (barrier dust, exhaust) ───────────────────────────────────────────────────
def soft_texture(rgb, size: int = 96, seed: int = 171):
    yy, xx = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]
    soft = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.4 * (0.55 + 0.9 * G.fbm(size, size, 14, seed, 3))
    tex = np.dstack([np.tile(np.array(rgb, float), (size, size, 1)), np.clip(soft, 0, 1) * 255])
    return G.frozen(tex.astype(np.uint8))


class Puff:
    """A soft square facing south: `update(centre, half, opacity)`."""

    def __init__(self, texture):
        v, f, u = G.quad_parts(np.tile(HIDDEN, (4, 1)) + np.array([(0, 0, 0), (1e-3, 0, 0), (1e-3, 0, -1e-3), (0, 0, -1e-3)]))
        self.mob = G.textured(v, f, u, texture, lit=False)
        self.mob.set_opacity(0.0)

    def update(self, centre=None, half=0.2, opacity=0.0):
        if centre is None or opacity <= 0.003:
            self.mob.set_opacity(0.0)
            return
        x, y, z = centre
        pts = np.array([(x - half, y, z + half * 0.7), (x + half, y, z + half * 0.7),
                        (x + half, y, z - half * 0.7), (x - half, y, z - half * 0.7)])
        self.mob.points = pts[: len(self.mob.points)]
        self.mob.set_opacity(opacity)


# ── the scene ────────────────────────────────────────────────────────────────────────────
def film(scene, beats: tuple[str, ...], tail: float = 0.0):
    """A scene speaks its beats; the director moves the world at every frame."""
    from cameras import camera_rig
    from director import Director

    T0 = CLOCK.b(beats[0])
    span = (T0 - 0.2, T0 + sum(CLOCK.dur[b] for b in beats) + 3.0 + tail)
    rig = camera_rig()
    director = Director(scene, rig, span)
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.bloom, cam.ambient_occlusion = X["cam"]["bloom"], X["cam"]["ssao"]
    v = rig.at(T0)
    scene.set_camera_orientation(phi=v["phi"] * m.DEGREES, theta=v["theta"] * m.DEGREES, zoom=v["zoom"],
                                 focal_distance=v["focal"])
    driver = m.VectorizedPoint()
    scene.add(driver, cam.frame)
    director.update(T0)
    driver.add_updater(lambda mob: director.update(T0 + scene.time))
    for beat in beats:
        scene.beat(beat)
    if tail:
        scene.wait(tail)
    scene.save_state(T=T0 + scene.time)
