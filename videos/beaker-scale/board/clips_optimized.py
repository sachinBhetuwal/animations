"""1:1 voice-synced 3D motion clips for the optimized cut of beaker-scale.

Every clip uses exact timestamps from board/beat_timings_optimized.json (no retime warping,
no speed stretching, no static holds, no floating pills). Keeps all original files untouched.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V = HERE.parent
ROOT = V.parents[1]
sys.path[:0] = [str(HERE), str(V), str(ROOT)]
os.environ["STILL_SIZE"] = "720x1280"

import numpy as np

import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m

import clips as CL
import lookdev as L
import world as W

BEATS = json.loads((HERE / "beat_timings_optimized.json").read_text())
BY = {b["beat"]: b for b in BEATS}


def _norm(w: str) -> str:
    return "".join(c for c in w.lower() if c.isalnum())


def W_opt(bid: str, word: str | None = None, nth: int = 1, end: bool = False, dt: float = 0.0) -> float:
    if word is None:
        return float(BY[bid]["start"]) + dt
    t = _norm(word)
    hits = [w for w in BY[bid]["words"] if _norm(w[0]) == t]
    if len(hits) >= nth:
        return float(hits[nth - 1][2 if end else 1]) + dt
    return float(BY[bid]["start"]) + dt


# Exact segment start/end times matching assemble_optimized.py
T_B021 = round(max(W_opt("B01.2", "change", end=True) + 0.90, W_opt("B02.1", "your") - 0.65), 2)
T_B021_CUT = W_opt("B02.1", "never") - 0.05
T_B031 = W_opt("B03.1")
T_B032 = W_opt("B03.2")
T_B034B = W_opt("B03.4", "pushes") - 0.10
T_B041 = W_opt("B04.1")
T_B042 = W_opt("B04.2")
T_B051 = W_opt("B05.1")
T_B051_BP = T_B051 + 3.00
T_B051_HERO = W_opt("B05.1", "outside") - 0.15
T_B052 = W_opt("B05.2")
T_B052_SHOE = W_opt("B05.2", "standing") - 0.15
T_B052_CAN = W_opt("B05.2", "cancels") - 0.45
T_B052_COMP = W_opt("B05.2", "only") - 0.10
T_B061 = W_opt("B06.1")
T_B061_BAL = W_opt("B06.1", "tell") - 0.10

import soundfile as sf  # noqa: E402

_last_word = [w for w in BEATS[-1]["words"] if w[2] is not None][-1][2]
_take_info = sf.info(V / "sound" / "audition" / "Puck_optimized" / "take.wav")
DUR = round(min(_take_info.duration + 0.3, _last_word + 0.25) * 30) / 30


class SyncedClip(CL.Clip):
    """3D clip keyed 1:1 in its own local seconds against beat_timings_optimized.json."""

    def old(self, t):
        return t

    def construct(self):
        W.use_light(self.light)
        p, h, z, _ = self.view(0.0)
        W.setup(self, phi=p, theta=h, zoom=z, look=None)
        cam = self.camera

        def follow(frame):
            p, h, z, look = self.view(self.time)
            cam.phi_tracker.set_value(p * m.DEGREES)
            cam.theta_tracker.set_value(h * m.DEGREES)
            cam.zoom_tracker.set_value(z)
            frame.move_to(look)

        follow(cam.frame)
        cam.frame.add_updater(follow)
        self.add(cam.frame)
        self.build()


class B011_opt(SyncedClip):  # hook: dip finger -> reveal kitchen scale -> lock onto "--- g" mystery
    dur = T_B021
    keys = [
        (0.0, 77, -90, 0.86, (0.0, 0.0, 2.40)),
        (1.0, 77, -90, 0.90, (0.0, -0.05, 2.36)),
        (2.6, 74, -90, 1.12, (0.0, -0.58, 2.14)),
        (5.4, 70, -90, 1.40, (0.0, -1.40, 1.88)),
        (T_B021, 70, -90, 1.42, (0.0, -1.42, 1.88)),
    ]

    def build(self):
        t_dip = max(W_opt("B01.1", "finger", end=True), 0.65)
        height = lambda t: 1.45 - 2.45 * CL.smooth(-0.15, t_dip, t)
        tip1 = L.tip_at(-1.0)
        V1 = W.hand(tip1, **L.FINGER)[1]
        full = W.level_with(W.submerged_cm3(V1[np.linalg.norm(V1 - tip1, axis=1) < 4.0], L.ZW))
        scale = W.kitchen_scale("---")
        hand = m.Group(*W.hand(L.tip_at(height(0.0)), **L.FINGER)[0])
        wat, gl = W.glass(L.GLASS, view=-90, tint=0.30)
        self.add(W.backdrop(), *W.table(), *scale, hand, *wat, *gl)
        body = m.Group(*wat)
        s = dict(h=height(0.0), rise=1.0)

        def tick(t):
            h = height(t)
            hand.shift(np.array([0.0, 0.0, h - s["h"]]))
            s["h"] = h
            rise = 1.0 + (full - W.WATER_H) / W.WATER_H * float(np.clip(-h, 0.0, 1.0))
            body.stretch(rise / s["rise"], dim=2, about_point=L.GLASS)
            s["rise"] = rise

        self.every(tick)
        self.wait(self.dur)


class B021_opt(SyncedClip):  # cut to 3/4 wide arm view -> draw upward support -> push to gap
    dur = T_B021_CUT - T_B021
    keys = [
        (0.0, 84, -104, 0.82, (-0.30, 0.0, 3.55)),
        (1.6, 84, -102, 0.88, (-0.20, -0.15, 3.25)),
        (dur, 82, -95, 1.20, (0.02, -0.68, 2.38)),
    ]

    def build(self):
        tip0 = L.tip_at(1.0)
        hand = m.Group(*W.hand(tip0, **L.FINGER)[0])
        f = W.unit(L.FINGER["finger_to"])
        toward = np.array([np.cos(np.radians(-104)), np.sin(np.radians(-104)), 0.0])
        path = [tip0 - f * s + toward * (0.35 + 0.55 * min(s / 2.5, 1)) for s in np.linspace(0.15, 5.4, 40)]
        support = m.Group(*W.curve(path, "#FFFFFF", 0.035), *W.arrow(path[-1], path[-1] - f * 1.1, "#FFFFFF", 0.04, 0.34))
        a, b = tip0 + [-0.02, -0.12, -0.08], np.array([tip0[0] - 0.02, tip0[1] - 0.12, W.SCALE_TOP + W.G_H + 0.05])
        mid = (a + b) / 2
        gap = m.Group(*W.arrow(mid, a, "#FFFFFF", 0.022, 0.15), *W.arrow(mid, b, "#FFFFFF", 0.022, 0.15))
        L.kitchen(self, [hand], view=-96, over=[support, gap])

        s = dict(v=None)

        def tick(t):
            v = (0.35 <= t < 2.20, t >= 1.85)
            if v != s["v"]:
                support.set_opacity(1.0 if v[0] else 0.0)
                gap.set_opacity(1.0 if v[1] else 0.0)
                s["v"] = v

        self.every(tick)
        self.wait(self.dur)


class B031_opt(SyncedClip):  # in goes finger, water rises above ring, readout climbs to +4 584 g
    dur = T_B032 - T_B031
    keys = [
        (0.0, 79, -90, 1.15, (0.0, -0.72, 2.25)),
        (2.4, 78, -88, 1.28, (0.0, -0.95, 2.10)),
        (dur, 76, -84, 1.42, (0.0, -1.25, 1.95)),
    ]

    def build(self):
        t_in_end = max(W_opt("B03.1", "finger", end=True) - T_B031, 0.75)
        t_up = max(W_opt("B03.1", "number") - T_B031, 1.55)
        height = lambda t: 0.8 - 1.8 * CL.smooth(0.10, t_in_end, t) + 0.02 * np.sin(t * 2.5) * CL.smooth(t_in_end, t_in_end + 0.5, t)
        tip1 = L.tip_at(-1.0)
        V = W.hand(tip1, **L.FINGER)[1]
        full = W.level_with(W.submerged_cm3(V[np.linalg.norm(V - tip1, axis=1) < 4.0], L.ZW))
        scale = W.kitchen_scale("580")
        screen = scale[-1]
        hand = m.Group(*W.hand(L.tip_at(height(0.0)), **L.FINGER)[0])
        wat, gl = W.glass(L.GLASS, view=-90, tint=0.30)
        old = np.linspace(0, 2 * np.pi, 120)
        ring = W.curve(
            np.stack([(W.G_RI - 0.03) * np.cos(old), (W.G_RI - 0.03) * np.sin(old), np.full_like(old, L.ZW)], 1)[62:98],
            "#FFFFFF", 0.015, 0.95,
        )
        self.add(W.backdrop(), *W.table(), *scale, hand, *wat, *gl, *ring)
        body = m.Group(*wat)
        shots = [W.lcd_texture(v, gain=g) for v, g in
                 (("580", ""), ("581", ""), ("582", ""), ("583", ""), ("584", ""), ("584", "+4"))]
        s = dict(h=height(0.0), rise=1.0, n=0)

        def tick(t):
            h = height(t)
            hand.shift(np.array([0.0, 0.0, h - s["h"]]))
            s["h"] = h
            rise = 1.0 + (full - W.WATER_H) / W.WATER_H * float(np.clip(-h, 0.0, 1.0))
            body.stretch(rise / s["rise"], dim=2, about_point=L.GLASS)
            s["rise"] = rise
            n = 0 if t < t_up else min(1 + int((t - t_up) / 0.16), 5)
            if n != s["n"]:
                screen.paint = screen.paint.but(texture=shots[n])
                s["n"] = n

        self.every(tick)
        self.wait(self.dur)


class B034b_opt(SyncedClip):  # live 3D bridge payoff: finger push -> lifted water drop -> +4 584 g
    dur = T_B041 - T_B034B
    keys = [
        (0.0, 77, -90, 1.12, (0.0, -0.85, 2.25)),
        (dur * 0.5, 76, -87, 1.20, (-0.10, -1.00, 2.10)),
        (dur, 75, -85, 1.26, (-0.15, -1.10, 2.02)),
    ]

    def build(self):
        tip, hm, V, _, full = L.dipped()
        R = W.blob_rings(V, L.ZW)
        low = R[0].mean(0)
        a0 = m.Group(*W.arrow(low + [0.0, -0.55, 0.9], low + [0.0, -0.55, -0.55], W.AMBER, 0.075, 0.4))
        a1 = m.Group(*W.arrow(low + [0.0, -0.55, -0.75], [low[0], -0.75, W.SCALE_TOP + 0.04], W.AMBER, 0.075, 0.4))
        shift = np.array([-3.15, -0.7, 0.15])
        drop = m.Group(*W.water_blob(R + shift, opacity=0.8))
        start = (R[0] + shift).mean(0) + [0.05, -0.25, -0.18]
        end = np.array([-1.78, -3.62, 1.72])
        pts = [start + (end - start) * k + np.array([-0.4, 0, 0]) * np.sin(np.pi * k) for k in np.linspace(0, 1, 40)]
        arc = m.Group(*W.curve(pts, W.AMBER, 0.028))
        L.kitchen(self, hm, level=full, value="584", gain="+4", over=[a0, a1, drop, arc])

        t_scale = max(W_opt("B03.4", "scale") - T_B034B, 2.4)
        s = dict(v=None)

        def tick(t):
            v = (t >= 0.15, t >= 0.55, t >= t_scale - 0.3, t >= t_scale)
            if v != s["v"]:
                a0.set_opacity(1.0 if v[0] else 0.0)
                a1.set_opacity(1.0 if v[1] else 0.0)
                drop.set_opacity(1.0 if v[2] else 0.0)
                arc.set_opacity(1.0 if v[3] else 0.0)
                s["v"] = v

        self.every(tick)
        self.wait(self.dur)


class B041_opt(SyncedClip):  # two glasses setup: wide -> left ping-pong -> right steel + stand -> wide
    light = "night"
    dur = T_B042 - T_B041
    keys = [
        (0.0, 77, -92, 0.66, (0.45, 0, 3.5)),
        (max(W_opt("B04.1", "left") - T_B041 - 0.3, 4.2), 79, -90, 0.76, (0.45, 0, 3.55)),
        (max(W_opt("B04.1", "ping-pong") - T_B041 + 0.8, 5.8), 82, -104, 1.25, (-1.85, 0, 3.3)),
        (max(W_opt("B04.1", "right") - T_B041 - 0.4, 8.2), 82, -100, 1.32, (-1.85, 0, 3.3)),
        (max(W_opt("B04.1", "steel") - T_B041 + 0.9, 10.2), 86, -70, 0.98, (3.1, 0.6, 4.2)),
        (max(W_opt("B04.1", "never") - T_B041 - 0.2, 13.5), 85, -74, 1.03, (3.1, 0.6, 4.1)),
        (dur, 79, -90, 0.72, (0.45, 0, 3.55)),
    ]

    def build(self):
        L.bench(self, labels=False)
        self.wait(self.dur)


class B042_opt(SyncedClip):  # left drop, right drop, or stay level (no floating pills)
    light = "night"
    dur = T_B051 - T_B042
    keys = [
        (0.0, 79, -90, 0.70, (0.2, 0, 3.5)),
        (1.4, 78, -91, 0.64, (-0.7, 0, 3.4)),
        (dur, 77.5, -90, 0.68, (-0.65, 0, 3.4)),
    ]

    def build(self):
        low = m.Group(*W.beam_ghost(-W.TILT * 1.4))
        high = m.Group(*W.beam_ghost(W.TILT * 1.4))
        L.bench(self, labels=False, over=L.holding() + [low, high])
        t_left = W_opt("B04.2", "left") - T_B042
        t_right = W_opt("B04.2", "right") - T_B042
        s = dict(v=None)

        def tick(t):
            v = (t_left <= t < t_right - 0.08, t_right <= t < t_right + 1.05)
            if v != s["v"]:
                low.set_opacity(0.22 if v[0] else 0.0)
                high.set_opacity(0.22 if v[1] else 0.0)
                s["v"] = v

        self.every(tick)
        self.wait(self.dur)


class B051_opt(SyncedClip):  # hand lets go on "steel side drops"
    light = "flare"
    dur = T_B051_BP - T_B051
    keys = [
        (0.0, 78, -91, 0.64, (-0.7, 0, 3.4)),
        (0.6, 78, -91, 0.66, (-0.5, 0, 3.4)),
        (dur, 80, -87, 0.76, (0.5, 0, 3.0)),
    ]

    def build(self):
        T = W.TILT
        shown = []
        degs = [0.0] * 6 + [T * k for k in (0.04, 0.12, 0.24, 0.40, 0.58, 0.76, 0.92, 1.0, 0.91, 0.87, 0.92, 0.98, 1.0, 0.97, 0.99, 1.0)]
        self.add(W.backdrop(), *W.table())
        n_frames = int(round(self.dur * 30))
        for i in range(n_frames):
            deg = degs[i] if i < len(degs) else T
            op, wat, gl, _ = W.pair(deg, balls=True, view=-90)
            held = L.holding(pose="pinch") if i < 6 else L.holding(pose="relaxed", move=(-0.55, -0.35, 0.95))
            new = [*W.balance(deg, choice=None, labels=False), *op,
                   *W.stand(np.array([W.ARM, 0, W.PLATE_Z + W.STEEL_Z])), *wat, *gl, *held]
            self.remove(*shown)
            self.add(*new)
            shown = new
            self.wait(1 / 30)


class B051c_opt(SyncedClip):  # live 3D close-up: outside wire holds the rest
    light = "flare"
    dur = T_B052 - T_B051_HERO
    keys = [
        (0.0, 82, -85, 0.88, (1.15, 0, 2.55)),
        (dur, 81, -82, 1.04, (1.20, 0, 2.65)),
    ]

    def build(self):
        c = np.array([W.ARM, 0, W.PLATE_Z + W.STEEL_Z])
        a = np.linspace(0, 2 * np.pi, 90)
        ghost = W.curve(c + 1.1 * W.BALL_R * np.stack([np.cos(a), np.zeros_like(a) - 0.2, np.sin(a)], 1), W.CYAN, 0.022)
        up = W.arrow(c + [-0.2, -1.0, -1.7], c + [-0.2, -1.0, -0.72], W.CYAN, 0.045, 0.3)
        down = W.arrow(c + [0.3, -1.0, -0.72], c + [0.3, -1.0, -1.7], W.AMBER, 0.045, 0.3)
        L.bench(self, deg=W.TILT, choice=None, view=-82, labels=False, over=ghost + up + down)
        self.wait(self.dur)


class B052b_opt(SyncedClip):  # pulling up on your own shoelaces (native duration)
    dur = T_B052_CAN - T_B052_SHOE
    keys = [
        (0.0, 76, -95, 0.46, (0, -1.2, 4.2)),
        (dur, 74, -90, 0.62, (0, -1.3, 3.5)),
    ]

    def build(self):
        self.add(W.backdrop(), *W.bathroom_room(), *W.bathroom_scale("154"))
        self.wait(self.dur)


class B052c_opt(SyncedClip):  # live 3D comparison: ping-pong ball vs displaced water weight
    light = "night"
    dur = T_B061 - T_B052_COMP
    keys = [
        (0.0, 79, -90, 0.80, (0.0, 0.0, 3.55)),
        (dur, 78, -87, 0.94, (0.0, 0.0, 3.45)),
    ]

    def build(self):
        lz = W.tilt_point((-W.ARM, 0, W.PLATE_Z + W.G_H), W.TILT)[2] + 1.45
        rz = W.tilt_point((W.ARM, 0, W.PLATE_Z + W.G_H), W.TILT)[2] + 1.45
        wc = np.array([W.ARM - 0.65, -0.6, rz])
        pc = np.array([-W.ARM + 0.55, -0.6, lz])
        extras = W.ping_pong(pc) + W.water_ball(wc)
        extras += W.arrow(wc + [0.0, -0.1, -W.BALL_R - 0.15], wc + [0.0, -0.1, -W.BALL_R - 0.85], W.AMBER, 0.055, 0.28)
        L.bench(self, deg=W.TILT, choice=None, labels=False, over=extras)
        self.wait(self.dur)


class B061_opt(SyncedClip):  # live 3D kitchen scale dip ("Put a glass on your kitchen scale and see")
    dur = T_B061_BAL - T_B061
    keys = [
        (0.0, 77, -90, 0.92, (0.0, -0.2, 2.3)),
        (dur, 75, -86, 1.08, (0.0, -0.5, 2.15)),
    ]

    def build(self):
        height = lambda t: 0.7 - 1.7 * CL.smooth(0.45, 1.35, t)
        tip1 = L.tip_at(-1.0)
        V = W.hand(tip1, **L.FINGER)[1]
        full = W.level_with(W.submerged_cm3(V[np.linalg.norm(V - tip1, axis=1) < 4.0], L.ZW))
        scale = W.kitchen_scale("580")
        screen = scale[-1]
        hand = m.Group(*W.hand(L.tip_at(height(0.0)), **L.FINGER)[0])
        wat, gl = W.glass(L.GLASS, view=-90, tint=0.30)
        self.add(W.backdrop(), *W.table(), *scale, hand, *wat, *gl)
        body = m.Group(*wat)
        shots = [W.lcd_texture(v, gain=g) for v, g in
                 (("580", ""), ("582", ""), ("584", ""), ("584", "+4"))]
        s = dict(h=height(0.0), rise=1.0, n=0)

        def tick(t):
            h = height(t)
            hand.shift(np.array([0.0, 0.0, h - s["h"]]))
            s["h"] = h
            rise = 1.0 + (full - W.WATER_H) / W.WATER_H * float(np.clip(-h, 0.0, 1.0))
            body.stretch(rise / s["rise"], dim=2, about_point=L.GLASS)
            s["rise"] = rise
            n = 0 if t < 1.25 else min(1 + int((t - 1.25) / 0.16), 3)
            if n != s["n"]:
                screen.paint = screen.paint.but(texture=shots[n])
                s["n"] = n

        self.every(tick)
        self.wait(self.dur)


class B062_opt(SyncedClip):  # closing question: tied ping-pong ball vs free floating ball
    light = "night"
    dur = DUR - T_B061_BAL
    keys = [
        (0.0, 79, -90, 0.74, (0.0, 0, 3.4)),
        (max(W_opt("B06.1", "Which") - T_B061_BAL - 0.1, 2.3), 79, -90, 0.78, (0.0, 0, 3.4)),
        (max(W_opt("B06.1", "tied") - T_B061_BAL - 0.5, 4.4), 81, -97, 1.20, (-1.85, 0, 3.35)),
        (max(W_opt("B06.1", "thread") - T_B061_BAL, 5.8), 81, -95, 1.24, (-1.85, 0, 3.35)),
        (max(W_opt("B06.1", "floats") - T_B061_BAL - 0.4, 7.1), 81, -83, 1.20, (1.85, 0, 3.45)),
        (dur, 79, -90, 0.78, (0.0, 0, 3.4)),
    ]

    def build(self):
        op, wat, gl, _ = W.pair(0.0, balls=True, view=-90, right=False)
        area = np.pi * W.G_RI ** 2
        level = W.BALL_WATER - (4 / 3 * np.pi * W.BALL_R ** 3 - 2.7 * W.CM ** 3) / area
        w2, g2 = W.glass((W.ARM, 0, W.PLATE_Z), water=level, view=-90, tint=0.2)
        free = W.ping_pong(np.array([W.ARM, 0, W.PLATE_Z + level + W.BALL_R - 0.66 * W.CM]))
        self.add(W.backdrop(), *W.table(), *W.balance(0.0, labels=False), *op, *free, *wat, *w2, *gl, *g2, *L.holding())
        self.wait(self.dur)
