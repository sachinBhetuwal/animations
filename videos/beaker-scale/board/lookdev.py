"""Gate C stills in the final renderer: one class per still (heroes and before/after key frames).

    board/stills.sh [name ...]      # renders board/<name>.png at 1080×1920
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import manimgx as m
import numpy as np

import sketch as SK
import world as W

_w, _h = (int(v) for v in os.environ.get("STILL_SIZE", "1080x1920").split("x"))
m.config.pixel_width, m.config.pixel_height = _w, _h
m.config.background_color = W.LOOK.background

GLASS = np.array([0.0, 0.0, W.SCALE_TOP])
FINGER = dict(finger_to=(0.3, 0.1, -0.95), palm_to=(0.55, 0.45, -0.7))
DIP = 3.0  # cm of fingertip under the surface
ZW = W.SCALE_TOP + W.WATER_H


def tip_at(height):
    """Fingertip position, `height` units above (or below) the resting water surface."""
    return GLASS + [0.3, 0.0, W.WATER_H + height]


def dipped():
    tip = tip_at(-DIP * W.CM)
    mobs, V = W.hand(tip, **FINGER)
    finger = V[np.linalg.norm(V - tip, axis=1) < 4.0]
    vol = W.submerged_cm3(finger, ZW)
    level = W.level_with(vol)
    return tip, mobs, finger, vol, level


def kitchen(scene, finger=None, level=W.WATER_H, value="580", gain="", under=(), over=(), view=-90.0, tint=0.30):
    """Kitchen, scale and glass; `finger` mobjects go in before the water is drawn over them."""
    scene.add(W.backdrop(), *W.table(), *W.kitchen_scale(value, gain), *under)
    wat, gl = W.glass(GLASS, water=level, view=view, tint=tint)
    scene.add(*(finger or []), *wat, *gl, *over)


class Still(m.ThreeDScene):
    cam = dict(phi=77, theta=-90, zoom=1.0, look=(0, 0, 3.4))
    light = "golden"  # S01-S03 the warm window; S04 on the night lamp; the answer flares

    def construct(self):
        W.use_light(self.light)
        W.setup(self, **self.cam)
        self.build()
        self.wait(1 / 30)


class Flat(m.Scene):
    """A full-frame 2D picture: a notebook page or a photograph."""

    def page(self):
        raise NotImplementedError

    def construct(self):
        a = np.ascontiguousarray(self.page())
        a.flags.writeable = False
        im = m.ImageMobject(a)
        im.stretch_to_fit_width(m.config.frame_width).stretch_to_fit_height(m.config.frame_height)
        self.add(im)
        self.wait(1 / 30)


# ── S01 · your finger ────────────────────────────────────────────────────────────
class key_B01_1_a(Still):
    cam = dict(phi=77, theta=-90, zoom=0.85, look=(0, 0, 2.35))

    def build(self):
        kitchen(self, W.hand(tip_at(1.9), **FINGER)[0])


class key_B01_1_b(Still):
    cam = dict(phi=75, theta=-82, zoom=1.12, look=(0, -0.6, 2.15))

    def build(self):
        kitchen(self, W.hand(tip_at(1.25), **FINGER)[0], view=-82)


class hero_s01(key_B01_1_a):
    pass


class key_B01_2_a(Still):
    cam = dict(phi=70, theta=-90, zoom=1.5, look=(0, -1.6, 1.8))

    def build(self):
        kitchen(self, W.hand(tip_at(0.22), **FINGER)[0])


# ── S02 · hands off the glass ────────────────────────────────────────────────────
class key_B02_1_a(Still):
    cam = dict(phi=84, theta=-104, zoom=0.82, look=(-0.35, 0, 3.5))

    def build(self):
        tip = tip_at(0.7)
        hm, V = W.hand(tip, **FINGER)
        f = W.unit(FINGER["finger_to"])
        toward = np.array([np.cos(np.radians(-104)), np.sin(np.radians(-104)), 0.0])
        path = [tip - f * s + toward * (0.35 + 0.55 * min(s / 2.5, 1)) for s in np.linspace(0.15, 5.4, 40)]
        lines = W.curve(path, "#FFFFFF", 0.035)
        lines += W.arrow(path[-1], path[-1] - f * 1.1, "#FFFFFF", 0.04, 0.34)
        kitchen(self, hm, view=-104, over=lines)


class key_B02_1_b(Still):
    cam = dict(phi=83, theta=-96, zoom=1.35, look=(0.05, -0.8, 2.35))

    def build(self):
        tip = tip_at(1.75)
        hm, _ = W.hand(tip, **FINGER)
        rim = W.SCALE_TOP + W.G_H
        a, b = tip + [-0.02, -0.12, -0.08], np.array([tip[0] - 0.02, tip[1] - 0.12, rim + 0.05])
        mid = (a + b) / 2
        marks = W.arrow(mid, a, "#FFFFFF", 0.022, 0.15) + W.arrow(mid, b, "#FFFFFF", 0.022, 0.15)
        kitchen(self, hm, view=-96, over=marks)


class hero_s02(key_B02_1_a):
    pass


# ── S03 · watch the number ───────────────────────────────────────────────────────
class key_B03_1_a(Still):
    cam = dict(phi=78, theta=-90, zoom=1.18, look=(0, -0.7, 2.1))

    def build(self):
        kitchen(self, W.hand(tip_at(0.5), **FINGER)[0])


class key_B03_1_b(key_B03_1_a):
    def build(self):
        _, hm, _, _, level = dipped()
        old = np.linspace(0, 2 * np.pi, 120)
        mark = W.curve(np.stack([(W.G_RI - 0.03) * np.cos(old), (W.G_RI - 0.03) * np.sin(old), np.full_like(old, ZW)], 1)[62:98],
                       "#FFFFFF", 0.012, 0.9)
        kitchen(self, hm, level=level, value="584", gain="+4", over=mark)


class key_B03_2_a(Still):
    cam = dict(phi=84, theta=-90, zoom=1.68, look=(0, 0, 1.95))

    def blob(self, push=False, finger=False, down=False):
        tip, hm, V, vol, level = dipped()
        R = W.blob_rings(V, ZW)
        inner = [] if finger else W.water_blob(R)
        front = []
        if push or down:
            low, mid = R[0].mean(0), R[len(R) // 2].mean(0)
            front += W.arrow(low + [-0.16, -0.5, -1.2], low + [-0.16, -0.5, -0.04], W.CYAN, 0.045, 0.3)
            front += W.arrow(mid + [0.24, -0.62, 0.0], mid + [0.24, -0.62, -1.16], W.AMBER, 0.045, 0.3)
        kitchen(self, (hm if finger else inner), level=level, value="584" if finger else "580", over=front, tint=0.24)

    def build(self):
        self.blob()


class key_B03_2_b(Flat):  # the notebook: the water around the blob holds it up
    def page(self):
        return SK.blob_page("push")


class hero_s03(key_B03_2_b):
    pass


class key_B03_3_a(Flat):  # the finger drawn back into the same outline, the same arrows
    def page(self):
        return SK.blob_page("finger")


class key_B03_3_b(Flat):  # "that's why you feel lighter in a pool": a real pool
    def page(self):
        return SK.pool_photo()


class key_B03_4_a(Still):
    cam = dict(phi=78, theta=-90, zoom=1.08, look=(-0.75, -0.8, 2.75))

    def figure(self, down):
        tip, hm, V, vol, level = dipped()
        R = W.blob_rings(V, ZW)
        low = R[0].mean(0)
        marks = W.arrow(low + [0.0, -0.55, 0.9], low + [0.0, -0.55, -0.55], W.AMBER, 0.075, 0.4)
        beside = []
        if down:
            marks += W.arrow(low + [0.0, -0.55, -0.75], [low[0], -0.75, W.SCALE_TOP + 0.04], W.AMBER, 0.075, 0.4)
            shift = np.array([-3.15, -0.7, 0.15])
            beside = W.water_blob(R + shift, opacity=0.8)
            start = (R[0] + shift).mean(0) + [0.05, -0.25, -0.18]
            end = np.array([-1.78, -3.62, 1.72])
            pts = [start + (end - start) * k + np.array([-0.4, 0, 0]) * np.sin(np.pi * k) for k in np.linspace(0, 1, 40)]
            beside += W.curve(pts, W.AMBER, 0.028)
        kitchen(self, hm, level=level, value="584", gain="+4" if down else "", over=marks + beside)

    def build(self):
        self.figure(False)


class key_B03_4_b(key_B03_4_a):
    def build(self):
        self.figure(True)


# ── S04 · two glasses ────────────────────────────────────────────────────────────
def bench(scene, deg=0.0, choice=None, view=-90.0, balls=True, under=(), over=(), inside=(), labels=True):
    scene.add(W.backdrop(), *W.table(), *W.balance(deg, choice=choice, labels=labels), *under)
    op, wat, gl, c = W.pair(deg, balls=balls, view=view)
    scene.add(*op, *W.stand(np.array([W.ARM, 0, W.PLATE_Z + W.STEEL_Z])), *inside, *wat, *gl, *over)
    return c


class key_B04_1_a(Still):
    light = "night"
    cam = dict(phi=82, theta=-104, zoom=1.25, look=(-1.85, 0, 3.3))

    def build(self):
        bench(self, view=-104, labels=False)


class key_B04_1_b(Still):
    light = "night"
    cam = dict(phi=86, theta=-70, zoom=0.98, look=(3.1, 0.6, 4.2))

    def build(self):
        bench(self, view=-66, labels=False)


class hero_s04(Still):
    light = "night"
    cam = dict(phi=79, theta=-90, zoom=0.73, look=(0.45, 0, 3.55))

    def build(self):
        bench(self)


def holding(deg=0.0, pose="pinch", move=(0.0, 0.0, 0.0)):
    edge = W.tilt_point((-W.ARM - 1.62, -0.7, W.PLATE_Z - 0.02), deg) + move
    return W.hand(edge, arm_to=(-0.86, -0.12, 0.5), palm_to=(0.25, 0.15, -0.95), pose=pose)[0]


class key_B04_2_a(Still):
    light = "night"
    cam = dict(phi=78, theta=-91, zoom=0.64, look=(-0.7, 0, 3.4))

    def build(self):
        bench(self, over=holding())


class key_B04_2_b(key_B04_2_a):
    def build(self):
        ghosts = []
        for deg in (-W.TILT * 1.4, W.TILT * 1.4):  # the whole beam and its pans, faintly, at each tilt
            ghosts += W.beam_ghost(deg)
        bench(self, choice="level", over=holding() + ghosts)


# ── S05 · let go ─────────────────────────────────────────────────────────────────
class key_B05_1_a(Still):
    light = "night"
    cam = dict(phi=78, theta=-91, zoom=0.64, look=(-0.7, 0, 3.4))

    def build(self):
        bench(self, deg=4.2, over=holding(pose="relaxed", move=(-0.55, -0.35, 0.95)))


class key_B05_1_b(key_B05_1_a):
    light = "flare"
    def build(self):
        bench(self, deg=W.TILT, choice="right")


class hero_s05(Still):
    light = "flare"
    cam = dict(phi=82, theta=-85, zoom=0.86, look=(1.15, 0, 2.5))

    def build(self):
        c = np.array([W.ARM, 0, W.PLATE_Z + W.STEEL_Z])
        a = np.linspace(0, 2 * np.pi, 90)
        ghost = W.curve(c + 1.1 * W.BALL_R * np.stack([np.cos(a), np.zeros_like(a) - 0.2, np.sin(a)], 1), W.CYAN, 0.022)
        up = W.arrow(c + [-0.2, -1.0, -1.7], c + [-0.2, -1.0, -0.72], W.CYAN, 0.045, 0.3)
        down = W.arrow(c + [0.3, -1.0, -0.72], c + [0.3, -1.0, -1.7], W.AMBER, 0.045, 0.3)
        scene_mobs = bench(self, deg=W.TILT, choice="right", view=-82, under=(), over=ghost + up + down)


class key_B05_2_a(Flat):  # the notebook again: all of it inside one glass, cancelling
    def page(self):
        return SK.cancel_page()


class key_B05_2_b(Still):
    light = "golden"
    cam = dict(phi=75, theta=-93, zoom=0.5, look=(0, -1.2, 4.0))

    def build(self):
        self.add(W.backdrop(), *W.bathroom_room(), *W.bathroom_scale("154"))


class key_B05_2c_a(Still):
    light = "night"
    cam = dict(phi=79, theta=-90, zoom=0.7, look=(0.35, 0, 3.35))

    def build(self):
        lz = W.tilt_point((-W.ARM, 0, W.PLATE_Z + W.G_H), W.TILT)[2] + 1.75
        rz = W.tilt_point((W.ARM, 0, W.PLATE_Z + W.G_H), W.TILT)[2] + 1.75
        wc = np.array([W.ARM - 1.15, -0.6, rz])
        pc = np.array([-W.ARM + 0.35, -0.6, lz])
        extras = W.ping_pong(pc)
        extras += W.water_ball(wc)
        bench(self, deg=W.TILT, choice="right", over=extras)


# ── S06 · your turn ──────────────────────────────────────────────────────────────
class key_B06_1_a(Still):
    cam = dict(phi=73, theta=-100, zoom=1.0, look=(0, -0.5, 2.5))

    def build(self):
        _, hm, _, _, level = dipped()
        kitchen(self, hm, level=level, value="584", gain="+4", view=-100)


class key_B06_1_b(Still):
    light = "night"
    cam = dict(phi=75, theta=-93, zoom=1.85, look=(-2.6, 0, 3.15))

    def build(self):
        anchor = np.array([-W.ARM, 0, W.PLATE_Z + W.G_BASE])
        mid = anchor + [0, 0, (W.PING_Z - W.G_BASE - W.BALL_R) * 0.5]  # halfway up the thread
        reach, heading = 0.40, -20.0                                     # pivot to thread; level, tips to the back right
        a = np.radians(heading)
        pivot = mid - reach * np.array([np.cos(a), -np.sin(a), 0])       # the thread stands in the middle of the V
        sc = W.scissors(pivot, opening=44, angle=heading, length=2.2, size=0.38, flat=True)  # all of it inside the glass
        bench(self, view=-98, inside=sc, labels=False)


class hero_s06(key_B06_1_b):
    pass
