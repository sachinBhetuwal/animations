"""moon-leaving hero stills and asset tests (final renderer).

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m kit.stills videos/moon-leaving/board/lookdev.py AssetBeach end videos/moon-leaving/board/asset_beach.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import world as W
from kit import three

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = "#000000"


def aim(scene, eye, target, zoom, screen=(0.0, 0.0)):
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    fd = float(np.linalg.norm(d))
    d /= fd
    scene.set_camera_orientation(phi=float(np.arccos(d[2])), theta=float(np.arctan2(d[1], d[0])), zoom=zoom,
                                 focal_distance=fd)
    three.pin_to_screen(scene, target, np.array([*screen, 0.0])[:2])


class AssetBeach(m.ThreeDScene):
    """B01.1 frame 0: the water line at eye height, the Moon over the sea."""

    def construct(self):
        eye = (0.0, -3.4, 0.6)
        mc = W.beach(self, t=0.0, eye=eye)
        aim(self, eye, (0.0, 6.0, 0.95), 1.0)
        self.wait(1 / 30)


class DuskF0(m.ThreeDScene):
    """Draft 3 frame 0: dusk beach, Moon rising over the sea, a wave running up the sand."""

    def construct(self):
        W.use_dusk()
        eye = (0.0, -3.4, 0.6)
        W.beach(self, t=0.0, eye=eye)
        aim(self, eye, (0.0, 6.0, 1.6), 1.0)
        self.wait(1 / 30)


class DuskF0Low(m.ThreeDScene):
    """Variant: lower, closer to the wet sand, the swash coming at the lens."""

    def construct(self):
        W.use_dusk()
        eye = (0.4, -3.2, 0.32)
        W.beach(self, t=0.4, eye=eye, swash_reach=2.6)
        aim(self, eye, (0.3, 6.5, 1.5), 0.95)
        self.wait(1 / 30)


class AssetBeachLow(m.ThreeDScene):
    """B03.1 landing: very low over the wet sand, the swash coming at the lens."""

    def construct(self):
        eye = (0.5, -3.5, 0.35)
        mc = W.beach(self, t=0.4, eye=eye, swash_reach=2.6)
        aim(self, eye, (0.5, 6.5, 0.9), 0.9)
        self.wait(1 / 30)


class AssetBeachTop(m.ThreeDScene):
    """Debug: the shore seen from above (foam band, swash edge)."""

    def construct(self):
        W.beach(self, t=0.0, eye=(0.0, -6.0, 0.9))
        aim(self, (0.0, -4.0, 14.0), (0.0, 1.5, 0.0), 1.0)
        self.wait(1 / 30)


class AssetMoonGround(m.ThreeDScene):
    """B02.1 low ground shot: reflector + boot print, Earth low in the black sky."""

    def construct(self):
        W.moon_surface(self)
        aim(self, (-0.95, -1.2, 0.18), (-0.05, 0.1, 0.42), 4.6)
        self.wait(1 / 30)


class AssetHand(m.ThreeDScene):
    """B02.2 'fingernails grow': the raised hand's middle fingertip against the Moon."""

    GROW = 0.0

    def construct(self):
        tip = W.hand_shot(self, grow_mm=self.GROW)
        aim(self, (2.2, -11.0, 4.0), tip + np.array([-0.2, 0.0, -1.6]), 1.5)
        self.wait(1 / 30)


class AssetHandGrown(AssetHand):
    GROW = 3.5


class ScanOverview(m.ThreeDScene):
    def construct(self):
        cam = self.camera
        cam.tone_mapping = "agx"; cam.exposure = 1.3
        self.add(m.AmbientLight(intensity=0.4), m.SunLight((0.3, -0.4, 1.0), intensity=2.5))
        self.add(W.hand_scan())
        aim(self, (0, 0, 60), (0, 0, 0), 0.25)
        self.wait(1 / 30)


Q = W.LOOK.q


class HeroS04(m.ThreeDScene):
    """B04.2 'it pulls the Moon [forward]': low beside the leading bulge, a long lens looking up its
    gold pull to a big Moon; the white straight-at-the-Moon line falls behind it, the mint arrow
    points ahead along the orbit."""

    def construct(self):
        S = W.S
        lead, PH = S["lead_deg"], 35.0
        ax = W.tide_dir(PH, lead)
        moon, mc = W.space_moon(PH)
        cn, cf = W.crest(ax), W.crest(ax, far=True)
        tan = np.array([np.cos(np.radians(PH)), 0, -np.sin(np.radians(PH))])
        eye = mc + W.unit(mc) * 2.0 + np.array([0.0, -2.6, 0.0]) + tan * 0.3  # beyond the Moon, off to the side, looking back
        W.space_rig(self, target=mc * 0.5)
        self.add(W.earth_body(spin=40, water_world=True), W.atmosphere(eye), W.water_envelope(axis=ax))
        self.add(moon, W.orbit_path(opacity=0.45))
        self.add(W.glow_line((0, 0, 0), mc - W.unit(mc) * 0.5, "#FFFFFF", r=0.012, opacity=0.35))
        self.add(W.pull(mc, cn, Q("pull"), r=0.035), W.pull(mc, cf, Q("pull"), r=0.02, opacity=0.35, head_at=1.0))
        self.add(W.glow_arrow(mc + tan * 0.5, mc + tan * 1.7, Q("forward"), r=0.035))
        aim(self, eye, mc * 0.5 + np.array([0.9, 0.0, -0.4]), 1.0)
        self.wait(1 / 30)

def dotted(pts, r, color, gap, start=0.0, upto=None):
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    at = np.arange(start, s[-1] if upto is None else min(upto, s[-1]), gap)
    C = np.stack([np.interp(at, s, pts[:, i]) for i in range(3)], 1)
    D, UV, F = W.NP.sphere_grid(8, 14)
    V = (C[:, None, :] + D[None] * r).reshape(-1, 3)
    FF = (F[None] + (np.arange(len(C)) * len(D))[:, None, None]).reshape(-1, 3)
    return W.NP.mesh(V, FF, colors=np.r_[W.rgb(color), 1.0], lit=False)


class HeroS05(m.ThreeDScene):
    """B05.1 'Fire it a little faster, and it [swings out higher]': Newton's mountain stands out
    of the sea; the first ball's circle, and the faster ball's loop bulging out on the far side."""

    def construct(self):
        P = W.NP
        target = np.array([0.9, 0.0, -1.9])
        eye = target + W.unit(np.array([0.25, -1.0, 0.35])) * 30
        W.space_rig(self, target=target)
        e = W.earth_body(spin=5, water_world=True, pole_y=False)
        self.add(e, W.atmosphere(eye - target), W.water_envelope(axis=(0.34, 0, 0.94), bulge=0.12))
        self.add(P.mountain(h=0.6, snow_r=-0.4))
        top = P.summit(h=0.6)
        gun, muzzle, d = P.cannon(origin=top - [0, 0, 0.004], scale=0.12)
        self.add(gun)
        circle = P.throw_path(1.0, muzzle, turns=1.0)
        self.add(dotted(circle[1:], 0.028, Q("path"), 0.16, start=0.15))
        high = P.throw_path(1.13, muzzle, turns=0.62)
        self.add(W.glow_line(high[0], high[1], Q("path"), r=0.001))
        self.add(dotted(high[1:], 0.034, Q("path"), 0.13, start=0.15))
        k = len(high) - 1
        D, UV, F = P.sphere_grid(48, 96)
        self.add(P.mesh(high[k] + D * 0.1, F, colors=[0.2, 0.2, 0.21], material="satin", roughness=0.32, reflectance=0.7))
        aim(self, eye, target, 1.05)
        self.wait(1 / 30)


class HeroS02(m.ThreeDScene):
    """B02.1 'time how long the light takes to come back': the green pulse coming back off the
    reflector toward Earth; one corner cube flashing; the boot print beside it."""

    def construct(self):
        ec = W.moon_surface(self)
        # swap the plain reflector for one with a flashing cube
        self.add(W.reflector(glint=44))
        refl = W.REFLECTOR + np.array([0, 0, 0.24])
        d = W.unit(ec - refl)
        beam_far = refl + d * 25
        self.add(W.glow_line(refl + d * 0.02, beam_far, Q("laser"), r=0.004, opacity=0.35))  # the beam's path
        self.add(W.glow_line(refl + d * 0.9, refl + d * 2.1, Q("laser"), r=0.012))  # the returning pulse
        aim(self, (-0.95, -1.2, 0.2), (-0.05, 0.1, 0.4), 4.6)
        self.wait(1 / 30)


class HeroS03(m.ThreeDScene):
    """B03.1 'It's the sea.': the break. Landed at the water line, a wave breaking just ahead,
    the Moon above it, the glitter path running from the Moon to the lens."""

    def construct(self):
        eye = (0.3, -1.1, 0.3)
        W.beach(self, t=0.9, eye=eye)
        aim(self, eye, (0.3, 9.0, 0.9), 0.9)
        self.wait(1 / 30)


class HeroS01(AssetBeach):
    """B01.1 frame 0 (= the last frame, loop)."""


class HeroS06(m.ThreeDScene):
    """B06.2 'remember that same water is slowly pushing the Moon away': mid-crane from the sand
    up to frame 0's Moon; the glitter path bright on the water."""

    def construct(self):
        eye = (0.0, -4.6, 1.6)
        W.beach(self, t=2.0, eye=eye)
        aim(self, eye, (0.0, 6.0, 1.6), 0.95)
        self.wait(1 / 30)


class KeyB0102b(m.ThreeDScene):
    """B01.2 after 'drifting away': same camera as frame 0, the Moon moved back (not scaled)."""

    def construct(self):
        eye = (0.0, -3.4, 0.6)
        W.beach(self, t=1.5, eye=eye, moon_dist=W.B["moon_dist"] * 1.45)
        aim(self, eye, (0.0, 6.0, 0.95), 1.0)
        self.wait(1 / 30)


class KeyB0302(m.ThreeDScene):
    """B03.2: (a) 'no land in the way': the clear sea over the Earth, no bulge; (b) 'leaving it
    behind': two bulges and the three gold pulls (long near, medium centre, short far)."""

    AFTER = False

    def construct(self):
        S = W.S
        eye = np.array([-1.2, -8.5, -2.6])
        W.space_rig(self, target=(0, 0, 1.0))
        moon, mc = W.space_moon(35.0)
        A = W.tide_dir(35.0)
        self.add(W.earth_body(spin=10, water_world=True), W.atmosphere(eye), moon)
        if self.AFTER:
            self.add(W.water_envelope(axis=A))
            R = S["R"]
            front = np.array([0, -(R * (1.02 + S["bulge"]) + 0.1), 0])
            for k, L in ((1, 1.5), (0, 1.0), (-1, 0.55)):
                p = A * k * R * (1.02 + S["bulge"]) * 1.05 + front
                self.add(W.glow_arrow(p, p + A * L, Q("pull"), r=0.035, head=0.3))
        else:
            pass  # no tide yet
        aim(self, eye, (0.85, 0.0, -0.1), 1.3)
        self.wait(1 / 30)


class KeyB0302b(KeyB0302):
    AFTER = True


class KeyB0401(m.ThreeDScene):
    """B04.1: (a) bulges pointing straight at the Moon; (b) dragged a little ahead, with the thin
    white straight-at-the-Moon line."""

    LEAD = 0.0

    def construct(self):
        eye = np.array([0.6, -15.0, 9.0])
        W.space_rig(self, target=(0, 0, 4.0))
        ax = W.tide_dir(35.0, self.LEAD)
        self.add(W.earth_body(spin=40 + self.LEAD * 3, water_world=True), W.atmosphere(eye), W.water_envelope(axis=ax))
        moon, mc = W.space_moon(35.0)
        self.add(moon, W.orbit_path(opacity=0.45))
        if self.LEAD:
            self.add(W.glow_line((0, 0, 0), mc - W.unit(mc) * 0.5, "#FFFFFF", r=0.012, opacity=0.35))
        aim(self, eye, (2.5, 0.0, 2.3), 0.76)
        self.wait(1 / 30)


class KeyB0401b(KeyB0401):
    LEAD = 20.0


class BulgeOpt(m.ThreeDScene):
    """Bulge look options in the B04.1 (b) framing. MODE 'glass': a smooth, clear water envelope
    (no ripples, a bright rim, Earth fully visible inside). MODE 'line': no shell; the tide drawn as
    one thin glowing outline round a normal Earth."""

    MODE = "glass"

    def construct(self):
        S = W.S
        eye = np.array([0.6, -15.0, 9.0])
        W.space_rig(self, target=(0, 0, 4.0))
        ax = W.tide_dir(35.0, S["lead_deg"])
        self.add(W.earth_body(spin=100), W.atmosphere(eye))
        moon, mc = W.space_moon(35.0)
        self.add(moon, W.orbit_path(opacity=0.45))
        self.add(W.glow_line((0, 0, 0), mc - W.unit(mc) * 0.5, "#FFFFFF", r=0.012, opacity=0.35))
        if self.MODE == "glass":
            self.add(W.water_envelope(axis=ax))
        else:
            self.add(W.tide_outline(axis=ax, view=eye))
        aim(self, eye, (1.6, 0.0, 2.6), 1.0)
        self.wait(1 / 30)


class BulgeOptLine(BulgeOpt):
    MODE = "line"
