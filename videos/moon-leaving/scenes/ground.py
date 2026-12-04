"""moon-leaving S02/S03 sets: the Moon's ground (regolith, reflector that tilts and glints, the
boot-print trail that presses in print by print, the '2 m' tape), the laser observatory on Earth
(console with a red seven-segment LED, telescope, the beam to the Moon), and the laser pulse.
Kept apart from common.py so the beach and space scenes don't re-render when this changes.
"""

from __future__ import annotations

import numpy as np

import manimgx as m
import world as W
from common import DEG, MS, NP, Q

# ── the boot-print trail: the B02.1 print (W.BOOT) + five more, 0.4 m strides ────────────────
STRIDE = 0.4
WALK = -0.2  # walking direction (rad), past the reflector's front edge
DIRV = np.array([np.cos(WALK), np.sin(WALK)])
PERP = np.array([-DIRV[1], DIRV[0]])
PRINTS = [(W.BOOT + k * STRIDE * DIRV + (0.07 * (1 if k % 2 else -1) * PERP if k else 0), WALK) for k in range(6)]
TAPE_LEN = 2.0


def print_depth(x, y, c, yaw):
    """W.boot_depth for a print at c with heading yaw."""
    cs, sn = np.cos(yaw), np.sin(yaw)
    u = (x - c[0]) * cs + (y - c[1]) * sn
    v = -(x - c[0]) * sn + (y - c[1]) * cs
    w = 0.062 * (1 - 0.16 * np.tanh(u / 0.08)) * (1 - 0.22 * np.exp(-((u + 0.03) / 0.05) ** 2))
    q = np.sqrt((u / 0.165) ** 2 + (v / w) ** 2)
    inside = np.clip((1.0 - q) / 0.035, 0, 1)
    lug = 0.5 + 0.5 * np.sin(2 * np.pi * (u + 0.25 * np.abs(v)) / 0.026)
    ridges = 0.007 * np.clip((lug - 0.45) / 0.1, 0, 1)
    rim = 0.004 * np.exp(-((q - 1.06) / 0.05) ** 2)
    return (-0.022 + ridges) * inside + rim


def _trail_tile(x0, y0, near=4.0):
    lo = np.array([min(c[0] for c, _ in PRINTS) - 0.3, min(c[1] for c, _ in PRINTS) - 0.3])
    hi = np.array([max(c[0] for c, _ in PRINTS) + 0.3, max(c[1] for c, _ in PRINTS) + 0.3])
    return x0 + 0.5 > lo[0] and x0 < hi[0] and y0 + 0.5 > lo[1] and y0 < hi[1]


def _tiles(which, depths=None, near=4.0, far=60.0, k_trail=120):
    """W.regolith's tiles; which='static' leaves out the trail tiles, 'trail' builds only them
    (with prints 1..5 pressed to depths[k] in 0..1)."""
    disp = W.hmap("textures/gravelly_sand_disp_2k.jpg")
    Vs, Fs, UVs = [], [], []
    for tile, k0, lo, hi in ((0.5, 44, -near, near), (3.0, 10, -far, far)):
        if which == "trail" and tile > 1:
            continue
        for x0 in np.arange(lo, hi, tile):
            for y0 in np.arange(lo, hi, tile):
                is_trail = tile < 1 and _trail_tile(x0, y0)
                if (which == "trail") != is_trail:
                    continue
                if tile > 1 and abs(x0 + tile / 2) < near - 1.2 and abs(y0 + tile / 2) < near - 1.2:
                    continue
                near_boot = tile < 1 and abs(x0 + 0.25 - W.BOOT[0]) < 0.5 and abs(y0 + 0.25 - W.BOOT[1]) < 0.5
                k = k_trail if is_trail else (170 if near_boot else k0)
                F0 = NP.grid_faces(k, k)[:, ::-1]
                g = np.linspace(0, 1, k)
                U, Vv = np.meshgrid(g, g)
                Xg = x0 + U * tile * 1.004
                Yg = y0 + Vv * tile * 1.004
                Z = W.regolith_h(Xg, Yg) + (0.012 if tile < 1 else 0.0) * (
                    W.sample(disp, U.ravel(), 1 - Vv.ravel()).reshape(U.shape) - 0.5)
                if depths is not None:
                    for (c, yaw), d in zip(PRINTS[1:], depths):
                        if d > 0:
                            Z = Z + d * print_depth(Xg, Yg, c, yaw)
                if tile > 1:
                    Z = Z - 0.004
                Fs.append(F0 + sum(len(v) for v in Vs))
                Vs.append(np.stack([Xg, Yg, Z], -1).reshape(-1, 3))
                UVs.append(np.stack([U, 1 - Vv], -1).reshape(-1, 2))
    t = W.tex("textures/gravelly_sand_diff_2k.jpg", gain=MS["regolith_gain"], gamma=1.1, sat=0.0)
    return NP.mesh(np.concatenate(Vs), np.concatenate(Fs), uvs=np.concatenate(UVs), texture=t, material="matte",
                   roughness=1.0, reflectance=0.05)


def ground_z(x, y):
    return W.regolith_h(np.asarray(x, float), np.asarray(y, float))


REFL_C = W.REFLECTOR + np.array([0, 0, 0.22])  # the tray's centre
EARTH_DIR = W.unit((0.25, 1.0, 0.30))
EARTH_DIST, EARTH_R = 60.0, 4.5
EARTH_C = EARTH_DIR * EARTH_DIST
FACE_EARTH, EARTH_TILT = 166.0, 50.0


class MoonGround:
    """W.moon_surface with handles: set_tilt, set_glint, set_prints, the tape."""

    def __init__(self, scene, tilt=0.0, prints=0.0):
        self.s = scene
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = MS["exposure"], MS["bloom"], MS["ssao"]
        az, el = MS["sun_az"] * DEG, MS["sun_el"] * DEG
        sd = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        self.lights = [m.SpotLight(sd * 40, toward=(0, 0, 0), color=MS["sun_color"], intensity=MS["sun_i"] * 40 ** 2,
                                   radius=400, angle=20 * DEG, softness=0.15),
                       m.AmbientLight(color="#7FA2E0", intensity=MS["earthshine"]),
                       m.SpotLight(EARTH_C + sd * 30, toward=EARTH_C, color=MS["sun_color"], intensity=1.2 * 30 ** 2,
                                   radius=200, angle=12 * DEG, softness=0.2, shadows=False)]
        self.earth = NP.earth(center=EARTH_C, R=EARTH_R, lon0=-40)
        self.static = _tiles("static")
        self.parts = [*self.lights, NP.star_dome(300), self.earth, self.static]
        scene.add(*self.parts)
        self.refl = None
        self.tilt, self.yaw = None, None
        self.set_tilt(tilt)
        self.trail, self.depths = None, None
        self.set_prints([prints] * 5)
        self.glint = None
        self.extra = []

    def set_tilt(self, deg, yaw=0.0):
        """Tray tilt (deg) and swivel about the vertical (deg): yaw 0 faces the lens, FACE_EARTH
        (with tilt EARTH_TILT) faces Earth, behind the reflector."""
        deg, yaw = round(float(deg), 2), round(float(yaw), 2)
        if deg == self.tilt and yaw == self.yaw:
            return
        if self.refl is not None:
            self.s.remove(self.refl)
        self.refl = W.reflector(tilt_deg=deg)
        if yaw:
            self.refl.rotate(yaw * DEG, axis=m.OUT, about_point=W.REFLECTOR)
        self.tilt, self.yaw = deg, yaw
        self.s.add(self.refl)

    def cube_centres(self):
        a = self.tilt * DEG
        R = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])
        s = 0.044
        ij = [(i, j) for i in range(10) for j in range(10)]
        y = self.yaw * DEG
        Z = np.array([[np.cos(y), -np.sin(y), 0], [np.sin(y), np.cos(y), 0], [0, 0, 1]])
        c0 = W.REFLECTOR + Z @ (REFL_C - W.REFLECTOR)
        R = Z @ R
        return [c0 + R @ np.array([(i - 4.5) * s, (j - 4.5) * s, 0.031]) for i, j in ij], R, ij

    def set_glint(self, alpha_of_ij):
        """alpha_of_ij(i, j) -> 0..1 for each cube; None clears."""
        if self.glint is not None:
            self.s.remove(self.glint)
            self.glint = None
        if alpha_of_ij is None:
            return
        cs, R, ij = self.cube_centres()
        Vs, Fs, Cs = [], [], []
        for c, (i, j) in zip(cs, ij):
            a = float(alpha_of_ij(i, j))
            if a < 0.02:
                continue
            V, F = W._box(c, (0.036, 0.036, 0.003), R)
            Fs.append(F + sum(len(v) for v in Vs))
            Vs.append(V)
            Cs.append(np.tile([0.75, 1.0, 0.85, a], (len(V), 1)))
        if Vs:
            self.glint = NP.mesh(np.concatenate(Vs), np.concatenate(Fs), colors=np.concatenate(Cs), lit=False)
            self.s.add(self.glint)

    def set_prints(self, depths):
        key = tuple(round(float(d), 2) for d in depths)
        if key == self.depths:
            return
        if self.trail is not None:
            self.s.remove(self.trail)
        self.trail = _tiles("trail", depths=key)
        self.depths = key
        self.s.add(self.trail)

    def add(self, *mobs):
        self.extra += mobs
        self.s.add(*mobs)

    def remove(self):
        self.s.remove(*self.parts, self.refl, self.trail, *self.extra)
        if self.glint is not None:
            self.s.remove(self.glint)


# ── the tape: a yellow surveyor's tape from the first print, '2 m' printed at its end ──────────
TAPE_W = 0.05
TAPE_A = PRINTS[0][0] - DIRV * 0.12  # starts at the heel of the first print
TAPE_DIR = W.unit(PRINTS[5][0] - PRINTS[0][0])
TAPE_SIDE = np.array([-TAPE_DIR[1], TAPE_DIR[0]])


def _tape_xy(s):
    return TAPE_A + TAPE_DIR * s


def tape(length, lift=0.012):
    """The tape laid over the ground, `length` metres out; marks every 10 cm, bold at 50 cm."""
    if length < 0.01:
        return m.Group()
    n = max(2, int(length / 0.02) + 1)
    s = np.linspace(0, length, n)
    P = np.array([_tape_xy(v) for v in s])
    Vs = []
    for side in (-1, 1):
        q = P + side * TAPE_SIDE * TAPE_W / 2
        # the tape rests on the highest ground under its width
        z = np.maximum(ground_z(q[:, 0], q[:, 1]), ground_z(P[:, 0], P[:, 1])) + lift
        Vs.append(np.c_[q, z])
    V = np.concatenate(Vs)
    F = np.array([[i, i + 1, n + i + 1] for i in range(n - 1)] + [[i, n + i + 1, n + i] for i in range(n - 1)])
    body = NP.mesh(V, F, colors=[0.98, 0.80, 0.12], material="satin", roughness=0.45, reflectance=0.4)
    g = m.Group(body)
    marks = []
    for k in range(1, int(length / 0.1) + 1):
        v = k * 0.1
        c = _tape_xy(v)
        z = float(max(ground_z(*c), ground_z(*(c + TAPE_SIDE * TAPE_W / 2)), ground_z(*(c - TAPE_SIDE * TAPE_W / 2)))) + lift + 0.0015
        big = k % 5 == 0
        L = TAPE_W * (0.9 if big else 0.45)
        mid = c - TAPE_SIDE * (TAPE_W / 2 - L / 2)
        ang = np.arctan2(TAPE_DIR[1], TAPE_DIR[0])
        Rz = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
        marks.append(W._box(np.r_[mid, z], (0.004 if not big else 0.006, L, 0.0008), Rz))
    if marks:
        V2, F2 = W._merge(marks)
        g.add(NP.mesh(V2, F2, colors=[0.05, 0.05, 0.05], lit=False))
    # the case at the start
    ang = np.arctan2(TAPE_DIR[1], TAPE_DIR[0])
    Rz = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
    c0 = TAPE_A - TAPE_DIR * 0.05
    Vc, Fc = W._box(np.r_[c0, ground_z(*c0) + 0.04], (0.1, 0.1, 0.08), Rz)
    g.add(NP.mesh(Vc, Fc, colors=[0.12, 0.12, 0.13], material="satin", roughness=0.4, reflectance=0.5))
    return g


def two_m_label():
    """'2 m' printed in black on the tape just before its 2 m end, read from the walk's left."""
    t = m.Text("2 m", font="Noto Sans", weight=m.BOLD, color="#111111")
    t.set_fill("#111111", opacity=1).set_stroke(width=0)
    t.scale_to_fit_height(0.03)
    ang = np.arctan2(TAPE_DIR[1], TAPE_DIR[0])
    t.rotate(ang, axis=m.OUT)
    c = _tape_xy(TAPE_LEN - 0.08)
    z = float(max(ground_z(*c), ground_z(*(c + TAPE_SIDE * TAPE_W / 2)), ground_z(*(c - TAPE_SIDE * TAPE_W / 2)))) + 0.016
    t.move_to(np.r_[c + TAPE_SIDE * 0.004, z])
    return t


# ── the laser pulse: a short bright dash, sized to stay a few pixels wide at any distance ─────
def dash(a, b, u, length, eye, color=None, k=0.0035, opacity=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = b - a
    L = np.linalg.norm(d)
    p = a + d * u
    q = a + d * max(0.0, u - length / L)
    dist = float(np.linalg.norm(p - np.asarray(eye, float)))
    return W.glow_line(q, p, color or Q("laser"), r=max(0.0008, k * dist), opacity=opacity)


# ── seven-segment LED ────────────────────────────────────────────────────────────────────────
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
       "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def _seg_rects(w, h, t):
    hw, hh = w / 2, h / 2
    return {"a": (0, hh - t / 2, w - t, t), "g": (0, 0, w - t, t), "d": (0, -hh + t / 2, w - t, t),
            "f": (-hw + t / 2, hh / 2, t, hh - t), "b": (hw - t / 2, hh / 2, t, hh - t),
            "e": (-hw + t / 2, -hh / 2, t, hh - t), "c": (hw - t / 2, -hh / 2, t, hh - t)}


def led(text, center, ex, ey, n, h=0.085):
    """Unlit red segments (lit) over dim ones (off), on the plane (ex, ey) facing n."""
    w, t = h * 0.55, h * 0.13
    rects = _seg_rects(w, h, t)
    on, off = [], []
    x = 0.0
    cells = []
    for ch in text:
        if ch == ".":
            cells.append((ch, x - w * 0.2))
            x += w * 0.35
        else:
            cells.append((ch, x + w / 2))
            x += w * 1.35
    x0 = -x / 2
    for ch, cx in cells:
        if ch == ".":
            on.append((cx + x0, -h / 2 + t / 2, t, t))
            continue
        lit = SEG[ch]
        for name, (sx, sy, rw, rh) in rects.items():
            (on if name in lit else off).append((cx + x0 + sx, sy, rw, rh))

    def mesh(rs, col, lift):
        Vs, Fs = [], []
        for sx, sy, rw, rh in rs:
            c = np.asarray(center) + ex * sx + ey * sy + n * lift
            V = np.array([c - ex * rw / 2 - ey * rh / 2, c + ex * rw / 2 - ey * rh / 2, c + ex * rw / 2 + ey * rh / 2,
                          c - ex * rw / 2 + ey * rh / 2])
            Fs.append(np.array([[0, 1, 2], [0, 2, 3]]) + sum(len(v) for v in Vs))
            Vs.append(V)
        return NP.mesh(np.concatenate(Vs), np.concatenate(Fs), colors=col, lit=False)

    g = m.Group(mesh(off, [0.05, 0.008, 0.008], 0.007))
    if on:
        g.add(mesh(on, [1.0, 0.16, 0.08], 0.010))
    return g


# ── the laser observatory on Earth at night ──────────────────────────────────────────────────
OBS_MOON_DIR = W.unit((0.30, 1.0, 0.62))
OBS_MOON = OBS_MOON_DIR * 300.0
PANEL_N = W.unit((0.0, -0.8, 0.6))
PANEL_X = np.array([1.0, 0, 0])
PANEL_Y = np.cross(PANEL_N, PANEL_X)
PANEL_C = np.array([0.0, -0.14, 0.86])
TELE_BASE = np.array([0.9, 3.2, 0.0])
TELE_PIV = TELE_BASE + np.array([0, 0, 1.5])
TELE_MOUTH = TELE_PIV + OBS_MOON_DIR * 2.0


class Observatory:
    """A dark observatory yard: the console with the LED round-trip timer in front, the laser
    telescope behind it, its green beam up to the Moon."""

    def __init__(self, scene):
        self.s = scene
        cam = scene.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = 1.25, 0.12, 0.5
        B = W.B
        self.lights = [m.AmbientLight(color=B["fill"], intensity=0.35),
                       m.SpotLight(OBS_MOON_DIR * 60, toward=(0.5, 1.0, 0.5), color=B["key"], intensity=1.6 * 60 ** 2,
                                   radius=400, angle=30 * DEG, softness=0.4)]
        xs = np.linspace(-80, 80, 60)
        X, Y = np.meshgrid(xs, xs)
        Z = 0 * X
        n = W.noise(X, Y, 3.0, seed=5)
        cg = np.clip(0.11 + 0.02 * n, 0, 1)
        Vg = np.stack([X, Y, Z], -1).reshape(-1, 3)
        Cg = np.concatenate([np.stack([cg, cg * 1.02, cg * 1.08], -1).reshape(-1, 3), np.ones((Vg.shape[0], 1))], 1)
        ground = NP.mesh(Vg, NP.grid_faces(60, 60)[:, ::-1], colors=Cg, material="matte", roughness=0.9, reflectance=0.1)
        # console: a desk body + a slanted panel
        body = W._box((0, 0.05, 0.4), (0.9, 0.5, 0.8))
        Rp = np.stack([PANEL_X, PANEL_Y, PANEL_N], 1)
        panel = W._box(PANEL_C - PANEL_N * 0.02, (0.9, 0.36, 0.04), Rp)
        console = NP.mesh(*W._merge([body, panel]), colors=[0.20, 0.21, 0.23], material="satin", roughness=0.5,
                          reflectance=0.5)
        win = W._box(PANEL_C + PANEL_N * 0.001, (0.40, 0.14, 0.004), Rp)
        window = NP.mesh(*win, colors=[0.02, 0.02, 0.025], material="satin", roughness=0.08, reflectance=0.9)
        knobs = [W._box(PANEL_C + PANEL_X * (0.3 + 0.06 * k) - PANEL_Y * 0.08 + PANEL_N * 0.01, (0.03, 0.03, 0.02), Rp)
                 for k in range(2)]
        btn = NP.mesh(*W._merge(knobs), colors=[0.6, 0.6, 0.62], material="brushed", roughness=0.3, reflectance=0.9)
        # telescope: pier + white tube toward the Moon
        pier = NP.mesh(*W._box(TELE_BASE + [0, 0, 0.75], (0.4, 0.4, 1.5)), colors=[0.55, 0.56, 0.58], material="satin",
                       roughness=0.6, reflectance=0.4)
        Vt, Ft, Ut = NP.tube_blocks(np.array([TELE_PIV - OBS_MOON_DIR * 0.8, TELE_MOUTH]), lambda t: 0.30 + 0 * t, 32, 5.0)
        tube = NP.mesh(Vt, Ft, colors=[0.90, 0.90, 0.92], material="satin", roughness=0.35, reflectance=0.6)
        sky = NP.sky_dome(450, gain=0.5)
        moon = NP.moon(radius=26.0, center=OBS_MOON, relief=0.0, n=(96, 192), face=-OBS_MOON_DIR, lit=False, gain=1.15)
        self.beam = W.glow_line(TELE_MOUTH, OBS_MOON - OBS_MOON_DIR * 26, Q("laser"), r=0.035, opacity=0.35)
        self.parts = [*self.lights, sky, W.headland(), ground, console, window, btn, pier, tube, moon, self.beam]
        scene.add(*self.parts)
        self.readout = None
        self.set_led(0.0)

    def set_led(self, v):
        if self.readout is not None:
            self.s.remove(self.readout)
        self.readout = led(f"{min(v, 9.99):.2f}", PANEL_C, PANEL_X, PANEL_Y, PANEL_N)
        self.s.add(self.readout)

    def remove(self):
        self.s.remove(*self.parts, self.readout)


def two_m_flag(view_eye):
    """A surveyor's stake at the tape's 2 m end with a yellow tag printed '2 m', turned to `view_eye`."""
    c = _tape_xy(TAPE_LEN) + TAPE_SIDE * 0.06
    z0 = float(ground_z(*c))
    stake = NP.mesh(*W._box(np.r_[c, z0 + 0.2], (0.012, 0.012, 0.4)), colors=[0.75, 0.75, 0.76], material="brushed",
                    roughness=0.35, reflectance=0.8)
    f = np.asarray(view_eye, float)[:2] - c
    f = f / np.linalg.norm(f)
    ang = np.arctan2(f[1], f[0])
    Rz = np.array([[np.cos(ang), -np.sin(ang), 0], [np.sin(ang), np.cos(ang), 0], [0, 0, 1]])
    side = np.array([-f[1], f[0]])
    pc = np.r_[c - side * 0.16, z0 + 0.3]
    plate = NP.mesh(*W._box(pc, (0.006, 0.3, 0.17), Rz), colors=[0.80, 0.64, 0.10], lit=False)  # (its face is in shade)
    t = m.Text("2 m", font="Noto Sans", weight=m.BOLD, color="#111111")
    t.set_fill("#111111", opacity=1).set_stroke(width=0)
    t.scale_to_fit_height(0.11)
    t.rotate(np.pi / 2, axis=m.RIGHT)  # upright, facing -y
    t.rotate(ang + np.pi / 2, axis=m.OUT)  # facing the eye
    t.move_to(pc + np.r_[f, 0] * 0.005)
    return m.Group(stake, plate, t)
