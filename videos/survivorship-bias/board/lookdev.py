"""Hero stills for Gate C, final renderer, 1080×1920.

    python -m kit.stills videos/survivorship-bias/board/lookdev.py HeroS01 end videos/survivorship-bias/board/hero_s01.png
"""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import airfield as F
import hangar as H
import studio as S
import world as W
from kit import captions, layout, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
DEG = m.DEGREES
CORE = layout.STAGE_CORE.center
MAXW = 800 / layout.UNIT  # no overlay is wider than the stage


def setup(scene, phi, theta, zoom, focal, pin, screen=CORE, lit=True, **light):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["cam"]["exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    if lit:
        W.lights(scene, **light)
    three.pin_to_screen(scene, pin, np.asarray(screen, float))


def text(s, size="label", color=None, weight="SEMIBOLD", stroke=6):
    t = m.Text(s, font=LOOK.font, font_size=LOOK.type_scale.get(size, size) if isinstance(size, str) else size,
               color=color or LOOK.text, weight=weight)
    t.scale(0.64)
    if t.width > MAXW:
        t.scale(MAXW / t.width)
    t.set_stroke(color="#0B1020", width=stroke, opacity=0.65, background=True)
    return t


def at(mob, px, py):
    """Place at a reference pixel (1080×1920, y down)."""
    x, y = layout.to_units(px, py)
    return mob.move_to([x, y, 0])


def cap(s):
    return captions.chunk_mobject(s.split(), None, LOOK.captions)


def hud(scene, *mobs):
    scene.add_fixed_in_frame_mobjects(*mobs)


def flight(scene, sky, phi, theta, zoom, focal, pin, screen=CORE, depth=12.0, **light):
    setup(scene, phi, theta, zoom, focal, pin, screen, lit=False)
    W.flight_lights(scene, sky, theta, **light)
    scene.add(W.backdrop(scene, sky, depth))


def streak_texture():
    """A spark in flight: a white-hot head (the top row) trailing off through orange."""
    h, w = 256, 64
    v = np.linspace(1, 0, h)[:, None] * np.ones((1, w))  # 1 at the head
    x = np.ones((h, 1)) * np.linspace(-1, 1, w)[None]
    core = np.exp(-(x / (0.16 + 0.12 * v)) ** 2)
    halo = np.exp(-(x / 0.55) ** 2) * 0.35
    a = np.clip((core + halo) * v**1.4 * np.clip((1 - v) / 0.06, 0, 1), 0, 1)
    heat = np.clip(v**1.6 * core, 0, 1)
    stops = [0.0, 0.35, 0.65, 1.0]
    cols = np.array([W.rgb(c) for c in ("#E2570C", "#FF9A1C", "#FFD861", "#FFFBE6")])
    col = np.stack([np.interp(heat, stops, cols[:, c]) for c in range(3)], -1)
    a[:, [0, -1]] = 0
    return W.frozen((np.dstack([col, a]) * 255).astype(np.uint8))


def spot(scene, px, py, d=0.0):
    """The world point drawn at reference pixel (px, py), `d` units beyond the camera's look-at depth."""
    cam = scene.camera
    phi, theta = np.degrees(cam.phi_tracker.get_value()), np.degrees(cam.theta_tracker.get_value())
    zoom, f = cam.zoom_tracker.get_value(), cam.focal_distance_tracker.get_value()
    right, up, fwd = W.cam_basis(phi, theta)
    x, y = layout.to_units(px, py)
    k = (f + d) / f / zoom
    return cam.frame.get_center() + (x * right + y * up) * k + fwd * d


def streak(scene, a, b, width):
    """The corners of a flat strip from a to b, turned to face the camera."""
    cam = scene.camera
    _, _, fwd = W.cam_basis(np.degrees(cam.phi_tracker.get_value()), np.degrees(cam.theta_tracker.get_value()))
    side = np.cross(b - a, fwd)
    side = side / np.linalg.norm(side) * width / 2
    return np.array([a - side, b - side, b + side, a + side])


def sprite(scene, a, b, width, tex):
    """A textured strip from a (the texture's bottom) to b (its top)."""
    c = streak(scene, np.asarray(a, float), np.asarray(b, float), width)
    uv = np.array([[0, 1], [0, 0], [1, 0], [1, 1]], float)
    return W.textured(c, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)


def spark(scene, a, b, width, color, opacity=1.0):
    """A thin bright shard: pointed at both ends, thickest near its head b."""
    c = streak(scene, a, b, width)
    mid = a + (b - a) * 0.72
    side = (c[3] - c[0]) / 2
    V = np.array([a, mid - side, b, mid + side])
    return W.unlit((V, np.array([[0, 1, 2], [0, 2, 3]])), color, opacity)


def some_holes(step=2, eng=7):
    pts = W.hit_points()
    return pts["fuselage"][::step] + pts["fuel"][::step] + pts["other"][::step] + pts["engines"][::eng]


def hook_holes():
    """The hook's survivor: hit mostly in the body, so "where the holes are" points somewhere.
    A handful elsewhere and one on an engine (the engines did take hits, only fewer)."""
    pts = W.hit_points()
    body = [p for p in pts["fuselage"] if -1.75 < p[1] < 1.0]  # ahead of the tailplane
    wings = [p for p in pts["other"] if p[1] > -1.0][::7]
    tail = [p for p in pts["other"] if p[1] <= -1.0][::11]
    return body + list(pts["fuel"][::12]) + wings + tail + list(pts["engines"][::39])


class HeroS01(m.ThreeDScene):
    """Hook: the bomber coming home over a sea of cloud, holes all over its body."""

    def construct(self):
        flight(self, "home", 55, -61, 1.09, 20, [0, 0.0, 0.0], CORE + np.array([-0.22, -0.15, 0]))
        plane = m.Group(W.bomber(prop_angle=0.5), W.hits(hook_holes(), r=0.045))
        plane.rotate(9 * DEG, axis=np.array([0.0, 1.0, 0.0]), about_point=m.ORIGIN)
        self.add(plane)
        hud(self, cap("with holes in its body."))
        self.wait(0.1)


class HeroS02(m.ThreeDScene):
    """'Wrong.': the steel plate meant for the thickest holes bounces off them."""

    def construct(self):
        flight(self, "high", 50, -72, 1.06, 20, [0, -0.25, 0.3], CORE + np.array([-0.15, -0.55, 0]))
        a0, a1 = 22, 150
        plate = W.sleeve(-1.0, 0.2, W.fuselage_profile, a0=a0, a1=a1, gap=0.025, thick=0.075)
        ring = plate.get_family()
        z_axis = float(W.surface_z(0.0, -0.4))
        lo, hi = plate.get_critical_point(m.DL + m.IN), plate.get_critical_point(m.UR + m.OUT)
        hinge = np.array([hi[0] - 0.04, -0.4, lo[2] + 0.03])  # its right edge still on the skin
        plate.scale(1.28, about_point=hinge)
        plate.rotate(66 * DEG, axis=m.UP, about_point=hinge).rotate(-17 * DEG, axis=m.OUT, about_point=hinge)
        plate.shift([0.16, 0.0, 0.22])  # just off the skin again, still kicking away
        rng = np.random.default_rng(11)
        marks = []
        tex = streak_texture()
        for k in range(70):  # sparks sprayed off the edge that struck, fanning up and out
            root = hinge + np.array([rng.normal(0.02, 0.04), rng.uniform(-0.55, 0.55), rng.normal(0.02, 0.03)])
            d = np.array([rng.uniform(-0.35, 1.0), rng.uniform(-1.0, 1.0), rng.uniform(0.0, 1.0)])
            d /= np.linalg.norm(d)
            r0 = rng.uniform(0.04, 1.25)
            long = rng.uniform(0.25, 0.8) * (1 - 0.3 * r0)
            marks.append(sprite(self, root + d * r0, root + d * (r0 + long), rng.uniform(0.08, 0.15), tex))
        self.add(W.bomber(prop_angle=0.9), W.hits(hook_holes(), r=0.047), plate, *marks,
                 m.PointLight(hinge + [0.35, -0.3, 0.35], color="#FFB45C", intensity=1.6, radius=2.2))
        word = at(text("WRONG", 150, Q("danger"), "BOLD"), 470, 380)
        hud(self, word, cap("Where the holes are, right? Wrong."))
        self.wait(0.1)


class HeroS03(m.ThreeDScene):
    """The flight line: 400 places running back to the huts, 359 filled, 41 painted places empty."""

    def construct(self):
        setup(self, F.PHI, F.THETA, F.ZOOM, F.FD, F.TARGET, np.zeros(2), lit=False)
        W.flight_lights(self, "field", F.THETA, key_i=1.9, env=0.55)
        self.add(W.backdrop(self, "field", depth=3200.0), F.field())
        a = text("359 came back", "label", LOOK.highlight, stroke=5)
        b = text("41 didn't", "label", Q("expected"), stroke=5)
        row = m.VGroup(a, b).arrange(m.RIGHT, buff=0.55)
        at(row, 470, 345)
        note = at(text("example numbers", "small", LOOK.highlight, "MEDIUM", stroke=4), 470, 425)
        hud(self, row, note, cap("359 come back. 41 don't."))
        self.wait(0.1)


class HeroS04(m.ThreeDScene):
    """The gap, built from objects, in the hangar: a 54-place rack where 39 rounds stand and 15
    drilled places stay empty; the engine cowls are visibly less holed."""

    def construct(self):
        setup(self, 69, -90, 1.02, 24, [0, -0.9, 0.2], CORE + np.array([-0.16, -0.75, 0]), lit=False)
        H.lights(self)
        pts = W.hit_points()
        rest = pts["fuselage"][::2] + pts["fuel"][::2] + pts["other"][::2]
        z = W.GROUND
        wheels = [W.contact([x, y, z + 0.02], 1.1, 0.8) for x, y in ((W.ENG_X, 0.2), (-W.ENG_X, 0.2), (0.0, 1.75))]
        self.add(H.interior(), W.contact([0.0, -0.3, z + 0.015], 5.2, 3.6), *wheels,
                 W.bomber(prop_angle=1.2, gear=True), W.hits(rest, r=0.036, opacity=0.9), W.hits(pts["engines"][::3], r=0.036),
                 W.tally_rack((0, -3.9, z + 0.1)))
        exp = m.VGroup(text("expected", 62, Q("expected")), text("54", 170, Q("expected"), "BOLD")).arrange(m.DOWN, buff=0.1)
        seen = m.VGroup(text("seen", 62, Q("hits")), text("39", 170, Q("hits"), "BOLD")).arrange(m.DOWN, buff=0.1)
        at(exp, 285, 390)
        at(seen, 660, 390)
        hud(self, exp, seen, cap("The survivors show only 39."))
        self.wait(0.1)


class HeroS05(m.ThreeDScene):
    """One engine hit each: of five planes, two go down burning."""

    def construct(self):
        flight(self, "storm", 58, -74, 1.03, 22, [0, 0.0, 0.0], CORE + np.array([-0.15, -0.35, 0]), depth=16.0)
        rng = np.random.default_rng(8)
        # the three that fly on: far, farther, and one big in the foreground
        for k, (px, py, d, sc) in enumerate(((300, 640, 4.0, 0.30), (700, 600, 6.0, 0.27), (395, 1150, -2.0, 0.55))):
            side = 1 if k % 2 else -1
            here = [q for q in W.hit_points()["engines"] if q[0] * side > 0 and q[1] > 0.3][3]
            g = m.Group(W.bomber(prop_angle=0.3 + k), W.hits([here], r=0.13))
            g.scale(sc, about_point=m.ORIGIN).shift(spot(self, px, py, d))
            self.add(g)
        # the two going down: banked so the wings still read, nose low, burning
        right, up, fwd = W.cam_basis(58, -74)
        for px, py, d, sc, side in ((255, 860, 1.5, 0.48, -1), (695, 975, 0.0, 0.52, 1)):
            nose = right * -side * 0.62 - up * 0.52 + fwd * 0.45  # diving toward the middle
            nose /= np.linalg.norm(nose)
            back = -fwd * 0.72 + up * 0.62 + right * side * 0.30  # its back toward us, so the wings read
            back -= nose * (back @ nose)
            back /= np.linalg.norm(back)
            turn = np.column_stack([np.cross(nose, back), nose, back])
            burning = np.sign(turn[:, 0] @ (right * side + up * 0.5))  # the engine on the outer side
            g = W.bomber(prop_angle=1.7)
            g.scale(sc, about_point=m.ORIGIN).apply_matrix(turn, about_point=m.ORIGIN)
            e = turn @ (np.array([burning * W.ENG_X, 0.62, 0.22]) * sc)
            p = spot(self, px, py, d)
            g.shift(p)
            start = p + e
            away = right * side * 1.0 + up * 0.85  # the way the fire and smoke stream
            away /= np.linalg.norm(away)
            across = right * -side * 0.85 + up * 1.0
            across /= np.linalg.norm(across)
            smoke = []
            for j in range(120):
                u = j / 119
                c = start + away * (0.35 + 2.7 * u) + up * 0.35 * u**2 + rng.normal(0, 0.025 + 0.13 * u, 3)
                smoke.append((c, (0.17 + 0.62 * u) * rng.uniform(0.75, 1.25), u))
            self.add(g)
            self.add(*[W.billboard(c, r, r, smoke_puff(int(u * 5), j % 3), 58, -74) for j, (c, r, u) in enumerate(smoke[::-1])])
            for j, (spread, long, wide) in enumerate(((0.0, 1.55, 0.46), (0.10, 1.15, 0.34), (-0.12, 1.0, 0.30), (0.02, 0.7, 0.36))):
                base = start - away * 0.08 + across * spread * 0.9 + [0, -0.05 - 0.01 * j, 0.04]
                self.add(sprite(self, base, base + away * long + across * spread * 1.4, wide, flame_tongue(j + (side > 0) * 4)))
            for _ in range(16):
                u = rng.uniform(0.25, 1.0)
                q = start + away * 2.2 * u + across * rng.normal(0, 0.22) + [0, -0.15, 0]
                self.add(spark(self, q, q + away * rng.uniform(0.06, 0.16), 0.035, "#FFB23C"))
            self.add(m.PointLight(start + [0.0, -0.45, 0.5], color="#FF8A2A", intensity=0.45, radius=1.2))
        big = at(text("2 in 5", 180, Q("danger"), "BOLD", stroke=4), 470, 340)
        sub = at(text("one engine hit · example estimate", "small", LOOK.text, "MEDIUM", stroke=2), 470, 478)
        hud(self, big, sub, cap("about 2 times in 5."))
        self.wait(0.1)


def _soft(seed, inner, outer, alpha):
    n = 128
    yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.sqrt(xx**2 + yy**2) * (1 + 1.1 * (W.fbm(n, n, 32, seed) - 0.5))
    a = np.clip((1 - r) / 0.55, 0, 1) * alpha * 0.85
    shade = np.clip(0.5 - 0.6 * yy + 0.9 * (W.fbm(n, n, 20, seed + 7) - 0.5), 0, 1)  # lighter on top
    col = W.rgb(inner) + (W.rgb(outer) - W.rgb(inner)) * shade[..., None]
    return W.frozen((np.dstack([col, a]) * 255).astype(np.uint8))


def smoke_puff(k, v=0):
    dark = ["#0C0B0C", "#141315", "#1D1D21", "#28292F", "#34363D"][min(k, 4)]
    light = ["#2B2726", "#37363A", "#47484E", "#585B63", "#686C75"][min(k, 4)]
    return _soft(200 + 10 * v + k, dark, light, 0.80 - 0.13 * min(k, 4))


def flame_tongue(seed):
    """One lick of flame: white-hot at the root, orange, then ragged dark red at the tip."""
    h, w = 384, 128
    v = np.linspace(0, 1, h)[::-1, None] * np.ones((1, w))  # 0 at the root (bottom row)
    x = np.ones((h, 1)) * np.linspace(-1, 1, w)[None]
    n1 = W.fbm(h, w, 48, 400 + seed) - 0.5
    n2 = W.fbm(h, w, 20, 430 + seed) - 0.5
    x = x + n1 * 1.1 * v + n2 * 0.5 * v
    half = 0.80 * np.sin(np.pi * np.clip(v * 0.82 + 0.13, 0, 1)) ** 0.8 * (1 - 0.35 * v)
    body = np.clip((half - np.abs(x)) / np.maximum(half * 0.75, 1e-3), 0, 1)
    a = np.clip(body * 1.5 + n2 * 1.4 * v, 0, 1) * np.clip((1 - v) / 0.5 + n1 * 0.8, 0, 1) * np.clip(v / 0.07, 0, 1)
    heat = np.clip(body * (1.25 - v) + n1 * 0.5, 0, 1)
    stops = [0.0, 0.25, 0.5, 0.75, 1.0]
    cols = np.array([W.rgb(c) for c in ("#8E1F0C", "#D63D0E", "#FF7A14", "#FFC23A", "#FFF6CC")])
    col = np.stack([np.interp(heat, stops, cols[:, c]) for c in range(3)], -1)
    a[:, [0, -1]] = 0
    return W.frozen((np.dstack([col, a]) * 255).astype(np.uint8))


class HeroS06(m.ThreeDScene):
    """'So armour the engines': riveted steel plates seated flush on both engines."""

    def construct(self):
        flight(self, "clear", 67, 62, 1.07, 20, [0, 0.4, 0.1], CORE + np.array([0.25, -0.35, 0]), key_i=2.4, env=0.45)
        self.add(W.bomber(prop_angle=0.5), W.hits(some_holes(2, 40), r=0.043))
        for s_ in (1, -1):
            x = s_ * W.ENG_X
            self.add(W.sleeve(0.80, 1.27, W.nacelle_profile, x0=x, a0=-25, a1=205, gap=0.01, thick=0.05),
                     W.sleeve(0.22, 0.76, W.nacelle_profile, x0=x, a0=22, a1=158, gap=0.012, thick=0.048),
                     W.billboard((x, 1.0, 0.55), 1.1, 0.7, W.glow_texture("#FFF1C9", 0.22), 67, 62))
        hud(self, cap("So armour the engines,"))
        self.wait(0.1)


class HeroS07(m.ThreeDScene):
    """The one who made it, on air beside the 4:00 clock; behind them, in the dark, the others."""

    def construct(self):
        setup(self, S.PHI, S.THETA, S.ZOOM, S.FD, S.PIN, CORE + np.array([-0.12, -0.5, 0]), lit=False)
        S.lights(self)
        self.add(S.room(wood()))
        hud(self, cap("Nobody invites them on a podcast."))
        self.wait(0.1)


class HeroWald(m.ThreeDScene):
    """B03.1: Wald introduced through the work itself: his memo's title and his example's table."""

    def construct(self):
        setup(self, 33, -90, 0.97, 20, [0, 0.15, 0.0], CORE + np.array([-0.12, 0.05, 0]), key=(-4, 1, 5), key_i=1.7, env=0.45)
        self.add(W.quad(24, 28, wood(), (0, 0, -0.3), roughness=0.42))
        memo = W.quad(4.3, 5.65, memo_page(), (0, 0, 0), roughness=0.9).rotate(1.2 * DEG, axis=m.OUT).shift([-0.55, -0.75, -0.22])
        under = W.quad(4.3, 5.65, W.frozen(np.full((8, 8, 4), (196, 184, 158, 255), np.uint8)), (0, 0, 0), roughness=0.9)
        under.rotate(-7 * DEG, axis=m.OUT).shift([-0.25, -0.6, -0.26])
        plane = W.bomber(prop_angle=0.9).scale(0.55, about_point=m.ORIGIN).rotate(-36 * DEG, axis=m.OUT, about_point=m.ORIGIN).shift([1.85, 2.3, 0.4])
        a, b = np.array([1.35, -3.1, -0.14]), np.array([2.75, -0.45, -0.14])
        u = (b - a) / np.linalg.norm(b - a)
        pencil = [W.solid(W._tube_mesh([a, b], 0.1, 6), "#D9A12E", roughness=0.4),
                  W.solid(W.loft([circle(b, u, 0.1), circle(b + u * 0.34, u, 0.026)]), "#D8B68A", roughness=0.8),
                  W.solid(W.loft([circle(b + u * 0.34, u, 0.026), circle(b + u * 0.43, u, 0.002)]), "#2A2A2E", roughness=0.5),
                  W.solid(W._tube_mesh([a - u * 0.28, a], 0.105, 14), "#C97D7D", roughness=0.7)]
        rounds = [W.bullet((x, y, -0.29), h=0.55, r=0.095) for x, y in ((-2.55, 2.75), (-2.1, 3.0), (-2.85, 3.2))]
        brass = m.Group(W.solid([c for c, _ in rounds], "#C99A3C", metallic=0.9, roughness=0.25),
                        W.solid([t for _, t in rounds], "#B7794A", metallic=0.9, roughness=0.25))
        self.add(under, W.contact((1.8, 2.3, -0.2), 3.8, 2.2), memo, plane, *pencil, brass,
                 m.PointLight((-1.5, 1.5, 2.2), color="#FFC873", intensity=2.0, radius=8))
        name = at(text("Abraham Wald", 96, LOOK.text, "BOLD"), 470, 330)
        sub = at(text("mathematician · 1943", "small", LOOK.highlight, "MEDIUM"), 470, 438)
        hud(self, name, sub, cap("worked on this puzzle."))
        self.wait(0.1)


def circle(c, u, r, n=6):
    a = np.cross(u, [0, 0, 1]); a /= np.linalg.norm(a)
    b = np.cross(u, a)
    t = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return c + r * (np.cos(t)[:, None] * a + np.sin(t)[:, None] * b)


def wood():
    from PIL import Image

    h, w = 2048, 1792
    rng = np.random.default_rng(6)
    stretch = lambda cw, ch, seed: np.asarray(Image.fromarray((W.fbm(ch, cw, 24, seed, 4) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255
    warp = W.fbm(h, w, 384, 16, 4)
    long_ = stretch(w // 2, h // 18, 15)  # grain drawn out along y
    fine = stretch(w, h // 40, 25)
    rings = np.abs(np.sin(long_ * 38 + warp * 14))
    tone = 0.62 + 0.30 * rings ** 0.6 + 0.35 * (fine - 0.5) + 0.25 * (warp - 0.5)
    plank = w // 4
    for i in range(4):
        tone[:, i * plank:(i + 1) * plank] *= rng.uniform(0.86, 1.12)
        tone[:, i * plank:i * plank + 4] *= 0.35
    col = np.array([0.34, 0.175, 0.082])[None, None] * tone[..., None]
    return W.frozen(np.dstack([np.clip(col, 0, 1) * 255, np.full((h, w), 255)]).astype(np.uint8))


@lru_cache(maxsize=1)
def _paper(w=1200, h=1576):
    paper = np.array([0.89, 0.84, 0.72])
    n = W.fbm(h, w, 256, 51, 6) - 0.5
    return (np.clip(paper[None, None] * (1 + 0.14 * n)[..., None], 0, 1) * 255).astype(np.uint8)


MEMO_ROW0, MEMO_ROW = 760, 78  # page pixels: the table's header line and the row pitch
TICK = ((-42, -4), (-20, 18), (24, -28))  # a pencil tick, from its row's anchor
TICK_X = 975


def memo_page(lines=4, rows=6, ticks=0.0, body=True, rule=2):
    """Our own typeset page: the memo's real title, our summary lines and the example's real table.
    The build prints it a part at a time: `lines` of the title, `rows` of the table (the header is
    the first), `ticks` pencil ticks down the data rows (fractions draw part of one)."""
    from PIL import Image, ImageDraw, ImageFont

    w, h = 1200, 1576
    im = Image.fromarray(_paper(w, h)).convert("RGBA")
    d = ImageDraw.Draw(im)

    def font(size, weight):
        f = ImageFont.truetype(str(W.FONTS / "NotoSans[wght].ttf"), size)
        f.set_variation_by_axes([weight])
        return f

    ink = (40, 32, 28, 255)
    for k, line in enumerate(["A METHOD OF ESTIMATING", "PLANE VULNERABILITY", "BASED ON DAMAGE", "OF SURVIVORS"][:lines]):
        d.text((w / 2, 140 + 90 * k), line, font=font(72, 800), anchor="mm", fill=ink)
    if lines >= 4:
        d.text((w / 2, 530), "Abraham Wald · 1943", font=font(46, 500), anchor="mm", fill=ink)
        d.line([(200, 590), (w - 200, 590)], fill=ink, width=3)
    if rows:
        d.text((110, 660), "Returning planes, by hits (hypothetical data)", font=font(40, 500), anchor="lm", fill=ink)
    table = [("hits", "planes"), ("0", "240"), ("1", "68"), ("2", "29"), ("3", "12"), ("4", "10")]
    for k, (a, b) in enumerate(table[:rows]):
        y = MEMO_ROW0 + MEMO_ROW * k
        d.text((430, y), a if k else "hits", font=font(44 if k == 0 else 54, 700 if k == 0 else 500), anchor="mm", fill=ink)
        d.text((790, y), b, font=font(44 if k == 0 else 54, 700 if k == 0 else 500), anchor="mm", fill=ink)
        d.line([(150, y + 38), (w - 150, y + 38)], fill=(40, 32, 28, 110), width=rule)
    for i in range(5):
        f = min(max(ticks - i, 0.0), 1.0)
        if f > 0:
            y = MEMO_ROW0 + MEMO_ROW * (i + 1)
            pts = [(TICK_X + dx, y + dy) for dx, dy in tick_path(f)]
            d.line(pts, fill=(52, 54, 66, 255), width=9, joint="curve")
    if body:
        for k, line in enumerate(["400 planes fly the mission; 359 return.", "Estimate how likely one hit on each part",
                                  "is to bring a plane down."]):
            d.text((110, 1290 + 66 * k), line, font=font(46, 500), anchor="lm", fill=ink)
    return W.frozen(np.asarray(im))


def tick_path(f):
    """The first `f` of a pencil tick."""
    a, b, c = (np.array(p, float) for p in TICK)
    cut = 0.35  # the short stroke's share of the time
    if f <= cut:
        return [tuple(a), tuple(a + (b - a) * f / cut)]
    return [tuple(a), tuple(b), tuple(b + (c - b) * (f - cut) / (1 - cut))]
