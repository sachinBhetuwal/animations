"""newton-moon look-dev frame and final-renderer hero stills (Gate C).

    python -m kit.stills videos/newton-moon/board/lookdev.py HeroS01 end videos/newton-moon/board/hero_s01.png
    ... HeroS02 / HeroS03 / HeroS04 / HeroS05, LookDev, LookDevSafe

Final renderer: PBR orchard (moonlight key, farmhouse rim, night sky dome, Moon disc) and PBR
space (Sun key, lit Earth with clouds, cratered Moon, star field), glowing lines (unlit tubes +
bloom), lettering set on the scene, the real boxed caption.
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import world as W
from kit import captions, layout, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
O, S = X["orchard"], X["space"]
DEG = m.DEGREES
CORE = layout.STAGE_CORE.center


def cam_setup(scene, world, phi, theta, zoom, focal, pin, screen=CORE):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = world["exposure"]
    cam.bloom = world["bloom"]
    cam.ambient_occlusion = world["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    scene.pin, scene.screen = np.asarray(pin, float), np.asarray(screen, float)
    three.pin_to_screen(scene, scene.pin, scene.screen)


def orchard(scene, phi, theta, zoom, focal, pin, screen=CORE, house=True):
    cam_setup(scene, O, phi, theta, zoom, focal, pin, screen)
    md = W.moon_dir()
    hdir = np.array(W.HOUSE) + [0, 0, 3.0]
    scene.add(m.EnvironmentLight(intensity=O["env"]),
              m.SunLight(20 * md, color=O["key"], intensity=O["key_i"]),
              m.SunLight(hdir, color=O["rim"], intensity=O["rim_i"], shadows=False))
    scene.add(W.night_sky(), W.moon_disc(), W.ground(), W.hills())
    if house:
        scene.add(W.farmhouse())


def space(scene, phi, theta, zoom, focal, pin, screen=CORE, sky_r=220.0):
    cam_setup(scene, S, phi, theta, zoom, focal, pin, screen)
    scene.add(m.EnvironmentLight(intensity=S["env"]),
              # no shadows: the star dome around everything would shadow the whole scene
              m.SunLight(np.array(S["sun"], float), color=S["sun_color"], intensity=S["sun_i"], shadows=False),
              m.SunLight(np.array(S["fill"], float), color=S["fill_color"], intensity=S["fill_i"], shadows=False))
    if sky_r:
        scene.add(W.star_field(radius=sky_r))


def view_dir(phi, theta):
    """Unit vector from the look-at point toward the camera."""
    p, t = phi * DEG, theta * DEG
    return np.array([np.sin(p) * np.cos(t), np.sin(p) * np.sin(t), np.cos(p)])


def caption(text):
    return captions.chunk_mobject(text.split(), None, LOOK.captions)


def letter(text, color, size=52):
    """Lettering set on the scene: Bahnschrift bold, quantity colour, soft dark halo. No boxes."""
    L = X["lettering"]
    t = m.Text(text, font=L["font"], weight=m.BOLD, font_size=size, color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


# ── S01 hook ─────────────────────────────────────────────────────────────────────────────
class HeroS01(m.ThreeDScene):
    """B01.2 'does [the Moon] fall too?': low in the orchard under the tree, looking up past the
    canopy at the Moon; the apple has landed in the grass, its fall line glowing cyan from the
    branch, a small gold pull arrow on it."""

    CAP = "does the Moon fall too?"

    def construct(self):
        orchard(self, 94, -106, 1.0, 11, [0.5, -0.4, 2.6], CORE + np.array([0.2, -0.1, 0]))
        self.add(W.tree())
        a0 = W.HERO_APPLE
        land = np.array([a0[0], a0[1], W.APPLE_R * 0.9])
        self.add(W.apple(land, r=W.APPLE_R, stem=True))
        self.add(W.tube([a0, land + [0, 0, W.APPLE_R * 1.3]], Q("path"), 0.014, opacity=0.9))
        self.add(W.arrow3d(land + [0, 0, 0.7], land + [0, 0, 0.2], Q("pull"), radius=0.016, head=0.1, head_r=0.045))
        self.add_fixed_in_frame_mobjects(caption(self.CAP))
        self.wait(0.1)


class HeroS02(m.ThreeDScene):
    """B02.3 'The Moon?': the camera has climbed above the tree and looks up; the canopy is at
    the bottom of the frame, the gold pull line rises from the apple through the treetop and on
    up the sky to the Moon (dashed above the treetop: the question, not yet the answer)."""

    def construct(self):
        md = W.moon_dir()
        orchard(self, 112, O["moon_az"] - 180 - 4, 1.0, 11, [0.3, 0.0, 4.4], CORE + np.array([0.6, -3.4, 0]))
        self.add(W.tree())
        a0 = W.HERO_APPLE
        self.add(W.apple(a0, r=W.APPLE_R))
        top = a0 + md * (4.6 - a0[2]) / md[2]
        self.add(W.tube([a0, top], Q("pull"), 0.03))
        far = a0 + md * 140
        self.add(W.dashed([top, far], Q("pull"), radius=0.05, dash=1.2, gap=0.9))
        self.add_fixed_in_frame_mobjects(caption("The Moon?"))
        self.wait(0.1)


class S04ApplePanel(m.ThreeDScene):
    """Left panel source for HeroS04 (B04.4/B04.6): close on the apple beside a 0–5 m ruler, it
    has fallen the full 5 m; the gold drop bracket spans the ruler; '1 second'."""

    def construct(self):
        orchard(self, 92, -100, 1.0, 12, [1.2, -0.8, 2.6], np.array([0.0, 0.4, 0]), house=False)
        self.add(W.tree())
        x, y = 1.25, -1.1
        land = np.array([x, y, W.APPLE_R * 0.9])
        self.add(W.apple(land, r=W.APPLE_R))
        # ruler 0–5 m (muted), ticks every metre
        self.add(W.tube([[x + 0.45, y, 0.0], [x + 0.45, y, 5.0]], LOOK.muted, 0.012))
        for k in range(6):
            self.add(W.tube([[x + 0.38, y, k], [x + 0.52, y, k]], LOOK.muted, 0.01))
        self.add(W.tube([[x, y, 4.9], land + [0, 0, W.APPLE_R]], Q("path"), 0.012, opacity=0.8))
        self.add(W.tube([[x + 0.3, y, 4.9], [x + 0.3, y, 0.02]], Q("pull"), 0.03))
        for z in (4.9, 0.02):
            self.add(W.tube([[x + 0.2, y, z], [x + 0.4, y, z]], Q("pull"), 0.022))
        self.wait(0.1)


class HeroS04(m.ThreeDScene):
    """B04.6 'the Moon falls [about five metres too]': split tall frame. Left: the apple panel
    (pre-rendered orchard shot, see S04ApplePanel) with '1 second' and its 5 m gold bracket.
    Right: space, close on the Moon: the mint dashed straight line it would follow, the cyan
    path bending below it, the gold 5 m gap level with the apple's bracket; '1 minute'."""

    def construct(self):
        from PIL import Image

        # near-orthographic, world x/z = screen x/y: the right half is a diagram drawn with lit
        # 3D parts. The bend is exaggerated on purpose (the real minute's 5 m drop is invisible
        # against a 384 000 km orbit); the gold gap is drawn as tall as the apple's 5 m bracket.
        space(self, 90, -90, 1.0, 200, [0, 0, 0], np.array([0.0, 0.0, 0]), sky_r=0)
        x0, ztop, ybot = 0.75, 2.72, -2.2  # bracket ends at the apple bracket's screen heights
        xa = 3.25
        c = (ztop - ybot) / (xa - x0) ** 2
        self.add(W.moon_globe(np.array([x0, 0.6, ztop]), r=0.42))
        xs = np.linspace(x0, xa + 0.12, 80)
        self.add(W.tube(np.c_[xs, np.zeros_like(xs), ztop - c * (xs - x0) ** 2], Q("path"), 0.03))
        self.add(W.dashed([[x0 + 0.45, 0, ztop], [3.95, 0, ztop]], Q("sideways"), radius=0.03, dash=0.22, gap=0.14))
        self.add(W.tube([[xa, 0, ztop], [xa, 0, ybot]], Q("pull"), 0.035))
        for z in (ztop, ybot):
            self.add(W.tube([[xa - 0.12, 0, z], [xa + 0.12, 0, z]], Q("pull"), 0.026))
        # left panel
        img = np.array(Image.open(HERE / "s04_apple_panel.png").convert("RGBA"))
        h, w = img.shape[:2]
        crop = img[:, w // 2 - 290: w // 2 + 250].copy()
        crop.flags.writeable = False
        panel = m.ImageMobject(crop)
        panel.height = m.config.frame_height
        panel.to_edge(m.LEFT, buff=0)
        rule = m.Line(panel.get_right() + m.UP * 7.2, panel.get_right() + m.DOWN * 7.2, color=LOOK.highlight,
                      stroke_width=3, stroke_opacity=0.5)
        t1 = letter("1 second", LOOK.text, 46).move_to(panel.get_center() + m.UP * 4.6)
        t2 = letter("1 minute", LOOK.text, 46).move_to(np.array([2.0, 4.6, 0]))
        g1 = letter("5 m", Q("pull"), 52).move_to(panel.get_center() + np.array([1.2, 0.9, 0]))
        g2 = letter("5 m", Q("pull"), 52).move_to(np.array([1.7, -0.7, 0]))
        self.add_fixed_in_frame_mobjects(panel, rule, t1, t2, g1, g2, caption("the Moon falls about five metres too."))
        self.wait(0.1)


class HeroS03(m.ThreeDScene):
    """B03.4 'It falls all the way around.': space. The lit Earth fills the lower stage with
    Newton's mountain on top; two cyan throws land, the third closes into a full circle; the
    stone rides it with a short mint sideways arrow; the Moon waits upper left."""

    def construct(self):
        phi, theta = 78, -90
        space(self, phi, theta, 1.3, 30, [0, 0, 0.35], CORE + np.array([0.15, -0.6, 0]))
        self.add(*W.earth(lon0=-15))
        self.add(W.atmosphere_ring((0, 0, 0), view_dir(phi, theta)))
        self.add(W.mountain())
        gun, muzzle = W.cannon()
        self.add(gun)
        for f in (0.45, 0.72):
            self.add(W.tube(W.throw_path(f, start=muzzle), Q("path"), 0.018, opacity=0.7))
        orbit = W.throw_path(1.0, turns=1.0, start=muzzle)
        self.add(W.tube(orbit, Q("path"), 0.026))
        k = int(len(orbit) * 0.62)
        p = orbit[k]
        tng = orbit[k + 1] - orbit[k - 1]; tng /= np.linalg.norm(tng)
        down = -p / np.linalg.norm(p)
        self.add(W.cannonball(p, r=0.06))
        self.add(W.arrow3d(p + tng * 0.1, p + tng * 0.85, Q("sideways"), radius=0.02, head=0.15, head_r=0.06))
        self.add(W.arrow3d(p + down * 0.1, p + down * 0.5, Q("pull"), radius=0.02, head=0.13, head_r=0.055))
        self.add(W.moon_globe(np.array([-1.9, 1.5, 4.9])))
        self.add_fixed_in_frame_mobjects(caption("It falls all the way around."))
        self.wait(0.1)


class HeroS03Fire(m.ThreeDScene):
    """B03.3 'Fire.' + hold: close on the summit, three-quarter view: the cannon recoiling, muzzle
    flash and smoke, the ball just out of the barrel, its cyan trail starting to curve down over
    the Earth's lit limb (the first, short shot)."""

    def construct(self):
        phi, theta = 80, -98
        top = W.summit()
        space(self, phi, theta, 2.6, 22, top + [0.45, 0, -0.25], CORE + np.array([0.0, 0.6, 0]), sky_r=0 if "nosky" in sys.argv[-1] else 220.0)
        drop = os.environ.get("DROP", "")
        if "earth" not in drop:
            self.add(*W.earth(lon0=-15))
        if "mountain" not in drop:
            self.add(W.mountain())
        gun, muzzle = W.cannon(recoil=0.03)
        if "cannon" not in drop:
            self.add(gun)
        if "flash" not in drop:
            self.add(W.muzzle_flash(muzzle, size=1.6), W.smoke(muzzle, n=9, spread=0.28))
        path = W.throw_path(0.45, start=muzzle)
        k = int(len(path) * 0.4)
        if "path" not in drop:
            self.add(W.tube(path[: k + 1], Q("path"), 0.012, opacity=0.9))
            self.add(W.cannonball(path[k], r=0.045))
        self.add_fixed_in_frame_mobjects(caption("Fire."))
        self.wait(0.1)


class LookDev(HeroS03):
    """The look-dev frame: the space hero (lit Earth, clouds, atmosphere, Moon, glowing lines)
    plus one lettered example of every colour role in TOP."""

    def construct(self):
        super().construct()
        roles = m.VGroup(*[letter(t, Q(k), 40) for t, k in (("pull", "pull"), ("path", "path"),
                                                            ("sideways", "sideways"), ("what if", "whatif"))])
        roles.arrange(m.RIGHT, buff=0.35)
        layout.place(roles, "TOP")
        self.add_fixed_in_frame_mobjects(roles)
        self.wait(0.1)


class LookDevSafe(LookDev):
    def construct(self):
        super().construct()
        self.add_fixed_in_frame_mobjects(layout.overlay())
        self.wait(0.1)


class HeroS05(HeroS01):
    """B05.1 'It just never lands.': the loop frame (matches frame 0)."""

    CAP = "It just never lands."
