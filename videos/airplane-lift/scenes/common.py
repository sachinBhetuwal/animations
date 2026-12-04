"""Shared by the four scenes: one clock drives each beat, and each frame is a "view" (camera,
wing pose, smoke, marks) computed from the seconds into the beat.

    class S02Myth(ks.Short3D, Stage):
        def construct(self):
            self.start("S01Hook")
            set_ = Tunnel(self)
            self.run("B02.3", lambda s, dur: set_.show(view(zoom=...)))
            self.finish()

`show` returns the view's flight clock (`ft`), so the smoke carries on from beat to beat and scene
to scene. The geometry, materials and marks are the look-dev modules' (board\\lookdev.py).
"""

import os
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent
sys.path[:0] = [str(HERE), str(VIDEO / "board"), str(VIDEO), str(VIDEO.parents[1])]

import lookdev as D  # noqa: E402  (sets its own pixel size, so it comes before ks.configure)
import kit.short as ks  # noqa: E402

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import aircraft as A  # noqa: E402
import airstills as AS  # noqa: E402
import fiber  # noqa: E402
import flow  # noqa: E402
import tunnel as T  # noqa: E402
from kit import three  # noqa: E402
from mesh import tube  # noqa: E402

X, Q, LOOK, DEG = D.X, D.Q, D.LOOK, m.DEGREES
CORE = np.asarray(D.CORE, float)
CRUISE, FRONT = D.CRUISE, T.SHEET
PPU = 60 if os.environ.get("VID_PROFILE") == "draft" else 120  # smoke texture pixels per unit
FLOW = 2.2  # flight-seconds of the air per second of video
DT = 1 / 30


# ── easing ────────────────────────────────────────────────────────────────────────────────
def clip(x):
    return float(np.clip(x, 0.0, 1.0))


def span(t, a, b):
    return clip((t - a) / (b - a))


def smooth(u):
    return u * u * (3 - 2 * u)


def ramp(t, a, b):
    return smooth(span(t, a, b))


def out(u, p=4):
    return 1 - (1 - u) ** p


def back(u, k=2.2):
    u -= 1
    return u * u * ((k + 1) * u + k) + 1


def inout(u):
    return 4 * u**3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def bell(t, at, width):
    return float(np.exp(-((t - at) / width) ** 2))


def mix(a, b, u):
    return float(a + (b - a) * u)


def vmix(a, b, u):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u


def travel(t, keys):
    """The integral of a rate given as [(time, rate), …] (linear between keys): a clock that speeds
    up and slows down without jumping."""
    ts = np.linspace(0.0, max(t, 1e-6), 400)
    r = np.interp(ts, [k[0] for k in keys], [k[1] for k in keys])
    return float(np.trapezoid(r, ts)) if t > 0 else 0.0


# ── the air of any wing pose ──────────────────────────────────────────────────────────────
FAMILY = {  # name: (pose at u = 0, pose at u = 1, solved steps between them)
    "cruise": (D.LEVEL, D.CRUISE, 12),  # air leaving level -> 8 degrees nose up
    "inv": (D.INV_DOWN, D.INV_UP, 20),  # upside down: nose down -> nose up
    "paper": (AS.PAPER_LEVEL, AS.PAPER, 8),  # the paper plane's flat wing
}


def pose(family: str, u: float) -> flow.Wing:
    lo, hi, _ = FAMILY[family]
    if abs(u) < 1e-4:
        return lo
    if abs(u - 1) < 1e-4:
        return hi
    return flow.Wing(alpha=round(lo.alpha + (hi.alpha - lo.alpha) * u, 3), camber=hi.camber, thick=hi.thick,
                     chord=hi.chord, finite=round(max(lo.finite + (hi.finite - lo.finite) * u, 0.0), 4))


@lru_cache(maxsize=4)
def _solved(family: str, k: int) -> fiber.Air:
    return fiber.Air(pose(family, k / FAMILY[family][2]), PPU)


@lru_cache(maxsize=2)
def air_of(family: str, u: float) -> fiber.Air:
    if family == "free":  # no wing in the tunnel
        return fiber.Air.free(_solved("paper", 0))
    n = FAMILY[family][2]
    k = int(np.floor(u * n + 1e-6))
    f = u * n - k
    if f < 1e-3:
        return _solved(family, k)
    return fiber.Air.between(_solved(family, k), _solved(family, k + 1), f, pose(family, u))


def blend(layers) -> np.ndarray:
    """Cross-fade smoke textures [(rgba, weight), …], weights summing to 1."""
    layers = [(t, w) for t, w in layers if w > 1e-3]
    if len(layers) == 1:
        return layers[0][0]
    alpha = 0.0
    col = 0.0
    for tex, w in layers:
        a = tex[..., 3].astype(np.float32) * w
        alpha = alpha + a
        col = col + tex[..., :3].astype(np.float32) * a[..., None]
    rgb_ = col / np.maximum(alpha, 1e-3)[..., None]
    return (np.dstack([rgb_, np.clip(alpha, 0, 255)]) + 0.5).astype(np.uint8)


# ── a view of the tunnel ──────────────────────────────────────────────────────────────────
SIDE = dict(phi=85.5, theta=-83.0, zoom=1.28, focal=34.0, pin=(0.75, 0.0, -0.1), screen=tuple(CORE), exposure=1.0,
            family="cruise", u=1.0, span=-0.75, roll=0.0, flip=False, both=False, wing=True, dx=0.0, heave=0.0,
            mount=True, clear=False, rake=False, sheet=FRONT, smoke=0.9, veil=0.72, far=0.0, far_y=2.5,
            density=1.0, focus=0.0, wake=0.0, tints=(), slug=None, upto=None, since=-5.2, ft=3.0,
            air=None, dye=None, marks=(), behind=(), tint_upto=None, rest=1.0)
# the hook's 3/4 view (frame 0 and the loop's last frame)
HOOK = dict(phi=80.0, theta=-74.0, zoom=1.02, focal=20.0, pin=(0.45, 0.0, -0.3), span=-1.9, sheet=0.1,
            smoke=0.765, veil=0.94, far=0.25)
# how dense the air stays while coloured puffs race through it
DIMMED = 0.52
# the side-on race framing
RACE = dict(phi=85.5, theta=-83.0, zoom=1.14, focal=34.0, pin=(0.95, 0.0, -0.1))
CAMERA = ("phi", "theta", "zoom", "focal", "pin", "screen", "span", "sheet", "smoke", "veil", "far")


def view(**kw) -> dict:
    unknown = set(kw) - set(SIDE)
    if unknown:
        raise KeyError(f"unknown view keys: {unknown}")
    return {**SIDE, **kw}


def between(a: dict, b: dict, u: float, keys=CAMERA) -> dict:
    """The framing (and the numbers that go with it) part of the way from view a to view b."""
    A_, B_ = view(**a), view(**b)
    return {k: (tuple(vmix(A_[k], B_[k], u)) if k in ("pin", "screen") else mix(A_[k], B_[k], u)) for k in keys}


def lens(scene):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = X["cam"]["exposure"], X["cam"]["bloom"], X["cam"]["ssao"]
    return cam


def swap(holder, new):
    holder.remove(*holder.submobjects)
    if new:
        holder.add(*new)


class Tunnel:
    """The wind tunnel set, built into the scene once; `show(view)` poses it for one frame."""

    def __init__(self, scene, rake: bool = False):
        self.scene = scene
        cam = lens(scene)
        scene.set_camera_orientation(phi=85 * DEG, theta=-83 * DEG, zoom=1.2, focal_distance=30)
        self.pin = np.array([0.75, 0.0, -0.1])
        self.screen = CORE.copy()
        three.pin_to_screen(scene, lambda: self.pin, self.screen)
        T.lights(scene)
        self.behind, self.wing_, self.mount_, self.props, self.marks = (m.Group() for _ in range(5))
        self.near, self.far, self.dye = (self._sheet() for _ in range(3))
        self.has = {"near": True, "far": True, "dye": True}
        scene.add(T.room(), self.behind, self.wing_, self.mount_, self.props, self.near, self.dye, self.far, self.marks)
        self.cam, self.keys = cam, {}

    def _sheet(self):
        blank = np.zeros((4, 4, 4), np.uint8)
        return T._plane((fiber.X0, 0.0, fiber.Z1), (fiber.X1 - fiber.X0, 0, 0), (0, 0, fiber.Z0 - fiber.Z1), blank)

    def _changed(self, name, key) -> bool:
        if self.keys.get(name) == key:
            return False
        self.keys[name] = key
        return True

    def camera(self, v):
        c = self.cam
        self.pin[:] = v["pin"]
        self.screen[:] = v["screen"]
        c.phi_tracker.set_value(v["phi"] * DEG)
        c.theta_tracker.set_value(v["theta"] * DEG)
        c.zoom_tracker.set_value(v["zoom"])
        c.focal_distance_tracker.set_value(v["focal"])
        c.exposure = X["cam"]["exposure"] * v["exposure"]
        c.frame.update(0)  # follow the pin now, so labels and cards are placed on this frame

    def _place(self, mob, y, heave, dx):
        x0, x1, z0, z1 = fiber.X0 + dx, fiber.X1 + dx, fiber.Z0 + heave, fiber.Z1 + heave
        mob.points = np.array([[x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0]], float)

    def _paint(self, name, mob, v, y, opacity, seed, extra):
        """One smoke sheet; `extra` overrides the view (the dye sheet)."""
        if opacity <= 0.003:
            if self._changed(name, "off"):
                mob.paint = mob.paint.but(texture=np.zeros((4, 4, 4), np.uint8))
            return
        v = {**v, **extra}
        veil = None
        if v["veil"] > 0:
            veil = (*D.veil(v["phi"], v["theta"], (v["span"], T.BACK), y), v["veil"])
        layers = v["air"] or ((v["family"], v["u"], v["ft"], 1.0),)  # cross-fades: (family, u, ft, weight)
        slug = v["slug"]
        key = (tuple((f, round(u, 3), round(t, 4), round(w, 3)) for f, u, t, w in layers), round(opacity, 4), seed,
               None if veil is None else tuple(round(float(q), 3) for q in veil), round(v["density"], 3),
               round(v["focus"], 3), round(v["wake"], 3), str(v["tints"]), str(slug), str(v["upto"]), round(v["since"], 3),
               str(v["tint_upto"]), round(v["rest"], 3))
        if not self._changed(name, key):
            return
        made = []
        for family, u, ft, weight in layers:
            if weight <= 1e-3:
                continue
            air = air_of(family, round(u, 3))
            kw = dict(t=ft, seed=seed, opacity=opacity, veil=veil, density=v["density"], focus=v["focus"],
                      wake=v["wake"], tints=v["tints"], upto=v["upto"], since=v["since"], tint_upto=v["tint_upto"],
                      rest=v["rest"])
            if slug is None:
                made.append((air.texture(**kw), weight))
            else:  # (flight-seconds past the nose, how strongly it shows)
                dt, show = slug
                dyed = air.texture(slug=air.nose_tau + dt, slug_width=0.42, slug_band=(0.09, 2.3), **kw)
                if show < 0.999:
                    made.append((air.texture(**kw), weight * (1 - show)))
                made.append((dyed, weight * show))
        tex = blend(made)
        tex.setflags(write=False)
        mob.paint = mob.paint.but(texture=tex)

    def show(self, v: dict) -> float:
        self.camera(v)
        w = pose(v["family"], round(v["u"], 3))
        sp = (round(v["span"], 4), T.BACK)
        if self._changed("wing", (v["wing"], v["family"], round(v["u"], 3), sp, round(v["roll"], 4), v["flip"],
                                  v["both"], round(v["dx"], 4), round(v["heave"], 4))):
            made = []
            if v["wing"]:
                g = T.wing(w, span=sp, both=v["both"], flip=v["flip"])
                if v["roll"]:
                    g.rotate(v["roll"], axis=m.RIGHT, about_point=np.array([0.0, (sp[0] + sp[1]) / 2, 0.0]))
                g.shift(np.array([v["dx"], 0.0, v["heave"]]))
                made = [g]
            swap(self.wing_, made)
        if self._changed("mount", (round(float(v["mount"]), 3), v["family"], round(v["u"], 3), v["clear"])):
            made = []
            if v["mount"]:  # True, or how far it has faded in (0..1)
                g = T.spar(w, clear=v["clear"])
                if v["mount"] < 1:
                    for part in g.family_members_with_points():
                        part.paint = part.paint.but(fill=np.asarray(part.paint.fill) * [1, 1, 1, float(v["mount"])])
                made = [g]
            swap(self.mount_, made)
        if self._changed("rake", v["rake"]):
            swap(self.props, [T.rake(CRUISE)] if v["rake"] else [])
        self._place(self.near, v["sheet"], v["heave"], 0.0)
        self._place(self.dye, v["sheet"] - 0.05, v["heave"], 0.0)
        self._place(self.far, v["far_y"], v["heave"], 0.0)
        self._paint("near", self.near, v, v["sheet"], v["smoke"], 0, {})
        self._paint("far", self.far, v, v["far_y"], v["far"], 40, {"tints": (), "slug": None, "wake": 0.0, "focus": 0.0,
                                                                 "density": 1.0, "rest": 1.0})
        dye = v["dye"] or {}
        self._paint("dye", self.dye, v, v["sheet"] - 0.05, dye.get("opacity", 0.0), 13,
                    {k: q for k, q in dye.items() if k != "opacity"})
        swap(self.behind, list(v["behind"]))
        swap(self.marks, list(v["marks"]))
        return v["ft"]


# ── explanatory marks ─────────────────────────────────────────────────────────────────────
def push_arrows(w, grow=(1.0, 1.0, 1.0), opacity=1.0, heave=0.0, drift=0.0) -> list:
    """lookdev.push_arrows, each arrow stabbing down as its `grow` goes 0 -> 1."""
    lo = _below(w)
    made = []
    for x, g in zip((3.05, 3.5, 3.95), grow):
        if g <= 0.02 or opacity <= 0.02:
            continue
        z0 = float(np.interp(x, lo[0], lo[1])) - 0.7
        a = np.array([x + drift, z0 + heave])
        made.append(T.arrow(a, a + np.array([0.2, -1.05]) * g, "#F4F8FF", width=0.07, head=0.24 * min(1.0, g * 1.4),
                            y=FRONT - 0.3, opacity=opacity))
    return made


@lru_cache(maxsize=32)
def _below(w):
    line = w.streamline(w.split_height() - 0.35)
    return line.x, line.z


def lift_arrow(length, z=0.62, x=0.15, width=0.17, opacity=1.0, heave=0.0, drift=0.0) -> list:
    if length <= 0.06 or opacity <= 0.02:
        return []
    return [T.arrow((x + drift, z + heave), (x + drift, z + heave + length), Q("top"), width=width,
                    head=min(0.46, 0.62 * length), y=FRONT - 0.35, opacity=opacity)]


def chunks(x, z, n):
    """A path cut into n pieces, for shattering."""
    return [(x[i], z[i]) for i in np.array_split(np.arange(len(x)), n)]


# ── the director ──────────────────────────────────────────────────────────────────────────
class Stage:
    """Mixed into each scene class beside ks.Short3D."""

    driver = None
    ft = 3.0

    def start(self, previous: str | None = None):
        if previous:
            self.ft = self.load_state(previous)["ft"]

    def finish(self):
        self.save_state(ft=self.ft)

    def drive(self, fn):
        """Call fn(t) at every frame (and once now)."""
        self.still()
        self.driver = m.Group()
        fn(self.time)
        self.driver.add_updater(lambda mob, dt: fn(self.time))
        self.add(self.driver)

    def still(self):
        if self.driver is not None:
            self.driver.clear_updaters()
            self.remove(self.driver)
            self.driver = None

    def clear_set(self):
        """Strike the set: everything but the camera frame and the caption holder."""
        self.still()
        frame_ = self.camera.frame
        frame_.clear_updaters()
        self.remove(*[mob for mob in list(self.mobjects) if mob not in (frame_, self._caption)])

    def run(self, beat: str, fn, hold: float | None = None):
        """Voice a beat while fn(s, dur) poses each frame `s` seconds into it. fn returns the
        smoke's flight clock (or None when the set has no tunnel smoke)."""
        b = self.script.beats[beat]
        speech = self.speech(b.text, b.voice(self.base_voice))
        h = hold if hold is not None else self.hold if b.hold is None else b.hold
        dur = speech.duration + h
        t0 = self.time
        self.drive(lambda t: fn(t - t0, dur))
        self.beat(beat, hold=h)
        end = fn(self.time - t0, dur)
        if end is not None:
            self.ft = end
