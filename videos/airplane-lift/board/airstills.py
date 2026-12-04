"""The stills that leave the standard tunnel view: open sky (B01.2, B03.6) and the paper plane
in the tunnel (B04.1). Imported by lookdev.py."""

from functools import lru_cache

import manimgx as m
import numpy as np

import aircraft as A
import fiber
import flow
import skies
import tunnel as T
from kit import layout, three
from mesh import cam_basis, textured, tube
from look import LOOK

X, Q = LOOK.extra, LOOK.q
DEG = m.DEGREES
PAPER = flow.Wing(alpha=8, camber=0.0, thick=0.006, chord=4.6)
PAPER_LEVEL = flow.Wing(alpha=0.01, camber=0.0, thick=0.006, chord=4.6, finite=0.0)


def sheet(fn, nu=60, nv=24, **tex):
    """A fibrous vapour sheet on the surface fn(u, v) -> xyz, u along the flow."""
    u, v = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
    V = np.array([[fn(a, b) for a in u] for b in v]).reshape(-1, 3)
    uv = np.array([[a, b] for b in v for a in u])
    i = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]).ravel()
    F = np.r_[np.stack([i, i + 1, i + nu + 1], 1), np.stack([i, i + nu + 1, i + nu], 1)]
    return textured(V, F, uv, fiber.veil_texture(**tex), lit=False)


def trail(start, direction, length, width, drop=0.0, wave=0.0, seed=0, across=(0, 0, 1), **tex):
    start, d, a = (np.asarray(q, float) for q in (start, direction, across))

    def fn(u, v):
        w = width * (0.25 + 0.75 * u**0.6)
        return start + d * length * u + a * ((v - 0.5) * w + wave * np.sin(9 * u + seed) * u) - np.array([0, 0, drop * u**1.5])

    return sheet(fn, seed=seed, **tex)


def sky_setup(scene, phi, theta, zoom, pin, sky, focal=30.0, screen=(-0.3, 0.55), depth=15.0):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = X["cam"]["exposure"], X["cam"]["bloom"], X["cam"]["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    three.pin_to_screen(scene, np.asarray(pin, float), np.asarray(screen, float))
    skies.flight_lights(scene, sky, theta)
    scene.add(skies.backdrop(scene, sky, depth=depth))


def screen_of(scene, p):
    """Where world point p is drawn, in frame units from the centre."""
    cam = scene.camera
    phi, theta = np.degrees(cam.phi_tracker.get_value()), np.degrees(cam.theta_tracker.get_value())
    right, up, fwd = cam_basis(phi, theta)
    q = np.asarray(p, float) - cam.frame.get_center()
    f = cam.focal_distance_tracker.get_value()
    k = f / (f + q @ fwd) * cam.zoom_tracker.get_value()
    return np.array([q @ right * k, q @ up * k, 0.0])


def dart_vapour() -> list:
    """(sheet, seed, texture options): two faint wisps off the dart's wingtips, a body long."""
    made = []
    for k, y in enumerate((-1.25, 1.25)):
        kw = dict(opacity=0.5, color="#EAF5FF", strands=7.0, edge=0.45, head=0.08, tail=0.8, soft=0.85)
        made.append((trail((1.95, y, -0.27), (1, 0.04 * y, -0.1), 3.8, 0.55, drop=0.35, seed=k, **kw), k, kw))
    return made


def jet_vapour() -> list:
    """(sheet, seed, texture options): soft many-fibred wisps off the jet's wingtips, spreading as
    they age and gone within a body length. No twist: nothing waves or curls (user)."""
    made = []
    for k, side in enumerate((-1, 1)):
        for j, across in enumerate(((0, 0, 1), (0, 0.8 * side, 0.6))):
            seed = 5 + 2 * k + j
            kw = dict(opacity=0.75, color="#F4FAFF", strands=8.0, edge=0.45, head=0.015, tail=0.82, soft=0.85)
            # from the tail of the tip tank (y 2.445, z 0.016), so it stays on it through the roll
            made.append((trail((1.52, side * 2.445, 0.016), (1, 0.012 * side * (j + 1), 0.006 * (2 * j - 1)), 3.4, 0.62,
                               seed=seed, across=across, **kw), seed, kw))
    return made


class KeyB012A(m.ThreeDScene):
    """The paper dart, flying with no curve at all."""

    def construct(self):
        sky_setup(self, 64, -112, 1.28, (0.15, 0, -0.2), "open", screen=(-0.35, 0.65))
        plane = A.paper_plane().rotate(8 * DEG, axis=m.UP, about_point=m.ORIGIN)
        self.add(plane)
        self.add(*[v[0] for v in dart_vapour()])
        self.wait(0.1)


class KeyB012B(m.ThreeDScene):
    """The jet, upside down and still level."""

    def construct(self):
        sky_setup(self, 76, -108, 1.05, (0.0, 0, 0.0), "open", screen=(-0.18, 0.6))
        jet = A.jet().rotate(180 * DEG, axis=m.RIGHT, about_point=m.ORIGIN)
        self.add(jet)
        self.add(*[v[0].rotate(180 * DEG, axis=m.RIGHT, about_point=m.ORIGIN) for v in jet_vapour()])
        self.wait(0.1)


# ── B03.6: three tons of air every second ───────────────────────────────────────────────────
EDGE = 9.35 * 0.582  # one tonne of air at sea level is a cube 9.35 m on a side
VIEW = -20.0  # the camera's theta: from behind, so the span reads against the cubes
_R = np.array([-np.sin(np.radians(VIEW)), np.cos(np.radians(VIEW)), 0.0])
_N = np.array([np.cos(np.radians(VIEW)), np.sin(np.radians(VIEW)), 0.0])  # toward the camera
def _under(sx, z):
    return tuple(_R * sx + _N * 0.6 + np.array([0, 0, z]))


FIRST = [_under(0.0, -4.7)]  # one cube forming in the falling sheet
CUBES = [_under(-3.2, -4.5), _under(3.2, -4.5), _under(0.0, -11.0)]  # three, the camera pulled back
YAW = VIEW + 90 + 6


@lru_cache(maxsize=None)
def glass_texture(top: bool = False) -> np.ndarray:
    """One face of a block of air: a blue glass tint, brighter toward the edges, with a glint."""
    n = 256
    u = np.linspace(0, 1, n)[None, :] * np.ones((n, 1))
    v = np.linspace(0, 1, n)[:, None] * np.ones((1, n))
    rim = np.clip(1 - np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) / 0.16, 0, 1) ** 2
    glint = np.exp(-((u + v * 0.55 - 0.42) / 0.05) ** 2) + 0.5 * np.exp(-((u + v * 0.55 - 0.58) / 0.02) ** 2)
    colour = np.array([196, 232, 255]) if top else np.array([52, 128, 205])
    col = colour + (255 - colour) * np.clip(0.75 * rim + glint, 0, 1)[..., None]
    a = np.clip((0.34 if top else 0.24) + 0.34 * rim + 0.2 * glint, 0, 1)
    out = np.dstack([col, a * 255]).astype(np.uint8)
    out.setflags(write=False)
    return out


def air_cube(center, seed, yaw=YAW, s=EDGE):
    c = np.asarray(center, float)
    t = np.radians(yaw)
    ex, ey, ez = (np.array(q) * s / 2 for q in ([np.cos(t), np.sin(t), 0], [-np.sin(t), np.cos(t), 0], [0, 0, 1]))
    parts = []
    for n, (a, b, d) in enumerate(((ex, ez, -ey), (ex, ez, ey), (ey, ez, -ex), (ey, ez, ex), (ex, ey, -ez), (ex, ey, ez))):
        V = np.array([c + d - a + b, c + d + a + b, c + d + a - b, c + d - a - b])
        tex = fiber.veil_texture(seed=seed * 7 + n, color="#E4F3FF", opacity=0.45, strands=26.0, head=0.02, tail=0.04,
                                 edge=0.04, w=512, h=512)
        quad = np.array([[0, 1, 2], [0, 2, 3]])
        uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
        parts.append(textured(V, quad, uv, glass_texture(top=n == 5), lit=False))
        parts.append(textured(V, quad, uv, tex, lit=False))
    corners = {(i, j, k): c + i * ex + j * ey + k * ez for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)}
    for p in corners:
        for axis in range(3):
            if p[axis] < 0:
                q = tuple(-v if n == axis else v for n, v in enumerate(p))
                parts.append(tube(np.stack([corners[p], corners[q]]), "#F4FAFF", radius=0.045, sides=8))
    return m.Group(*parts)


def downwash(**size) -> list:
    """The air the wing leaves behind, seen from astern: faint cool fibres sinking and sweeping
    back into haze, and a curl off each wingtip (outer side rising, inner side sinking).
    Returns (sheet, seed, texture options), so a scene can set the vapour flowing."""
    parts = []
    for k, (x0, z0, drop, back) in enumerate(((1.15, 0.05, 6.5, 10.0), (1.35, -0.05, 9.5, 12.0), (1.0, 0.0, 3.8, 8.0))):
        def fn(u, v, x0=x0, z0=z0, drop=drop, back=back, k=k):
            y = (v - 0.5) * 5.8 * (1 + 0.45 * u)
            return np.array([x0 + back * u, y, z0 - drop * u**1.25])

        kw = dict(opacity=0.65, color="#C4E0FF", strands=34.0, head=0.04, tail=0.72, edge=0.2, **size)
        parts.append((sheet(fn, seed=30 + k, **kw), 30 + k, kw))
    for side in (-1, 1):
        for k, phase in enumerate((0.0, 2.1, 4.2)):
            def curl(u, v, side=side, phase=phase):
                a = phase + 2.2 * np.pi * u + 3.0 * v  # a broad twisting tuft, not a drawn spiral
                r = (0.12 + 1.0 * u**0.8) * (0.55 + 0.6 * v)
                return np.array([0.8 + 5.5 * u, side * (3.05 + r * np.cos(a)), 0.12 - 1.7 * u + r * np.sin(a)])

            seed = 60 + k + (side > 0) * 3
            kw = dict(opacity=0.42, color="#E8F4FF", strands=30.0, head=0.06, tail=0.65, edge=0.45, **size)
            parts.append((sheet(curl, nu=90, nv=24, seed=seed, **kw), seed, kw))
    return parts


class KeyB036A(m.ThreeDScene):
    cubes, zoom, pin, at = FIRST, 0.69, -3.0, (-0.5, 1.5)

    def construct(self):
        sky_setup(self, 83, VIEW, self.zoom, (0.0, 0, self.pin), "warm", focal=60.0, screen=self.at, depth=24.0)
        self.add(A.cessna(0.9).rotate(4 * DEG, axis=m.UP, about_point=m.ORIGIN))
        self.add(*[v[0] for v in downwash()])
        words = []
        for i, c in enumerate(self.cubes):
            self.add(air_cube(c, i + 1))
            t = m.Text("1 ton", font=LOOK.font, font_size=48, color="#FFFFFF", weight="BOLD")
            t.set_stroke(color="#10243C", width=7, opacity=0.8, background=True)
            y = np.array([-np.sin(YAW * DEG), np.cos(YAW * DEG), 0.0])
            words.append(t.move_to(screen_of(self, np.array(c) - y * EDGE / 2)))
        self.add_fixed_in_frame_mobjects(*words)
        self.wait(0.1)


class KeyB036B(KeyB036A):
    cubes, zoom, pin, at = CUBES, 0.47, -5.4, (-0.52, 1.46)


# ── B04.1: the paper plane in the tunnel ────────────────────────────────────────────────────
class KeyB041A(m.ThreeDScene):
    w, b = PAPER_LEVEL, False

    def construct(self):
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = X["cam"]["exposure"], X["cam"]["bloom"], X["cam"]["ssao"]
        self.set_camera_orientation(phi=76 * DEG, theta=-80 * DEG, zoom=1.1, focal_distance=30)
        three.pin_to_screen(self, np.array([1.25, 0, 0.1]), np.asarray(layout.STAGE_CORE.center, float) + [0.35, 0, 0])
        T.lights(self)
        centre = np.array([0.92, 0, 0])
        plane = A.paper_plane().shift(centre).rotate(self.w.alpha * DEG, axis=m.UP, about_point=m.ORIGIN)
        sting = tube(np.array([[0.9, 0.0, -0.12 - 0.9 * np.tan(self.w.alpha * DEG)], [0.9, 0.0, T.FLOOR]]), "#8D96A6", radius=0.07)
        self.add(T.room(), T.footing(0.9, 0.0), T.smoke(self.w, y=0.04, opacity=0.85, wake=0.7 if self.b else 0.0,
                                                       focus=1.0 if self.b else 0.0), sting, plane)
        self.add(T.smoke(self.w, y=2.2, opacity=0.25, seed=40))
        if self.b:
            s = np.linspace(0, 1, 90)
            nose, tail = self.w.nose, self.w.tail
            x = nose.real + (tail.real - nose.real) * s
            z = nose.imag + (tail.imag - nose.imag) * s + 0.5 * np.sin(np.pi * s / 2) ** 0.4 + 0.95 * np.sin(np.pi * s) ** 0.8
            self.add(T.dashed(x, z, Q("myth"), width=0.08, y=-1.6, opacity=0.6))
            self.add(T.cross((x[55], z[55]), 0.85, Q("myth"), width=0.15, y=-1.75))
            up = nose.real + 0.27 * (tail.real - nose.real)
            self.add(T.arrow((up, 0.1), (up, 2.55), Q("top"), width=0.17, head=0.46, y=-0.45))
        self.wait(0.1)


class KeyB041B(KeyB041A):
    w, b = PAPER, True
