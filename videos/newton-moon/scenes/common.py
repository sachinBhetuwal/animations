"""Shared machinery for the newton-moon scenes.

Every scene is driven by ONE timeline updater (`Driver`): camera keyframes (`Cam`), object poses
(`Prop`), fades and per-frame rebuilds are functions of the scene clock, keyed to the cached
Sadaltager word times (`Beats`, known before a beat plays). Beats then play with no span
animations (`Beats.play`), so captions and voice come from kit.short as usual.

Worlds: `Orchard` (moonlit orchard, 1 u = 1 m) and `Space` (stylised Earth/Moon), built from the
realistic asset kit props.py and lit as the Gate C round-5 stills (board/heroes.py). Paths are
dotted lines (P.dotted), measures dimension lines (P.dim_line), arrows a dotted shaft plus a cone
head (`dot_arrow`): no glowing tubes (decisions 2026-11-23).
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

import manimgx as m
import numpy as np
from manimgx.rendering.feed import rotation

import props as P
from kit import layout
from look import LOOK

VDIR = Path(__file__).resolve().parents[1]
ROOT = VDIR.parents[1]
X = LOOK.extra
O, S = X["orchard"], X["space"]
Q = LOOK.q
DEG = np.pi / 180
CORE = np.array(layout.STAGE_CORE.center[:2], float)
PROFILE = os.environ.get("VID_PROFILE", "review")

# ── never spend a Gemini request from a scene: the voice is cached (decisions: Gate D) ──
from kit import gemini_voice as _G  # noqa: E402


def _no_request(self, *a, **k):
    raise RuntimeError("newton-moon scene asked Gemini for audio: voice cache miss (did the VO text change?)")


_G.GeminiVoice._pcm = _no_request


def _holds():
    out, cur = {}, None
    for line in (VDIR / "script" / "script.md").read_text(encoding="utf-8").splitlines():
        if mt := re.match(r"###\s+(B\d\d\.\d+)", line):
            cur = mt.group(1)
        elif cur and (mt := re.match(r"NOTE:\s*HOLD\s+([\d.]+)", line.strip())):
            out[cur] = float(mt.group(1))
    return out


HOLDS = _holds()


# ── easing ───────────────────────────────────────────────────────────────────────────────
def clamp(x, a=0.0, b=1.0):
    return min(max(float(x), a), b)


def lin(x):
    return x


def smooth(x):
    return x * x * (3 - 2 * x)


def in_quad(x):
    return x * x


def in_cubic(x):
    return x ** 3


def out_quad(x):
    return 1 - (1 - x) ** 2


def out_cubic(x):
    return 1 - (1 - x) ** 3


def out_quart(x):
    return 1 - (1 - x) ** 4


def io_cubic(x):
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def io_sine(x):
    return 0.5 - 0.5 * np.cos(np.pi * x)


def out_back(k=1.7):
    c3 = k + 1

    def f(x):
        return 1 + c3 * (x - 1) ** 3 + k * (x - 1) ** 2
    return f


def ramp(t, a, d, e=io_cubic):
    """0 before a, 1 after a + d, eased between."""
    if d <= 0:
        return float(t >= a)
    return e(clamp((t - a) / d))


def bump(t, a, up, down, e=smooth):
    """0 -> 1 over [a, a+up], back to 0 over the next `down` seconds."""
    if t < a:
        return 0.0
    if t < a + up:
        return e((t - a) / up) if up > 0 else 1.0
    return 1 - e(clamp((t - a - up) / down)) if down > 0 else 0.0


def lerp(a, b, k):
    return a + (b - a) * k


def rgb(h):
    return P.rgb3(h)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot(axis, ang):
    """Rotation matrix about `axis` by `ang` radians (right hand)."""
    return m.rotation_matrix(ang, axis) if ang else np.eye(3)


# ── beats with known word times ──────────────────────────────────────────────────────────
class Beats:
    """Word times of a scene's beats before they play: absolute scene times, from the voice
    cache, laid end to end with each beat's hold (script NOTE: HOLD, else the default)."""

    def __init__(self, scene, ids, start=None, holds=None):
        t = scene.time if start is None else start
        self.ids, self.t0, self.t1, self.words, self.hold = list(ids), {}, {}, {}, {}
        holds = holds or {}
        for b in ids:
            beat = scene.script.beats[b]
            sp = scene.speech(beat.text, beat.voice(scene.base_voice))
            self.t0[b] = t
            self.words[b] = [(w.text, t + w.start, t + w.end) for w in sp.words]
            self.t1[b] = t + sp.duration
            self.hold[b] = holds.get(b, HOLDS.get(b, scene.hold))
            t += sp.duration + self.hold[b]
        self.end = t

    def w(self, b, word, n=0, end=False):
        """Start (or end) time of the n-th occurrence of `word` in beat b."""
        key = re.sub(r"[^\w']", "", word.lower())
        hits = [x for x in self.words[b] if re.sub(r"[^\w']", "", x[0].lower()) == key]
        if len(hits) <= n:
            raise KeyError(f"{b}: no word {word!r} #{n}: {[x[0] for x in self.words[b]]}")
        return hits[n][2 if end else 1]

    def play(self, scene, b):
        scene.beat(b, hold=self.hold[b])


# ── the timeline driver ──────────────────────────────────────────────────────────────────
class Driver:
    """One updater that calls every track f(t) with the scene time, in order."""

    def __init__(self, scene):
        self.scene, self.fns = scene, []
        self.mob = m.Mobject()
        self.mob.add_updater(lambda _: self.tick())
        scene.add(self.mob)

    def __call__(self, fn):
        self.fns.append(fn)
        return fn

    def tick(self, t=None):
        t = self.scene.time if t is None else t
        for f in self.fns:
            f(t)


def _ev(x, t):
    return x(t) if callable(x) else x


class Cam:
    """Keyframed camera. Values: phi, theta (deg), zoom, fd, pin (world point), scr (screen
    point the pin is drawn at), dist (camera -> pin distance; default = fd, i.e. the pin lies on
    the look-at plane, exactly like kit.three.pin_to_screen). Moves per key are sequential
    eased blends from the value at their start (zoom blends in log). `eye` holds the camera at
    a world position and aims it so `pin` lands on `scr` (re-aim + zoom pushes)."""

    KEYS = ("phi", "theta", "zoom", "fd", "pin", "scr", "dist")

    def __init__(self, scene, phi, theta, zoom, fd, pin, scr, dist=None):
        self.scene = scene
        self.init = dict(phi=phi, theta=theta, zoom=zoom, fd=fd, pin=pin, scr=scr, dist=dist)
        self.moves = {k: [] for k in self.KEYS}
        self.shakes = []
        self.last = None
        scene.add(scene.camera.frame)

    def to(self, t, dur, ease=io_cubic, **kv):
        for k, v in kv.items():
            self.moves[k].append((t, dur, ease, v))
            self.moves[k].sort(key=lambda x: x[0])
        return self

    def shake(self, t, amp, hz=8.0, decay=0.3):
        self.shakes.append((t, amp, hz, decay))

    def val(self, k, T):
        v = _ev(self.init[k], T)
        for t0, d, e, tgt in self.moves[k]:
            if T < t0:
                break
            kk = e(clamp((T - t0) / d)) if d > 0 else 1.0
            tv = _ev(tgt, T)
            if k == "dist":
                v = self.val("fd", T) if v is None else v
                tv = self.val("fd", T) if tv is None else tv
            if k == "zoom":
                v = float(np.exp(lerp(np.log(v), np.log(tv), kk)))
            else:
                v = lerp(np.asarray(v, float), np.asarray(tv, float), kk)
        if k == "dist" and v is None:
            v = self.val("fd", T)
        return v

    def state(self, T):
        s = {k: self.val(k, T) for k in self.KEYS}
        s["pin"] = np.asarray(s["pin"], float)
        scr = self._shake(T, s["scr"])
        s["scr"] = scr
        phi, theta = float(s["phi"]) * DEG, float(s["theta"]) * DEG
        r = rotation(phi, theta, 0.0)
        zoom, f, D = float(s["zoom"]), float(s["fd"]), float(s["dist"])
        q01 = scr * D / (f * zoom)
        center = s["pin"] - (q01[0] * r[0] + q01[1] * r[1] + (f - D) * r[2])
        s["center"], s["r"] = center, r
        return s

    def _shake(self, T, scr):
        scr = np.asarray(scr, float)[:2].copy()
        for t0, a, hz, dec in self.shakes:
            if T >= t0:
                e = a * np.exp(-(T - t0) / dec)
                scr += e * np.array([0.35 * np.sin(2 * np.pi * hz * 0.83 * (T - t0) + 1.0), np.sin(2 * np.pi * hz * (T - t0))])
        return scr

    @staticmethod
    def _aim(C, P, scr, zoom, f, guess):
        """phi, theta (deg) so that P seen from C lands at scr."""
        a, b = scr[0] / (zoom * f), scr[1] / (zoom * f)
        x = np.array(guess, float)

        def res(x):
            r = rotation(x[0] * DEG, x[1] * DEG, 0)
            v = P - C
            d = -(r[2] @ v)
            return np.array([(r[0] @ v) / d - a, (r[1] @ v) / d - b])

        for _ in range(8):
            f0 = res(x)
            if np.abs(f0).max() < 1e-9:
                break
            J = np.zeros((2, 2))
            for i in range(2):
                dx = np.zeros(2); dx[i] = 1e-4
                J[:, i] = (res(x + dx) - f0) / 1e-4
            x = x - np.linalg.solve(J, f0)
        return float(x[0]), float(x[1])

    def apply(self, T):
        s = self.state(T)
        cam = self.scene.camera
        cam.phi_tracker.set_value(float(s["phi"]) * DEG)
        cam.theta_tracker.set_value(float(s["theta"]) * DEG)
        cam.zoom_tracker.set_value(float(s["zoom"]))
        cam.focal_distance_tracker.set_value(float(s["fd"]))
        cam.frame.move_to(s["center"])
        self.last = s
        return s

    def project(self, P, s=None):
        """Screen (x, y) of world point P with the camera state s (default: the last applied)."""
        s = s or self.last
        q = s["r"] @ (np.asarray(P, float) - s["center"])
        f = float(s["fd"])
        return float(s["zoom"]) * q[:2] * f / (f - q[2])

    def eye_pos(self, s=None):
        s = s or self.last
        return s["center"] + float(s["fd"]) * s["r"][2]

    def save(self, T):
        s = self.state(T)
        return dict(cam_phi=float(s["phi"]), cam_theta=float(s["theta"]), cam_zoom=float(s["zoom"]),
                    cam_fd=float(s["fd"]), cam_pin=[float(v) for v in s["pin"]], cam_scr=[float(v) for v in s["scr"]],
                    cam_dist=float(s["dist"]))


def slerp(a, b, k):
    a, b = unit(a), unit(b)
    w = np.arccos(np.clip(a @ b, -1, 1))
    if w < 1e-6:
        return b
    return unit((np.sin((1 - k) * w) * a + np.sin(k * w) * b) / np.sin(w))


class EyeCam(Cam):
    """Keyframed camera by eye position: eye (world point, lerp), look (a world point or a
    callable; the aim DIRECTION slerps from the eye, so near and far targets blend evenly),
    scr (where the look point is drawn), zoom (log), fd (lens: projection scale = zoom * fd /
    depth). No roll. Use for the orchard (cranes, re-aim pushes, the Moon 150 m away)."""

    KEYS = ("eye", "look", "scr", "zoom", "fd")

    def __init__(self, scene, eye, look, scr, zoom, fd):
        self.scene = scene
        self.init = dict(eye=eye, look=look, scr=scr, zoom=zoom, fd=fd)
        self.moves = {k: [] for k in self.KEYS}
        self.shakes = []
        self.last = None
        self._guess = None
        scene.add(scene.camera.frame)

    @classmethod
    def from_pin(cls, scene, phi, theta, zoom, fd, pin, scr):
        """The EyeCam equal to a pin-mode camera (board/lookdev numbers)."""
        r = rotation(phi * DEG, theta * DEG, 0)
        scr = np.asarray(scr, float)[:2]
        center = np.asarray(pin, float) - (scr[0] * r[0] + scr[1] * r[1]) / zoom
        return cls(scene, center + fd * r[2], np.asarray(pin, float), scr, zoom, fd)

    @staticmethod
    def pin_eye(phi, theta, zoom, fd, pin, scr):
        r = rotation(phi * DEG, theta * DEG, 0)
        scr = np.asarray(scr, float)[:2]
        return np.asarray(pin, float) - (scr[0] * r[0] + scr[1] * r[1]) / zoom + fd * r[2]

    def val(self, k, T):
        v = _ev(self.init[k], T)
        for t0, d, e, tgt in self.moves[k]:
            if T < t0:
                break
            kk = e(clamp((T - t0) / d)) if d > 0 else 1.0
            tv = _ev(tgt, T)
            if k == "zoom":
                v = float(np.exp(lerp(np.log(v), np.log(tv), kk)))
            else:
                v = lerp(np.asarray(v, float), np.asarray(tv, float), kk)
        return v

    def aim(self, T, E):
        u = unit(np.asarray(_ev(self.init["look"], T), float) - E)
        for t0, d, e, tgt in self.moves["look"]:
            if T < t0:
                break
            kk = e(clamp((T - t0) / d)) if d > 0 else 1.0
            u = slerp(u, np.asarray(_ev(tgt, T), float) - E, kk)
        return u

    def state(self, T):
        E = np.asarray(self.val("eye", T), float)
        u = self.aim(T, E)
        scr = self._shake(T, self.val("scr", T))
        zoom, f = float(self.val("zoom", T)), float(self.val("fd", T))
        g = (np.degrees(np.arccos(np.clip(-u[2], -1, 1))), np.degrees(np.arctan2(-u[1], -u[0])))
        phi, theta = self._aim(E, E + u * 10.0, scr, zoom, f, g)
        r = rotation(phi * DEG, theta * DEG, 0)
        return dict(eye=E, u=u, scr=scr, zoom=zoom, fd=f, phi=phi, theta=theta, r=r, center=E - f * r[2],
                    pin=E + u * 10.0, dist=10.0)

    def save(self, T):
        s = self.state(T)
        return dict(eye=[float(v) for v in s["eye"]], look=[float(v) for v in s["eye"] + s["u"] * 20.0],
                    scr=[float(v) for v in s["scr"]], zoom=float(s["zoom"]), fd=float(s["fd"]),
                    cam_phi=float(s["phi"]), cam_theta=float(s["theta"]))


def eyecam_from_state(scene, st):
    return EyeCam(scene, np.array(st["eye"]), np.array(st["look"]), np.array(st["scr"]), st["zoom"], st["fd"])


def cam_from_state(scene, st):
    return Cam(scene, st["cam_phi"], st["cam_theta"], st["cam_zoom"], st["cam_fd"], np.array(st["cam_pin"]),
               np.array(st["cam_scr"]), st.get("cam_dist"))


def look_setup(scene, world):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = world["exposure"]
    cam.bloom = world["bloom"]
    cam.ambient_occlusion = world["ssao"]


# ── moving / fading built meshes ─────────────────────────────────────────────────────────
class Prop:
    """A built mobject moved and faded from its built state each frame: pose(off, R, about, S)
    and alpha(k, tint, amt, gain). Cheap when nothing changed."""

    def __init__(self, mob):
        self.mob = mob
        fam = [f for f in mob.get_family() if len(getattr(f, "points", [])) > 0]
        self.fam = fam
        self.base = [f.points.copy() for f in fam]
        self.fills = [np.array(f.paint.fill, float).copy() if getattr(f.paint, "fill", None) is not None else None for f in fam]
        self._pk = None
        self._ak = None

    def pose(self, off=(0, 0, 0), R=None, about=(0, 0, 0), S=None):
        key = (tuple(np.round(np.asarray(off, float), 7)), None if R is None else tuple(np.round(np.asarray(R).ravel(), 7)),
               tuple(np.round(np.asarray(about, float), 5)), None if S is None else tuple(np.round(np.atleast_1d(S), 6)))
        if key == self._pk:
            return
        self._pk = key
        about, off = np.asarray(about, float), np.asarray(off, float)
        for f, b in zip(self.fam, self.base):
            p = b - about
            if S is not None:
                p = p * np.asarray(S, float)
            if R is not None:
                p = p @ np.asarray(R, float).T
            f.points = p + about + off

    def alpha(self, k=1.0, tint=None, amt=0.0, gain=1.0):
        key = (round(float(k), 4), None if tint is None else tuple(np.round(tint, 3)), round(float(amt), 4), round(float(gain), 4))
        if key == self._ak:
            return
        self._ak = key
        for f, c0 in zip(self.fam, self.fills):
            if c0 is None or c0.ndim != 2:
                continue
            c = c0.copy()
            if tint is not None and amt:
                c[:, :3] = c[:, :3] * (1 - amt) + np.asarray(tint, float)[:3] * amt
            if gain != 1.0:
                c[:, :3] = np.clip(c[:, :3] * gain, 0, 1)
            c[:, 3] = c[:, 3] * k
            f.paint = f.paint.but(fill=c)

    def hide(self):
        self.alpha(0.0)


class Live(m.Group):
    """A holder whose content is rebuilt by a function only when its key changes."""

    def __init__(self):
        super().__init__()
        self._key = object()
        # built content by key, never freed: freeing GPU meshes mid-render crashed 1080p and 720p
        # finals in S01 ("Buffer with 'nv12 readback' label has been destroyed"); reuse cuts rebuilds too
        self._built = {}

    def show(self, key, build):
        if key == self._key:
            return
        self._key = key
        self.remove(*self.submobjects)
        if key is not None:
            got = self._built.get(key)
            if got is None:
                got = build()
                got = [] if got is None else list(got if isinstance(got, (list, tuple)) else [got])
                self._built[key] = got
            if got:
                self.add(*got)


def polyline_part(P, k):
    """The first fraction k (by arc length) of polyline P."""
    P = np.asarray(P, float)
    if k >= 1:
        return P
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    L = s[-1] * max(k, 1e-4)
    j = int(np.searchsorted(s, L))
    j = max(1, min(j, len(P) - 1))
    a = (L - s[j - 1]) / max(seg[j - 1], 1e-12)
    return np.vstack([P[:j], P[j - 1] + (P[j] - P[j - 1]) * a])


def polyline_span(P, k0, k1):
    """Fraction k0..k1 of a polyline by arc length."""
    P = np.asarray(P, float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    ss = np.linspace(s[-1] * clamp(k0), s[-1] * clamp(k1), 40)
    return np.stack([np.interp(ss, s, P[:, i]) for i in range(3)], 1)


# ── abstract marks: dots, dimension lines, arrows (Gate C round 5) ────────────────────────
# sizes: ~7 px dots ~20 px apart at 1080 wide. Space (1 u ~ 120-135 px): r 0.03, gap 0.16.
DOT_SPACE = dict(r=0.03, gap=0.16)


def dot_size(dist, zoom=1.0, fd=None):
    """(r, gap) in world units for dots seen at `dist` m from the eye with EyeCam zoom/fd, so
    they keep ~7 px / ~20 px at 1080 wide (projection scale = zoom * fd / dist frame units)."""
    fd = 11.0 if fd is None else fd
    upx = layout.FRAME_W / 1080  # frame units per px at 1080 wide
    s = zoom * fd / dist  # frame units per world unit
    return 3.5 * upx / s, 20 * upx / s


def dotted_part(pts, k, r, color, gap, opacity=1.0, start=0.0):
    """The first fraction k (by arc length) of a dotted path: dots appear in order, fixed spacing."""
    pts = np.asarray(pts, float)
    L = float(np.linalg.norm(np.diff(pts, axis=0), axis=1).sum())
    return P.dotted(pts, r, color, gap, start=start, upto=L * clamp(k) + 1e-6, opacity=opacity)


def dots_sized(C, radii, color, opacity=1.0):
    """Flat-colour dots of per-dot radius (one mesh)."""
    C = np.asarray(C, float).reshape(-1, 3)
    if not len(C):
        return m.Group()
    D, UV, F = P.sphere_grid(8, 14)
    V = (C[:, None, :] + D[None] * np.asarray(radii, float)[:, None, None]).reshape(-1, 3)
    FF = (F[None] + (np.arange(len(C)) * len(D))[:, None, None]).reshape(-1, 3)
    mob = P.mesh(V, FF, colors=np.r_[rgb(color), 1.0], lit=False)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


def far_line_dots(a, d, length, r0, gap0, grow):
    """Dots from a along unit d up to `length`, spacing and size growing with the distance s
    from a by (1 + s / grow): a long line seen from near its start keeps an even look."""
    s, out, rr = 0.0, [], []
    while s <= length:
        f = 1 + s / grow
        out.append(a + d * s)
        rr.append(r0 * f)
        s += gap0 * f
    return np.array(out).reshape(-1, 3), np.array(rr)


def fade(mob, k):
    """Set a mobject family's opacity (textured meshes too), only when it changes."""
    k = round(float(k), 3)
    if getattr(mob, "_fade_k", None) != k:
        mob._fade_k = k
        mob.set_opacity(k)


def dot_arrow(a, b, color, r, gap, head_len, head_r, opacity=1.0):
    """A dotted shaft a -> (b - head) plus a small solid cone head ending at b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = float(np.linalg.norm(d))
    if L < 1e-6:
        return m.Group()
    hl = min(head_len, L * 0.6)
    g = m.Group(P.cone_head(b, d, hl, head_r, color, opacity=opacity))
    if L - hl > gap * 0.5:
        g.add(P.dotted(np.array([a, b - unit(d) * (hl + gap * 0.4)]), r, color, gap, opacity=opacity))
    return g


# ── lettering (2D, pinned in frame) ──────────────────────────────────────────────────────
def letter(text, color, size=52):
    L = X["lettering"]
    t = m.Text(text, font=L["font"], weight=m.BOLD, font_size=size, color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


def letter_alpha(t, k):
    t.set_fill(opacity=k)
    t.set_stroke(opacity=X["lettering"]["halo_opacity"] * k, background=True)


def pin2d(scene, *mobs):
    scene.add_fixed_in_frame_mobjects(*mobs)
    # keep the caption on top of everything pinned later
    if getattr(scene, "_caption", None) is not None:
        scene.remove(scene._caption)
        scene.add_fixed_in_frame_mobjects(scene._caption)


# ── the orchard ──────────────────────────────────────────────────────────────────────────
def dirn(az, el):
    a, e = az * DEG, el * DEG
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


MOON_DIR = dirn(101, 43)  # the orchard Moon (HeroS01), 400 m out, radius 14 (an unlit photo)
MOON_DIST, MOON_R = 400.0, 14.0
MOON_DRIFT = 0.03  # deg/s along the sky (azimuth): alive, but the S02 apple-Moon line stays put
KEY_DIR = dirn(8, 30)  # moonlight key (HeroS01): a SpotLight 60 m out (a SunLight's shadow map takes the dome)
HOUSE = dict(center=(-11.0, 15.0, 0.0), yaw=0.35)
TREE_SEED = 3
APPLE_R = 0.048
SLOWMO = 0.12  # the hook's apple is still falling, mid-frame, on 'apple falls' (lands during the crane)
G = 9.81
HERO_EYE = np.array([0.9, -6.6, 1.35])  # HeroS01 camera = the loop frame
HERO_LOOK = np.array([0.2, 0.0, 2.85])
HERO_ZOOM = 1.4
HERO_SCR = np.array([0.0, 0.1])
EYE_FD = 11.0  # EyeCam lens constant (projection scale = zoom * fd / depth)

# the hero limb (HeroS01): reaches from the canopy toward the camera; HA hangs under LIMB[21]
_s = np.linspace(0, 1, 30)[:, None]
_a, _b = np.array([0.3, -1.2, 2.45]), np.array([1.45, -4.85, 1.95])
LIMB = _a + (_b - _a) * _s + np.array([0, 0, 0.12]) * np.sin(np.pi * _s)
STEM_TOP = LIMB[21]
STEM_END = STEM_TOP - np.array([0, 0, 0.06])
HERO_APPLE = STEM_END - np.array([0, 0, APPLE_R * 0.55])  # HA hanging (centre)
L0 = np.array([HERO_APPLE[0], HERO_APPLE[1], APPLE_R * 0.9])  # where it lands
HA_DROP = HERO_APPLE[2] - L0[2]
HA_FALL_T = np.sqrt(2 * HA_DROP / G)
SNAP_LEAD = np.sqrt(2 * 0.013 / G) / SLOWMO  # video seconds after the snap at the loop frame (1.3 cm)
CAM_TOWARD_HA = unit(np.r_[(HERO_EYE - HERO_APPLE)[:2], 0.0])
# HeroS02 in the scene: from below, the apple hangs in front of the Moon (eye on the apple-Moon line)
E_HERO2 = HERO_APPLE - MOON_DIR * 2.6 + np.array([0, 0, 0.25])
TA = np.array([1.6, -2.2, 0.09 * 0.9])  # the S04 test apple (5 m drop, as S04Left), R 0.09 there
WINDFALLS = [np.array([x, y, APPLE_R * 0.85]) for x, y in ((-0.8, -2.6), (1.6, -1.1), (-1.5, -0.4), (0.2, -4.2))]
# S05's apple: falls from the limb tip on 'The apple falls' and lies here (so it is in the grass at S01's frame 0)
W5 = np.array([LIMB[28][0], LIMB[28][1] - 0.05, APPLE_R * 0.85])
WINDFALLS.append(W5)


def hills(Xg, Yg):
    return 2.4 * np.clip((Yg - 22) / 30, 0, 1) ** 1.3 * (0.6 + 0.4 * np.sin(Xg * 0.07 + 1))


def moon_center(az_off=0.0):
    return rot([0, 0, 1], az_off * DEG) @ (MOON_DIR * MOON_DIST)


def apple(R, c, n=(72, 128), rough=0.45, refl=0.4):
    return P.apple(R, c, n=n, roughness=rough, reflectance=refl)


class Orchard:
    """The moonlit orchard as board/heroes.py builds it (HeroS01 rig): sky dome, ground with
    hills, grass around the camera ground, the hero tree with a fuller canopy, the hero limb and
    the hero apple HA (its own object), windfalls, the farmhouse with two lit windows, far rows,
    the Moon photo 400 m out. Lights: night ambient, moonlight key spot, warm rim."""

    def __init__(self, scene, house=True, rows=True, grass_c=(0.5, -4.5), grass_size=(16, 14),
                 grass_eye=HERO_EYE, near_cut=0.6, grass_h=(0.05, 0.18),  # one cut for every scene: the
                 # blade layout depends on it (props.grass RNG), so S05's last frame = S01's frame 0 (loop)
                 clear=((L0[0], L0[1], 0.16), (W5[0], W5[1], 0.11)), az_off=0.0, add=True,
                 exposure=1.4, bloom=0.05):
        self.scene = scene
        cam = scene.camera
        # SSAO off in the orchard: it threw green bloom fireflies in the far tree rows (S02 7.5 s, S05 7.7 s:
        # 713/389 px at 0.8, still 775/283 at 0.4, 0-3 at 0); the hero frame changes by 0.6/255 without it
        cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", exposure, bloom, 0.0
        look = HERO_LOOK
        self.lights_ = [m.AmbientLight(color="#6F86C0", intensity=0.22),
                        m.SpotLight(look + KEY_DIR * 60, toward=look, color=O["key"], intensity=2.0 * 3600,
                                    radius=3000, angle=40 * DEG, softness=0.5),
                        m.SunLight(dirn(60, 25), color=O["rim"], intensity=0.25, shadows=False)]
        self.key = self.lights_[1]
        self.sky = P.sky_dome(450)
        self.ground = P.ground(size=(120.0, 120.0), tile=2.5, hills=hills)
        e = np.asarray(grass_eye, float)
        self.grass = P.grass(center=(*grass_c, 0), size=grass_size, n=220000, falloff=(e[:2], 6, 15), h=grass_h,
                             keep=lambda Qp: (np.hypot(Qp[:, 0], Qp[:, 1]) > 0.3)
                             & (np.hypot(Qp[:, 0] - e[0], Qp[:, 1] - e[1]) > near_cut)
                             & np.all([np.hypot(Qp[:, 0] - cx, Qp[:, 1] - cy) > cr for cx, cy, cr in clear] or [True], axis=0))
        self.tree = P.AppleTree(root=(0, 0, 0), seed=TREE_SEED, leaf_L=0.14).mobject()
        rng = np.random.default_rng(9)
        V, F, U = P.tube_blocks(LIMB, lambda t: 0.03 - 0.022 * t, 14, 0.12)
        bark = P.bark_texture(0.0)
        limb = m.Group(P.mesh(V, F, uvs=U, texture=bark, material="matte", roughness=0.95, reflectance=0.04))
        anch = LIMB[rng.integers(4, 29, 160)] + rng.normal(0, 0.06, (160, 3))
        outs = P.unit(rng.normal(0, 1, (160, 3)) + [0, 0, 0.6])
        # keep the HeroS02 sightline (eye -> apple -> Moon) clear: leaves only frame the disc
        v = anch - E_HERO2
        ang = np.degrees(np.arccos(np.clip((v / np.linalg.norm(v, axis=1, keepdims=True)) @ MOON_DIR, -1, 1)))
        keep = ang > 9.0
        limb.add(P.leaves_textured(anch[keep], outs[keep], L=0.10, rng=rng, nu=5, nv=10))
        V, F, U = P.tube_blocks(np.array([STEM_TOP, STEM_END]), lambda t: 0.003 + 0 * t, 8, 0.1)
        limb.add(P.mesh(V, F, uvs=U, texture=bark, material="matte", roughness=0.9, reflectance=0.04))
        self.limb = limb
        self.ha = apple(APPLE_R, HERO_APPLE)
        rr = np.random.default_rng(2)
        self.windfalls = m.Group()
        for p in WINDFALLS:
            a = apple(APPLE_R * rr.uniform(0.85, 1.1), p, n=(40, 64))
            a.rotate(rr.uniform(0.5, 2.0), axis=P.unit(rr.normal(0, 1, 3)), about_point=p)
            self.windfalls.add(a)
        self.ta = apple(0.09, TA)  # S04's test apple (hidden unless a scene shows it)
        self.house = m.Group()
        self.windows = []
        if house:
            h = P.Farmhouse(**HOUSE)
            self.house.add(h.mobject())
            for p in h.window_points()[:2]:
                self.windows.append(m.PointLight(p, color="#FFB874", intensity=2.0, radius=10))
        self.rows = m.Group()
        if rows:
            rg = np.random.default_rng(11)
            for row, y in enumerate([12.0, 19.0, 26.0, 33.0]):
                for x in np.arange(-28, 29, 7.0) + (row % 2) * 3.5:
                    if abs(x) < 4 and y < 14:
                        continue
                    if np.hypot(x - HOUSE["center"][0], y - HOUSE["center"][1]) < 9:
                        continue
                    pos = np.array([x + rg.normal(0, 0.6), y + rg.normal(0, 0.6), 0.0])
                    pos[2] = hills(pos[0], pos[1])
                    seed, scale = int(rg.integers(1e6)), rg.uniform(0.8, 1.05)
                    if np.hypot(pos[0] - 6.85, pos[1] - 26.47) < 1.0:
                        continue  # this far tree throws a bloom firefly (board FireflyHunt); the row has a gap
                    if np.hypot(pos[0] - 7.0, pos[1] - 12.0) < 1.5:
                        seed += 1  # this one threw a green bloom firefly in S02's gag shot; re-grown leaves
                    far = P.AppleTree(root=pos, seed=seed, max_level=2, leaves_per_spur=10,
                                      leaf_L=0.22, n_apples=0, scale=scale)
                    far.haze = float(np.clip((y - 8) / 45, 0, 0.6))
                    self.rows.add(far.mobject(apples=False))
        self.moon = P.moon(MOON_R, MOON_DIR * MOON_DIST, face=-MOON_DIR, lit=False, gain=1.45)
        self.P = dict(ha=Prop(self.ha), moon=Prop(self.moon), ta=Prop(self.ta))
        self._az = None
        self.live(0.0, az_off)
        if add:
            self.add()

    def lights(self):
        return self.lights_ + self.windows

    def mobs(self):
        return [self.sky, self.ground, self.grass, self.rows, self.house, self.tree, self.limb, self.windfalls,
                self.moon, self.ha]  # self.ta: added by the scene that shows it (S04)

    def add(self):
        self.scene.add(*self.lights(), *self.mobs())

    def remove(self):
        self.scene.remove(*self.lights(), *self.mobs())

    def live(self, t, az_off=0.0, **_):
        """The Moon drifts along the sky (azimuth)."""
        az = round(float(az_off), 4)
        if az != self._az:
            self._az = az
            self.P["moon"].pose(R=rot([0, 0, 1], az * DEG))


def apple_fall_z(tau):
    """Height fallen after physical time tau (s) from rest."""
    return 0.5 * G * tau ** 2


# ── space ────────────────────────────────────────────────────────────────────────────────
MOUNT_H = 0.6
CANNON_S = 0.12
SUMMIT = P.summit(h=MOUNT_H)


def moon_pos(a_deg, r=None):
    r = S["moon_dist"] if r is None else r
    a = a_deg * DEG
    return np.array([np.cos(a) * r, 0.0, np.sin(a) * r])


def view_dir(phi, theta):
    p, t = phi * DEG, theta * DEG
    return np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])


class Space:
    """Stylised space as the round-5 stills: star dome, the Sun as a spot light, earthshine fill,
    the textured Earth (globe 1 deg/s, clouds faster), a soft atmosphere glow turned to the
    camera each frame, the Moon (tidally locked: the near side faces the Earth), Newton's
    mountain and cannon (optional)."""

    def __init__(self, scene, stars=True, star_r=220.0, mountain=True, add=True, exposure=1.25, bloom=0.04,
                 light_target=(0.0, 0.0, 0.0), light_dist=40.0, light_angle=12.0):
        self.scene = scene
        cam = scene.camera
        cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = "agx", exposure, bloom, 0.5
        sun = P.unit(np.array(S["sun"], float))
        tgt = np.asarray(light_target, float)
        self.lights_ = [m.EnvironmentLight(intensity=0.05),
                        m.SpotLight(tgt + sun * light_dist, toward=tgt, color=S["sun_color"],
                                    intensity=S["sun_i"] * light_dist ** 2, radius=10 * light_dist,
                                    angle=light_angle * DEG, softness=0.3),
                        m.SunLight(np.array(S["fill"], float), color=S["fill_color"], intensity=S["fill_i"], shadows=False)]
        self.stars = P.star_dome(star_r) if stars else m.Group()
        e = P.earth(lon0=-15)
        self.globe, self.clouds = e[0], e[1]
        self.atmo = Live()
        self.moon = P.moon(S["moon_r"], np.zeros(3), relief=6.0, face=(-1, 0, 0), n=(128, 256))
        self.mountain = P.mountain(h=MOUNT_H, snow_r=-0.4) if mountain else m.Group()
        if mountain:
            self.gun, self.muzzle, self.gun_dir = P.cannon(origin=SUMMIT - [0, 0, 0.004], scale=CANNON_S)
        else:
            self.gun, self.muzzle, self.gun_dir = m.Group(), SUMMIT + [0.2, 0, 0.1], np.array([1.0, 0, 0])
        self.P = dict(globe=Prop(self.globe), clouds=Prop(self.clouds), moon=Prop(self.moon),
                      mountain=Prop(self.mountain), gun=Prop(self.gun))
        self.moon_at_angle(90.0)
        if add:
            self.add()

    def lights(self):
        return self.lights_

    def mobs(self):
        return [self.stars, self.globe, self.clouds, self.atmo, self.mountain, self.gun, self.moon]

    def add(self):
        self.scene.add(*self.lights(), *self.mobs())

    def remove(self):
        self.scene.remove(*self.lights(), *self.mobs())

    def live(self, t, cam: Cam, earth_k=1.0, atmo_k=1.0, spin=True):
        if spin:
            self.P["globe"].pose(R=rot([0, 0, 1], 1.0 * DEG * t))
            self.P["clouds"].pose(R=rot([0, 0, 1], 3.0 * DEG * t))
        s = cam.last
        if s is not None:
            d = unit(cam.eye_pos(s))
            key = None if atmo_k <= 0.01 else (tuple(np.round(d, 2)), round(atmo_k, 2))
            self.atmo.show(key, lambda: P.atmosphere((0, 0, 0), S["R"], d, opacity=atmo_k))

    def moon_at(self, p):
        """Moon centre at p, near side toward the Earth."""
        p = np.asarray(p, float)
        a = np.arctan2(p[2], p[0])
        R = rot([0, 1, 0], -a)  # built with the near side along -x; turn it to face the Earth
        self.P["moon"].pose(off=p, R=R)

    def moon_at_angle(self, a_deg, r=None):
        self.moon_at(moon_pos(a_deg, r))


# ── previous clip's last frame (for seamless hand-offs through an overlay) ────────────────
def last_frame(clip_stem: str):
    """The last frame of build/<profile>/<clip_stem>.mp4 as an RGBA uint8 array, or None."""
    mp4 = VDIR / "build" / PROFILE / f"{clip_stem}.mp4"
    if not mp4.exists():
        return None
    from kit import ffmpeg

    out = VDIR / "build" / "cache" / f"last_{clip_stem}_{PROFILE}.png"
    if not out.exists() or out.stat().st_mtime < mp4.stat().st_mtime:
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-sseof", "-0.25", "-i", str(mp4), "-update", "1", "-frames:v", "100",
                        str(out)], check=True)
    from PIL import Image

    a = np.array(Image.open(out).convert("RGBA"))
    a.flags.writeable = False
    return a


def full_image(arr):
    img = m.ImageMobject(arr)
    img.height = layout.FRAME_H
    img.move_to(m.ORIGIN)
    return img
