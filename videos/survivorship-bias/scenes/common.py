"""Shared scene code. The hook (S01, then the start of S02) is `Stage`: the motion the user
approved at Gate C (board/motion.py, 0.0-8.13 s), lifted here; since 2026-11-26 the plate waits 0.29 s longer
before it strikes (the user's longer pause before "Wrong"). The stills it passes
through are board/lookdev.py (HeroS01 at T_HERO1, HeroS02 at T_HERO2).

Everything on stage is a pure function of the video's time: `Stage.at(t)` places the camera,
plane, holes, plates, sparks, lights, cloud card and WRONG. A scene starts it with
`drive(scene, Stage(scene), t0, carry)`, where t0 is the stage time its first beat starts at
(S01: 0; the next scene: the `t_end` and `carry` S01 saved), so a scene change cannot jump.

Import this module before anything that imports manimgx: it sets the render profile.
The cloud sea is ray-marched per frame at the profile's pixel size (needs gcc; about 2 s a
frame at 720x1280) and cached in build/motion_sky/, which board/motion.py also fills.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VDIR = HERE.parent
BUILD = VDIR / "build"
sys.path[:0] = [str(VDIR / "board"), str(VDIR), str(VDIR.parents[1])]

import lookdev as D  # the stills code; sets its own pixel size, so it is imported first

import kit.short as ks

ks.configure(__file__)  # 9:16 profile from VID_PROFILE

import manimgx as m
import numpy as np

import kit.gemini_voice as G
import world as W
from kit import layout, three
from look import LOOK


def _no_requests(*a, **k):
    raise RuntimeError("the scenes use the approved voice cache only: no new Gemini requests")


G._request = _no_requests

DEG = m.DEGREES
Q = LOOK.q

# ── times (scene seconds; word cues from build/readthrough.json) ──────────────────────────
T_HERO1 = 2.30  # HeroS01
B2, B3, B4 = 2.54, 4.03, 5.91
T_ARMOUR = 3.21
T_SHED = B3 + 0.93  # "can't put it everywhere"
T_SKY = B4  # sky home > high over 0.6 s
T_AIM, T_HIT = 6.95, 7.86  # the plate lines up as "right?" ends; "Wrong" at 7.86
T_DIVE = T_HIT - 0.32  # it hangs poised through the pause (user, 2026-11-26), then falls
T_HERO2 = T_HIT + 0.10  # HeroS02
T_REF = 7.67  # the clock of the props, the bob and the high sky, as approved at Gate C
T_FREEZE = T_HIT + 0.36

CORE = layout.STAGE_CORE.center
PIN_A = (CORE + np.array([-0.22, -0.15, 0]))[:2]
PIN_B = (CORE + np.array([-0.15, -0.55, 0]))[:2]
PIN_C = layout.to_units(455, 890)  # the fuselage hits, centre stage


# ── easing ────────────────────────────────────────────────────────────────────────────────
def clip(x):
    return float(min(max(x, 0.0), 1.0))


def ramp(t, a, b, ease="smooth"):
    u = clip((t - a) / (b - a))
    if ease == "smooth":
        return u * u * u * (u * (6 * u - 15) + 10)
    if ease == "in3":
        return u**3
    if ease == "out3":
        return 1 - (1 - u) ** 3
    if ease == "out4":
        return 1 - (1 - u) ** 4
    if ease == "back":
        s = 1.4
        return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2
    return u


def lerp(a, b, u):
    return np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u


def keys(t, table):
    """table: [(time, value, ease into it)], holding at both ends."""
    if t <= table[0][0]:
        return np.asarray(table[0][1], float)
    for (t0, v0, *_), (t1, v1, ease) in zip(table, table[1:]):
        if t <= t1:
            return lerp(v0, v1, ramp(t, t0, t1, ease))
    return np.asarray(table[-1][1], float)


def ring_down(t, t0, amp, freq=7.0, tau=0.09):
    """A damped shake that starts at t0."""
    if t < t0:
        return 0.0
    d = t - t0
    return amp * np.exp(-d / tau) * np.sin(2 * np.pi * freq * d)


# ── rotations and rigid transforms ────────────────────────────────────────────────────────
def rx(a):
    c, s = np.cos(a * DEG), np.sin(a * DEG)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a):
    c, s = np.cos(a * DEG), np.sin(a * DEG)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a):
    c, s = np.cos(a * DEG), np.sin(a * DEG)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def affine(R=np.eye(3), shift=(0, 0, 0), about=(0, 0, 0)):
    """x -> R(x - about) + about + shift, as a 3x4 matrix."""
    about = np.asarray(about, float)
    return np.column_stack([R, about - R @ about + np.asarray(shift, float)])


def then(a, b):
    """b after a."""
    return np.column_stack([b[:, :3] @ a[:, :3], b[:, :3] @ a[:, 3] + b[:, 3]])


class Rig:
    """A mobject family with its rest geometry, placed by an absolute transform each frame."""

    def __init__(self, mob):
        self.mob = mob
        self.rest = [(leaf, leaf._geometry) for leaf in mob.family_members_with_points()]

    def place(self, M):
        for leaf, g in self.rest:
            leaf._geometry = g.transformed(M)


class Layer:
    """A container whose members are whatever is visible this frame."""

    def __init__(self):
        self.group = m.Group()
        self.shown: list = []

    def show(self, mobs):
        if [id(x) for x in mobs] != [id(x) for x in self.shown]:
            self.group.remove(*self.group.submobjects)
            if mobs:
                self.group.add(*mobs)
            self.shown = list(mobs)


def quad_mob(tex):
    V = np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]], float)
    uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)


def strip_mob(tex):
    V = np.array([[-1, 0, 0], [1, 0, 0], [1, 1, 0], [-1, 1, 0]], float)
    uv = np.array([[0, 1], [0, 0], [1, 0], [1, 1]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)


# ── the camera ────────────────────────────────────────────────────────────────────────────
# phi, theta, zoom, pin world xyz, pin screen xy
CAM = [
    (0.00, [58, -70, 1.00, 0, 0, 0, *PIN_A], "smooth"),
    (T_HERO1, [55, -61, 1.09, 0, 0, 0, *PIN_A], "out4"),
    (B2, [55, -61, 1.092, 0, 0, 0, *PIN_A], "linear"),
    (B2 + 1.25, [49, -66.5, 1.00, 0, 0, 0, *PIN_A], "smooth"),
    (B3, [49, -66.8, 0.998, 0, 0, 0, *PIN_A], "linear"),
    (T_SHED, [48.5, -68.0, 0.95, 0, 0, 0, *PIN_A], "smooth"),
    (B4, [49, -68.5, 0.97, 0, 0, 0, *PIN_A], "smooth"),
    (B4 + 0.50, [49.5, -69.8, 1.35, 0, -0.5, 0.15, *PIN_C], "smooth"),
    (B4 + 0.80, [49.7, -70.4, 1.37, 0, -0.62, 0.15, *PIN_C], "linear"),
    (T_HIT - 0.12, [50, -72, 1.06, 0, -0.25, 0.3, *PIN_B], "smooth"),
    (T_FREEZE, [50, -72, 1.06, 0, -0.25, 0.3, *PIN_B], "linear"),
]
FOCAL = 20.0
DRIFT = 0.6  # u/s; the planned 1.2 clears the sea under the plane to bare water by B01.3


# ── the plane ─────────────────────────────────────────────────────────────────────────────
SLEEVE_LAND = [B3 + 0.34 + 0.08 * i for i in range(7)]  # clamps land 0.08 s apart


def sag(t):
    """How far the armour has dragged the plane down (0 > 1), a share per plate, then the spring."""
    loaded = sum(ramp(t, tl - 0.03, tl + 0.2, "out3") for tl in SLEEVE_LAND) / 7
    if t < T_SHED:
        return loaded
    d = t - T_SHED - 0.08
    if d < 0:
        return loaded
    spring = np.exp(-d / 0.2) * np.cos(2 * np.pi * 1.7 * d)
    return loaded * spring * (1 - ramp(t, B4 - 0.25, B4))


def plane_pose(t):
    """(M, bank, pitch, offset): the airframe's transform."""
    _, up, _ = W.cam_basis(55, -66)
    right = W.cam_basis(55, -66)[0]
    arrive = clip(1 - t / 1.25) ** 2  # flying in from low left, 2 u/s at frame 0
    offset = (-0.22 * right - 1.20 * up) * arrive
    bank = float(keys(t, [(0, 18.0), (1.2, 9.0, "out3"), (B2, 9.0, "linear"), (B2 + 1.2, 0.0, "smooth")]))
    bank += ring_down(t, 1.45, 1.6) + ring_down(t, 1.90, -1.4)
    for t0, kick in ((0.04, 1.0), (0.40, -0.85)):  # thrown by each flak burst
        bank += ring_down(t, t0, 9.0 * kick, 2.6, 0.22)
        offset = offset + ring_down(t, t0, 0.24, 2.6, 0.2) * (kick * right + 0.5 * up)
    offset += np.array([0, 0, ring_down(t, 1.45, 0.07, 8) + ring_down(t, 1.90, 0.06, 8)])
    s = sag(t)
    offset += np.array([0, 0, -0.8 * s])
    pitch = -7.0 * s
    bob = 0.03 * np.sin(2 * np.pi * (3 / (T_REF - T_HERO1)) * (t - T_HERO1))
    offset += np.array([0, 0, bob])
    M = affine(rx(pitch) @ ry(bank), offset)
    return M, bank, pitch, offset


PROP_RATE = 1320 + (np.degrees(0.4) - ((1320 * (T_REF - T_HERO1)) % 120)) / (T_REF - T_HERO1)  # deg/s


# ── the director ──────────────────────────────────────────────────────────────────────────
class Stage:
    def __init__(self, scene):
        self.scene = scene
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure = LOOK.extra["cam"]["exposure"]
        cam.bloom = LOOK.extra["cam"]["bloom"]
        cam.ambient_occlusion = LOOK.extra["cam"]["ssao"]
        scene.set_camera_orientation(phi=58 * DEG, theta=-70 * DEG, zoom=1.0, focal_distance=FOCAL)
        self.build_lights()
        self.build_sky()
        self.build_plane()
        self.build_armour()
        self.build_effects()
        self.build_word()

    # ── lights ──────────────────────────────────────────────────────────────────────────
    def build_lights(self):
        warm = W.SKIES["home"][0].sun[0]
        self.key = m.SunLight(m.UP * 8, color=warm, intensity=1.7, shadows=True)
        self.edge = m.SunLight(m.UP * 8, color=warm, intensity=1.87, shadows=False)
        self.fill = m.SunLight(m.DOWN * 8, color="#8FB8F0", intensity=0.3, shadows=False)
        a = Path(W.sky_hdr("home")).read_bytes()
        b = Path(W.sky_hdr("high")).read_bytes()
        head = a.index(b"+X") + a[a.index(b"+X"):].index(b"\n") + 1
        pa, pb = (np.frombuffer(x[head:], np.uint8).reshape(-1, 4).astype(float) for x in (a, b))
        lin = lambda p: p[:, :3] * (2.0 ** (p[:, 3:] - 136))
        la, lb = lin(pa), lin(pb)
        self.envs = []
        for k in range(19):
            img = la * (1 - k / 18) + lb * (k / 18)
            e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
            rgbe = np.c_[np.clip(img / (2.0**e)[:, None] * 256, 0, 255), e + 128].astype(np.uint8)
            f = BUILD / f"env_mix_{k:02d}.hdr"
            f.write_bytes(a[:head] + rgbe.tobytes())
            self.envs.append(m.EnvironmentLight(str(f), intensity=0.38))
        self.env = Layer()
        self.flash = m.PointLight(m.OUT * 3, color="#FFB45C", intensity=0.0, radius=2.2)
        self.scene.add(self.env.group, self.key, self.edge, self.fill, self.flash)

    def update_lights(self, t, theta):
        mix = ramp(t, T_SKY, T_SKY + 0.6)
        self.env.show([self.envs[int(round(mix * 18))]])
        right, _, fwd = W.cam_basis(90, theta)
        ahead = fwd / np.linalg.norm(fwd)

        def toward(az, el):
            a, e = np.radians(az), np.radians(el)
            return (right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8

        # flight_lights per frame: the sun on the right (home) swings behind the viewer to the left (high)
        self.key.move_to(toward(lerp(108, 252, mix), 30))
        self.edge.move_to(toward(lerp(40, -40, mix), 14))
        self.fill.move_to(toward(lerp(-40, 40, mix), -55))
        k = 1.7
        for t0 in (1.29, 1.45, 1.90):  # a warm kick with each wave of hits
            if 0 <= t - t0 < 0.1:
                k *= 1.0 + 0.2 * np.sin(np.pi * (t - t0) / 0.1)
        if T_DIVE < t < T_HIT:  # the light sinks as the plate falls, and snaps back on impact
            k *= 1 - 0.3 * ramp(t, T_DIVE, T_DIVE + 0.2)
        k *= 1 - 0.22 * np.sin(np.pi * mix)  # the swing passes behind us: keep it from going flat
        self.key.intensity = float(k)

    # ── the sky ─────────────────────────────────────────────────────────────────────────
    def build_sky(self):
        w, h = m.config.pixel_width, m.config.pixel_height  # the VID_PROFILE size
        self.sky_size, self.sky_samples = (w, h), 2
        self.cache = BUILD / "motion_sky"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.card = quad_mob(W.frozen(np.zeros((h, w, 4), np.uint8)))
        self.scene.add(self.card)

    def clouds(self, name, t, phi, theta, phi_ref, theta_ref, t_ref):
        """One sky of this instant: heading follows theta, pitch half-follows phi, the sea drifts
        DRIFT u/s under the plane. At (t_ref, theta_ref, phi_ref) it is the approved still's sky."""
        import hashlib

        from PIL import Image

        sky, view = W.SKIES[name]
        view = dict(view)
        h0 = view["heading"]
        view["heading"] = round(h0 - (theta - theta_ref), 3)
        view["pitch"] = round(view["pitch"] + 0.5 * (phi_ref - phi), 3)
        along = np.radians(h0 + theta_ref + 90)  # the plane's nose, in sky headings
        d = DRIFT * (t - t_ref)
        drift = (round(float(d * np.sin(along)), 4), round(float(d * np.cos(along)), 4))
        key = hashlib.sha1(repr((sky, sorted(view.items()), drift, self.sky_size, self.sky_samples,
                                 W.C.SOURCE.stat().st_mtime)).encode()).hexdigest()[:20]
        f = self.cache / f"{key}.png"
        if f.exists():
            return np.asarray(Image.open(f))
        img = W.C.render(sky, *self.sky_size, samples=self.sky_samples, drift=drift, **view)
        part = f.with_suffix(".part")
        Image.fromarray(img).save(part, "PNG", compress_level=1)
        part.replace(f)  # an interrupted render leaves no half-written frame in the cache
        return img

    def update_sky(self, t, phi, theta, zoom):
        mix = ramp(t, T_SKY, T_SKY + 0.6)
        img = None
        if mix < 1:
            img = self.clouds("home", t, phi, theta, 55, -61, T_HERO1)
        if mix > 0:
            high = self.clouds("high", t, phi, theta, 50, -72, T_REF)
            img = high if img is None else (img * (1 - mix) + high * mix + 0.5).astype(np.uint8)
        tex = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
        tex.flags.writeable = False
        depth = 12.0
        right, up, fwd = W.cam_basis(phi, theta)
        c = self.scene.camera.frame.get_center() + fwd * depth
        k = (FOCAL + depth) / FOCAL / zoom * 1.004
        hw, hh = m.config.frame_width / 2 * k, m.config.frame_height / 2 * k
        self.card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh,
                                     c + right * hw - up * hh, c - right * hw - up * hh])
        self.card.paint = self.card.paint.but(texture=tex)

    # ── the plane and its holes ─────────────────────────────────────────────────────────
    def build_plane(self):
        plane = W.bomber(prop_angle=0.5 + 0.0)
        spin = {"#17181B", "#E3AE2E", "#C9CFDE"}  # blades, tips, motion smear
        props = [p for p in plane.submobjects if str(p.get_fill_color().to_hex()).upper()[:7] in spin]
        assert len(props) == 6, f"expected 3 prop meshes an engine, found {len(props)}"
        self.props = [Rig(p) for p in props]  # engine +x first, then -x
        self.body = Rig(m.Group(*[p for p in plane.submobjects if p not in props]))
        self.scene.add(plane)
        pts = D.hook_holes()  # on the body (user, 2026-11-25: not all over)
        order = sorted(range(len(pts)), key=lambda i: -pts[i][1])  # nose to tail
        rng = np.random.default_rng(5)
        self.ray_tex = D.streak_texture()
        self.holes = []
        pop = W.glow_texture("#FFC66A", 1.0)
        fus = set(W.hit_points()["fuselage"])
        for rank, i in enumerate(order):
            p = np.array(pts[i])
            born = 1.29 + 0.81 * rank / (len(order) - 1) + rng.uniform(-0.012, 0.012)
            n = W._normal(p[0], p[1])
            a = np.cross(n, [0, 1, 0])
            a /= np.linalg.norm(a)
            b = np.cross(n, a)
            rays = []
            for j in range(5):
                ang = rng.uniform(0, 2 * np.pi)
                d = np.cos(ang) * a + np.sin(ang) * b + n * rng.uniform(0.6, 1.6)
                rays.append((d / np.linalg.norm(d), rng.uniform(0.35, 0.75), strip_mob(self.ray_tex)))
            self.holes.append(dict(p=p, n=n, a=a, b=b, born=float(born), rig=Rig(W.hits([pts[i]], r=0.045)),
                                   rays=rays, fus=pts[i] in fus, pop=quad_mob(pop)))
        self.hole_layer = Layer()
        self.scene.add(self.hole_layer.group)
        flare = sorted([h for h in self.holes if h["fus"]], key=lambda h: -h["p"][1])
        flare = flare[:: max(round(len(flare) / 9), 1)]  # about nine rings: any more tangle on the tight cluster
        gold = W.glow_texture(Q("hits"), 0.65)
        self.flares = []
        for k, h in enumerate(flare):
            th = np.linspace(0, 2 * np.pi, 28)
            ang = np.stack([np.cos(th), np.sin(th)], -1)
            self.flares.append(dict(hole=h, at=B4 + 0.04 + 0.62 * k / (len(flare) - 1), ring_dirs=ang,
                                    glow=quad_mob(gold),
                                    ring=W.unlit(self.annulus(h, 0.09, 0.108), Q("hits"))))
        self.flare_layer = Layer()
        self.scene.add(self.flare_layer.group)

    @staticmethod
    def annulus(h, r0, r1, k=28):
        t = np.linspace(0, 2 * np.pi, k, endpoint=False)
        c = h["p"] + h["n"] * 0.035
        d = np.cos(t)[:, None] * h["a"] + np.sin(t)[:, None] * h["b"]
        V = np.vstack([c + r1 * d, c + r0 * d])
        F = [f for i in range(k) for j in [(i + 1) % k] for f in ([i, j, k + j], [i, k + j, k + i])]
        return V, np.array(F)

    def update_plane(self, t):
        M, *_ = plane_pose(t)
        self.body.place(M)
        turn = PROP_RATE * (t - T_HERO1)
        for k, rig in enumerate(self.props):
            side = 1 if k < 3 else -1
            hub = (side * W.ENG_X, 1.40, W.ENG_Z)
            rig.place(then(affine(ry(-turn), about=hub), M))
        grow = 1 + (0.047 / 0.045 - 1) * ramp(t, B4, B4 + 0.5)  # HeroS02's slightly larger holes
        shown = []
        flare_now = {id(f["hole"]): clip(1 - abs(t - f["at"] - 0.09) / 0.16) for f in self.flares}
        for h in self.holes:
            d = t - h["born"]
            if d < 0:
                continue
            s = grow * (1 + 1.1 * clip(1 - d / 0.1) ** 2) * (1 + 0.6 * flare_now.get(id(h), 0.0))
            h["rig"].place(then(affine(np.eye(3) * s, about=h["p"] + h["n"] * 0.012), M))
            shown.append(h["rig"].mob)
        self.hole_layer.show(shown)
        return M

    def update_hits_fx(self, t, M, fwd, right, up):
        shown = []
        for h in self.holes:
            u = (t - h["born"]) / 0.18
            if not 0 <= u < 1:
                continue
            c = M[:, :3] @ (h["p"] + h["n"] * 0.08) + M[:, 3] - fwd * 0.15
            half = 0.26 * (1 - u) ** 1.5 + 0.005
            h["pop"].points = np.array([c - right * half + up * half, c + right * half + up * half,
                                        c + right * half - up * half, c - right * half - up * half])
            shown.append(h["pop"])
            for d, long, mob in h["rays"]:
                root = h["p"] + h["n"] * 0.03 + d * (0.05 + 0.55 * u * long * 2)
                tip = root + d * long * (1 - 0.6 * u)
                a, b = M[:, :3] @ root + M[:, 3], M[:, :3] @ tip + M[:, 3]
                self.set_strip(mob, a, b, 0.13 * (1 - u) + 0.015, fwd)
                shown.append(mob)
        glows = []
        for f in self.flares:
            u = (t - f["at"]) / 0.46
            if not 0 <= u < 1:
                continue
            h = f["hole"]
            r = 0.085 + 0.07 * (1 - (1 - u) ** 3)
            V, _ = self.annulus(h, r, r + 0.022 * (1 - u**3) + 0.002)
            f["ring"].points = V @ M[:, :3].T + M[:, 3]
            c = M[:, :3] @ (h["p"] + h["n"] * 0.06) + M[:, 3] - fwd * 0.12
            half = 0.28 * np.sin(np.pi * min(u * 1.8, 1.0)) + 0.005
            f["glow"].points = np.array([c - right * half + up * half, c + right * half + up * half,
                                         c + right * half - up * half, c - right * half - up * half])
            glows += [f["glow"], f["ring"]]
        self.ray_layer.show(shown)
        self.flare_layer.show(glows)

    @staticmethod
    def set_strip(mob, a, b, width, fwd):
        side = np.cross(b - a, fwd)
        side = side / max(np.linalg.norm(side), 1e-9) * width / 2
        mob.points = np.array([a - side, b - side, b + side, a + side])

    # ── the armour ──────────────────────────────────────────────────────────────────────
    def build_armour(self):
        # the hero plate: HeroS02's sleeve at HeroS02's size, from the first time it is seen
        a0, a1 = 22, 150
        plate = W.sleeve(-1.0, 0.2, W.fuselage_profile, a0=a0, a1=a1, gap=0.025, thick=0.075)
        lo, hi = plate.get_critical_point(m.DL + m.IN), plate.get_critical_point(m.UR + m.OUT)
        mid0 = (plate.get_critical_point(m.DL + m.IN) + plate.get_critical_point(m.UR + m.OUT)) / 2
        hinge = np.array([hi[0] - 0.04, -0.4, lo[2] + 0.03])
        plate.scale(1.28, about_point=hinge)
        self.hinge = hinge
        self.plate = Rig(plate)
        self.mid = hinge + 1.28 * (mid0 - hinge)  # the plate's centre, at rest
        top = 1.28 * (hi[2] - mid0[2])
        self.fit = np.array([0.0, -0.4, mid0[2] + (hi[2] - mid0[2]) + 0.04 - top + 0.10])  # laid over the back
        # poses: centre, rot y, rot z, rot x
        still = self.struck(66, -17, (0.16, 0.0, 0.22))
        contact = self.struck(50, -9, (0, 0, 0))
        self.contact_pose, self.still_pose = contact, still
        # six more, fitted to their places (the S06 sleeves on the engines)
        ex = W.ENG_X
        wing = lambda y: (0.50, 0.17, 0.12)
        tail = lambda y: (0.30, 0.10, 0.17)
        specs = [  # sleeve, where it comes from (camera right, up), spin
            (W.sleeve(0.72, 1.55, W.fuselage_profile, a0=15, a1=165, gap=0.03, thick=0.06), (1.5, 8.5), (90, 50, 30)),
            (W.sleeve(-0.40, 0.50, wing, x0=-2.05, a0=35, a1=145, gap=0.04, thick=0.05), (-5.0, 7.5), (-70, 100, 20)),
            (W.sleeve(-0.40, 0.50, wing, x0=2.05, a0=35, a1=145, gap=0.04, thick=0.05), (5.5, 6.5), (60, -90, -40)),
            (W.sleeve(0.45, 1.27, W.nacelle_profile, x0=-ex, a0=-5, a1=185, gap=0.02, thick=0.05), (-3.0, 9.0), (110, 30, -60)),
            (W.sleeve(0.45, 1.27, W.nacelle_profile, x0=ex, a0=-5, a1=185, gap=0.02, thick=0.05), (3.5, 8.5), (-100, -40, 50)),
            (W.sleeve(-2.42, -1.70, tail, x0=0.0, a0=20, a1=160, gap=0.12, thick=0.05), (-2.0, 9.5), (80, -60, 70)),
        ]
        right, up, _ = W.cam_basis(49, -67)
        order = [0, None, 1, 2, 3, 4, 5]  # slot 1 is the hero plate
        self.others = []
        rng = np.random.default_rng(23)
        for slot, k in enumerate(order):
            if k is None:
                self.hero_slot = slot
                continue
            mob, (sx, sy), spin = specs[k]
            c = (mob.get_critical_point(m.DL + m.IN) + mob.get_critical_point(m.UR + m.OUT)) / 2
            out = np.array([c[0] * 1.0, c[1] * 0.5 - 0.9, 0.0])
            self.others.append(dict(rig=Rig(mob), c=c, start=right * sx + up * sy, spin=np.array(spin, float),
                                    land=SLEEVE_LAND[slot], release=T_SHED + 0.02 + 0.035 * rng.permutation(6)[0],
                                    out=out, tumble=rng.uniform(-260, 260, 3)))
        for i, o in enumerate(self.others):
            o["release"] = T_SHED + 0.025 * [2, 0, 4, 1, 5, 3][i]
        self.plate_layer = Layer()
        self.scene.add(self.plate_layer.group)
        self.build_shadow()

    def struck(self, ay, az, shift):
        """A pose given as HeroS02 gives it: rotated about the struck edge, then shifted."""
        R = rz(az) @ ry(ay)
        c = R @ (self.mid - self.hinge) + self.hinge + np.asarray(shift, float)
        return np.array([*c, ay, az, 0.0])

    def hero_pose(self, t):
        """(centre, ry, rz, rx) of the hero plate, free of the plane."""
        hover = np.array([*(self.fit + [0.0, 0.0, 1.55]), 9.0, -5.0, 0.0])
        if t < B3 + 0.30:
            right, up, _ = W.cam_basis(52, -64)
            u = ramp(t, B2 + 0.04, T_ARMOUR + 0.02, "back")
            p = hover.copy()
            p[:3] = lerp(hover[:3] + right * 4.6 + up * 5.4, hover[:3], u)
            w = 1 - ramp(t, B2 + 0.04, T_ARMOUR + 0.05, "out3")
            p[3:] += np.array([250.0, 140.0, 200.0]) * w
            # "armour": it hunts nose > wing > tail, and comes back over the middle
            scan = keys(t, [(T_ARMOUR + 0.03, [0, 0, 0]), (T_ARMOUR + 0.28, [0.1, 1.55, -0.05], "smooth"),
                            (T_ARMOUR + 0.52, [-1.35, 0.25, 0.0], "smooth"), (T_ARMOUR + 0.76, [0.05, -1.55, -0.05], "smooth"),
                            (B3 + 0.30, [0, 0, 0], "smooth")])
            p[:3] += scan
            p[3] += 14 * scan[0]
            p[5] += -9 * scan[1]
            return p
        if t < B4:
            return keys(t, [(B3, hover), (T_SHED, hover, "linear"), (B4, hover + [0, 0, 0.05, 0, 0, 0], "smooth")])
        aim = self.still_pose + np.array([0.20, -0.05, 1.75, -24.0, 9.0, 0.0])
        if t < T_AIM:
            right, up, _ = W.cam_basis(49.5, -70)
            wide = hover + [*(-1.25 * right + 1.0 * up), -6.0, -8.0, 0.0]  # clear of the fuselage
            return keys(t, [(B4, hover + [0, 0, 0.05, 0, 0, 0]), (B4 + 0.40, wide, "smooth"),
                            (B4 + 0.72, wide + [0, 0, 0.08, 0, 0, 0], "linear"), (T_AIM, aim, "smooth")])
        if t < T_HIT:
            back = aim + np.array([0.05, 0.0, 0.35, -8.0, 3.0, 0.0])
            # drawn back, then held there: still rising a little, and shivering as it is about to go
            poised = back + np.array([0.0, 0.0, 0.22, -3.0, 1.0, 0.0])
            p = keys(t, [(T_AIM, aim), (T_AIM + 0.35, back, "smooth"), (T_DIVE, poised, "smooth"),
                         (T_HIT, self.contact_pose, "in3")])
            if t < T_DIVE:
                shiver = ramp(t, T_DIVE - 0.35, T_DIVE - 0.05) * (1 - ramp(t, T_DIVE - 0.05, T_DIVE))
                p[:3] += shiver * 0.022 * np.sin(2 * np.pi * np.array([11.0, 13.0, 9.0]) * (t - T_DIVE))
                p[3] += shiver * 1.2 * np.sin(2 * np.pi * 12.0 * (t - T_DIVE))
            return p
        tau = min(t, T_FREEZE) - T_HIT
        far = 2.2
        k = -np.log(1 - 1 / far) / 0.10
        p = far * (1 - np.exp(-k * tau))  # 1 at the still, then slowing
        pose = self.contact_pose + p * (self.still_pose - self.contact_pose)
        extra = max(p - 1, 0.0)
        right, up, _ = W.cam_basis(50, -72)
        drift = 0.12 * ramp(t, T_FREEZE, T_FREEZE + 0.2, "linear")  # the held moment still creeps
        pose[:3] += (0.95 * right + 0.75 * up) * (extra + drift)
        pose[4] -= 3 * (extra + drift)
        pose[5] += 12 * (extra + drift)
        pose[3] -= 8 * (extra + drift)
        return pose

    def update_armour(self, t, M):
        shown = []
        _, bank, pitch, offset = plane_pose(t)
        # the hero plate
        if t >= B2 + 0.04:
            p = self.hero_pose(t)
            R = rz(p[4]) @ ry(p[3]) @ rx(p[5])
            c = p[:3]
            land = SLEEVE_LAND[self.hero_slot]
            on = ramp(t, land - 0.26, land, "in3") * (1 - ramp(t, T_SHED + 0.02, B4 - 0.12, "out3"))
            if on > 0:  # clamped on the back, going where the plane goes
                seat = M[:, :3] @ self.fit + M[:, 3]
                c = lerp(c, seat, on)
                R = rx(pitch * on) @ ry(bank * on) @ rz(p[4] * (1 - on)) @ ry(p[3] * (1 - on))
            self.plate.place(np.column_stack([R, c - R @ self.mid]))
            shown.append(self.plate.mob)
            self.plate_at = c
        for o in self.others:
            start, land = o["land"] - 0.30, o["land"]
            if t < start:
                continue
            if t < o["release"]:
                u = ramp(t, start, land, "in3")
                R = rz(o["spin"][2] * (1 - u)) @ ry(o["spin"][1] * (1 - u)) @ rx(o["spin"][0] * (1 - u))
                move = o["start"] * (1 - u)
                shake = 0.0
                if t > o["release"] - 0.14:
                    shake = 0.05 * np.sin(2 * np.pi * 13 * t + o["c"][0] * 3)
                local = affine(R, move + np.array([shake, 0, abs(shake)]), about=o["c"])
                o["rig"].place(then(local, M))
            else:
                d = t - o["release"]
                u = clip(d / 0.72)
                if u >= 1:
                    continue
                M0 = plane_pose(o["release"])[0]
                c0 = M0[:, :3] @ o["c"] + M0[:, 3]
                fall = np.array([o["out"][0] * 1.5 * u, o["out"][1] * 1.2 * u - 1.2 * u, 0.5 * u - 12.5 * u**2.4])
                R = rz(o["tumble"][2] * u) @ ry(o["tumble"][1] * u) @ rx(o["tumble"][0] * u)
                o["rig"].place(then(M0, affine(R, fall, about=c0)))
            shown.append(o["rig"].mob)
        self.plate_layer.show(shown)

    # ── shade on the skin (the key sun throws the plates' real shadows off to the side) ──
    def build_shadow(self):
        n = 64
        yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
        a = np.clip((1 - (np.abs(xx) ** 3.2 + np.abs(yy) ** 3.2)) * 1.9, 0, 1)
        self.shadow_textures = [W.frozen((np.dstack([np.zeros((n, n, 3)), a * 0.74 * k / 8]) * 255).astype(np.uint8))
                                for k in range(1, 9)]
        self.shadow_layer = Layer()
        self.scene.add(self.shadow_layer.group)
        self.seats = {}
        for i, o in enumerate(self.others):
            lo, hi = o["rig"].mob.get_critical_point(m.DL + m.IN), o["rig"].mob.get_critical_point(m.UR + m.OUT)
            self.seats[i] = self.drape(o["c"][0] - 0.09, o["c"][1] - 0.06, 0.62 * (hi[0] - lo[0]), 0.60 * (hi[1] - lo[1]))
        self.seats["hero"] = self.drape(self.fit[0] - 0.10, self.fit[1] - 0.07, 0.55, 0.90)

    @staticmethod
    def drape(cx, cy, hw, hd, nx=23, ny=29):
        """A patch of the airframe's top under a plate, in the plane's own coordinates."""
        V, uv, idx = [], [], {}
        for j, v in enumerate(np.linspace(-1, 1, ny)):
            for i, u in enumerate(np.linspace(-1, 1, nx)):
                x, y = cx + u * hw, cy + v * hd
                z = W.surface_z(float(x), float(y))
                if z is not None:
                    idx[i, j] = len(V)
                    V.append((x, y, z + 0.028))
                    uv.append(((u + 1) / 2, (v + 1) / 2))
        F = []
        for j in range(ny - 1):
            for i in range(nx - 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if all(k in idx for k in q):
                    a, b, d, e = (idx[k] for k in q)
                    zs = [V[k][2] for k in (a, b, d, e)]
                    if max(zs) - min(zs) < 0.22:
                        F += [[a, b, d], [a, d, e]]
        return (np.array(V), np.array(F), np.array(uv)) if F else None

    def shade(self, patch, strength, M):
        if patch is None or strength < 0.06:
            return []
        V, F, uv = patch
        tex = self.shadow_textures[max(min(int(round(strength * 8)), 8), 1) - 1]
        return [W.textured(V @ M[:, :3].T + M[:, 3], F, uv, tex, lit=False)]

    def update_shadow(self, t, M):
        shown = []
        hover = ramp(t, T_ARMOUR - 0.5, T_ARMOUR - 0.1) * (1 - ramp(t, B3 + 0.25, B3 + 0.38))
        hover = max(hover, ramp(t, B4 + 0.75, B4 + 1.1) * (1 - ramp(t, T_HIT - 0.05, T_HIT)))
        if hover >= 0.06:
            c = self.plate_at
            shown += self.shade(self.drape(c[0] - 0.32, c[1] - 0.12, 0.56, 0.82), hover, M)
        for i, o in enumerate(self.others):
            on = ramp(t, o["land"] - 0.14, o["land"]) * (1 - ramp(t, o["release"] - 0.02, o["release"] + 0.1))
            shown += self.shade(self.seats[i], on, M)
        land = SLEEVE_LAND[self.hero_slot]
        on = ramp(t, land - 0.14, land) * (1 - ramp(t, T_SHED + 0.02, T_SHED + 0.3))
        shown += self.shade(self.seats["hero"], on, M)
        self.shadow_layer.show(shown)

    # ── flak, sparks ────────────────────────────────────────────────────────────────────
    def build_effects(self):
        self.ray_layer = Layer()
        self.scene.add(self.ray_layer.group)
        # flak: two bursts beside the left wing, drifting back
        rng = np.random.default_rng(31)
        self.puff_tex = {}
        for k in range(5):
            for v in range(3):
                base = D.smoke_puff(k, v)
                self.puff_tex[k, v] = [W.frozen(np.dstack([base[..., :3], (base[..., 3] * f).astype(np.uint8)]))
                                       for f in (0.2, 0.4, 0.6, 0.8, 1.0)]
        fire = D._soft(77, "#FF7A14", "#FFE7A0", 1.0)
        glow = W.glow_texture("#FF9A2E", 0.95)
        v0 = keys(0.0, CAM)
        r0_, u0_ = three.camera_basis(v0[0] * DEG, v0[1] * DEG)
        eye = v0[3:6] - (v0[6] * r0_ + v0[7] * u0_) / v0[2]
        right, up, fwd = W.cam_basis(v0[0], v0[1])
        self.flak = []
        for born, px, py, depth in ((-0.07, 235, 655, 0.1), (0.30, 175, 1085, -1.0)):
            x, y = layout.to_units(px, py)
            k = (FOCAL + depth) / FOCAL / v0[2]
            centre = eye + (x * right + y * up) * k + fwd * depth
            puffs = []
            for j in range(30):
                off = rng.normal(0, 1, 3) * [0.42, 0.42, 0.34]
                puffs.append((off, rng.uniform(0.35, 0.85), int(rng.integers(3)), int(rng.integers(0, 3)),
                              quad_mob(self.puff_tex[0, 0][4])))
            shards = []
            for j in range(9):
                d = rng.normal(0, 1, 3)
                shards.append((d / np.linalg.norm(d), rng.uniform(0.5, 1.3), strip_mob(self.ray_tex)))
            self.flak.append(dict(born=born, c=centre, puffs=puffs, flash=quad_mob(fire), glow=quad_mob(glow), shards=shards))
        self.flak_layer = Layer()
        self.scene.add(self.flak_layer.group)
        # HeroS02's sparks: the same draws, in the same order
        rng = np.random.default_rng(11)
        self.sparks = []
        for k in range(70):
            root = self.hinge + np.array([rng.normal(0.02, 0.04), rng.uniform(-0.55, 0.55), rng.normal(0.02, 0.03)])
            d = np.array([rng.uniform(-0.35, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(0.0, 1.0)])
            d /= np.linalg.norm(d)
            r0 = rng.uniform(0.04, 1.25)
            long = rng.uniform(0.25, 0.8) * (1 - 0.3 * r0)
            self.sparks.append((root, d, r0, long, rng.uniform(0.08, 0.15), strip_mob(self.ray_tex)))
        self.spark_layer = Layer()
        self.scene.add(self.spark_layer.group)

    def update_effects(self, t, phi, theta):
        right, up, fwd = W.cam_basis(phi, theta)
        shown = []
        def card(mob, p, half):
            mob.points = np.array([p - right * half + up * half, p + right * half + up * half,
                                   p + right * half - up * half, p - right * half - up * half])
            shown.append(mob)

        for b in self.flak:
            d = t - b["born"]
            if not 0 <= d < 1.9:
                continue
            c = b["c"] + np.array([-0.35, -2.0, -0.2]) * d * (0.35 + 0.65 * min(d, 1.0))  # falls astern
            grow = 0.4 + 0.6 * (1 - np.exp(-d / 0.12)) + 0.30 * d
            age = min(int(d / 0.4), 2)
            fade = clip((1.9 - d) / 0.8)
            if d < 0.35:
                card(b["glow"], c + fwd * 0.5, (1.5 + 1.5 * d) * (1 - d / 0.36))
            for off, size, v, k0, mob in sorted(b["puffs"], key=lambda q: -float(q[0] @ fwd)):
                mob.paint = mob.paint.but(texture=self.puff_tex[min(k0 + age + 1, 4), v][int(round(fade * 4))])
                card(mob, c + off * grow, size * grow * 0.58)
            if d < 0.3:
                if d < 0.2:
                    card(b["flash"], c - fwd * 0.8, (0.45 + 2.4 * d) * (1 - d / 0.22))
                for dirn, long, mob in b["shards"]:
                    a = c + dirn * (0.25 + 5.0 * d * long)
                    self.set_strip(mob, a, a + dirn * long * 0.55 * (1 - d / 0.34), 0.11 * (1 - d / 0.34), fwd)
                    shown.append(mob)
        self.flak_layer.show(shown)
        sparks = []
        flash = 0.0
        if t >= T_HIT:
            tau = min(t, T_FREEZE) - T_HIT
            far = 1.45
            k = -np.log(1 - 1 / far) / 0.10
            run = far * (1 - np.exp(-k * tau))  # 1 at the still
            for root, d, r0, long, wide, mob in self.sparks:
                fall = np.array([0, 0, -0.5]) * max(tau - 0.10, 0.0) ** 2 * 3
                a = root + d * (0.03 + r0 * run) + fall
                length = long * min(0.35 + 0.65 * run, 1.0) * (1 - 0.2 * ramp(tau, 0.14, 0.36, "linear"))
                w = wide * (1 - 0.15 * ramp(tau, 0.16, 0.36, "linear")) * (1 - 0.15 * ramp(t, T_FREEZE, T_FREEZE + 0.2, "linear"))
                self.set_strip(mob, a, a + d * length, w, fwd)
                sparks.append(mob)
            flash = float(keys(tau, [(0.0, 7.0), (0.10, 1.6, "out3"), (0.36, 0.7, "linear")]))
            self.flash.move_to(self.hinge + [0.35, -0.3, 0.35])
        self.flash.intensity = flash
        self.spark_layer.show(sparks)

    # ── WRONG ───────────────────────────────────────────────────────────────────────────
    def build_word(self):
        word = D.at(D.text("WRONG", 150, Q("danger"), "BOLD"), 470, 380)
        self.word_home = word.get_center().copy()
        self.word = word
        self.word_scale = 1.0
        self.word_layer = Layer()
        self.scene.camera.add_fixed_in_frame_mobjects(word, self.word_layer.group)
        self.scene.add(self.word_layer.group)

    def update_word(self, t):
        if t < T_HIT:
            self.word_layer.show([])
            return
        s = float(1.4 - 0.4 * ramp(t, T_HIT, T_HIT + 0.15, "out3"))
        self.word.scale(s / self.word_scale, about_point=self.word_home)
        self.word_scale = s
        self.word_layer.show([self.word])

    # ── one instant ─────────────────────────────────────────────────────────────────────
    def at(self, t):
        v = keys(t, CAM)
        phi, theta, zoom = float(v[0]), float(v[1]), float(v[2])
        pin_w, pin_s = v[3:6].copy(), v[6:8]
        pin_w[2] += 0.4 * (-0.8) * sag(t) * (1 - ramp(t, B4 - 0.1, B4))  # the camera sags part of the way
        d = t - T_HIT
        if 0 <= d < 0.15:
            amp = 0.16 * (1 - d / 0.15)
            pin_s = pin_s + amp * np.array([0.5 * np.sin(2 * np.pi * d / 0.05), np.sin(2 * np.pi * d / 0.05 + 0.0)])
        cam = self.scene.camera
        cam.phi_tracker.set_value(phi * DEG)
        cam.theta_tracker.set_value(theta * DEG)
        cam.zoom_tracker.set_value(zoom)
        r, u = three.camera_basis(phi * DEG, theta * DEG)
        cam.frame.move_to(pin_w - (pin_s[0] * r + pin_s[1] * u) / zoom)
        self.update_lights(t, theta)
        self.update_sky(t, phi, theta, zoom)
        M = self.update_plane(t)
        self.update_armour(t, M)
        self.update_shadow(t, M)
        right, up, fwd = W.cam_basis(phi, theta)
        self.update_effects(t, phi, theta)
        self.update_hits_fx(t, M, fwd, right, up)
        self.update_word(t)


CARRY_EASE = 0.5


def drive(scene, stage, t0: float = 0.0, carry: float = 0.0) -> m.Mobject:
    """Run `stage` on the scene's clock: the frame at scene time s shows stage time t0 + s.

    A clip ends on a whole frame, a little after its last beat does, so its pictures run `carry` s
    past t0. The next scene starts that far on (no repeated or backward frame) and eases back to
    t0 + s over CARRY_EASE, so that later events land on their words.
    Returns the (empty) mobject whose updater does it; clear its updaters to hand over."""
    at = lambda s: stage.at(t0 + s + carry * (1 - ramp(s, 0.0, CARRY_EASE)))
    clockwork = m.Mobject()
    clockwork.add_updater(lambda mob: at(scene.time))
    at(0.0)
    scene.add(clockwork)
    return clockwork
