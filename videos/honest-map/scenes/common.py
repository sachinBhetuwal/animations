"""Shared set, objects and timing for the honest-map scenes (Build, after Gates C + D).

Everything the scenes show is built here from world.py (geometry, textures) and the approved
look (look.py, board/lookdev.py hero stills). Three ideas carry the build:

1. ONE Earth mesh. `Earth` layers (the globe/map, its highlights, the paper tube) are textured
   lon/lat grids whose vertices follow one shared `Morph` (kind a → kind b at s). Flat maps
   tip up into a wall, roll into the tube, and the tube pushes in onto the sphere: the reverse
   of the projection the video explains. Nothing is ever rescaled (the camera moves).
2. A cue `Director`. Every change is a tween on the scene clock, scheduled at the start of a
   word of the real voice (`Beat.w("word")`), so motion lands on the word without the
   one-animation-per-[span] limits of `say()`. The director's updater runs first each frame:
   trackers → morph → camera frame → lamp, then everything that reads them.
3. A pinned camera. World point `pin` is drawn at screen point `screen` (trackers), so the
   camera can crane/orbit/dolly while the subject stays in STAGE_CORE.

Each scene saves its end state (camera + pin + morph + lamp) and the next starts from it.
"""

from __future__ import annotations

import re
from pathlib import Path

import manimgx as m
import numpy as np

import world as W
from kit import captions, layout
from kit.three import camera_basis
from look import LOOK

X, Q = LOOK.extra, LOOK.q
DEG = np.pi / 180
CORE = np.asarray(layout.STAGE_CORE.center, float)
R = W.R
MEDIA = W.MEDIA
CREAM = "#E9EEF5"


# ── easing ───────────────────────────────────────────────────────────────────────────────
def linear(a):
    return a


def smooth(a):  # smootherstep
    return a * a * a * (a * (a * 6 - 15) + 10)


def sine(a):
    return 0.5 - 0.5 * np.cos(np.pi * a)


def out_cubic(a):
    return 1 - (1 - a) ** 3


def out_expo(a):
    return 1.0 if a >= 1 else 1 - 2 ** (-10 * a)


def out_back(a, k=1.70158):
    a = a - 1
    return 1 + (k + 1) * a ** 3 + k * a ** 2


def bump(a):  # 0 → 1 → 0
    return np.sin(np.pi * a)


# ── the cue director ─────────────────────────────────────────────────────────────────────
class Director:
    """Tweens on the scene clock. `val(tracker, v, t0, dur)` eases a tracker from wherever it
    is at t0 to v; `fn(t0, dur, f)` calls f(eased alpha); `at(t0, f)` calls f() once."""

    def __init__(self, scene):
        self.scene = scene
        self.tw: list[list] = []  # [t0, dur, f, ease, started, done, start_hook]
        self.after: list = []  # per-frame hooks after the tweens (morph, camera, lamp, labels)
        self.mob = m.VectorizedPoint()
        self.mob.add_updater(lambda mob, dt: self.tick())
        scene.add(self.mob)

    def fn(self, t0, dur, f, ease=smooth, start=None):
        self.tw.append([float(t0), float(dur), f, ease, False, False, start])
        self.tw.sort(key=lambda e: e[0])

    def at(self, t0, f):
        self.fn(t0, 0.0, lambda a: f() if a >= 1 else None, linear)

    def val(self, tracker, v, t0, dur, ease=smooth):
        box = {}

        def start():
            box["a"] = tracker.get_value()

        self.fn(t0, dur, lambda a: tracker.set_value(box["a"] + (v - box["a"]) * a), ease, start)

    def tick(self):
        t = self.scene.time
        for e in self.tw:
            if e[5] or t + 1e-9 < e[0]:
                continue
            if not e[4]:
                e[4] = True
                if e[6]:
                    e[6]()
            a = 1.0 if e[1] <= 0 else min(max((t - e[0]) / e[1], 0.0), 1.0)
            e[2](e[3](a) if e[1] > 0 else a)
            if a >= 1:
                e[5] = True
        for h in self.after:
            h()


class Beat:
    """Word times of a beat as the scene will speak it (same cached speech as kit's beat())."""

    def __init__(self, scene, beat_id):
        b = scene.script.beats[beat_id]
        self.speech = scene.speech(b.text, b.voice(scene.base_voice))
        self.t0 = scene.time
        self.words = [(re.sub(r"[^\w]", "", w.text.lower()), self.t0 + w.start, self.t0 + w.end) for w in self.speech.words]
        self.end = self.t0 + self.speech.duration
        self.hold = scene.hold if b.hold is None else b.hold  # silence after the beat

    def _find(self, q, k):
        qs = [re.sub(r"[^\w]", "", x.lower()) for x in q.split()]
        hits = [i for i in range(len(self.words)) if [w[0] for w in self.words[i:i + len(qs)]] == qs]
        if not hits:
            raise KeyError(f"word {q!r} not in {[w[0] for w in self.words]}")
        return hits[k], len(qs)

    def w(self, q, k=0):
        """Start time of the k-th occurrence of word(s) q."""
        return self.words[self._find(q, k)[0]][1]

    def we(self, q, k=0):
        """End time of the k-th occurrence of word(s) q."""
        i, n = self._find(q, k)
        return self.words[i + n - 1][2]


# ── the stage: camera, pin, lights, room, desk ───────────────────────────────────────────
class Stage:
    def __init__(self, scene, st: dict):
        self.scene = scene
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure = X["exposure"]
        cam.bloom = X["bloom"]
        cam.ambient_occlusion = X["ssao"]
        scene.set_camera_orientation(phi=st["phi"], theta=st["theta"], zoom=st["zoom"],
                                     focal_distance=st["focal_distance"])
        self.d = Director(scene)
        T = m.ValueTracker
        self.phi, self.theta = cam.phi_tracker, cam.theta_tracker
        self.zoom, self.focal = cam.zoom_tracker, cam.focal_distance_tracker
        self.pin = [T(v) for v in st["pin"]]
        self.scr = [T(v) for v in st["screen"]]
        self.lamp_to = [T(v) for v in st.get("lamp_to", X["lamp_to"])]
        self.lamp_i = T(st.get("lamp_i", X["lamp_i"]))
        self.fill_i = T(st.get("fill_i", 0.0))
        self.drift = st.get("drift", 0.0)  # rad/s on theta while on
        self.spot = m.SpotLight(location=np.array(X["lamp_pos"], float), toward=np.array(X["lamp_to"], float),
                                color=X["room"]["lamp"], intensity=X["lamp_i"], radius=X["lamp_range"],
                                angle=X["lamp_angle"] * DEG, softness=X["lamp_soft"], shadows=True)
        self.fill = m.SunLight(np.array([0, -1.0, 0.3]), color="#CFE0FF", intensity=0.0, shadows=False)
        scene.add(m.EnvironmentLight(intensity=X["env"]),
                  m.SunLight(np.array(X["key"], float), color=X["key_color"], intensity=X["key_i"], shadows=False),
                  m.SunLight(np.array(X["rim"], float), color=X["rim_color"], intensity=X["rim_i"], shadows=False),
                  self.spot, self.fill)
        scene.add(W.room_dome(X["room"]), W.desk(X["room"]))
        self.morphs: list[Morph] = []
        self._last_t = scene.time
        self.d.after.append(self._frame)

    # camera
    def P(self):
        return np.array([t.get_value() for t in self.pin])

    def S(self):
        return np.array([t.get_value() for t in self.scr] + [0.0])

    def _frame(self):
        t = self.scene.time
        dt, self._last_t = t - self._last_t, t
        if self.drift and dt > 0:
            self.theta.increment_value(self.drift * dt)
        for mo in self.morphs:
            mo.update()
        z = self.zoom.get_value()
        right, up = camera_basis(self.phi.get_value(), self.theta.get_value())
        s = self.S()
        self.scene.camera.frame.move_to(self.P() - (s[0] * right + s[1] * up) / z)
        self.spot.toward = np.array([v.get_value() for v in self.lamp_to])
        self.spot.intensity = self.lamp_i.get_value()
        self.fill.intensity = self.fill_i.get_value()
        if self.fill.intensity > 0:  # from camera-right, toward the subject
            phi, th = self.phi.get_value(), self.theta.get_value()
            fwd = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
            self.fill.move_to(0.7 * fwd + 0.6 * right + 0.5 * up)

    def cam(self, t0, dur, ease=sine, phi=None, theta=None, zoom=None, focal=None, pin=None, screen=None):
        """A camera move as tweens (degrees for angles; theta takes the short way)."""
        d = self.d
        if phi is not None:
            d.val(self.phi, phi * DEG, t0, dur, ease)
        if theta is not None:
            box = {}

            def start():
                cur = self.theta.get_value()
                box["a"] = cur
                box["b"] = theta * DEG + 2 * np.pi * round((cur - theta * DEG) / (2 * np.pi))

            d.fn(t0, dur, lambda a: self.theta.set_value(box["a"] + (box["b"] - box["a"]) * a), ease, start)
        if zoom is not None:
            d.val(self.zoom, zoom, t0, dur, ease)
        if focal is not None:
            d.val(self.focal, focal, t0, dur, ease)
        if pin is not None:
            for tr, v in zip(self.pin, pin):
                d.val(tr, float(v), t0, dur, ease)
        if screen is not None:
            for tr, v in zip(self.scr, screen[:2]):
                d.val(tr, float(v), t0, dur, ease)

    def lamp(self, t0, dur, to=None, intensity=None, fill=None):
        if to is not None:
            for tr, v in zip(self.lamp_to, to):
                self.d.val(tr, float(v), t0, dur)
        if intensity is not None:
            self.d.val(self.lamp_i, intensity, t0, dur)
        if fill is not None:
            self.d.val(self.fill_i, fill, t0, dur)

    def at(self, p):
        """Screen point (pinned 2D layer) of world point p, now."""
        return W.screen_point(self.scene, p, self.P(), self.S())

    def state(self, **extra):
        out = dict(pin=list(self.P()), screen=list(self.S()[:2]), lamp_to=[v.get_value() for v in self.lamp_to],
                   lamp_i=self.lamp_i.get_value(), fill_i=self.fill_i.get_value(), drift=self.drift)
        out.update(extra)
        return out


def desk_pt(kind, lon, lat, lift=0.0):
    """A flat map's point on the desk (map origin at the desk's (0, 0))."""
    return W.on_desk(W.FLAT[kind](lon, lat), (0.0, 0.0), W.MAP_LIFT + lift)


# ── the morph: one state for every Earth layer ───────────────────────────────────────────
FLATS = ("mercator", "lambert", "equal_earth")
WALL_C = np.array([0.0, -R, 0.0])  # the unrolled tube standing at the globe's front
FLAT_C = np.array([0.0, 0.0, W.DESK_Z + W.MAP_LIFT])


def _flat_xy(kind, lon, lat):
    return W.FLAT[kind](lon, lat)


def _tip(xu, yv, b, lift, centre):
    """A sheet (u, v) tipped about x by b (0 flat on the desk, 1 standing wall)."""
    beta = b * np.pi / 2
    up = np.array([0.0, np.cos(beta), np.sin(beta)])
    nrm = np.array([0.0, -np.sin(beta), np.cos(beta)])
    P = centre[None] + xu[:, None] * np.array([1.0, 0, 0]) + yv[:, None] * up[None] + lift * nrm[None]
    P[:, 2] = np.maximum(P[:, 2], W.DESK_Z + W.MAP_LIFT * 0.5 + lift)  # paper can't sink into the desk
    return P


def _roll(xu, zv, t, lift):
    """The wall rolled toward the tube: t 0 = tube, 1 = flat wall (front-tangent roll)."""
    if t >= 0.999:
        return np.stack([xu, np.full_like(xu, -R - lift), zv], -1)
    rho = R / (1 - t)
    a = xu / rho
    return np.stack([rho * np.sin(a) + lift * np.sin(a), -R + rho * (1 - np.cos(a)) - lift * np.cos(a), zv], -1)


def route(a, b, s, lon, lat, lift):
    """Vertex positions between kinds a and b at s ∈ [0, 1] (s already eased)."""
    if s <= 0:
        return W.positions(a, lon, lat, lift=lift)
    if s >= 1:
        return W.positions(b, lon, lat, lift=lift)
    if a in FLATS and b in FLATS or {a, b} == {"sphere", "tube"} or a == b:
        return (1 - s) * W.positions(a, lon, lat, lift=lift) + s * W.positions(b, lon, lat, lift=lift)
    if b in FLATS:  # run the reverse route
        return route(b, a, 1 - s, lon, lat, lift)
    # a is flat; b is tube or sphere
    k = (0.0, 0.42, 0.75) if b == "sphere" else (0.0, 0.42, 1.0)
    xF, yF = _flat_xy(a, lon, lat)
    xL, zL = R * W.lam(lon), R * np.sin(np.asarray(lat, float) * DEG)
    if s < k[1]:  # tip up into the wall, the drawing turning into Lambert's as it rises
        u = smooth(s / k[1])
        cen = (1 - u) * FLAT_C + u * WALL_C
        return _tip((1 - u) * xF + u * xL, (1 - u) * yF + u * zL, u, lift, cen)
    if s < k[2]:  # roll the wall into the tube
        u = smooth((s - k[1]) / (k[2] - k[1]))
        return _roll(xL, zL, 1 - u, lift)
    u = smooth((s - k[2]) / (1 - k[2]))  # push in from the tube onto the sphere
    return (1 - u) * W.tube(lon, lat, R + lift) + u * W.sphere(lon, lat, R + lift)


class Morph:
    """The shared morph state: kind a → kind b at s (a tracker, eased by the caller)."""

    def __init__(self, stage, a, b=None, s=0.0, off=(0.0, 0.0)):
        self.a, self.b = a, b or a
        self.s = m.ValueTracker(s)
        self.off = [m.ValueTracker(off[0]), m.ValueTracker(off[1])]  # desk shift (x, y) of every layer
        self.layers: list[Earth] = []
        self._key = None
        self.spin = m.ValueTracker(0.0)  # degrees about the globe's axis (sphere/tube only)
        self.bulge = m.ValueTracker(0.0)  # radial swell of the sphere above 40°N (a wobble)
        stage.morphs.append(self)

    def offset(self):
        return np.array([self.off[0].get_value(), self.off[1].get_value(), 0.0])

    def go(self, d: Director, b, t0, dur, ease=smooth):
        """Morph from the current kind to b over [t0, t0 + dur]."""
        def start():
            self.a = self.kind()
            self.b = b
            self.s.set_value(0.0)

        d.fn(t0, dur, lambda x: self.s.set_value(x), ease, start)

    def kind(self):
        return self.b if self.s.get_value() >= 0.5 else self.a

    def update(self, force=False):
        key = (self.a, self.b, round(self.s.get_value(), 6), round(self.off[0].get_value(), 5),
               round(self.off[1].get_value(), 5), round(self.spin.get_value(), 4), round(self.bulge.get_value(), 5))
        if key == self._key and not force:
            for L in self.layers:
                L.refresh()
            return
        self._key = key
        for L in self.layers:
            L.place(self.a, self.b, self.s.get_value())

    def state(self):
        return dict(morph_a=self.a, morph_b=self.b, morph_s=self.s.get_value())

    def xf(self, P, la, b, s):
        """Spin, bulge and desk offset on routed positions."""
        sp = self.spin.get_value() * DEG
        bu = self.bulge.get_value()
        if bu and b == "sphere" and s >= 0.999:
            P = P * (1 + bu * np.clip((np.asarray(la) - 40.0) / 30.0, 0, 1))[:, None]
        if sp:
            c, si = np.cos(sp), np.sin(sp)
            P = np.c_[c * P[:, 0] - si * P[:, 1], si * P[:, 0] + c * P[:, 1], P[:, 2]]
        return P + self.offset()


class Earth:
    """A textured lon/lat grid layer that rides the Morph (the globe/map, a highlight, the
    tube paper). Its opacity is a tracker (`op`)."""

    def __init__(self, morph: Morph, texture, step=1.0, lon_range=(-180.0, 180.0), lat_range=(-90.0, 90.0),
                 lit=True, material=None, lift=0.0, opacity=1.0, kinds=None):
        self.morph, self.lift, self.lit = morph, lift, lit
        self.kinds = kinds  # None: every kind; else the layer hides outside these kinds
        self.op = m.ValueTracker(opacity)
        self._op = None
        self.group = m.Group()
        self.chunks = []
        nla = int(round((lat_range[1] - lat_range[0]) / step)) + 1
        per = max(int(60000 // nla) - 1, 1)
        nlo = int(round((lon_range[1] - lon_range[0]) / step))
        for k0 in range(0, nlo, per):
            k1 = min(k0 + per, nlo)
            sub = (lon_range[0] + k0 * step, lon_range[0] + k1 * step)
            lo, la, F, uv = W.grid(sub, lat_range, step)
            V = W.positions(morph.a, lo, la, lift=lift)
            mob = m.MeshMobject(V, F, uvs=uv, texture=texture, shade_in_3d=lit)
            if lit and material is not None:
                mob.set_material(material)
            self.group.add(mob)
            self.chunks.append((mob, lo, la))
        morph.layers.append(self)
        self.place(morph.a, morph.b, morph.s.get_value())
        if opacity <= 0.0005:
            self.group.set_opacity(0.0)

    def place(self, a, b, s):
        for mob, lo, la in self.chunks:
            mob.points = self.morph.xf(route(a, b, s, lo, la, self.lift), la, b, s)
        self.refresh()

    def refresh(self):
        o = self.op.get_value()
        if o != self._op:
            self._op = o
            for mob, _, _ in self.chunks:
                mob.set_opacity(o)


def mat(name):
    return m.Material(**X["materials"][name])


def earth(morph, opacity=1.0):
    """The globe / flat map: hand-coloured world texture, varnished-globe material."""
    return Earth(morph, W.world_texture(X["globe_tex"]), material=mat("globe"), opacity=opacity)


REGIONS = {  # absolute (lon, lat) boxes around the highlight countries
    "greenland": ((-75.0, -10.0), (58.0, 84.0)),
    "africa": ((-20.0, 56.0), (-36.0, 38.0)),
    "alaska": ((-164.9, -129.0), (51.0, 72.0)),  # (west of LON0 - 180 = -165° is the map's far edge)
    "scandinavia": ((4.0, 32.0), (54.0, 72.0)),
}
PREDS = {
    "greenland": W.is_greenland,
    "africa": W.is_africa,
    "alaska": lambda p: p.get("ADM0_A3") == "USA",
    "scandinavia": lambda p: p.get("ADM0_A3") in ("NOR", "SWE", "FIN"),
}


def highlight(morph, name, color, glow=0.6, opacity=0.0, lift=0.006):
    (l0, l1), lat = REGIONS[name]
    tex = W.mask_texture(PREDS[name], color, name if name in ("africa", "greenland") else f"{name}_{color.strip('#')}", glow=glow)
    return Earth(morph, tex, step=0.5, lon_range=(l0 - W.LON0, l1 - W.LON0), lat_range=lat, lit=False,
                 lift=lift, opacity=opacity)


def paper(morph, opacity=0.0):
    """Lambert's paper: land carried onto translucent gold paper (unlit)."""
    return Earth(morph, W.land_texture(X["tube_tex"]), lit=False, lift=0.004, opacity=opacity)


def plain_paper(morph, opacity=0.0):
    """Blank translucent gold paper (before the land is projected onto it)."""
    tex = np.zeros((4, 4, 4), np.uint8)
    tex[..., :3] = (W._rgb(X["tube_tex"]["paper"]) * 255).astype(np.uint8)
    tex[..., 3] = int(255 * X["tube_tex"]["paper_alpha"] * 1.4)
    tex.flags.writeable = False
    return Earth(morph, tex, step=4.0, lit=False, lift=0.004, opacity=opacity)


def gold_patch(morph, lon, lat, size=6.0, opacity=0.0, lift=0.01):
    """A size° × size° gold square on the lon/lat grid (S05's equal-area patches)."""
    n = 32
    tex = np.zeros((n, n, 4), np.uint8)
    tex[...] = (*[int(255 * c) for c in W._rgb(Q("area"))], 200)
    tex[:3], tex[-3:], tex[:, :3], tex[:, -3:] = (255, 246, 200, 255), (255, 246, 200, 255), (255, 246, 200, 255), (255, 246, 200, 255)
    tex.flags.writeable = False
    h = size / 2
    e = Earth(morph, tex, step=0.5, lon_range=(lon - h - W.LON0, lon + h - W.LON0), lat_range=(lat - h, lat + h),
              lit=False, lift=lift, opacity=opacity)
    for mob, lo, la in e.chunks:  # the patch's own uvs: the whole tiny texture over the square
        mob.uvs = np.c_[(lo - (lon - h)) / size, (lat + h - la) / size]
    return e


def veil(morph, opacity=0.0):
    """A dark veil over a flat map (the rest steps back); hidden off the desk."""
    tex = np.zeros((4, 4, 4), np.uint8)
    tex[..., 3] = 255
    tex.flags.writeable = False
    return Earth(morph, tex, step=4.0, lit=False, lift=0.003, opacity=opacity)


def tube_rims(opacity=0.0):
    th = np.linspace(0, 2 * np.pi, 181)
    g = m.Group(*[W.glow_tube(np.c_[R * 1.004 * np.cos(th), R * 1.004 * np.sin(th), np.full_like(th, z)], Q("area"), 0.012)
                  for z in (-R, R)])
    return set_op(g, opacity)  # (design opacity 1 recorded first: fades scale from it)


def equator_ring(opacity=0.0):
    th = np.linspace(0, 2 * np.pi, 241)
    return set_op(W.glow_tube(np.c_[R * 1.006 * np.cos(th), R * 1.006 * np.sin(th), np.zeros_like(th)], Q("area"), 0.012), opacity)


def map_frame(kind, color, radius=0.014, lift=0.012):
    if kind == "equal_earth":
        la = np.linspace(-90, 90, 181)
        ring = np.r_[np.c_[np.full_like(la, W.LON0 + 180), la], np.c_[np.full_like(la, W.LON0 - 180), la[::-1]]]
    else:
        lat = (-W.MERC_LAT, W.MERC_LAT) if kind == "mercator" else (-90.0, 90.0)
        e, w_ = W.LON0 + 180, W.LON0 - 180
        ring = np.array([[w_, lat[0]], [e, lat[0]], [e, lat[1]], [w_, lat[1]]], float)
        ring = np.concatenate([np.linspace(ring[i], ring[(i + 1) % 4], 60, endpoint=False) for i in range(4)])
    return ring


def frame_tube(kind_a, kind_b, s, color, radius=0.014, lift=0.012, opacity=1.0, origin=(0.0, 0.0)):
    """A flat map's outer edge, morphing between two flat kinds (Lambert → Equal Earth)."""
    ra, rb = map_frame(kind_a, color), map_frame(kind_b, color)
    n = max(len(ra), len(rb))
    ra = ra[np.linspace(0, len(ra) - 1, n).astype(int)]
    rb = rb[np.linspace(0, len(rb) - 1, n).astype(int)]
    pa = W.on_desk(W.FLAT[kind_a](ra[:, 0], ra[:, 1]), origin, W.MAP_LIFT + lift)
    pb = W.on_desk(W.FLAT[kind_b](rb[:, 0], rb[:, 1]), origin, W.MAP_LIFT + lift)
    return W.glow_tube((1 - s) * pa + s * pb, color, radius, closed=True, opacity=opacity)


def coast_glow(kind, pred, color, radius=0.007, lift=0.009, min_pts=30):
    g = m.Group()
    for r in W.rings(pred, min_pts=min_pts):
        g.add(W.glow_tube(W.outline_points(r, kind, lift=lift), color, radius, closed=True))
    return g


def greenland_copy(kind, dst, lift=0.012, opacity=0.9, radius=0.008, edge="#E8FBFF", color=None):
    """True-size Greenland moved rigidly on the sphere to `dst`, then drawn through `kind`."""
    g = m.Group()
    for r in W.rings(W.is_greenland, min_pts=30):
        rr = W.rotate_to(r, W.GREENLAND_C, dst)
        pts = W.outline_points(rr, kind, lift=lift)
        g.add(W.flat_fill(pts, color or Q("greenland"), opacity))
        g.add(W.glow_tube(pts + [0, 0, 0.002], edge, radius, closed=True, opacity=min(1.0, opacity / 0.9)))
    return g


def set_op(mob, o):
    """Opacity as a factor on each part's own (design) opacities: m.set_opacity would fill
    unfilled lines and make the label halos solid."""
    for x in mob.get_family():
        if isinstance(x, m.ImageMobject):  # pictures fade by their own opacity, not a fill (portraits)
            x.set_opacity(o, family=False)
            continue
        base = getattr(x, "_hm_base", None)
        if base is None:
            try:
                base = (x.get_fill_opacity(), x.get_stroke_opacity(), x.get_stroke_opacity(background=True))
            except Exception:
                base = (1.0, 1.0, 1.0)
            x._hm_base = base
        try:
            x.set_fill(opacity=base[0] * o, family=False)
            x.set_stroke(opacity=base[1] * o, family=False)
            x.set_stroke(opacity=base[2] * o, background=True, family=False)
        except Exception:
            x.set_opacity(o, family=False)
    mob._hm_op = o
    return mob


def hide(*mobs):
    for mob in mobs:
        set_op(mob, 0.0)
    return mobs[0] if len(mobs) == 1 else mobs


def fade(d: Director, mob, to, t0, dur, start=None, ease=smooth):
    """Tween a mobject's opacity factor from `start` (or its current) to `to`."""
    box = {}

    def st():
        box["a"] = start if start is not None else getattr(mob, "_hm_op", 1.0)

    d.fn(t0, dur, lambda a: set_op(mob, box["a"] + (to - box["a"]) * a), ease, st)


def pulse(d: Director, mob, t0, dur, lo=None, hi=1.0):
    """Opacity bump: current → hi → back."""
    box = {}

    def st():
        box["a"] = getattr(mob, "_hm_op", 1.0) if lo is None else lo

    d.fn(t0, dur, lambda a: set_op(mob, box["a"] + (hi - box["a"]) * bump(a)), linear, st)


def pop(d: Director, mob, t0, dur=0.25, s0=1.5, ease=out_back):
    """Appear with a scale settle (s0 → 1) and a quick fade-in."""
    box = {"k": 1.0}

    def f(a):
        k = s0 + (1 - s0) * a
        mob.scale(k / box["k"])
        box["k"] = k
        set_op(mob, min(1.0, 3 * max(a, 0.0)) if a < 1 else 1.0)

    def st():
        box["k"] = 1.0

    d.fn(t0, dur, f, ease, st)


def move(d: Director, mob, target, t0, dur, ease=smooth, scale=None):
    """Move a mobject's centre to `target` (and scale it by `scale`) over [t0, t0 + dur]."""
    box = {}

    def st():
        box["c"] = mob.get_center().copy()
        box["k"] = 1.0

    def f(a):
        mob.move_to(box["c"] + (np.asarray(target, float) - box["c"]) * a)
        if scale is not None:
            k = 1 + (scale - 1) * a
            mob.scale(k / box["k"])
            box["k"] = k

    d.fn(t0, dur, f, ease, st)


def proj(p, phi, theta, zoom, F, pin, screen):
    """Screen point of world p for a camera state given in degrees (labels placed ahead of
    a camera move, for where the camera lands)."""
    ph, th = phi * DEG, theta * DEG
    right, up = camera_basis(ph, th)
    back = np.array([np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)])
    focus = np.asarray(pin, float) - (screen[0] * right + screen[1] * up) / zoom
    rel = np.asarray(p, float) - focus
    k = F / (F - float(np.dot(rel, back)))
    return np.array([k * zoom * np.dot(rel, right), k * zoom * np.dot(rel, up), 0.0])


class Grow:
    """Glowing lines/arrows that draw on: each item (points, colour, radius, arrow?) has a
    tracker g ∈ [0, 1] (drawn fraction) and the group an opacity tracker."""

    def __init__(self, scene, items, opacity=1.0):
        self.items = items
        self.g = [m.ValueTracker(0.0) for _ in items]
        self.op = m.ValueTracker(opacity)
        self.mob = m.always_redraw(self._draw)
        scene.add(self.mob)

    def _draw(self):
        out = m.Group()
        o = self.op.get_value()  # (no early return at 0: always_redraw can't shrink a group)
        for (pts, col, r, arrow), g in zip(self.items, self.g):
            gv = g.get_value()
            if gv <= 0.01:
                continue
            p = np.asarray(pts, float)
            if arrow:
                e = p[0] + (p[-1] - p[0]) * gv
                if np.linalg.norm(e - p[0]) > 1e-3:
                    out.add(W.glow_arrow(p[0], e, col, radius=r, head=min(arrow, np.linalg.norm(e - p[0]) * 0.6),
                                         head_r=arrow * 0.38, opacity=o))
            else:
                n = max(2, int(round(1 + gv * (len(p) - 1))))
                out.add(W.glow_tube(p[:n], col, r, opacity=o))
        return out

    def draw(self, d, t0, dur, stagger=0.0, idx=None, ease=sine):
        for j, k in enumerate(idx if idx is not None else range(len(self.items))):
            d.val(self.g[k], 1.0, t0 + j * stagger, dur, ease)


def double_arrow(p0, p1, color, radius=0.012, head=0.09):
    mid = (np.asarray(p0, float) + np.asarray(p1, float)) / 2
    return m.Group(W.glow_arrow(mid, p1, color, radius=radius, head=head, head_r=head * 0.4),
                   W.glow_arrow(mid, p0, color, radius=radius, head=head, head_r=head * 0.4))


# ── the orange peel (S02) ────────────────────────────────────────────────────────────────
PEEL_C = (-0.05, -2.45)
PEEL_RP = 0.95


def peel_mesh(t, stretch=0.0, dz=0.0, petals=8, res=(192, 32), smax=np.pi / 2):
    """world.peel_points with a 'stretch' that widens each petal to fill its wedge (closing the
    torn gaps = stretching the skin), and a drop height dz."""
    nu, nv = res
    nup = max(nu // petals, 2)
    w = 2 * np.pi / petals
    cx, cy = PEEL_C
    Rp = PEEL_RP
    Vs, Fs, Ss = [], [], []
    base = 0
    for p in range(petals):
        a = np.linspace(p * w, (p + 1) * w, nup + 1)
        s = np.linspace(1e-4, smax, nv + 1)
        A, S = np.meshgrid(a, s, indexing="ij")
        ak = (p + 0.5) * w
        dome = np.stack([cx + Rp * np.sin(S) * np.cos(A), cy + Rp * np.sin(S) * np.sin(A),
                         W.DESK_Z + Rp * (np.cos(S) - np.cos(smax))], -1)
        f = (1 - stretch) * np.sin(S) / S + stretch
        ang = ak + (A - ak) * f
        flat = np.stack([cx + Rp * S * np.cos(ang), cy + Rp * S * np.sin(ang), np.full_like(S, W.DESK_Z + 0.02)], -1)
        V = ((1 - t) * dome + t * flat).reshape(-1, 3)
        V[:, 2] += dz
        Vs.append(V)
        i = (np.arange(nup)[:, None] * (nv + 1) + np.arange(nv)[None, :]).ravel() + base
        Fs.append(np.concatenate([np.stack([i, i + nv + 1, i + nv + 2], 1), np.stack([i, i + nv + 2, i + 1], 1)]))
        Ss.append(S.ravel())
        base += (nup + 1) * (nv + 1)
    return np.concatenate(Vs), np.concatenate(Fs).astype(np.int64), np.concatenate(Ss)


def peel_colors(S):
    rng = np.random.default_rng(4)
    n = len(S)
    dimple = 0.86 + 0.14 * rng.random(n) ** 2  # pitted skin
    tip = np.clip((S - 1.35) / 0.25, 0, 1)  # torn tips show the pale pith
    base, pith = W._rgb("#F2780C"), W._rgb("#F6E7C8")
    col = base[None] * dimple[:, None] * (1 - tip[:, None]) + pith[None] * tip[:, None]
    return np.c_[np.clip(col, 0, 1), np.ones(n)]


def peel_point(t, stretch, s, a, dz=0.0, petals=8, lift=0.012):
    """One peel surface point (for the grid), petal by the angle a."""
    w = 2 * np.pi / petals
    p = np.floor(a / w)
    ak = (p + 0.5) * w
    cx, cy = PEEL_C
    Rp = PEEL_RP
    smax = np.pi / 2
    s = np.maximum(s, 1e-4)
    dome = np.stack([cx + Rp * np.sin(s) * np.cos(a), cy + Rp * np.sin(s) * np.sin(a),
                     W.DESK_Z + Rp * (np.cos(s) - np.cos(smax))], -1)
    f = (1 - stretch) * np.sin(s) / s + stretch
    ang = ak + (a - ak) * f
    flat = np.stack([cx + Rp * s * np.cos(ang), cy + Rp * s * np.sin(ang), np.full_like(s, W.DESK_Z + 0.02)], -1)
    P = (1 - t) * dome + t * flat
    P[..., 2] += dz + lift
    return P


# ── lettering (labels: never boxed) and 2D overlays ──────────────────────────────────────
def tag(text, color, size=34):
    """Cartographic lettering: Georgia Bold Italic in the quantity colour, soft dark halo."""
    L = X["lettering"]
    t = m.Text(text, font=L["font"], slant=m.ITALIC, weight=m.BOLD if L["bold"] else m.NORMAL,
               font_size=size * L["scale"], color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


def leader(label_mob, point, color, side=None):
    """A hairline from the label to what it names, ending in a small dot."""
    L = X["lettering"]
    p = np.asarray(point, float)
    d = p - label_mob.get_center()
    if side is None:
        side = (m.RIGHT if d[0] > 0 else m.LEFT) if abs(d[0]) > abs(d[1]) * 1.5 else (m.UP if d[1] > 0 else m.DOWN)
    start = label_mob.get_edge_center(side) + 0.08 * side
    line = m.Line(start, p, color=color, stroke_width=L["leader_px"], stroke_opacity=0.85)
    line.set_stroke(L["halo"], width=L["leader_px"] + 3, opacity=0.35, background=True)
    return m.VGroup(line, m.Dot(p, radius=0.03, color=color))


def keep_safe(mob, pad=0.06):
    """Nudge a pinned label sideways so it stays inside the side margins and clear of the
    button rail (layout.STRICT_UI's right box) where it overlaps the rail's height (QA, draft 2)."""
    xl, _ = layout.to_units(layout.MARGIN, 0)
    xr, _ = layout.to_units(layout.W - layout.MARGIN, 0)
    rail = layout.STRICT_UI[2]
    rx, ry_top = layout.to_units(rail.l, rail.t)
    _, ry_bot = layout.to_units(rail.l, rail.b)
    if mob.get_bottom()[1] < ry_top and mob.get_top()[1] > ry_bot:
        xr = rx
    dx = min(0.0, xr - pad - mob.get_right()[0]) + max(0.0, xl + pad - mob.get_left()[0])
    mob.shift([dx, 0, 0])
    return mob


def pinned(scene, *mobs):
    scene.add_fixed_in_frame_mobjects(*mobs)
    return mobs


def headline_strip():
    """Our own news strip (no outlet or UN branding): ink bar, red WORLD tag, gold rule."""
    x0, y0, x1, y1 = layout.TOP.units
    w = x1 - x0
    bar = m.Rectangle(width=w, height=0.62, fill_color="#0B1730", fill_opacity=0.92, stroke_width=0)
    rule = m.Rectangle(width=w, height=0.05, fill_color=Q("area"), fill_opacity=1, stroke_width=0)
    tg = m.Rectangle(width=1.55, height=0.62, fill_color=Q("lie"), fill_opacity=1, stroke_width=0)
    tg_t = m.Text("WORLD", font=LOOK.font, weight=m.HEAVY, font_size=30, color="#FFFFFF")
    head = m.Text("UN GENERAL ASSEMBLY VOTES TO RETIRE MERCATOR", font=LOOK.font, weight=m.BOLD, font_size=24,
                  color="#FFFFFF")
    sub = m.Text("4 SEPT 2026  ·  RESOLUTION “CORRECT THE MAP”", font=LOOK.font, weight=m.MEDIUM, font_size=20,
                 color="#C9D3E3")
    top = y1 - 0.08
    bar.move_to([0, top - 0.31, 0])
    rule.next_to(bar, m.DOWN, buff=0)
    tg.move_to([x0 + 0.775, bar.get_center()[1], 0])
    tg_t.move_to(tg)
    head.next_to(tg, m.RIGHT, buff=0.18).align_to(bar, m.UP).shift(0.09 * m.DOWN)
    if head.get_right()[0] > x1 - 0.1:
        head.scale_to_fit_width(x1 - 0.1 - head.get_left()[0]).next_to(tg, m.RIGHT, buff=0.18).align_to(bar, m.UP).shift(0.09 * m.DOWN)
    sub.next_to(head, m.DOWN, buff=0.07, aligned_edge=m.LEFT)
    if sub.get_right()[0] > x1 - 0.1:
        sub.scale_to_fit_width(x1 - 0.1 - head.get_left()[0]).next_to(head, m.DOWN, buff=0.07, aligned_edge=m.LEFT)
    return m.VGroup(bar, rule, tg, tg_t, head, sub)


STRIP_OFF = 3.4  # the strip sits this far above its place when off screen


def vote_counter():
    big = LOOK.type_scale["vote"]
    serif = X["lettering"]["font"]
    a = m.Text("164", font=serif, weight=m.BOLD, font_size=big, color=Q("area"))
    d = m.Text("–", font=serif, weight=m.BOLD, font_size=big * 0.8, color=LOOK.highlight)
    b = m.Text("1", font=serif, weight=m.BOLD, font_size=big, color=LOOK.muted)
    row = m.VGroup(a, d, b).arrange(m.RIGHT, buff=0.22, aligned_edge=m.DOWN)
    d.move_to([d.get_center()[0], b.get_center()[1], 0])
    rule = m.Line(row.get_corner(m.DL) + 0.12 * m.DOWN, row.get_corner(m.DR) + 0.12 * m.DOWN, color=Q("area"), stroke_width=2)
    la = m.Text("in favour", font=serif, slant=m.ITALIC, weight=m.BOLD, font_size=34, color=Q("area"))
    lb = m.Text("against", font=serif, slant=m.ITALIC, weight=m.BOLD, font_size=34, color=LOOK.muted)
    la.next_to(rule, m.DOWN, buff=0.1).align_to(a, m.LEFT)
    lb.next_to(rule, m.DOWN, buff=0.1).align_to(b, m.RIGHT)
    for t in (a, d, b, la, lb):
        t.set_stroke("#05070D", width=5, opacity=0.45, background=True)
    return m.VGroup(row, rule, la, lb), (a, d, b, la, lb, rule)


def portrait_card(file: str, who: str, date: str, w=1.9, h=2.4):
    """A framed print in TOP-left (cream border, drop shadow). If the image is missing (the
    portraits are still to be saved by hand, CREDITS.md), a lettered placeholder card."""
    p = MEDIA / file

    def frame(ww, hh, t, color, op, off=(0.0, 0.0)):
        """A rectangular ring of four strips (never a filled panel: a picture (a mesh) draws
        BEFORE vector fills in 0.1.1, so a filled mount or shadow behind it covered it)."""
        sx, sy = off
        return m.VGroup(*[m.Rectangle(width=a, height=b, fill_color=color, fill_opacity=op, stroke_width=0).move_to([x + sx, y + sy, 0])
                          for a, b, x, y in ((ww + 2 * t, t, 0, (hh + t) / 2), (ww + 2 * t, t, 0, -(hh + t) / 2),
                                             (t, hh, -(ww + t) / 2, 0), (t, hh, (ww + t) / 2, 0))])

    if p.exists():
        from PIL import Image

        im = Image.open(p)
        w = min(w, h * im.width / im.height)  # the mount follows the print's own shape
        h = w * im.height / im.width
    shadow = m.VGroup(*[m.Rectangle(width=a, height=b, fill_color="#000000", fill_opacity=0.45, stroke_width=0).move_to(c)
                        for a, b, c in ((0.08, h + 0.12, [w / 2 + 0.1, -0.04, 0]), (w + 0.12, 0.08, [0.04, -h / 2 - 0.1, 0]))])
    border = frame(w, h, 0.06, "#EFE6D2", 1.0)
    if p.exists():
        from PIL import Image

        pic = m.ImageMobject(np.array(im.convert("RGBA")))
        pic.width = w
        body = m.Group(pic)
    else:  # placeholder (sepia card, lettered name)
        bg = m.Rectangle(width=w, height=h, fill_color="#5A4632", fill_opacity=1, stroke_width=0)
        head = m.Circle(radius=0.42, fill_color="#3A2C1E", fill_opacity=1, stroke_width=0).shift(0.35 * m.UP)
        torso = m.Ellipse(width=1.3, height=0.9, fill_color="#3A2C1E", fill_opacity=1, stroke_width=0).shift(0.62 * m.DOWN)
        ph = tag("portrait to come", "#D9C7A6", 18).shift(1.0 * m.DOWN)
        body = m.Group(bg, head, torso, ph)
    name = tag(who, LOOK.highlight, 30)
    yr = tag(date, LOOK.muted, 24)
    cap = m.VGroup(name, yr).arrange(m.DOWN, buff=0.04)
    card = m.Group(shadow, border, body)
    cap.next_to(border, m.DOWN, buff=0.1)
    g = m.Group(card, cap)
    x0, y0, x1, y1 = layout.TOP.units
    g.move_to([x0 + g.width / 2 + 0.05, y1 - g.height / 2 - 0.05, 0])
    return g


def cap_text(text):
    return captions.chunk_mobject(text.split(), None, LOOK.captions)


def glow_line(points, color, radius=0.006, opacity=1.0):
    return W.glow_tube(points, color, radius, opacity=opacity)


def partial_tube(points, frac, color, radius, opacity=1.0):
    """The first `frac` of a glowing polyline (draw-on)."""
    p = np.asarray(points, float)
    n = max(2, int(round(1 + frac * (len(p) - 1))))
    if frac <= 0.001:
        p = np.r_[p[:1], p[:1] + 1e-6]
        return W.glow_tube(p, color, radius, opacity=0.0)
    return W.glow_tube(p[:n], color, radius, opacity=opacity)


def redraw(fn):
    return m.always_redraw(fn)


# ══ v2 (motion-first shot plan) ══════════════════════════════════════════════════════════
import json  # noqa: E402

T = m.ValueTracker
GOLD_HOT = "#FFE9A0"  # lit gold (blooms)


def wobble_ring(cx, cy, rx, ry, z, seed=0, turns=1.08, n=140, amp=0.05):
    """A hand-drawn ink ellipse (slightly more than one turn, wobbly radius)."""
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 2 * np.pi * turns, n) + rng.uniform(0, 2 * np.pi)
    k = 1 + amp * np.sin(3 * t + rng.uniform(0, 6)) + 0.5 * amp * np.sin(5 * t + rng.uniform(0, 6))
    return np.c_[cx + rx * k * np.cos(t), cy + ry * k * np.sin(t), np.full_like(t, z)]


class Ticker:
    """A lettered number that rolls: one pinned label per shown value, the one for the
    largest value ≤ tracker is visible (precomputed: no Text per frame)."""

    def __init__(self, scene, d, values, make, place, op=1.0):
        self.values = list(values)
        self.mobs = [make(v) for v in self.values]
        for mb in self.mobs:
            place(mb)
            hide(mb)
        self.v = T(self.values[0] - 1)
        self.op = T(op)
        pinned(scene, *self.mobs)
        self._shown = None
        d.after.append(self._tick)

    def _tick(self):
        v, o = self.v.get_value(), self.op.get_value()
        k = -1
        for i, x in enumerate(self.values):
            if x <= v + 1e-6:
                k = i
        key = (k, round(o, 3))
        if key == self._shown:
            return
        self._shown = key
        for i, mb in enumerate(self.mobs):
            set_op(mb, o if i == k else 0.0)


def hemicycle(center, z, total=165, rows=5, r0=0.40, r1=0.80, stud=0.03, h=0.035, sides=10):
    """Our own abstract assembly: brass studs in a half-ring (no emblem, no countries).
    Returns (mesh, n_verts_per_stud, stud order left→right)."""
    radii = np.linspace(r0, r1, rows)
    cnt = np.floor(radii / radii.sum() * total).astype(int)
    cnt[-1] += total - cnt.sum()
    pos, ang = [], []
    for r, c in zip(radii, cnt):
        a = np.linspace(np.pi * 0.98, np.pi * 0.02, c)
        pos += [(center[0] + r * np.cos(x), center[1] + r * np.sin(x)) for x in a]
        ang += list(a)
    pos, ang = np.array(pos), np.array(ang)
    th = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    V, F = [], []
    for i, (x, y) in enumerate(pos):
        b = i * (2 * sides + 1)
        ring_lo = np.c_[x + stud * np.cos(th), y + stud * np.sin(th), np.full(sides, z)]
        ring_hi = np.c_[x + stud * np.cos(th), y + stud * np.sin(th), np.full(sides, z + h)]
        V += [ring_lo, ring_hi, [[x, y, z + h + 0.004]]]
        for k in range(sides):
            k2 = (k + 1) % sides
            F += [[b + k, b + k2, b + sides + k2], [b + k, b + sides + k2, b + sides + k],
                  [b + sides + k, b + sides + k2, b + 2 * sides]]
    order = np.argsort(-ang, kind="stable")  # left (π) → right (0)
    mesh = m.MeshMobject(np.concatenate(V), np.array(F, np.int64),
                         vertex_colors=np.tile([0.3, 0.25, 0.15, 1.0], (len(pos) * (2 * sides + 1), 1)))
    return mesh, 2 * sides + 1, order


class Hemicycle:
    """165 studs; `lit` tracker 0..164 lights gold left→right, `red` 0/1 lights the last
    (far right) stud red, `sink` lowers them into the paper."""

    def __init__(self, scene, d, center, z):
        self.mesh, self.nv, order = hemicycle(center, z)
        self.red_i = int(order[-1])
        self.gold_order = [int(i) for i in order[:-1]]
        self.base = self.mesh.points.copy()
        self.lit, self.red, self.sink, self.op = T(0.0), T(0.0), T(0.0), T(1.0)
        self._key = None
        scene.add(self.mesh)
        d.after.append(self._tick)

    def _tick(self):
        key = (round(self.lit.get_value(), 2), round(self.red.get_value(), 3), round(self.sink.get_value(), 4),
               round(self.op.get_value(), 3))
        if key == self._key:
            return
        self._key = key
        n = len(self.gold_order) + 1
        st = np.zeros(n)
        lv = self.lit.get_value()
        for j, i in enumerate(self.gold_order):
            st[i] = np.clip(lv - j, 0, 1)
        dark, gold, red = np.array([0.32, 0.26, 0.15]), W._rgb(GOLD_HOT), W._rgb(Q("lie"))
        col = dark[None] + (gold - dark)[None] * st[:, None]
        rv = self.red.get_value()
        col[self.red_i] = dark + (red - dark) * rv
        o = self.op.get_value()
        side = np.r_[np.full(self.nv // 2, 0.6), np.full(self.nv // 2, 1.0), [1.15]]
        C = (col[:, None, :] * side[None, :, None]).reshape(-1, 3)
        self.mesh.paint = self.mesh.paint.but(fill=np.c_[np.clip(C, 0, 1), np.full(len(C), o)])
        P = self.base.copy()
        s = self.sink.get_value()
        if s:
            P[:, 2] -= s
        self.mesh.points = P


PACK_FILE = W.HERE / "board" / "africa_pack.json"


def africa_pack(n=14, step=1.5):
    """Centres (lon, lat) where n true-size Greenlands cover Africa best (greedy on a raster
    of the equal-area Lambert map, so the packing is true for any projection's lon/lat)."""
    if PACK_FILE.exists():
        return [tuple(c) for c in json.loads(PACK_FILE.read_text())][:n]
    from PIL import Image, ImageDraw

    x0, x1 = R * W.lam(-20.0), R * W.lam(54.0)
    y0, y1 = R * np.sin(-36 * DEG), R * np.sin(38 * DEG)
    ppu = 160
    Wd, Ht = int((x1 - x0) * ppu) + 1, int((y1 - y0) * ppu) + 1

    def raster(rs):
        img = Image.new("1", (Wd, Ht), 0)
        dr = ImageDraw.Draw(img)
        for r in rs:
            x, y = W.lambert(r[:, 0], r[:, 1])
            dr.polygon([((a - x0) * ppu, (y1 - b) * ppu) for a, b in zip(x, y)], fill=1)
        return np.array(img, bool)

    A = raster(W.rings(W.is_africa, min_pts=8))
    gl = W.rings(W.is_greenland, min_pts=30)
    cands, masks = [], []
    for lo in np.arange(-16.0, 51.0, step):
        for la in np.arange(-33.0, 36.0, step):
            x, y = W.lambert(lo, la)
            i, j = int((y1 - y) * ppu), int((x - x0) * ppu)
            if 0 <= i < Ht and 0 <= j < Wd and A[i, j]:
                cands.append((float(lo), float(la)))
                masks.append(raster([W.rotate_to(r, W.GREENLAND_C, (lo, la)) for r in gl]))
    cover = np.zeros_like(A)
    out = []
    for _ in range(n):
        best, bi = -1e18, 0
        for k, mk in enumerate(masks):
            sc = (mk & A & ~cover).sum() - 2.0 * (mk & cover).sum() - 1.2 * (mk & ~A).sum()
            if sc > best:
                best, bi = sc, k
        out.append(cands[bi])
        cover |= masks[bi]
    PACK_FILE.write_text(json.dumps(out))
    return out


def orange_mesh(n=(64, 32)):
    """A unit sphere with pitted orange-skin vertex colours (the whole orange, S02)."""
    lo = np.linspace(0, 2 * np.pi, n[0] + 1)
    la = np.linspace(-np.pi / 2, np.pi / 2, n[1] + 1)
    LO, LA = np.meshgrid(lo, la, indexing="ij")
    U = np.stack([np.cos(LA) * np.cos(LO), np.cos(LA) * np.sin(LO), np.sin(LA)], -1).reshape(-1, 3)
    nl = n[1] + 1
    i = (np.arange(n[0])[:, None] * nl + np.arange(n[1])[None, :]).ravel()
    F = np.concatenate([np.stack([i, i + nl, i + nl + 1], 1), np.stack([i, i + nl + 1, i + 1], 1)]).astype(np.int64)
    rng = np.random.default_rng(7)
    dim = 0.84 + 0.16 * rng.random(len(U)) ** 2
    col = W._rgb("#F2780C")[None] * dim[:, None]
    return U, F, np.c_[np.clip(col, 0, 1), np.ones(len(U))]


def peel_grid(t, s_, h, o, grad=1.0):
    """The grid printed on the peel: rings heat cream → rose by how much they stretched."""
    cream, rose = np.array(W._rgb("#F3E6CF")), np.array(W._rgb(Q("stretch")))
    g = m.Group()
    r = 0.009 * grad
    a = np.linspace(1e-3, 2 * np.pi - 1e-3, 400)
    w = 2 * np.pi / 8
    for sk in np.linspace(0.25, 1.5, 6):
        P = peel_point(t, s_, np.full_like(a, sk), a, h)
        heat = np.clip(s_ * (sk / np.sin(sk) - 1) / (np.pi / 2 - 1), 0, 1)
        col = cream + (rose - cream) * (0.25 + 0.75 * heat if s_ > 0 else 0.0)
        hexc = "#%02X%02X%02X" % tuple(int(255 * c) for c in col)
        for p in range(8):
            sel = (a >= p * w) & (a < (p + 1) * w)
            g.add(W.glow_tube(P[sel], hexc, r, opacity=0.9 * o))
    s = np.linspace(0.02, np.pi / 2, 40)
    for k in range(16):
        ak = (k + 0.5) * 2 * np.pi / 16
        g.add(W.glow_tube(peel_point(t, s_, s, np.full_like(s, ak), h), "#F3E6CF", r * 0.8, opacity=0.7 * o))
    return g


def glass_plate(w=2.6, color="#DDEBFF", alpha=0.13, rim="#CFE3FF"):
    """A thin glass press plate (top face + glowing rim), built at z = 0, centred at (0, 0)."""
    h = w / 2
    V = np.array([[-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0]], float)
    top = m.MeshMobject(V, np.array([[0, 1, 2], [0, 2, 3]], np.int64),
                        vertex_colors=np.tile(np.r_[W._rgb(color), alpha], (4, 1)))
    edge = W.glow_tube(V, rim, 0.012, closed=True, opacity=0.9)
    return m.Group(top, edge)


def candidates(scene, op=0.0):
    """S02's three lettered candidates (what stretches?), each with a small mark: pinned
    groups [(group, mark, mark's rest copy)]."""
    x0, y0, x1, y1 = layout.STAGE_CORE.units
    cols = (Q("area"), Q("squash"), "#F3E6CF")
    words = ("size?", "shape?", "distance?")
    marks = [m.Square(0.34, fill_color=cols[0], fill_opacity=0.85, stroke_width=0),
             m.Circle(radius=0.2, stroke_color=cols[1], stroke_width=5, fill_opacity=0),
             m.VGroup(m.Line([-0.3, 0, 0], [0.3, 0, 0], color=cols[2], stroke_width=5),
                      *[m.Line([x, -0.08, 0], [x, 0.08, 0], color=cols[2], stroke_width=4) for x in (-0.3, 0, 0.3)])]
    tx0, ty0, tx1, ty1 = layout.TOP.units
    yy = (ty0 + ty1) / 2 - 0.15
    slots = [(-2.75, yy), (-0.45, yy), (2.15, yy)]  # QA: 'distance?' clear of the right margin
    out = []
    for mk, wd, col, (sx_, sy_) in zip(marks, words, cols, slots):
        lab = tag(wd, col, 42)
        grp = keep_safe(m.VGroup(mk, lab).arrange(m.DOWN, buff=0.12).move_to([sx_, sy_, 0]))
        rest = mk.copy()
        set_op(grp, op)
        pinned(scene, grp)
        out.append((grp, mk, rest))
    return out


class Disc:
    """A gold coin: a true circle on the globe (radius in degrees of arc around `center`), as a
    lon/lat fan that rides a Morph like any Earth layer (so on a map it is that projection's
    image of the circle). `lift` and `op` are trackers; `drop` tweens lift to the surface."""

    def __init__(self, morph, center, radius_deg=6.0, color=None, rim="#FFF6C8", lift=0.008, opacity=0.0,
                 rings=6, n=48, fill_alpha=0.85):
        self.morph = morph
        self.center = tuple(center)
        self.lift = m.ValueTracker(lift)
        self.op = m.ValueTracker(opacity)
        self._op = None
        lo, la = [np.array([center[0]])], [np.array([center[1]])]
        for k in range(1, rings + 1):
            ring = W.small_circle(center, radius_deg * k / rings, n)
            lo.append(ring[:, 0])
            la.append(ring[:, 1])
        self.lo = np.unwrap(np.concatenate(lo) * DEG) / DEG
        self.lo = np.where(self.lo - center[0] > 180, self.lo - 360, np.where(self.lo - center[0] < -180, self.lo + 360, self.lo))
        self.la = np.concatenate(la)
        F = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)]
        for k in range(1, rings):
            b0, b1 = 1 + (k - 1) * n, 1 + k * n
            for j in range(n):
                j2 = (j + 1) % n
                F += [[b0 + j, b1 + j, b1 + j2], [b0 + j, b1 + j2, b0 + j2]]
        col = np.tile(np.r_[W._rgb(color or Q("area")), fill_alpha], (len(self.la), 1))
        col[-n:, :3] = W._rgb(rim)
        col[-n:, 3] = 1.0
        self.mob = m.MeshMobject(np.zeros((len(self.la), 3)), np.array(F, np.int64), vertex_colors=col)
        self.group = m.Group(self.mob)
        self._lift = None
        morph.layers.append(self)
        self.place(morph.a, morph.b, morph.s.get_value())

    def place(self, a, b, s):
        self._lift = self.lift.get_value()
        self.mob.points = self.morph.xf(route(a, b, s, self.lo, self.la, self._lift), self.la, b, s)
        self.refresh()

    def refresh(self):
        if self.lift.get_value() != self._lift:
            self.place(self.morph.a, self.morph.b, self.morph.s.get_value())
            return
        o = self.op.get_value()
        if o != self._op:
            self._op = o
            set_op(self.mob, o)


def ship_mesh(L=0.34):
    """A brass ship token (hull + one sail), bow along +x, deck at z = 0."""
    h = L / 2
    top = np.array([[-h, -0.32 * h, 0], [0.45 * h, -0.32 * h, 0], [h, 0, 0], [0.45 * h, 0.32 * h, 0], [-h, 0.32 * h, 0]])
    bot = top * [0.85, 0.45, 0] + [0.05 * h, 0, -0.28 * h]
    V = np.r_[top, bot]
    F = [[0, 1, 2], [0, 2, 3], [0, 3, 4]]
    for i in range(5):
        j = (i + 1) % 5
        F += [[i, 5 + j, j], [i, 5 + i, 5 + j]]
    F += [[5, 7, 6], [5, 8, 7], [5, 9, 8]]
    hull = m.MeshMobject(V, np.array(F, np.int64), shade_in_3d=True,
                         vertex_colors=np.tile(np.r_[W._rgb("#C9A24A"), 1.0], (len(V), 1)))
    hull.set_material(m.Material(metallic=0.35, roughness=0.55, reflectance=0.3))
    tri = np.array([[-0.35 * h, 0, 0.02], [-0.35 * h, 0, 1.25 * h], [0.55 * h, 0, 0.1 * h]])
    sv = np.r_[tri + [0, 0.004, 0], tri - [0, 0.004, 0]]  # two thin layers (no back-to-back faces)
    sail = m.MeshMobject(sv, np.array([[0, 1, 2], [3, 5, 4]], np.int64), shade_in_3d=True,
                         vertex_colors=np.tile(np.r_[W._rgb("#F2E6CC"), 1.0], (6, 1)))
    sail.set_material(mat("paper"))
    g = m.Group(hull, sail)
    base = [hull.points.copy(), sail.points.copy()]
    return g, base


def place_ship(g, base, pos, heading, bob=0.0):
    c, s = np.cos(heading), np.sin(heading)
    Rz = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for mob, b0 in zip(g, base):
        mob.points = b0 @ Rz.T + np.asarray(pos, float) + [0, 0, bob]


def _area2(p):
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) - np.dot(p[:, 1], np.roll(p[:, 0], 1)))


def true_shapes(rings, center, kind, lift=0.03):
    """(true, projected) outline pairs: the rings as seen straight down on the globe
    (orthographic about `center`), scaled to the projected area and placed on the projected
    centroid; same points, so they can be lerped (the squash happens on screen)."""
    proj = [W.outline_points(r, kind, lift=lift) for r in rings]
    lo0, la0 = np.radians(center[0]), np.radians(center[1])
    tru = []
    for r in rings:
        lo, la = np.radians(r[:, 0]) - lo0, np.radians(r[:, 1])
        lo = (lo + np.pi) % (2 * np.pi) - np.pi
        x = R * np.cos(la) * np.sin(lo)
        y = R * (np.cos(la0) * np.sin(la) - np.sin(la0) * np.cos(la) * np.cos(lo))
        tru.append(np.c_[x, y, np.zeros_like(x)])
    k = np.sqrt(sum(_area2(p) for p in proj) / sum(_area2(p) for p in tru))
    cp = np.concatenate(proj).mean(0)
    ct = np.concatenate(tru).mean(0)
    return [((t - ct) * k + cp, p) for t, p in zip(tru, proj)]


def area_labels(scene, ce5, coins, R_=None):
    """S05's end: lettered '×1.00' beside four tube patches (+ leaders), and the head line."""
    from kit.three import camera_basis as cb
    rv, _ = cb(ce5[0] * DEG, ce5[1] * DEG)
    out = []
    for lo, la in coins[:4]:
        pc = proj(W.tube(lo, la, R), *ce5)
        pe = proj(R * rv + [0, 0, R * np.sin(np.radians(la))], *ce5)
        t = keep_safe(tag("×1.00", Q("area"), 44).move_to([pe[0] + 0.75, pe[1], 0]))
        ld = leader(t, pc + np.array([0.12, 0, 0]), Q("area"), side=m.LEFT)
        out += [t, ld]
    tx0, ty0, tx1, ty1 = layout.TOP.units
    head = tag("paper area ÷ globe area", "#F3E6CF", 40).move_to([0, (ty0 + ty1) / 2 - 0.05 + 0.1, 0])
    return out, head


def scorecard():
    """B06.2's lettered verdicts: (lambert sizes, lambert shapes, mercator sizes, mercator shapes)."""
    return (tag("true sizes", Q("area"), 46), tag("squashed shapes", Q("squash"), 46),
            tag("swollen sizes", Q("lie"), 46), tag("true shapes", Q("stretch"), 46))


def place_scorecard(lsz, lsh, msz, msh, ce2, merc_y):
    """Each sheet's two verdicts, lettered over its Atlantic (S06's end = S07's first frame)."""
    def on(kind, lon, lat, y0=0.0):
        return W.on_desk(W.FLAT[kind](lon, lat), (0.0, y0), W.MAP_LIFT + 0.02)

    lsz.move_to(proj(on("lambert", -28.0, 22.0), *ce2))
    lsh.move_to(proj(on("lambert", -28.0, -24.0), *ce2))
    msz.move_to(proj(on("mercator", -28.0, 22.0, merc_y), *ce2))
    msh.move_to(proj(on("mercator", -28.0, -24.0, merc_y), *ce2))
    for t in (lsz, lsh, msz, msh):
        keep_safe(t)


def mask_layer(morph, pred, color, name, opacity=0.0, step=1.0, lift=0.005, glow=0.0):
    """A whole-world highlight layer for several countries (one mask texture)."""
    return Earth(morph, W.mask_texture(pred, color, name, glow=glow), step=step, lit=False, lift=lift, opacity=opacity)


NORTH = lambda p: p.get("ADM0_A3") in ("GRL", "CAN", "RUS", "ATA")  # noqa: E731  Mercator's swollen giants


class Copies:
    """N true-size copies of a country: copy i is the country moved rigidly on the sphere to
    (lon_i, lat_i), then drawn through `kind` (so it changes size by itself as it travels).
    `big_i` ∈ [0, 1] blends toward the country's HOME projected outline translated to the
    same centre (1 = 'looks as big as on this map'). Opacity per copy: op_i."""

    def __init__(self, scene, n, kind, pred=W.is_greenland, src=W.GREENLAND_C, color=None, edge="#E8FBFF",
                 lift=0.04, radius=0.008, fill=0.9, origin=(0.0, 0.0), dst=None):
        self.kind, self.src, self.lift, self.origin = kind, np.asarray(src, float), lift, origin
        self.color, self.edge, self.radius, self.fill = color or Q("greenland"), edge, radius, fill
        self.rings = W.rings(pred, min_pts=30)
        dst = dst or [tuple(src)] * n
        self.lon = [T(float(p[0])) for p in dst]
        self.lat = [T(float(p[1])) for p in dst]
        self.op = [T(0.0) for _ in range(n)]
        self.big = [T(0.0) for _ in range(n)]
        self.edge_op = T(1.0)
        self._cache: dict = {}
        self.mob = m.always_redraw(self._draw)
        scene.add(self.mob)

    def _home(self):
        if "home" not in self._cache:
            H = [W.outline_points(r, self.kind, lift=self.lift, origin=self.origin) for r in self.rings]
            self._cache["home"] = (H, np.concatenate(H).mean(0))
        return self._cache["home"]

    def points(self, i):
        dst = (self.lon[i].get_value(), self.lat[i].get_value())
        P = [W.outline_points(W.rotate_to(r, self.src, dst), self.kind, lift=self.lift, origin=self.origin)
             for r in self.rings]
        w = self.big[i].get_value()
        if w > 1e-4:
            H, ch = self._home()
            c = np.concatenate(P).mean(0)
            P = [(1 - w) * p + w * (h - ch + c) for p, h in zip(P, H)]
        return P

    def _one(self, i):
        key = (i, round(self.lon[i].get_value(), 4), round(self.lat[i].get_value(), 4),
               round(self.big[i].get_value(), 4), round(self.op[i].get_value(), 3), round(self.edge_op.get_value(), 3))
        g = self._cache.get(key)
        if g is None:
            o = self.op[i].get_value()
            g = m.Group()
            for p in self.points(i):
                g.add(W.flat_fill(p, self.color, self.fill * o))
                g.add(W.glow_tube(p + [0, 0, 0.002], self.edge, self.radius, closed=True,
                                  opacity=min(1.0, o) * self.edge_op.get_value()))
            if len(self._cache) > 600:
                self._cache = {"home": self._cache["home"]} if "home" in self._cache else {}
            self._cache[key] = g
        return g

    def _draw(self):
        return m.Group(*[self._one(i) for i in range(len(self.op))])

    def go(self, d, i, dst, t0, dur, ease=smooth):
        d.val(self.lon[i], float(dst[0]), t0, dur, ease)
        d.val(self.lat[i], float(dst[1]), t0, dur, ease)
