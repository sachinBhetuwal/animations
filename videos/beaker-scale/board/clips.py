"""Motion clips for the rough full cut: one short scene per beat that needs real movement."""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]
os.environ["STILL_SIZE"] = "720x1280"

import numpy as np

import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m

import lookdev as L
import world as W
import retime as R


def smooth(a, b, t):
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return k * k * (3 - 2 * k)


class Clip(m.ThreeDScene):
    light = "golden"
    dur = 5.0
    keys = [(0.0, 77, -90, 1.0, (0, 0, 3.0))]  # time, phi, theta, zoom, look

    def view(self, t):
        k = self.keys
        for a, b in zip(k[:-1], k[1:]):
            if t <= b[0]:
                s = smooth(a[0], b[0], t)
                return [a[i] + (b[i] - a[i]) * s for i in (1, 2, 3)] + [np.array(a[4]) * (1 - s) + np.array(b[4]) * s]
        return [k[-1][1], k[-1][2], k[-1][3], np.array(k[-1][4])]

    def old(self, t):
        """New clip time -> the time the shot was choreographed in."""
        name = type(self).__name__
        if name == "B062":
            return R.close_unwarp(t)
        o0, _ = R.SHOTS[name]
        return R.unwarp(R.warp(o0) + t) - o0

    def construct(self):
        name = type(self).__name__
        if name == "B062":
            self.dur = R.DUR - R.CLOSE
        else:
            o0, o1 = R.SHOTS[name]
            self.dur = R.warp(o1) - R.warp(o0) + 0.4
        W.use_light(self.light)
        p, h, z, _ = self.view(0)
        W.setup(self, phi=p, theta=h, zoom=z, look=None)
        cam = self.camera

        def follow(frame):
            p, h, z, look = self.view(self.old(self.time))
            cam.phi_tracker.set_value(p * m.DEGREES)
            cam.theta_tracker.set_value(h * m.DEGREES)
            cam.zoom_tracker.set_value(z)
            frame.move_to(look)

        follow(cam.frame)
        cam.frame.add_updater(follow)
        self.add(cam.frame)
        self.build()

    def build(self):
        self.wait(self.dur)

    def every(self, fn):
        clock = m.VGroup()
        clock.add_updater(lambda _: fn(self.old(self.time)))
        fn(0.0)
        self.add(clock)


class B031(Clip):  # in goes the finger, the number climbs
    dur = 6.1
    keys = [(0.0, 78, -90, 1.12, (0, -0.7, 2.15)), (1.7, 77, -90, 1.22, (0, -0.8, 2.1)), (3.2, 75, -90, 1.5, (0, -1.5, 1.85)),
            (6.1, 74.5, -89, 1.58, (0, -1.55, 1.83))]

    def build(self):
        height = lambda t: 0.8 - 1.8 * smooth(0.15, 1.05, t)
        tip1 = L.tip_at(-1.0)
        V = W.hand(tip1, **L.FINGER)[1]
        full = W.level_with(W.submerged_cm3(V[np.linalg.norm(V - tip1, axis=1) < 4.0], L.ZW))
        scale = W.kitchen_scale("580")
        screen = scale[-1]
        hand = m.Group(*W.hand(L.tip_at(height(0)), **L.FINGER)[0])
        wat, gl = W.glass(L.GLASS, view=-90, tint=0.30)
        self.add(W.backdrop(), *W.table(), *scale, hand, *wat, *gl)
        body = m.Group(*wat)
        shots = [W.lcd_texture(v, gain=g) for v, g in
                 (("580", ""), ("581", ""), ("582", ""), ("583", ""), ("584", ""), ("584", "+4"))]
        s = dict(h=height(0), rise=1.0, n=0)

        def tick(t):
            h = height(t)
            hand.shift(np.array([0, 0, h - s["h"]]))
            s["h"] = h
            rise = 1 + (full - W.WATER_H) / W.WATER_H * float(np.clip(-h, 0, 1))
            body.stretch(rise / s["rise"], dim=2, about_point=L.GLASS)
            s["rise"] = rise
            n = 0 if t < 1.9 else min(1 + int((t - 1.9) / 0.14), 5)
            if n != s["n"]:
                screen.paint = screen.paint.but(texture=shots[n])
                s["n"] = n

        self.every(tick)
        self.wait(self.dur)


class B041(Clip):  # the two glasses: wide, the thread, the wire and stand
    light = "night"
    dur = 18.5
    keys = [(0.0, 77, -92, 0.66, (0.45, 0, 3.5)), (5.8, 79, -90, 0.76, (0.45, 0, 3.55)), (7.8, 82, -104, 1.25, (-1.85, 0, 3.3)),
            (10.4, 82, -100, 1.32, (-1.85, 0, 3.3)), (12.4, 86, -70, 0.98, (3.1, 0.6, 4.2)), (16.4, 85, -74, 1.03, (3.1, 0.6, 4.1)),
            (18.5, 79, -90, 0.72, (0.45, 0, 3.55))]

    def build(self):
        L.bench(self, labels=False)
        self.wait(self.dur)


class B042(Clip):  # left, right, or level?
    light = "night"
    dur = 5.61
    keys = [(0.0, 79, -90, 0.7, (0.2, 0, 3.5)), (1.6, 78, -91, 0.64, (-0.7, 0, 3.4)), (5.6, 77.5, -90, 0.68, (-0.65, 0, 3.4))]

    def build(self):
        low = m.Group(*W.beam_ghost(-W.TILT * 1.4))
        high = m.Group(*W.beam_ghost(W.TILT * 1.4))
        L.bench(self, over=L.holding() + [low, high])
        s = dict(v=None)

        def tick(t):
            v = (2.35 <= t < 3.3, 3.3 <= t < 4.25)
            if v != s["v"]:
                low.set_opacity(0.2 if v[1 - 1] else 0.0)
                high.set_opacity(0.2 if v[1] else 0.0)
                s["v"] = v

        self.every(tick)
        self.wait(self.dur)


class B051(Clip):  # let go: the steel side drops
    light = "flare"
    dur = 2.6
    keys = [(0.0, 78, -91, 0.64, (-0.7, 0, 3.4)), (0.7, 78, -91, 0.65, (-0.6, 0, 3.4)), (2.6, 80, -87, 0.74, (0.5, 0, 3.0))]

    def build(self):
        T = W.TILT
        shown = []
        degs = [0.0] * 18 + [T * k for k in (0.03, 0.09, 0.18, 0.31, 0.47, 0.65, 0.83, 1.0, 0.9, 0.86, 0.91, 0.98, 1.0, 0.97, 0.98, 1.0)]
        self.add(W.backdrop(), *W.table())
        now = -1
        for f in range(int(self.dur * 30)):
            i = min(int(self.old(f / 30) * 30), len(degs))
            if i != now:
                now = i
                deg = degs[i] if i < len(degs) else T
                op, wat, gl, _ = W.pair(deg, balls=True, view=-90)
                held = L.holding(pose="pinch") if i < 18 else L.holding(pose="relaxed", move=(-0.55, -0.35, 0.95))
                new = [*W.balance(deg, choice="right" if i > 25 else None, labels=True), *op,
                       *W.stand(np.array([W.ARM, 0, W.PLATE_Z + W.STEEL_Z])), *wat, *gl, *held]
                self.remove(*shown)
                self.add(*new)
                shown = new
            self.wait(1 / 30)


class B021(Clip):  # the arm holds the finger up, never touching the glass
    dur = 6.67
    keys = [(0.0, 77, -90, 0.95, (0, -0.4, 2.7)), (1.4, 84, -104, 0.82, (-0.35, 0, 3.5)), (2.6, 84, -103, 0.84, (-0.35, 0, 3.45)),
            (3.8, 83, -96, 1.35, (0.05, -0.8, 2.35)), (6.67, 82.5, -94, 1.44, (0.05, -0.85, 2.3))]

    def build(self):
        tip = L.tip_at(1.0)
        hm = W.hand(tip, **L.FINGER)[0]
        f = W.unit(L.FINGER["finger_to"])
        toward = np.array([np.cos(np.radians(-104)), np.sin(np.radians(-104)), 0.0])
        path = [tip - f * s + toward * (0.35 + 0.55 * min(s / 2.5, 1)) for s in np.linspace(0.15, 5.4, 40)]
        support = m.Group(*W.curve(path, "#FFFFFF", 0.035), *W.arrow(path[-1], path[-1] - f * 1.1, "#FFFFFF", 0.04, 0.34))
        a, b = tip + [-0.02, -0.12, -0.08], np.array([tip[0] - 0.02, tip[1] - 0.12, W.SCALE_TOP + W.G_H + 0.05])
        mid = (a + b) / 2
        gap = m.Group(*W.arrow(mid, a, "#FFFFFF", 0.022, 0.15), *W.arrow(mid, b, "#FFFFFF", 0.022, 0.15))
        L.kitchen(self, hm, view=-96, over=[support, gap])
        s = dict(v=None)

        def tick(t):
            v = (0.9 <= t < 2.7, 2.9 <= t < 4.8)
            if v != s["v"]:
                support.set_opacity(1.0 if v[0] else 0.0)
                gap.set_opacity(1.0 if v[1] else 0.0)
                s["v"] = v

        self.every(tick)
        self.wait(self.dur)


class B052b(Clip):  # pulling on your own shoelaces
    dur = 4.7
    keys = [(0.0, 76, -95, 0.46, (0, -1.2, 4.2)), (4.7, 74, -90, 0.6, (0, -1.3, 3.5))]

    def build(self):
        self.add(W.backdrop(), *W.bathroom_room(), *W.bathroom_scale("154"))
        self.wait(self.dur)


class B061b(Clip):  # the scissors at the thread
    light = "night"
    dur = 5.4
    keys = [(0.0, 79, -92, 0.75, (0.2, 0, 3.5)), (2.2, 75, -93, 1.85, (-2.6, 0, 3.15)), (5.4, 75, -90, 1.98, (-2.6, 0, 3.14))]

    def build(self):
        anchor = np.array([-W.ARM, 0, W.PLATE_Z + W.G_BASE])
        mid = anchor + [0, 0, (W.PING_Z - W.G_BASE - W.BALL_R) * 0.5]
        a = np.radians(-20.0)
        pivot = mid - 0.40 * np.array([np.cos(a), -np.sin(a), 0])
        sc = W.scissors(pivot, opening=44, angle=-20.0, length=2.2, size=0.38, flat=True)
        L.bench(self, view=-94, inside=sc, labels=False)
        self.wait(self.dur)


class B062(Clip):  # the closing question: the tied ping-pong ball or the free one?
    light = "night"
    dur = 9.2
    keys = [(0.0, 79, -90, 0.74, (0.0, 0, 3.4)), (2.4, 79, -90, 0.78, (0.0, 0, 3.4)), (4.5, 81, -97, 1.2, (-1.85, 0, 3.35)),
            (5.9, 81, -95, 1.24, (-1.85, 0, 3.35)), (7.2, 81, -83, 1.2, (1.85, 0, 3.45)), (7.9, 81, -84, 1.22, (1.85, 0, 3.45)),
            (9.2, 79, -90, 0.74, (0.0, 0, 3.4))]

    def build(self):
        op, wat, gl, _ = W.pair(0.0, balls=True, view=-90, right=False)
        area = np.pi * W.G_RI ** 2
        level = W.BALL_WATER - (4 / 3 * np.pi * W.BALL_R ** 3 - 2.7 * W.CM ** 3) / area  # same water, ball afloat
        w2, g2 = W.glass((W.ARM, 0, W.PLATE_Z), water=level, view=-90, tint=0.2)
        free = W.ping_pong(np.array([W.ARM, 0, W.PLATE_Z + level + W.BALL_R - 0.66 * W.CM]))
        self.add(W.backdrop(), *W.table(), *W.balance(0.0, labels=False), *op, *free, *wat, *w2, *gl, *g2, *L.holding())
        self.wait(self.dur)
