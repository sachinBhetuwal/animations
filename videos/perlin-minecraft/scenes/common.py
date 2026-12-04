"""Shared objects for the perlin-minecraft scenes.

Every scene is a Short3D, so the whole video is one world seen by one camera:
- the hero block field (`Terrain`, lit voxel meshes from world.voxel_mesh, look-dev recipe);
- the cut plane y = 0 (the front face of row HERO_ROW): S02â€“S05 draw their side view IN that
  plane (`plane()`), so 3D -> side view -> 3D are camera moves, never cuts;
- the S06 slice, also in that plane, at true block size (the camera pulls back to see it whole);
- TOP text, strips, maps and dials are pinned to the screen.
The camera is placed by a pin: world point (px, py, pz) is drawn at screen point (sx, sy); the
five pin values and the camera trackers are saved at each scene's end, so seams can't be seen.
Noise and terrain come from world.py (seed 1983); nothing here re-implements them.
"""

from __future__ import annotations

import re

import manimgx as m
import numpy as np
from manimgx.animation.timeline import AnimationGroup, Succession, Wait

import blocks as B
import world as W
from kit import layout, three
from look import LOOK

X, Q = LOOK.extra, LOOK.q
FS = LOOK.type_scale
U = X["block"]  # block edge, scene units
N = W.GRID
R = W.HERO_ROW
OFF = N * U / 2  # half the window width
EXT = 16  # the field extends this many columns past the window in B05.2
NOISE, SLOPE = Q("noise"), Q("slope")
OCT = [Q("oct1"), Q("oct2"), Q("oct3"), Q("oct4")]
CREAM, MUTED, RED, STONE, TEXT = LOOK.highlight, LOOK.muted, LOOK.accent, Q("stone"), LOOK.text
BG = LOOK.background
HMAX = int(W.hero_heights().max())
CORE = layout.STAGE_CORE.center
CX = CORE[0]
BASE_Y = layout.to_units(0, 1200)[1]  # side view: the ground's screen height at zoom 1
TOP_Y0, TOP_Y1 = layout.TOP.units[1], layout.TOP.units[3]
TOP_C = layout.TOP.center
DEG = m.DEGREES
PIN_KEYS = ("px", "py", "pz", "sx", "sy")

# â”€â”€ camera presets (radians; pin = world point drawn at screen point) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
HOOK = dict(phi=77 * DEG, theta=-62 * DEG, zoom=0.8, focal_distance=30.0,
            px=0.0, py=0.0, pz=1.2, sx=CORE[0], sy=CORE[1] - 0.5)  # the whole field (frame 0, sting)
CUT_PIN = dict(py=1.4, sy=CORE[1] + 0.45)  # the back half once the front has dropped (look-dev framing)
SIDE = dict(phi=90 * DEG, theta=-90 * DEG, zoom=1.0, focal_distance=100.0,
            px=0.0, py=0.0, pz=0.0, sx=CX, sy=BASE_Y)  # cut face side-on, true size, ground at 1200 px
GROW0 = 0.35  # frame 0 (and the last frame): octave 1 at 35 % of its height


def pulse_dots(op: float = 0.22):
    """The four octave dots in TOP (B01.1 lights one per pulse; frame 0 and the sting's end: dim)."""
    import manimgx as _m

    d = _m.VGroup(*[_m.Dot(radius=0.1, color=OCT[k], fill_opacity=op) for k in range(4)]).arrange(_m.RIGHT, buff=0.42)
    return d.move_to(layout.TOP.center)


def bx(xb: float) -> float:
    """World x of a position along the cut, in blocks from the window's left edge."""
    return xb * U - OFF


def bz(hb: float) -> float:
    """World z of a height in blocks above the ground."""
    return hb * U


def scr(xb: float, hb: float) -> np.ndarray:
    """Screen point of cut-plane point (xb, hb) blocks while the camera is at SIDE."""
    return np.array([SIDE["sx"] + bx(xb), SIDE["sy"] + bz(hb), 0.0])


def T(s, size="small", color=None, **kw):
    return m.Text(s, font=LOOK.font, font_size=FS.get(size, size) if isinstance(size, str) else size,
                  color=color or TEXT, **kw)


# â”€â”€ the world: sky, moon, far mountains, lights (3D rework, shots.yaml global) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
PB = X["pbr"]
_SCENERY = {}


def scenery():
    """Sky dome + stars, moon, horizon ground, far mountains: built once per process (static)."""
    if not _SCENERY:
        _SCENERY["all"] = [B.sky_dome(), B.ground_disc(), B.moon(), *B.far_mountains(gap=(100.0, 40.0)).values()]  # gap also clears the hook's view (az 118-128)
    return _SCENERY["all"]


def world_rig(scene) -> dict:
    """Moon key (shadows) + cool rim + dim environment fill. Intensities are trackers on
    scene.lights (key, rim, env) so beats can dim/raise them; lights are never added mid-scene."""
    key = m.SunLight(10 * B.moon_dir(), color="#FFE2B8", intensity=PB["key_i"])
    rim = m.SunLight(np.array(PB["rim"], float), color="#9CC0FF", intensity=PB["rim_i"], shadows=False)
    env = m.EnvironmentLight(intensity=PB["env"])
    scene.add(env, key, rim, *scenery())
    scene.lights = {"key": key, "rim": rim, "env": env}
    return scene.lights


# â”€â”€ camera â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def setup_camera(scene, st: dict) -> None:
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = PB["exposure"]
    cam.bloom = PB["bloom"]
    cam.ambient_occlusion = PB["ssao"]
    scene.set_camera_orientation(phi=st["phi"], theta=st["theta"], zoom=st["zoom"],
                                 focal_distance=st["focal_distance"])
    world_rig(scene)
    scene.pins = {k: m.ValueTracker(float(st.get(k, HOOK[k]))) for k in PIN_KEYS}
    scene.add(*scene.pins.values())

    def follow(frame):
        p = scene.pins
        z = cam.zoom_tracker.get_value()
        right, up = three.camera_basis(cam.phi_tracker.get_value(), cam.theta_tracker.get_value())
        world = np.array([p["px"].get_value(), p["py"].get_value(), p["pz"].get_value()])
        frame.move_to(world - (p["sx"].get_value() * right + p["sy"].get_value() * up) / z)

    follow(cam.frame)
    cam.frame.add_updater(follow)
    scene.add(cam.frame)  # the frame's updaters only run while it is in the scene


def rig_state(scene) -> dict:
    return {k: t.get_value() for k, t in scene.pins.items()}


def trackers(scene) -> dict:
    cam = scene.camera
    return {"phi": cam.phi_tracker, "theta": cam.theta_tracker, "zoom": cam.zoom_tracker,
            "focal_distance": cam.focal_distance_tracker, **scene.pins}


def nearest(angle: float, current: float) -> float:
    """`angle` plus whole turns, nearest to `current` (the short way round)."""
    return angle + 2 * np.pi * round((current - angle) / (2 * np.pi))


def to_screen(scene, p) -> np.ndarray:
    """Screen point of world point p lying in the pin's view plane (depth 0: side views)."""
    cam = scene.camera
    z = cam.zoom_tracker.get_value()
    right, up = three.camera_basis(cam.phi_tracker.get_value(), cam.theta_tracker.get_value())
    pin = np.array([scene.pins[k].get_value() for k in ("px", "py", "pz")])
    d = np.asarray(p, float) - pin
    return np.array([scene.pins["sx"].get_value() + z * d @ right, scene.pins["sy"].get_value() + z * d @ up, 0.0])


def pin_only(scene, *mobs) -> None:
    """Pin to the screen without adding (an animation like Write adds it later)."""
    scene.camera.add_fixed_in_frame_mobjects(*mobs)


# â”€â”€ tweens: tracker values captured when the animation's window opens â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class Lerp(m.UpdateFromAlphaFunc):
    """Move trackers to targets. `log`: trackers interpolated in log space (big zooms).
    `stagger` (0â€¦1): tracker i starts iÂ·stagger of the way in (columns rising left to right)."""

    def __init__(self, pairs, log=(), stagger: float = 0.0, **kw):
        self.pairs = [(t, float(v)) for t, v in pairs]
        self.log = {id(t) for t in log}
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
            if id(t) in self.log:
                t.set_value(float(np.exp(np.log(s) + a * (np.log(v) - np.log(s)))))
            else:
                t.set_value(s + a * (v - s))


def to(tracker, value, **kw):
    return Lerp([(tracker, value)], **kw)


def camera_to(scene, run_time: float = 1.5, log_zoom: bool = False, rate_func=m.smooth, **values):
    """Camera trackers and pin values to targets (inside a beat span or cue)."""
    tr = trackers(scene)
    if "theta" in values:
        values["theta"] = nearest(values["theta"], tr["theta"].get_value())
    pairs = [(tr[k], v) for k, v in values.items() if k in tr]
    return Lerp(pairs, log=[tr["zoom"]] if log_zoom else (), run_time=run_time, rate_func=rate_func)


def preset(p: dict, **over) -> dict:
    return {**p, **over}


CAM_KEYS = ("phi", "theta", "zoom", "focal_distance", *PIN_KEYS)


def go(scene, p: dict, run_time: float = 1.5, **kw):
    """Camera (orientation, zoom and pin) to a preset."""
    return camera_to(scene, run_time=run_time, **kw, **{k: p[k] for k in CAM_KEYS})


# â”€â”€ beats with word cues â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w.lower())


def word_time(speech, key) -> float:
    """Seconds into the speech where `key` starts: a number (seconds), a phrase ("grid hides"),
    "phrase$" for where it ends, or (phrase, offset)."""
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


def speech_of(scene, beat_id):
    b = scene.script.beats[beat_id]
    return scene.speech(b.text, b.voice(scene.base_voice))


def beat(scene, beat_id: str, *anims, at=(), hold: float | None = None):
    """kit.short's beat, plus cues: `at` = [(key, animation), â€¦] starting on a word (word_time).
    One animation per [span] as before (they start on their words and last at least as long)."""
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


def later(t: float, *anims):
    """Animations that start t seconds into a span or cue."""
    a = anims[0] if len(anims) == 1 else AnimationGroup(*anims)
    return Succession(Wait(t), a) if t > 1e-6 else a


# â”€â”€ redraw-on-change holders â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def holder(scene, build, key, pinned: bool = False, add: bool = True):
    """A Group rebuilt by build() whenever key() changes (cheap per-frame check)."""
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
            h.add(new)

    upd(g)
    g.add_updater(upd)
    if add:
        (scene.add_fixed_in_frame_mobjects if pinned else scene.add)(g)
    elif pinned:
        pin_only(scene, g)
    return g


def r3(v) -> float:
    return round(float(v), 3)


# â”€â”€ sounds of our own (kit.sfx has no buzz/clack) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
def buzz(gain_db: float = -26):
    """A dull low buzz ("this fails")."""
    def f(t):
        w = np.sign(np.sin(2 * np.pi * 92 * t)) * 0.5 + 0.5 * np.sin(2 * np.pi * 184 * t)
        return (w * np.minimum(t / 0.01, 1) * np.exp(-t / 0.18)).astype(np.float32)
    return m.Sound.of(f, 0.45).gain(gain_db if __import__("os").environ.get("VID_PROCEDURAL_SFX") != "0" else -150.0)


def clack(pitch: float = 900, gain_db: float = -22):
    """A soft stone clack: a short knock with a little noise."""
    rng = np.random.default_rng(int(pitch))

    def f(t):
        n = rng.standard_normal(len(t)).astype(np.float32)
        e = np.minimum(t / 0.002, 1) * np.exp(-t / 0.035)
        return ((0.7 * np.sin(2 * np.pi * pitch * t) + 0.35 * np.sin(2 * np.pi * pitch * 2.7 * t) + 0.25 * n) * e).astype(np.float32)
    return m.Sound.of(f, 0.25).gain(gain_db if __import__("os").environ.get("VID_PROCEDURAL_SFX") != "0" else -150.0)


# â•â• 3D: the hero block field â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
LAYERS_EXT = np.array(W.hero_layers(-EXT, N + EXT))  # (4, 64, 64): the window is [EXT:EXT+N]
HERO = np.maximum(1, np.round(W.BASE + LAYERS_EXT.sum(0))).astype(int)[EXT:EXT + N, EXT:EXT + N]


def _rgb01(hexc):
    return np.array([int(hexc.lstrip("#")[i: i + 2], 16) / 255 for i in (0, 2, 4)])


def _grey_tint(hs):
    t = (hs - hs.min()) / max(np.ptp(hs), 1)
    g = 0.18 + 0.72 * t
    return np.repeat(g[..., None], 3, 2)


GREY = _grey_tint(HERO)


def _material():
    return three.material(X["material"]["name"], roughness=X["material"]["roughness"])


def part_mesh(hs, j0: int, j1: int, tint=None, mix: float = 0.0, dz: float = 0.0):
    """Rows j0 â€¦ j1-1 of a window height field as one lit mesh, in their world place.
    Built padded to the full window so each part's block jitter never changes."""
    n = hs.shape[0]
    pad = np.zeros_like(hs)
    pad[:, : j1 - j0] = hs[:, j0:j1]
    tpad = None
    if tint is not None:
        tpad = np.zeros_like(tint)
        tpad[:, : j1 - j0] = tint[:, j0:j1]
    if pad.max() <= 0:
        return None
    return _blocks(pad, (-OFF, -OFF + j0 * U, dz), tint=tpad, mix=mix, water=dz == 0.0, rows=j1 - j0)


def _blocks(hs, origin, tint=None, mix=0.0, water=True, rows=None):
    """Sharp PBR strata blocks (blocks.voxels) for a height field, + sea, as one Group."""
    kind = B.column_kinds(hs, hmax=HMAX)
    if water and PB.get("sea"):
        kind = B.add_water(kind, PB["sea"])
        if rows is not None:
            kind[:, rows:] = B.AIR
        kind[hs <= 0] = B.AIR
    parts = B.voxels(kind, U, origin, col_tint=(tint, mix) if tint is not None else None)
    return m.Group(*parts.values()) if parts else None


def ring_mesh(hs_ext):
    """The field around the window (B05.2): the window itself zeroed."""
    h = hs_ext.copy()
    h[EXT:EXT + N, EXT:EXT + N] = 0
    if h.max() <= 0:
        return None
    n = h.shape[0]
    return _blocks(h, (-n * U / 2, -n * U / 2, 0.0))


class Terrain:
    """The hero field in four parts: front (rows < R), cut (row R), rest (rows > R), ring
    (outside the window). Octave weights w0â€¦w3; per part a height scale (0 = gone) and a
    spread (rows within spreadÂ·16 of the cut row show); `floor` 1 keeps a 1-block plane
    (the height map before it rises); grey mixes the height-map shades into front/rest;
    drop lowers the front part (B01.2)."""

    PARTS = {"front": (0, R), "cut": (R, R + 1), "rest": (R + 1, N)}

    def __init__(self, scene, w=(1, 1, 1, 1), front=1.0, cut=1.0, rest=1.0, ring=0.0, spread=1.0,
                 grey=0.0, drop=0.0, floor: int = 0):
        self.scene = scene
        self.w = [m.ValueTracker(float(v)) for v in w]
        self.s = {k: m.ValueTracker(float(v)) for k, v in dict(front=front, cut=cut, rest=rest, ring=ring).items()}
        self.spread = m.ValueTracker(float(spread))
        self.grey = m.ValueTracker(float(grey))
        self.drop = m.ValueTracker(float(drop))
        self.floor = floor
        scene.add(*self.w, *self.s.values(), self.spread, self.grey, self.drop)
        self.holders = {}
        for name in ("front", "cut", "rest"):
            self.holders[name] = holder(scene, lambda name=name: self._build(name), lambda name=name: self._key(name))
        self.holders["ring"] = holder(scene, self._build_ring, self._key_ring)

    def field(self):
        w = np.array([t.get_value() for t in self.w])
        return W.BASE + np.tensordot(w, LAYERS_EXT, 1)  # (64, 64) floats

    def _disp(self, hf, scale, floor):
        h = np.maximum(1, np.round(hf)) if scale >= 0.999 else np.round(np.maximum(1, hf) * scale)
        return np.maximum(h, floor).astype(int)

    def heights(self, name):
        hf = self.field()[EXT:EXT + N, EXT:EXT + N]
        wave = getattr(self, "wave", 0.0)
        s = self.s[name].get_value()
        if wave > 0 and name != "cut" and 1e-3 < s < 0.999:  # rows rise in a wave out from the cut row
            d = np.abs(np.arange(N) - R) / (N / 2)
            sj = np.clip(s * (1 + wave) - wave * d, 0, 1)[None, :]
            h = np.where(sj >= 0.999, np.maximum(1, np.round(hf)), np.round(np.maximum(1, hf) * sj))
            h = np.maximum(h, self.floor).astype(int)
        else:
            h = self._disp(hf, s, self.floor if name != "cut" else 0)
        if name != "cut":
            vis = np.abs(np.arange(N) - R) <= self.spread.get_value() * (N / 2) + 1e-6
            h[:, ~vis] = 0
        return h

    def _key(self, name):
        g = r3(self.grey.get_value()) if name != "cut" else 0
        d = r3(self.drop.get_value()) if name == "front" else 0
        return (self.heights(name).tobytes(), g, d)

    def _build(self, name):
        j0, j1 = self.PARTS[name]
        tint = GREY if name != "cut" else None
        mix = self.grey.get_value() if name != "cut" else 0.0
        dz = -20.0 * self.drop.get_value() ** 2 if name == "front" else 0.0
        if getattr(self, "dry", False) and self.grey.get_value() > 0.5 and dz == 0.0:
            dz = -1e-9  # no sea while the grey height-map floor shows (B05.1)
        return part_mesh(self.heights(name), j0, j1, tint=tint, mix=mix, dz=dz)

    def ring_heights(self):
        s = self.s["ring"].get_value()
        if s <= 1e-3:
            return np.zeros((N + 2 * EXT,) * 2, int)
        return self._disp(self.field(), s, 0)

    def _key_ring(self):
        return self.ring_heights().tobytes()

    def _build_ring(self):
        return ring_mesh(self.ring_heights())

    def scale(self, value, parts=("front", "cut", "rest"), **kw):
        return Lerp([(self.s[p], value) for p in parts], **kw)

    def weights(self, values, **kw):
        return Lerp([(t, v) for t, v in zip(self.w, values)], **kw)


def cut_plane(op: float = 1.0):
    """The translucent cream cut plane along the front face of row R (y = 0)."""
    x0, x1, z1 = -OFF - 0.35, OFF + 0.35, (HMAX + 4) * U
    s = m.Surface(lambda u, v: np.array([u, -0.006, v]), u_range=(x0, x1), v_range=(0, z1),
                  resolution=(1, 1), checkerboard_colors=False)
    s.set_fill(CREAM, opacity=0.10 * op).set_stroke(width=0)
    edge = m.Polygon(*[np.array(p) for p in ([x0, -0.006, 0], [x1, -0.006, 0], [x1, -0.006, z1], [x0, -0.006, z1])],
                     stroke_color=CREAM, stroke_width=2.5, stroke_opacity=0.7 * op, fill_opacity=0)
    return m.Group(s, edge)


def cut_skyline(hs_row=None, width: float = 7):
    """The yellow line along the cut face's skyline (the hero row's block tops)."""
    hs_row = HERO[:, R] if hs_row is None else hs_row
    pts = []
    for i, h in enumerate(hs_row):
        z = (h + 0.04) * U
        pts += [[bx(i), -0.03, z], [bx(i + 1), -0.03, z]]
    return B.tube(B.round_corners(pts, 0.03), NOISE, PB["line_r"])  # glowing tube (unlit + bloom)


# â•â• the cut plane: 2D side view drawn in the world plane y = 0 â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def plane(mob, depth: float = 0.012):
    """Lay a mobject drawn in local 2D (x = world x, y = world z) into the plane y = -depth
    (the camera, side-on, looks from -y)."""
    mob.rotate(np.pi / 2, axis=m.RIGHT, about_point=m.ORIGIN)
    mob.shift(-depth * m.UP)
    return mob


def block_color(k: int, h: int) -> str:
    """Side-view colour of block k (0 = bottom) in a column h tall."""
    if k >= h - 1:
        return W.band_color(h / HMAX)
    if k >= h - X["soil"]:
        return W.shade(W.band_color((k + 1) / HMAX), X["side_lit"])
    return STONE


_col_cache: dict = {}


def column2d(i: int, h: int, op: float, x_of=None, block: float = U):
    key = (i, h, round(op, 2), block, x_of is None)
    c = _col_cache.get(key)
    if c is None:
        x = bx(i + 0.5) if x_of is None else x_of(i)
        c = m.VGroup(*[m.Square(block, fill_color=block_color(k, h), fill_opacity=op, stroke_color=X["edge"],
                                stroke_width=1.2, stroke_opacity=op).move_to([x, (k + 0.5) * block, 0])
                       for k in range(h)])
        plane(c)
        if len(_col_cache) > 6000:
            _col_cache.clear()
        _col_cache[key] = c
    return c


RANDOM = W.random_columns()  # B02.1
COMB = np.random.default_rng([W.SEED, 98]).integers(1, int(W.BASE + W.AMP) + 1, N)  # B02.2: a second roll
RELAXED = W.columns().copy()  # B02.3: the comb settles exactly onto the line (= the hook's cut row)
NEIGHBOURS = (14, 15)


class Columns:
    """The 32 columns along the cut, side view, in the cut plane. Heights tween per column."""

    def __init__(self, scene, heights, op: float = 1.0, highlight=(), hl_op: float = 0.0):
        self.h = [m.ValueTracker(float(v)) for v in heights]
        self.op = m.ValueTracker(op)
        self.hl = tuple(highlight)
        self.hl_op = m.ValueTracker(hl_op)
        scene.add(*self.h, self.op, self.hl_op)
        self.mob = holder(scene, self._build, self._key)

    def ints(self):
        return [max(0, int(round(t.get_value()))) for t in self.h]

    def _key(self):
        return (tuple(self.ints()), round(self.op.get_value(), 2), r3(self.hl_op.get_value()))

    def _build(self):
        op = self.op.get_value()
        g = m.VGroup(*[column2d(i, h, op) for i, h in enumerate(self.ints()) if h > 0])
        a = self.hl_op.get_value()
        if a > 0.01:
            for i in self.hl:
                h = self.ints()[i]
                g.add(plane(m.Rectangle(width=U, height=h * U, stroke_color=CREAM, stroke_width=5, stroke_opacity=a)
                            .move_to([bx(i + 0.5), h * U / 2, 0]), depth=0.02))
        return g

    def to(self, target, stagger: float = 0.0, **kw):
        return Lerp([(t, float(v)) for t, v in zip(self.h, target)], stagger=stagger, **kw)


# â”€â”€ the noise line â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
PROF_X = W.profile([0])[0]
PROF_Y = [W.profile([k])[1] for k in range(4)]


def prof(w, x0: float = 0.0, x1: float = N, n: int | None = None):
    """(xs, heights above the plain) of the weighted octave sum along the cut, x0â€¦x1 blocks."""
    n = n or max(3, int(420 * (x1 - x0) / N))
    xs = np.linspace(x0, x1, n)
    ys = sum(wk * np.interp(xs, PROF_X, yk) for wk, yk in zip(w, PROF_Y))
    return xs, ys


class Curve:
    """A line along the cut: BASE + weighted octaves, drawn x0â€¦x1, colour mixing a -> b."""

    def __init__(self, scene, w=(1, 0, 0, 0), color=NOISE, color_b=None, op: float = 1.0, width: float = 6,
                 x0: float = 0.0, x1: float = N, depth: float = 0.03, mix: float = 0.0):
        self.w = [m.ValueTracker(float(v)) for v in w]
        self.op, self.x0, self.x1, self.mix = (m.ValueTracker(float(v)) for v in (op, x0, x1, mix))
        self.width = m.ValueTracker(float(width))
        self.a, self.b = color, color_b or color
        self.depth = depth
        scene.add(*self.w, self.op, self.x0, self.x1, self.mix, self.width)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.w, self.op, self.x0, self.x1, self.mix, self.width))

    def _build(self):
        op, x0, x1 = self.op.get_value(), self.x0.get_value(), self.x1.get_value()
        if op < 0.005 or x1 - x0 < 0.02:
            return None
        xs, ys = prof([t.get_value() for t in self.w], x0, x1)
        pts = [[bx(x), bz(W.BASE + y), 0] for x, y in zip(xs, ys)]
        col = m.interpolate_color(m.ManimColor(self.a), m.ManimColor(self.b), self.mix.get_value())
        v = m.VMobject(stroke_color=col, stroke_width=self.width.get_value(), stroke_opacity=op).set_points_smoothly(pts)
        return plane(v, self.depth)

    def weights(self, values, **kw):
        return Lerp([(t, v) for t, v in zip(self.w, values)], **kw)


def curve_screen(w, x0=0.0, x1=N, base_w=None, color=NOISE, width=6, n=None):
    """The same line as a pinned 2D polyline at the SIDE camera (drops from TOP onto it)."""
    xs, ys = prof(w, x0, x1, n)
    if base_w is not None:
        ys = ys + prof(base_w, x0, x1, n)[1]
    pts = [scr(x, W.BASE + y) for x, y in zip(xs, ys)]
    return m.VMobject(stroke_color=color, stroke_width=width).set_points_smoothly(pts)


# â”€â”€ S03: the lattice along the zero line â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
LAT_X = [W.CELL // 2 + W.CELL * k for k in range(4)]  # blocks 4, 12, 20, 28 (the window starts mid-cell)
G = W.slopes((W.ORIGIN[1] + R) // W.CELL, (W.ORIGIN[0] + W.CELL // 2) // W.CELL, 3)
DYDX = W.AMP / W.CELL  # rise per block of a unit gradient
ZERO = W.BASE  # the zero line's height in blocks
RAMP_CLIP = 6.5  # blocks
S03V = preset(SIDE, zoom=1.1, px=0.0, pz=bz(ZERO), sx=CX, sy=0.4)  # the zero line framing of S03
CELLV = preset(SIDE, zoom=2.4, px=bx(16), pz=bz(ZERO + 1.5), sx=CX, sy=0.2)  # pushed in on cell 12â€¦20


def lattice_point(k: int):
    return np.array([bx(LAT_X[k]), bz(ZERO), 0.0])


def axis_line(op: float = 1.0):
    return plane(m.Line([bx(0), bz(ZERO), 0], [bx(N), bz(ZERO), 0], color=MUTED, stroke_width=3, stroke_opacity=op), 0.02)


def ticks():
    return m.VGroup(*[plane(m.Line(lattice_point(k) + 0.14 * m.DOWN, lattice_point(k) + 0.14 * m.UP, color=MUTED,
                                   stroke_width=4), 0.02) for k in range(4)])


def slope_angle(k: int) -> float:
    return float(np.arctan(G[k] * DYDX))


class Slopes:
    """The four gradient arrows (angle trackers: they spin up and settle) and their ramps
    (length trackers 0â€¦1: an arrow grows both ways into a ramp through its tick)."""

    def __init__(self, scene, ang=None, arrow_op=0.0, ramp_len=0.0, ramp_op=0.7):
        ang = [np.pi / 2] * 4 if ang is None else ang
        self.ang = [m.ValueTracker(float(a)) for a in ang]
        self.aop = [m.ValueTracker(float(arrow_op)) for _ in range(4)]
        self.rlen = [m.ValueTracker(float(ramp_len)) for _ in range(4)]
        self.rop = [m.ValueTracker(float(ramp_op)) for _ in range(4)]
        scene.add(*self.ang, *self.aop, *self.rlen, *self.rop)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.ang, *self.aop, *self.rlen, *self.rop))

    def _build(self):
        g = m.VGroup()
        for k in range(4):
            p = lattice_point(k)
            L, rop = self.rlen[k].get_value(), self.rop[k].get_value()
            if L > 0.005 and rop > 0.005:
                # L = 1: a whole cell each way, clipped at Â±RAMP_CLIP blocks of rise (steep ones leave the view)
                reach = min(W.CELL * L, RAMP_CLIP / max(abs(G[k] * DYDX), 1e-6))
                d = np.array([1.0, G[k] * DYDX, 0]) * reach * U
                g.add(plane(m.Line(p - d, p + d, color=SLOPE, stroke_width=4, stroke_opacity=rop), 0.025))
            op = self.aop[k].get_value()
            if op > 0.005:
                a = self.ang[k].get_value()
                d = 0.5 * np.array([np.cos(a), np.sin(a), 0])
                g.add(plane(m.Arrow(p - 0.25 * d, p + d, buff=0, color=SLOPE, stroke_width=7, stroke_opacity=op,
                                    fill_opacity=op, max_tip_length_to_length_ratio=0.32), 0.03))
        return g if len(g) else None


def scurve_inset():
    """Perlin's 1983 S-curve, shape only (TOP right, pinned): box, curve, and the riding dot's path."""
    box = m.Rectangle(width=1.5, height=1.1, stroke_color=MUTED, stroke_width=2)
    ts = np.linspace(0, 1, 40)
    pts = [[(t - 0.5) * 1.3, (W.fade(t) - 0.5) * 0.9, 0] for t in ts]
    c = m.VMobject(stroke_color=CREAM, stroke_width=4).set_points_smoothly(pts)
    g = m.VGroup(box, c)
    x0, y0, x1, y1 = layout.TOP.units
    g.move_to([x1 - 0.95, (y0 + y1) / 2, 0])
    return g


# â”€â”€ S04: octave strips (pinned, TOP) and bars â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
STRIP_X0 = scr(0, 0)[0]
STRIP_K = 0.35  # strips are a schematic: heights at 35 % (a diagram, not the terrain)


def strip_y(row: float, spacing: float = 1.0, drop: float = 0.0) -> float:
    h = (TOP_Y1 - TOP_Y0) / 4
    return (TOP_Y0 + TOP_Y1) / 2 + (1.5 - row) * h * spacing - drop


def strip_line(k: int, y0: float, op: float = 1.0, width: float = 4):
    pts = [[STRIP_X0 + x * U, y0 + y * U * STRIP_K, 0] for x, y in zip(PROF_X, PROF_Y[k])]
    return m.VMobject(stroke_color=OCT[k], stroke_width=width, stroke_opacity=op).set_points_smoothly(pts)


class Strips:
    """The four octave strips in TOP with their numbers; per-strip draw (0â€¦1) and opacity,
    a common row spacing (B04.5 tightens it)."""

    def __init__(self, scene, draw=(0, 0, 0, 0), op=(1, 1, 1, 1), spacing: float = 1.0, drop: float = 0.0):
        self.drop = drop  # QA: S04 lowers the stack out of the strict top band
        self.draw = [m.ValueTracker(float(v)) for v in draw]
        self.op = [m.ValueTracker(float(v)) for v in op]
        self.spacing = m.ValueTracker(spacing)
        scene.add(*self.draw, *self.op, self.spacing)
        self.mob = holder(scene, self._build, self._key, pinned=True)

    def y(self, k):
        return strip_y(k, self.spacing.get_value(), self.drop)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.draw, *self.op, self.spacing))

    def _build(self):
        g = m.VGroup()
        for k in range(4):
            d, op = self.draw[k].get_value(), self.op[k].get_value()
            if d < 0.005 or op < 0.005:
                continue
            y0 = self.y(k)
            line = strip_line(k, y0, op)
            if d < 0.999:
                line.pointwise_become_partial(line.copy(), 0, d)
            lab = T(f"{k + 1}", 36, OCT[k]).set_opacity(op * min(1, d * 3)).next_to([STRIP_X0, y0, 0], m.LEFT, buff=0.14)
            g.add(line, lab)
        return g if len(g) else None

    def show(self, k, **kw):
        return Lerp([(self.draw[k], 1.0), (self.op[k], 1.0)], **kw)

    def ops(self, values, **kw):
        return Lerp([(t, v) for t, v in zip(self.op, values)], **kw)


BAR_UNIT = 2.6


def bar_rects():
    by = (TOP_Y0 + TOP_Y1) / 2 + 0.25
    bars, x = m.VGroup(), STRIP_X0
    for k in range(4):
        w = BAR_UNIT / 2 ** k
        bars.add(m.Rectangle(width=w, height=0.46, fill_color=OCT[k], fill_opacity=0.9, stroke_color=BG,
                             stroke_width=2).move_to([x + w / 2, by, 0]))
        x += w
    return bars, by


# â•â• S06: the vertical slice (in the plane y = 0, true block size) â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
SL_COLS, SL_ROWS = 72, 96  # cells of 4 Ã— 4 blocks (finer than the board's 12: the overhangs read)
CW = 4 * U
SL_W, SL_H = SL_COLS * CW, SL_ROWS * CW
SLX0 = -SL_W / 2
SLZ0 = (W.Y_MIN - W.SEA) * U  # Y 63 (sea level) at z = 0


def y_z(Y: float) -> float:
    return (Y - W.SEA) * U


FULL = preset(SIDE, zoom=layout.to_units(0, 520)[1] - layout.to_units(0, 1300)[1], px=0.0,
              pz=SLZ0 + SL_H / 2, sx=layout.to_units(542.5, 0)[0], sy=layout.to_units(0, 910)[1])
FULL["zoom"] = FULL["zoom"] / SL_H  # the whole slice (Y -64â€¦320) in 780 px
BAND = preset(SIDE, zoom=FULL["zoom"] * 1.75, px=0.0, pz=y_z(90), sx=CORE[0], sy=CORE[1])  # Y â‰ˆ -10â€¦190
CLIFF = preset(SIDE, zoom=1.6, px=0.0, pz=bz(9), sx=CORE[0], sy=CORE[1])


def _rgb(h):
    return np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], float)


D_NOISE = W.slice_density(SL_COLS, SL_ROWS, tilt=0.0, noise=1.0)  # the 3D noise alone


def tilt_term(peak: float):
    return W.slice_density(SL_COLS, SL_ROWS, tilt=1.0, noise=0.0, peak=peak)


class Slice:
    """Density = noiseÂ·n3 + loÂ·(tilt, solid part) + hiÂ·(tilt, air part); colours: field (warm
    positive, blue negative) -> stone/air (pos, neg) -> water in air below `wlevel`."""

    UP = 10  # texture upscale (crisp cells)

    def __init__(self, scene, noise=1.0, lo=0.0, hi=0.0, peak=0.0, fill=1.0, pos=0.0, neg=0.0, water=0.0, op=1.0,
                 wlevel: float = -20.0):
        self.t = {k: m.ValueTracker(float(v)) for k, v in
                  dict(noise=noise, lo=lo, hi=hi, peak=peak, fill=fill, pos=pos, neg=neg, water=water, op=op).items()}
        self.wlevel = wlevel
        scene.add(*self.t.values())
        self._peak_cache = {}
        self.img = m.ImageMobject(self._texture())
        self.img.scale(SL_H / self.img.height)
        self.img.rotate(np.pi / 2, axis=m.RIGHT)
        self.img.move_to([0.0, 0.0, SLZ0 + SL_H / 2])
        self._k = self._key()
        self.img.add_updater(self._upd)
        scene.add(self.img)

    def v(self, k):
        return self.t[k].get_value()

    def density(self):
        pk = round(self.v("peak"), 3)
        tt = self._peak_cache.get(pk)
        if tt is None:
            tt = self._peak_cache[pk] = tilt_term(pk)
        return self.v("noise") * D_NOISE + self.v("lo") * np.maximum(tt, 0) + self.v("hi") * np.minimum(tt, 0)

    def _key(self):
        return tuple(r3(t.get_value()) for t in self.t.values()) + (self.wlevel,)

    def _texture(self):
        d = self.density()
        t = np.clip(d / 0.9, -1, 1)[..., None]
        pos, neg, mid = _rgb(STONE), _rgb("#2F4A7A"), _rgb("#1A2236")
        field = np.where(t > 0, mid * (1 - t) + pos * t, mid * (1 + t) + neg * (-t))
        solid = d > 0
        a_pos, a_neg = self.v("pos"), self.v("neg")
        arr = np.where(solid[..., None], field * (1 - a_pos) + _rgb(STONE) * a_pos,
                       field * (1 - a_neg) + _rgb(X["air"]) * a_neg)
        Ys = W.Y_MIN + (np.arange(SL_ROWS) + 0.5) / SL_ROWS * (W.Y_MAX - W.Y_MIN)
        wet = (~solid) & (Ys[:, None] < self.wlevel)
        aw = self.v("water")
        arr = np.where(wet[..., None], arr * (1 - aw) + _rgb(X["water"]) * aw, arr)
        # fill: rows reveal bottom to top with a soft edge
        f = self.v("fill")
        r = np.arange(SL_ROWS)[:, None, None]
        reveal = np.clip((f * (SL_ROWS + 12) - r) / 12, 0, 1)
        op = self.v("op") * reveal
        arr = arr * op + _rgb(BG) * (1 - op)
        arr = arr[::-1]  # top row first
        a = np.repeat(np.repeat(arr, self.UP, 0), self.UP, 1)
        rgba = np.concatenate([a, np.full(a.shape[:2] + (1,), 255.0)], 2).clip(0, 255).astype(np.uint8)
        rgba.setflags(write=False)
        return rgba

    def _upd(self, img):
        k = self._key()
        if k != self._k:
            self._k = k
            img.paint = img.paint.but(texture=self._texture())

    def to(self, **values):
        kw = {k: values.pop(k) for k in ("run_time", "rate_func") if k in values}
        return Lerp([(self.t[k], v) for k, v in values.items()], **kw)


def cell_xz(c: float, r: float):
    return SLX0 + c * CW, SLZ0 + r * CW


def _runs(mask):
    """Runs of True along axis 1: (row, start, stop)."""
    out = []
    for i, row in enumerate(mask):
        j = 0
        n = len(row)
        while j < n:
            if row[j]:
                k = j
                while k < n and row[k]:
                    k += 1
                out.append((i, j, k))
                j = k
            else:
                j += 1
    return out


def ground_edges(solid):
    """Boundary edges between solid and air (the zero surface): horizontal tops/bottoms and
    vertical sides, merged into runs. Returns lists of ((x0, z0), (x1, z1))."""
    s = solid
    rows, cols = s.shape
    segs = []
    pad = np.zeros((rows + 1, cols), bool)
    pad[:rows] = s
    top = s & ~pad[1:]  # solid with air (or the slice top) above
    top[-1] = False
    for r, a, b in _runs(top):
        segs.append((cell_xz(a, r + 1), cell_xz(b, r + 1)))
    bot = s[1:] & ~s[:-1]  # solid with air below
    for r, a, b in _runs(bot):
        segs.append((cell_xz(a, r + 1), cell_xz(b, r + 1)))
    side = s[:, 1:] != s[:, :-1]  # between column c and c+1
    for c, a, b in _runs(side.T):
        segs.append((cell_xz(c + 1, a), cell_xz(c + 1, b)))
    return segs


def underside_edges(solid):
    """The undersides of overhang lips: solid cells over air that opens sideways to the sky."""
    rows, cols = solid.shape
    sky = np.zeros_like(solid)
    for c in range(cols):
        for r in range(rows - 1, -1, -1):
            if solid[r, c]:
                break
            sky[r, c] = True
    mark = np.zeros_like(solid)
    for r in range(rows - 1):
        for c in range(cols):
            if not solid[r, c] and solid[r + 1, c] and ((c > 0 and sky[r, c - 1]) or (c + 1 < cols and sky[r, c + 1])):
                mark[r, c] = True
    return [(cell_xz(a, r + 1), cell_xz(b, r + 1)) for r, a, b in _runs(mark)]


def seg_mob(segs, color, width, op, depth=0.03):
    if not segs or op < 0.005:
        return None
    g = m.VGroup(*[m.Line([a[0], a[1], 0], [b[0], b[1], 0], color=color, stroke_width=width, stroke_opacity=op)
                   for a, b in segs])
    return plane(g, depth)


class Ground:
    """The yellow zero line of a Slice (live) and the red overhang undersides."""

    def __init__(self, scene, sl: Slice, op=0.0, draw=1.0, marks=0.0):
        self.sl = sl
        self.op, self.draw, self.marks = m.ValueTracker(op), m.ValueTracker(draw), m.ValueTracker(marks)
        scene.add(self.op, self.draw, self.marks)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return self.sl._key() + (r3(self.op.get_value()), r3(self.draw.get_value()), r3(self.marks.get_value()))

    def _build(self):
        solid = self.sl.density() > 0
        g = m.VGroup()
        op = self.op.get_value()
        segs = ground_edges(solid)
        d = self.draw.get_value()
        if d < 0.999:  # draws in left to right
            xcut = SLX0 + d * SL_W
            segs = [s for s in segs if min(s[0][0], s[1][0]) <= xcut]
        a = seg_mob(segs, NOISE, 4, op)
        if a is not None:
            g.add(a)
        b = seg_mob(underside_edges(solid), RED, 11, self.marks.get_value(), 0.04)
        if b is not None:
            g.add(b)
        return g if len(g) else None


def slice_frame(op=1.0):
    return plane(m.Rectangle(width=SL_W, height=SL_H, stroke_color=MUTED, stroke_width=2.5, stroke_opacity=op)
                 .move_to([0, SLZ0 + SL_H / 2, 0]), 0.01)


class YAxis:
    """Pinned Y axis at a fixed screen x; ticks follow the camera (labels stay readable)."""

    X_SCREEN = layout.to_units(205, 0)[0]

    def __init__(self, scene, ticks=(-64, 63, 320), op=0.0):
        self.scene = scene
        self.op = m.ValueTracker(op)
        self.extra = {}  # Y -> opacity tracker (Y 256)
        scene.add(self.op)
        self.base = list(ticks)
        self.mob = holder(scene, self._build, self._key, pinned=True)

    def add_tick(self, Y):
        t = m.ValueTracker(0.0)
        self.scene.add(t)
        self.extra[Y] = t
        return t

    def _key(self):
        cam = self.scene.camera
        return (r3(self.op.get_value()), r3(cam.zoom_tracker.get_value()), r3(self.scene.pins["pz"].get_value()),
                r3(self.scene.pins["sy"].get_value())) + tuple(r3(t.get_value()) for t in self.extra.values())

    def _y(self, Y):
        return to_screen(self.scene, [0.0, 0.0, y_z(Y)])[1]

    def _build(self):
        op = self.op.get_value()
        if op < 0.005:
            return None
        x = self.X_SCREEN
        lo, hi = layout.to_units(0, 1330)[1], layout.to_units(0, 470)[1]
        y0, y1 = max(self._y(W.Y_MIN), lo), min(self._y(W.Y_MAX), hi)
        g = m.VGroup(m.Line([x, y0, 0], [x, y1, 0], color=MUTED, stroke_width=3, stroke_opacity=op))
        items = [(Y, MUTED, op) for Y in self.base] + [(Y, NOISE, op * t.get_value()) for Y, t in self.extra.items()]
        for Y, c, o in items:
            y = self._y(Y)
            if o < 0.005 or not (lo - 0.01 <= y <= hi + 0.01):
                continue
            g.add(m.Line([x - 0.14, y, 0], [x + 0.06, y, 0], color=c, stroke_width=4, stroke_opacity=o))
            lab = T(f"Y {Y}", 34, c).set_opacity(o)
            lab.next_to([x - 0.14, y, 0], m.LEFT, buff=0.08)
            bgr = m.Rectangle(width=lab.width + 0.12, height=lab.height + 0.08, fill_color=BG, fill_opacity=0.75 * o,
                              stroke_width=0).move_to(lab)
            g.add(bgr, lab)
        return g


# â”€â”€ S06: the B06.1 cliff (true block size, in the plane) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
CLIFF_BASE = [10, 11, 12, 13, 14, 15, 16, 17, 18, 18, 17, 6, 5, 5, 4, 4, 4, 4]
CLIFF_LIP = [(i, k) for i in (11, 12, 13) for k in (range(14, 18) if i < 13 else range(15, 17))]
CLIFF_COL = 12  # the column with two tops (5 and 18)
CLIFF_HMAX = 18


def cliff_x(i: float) -> float:
    return (i - len(CLIFF_BASE) / 2 + 0.5) * U


def cliff_block(i, k, op=1.0):
    col = W.band_color((k + 1) / CLIFF_HMAX) if k >= 2 else STONE
    if (i, k) not in CLIFF_LIP and k >= CLIFF_BASE[i] - X["soil"]:
        col = W.shade(W.band_color((k + 1) / CLIFF_HMAX), X["side_lit"])
    if (i, k) not in CLIFF_LIP and k == CLIFF_BASE[i] - 1:
        col = W.band_color((k + 1) / CLIFF_HMAX)
    if (i, k) in CLIFF_LIP:
        col = STONE if k < max(kk for ii, kk in CLIFF_LIP if ii == i) else W.band_color((k + 1) / CLIFF_HMAX)
    if (i, k) not in CLIFF_LIP and k < CLIFF_BASE[i] - X["soil"]:
        col = STONE
    return m.Square(U, fill_color=col, fill_opacity=op, stroke_color=X["edge"], stroke_width=1.2,
                    stroke_opacity=op).move_to([cliff_x(i), (k + 0.5) * U, 0])


class Cliff:
    def __init__(self, scene, rise=0.0, lip=0.0, op=1.0):
        self.rise, self.lip, self.op = m.ValueTracker(rise), m.ValueTracker(lip), m.ValueTracker(op)
        scene.add(self.rise, self.lip, self.op)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return (round(self.rise.get_value() * CLIFF_HMAX), round(self.lip.get_value() * len(CLIFF_LIP)),
                round(self.op.get_value(), 2))

    def _build(self):
        rk, lk, op = self._key()
        if op < 0.005 or rk == 0:
            return None
        g = m.VGroup()
        for i, h in enumerate(CLIFF_BASE):
            for k in range(min(h, rk)):
                g.add(cliff_block(i, k, op))
        for (i, k) in CLIFF_LIP[:lk]:
            g.add(cliff_block(i, k, op))
        return plane(g)


# â”€â”€ S06: maps, splines, dials (pinned) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MAP_NAMES = [("Continentalness", Q("cont")), ("Erosion", Q("erosion")), ("Peaks & valleys", Q("pv"))]
MAP_HINTS = ["coast â†’ inland", "rugged â†’ flat", "rivers â†’ ridges"]
DIAL_NAMES = ["height", "steepness", "jaggedness"]
ROW_Y = [layout.to_units(0, 330 + 235 * k)[1] for k in range(3)]
TILE_X = STRIP_X0 + 0.6
TILE_H = 1.1
SP_X, DIAL_X = -0.6, 1.75


def image(arr, height, center, cell=4):
    """A pinned-ready image. arr: (rows, cols, 3) floats 0â€“255, row 0 at the TOP."""
    a = np.repeat(np.repeat(arr, cell, 0), cell, 1)
    rgba = np.concatenate([a, np.full(a.shape[:2] + (1,), 255.0)], 2).clip(0, 255).astype(np.uint8)
    im = m.ImageMobject(rgba)
    im.scale(height / im.height)
    im.move_to(center)
    return im


def heat(field, hue, lo="#141B2E"):
    t = (field - field.min()) / (np.ptp(field) + 1e-9)
    return _rgb(lo)[None, None] * (1 - t[..., None]) + _rgb(hue)[None, None] * t[..., None]


def noise_field(octave_seed, n=24, freq=0.12, octaves=4):
    ii = np.arange(n)
    Xg, Yg = np.meshgrid(ii, ii)
    return sum(0.5 ** k * W.perlin2(Xg * freq * 2 ** k + 0.37, Yg * freq * 2 ** k + 0.61, octave_seed + k)
               for k in range(octaves))


def map_tile(k, hue=None, height=TILE_H, center=None):
    f = noise_field(20 + 5 * k)
    return image(heat(f, hue or "#C8CED8"), height, [TILE_X, ROW_Y[k], 0] if center is None else center)


SPLINE_SHAPES = [lambda x: 1 / (1 + np.exp(-12 * (x - 0.45))), lambda x: 1 - x ** 0.6,
                 lambda x: np.abs(np.sin(np.pi * x * 1.5)) * x]


def spline_plot(k, w=1.5, h=0.62):
    center = np.array([SP_X, ROW_Y[k] - 0.15, 0])
    box = m.Rectangle(width=w, height=h, stroke_color=MUTED, stroke_width=2).move_to(center)
    xs = np.linspace(0, 1, 40)
    pts = [center + np.array([(x - 0.5) * w * 0.9, (y - 0.5) * h * 0.85, 0]) for x, y in zip(xs, SPLINE_SHAPES[k](xs))]
    return m.VGroup(box, m.VMobject(stroke_color=MAP_NAMES[k][1], stroke_width=4).set_points_smoothly(pts))


class Dial:
    """A half-circle dial with a needle (tracker 0â€¦1) and a name under it; pinned, movable."""

    def __init__(self, scene, label, center, frac=0.15, op=0.0, label_dx=0.0):
        self.label_dx = label_dx  # QA: S06 nudges names left of the button rail
        self.c = [m.ValueTracker(float(v)) for v in center[:2]]
        self.frac, self.op = m.ValueTracker(frac), m.ValueTracker(op)
        self.label = label
        scene.add(*self.c, self.frac, self.op)
        self.mob = holder(scene, self._build, self._key, pinned=True)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.c, self.frac, self.op))

    def _build(self):
        op = self.op.get_value()
        if op < 0.005:
            return None
        c = np.array([self.c[0].get_value(), self.c[1].get_value(), 0])
        arc = m.Arc(radius=0.42, start_angle=np.pi, angle=-np.pi, color=MUTED, stroke_width=6, stroke_opacity=op)
        arc.move_arc_center_to(c)
        a = np.pi * (1 - self.frac.get_value())
        needle = m.Line(c, c + 0.38 * np.array([np.cos(a), np.sin(a), 0]), color=CREAM, stroke_width=5, stroke_opacity=op)
        hub = m.Dot(c, radius=0.05, color=CREAM, fill_opacity=op)
        lab = T(self.label, 30, MUTED).set_opacity(op).next_to(c, m.DOWN, buff=0.1)
        return m.VGroup(arc, needle, hub, lab)

    def move(self, center, **kw):
        return Lerp([(self.c[0], center[0]), (self.c[1], center[1])], **kw)


def cross(size=0.6):
    return m.VGroup(m.Line([-size / 2, -size / 2, 0], [size / 2, size / 2, 0], color=RED, stroke_width=11),
                    m.Line([-size / 2, size / 2, 0], [size / 2, -size / 2, 0], color=RED, stroke_width=11))


def hero_tile(height=1.25, center=None):
    """The hero height map, grey, top-down (pinned, B05.1)."""
    t = (HERO - HERO.min()) / np.ptp(HERO)
    arr = np.repeat((0.18 + 0.72 * t)[..., None] * 255, 3, 2)[:, ::-1].transpose(1, 0, 2)
    return image(arr, height, TOP_C if center is None else center, cell=6)


# â•â• 3D rework helpers (S01/S02 rebuild) â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•
def ease_out_back(s: float = 1.2):
    """Overshoot-then-settle rate func with strength s (shots3d: ease_out_back(1.2))."""
    def f(t):
        t = t - 1.0
        return 1 + (s + 1) * t ** 3 + s * t ** 2
    return f


def skyline_pts(hs_row=None, y: float = -0.03):
    hs_row = HERO[:, R] if hs_row is None else hs_row
    pts = []
    for i, h in enumerate(hs_row):
        z = (h + 0.04) * U
        pts += [[bx(i), y, z], [bx(i + 1), y, z]]
    return B.round_corners(pts, 0.03)


def partial_tube(pts, frac: float, color=None, radius=None, opacity: float = 1.0):
    """The first `frac` (by arc length) of a polyline as a glowing tube (Create can't draw meshes)."""
    p = np.asarray(pts, float)
    if frac <= 1e-3 or opacity <= 0.005:
        return None
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    L = frac * cum[-1]
    k = int(np.searchsorted(cum, L))
    if k >= len(p):
        q = p
    else:
        a = (L - cum[k - 1]) / max(seg[k - 1], 1e-9)
        q = np.vstack([p[:k], p[k - 1] + a * (p[k] - p[k - 1])])
    if len(q) < 2:
        return None
    return B.tube(q, color or NOISE, radius or PB["line_r"], opacity=opacity)


class Skyline:
    """The yellow cut-skyline tube drawn by tracker `draw` (0â€¦1), opacity `op`."""

    def __init__(self, scene, hs_row=None, draw=0.0, op=1.0):
        self.pts = skyline_pts(hs_row)
        self.draw, self.op = m.ValueTracker(float(draw)), m.ValueTracker(float(op))
        scene.add(self.draw, self.op)
        self.mob = holder(scene, lambda: partial_tube(self.pts, self.draw.get_value(), opacity=self.op.get_value()),
                          lambda: (r3(self.draw.get_value()), round(self.op.get_value(), 2)))


class Row3D:
    """The 32 cut-row columns as real lit strata blocks (one row deep, y 0â€¦U), heights per column
    tween via trackers (blocks rise out of the slab: the mesh is rebuilt per integer height
    change, never scaled). Optional cream outline tubes on the front faces of `highlight`."""

    def __init__(self, scene, heights, highlight=(), hl_op: float = 0.0):
        self.h = [m.ValueTracker(float(v)) for v in heights]
        self.hl = tuple(highlight)
        self.hl_op = m.ValueTracker(hl_op)
        scene.add(*self.h, self.hl_op)
        self.mob = holder(scene, self._build, self._key)

    def ints(self):
        return [max(0, int(round(t.get_value()))) for t in self.h]

    def _key(self):
        return (tuple(self.ints()), round(self.hl_op.get_value(), 2))

    def _build(self):
        hs = np.array(self.ints(), int)[:, None]
        g = m.Group()
        if hs.max() > 0:
            parts = B.voxels(B.column_kinds(hs, hmax=HMAX), U, (-OFF, 0.0, 0.0))
            g.add(*parts.values())
        a = self.hl_op.get_value()
        if a > 0.01:
            for i in self.hl:
                h = self.ints()[i]
                x0, x1, z1 = bx(i) + 0.01, bx(i + 1) - 0.01, h * U
                # subtle: a soft cream cap on the column top, faint thin sides (full-height bright
                # tubes read as white bars)
                g.add(B.tube([[x0, -0.02, z1], [x1, -0.02, z1]], CREAM, 0.012, opacity=0.75 * a))
                for xs in (x0, x1):
                    g.add(B.tube([[xs, -0.02, max(z1 - 3 * U, 0.01)], [xs, -0.02, z1]], CREAM, 0.006,
                                 opacity=0.25 * a))
        return g

    def to(self, target, stagger: float = 0.0, **kw):
        return Lerp([(t, float(v)) for t, v in zip(self.h, target)], stagger=stagger, **kw)


def ghost_line(op: float = 0.45, y: float = -0.05):
    """The final octave sum along the cut as a faint yellow tube (B02.3 preview)."""
    xs, ys = prof((1, 1, 1, 1))
    pts = [[bx(x), y, bz(W.BASE + v)] for x, v in zip(xs[::3], ys[::3])]
    return B.tube(pts, NOISE, PB["line_r"] * 0.8, opacity=op)


# ══ 3D rework helpers (S03/S04 rebuild) ══════════════════════════════════════════════════
YL = -U / 2 - 0.012  # the lines' plane: just in front of the posts / row front faces
ZL = bz(ZERO)  # the zero line's world height


def hexmix(a, b, t: float, lift: float = 1.0) -> str:
    c = np.clip((B._rgb(a) * (1 - t) + B._rgb(b) * t) * lift, 0, 1)
    return "#" + "".join(f"{int(round(v * 255)):02X}" for v in c)


def light_levels(scene, st: dict, **start):
    """Trackers driving the rig's intensities (key, rim, env) and the exposure; values come from
    the saved state (key_i, rim_i, env_i, exposure) so seams match. Lights are never added here."""
    cam = scene.camera
    lv = {}
    for name in ("key", "rim", "env"):
        light = scene.lights[name]
        t = m.ValueTracker(float(st.get(f"{name}_i", start.get(name, light.intensity))))
        light.intensity = t.get_value()
        light.add_updater(lambda l, t=t: setattr(l, "intensity", t.get_value()))
        lv[name] = t
    ex = m.ValueTracker(float(st.get("exposure", start.get("exposure", PB["exposure"]))))
    cam.exposure = ex.get_value()
    ex.add_updater(lambda t: setattr(cam, "exposure", t.get_value()))
    lv["exposure"] = ex
    scene.add(*lv.values())
    return lv


def light_state(lv) -> dict:
    return {("exposure" if k == "exposure" else f"{k}_i"): t.get_value() for k, t in lv.items()}


def glow_light(scene, color=NOISE, radius: float = 2.6):
    """A point light (L5/L6 slot) added at the scene's start with intensity 0; `it` tracker drives
    it and `at` (a callable -> world point) moves it each frame."""
    lamp = m.PointLight(np.array([0.0, -0.4, 1.0]), color=color, intensity=0.0, radius=radius)
    it = m.ValueTracker(0.0)
    lamp.at = None

    def upd(l):
        l.intensity = it.get_value()
        if l.at is not None:
            l.move_to(l.at())
    lamp.add_updater(upd)
    scene.add(lamp, it)
    return lamp, it


def plinth(z_top: float = -0.004, w: float = 6.6, d: float = 1.2):
    """The S03/S04 ground stage: dark semi-glossy plinth strip (catches the yellow light pool)."""
    s = B.ground_slab(w, d, PB.get("plinth", "#141B2E"), z=z_top, thick=0.3)
    s.set_material(m.Material(metallic=0.0, roughness=0.7, reflectance=0.2))
    return s


class Tube3D:
    """A glowing tube along the cut (plane y = YL): BASE + weighted octaves, drawn x0…x1 blocks,
    lifted dz (scene units), colour a -> b by `mix`, brightness `lift`, radius."""

    def __init__(self, scene, w=(1, 0, 0, 0), color=NOISE, color_b=None, op: float = 1.0, x0: float = 0.0,
                 x1: float = N, dz: float = 0.0, mix: float = 0.0, radius: float | None = None, lift: float = 1.0,
                 y: float = YL, samples: int = 220):
        self.w = [m.ValueTracker(float(v)) for v in w]
        self.op, self.x0, self.x1, self.dz, self.mix, self.lift = (
            m.ValueTracker(float(v)) for v in (op, x0, x1, dz, mix, lift))
        self.r = m.ValueTracker(float(radius or PB["line_r"]))
        self.a, self.b, self.y, self.samples = color, color_b or color, y, samples
        scene.add(*self.w, self.op, self.x0, self.x1, self.dz, self.mix, self.lift, self.r)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.w, self.op, self.x0, self.x1, self.dz, self.mix, self.lift, self.r))

    def z_at(self, x: float) -> float:
        _, ys = prof([t.get_value() for t in self.w], x, x + 1e-3, 2)
        return bz(W.BASE + ys[0]) + self.dz.get_value()

    def head(self):
        x = self.x1.get_value()
        return np.array([bx(x), self.y, self.z_at(x)])

    def _build(self):
        op, x0, x1 = self.op.get_value(), self.x0.get_value(), self.x1.get_value()
        if op < 0.005 or x1 - x0 < 0.02:
            return None
        n = max(3, int(self.samples * (x1 - x0) / N))
        xs, ys = prof([t.get_value() for t in self.w], x0, x1, n)
        dz = self.dz.get_value()
        pts = [[bx(x), self.y, bz(W.BASE + v) + dz] for x, v in zip(xs, ys)]
        col = hexmix(self.a, self.b, self.mix.get_value(), self.lift.get_value())
        return B.tube(pts, col, self.r.get_value(), opacity=op)

    def weights(self, values, **kw):
        return Lerp([(t, v) for t, v in zip(self.w, values)], **kw)


def lattice3d(k: int) -> np.ndarray:
    return np.array([bx(LAT_X[k]), YL, ZL])


class Slopes3D:
    """The four gradient arrows as 3D glowing arrows rooted on the post tops (angle trackers: they
    spin up from vertical and settle), and their ramps as orange tubes through the posts (length
    0…1 of a cell each way). `blend` 0…1 weights ramps 1 and 2 across the hero cell by the S-curve
    (left ramp fades out across x while the right one fades in)."""

    def __init__(self, scene, ang=None, arrow_op=0.0, arrow_len=0.0, ramp_len=0.0, ramp_op=0.75):
        ang = [np.pi / 2] * 4 if ang is None else ang
        self.ang = [m.ValueTracker(float(a)) for a in ang]
        self.aop = [m.ValueTracker(float(arrow_op)) for _ in range(4)]
        self.alen = [m.ValueTracker(float(arrow_len)) for _ in range(4)]
        self.rlen = [m.ValueTracker(float(ramp_len)) for _ in range(4)]
        self.rop = [m.ValueTracker(float(ramp_op)) for _ in range(4)]
        self.blend = m.ValueTracker(0.0)
        scene.add(*self.ang, *self.aop, *self.alen, *self.rlen, *self.rop, self.blend)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return tuple(r3(t.get_value()) for t in (*self.ang, *self.aop, *self.alen, *self.rlen, *self.rop, self.blend))

    def _weight(self, k, x):
        """Ramp k's blend weight at block x (1 outside the blend)."""
        b = self.blend.get_value()
        if b < 1e-3 or k not in (1, 2):
            return 1.0
        t = np.clip((x - LAT_X[1]) / W.CELL, 0, 1)
        w = 1 - W.fade(t) if k == 1 else W.fade(t)
        inside = LAT_X[1] <= x <= LAT_X[2]
        return (1 - b) + b * (w if inside else 0.0)

    def _build(self):
        g = m.Group()
        for k in range(4):
            p = lattice3d(k)
            L, rop = self.rlen[k].get_value(), self.rop[k].get_value()
            if L > 0.005 and rop > 0.005:
                reach = min(W.CELL * L, RAMP_CLIP / max(abs(G[k] * DYDX), 1e-6))  # blocks each way
                d = np.array([1.0, 0.0, G[k] * DYDX]) * U
                if self.blend.get_value() < 1e-3 or k not in (1, 2):
                    g.add(B.tube([p - d * reach, p + d * reach], SLOPE, 0.022, opacity=rop))
                else:
                    ts = np.linspace(-reach, reach, 25)
                    for a, b in zip(ts[:-1], ts[1:]):
                        o = rop * self._weight(k, LAT_X[k] + (a + b) / 2)
                        if o > 0.01:
                            g.add(B.tube([p + d * a, p + d * b], SLOPE, 0.022, opacity=o))
            op, ln = self.aop[k].get_value(), self.alen[k].get_value()
            if op > 0.005 and ln > 0.02:
                a = self.ang[k].get_value()
                e = p + 0.62 * ln * np.array([np.cos(a), 0.0, np.sin(a)])
                g.add(B.arrow3d(p, e, SLOPE, radius=0.026, head=min(0.15, 0.4 * 0.62 * ln), head_r=0.065, opacity=op))
        return g if len(g) else None


def stone_post(k: int, sunk: float = 1.7):
    """Grid post k: a 1-block stone pillar from the ground up to the zero line, built sunk below
    the plinth (translate it up by `sunk` to pop it out)."""
    kind = np.full((1, 1, int(ZERO)), B.STONE, np.int8)
    parts = B.voxels(kind, U, (bx(LAT_X[k]) - U / 2, -U / 2, -sunk), seed=40 + k)
    return m.Group(*parts.values())


def bead(p, r: float = 0.06, color=None):
    """A small unlit glowing sphere (icosphere-ish mesh)."""
    us, vs = np.linspace(0, 2 * np.pi, 13), np.linspace(0, np.pi, 8)
    V = np.array([[np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)] for v in vs for u in us]) * r + np.asarray(p)
    F = []
    nu = len(us)
    for i in range(len(vs) - 1):
        for j in range(nu - 1):
            a, b = i * nu + j, i * nu + j + 1
            F += [[a, a + nu, b + nu], [a, b + nu, b]]
    C = np.tile(np.r_[B._rgb(color or CREAM), 1.0], (len(V), 1))
    return m.MeshMobject(V, np.array(F, np.int64), vertex_colors=C)


def screen_of(p, cam: dict) -> np.ndarray:
    """Screen point of world point p for camera values `cam` (phi, theta, zoom, px…sy), ignoring
    perspective (fd ≥ 60 views): to place pinned 2D labels by a 3D object at a planned camera."""
    right, up = three.camera_basis(cam["phi"], cam["theta"])
    d = np.asarray(p, float) - np.array([cam["px"], cam["py"], cam["pz"]])
    return np.array([cam["sx"] + cam["zoom"] * d @ right, cam["sy"] + cam["zoom"] * d @ up, 0.0])


def rod(x: float, z0: float, z1: float, color, half: float = 0.07, y: float = 0.0, opacity: float = 1.0):
    """An unlit glowing square rod (box) standing from z0 to z1 at (x, y)."""
    if z1 - z0 < 1e-3:
        return None
    x0_, x1_, y0, y1 = x - half, x + half, y - half, y + half
    V = np.array([[x0_, y0, z0], [x1_, y0, z0], [x1_, y1, z0], [x0_, y1, z0],
                  [x0_, y0, z1], [x1_, y0, z1], [x1_, y1, z1], [x0_, y1, z1]])
    F = np.array([[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                  [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]])
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[B._rgb(color), opacity], (8, 1)))


# ══ 3D rework helpers (S05/S06 rebuild) ══════════════════════════════════════════════════
def grey_tile(z: float, op: float = 1.0, tint=None):
    """The hero height map as a flat unlit 32 x 32 quad of greys over the window at height z
    (B05.1: it floats down onto the ground before the columns rise to their shades)."""
    tint = GREY if tint is None else tint
    ii, jj = np.meshgrid(np.arange(N), np.arange(N), indexing="ij")
    x0, y0 = -OFF + ii.ravel() * U, -OFF + jj.ravel() * U
    q = np.stack([np.c_[x0, y0], np.c_[x0 + U, y0], np.c_[x0 + U, y0 + U], np.c_[x0, y0 + U]], 1)  # (n, 4, 2)
    V = np.concatenate([q, np.full(q.shape[:2] + (1,), z)], 2).reshape(-1, 3)
    s = np.arange(N * N) * 4
    F = np.concatenate([np.stack([s, s + 1, s + 2], 1), np.stack([s, s + 2, s + 3], 1)])
    C = np.repeat(tint.reshape(-1, 3), 4, 0)
    return m.MeshMobject(V, F.astype(np.int64), vertex_colors=np.c_[C, np.full(len(C), op)])


def key_dir(el_deg: float, az_deg: float = B.MOON_AZ) -> np.ndarray:
    a, e = np.radians(az_deg), np.radians(el_deg)
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def key_elevation(scene, el: float = B.MOON_EL):
    """A tracker for the key light's elevation (degrees; moon azimuth kept): B06.1 lowers it to
    rake the cliff, B06.6 puts it back. The light object is the rig's, never re-added."""
    t = m.ValueTracker(float(el))
    key = scene.lights["key"]
    key.move_to(10 * key_dir(el))
    key.add_updater(lambda l: l.move_to(10 * key_dir(t.get_value())))
    scene.add(t)
    return t


# ── S06 3D: the density volume as real blocks (board/lookdev3d.py HeroS06, user-approved) ──
SL_D = 4  # depth layers (cells) behind the cut plane
SL_BACK = SL_D * CW + 0.06  # the 2D density image hangs just behind the block volume
_D3 = np.stack([W.slice_density(SL_COLS, SL_ROWS, tilt=0.0, noise=1.0,
                                off=(W.SLICE_OFF[0] + 0.035 * d, W.SLICE_OFF[1] + 0.02 * d)) for d in range(SL_D)])
SL_YS = W.Y_MIN + (np.arange(SL_ROWS) + 0.5) / SL_ROWS * (W.Y_MAX - W.Y_MIN)


def _q(v, step=0.05):
    return round(round(float(v) / step) * step, 3)


class Slice3D:
    """The S06 slice as 4 x 4-block cells, SL_D cells deep (front face in y = 0): density =
    noise*n3 + lo*(tilt, solid part) + hi*(tilt, air part); stone with meadow/rock/snow tops,
    water in air below Y 63 (`water`), rows revealed bottom-up by `rise`. The mesh is rebuilt
    only when the quantised trackers change (~20 ms a rebuild). Ground line (yellow) and
    overhang undersides (red) are tubes along the front face."""

    def __init__(self, scene, noise=1.0, lo=0.0, hi=0.0, peak=0.0, water=0.0, rise=0.0, gop=0.0, gdraw=1.0, marks=0.0):
        self.t = {k: m.ValueTracker(float(v)) for k, v in dict(noise=noise, lo=lo, hi=hi, peak=peak, water=water,
                                                                 rise=rise, gop=gop, gdraw=gdraw, marks=marks).items()}
        scene.add(*self.t.values())
        self._tilt = {}
        self.mob = holder(scene, self._build, self._key)
        self.line = holder(scene, self._build_line, self._key_line)

    def v(self, k):
        return self.t[k].get_value()

    def _vals(self):
        return (_q(self.v("noise")), _q(self.v("lo")), _q(self.v("hi")), _q(self.v("peak")))

    def density(self, vals=None):
        n, lo, hi, pk = vals or self._vals()
        tt = self._tilt.get(pk)
        if tt is None:
            tt = self._tilt[pk] = tilt_term(pk)
        return n * _D3 + lo * np.maximum(tt, 0)[None] + hi * np.minimum(tt, 0)[None]

    def _key(self):
        return self._vals() + (round(self.v("water")), _q(self.v("rise"), 1 / 24))

    def _build(self):
        rise = _q(self.v("rise"), 1 / 24)
        if rise <= 0:
            return None
        solid = (self.density() > 0).transpose(2, 0, 1)  # (x, depth, z)
        nz = int(np.ceil(rise * SL_ROWS))
        solid = solid[:, :, :nz]
        Yz = SL_YS[None, None, :nz]
        kind = np.where(solid, B.STONE, B.AIR).astype(np.int8)
        above = np.zeros_like(solid)
        above[:, :, :-1] = solid[:, :, 1:]
        surf = solid & ~above
        kind[surf & (Yz >= 63)] = B.MEADOW
        kind[surf & (Yz >= 150)] = B.ROCK
        kind[surf & (Yz >= 190)] = B.SNOW
        if round(self.v("water")):
            kind[(~solid) & (Yz < 63)] = B.WATER
        parts = B.voxels(kind, CW, (SLX0, 0.0, SLZ0), seed=60)
        return m.Group(*parts.values()) if parts else None

    def _key_line(self):
        return self._vals() + (r3(self.v("gop")), _q(self.v("gdraw"), 0.02), r3(self.v("marks")))

    def _build_line(self):
        g = m.Group()
        solid = self.density()[0] > 0  # the front layer (rows, cols)
        op = self.v("gop")
        if op > 0.005:
            segs = ground_edges(solid)
            d = self.v("gdraw")
            if d < 0.999:
                xcut = SLX0 + d * SL_W
                segs = [s for s in segs if min(s[0][0], s[1][0]) <= xcut]
            for a, b in segs:
                g.add(B.tube([[a[0], -0.08, a[1]], [b[0], -0.08, b[1]]], NOISE, 0.26, sides=6, opacity=op))
        mk = self.v("marks")
        if mk > 0.005:
            for a, b in underside_edges(solid):
                g.add(B.tube([[a[0], -0.14, a[1] - 0.1], [b[0], -0.14, b[1] - 0.1]], RED, 0.34, sides=6, opacity=mk))
        return g if len(g) else None

    def top_z(self, c: int) -> float:
        """World z of the highest solid cell top in front column c (the peak tracker)."""
        s = self.density()[0][:, c] > 0
        ks = np.nonzero(s)[0]
        return SLZ0 + (ks.max() + 1) * CW if len(ks) else SLZ0


class Cliff3D:
    """The B06.1 cliff as real blocks (true size, 3 blocks deep behind the cut plane): rise
    (0…1 of its height) then the lip grows out cell by cell."""

    def __init__(self, scene, rise=0.0, lip=0.0, on=1.0):
        self.rise, self.lip, self.on = m.ValueTracker(rise), m.ValueTracker(lip), m.ValueTracker(on)
        scene.add(self.rise, self.lip, self.on)
        self.mob = holder(scene, self._build, self._key)

    def _key(self):
        return (round(self.rise.get_value() * CLIFF_HMAX), round(self.lip.get_value() * len(CLIFF_LIP)),
                round(self.on.get_value()))

    def _build(self):
        rk, lk, on = self._key()
        if not on or rk == 0:
            return None
        n = len(CLIFF_BASE)
        solid = np.zeros((n, 3, CLIFF_HMAX), bool)
        for i, h in enumerate(CLIFF_BASE):
            solid[i, :, :min(h, rk)] = True
        for (i, k) in CLIFF_LIP[:lk]:
            solid[i, :, k] = True
        kind = np.where(solid, B.STONE, B.AIR).astype(np.int8)
        above = np.zeros_like(solid)
        above[:, :, :-1] = solid[:, :, 1:]
        surf = solid & ~above
        kk = np.arange(CLIFF_HMAX)[None, None]
        kind[surf & (kk < 12)] = B.MEADOW
        kind[surf & (kk >= 12)] = B.ROCK
        below = np.zeros_like(surf)
        below[:, :, :-1] = surf[:, :, 1:]
        kind[below & solid & (kind == B.STONE) & (kk < 12)] = B.SOIL_M
        parts = B.voxels(kind, U, (cliff_x(0) - U / 2, 0.0, 0.0), seed=33)
        return m.Group(*parts.values())


def map_kinds(k: int, nx: int = 16, ny: int = 8):
    """A noise map's micro height field (1…4 blocks) and its normalised values (nx, ny)."""
    f = noise_field(20 + 5 * k, n=max(nx, ny))[:nx, :ny]
    t = (f - f.min()) / (np.ptp(f) + 1e-9)
    return np.round(1 + 3 * t).astype(int), t


def map_tile3d(k: int, origin, wipe: float = 0.0, hue=None):
    """Noise map k as a small lit 3D height field on a thin plinth; `wipe` 0…1 tints the
    columns left -> right in the map's hue ramp (continentalness lows fill with water)."""
    hs, t = map_kinds(k)
    nx, ny = hs.shape
    kind = B.column_kinds(hs, hmax=4)
    kind[kind != B.AIR] = B.STONE
    top = np.arange(kind.shape[2])[None, None] == (hs[..., None] - 1)
    kind[top] = B.ROCK
    tint = None
    if wipe > 0.005 and hue is not None:
        lo, hi = B._rgb("#141B2E"), B._rgb(hue)
        ramp = lo[None, None] * (1 - t[..., None]) + hi[None, None] * t[..., None]
        ramp = 0.25 + 0.75 * ramp
        keep = (np.arange(nx) < wipe * nx)[:, None]
        base = B.kind_colors()[B.STONE][None, None] * np.ones((nx, ny, 1))
        tint = np.where(keep[..., None], ramp, base)
        if k == 0:
            wet = (t < 0.3) & keep
            kind = B.add_water(kind, 2)
            kind[~wet[..., None].repeat(kind.shape[2], 2) & (kind == B.WATER)] = B.AIR
    parts = B.voxels(kind, U, origin, seed=70 + k, col_tint=(tint, 1.0) if tint is not None else None)
    slab = B.ground_slab(nx * U + 0.12, ny * U + 0.12, PB.get("plinth", "#141B2E"), z=origin[2] - 0.002, thick=0.08)
    slab.shift([origin[0] + nx * U / 2, origin[1] + ny * U / 2, 0])
    return m.Group(slab, *parts.values())


# -- photo cards (people introduced: B03.1 Perlin, B05.2 Notch) ------------------------------
from pathlib import Path as _Path  # noqa: E402

MEDIA = _Path(__file__).resolve().parents[1] / "assets" / "media"
PHOTO_CREDIT = "Photo: Official GDC, CC BY 2.0"


def photo_card(scene, file: str, name: str, sub: str | None = None, photo_px: int = 330, top_px: int = 250, name_size="label"):
    """A pinned framed photo card: photo (rounded corners) at the left of TOP, reaching into the
    upper STAGE; name / sub / credit beside it. Built off-screen left and added; returns
    (card, slide_in, slide_out). ImageMobject may not alpha-fade, so it slides (never scaled)."""
    from PIL import Image, ImageDraw

    src = Image.open(MEDIA / file).convert("RGBA")
    w, h = src.size
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(0.06 * w), fill=255)
    src.putalpha(mask)
    arr = np.ascontiguousarray(np.asarray(src, dtype=np.uint8))
    arr.setflags(write=False)
    im = m.ImageMobject(arr)
    hu = photo_px * 8.0 / 1080.0
    im.scale(hu / im.height)
    x0, y0 = layout.to_units(layout.MARGIN + 14, top_px)
    im.move_to([x0 + im.width / 2, y0 - im.height / 2, 0])
    frame = m.RoundedRectangle(width=im.width + 0.09, height=im.height + 0.09, corner_radius=0.06 * im.width + 0.04,
                               stroke_color=CREAM, stroke_width=4, fill_opacity=0.0).move_to(im)
    lines = [T(s, name_size, CREAM) for s in name.split("\n")]  # "\n" wraps a long name
    if sub:
        lines.append(T(sub, "small", MUTED))
    txt = m.VGroup(*lines).arrange(m.DOWN, aligned_edge=m.LEFT, buff=0.12)
    txt.next_to(frame, m.RIGHT, buff=0.35).align_to(frame, m.UP).shift(0.15 * m.DOWN)
    credit = T(PHOTO_CREDIT, 24, MUTED).next_to(frame, m.RIGHT, buff=0.35).align_to(frame, m.DOWN).shift(0.08 * m.UP)
    tg = m.VGroup(txt, credit)
    # dark plate behind the words only (a VMobject drawn over the image would hide it)
    plate = m.RoundedRectangle(width=tg.width + 0.4, height=frame.height, corner_radius=0.12, stroke_width=0,
                               fill_color=BG, fill_opacity=0.72)
    plate.move_to(frame).align_to(frame, m.LEFT).shift((frame.width + 0.15) * m.RIGHT)
    card = m.Group(plate, frame, im, txt, credit)
    dx = card.get_right()[0] + 7.4  # fully off the left edge
    card.shift(dx * m.LEFT)
    pin_only(scene, card)
    scene.add(card)
    slide_in = card.animate(run_time=0.55, rate_func=m.ease_out_cubic).shift(dx * m.RIGHT)
    def slide_out(run_time=0.5):
        return card.animate(run_time=run_time, rate_func=m.ease_in_cubic).shift(dx * m.LEFT)
    return card, slide_in, slide_out
