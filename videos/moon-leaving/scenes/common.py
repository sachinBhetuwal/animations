"""moon-leaving shared scene parts: the camera (Cam), animation helpers, the beach world (with a
time-driven sea), the hook's inner solar system, and the space world with the water envelope.

Moved from the approved hook preview (board/motion.py, Gate C 2026-11-29): Cam, scaler/pulse,
solar(), the beach's sea_now. Scenes import this; world.py has the props.
"""

from __future__ import annotations

import numpy as np

import world as W  # (scenes/ is not the video root: kit.short.configure put the video folder on sys.path)
import manimgx as m
from kit import three
from sunlook import EXTENT, sun_texture

NP = W.NP
B, S, MS = W.B, W.S, W.MS
Q = W.LOOK.q
DEG = np.pi / 180


def smooth(t):
    return t * t * (3 - 2 * t)


def ease_out(t):
    return 1 - (1 - t) ** 3


def ease_in(t):
    return t ** 3


def blank():
    return m.Dot().set_opacity(0)


def at(f, run_time):
    """An animation that calls f(alpha) every frame."""
    return m.UpdateFromAlphaFunc(blank(), lambda _, a: f(a), run_time=run_time)


def once(f):
    """A zero-length action (runs f once when its span starts)."""
    done = {}

    def g(a):
        if not done:
            done["x"] = True
            f()

    return at(g, 1 / 30)


def later(delay, anim):
    return m.Succession(m.Wait(delay), anim) if delay > 0 else anim


# ── camera ──────────────────────────────────────────────────────────────────────────────
class Cam:
    """Camera as eye/target/zoom, moved by interpolation (the look-at point is pinned at screen
    centre). Every move starts from where the camera really is (self.cur), so overlapping moves
    don't fight."""

    def __init__(self, scene, eye, target, zoom):
        self.s = scene
        self.tgt = np.asarray(target, float).copy()
        self.pose = (np.asarray(eye, float), np.asarray(target, float), float(zoom))
        self.apply(*self.pose)
        three.pin_to_screen(scene, lambda: self.tgt, (0.0, 0.0))

    def apply(self, eye, target, zoom):
        eye, target = np.asarray(eye, float), np.asarray(target, float)
        d = eye - target
        fd = float(np.linalg.norm(d)); d = d / fd
        cam = self.s.camera
        cam.phi_tracker.set_value(float(np.arccos(np.clip(d[2], -1, 1))))
        th = float(np.arctan2(d[1], d[0]))
        cur = cam.theta_tracker.get_value()
        cam.theta_tracker.set_value(th + 2 * np.pi * round((cur - th) / (2 * np.pi)))
        cam.zoom_tracker.set_value(zoom)
        cam.focal_distance_tracker.set_value(fd)
        self.tgt[:] = target
        self.s.camera.frame.move_to(target)  # now, not on the frame's next tick (a jump would lag a frame)
        self.cur = (eye.copy(), target.copy(), float(zoom))

    def to(self, eye, target, zoom, rate=smooth, run_time=None, at_half=None):
        start = {}
        end = (np.asarray(eye, float), np.asarray(target, float), float(zoom))
        fired = {}

        def f(_, a):
            if not start:
                start["p"] = self.cur
            e0, t0, z0 = start["p"]
            k = rate(a)
            self.apply(e0 + (end[0] - e0) * k, t0 + (end[1] - t0) * k, z0 * (end[2] / z0) ** k)  # zoom: geometric
            if at_half and a >= 0.5 and not fired:
                fired["x"] = True
                at_half()
            if a >= 1:
                self.pose = end

        kw = {"run_time": run_time} if run_time else {}
        return m.UpdateFromAlphaFunc(blank(), f, **kw)

    def move(self, eye, target, zoom):
        """For Timeline cues: fn(k) moving from wherever the camera is when the cue starts."""
        st = {}
        end = (np.asarray(eye, float), np.asarray(target, float), float(zoom))

        def f(k):
            if not st:
                st["p"] = self.cur
            e0, t0, z0 = st["p"]
            self.apply(e0 + (end[0] - e0) * k, t0 + (end[1] - t0) * k, z0 * (end[2] / z0) ** k)

        return f

    def path(self, fn, run_time, rate=smooth):
        """Free move: fn(k) -> (eye, target, zoom), k = rate(alpha)."""
        return at(lambda a: self.apply(*fn(rate(a))), run_time)

    def state(self):
        e, t, z = self.cur
        return {"eye": [float(v) for v in e], "target": [float(v) for v in t], "czoom": float(z)}


# Scene changes (user 2026-11-30: the fast zoom-throughs made them dizzy): a slight push in, a
# clean cut, and a slow settle on the new shot. No whips, no re-aiming across the cut.
def lean(C, by=1.12):
    """Cue fn: a slight push toward the cut (zoom only)."""
    st = {}

    def f(k):
        if not st:
            st["p"] = C.cur
        e, t, z = st["p"]
        C.apply(e, t, z * by ** k)

    return f


def settle(C, pose, start):
    """Cue fn after a cut: ease from `start` x the pose's zoom onto the pose."""
    e, t, z = pose
    return lambda k: C.apply(e, t, z * start ** (1 - k))


def cam_from(scene, st):
    return Cam(scene, st["eye"], st["target"], st["czoom"])


def scaler(get, center, curve, run_time):
    """Scales a body (looked up when the animation runs) along curve(alpha) -> factor."""
    st = {"s": 1.0}

    def f_(_, a):
        mob = get()
        k = curve(a)
        mob.scale(k / st["s"], about_point=np.asarray(center, float))
        st["s"] = k

    return m.UpdateFromAlphaFunc(blank(), f_, run_time=run_time)


def pulse(peak, settle=1.0):
    return lambda a: 1 + (peak - 1) * smooth(a / 0.35) if a < 0.35 else \
        settle + (peak - settle) * (1 - smooth((a - 0.35) / 0.65))


def fade(mob, a0, a1, run_time, rate=smooth):
    """Opacity tween for meshes (set_opacity on the whole group)."""
    return at(lambda a: mob.set_opacity(a0 + (a1 - a0) * rate(a)), run_time)


# ── beach world (1 unit = 1 m; +y out to sea) ─────────────────────────────────────────────
BEACH_EYE0 = np.array([0.0, -3.4, 0.6])  # frame 0
BEACH_TGT0 = np.array([0.0, 6.0, 0.95])


class Beach:
    """Frame 0's beach: Moon key spotlight, sky, headland, sand, sheen, pebbles, the Moon, and a
    sea rebuilt every frame from `self.wave(tt)` (tt = seconds since build)."""

    def __init__(self, scene, eye=BEACH_EYE0, moon_dist=None, sea_n=(560, 480)):
        self.s = scene
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = B["exposure"], B["bloom"], B["ssao"]
        d = W.unit(B["moon_dir"])
        self.d = d
        self.key_i = B["key_i"] * 120 ** 2
        self.key = m.SpotLight(np.asarray(BEACH_EYE0) + d * 120, toward=np.asarray(BEACH_EYE0) + np.array([0, 4, 0]),
                               color=B["key"], intensity=self.key_i, radius=2000, angle=35 * DEG, softness=0.4)
        self.amb = m.AmbientLight(color=B["fill"], intensity=B["env"])
        self.moon, self.mc = W.beach_moon(dist=moon_dist)
        self.statics = [NP.sky_dome(450, gain=0.5), W.headland(), W.sand(), W.wet_sheen(), W.pebbles(eye), self.moon]
        self.t0 = scene.time
        self.n = sea_n
        # swash events: (time, height, width) bumps of surge; breakers: start times of a white front
        self.surges: list[tuple[float, float, float]] = []
        self.breakers: list[float] = []
        self.sea = m.always_redraw(self.sea_now)
        self.parts = [self.key, self.amb, *self.statics, self.sea]
        scene.add(*self.parts)

    def tt(self):
        return self.s.time - self.t0

    def sea_now(self):
        tt = self.tt()
        surge = sum(h * np.exp(-((tt - c) / w) ** 2) for c, h, w in self.surges)
        brk = None
        for b0 in self.breakers:
            if b0 - 0.05 <= tt < b0 + 3.8:
                brk = -14.0 + 11.0 * max(0.0, tt - b0)
        return W.sea(tt, n=self.n, surge=surge, breaker=brk)

    def remove(self):
        self.s.remove(*self.parts)


# ── the hook's inner solar system (stylised sizes ~30x, distances squashed; ecliptic z = 0) ──
def planet(center, r, kind, sun=(0.0, 0.0, 0.0)):
    """A self-lit planet (lambert toward the Sun baked in)."""
    D, UV, F = NP.sphere_grid(48, 96)
    n = W._noise3(D[:, 0], D[:, 1], D[:, 2], 0.4, 5)
    if kind == "mars":
        c = np.array([0.78, 0.38, 0.20]) * (0.82 + 0.18 * n[:, None])
    elif kind == "mercury":
        c = np.array([0.62, 0.58, 0.55]) * (0.75 + 0.25 * n[:, None])
    elif kind == "venus":
        c = np.array([0.95, 0.84, 0.60]) * (0.9 + 0.1 * n[:, None])
    else:
        z = D[:, 2]
        band = 0.5 + 0.5 * np.sin(z * 13 + 0.25 * W._noise3(D[:, 0], D[:, 1], z, 0.2, 9))
        c = np.array([0.90, 0.82, 0.68]) * (1 - 0.6 * band[:, None]) + np.array([0.62, 0.36, 0.20]) * 0.6 * band[:, None]
        spot = np.exp(-(((D[:, 2] + 0.35) / 0.08) ** 2 + ((D[:, 0] + 0.2) / 0.16) ** 2 + ((D[:, 1] + 0.9) / 0.4) ** 2))
        c = c * (1 - spot[:, None]) + np.array([0.75, 0.30, 0.18]) * spot[:, None]
    lam = np.clip(D @ W.unit(np.asarray(sun) - np.asarray(center)), 0, 1) ** 0.8 * 0.95 + 0.06
    c = c * lam[:, None] * 1.35
    return NP.mesh(np.asarray(center) + D * r, F, colors=np.concatenate([np.clip(c, 0, 1), np.ones((len(D), 1))], 1),
                   lit=False)


ORB = {"mercury": (3.0, 160.0, 0.15), "venus": (4.6, 30.0, 0.28), "earth": (7.0, 0.0, 0.42),
       "mars": (9.6, 72.0, 0.24), "jup": (14.0, 52.0, 1.05)}  # orbit radius, angle (deg), body radius


def orb_pos(name):
    rr, a, _ = ORB[name]
    return rr * np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0.0])


EARTH = orb_pos("earth")
MOON_S = EARTH + 1.2 * W.unit(np.array([0.95, 0.12, 0.0])) + np.array([0, 0, 0.15])
OVER = (np.array([-6.2, -15.3, 23.0]), np.array([3.5, 1.5, 0.0]), 0.6)
NEAR = (EARTH + np.array([-2.3, -3.0, 2.0]), EARTH + np.array([0.65, 0.2, 0.1]), 2.2)


def glow_texture(rgb=(1.0, 0.93, 0.80), n=256):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.hypot(x, y)
    a = np.clip(1 - r, 0, 1) ** 2.0
    c = np.stack([rgb[0] + 0 * r, rgb[1] + 0 * r, rgb[2] + 0 * r, np.clip(a, 0, 1)], -1)
    o = (c * 255).astype(np.uint8)
    o.setflags(write=False)
    return o


def solar(scene):
    """The hook's solar system (no orbit rings, no pull lines: user 2026-11-29). Returns its parts."""
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = S["exposure"], S["bloom"], S["ssao"]
    sun_l = m.PointLight(np.array([0.0, 0.0, 0.0]), color=S["sun_color"], intensity=S["sun_i"] * 49, radius=400,
                         shadows=False)
    env = m.EnvironmentLight(intensity=0.05)
    stars = NP.star_dome(220)
    view = W.unit(OVER[0])
    glow = NP.sprite(-view * 0.2, 8.0, glow_texture((1.0, 0.58, 0.16)), view, opacity=0.55)
    face = NP.sprite(np.zeros(3), 2 * 1.25 * EXTENT, sun_texture(0.0), view)
    sun = m.Group(glow, face)
    bodies = {k: planet(orb_pos(k), ORB[k][2], k) for k in ("mercury", "venus", "mars", "jup")}
    earth = W.earth_body(R=ORB["earth"][2], spin=-60).shift(EARTH)
    face = W.unit(-MOON_S)
    up = W.unit(np.cross(face, W.unit(OVER[0] - MOON_S)))  # the pole on the limb from both views
    moon = NP.moon(radius=0.12, center=MOON_S, relief=1.0, n=(64, 128), face=face, up=up)
    parts = [env, sun_l, stars, sun, *bodies.values(), earth, moon]
    scene.add(*parts)
    return {"sun": sun, "bodies": bodies, "earth": earth, "moon": moon, "parts": parts}


# ── word-timed cues ─────────────────────────────────────────────────────────────────────
def _norm(w):
    return "".join(ch for ch in w.lower() if ch.isalnum() or ch == "'")


class Timeline:
    """Actions timed to the words of a beat (the cached take's own word times), run by an
    updater, so a cue can hang on any word, not only on a [span].

        tl = Timeline(self)
        tl.cue("B02.1", "Fire", 0.6, fn)        # fn(k), k = rate(alpha), from 'Fire' for 0.6 s
        tl.cue("B02.1", "time", 0.0, fn, dt=-0.1)  # one-shot fn(1.0) 0.1 s before 'time'
        self.beat("B02.1", hold=0)              # tl.start() is called by tl.beat()
    """

    def __init__(self, scene):
        self.s = scene
        self.events = []  # [t_abs, dur, fn, rate, done]
        self.pending = {}  # beat -> [(word, nth, dur, fn, rate, dt)]
        self.ticker = blank()
        self.ticker.add_updater(lambda _m: self.tick())
        scene.add(self.ticker)

    def words(self, beat_id):
        sc = self.s
        b = sc.script.beats[beat_id]
        sp = sc.speech(b.text, b.voice(sc.base_voice))
        return [(_norm(w.text), float(w.start), float(w.end)) for w in sp.words]

    def when(self, beat_id, word, nth=1, end=False):
        n = 0
        key = _norm(word)
        for w, a, e in self.words(beat_id):
            if w == key:
                n += 1
                if n == nth:
                    return e if end else a
        raise KeyError(f"{beat_id}: word {word!r} #{nth} not found")

    def cue(self, beat_id, word, dur, fn, rate=smooth, dt=0.0, nth=1, end=False):
        t = (self.when(beat_id, word, nth, end) if isinstance(word, str) else float(word)) + dt
        self.pending.setdefault(beat_id, []).append((t, dur, fn, rate))

    def beat(self, beat_id, *anims, hold=None):
        t0 = self.s.time
        for t, dur, fn, rate in self.pending.pop(beat_id, []):
            self.events.append([t0 + t, dur, fn, rate, False])
        self.events.sort(key=lambda e: e[0])
        return self.s.beat(beat_id, *anims, hold=hold)

    def after(self, dt, dur, fn, rate=smooth):
        """A cue `dt` seconds from now (for holds after a beat)."""
        self.events.append([self.s.time + dt, dur, fn, rate, False])

    def tick(self):
        t = self.s.time
        for e in self.events:
            if e[4] or t < e[0]:
                continue
            a = 1.0 if e[1] <= 0 else min(1.0, (t - e[0]) / e[1])
            e[2](e[3](a))
            if a >= 1.0:
                e[4] = True


# ── space world (Earth R 1.6 at the origin, Moon on the x-z orbit at 8.8; stylised) ──────────
class Space:
    """newton-moon's space: Sun spot key, fill, stars, Earth (spin settable), the Moon."""

    def __init__(self, scene, moon_phi=35.0, water_world=False, spin=0.0, target=(0, 0, 3.0), add=True):
        self.s = scene
        self.parts = []
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure = S["exposure"]
        cam.bloom, cam.ambient_occlusion = S["bloom"], S["ssao"]
        sun = W.unit(np.array([-0.9, -0.55, 0.25]))
        self.sun_dir = sun
        target = np.asarray(target, float)
        dist = 40.0
        self.key = m.SpotLight(target + sun * dist, toward=target, color=S["sun_color"],
                               intensity=S["sun_i"] * dist ** 2, radius=10 * dist, angle=14 * DEG, softness=0.3,
                               shadows=False)
        self.lights = [m.EnvironmentLight(intensity=0.05), self.key,
                       m.SunLight(np.array([0.6, -0.5, -0.3]), color=S["fill_color"], intensity=S["fill_i"], shadows=False)]
        self.stars = NP.star_dome(220)
        self.phi = moon_phi
        self.moon, self.mc = W.space_moon(moon_phi)
        self.spin = spin
        self.water_world = water_world
        self.earth = W.earth_body(spin=spin, water_world=water_world)
        self.parts = [*self.lights, self.stars, self.earth, self.moon]
        if add:
            scene.add(*self.parts)

    def set_moon(self, phi=None, dist=None, extra=(0, 0, 0)):
        phi = self.phi if phi is None else phi
        c = W.moon_pos(phi, dist) + np.asarray(extra, float)
        self.moon.shift(c - self.moon.get_center())
        self.mc = c
        return c

    def remove(self):
        self.s.remove(*self.parts)


# ── the tide: the clear water envelope (user pick), with separate near / far heap heights ────
def tide(axis, near=None, far=None, R=None, n=(120, 240), shift=(0, 0, 0)):
    """W.water_envelope with its two heaps set apart: `near` toward axis, `far` away from it
    (fractions of R; None = the look's bulge)."""
    R = R or S["R"]
    b0 = S["bulge"]
    bn = b0 if near is None else near
    bf = b0 if far is None else far
    D, UV, F = NP.sphere_grid(*n)
    c = D @ W.unit(axis)
    r = R * 1.03 + R * (bn * np.clip(c, 0, 1) ** 2.6 + bf * np.clip(-c, 0, 1) ** 2.6)
    bmax = max(b0, 1e-6)
    heap = np.clip((r - R * 1.03) / (bmax * R), 0, 1)
    col = np.tile([0.30, 0.62, 1.0], (len(D), 1))
    a = (0.30 * np.clip((heap - 0.08) / 0.92, 0, 1) ** 0.6)[:, None]
    return NP.mesh(D * r[:, None] + np.asarray(shift, float), F, colors=np.concatenate([col, a], 1), material="satin",
                   roughness=0.06, reflectance=0.85)


class Swap:
    """A mobject slot rebuilt on demand (set(mob) removes the old one)."""

    def __init__(self, scene, mob=None):
        self.s, self.m = scene, None
        if mob is not None:
            self.set(mob)

    def set(self, mob):
        if self.m is not None:
            self.s.remove(self.m)
        self.m = mob
        if mob is not None:
            self.s.add(mob)
