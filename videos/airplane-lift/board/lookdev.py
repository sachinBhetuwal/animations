"""Hero stills and key-beat pairs for Gate C, final renderer, 1080×1920.

    board/stills.sh                      # every still
    board/stills.sh hero_s01 key_B02.4_a # some of them
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import fiber
import flow
import lake
import tunnel as T
from airstills import KeyB012A, KeyB012B, KeyB036A, KeyB036B, KeyB041A, KeyB041B, screen_of  # noqa: F401
from kit import layout, three
from mesh import tube
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
DEG = m.DEGREES
CORE = layout.STAGE_CORE.center

CRUISE = flow.Wing(alpha=8)
LEVEL = flow.Wing(alpha=-3.9, finite=0.0)  # tilted to the zero-lift angle: the air leaves level
INV_DOWN = flow.Wing(alpha=-8, camber=-0.07)  # just rolled over: the nose now points down
INV_UP = flow.Wing(alpha=12, camber=-0.07)  # nose pushed up into the wind
FRONT = T.SHEET  # the smoke plane of the side views


def setup(scene, phi, theta, zoom, focal, pin, screen=CORE, exposure=None):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["cam"]["exposure"] if exposure is None else exposure
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    three.pin_to_screen(scene, np.asarray(pin, float), np.asarray(screen, float))


def veil(phi, theta, span=T.SPAN, sheet=FRONT):
    """Where the wing's far end falls on the smoke sheet, seen from this camera."""
    p, t = np.radians(phi), np.radians(theta)
    fwd = -np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])
    far = span[1] - sheet
    return -fwd[0] / fwd[1] * far, -fwd[2] / fwd[1] * far


def tunnel_shot(scene, phi=85.5, theta=-83, zoom=1.28, focal=34, pin=(0.75, 0, -0.1), screen=CORE, w=CRUISE,
                smoke=1.0, rake=False, sheet=FRONT, span=T.SPAN, **air):
    """The standard side-on view of the test section: a true cross-section with a little depth.
    Extra keywords go to the smoke (fiber.Air.texture)."""
    setup(scene, phi, theta, zoom, focal, pin, screen)
    T.lights(scene)
    scene.add(T.room(), T.wing(w, span=span), T.spar(w, span=span))
    if rake:
        scene.add(T.rake(w))
    if smoke:
        air.setdefault("veil", veil(phi, theta, span, sheet))
        scene.add(T.smoke(w, y=sheet, opacity=smoke * 0.9, **air))


def hook_view(scene, **kw):
    opts = dict(phi=78, theta=-70, zoom=1.1, focal=20, pin=(0.6, 0.0, -0.3), span=(-1.9, T.BACK), sheet=0.1, smoke=0.85)
    opts.update(kw)
    hidden = lambda sheet: (*veil(opts["phi"], opts["theta"], opts["span"], sheet), 0.94)
    opts.setdefault("veil", hidden(opts["sheet"]))
    scene_air = T.smoke(CRUISE, y=2.5, opacity=0.25, seed=40, veil=hidden(2.5))
    tunnel_shot(scene, **opts)
    scene.add(scene_air)


def over_top(w, lift=1.35, n=160):
    """The "longer path": one smooth arch from the nose to the trailing edge, high and clear of
    the skin as the 3/4 view shows it."""
    u = np.linspace(0, 1, n)
    start, end = complex(w.nose.real - 0.12, w.nose.imag + 0.22), complex(w.tail.real - 0.1, w.tail.imag + 0.75)
    x = start.real + (end.real - start.real) * u
    z = start.imag + (end.imag - start.imag) * u + lift * np.sin(np.pi * u) ** 0.75
    return x, z


def slugs(w, dt):
    """Smoke options for the two dyed packets, `dt` seconds of flight after they part at the nose."""
    return dict(slug=fiber.air(w).nose_tau + dt, slug_width=0.42, slug_band=(0.09, 2.3))


def finish_line(scene, w, top=1.55, bottom=-2.0, color=None):
    x = w.tail.real + 0.04
    z = np.linspace(w.tail.imag + bottom, w.tail.imag + top, 60)
    scene.add(T.dashed(np.full_like(z, x), z, color or Q("myth"), width=0.085, dash=0.24, gap=0.16, y=FRONT - 0.15))


def lift_arrow(scene, length=2.5, x=0.15, z=0.62, width=0.17):
    scene.add(T.arrow((x, z), (x, z + length), Q("top"), width=width, head=0.46, y=FRONT - 0.35))


def push_arrows(scene, w, length=1.05, xs=(3.05, 3.5, 3.95), drop=0.7):
    """The air being thrown down behind the wing: thin marks under the bent smoke, pointing the
    way it leaves."""
    lo = w.streamline(w.split_height() - 0.35)
    for x in xs:
        z0 = float(np.interp(x, lo.x, lo.z)) - drop
        scene.add(T.arrow((x, z0), (x + 0.2, z0 - length), "#F4F8FF", width=0.07, head=0.24, y=FRONT - 0.3))


# ── S01 hook ──────────────────────────────────────────────────────────────────────────────
class KeyB011A(m.ThreeDScene):
    """The school story's longer path, still intact."""

    broken = False

    def construct(self):
        hook_view(self)
        x, z = over_top(CRUISE)
        y = -2.05
        if not self.broken:
            self.add(T.dashed(x, z, LOOK.highlight, width=0.085, y=y))
        else:
            k = len(x) // 2
            self.add(T.dashed(x[: k - 9], z[: k - 9] + np.linspace(0.0, 0.5, k - 9), Q("myth"), width=0.1, y=y))
            n = len(x) - k - 9  # the rear half is carried off downstream
            self.add(T.dashed(x[k + 9:] + np.linspace(0.15, 0.35, n), z[k + 9:] + np.linspace(0.05, 0.55, n), Q("myth"),
                              width=0.1, y=y))
            self.add(T.cross((x[k] - 0.1, z[k] + 0.55), 0.85, Q("myth"), width=0.15, y=y - 0.1))
        self.wait(0.1)


class KeyB011B(KeyB011A):
    broken = True


class HeroS01(KeyB011B):
    pass


# ── S02 the race ──────────────────────────────────────────────────────────────────────────
def story_path(w, side, lift=0.34):
    """The school story's route round the section, nose to tail (side +1 over, -1 under): both
    start and end together."""
    P = w.profile
    i = int(np.argmin(P.real))
    half = P[: i + 1][::-1] if side > 0 else np.r_[P[i:], P[:1]]
    xs = np.linspace(w.nose.real, w.tail.real, 160)
    taper = np.clip(np.minimum((xs - xs[0]) / 0.45, (xs[-1] - xs) / 0.9), 0, 1)
    z = np.interp(xs, half.real, half.imag) + side * lift * np.sqrt(taper)
    return xs, z


def story(scene, w, f, opacity=1.0):
    """Two imagined packets, `f` of the way along, always level with each other."""
    for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
        xs, zs = story_path(w, side)
        scene.add(T.dashed(xs, zs, colour, width=0.055, dash=0.2, gap=0.14, y=FRONT - 0.2, opacity=0.8 * opacity))
        k = int(f * (len(xs) - 1))
        scene.add(T.marker((xs[k], zs[k]), colour, y=FRONT - 0.3 - 0.01 * side, opacity=opacity))


def race_shot(scene, pin=(0.95, 0, -0.1), **air):
    tunnel_shot(scene, zoom=1.14, pin=pin, **air)


class KeyB021A(m.ThreeDScene):
    """The school story, told as a diagram over faint smoke."""

    f, line = 0.06, False

    def construct(self):
        race_shot(self, density=0.45)
        story(self, CRUISE, self.f)
        if self.line:
            finish_line(self, CRUISE)
        self.wait(0.1)


class KeyB021B(KeyB021A):
    f, line = 0.62, True


class KeyB022A(KeyB021A):
    f, line = 1.0, True


class KeyB022B(m.ThreeDScene):
    """The race story struck out."""

    def construct(self):
        race_shot(self, density=0.35)
        x = CRUISE.tail.real + 0.04
        rng = np.random.default_rng(3)
        pieces = [(x + 0.0, CRUISE.tail.imag + z, Q("myth")) for z in np.linspace(-2.0, 1.5, 13)]
        for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
            xs, zs = story_path(CRUISE, side)
            pieces += [(xs[k], zs[k], colour) for k in range(8, 160, 14)]
        for px, pz, colour in pieces:
            c = np.array([px, pz]) + rng.normal(0, [0.2, 0.16])
            c[0] = min(c[0], x - 0.12)  # keep the debris clear of the button rail
            a = rng.uniform(-1.4, 1.4)
            d = np.array([np.sin(a), np.cos(a)]) * 0.13
            self.add(T.dashed(np.array([c[0] - d[0], c[0] + d[0]]), np.array([c[1] - d[1], c[1] + d[1]]), colour,
                              width=0.08, dash=1.0, y=FRONT - 0.2, opacity=0.85))
        self.add(T.cross((x - 0.75, CRUISE.tail.imag + 0.35), 2.1, Q("myth"), width=0.2))
        self.wait(0.1)


class KeyB023A(m.ThreeDScene):
    """The rake, the smoke just switched on."""

    upto = -2.0

    def construct(self):
        setup(self, 82, -66, 0.92, 22, (-0.3, 0, -0.1))
        T.lights(self)
        self.add(T.room(), T.wing(CRUISE), T.spar(CRUISE, clear=self.upto < 0), T.rake(CRUISE))
        self.add(T.smoke(CRUISE, upto=self.upto, since=-3.2, veil=(*veil(82, -66), 0.92)))
        self.wait(0.1)


class KeyB023B(KeyB023A):
    upto = 6.5


class KeyB024A(m.ThreeDScene):
    """What really happens: two dyed puffs of smoke, split at the nose."""

    dt = 1.5

    def construct(self):
        race_shot(self, pin=(1.22, 0, -0.1), density=0.32, **slugs(CRUISE, self.dt))  # the gold puff clear of the button rail
        finish_line(self, CRUISE)
        self.wait(0.1)


class KeyB024B(KeyB024A):
    dt = 3.5


class HeroS02(KeyB024B):
    pass


# ── S03 turning the air ───────────────────────────────────────────────────────────────────
class KeyB031A(m.ThreeDScene):
    w, mark = LEVEL, False

    def construct(self):
        tunnel_shot(self, w=self.w, zoom=1.22)
        n, t = self.w.nose, self.w.tail
        if self.mark:
            ref = np.linspace(t.real - 4.9, t.real, 60)
            self.add(T.dashed(ref, np.full_like(ref, t.imag), LOOK.highlight, width=0.05, y=FRONT - 0.2))
            x = np.linspace(n.real, t.real, 60)
            z = np.interp(x, [n.real, t.real], [n.imag, t.imag])
            self.add(T.dashed(x, z, Q("top"), width=0.075, y=FRONT - 0.25))
        self.wait(0.1)


class KeyB031B(KeyB031A):
    w, mark = CRUISE, True


class KeyB032A(m.ThreeDScene):
    upto, wake = 0.4, 0.0

    def construct(self):
        tunnel_shot(self, zoom=1.1, pin=(1.1, 0, -0.3), smoke=0.4)
        self.add(T.smoke(CRUISE, y=FRONT - 0.05, seed=13, upto=self.upto, wake=self.wake, veil=veil(85.5, -83, sheet=FRONT - 0.05),
                         tints=((0.0, 1.15, Q("top"), 1.0), (-1.15, 0.0, Q("bottom"), 1.0))))
        self.wait(0.1)


class KeyB032B(KeyB032A):
    upto, wake = None, 0.7


class KeyB033A(m.ThreeDScene):
    """The paddle analogy: water pushed backward."""

    s, boat = 0.25, False

    def construct(self):
        lake.setup(self)
        self.add(*lake.build(self.s).mobjects(water_arrow=True, boat_arrow=self.boat))
        self.wait(0.1)


class KeyB033B(KeyB033A):
    s, boat = 0.75, True


class KeyB034A(m.ThreeDScene):
    lift = False

    def construct(self):
        tunnel_shot(self, zoom=1.0, pin=(1.4, 0, 0.1), smoke=0.95, wake=0.8, focus=1.0)
        push_arrows(self, CRUISE)
        if self.lift:
            lift_arrow(self, 2.8)
        self.wait(0.1)


class KeyB034B(KeyB034A):
    lift = True


class HeroS03(KeyB034B):
    pass


class KeyB035A(m.ThreeDScene):
    high = False

    def construct(self):
        tunnel_shot(self, zoom=1.2, smoke=0.8, density=0.62, tints=((0.0, 1.15, Q("top"), 0.85),))
        for strength, size in ((1.0, (6.6, 3.9)), (0.85, (4.2, 2.3))):
            self.add(T.glow_patch((0.35, 1.2), *size, Q("low"), strength, y=FRONT + 0.06 - 0.02 * strength, tilt=-8))
        words = [("low", (2.35, 1.85), "#C9B6FF")] + [("high", (2.55, -1.85), "#FFB45C")] * self.high
        if self.high:
            for strength, size in ((1.0, (6.6, 3.7)), (0.85, (4.2, 2.2))):
                self.add(T.glow_patch((0.4, -1.5), *size, Q("high"), strength, y=FRONT + 0.06 - 0.02 * strength, tilt=-8))
            for x in (-0.8, 0.3, 1.4):
                z = float(np.interp(x, [-1.3, 3.0], [-0.55, -0.95]))
                self.add(T.arrow((x, z - 1.2), (x, z), Q("high"), width=0.11, head=0.3, y=FRONT - 0.3))
        lift_arrow(self, 2.1)
        marks = []
        for word, (x, z), colour in words:
            t = m.Text(word, font=LOOK.font, font_size=LOOK.type_scale["label"], color=colour, weight="BOLD")
            t.set_stroke(color="#0A0F18", width=8, opacity=0.85, background=True)
            marks.append(t.move_to(screen_of(self, (x, FRONT - 0.4, z))))
        self.add_fixed_in_frame_mobjects(*marks)
        self.wait(0.1)


class KeyB035B(KeyB035A):
    high = True


# ── S04 upside down ───────────────────────────────────────────────────────────────────────
class KeyB042A(m.ThreeDScene):
    """Rolled onto its back, nose still down: the air leaves going up."""

    w = INV_DOWN

    def construct(self):
        tunnel_shot(self, w=self.w, phi=80, theta=-74, zoom=1.2, focal=26, span=(-1.2, T.BACK))
        self.wait(0.1)


class KeyB042B(KeyB042A):
    w = INV_UP


class KeyB043A(m.ThreeDScene):
    lift = False

    def construct(self):
        tunnel_shot(self, w=INV_UP, phi=81, theta=-76, zoom=1.0, focal=28, pin=(1.35, 0, 0.1), span=(-1.2, T.BACK),
                    smoke=0.95, wake=0.8, focus=1.0)
        if self.lift:
            push_arrows(self, INV_UP)
            lift_arrow(self, 2.8, z=0.75)
        self.wait(0.1)


class KeyB043B(KeyB043A):
    lift = True


class HeroS04(KeyB043B):
    pass


class KeyB044A(m.ThreeDScene):
    def construct(self):
        tunnel_shot(self, zoom=1.0, pin=(1.4, 0, 0.1), smoke=0.95, wake=0.7, focus=1.0)
        push_arrows(self, CRUISE)
        lift_arrow(self, 2.4)
        self.wait(0.1)


class KeyB044B(m.ThreeDScene):
    """The loop's last frame: the hook's view again, the path gone."""

    def construct(self):
        hook_view(self)
        self.wait(0.1)
