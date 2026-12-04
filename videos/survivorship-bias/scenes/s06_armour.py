"""S06 · Armour the gap (B06.1, from 42.49 s): the camera closes on one survivor and eases round to
its front while the others are left behind and the storm clears; the hook's steel plate flies in,
splits into a cowl ring and a top plate for each engine, which fly wide of the aircraft and then
snap straight onto the engines on "engines". The camera then goes in over the survivor's riddled back, whose torn metal glows hot,
and on to the near engine; on "too few holes" its plates swing open on their hinges to show hardly
a hole under them, beside the glowing body, and slam shut again.

Everything is a function of s, the time since the scene's start. The scene starts on s05_lost's
last frame (`S5.Lost`, whose aircraft run on past their own end) and passes through the approved
still `board/hero_s06.png` (board/lookdev.HeroS06). The transition is the user's choice of
2026-11-26, "Smooth swing". Every aircraft keeps S05's one size (SCALE); the camera does the
moving, so the still's framing is reached from SCALE times its distance.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import common as C  # sets the render profile (before manimgx) and blocks new Gemini requests
import kit.short as ks
import manimgx as m
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

import lookdev as D
import s05_lost as S5  # the storm as S05 leaves it; after editing it, render with --force
import world as W
from kit import layout
from look import LOOK

DEG = C.DEG
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then
SCALE = S5.SCALE

# ── times (s = seconds into the scene; words from build/readthrough.json) ──────────────────
SWING = (0.0, 1.45)  # round to the front
# how far in we are to the one we follow, by second: off fast, so it is big at once
CLOSE = ((-0.05, 0.0), (0.0, 0.0), (0.07, 0.07), (0.24, 0.62), (0.40, 0.90), (0.60, 1.0), (0.70, 1.0))
LEAVE = (0.02, 0.70)  # the others are left behind
CLEARING = (0.10, 1.35)  # the storm clears
SPLIT = 0.31  # "armour": the plate becomes four
CLAMPS = (0.92, 0.97, 1.05, 1.10)  # "engines": top plates, then the cowl rings
GLINT = (1.16, 1.58)  # light runs over the new steel
SEEN = (1.92, 2.62)  # "the survivors show": the torn rims light, nose to tail
LIFT = (2.74, 2.98)  # "too few holes": the near engine's plates swing open
SNAP = 3.44  # "holes": and slam shut

CHOSEN = 19  # the front right of the twenty: clear of the falling one and its fire
PIN = (0.0, 0.4, 0.1)  # HeroS06's pin, in the aircraft's own coordinates
STILL = (67.0, 62.0, 1.07 * 20.0)  # phi, theta, fpu
STILL_DEPTH = 20.0 * SCALE  # the still's camera distance, for an aircraft of this size
STILL_AT = (layout.STAGE_CORE.center + np.array([0.25, -0.35, 0.0]))[:2]
# where the camera looks once it is round: second, the point on the aircraft, how much closer than
# the still, where that point is drawn (reference pixels, None: as the still), phi and theta added
LOOKS = ((0.00, PIN, 1.00, None, 0.0, 0.0),
         (1.45, PIN, 1.03, None, 0.0, 0.3),
         (2.12, (0.0, -0.30, 0.35), 1.95, (470, 860), -14.0, -7.0),  # over the holes in its back
         (2.45, (0.1, -0.12, 0.35), 2.02, (470, 860), -14.0, -5.0),
         (2.96, (1.15, 0.72, 0.30), 2.30, (480, 900), -11.0, 3.0),  # the near engine
         (3.52, (1.15, 0.72, 0.28), 2.42, (480, 900), -10.0, 5.0),
         (3.98, PIN, 1.12, None, 0.0, 7.0))  # back off, to leave with it
# the last leg runs from its key at OFF[0] to REST at OFF[1] (the table's last row only shapes the
# way into 3.52): quick off and long to settle, past this scene's end, so s07_feed takes it over
# moving. REST is as a LOOKS row, but with the screen place in frame units
OFF = (3.52, 4.80)
REST = ((-0.28, 0.32, 0.06), 0.80, (-0.23, 0.42), 2.4, 7.4)
# where each piece is flung, wide of the aircraft, in reference pixels (near engine's top plate and
# cowl ring, then the far one's), and the way its long side turns there, degrees from upright
WIDE = ((150, 1180), (860, 1240), (200, 430), (870, 400))
LIE = (62.0, -48.0, -35.0, 50.0)
FAR = (0.47, 0.55, 0.52, 0.45)  # and how far from the lens, as a part of the aircraft's distance
FLING = 0.24  # s to fly out there
SNAP_ON = 0.18  # s from there straight onto the engine
FASTER = 1.6  # u/s more of the cloud sea passing, once it is clear
MIXES = 24  # steps of reflected light from the storm's to the clear sky's
HINGE = (22.0, -25.0)  # where each near plate is hinged: its outer edge, degrees round the nacelle
OPEN = (104.0, 82.0)  # how far it swings, degrees
GLOWS = (0.25, 0.5, 0.75, 1.0, 1.4)  # the steps of a torn rim's heat (the last: as it catches)


def look_path():
    """s -> (point, closer, screen units, phi added, theta added) from LOOKS, OFF and REST."""
    t = [k[0] for k in LOOKS]
    rows = []
    for _, point, closer, at, dphi, dtheta in LOOKS:
        at = STILL_AT if at is None else layout.to_units(*at)[:2]
        rows.append([*point, closer, *at, dphi, dtheta])
    path = PchipInterpolator(t, np.array(rows, float), axis=0)

    a, b = OFF
    start, end = path(a), np.array([*REST[0], REST[1], *REST[2], *REST[3:]], float)
    speed = path(a, 1)
    speed[3] /= start[3]  # the zoom runs in its logarithm, so it shrinks evenly to the eye
    start[3], end[3] = np.log(start[3]), np.log(end[3])

    def at_(s):
        if s <= a:
            v = path(max(s, t[0]))
        else:
            u = min((s - a) / (b - a), 1.0)
            v = start + (end - start) * (1 - (1 - u) ** 4 * (1 + 4 * u)) + speed * (b - a) * u * (1 - u) ** 4
            v[3] = np.exp(v[3])
        return v[:3], float(v[3]), v[4:6], float(v[6]), float(v[7])

    return at_


LOOK_AT = look_path()
CLOSE_IN = PchipInterpolator(*np.array(CLOSE).T)


def ref_pixels(x, y):
    """Frame units back to the reference pixels of 1080x1920 (layout.to_units, the other way)."""
    x0, y0 = layout.to_units(0, 0)
    x1, y1 = layout.to_units(1080, 1920)
    return 1080 * (x - x0) / (x1 - x0), 1920 * (y - y0) / (y1 - y0)


def mix_hex(a, b, k):
    return "#" + "".join(f"{int(round(v * 255)):02X}" for v in lerp(W.rgb(a), W.rgb(b), k))


class Armour(S5.Lost):
    def __init__(self, scene, t6, t5, t4, t3):
        super().__init__(scene, t5, t4, t3)
        self.t6 = t6
        self.chosen = next(c for c in self.twenty if c.slot == CHOSEN)
        self.build_survivor()
        self.build_armour6()
        self.build_light()

    # ── building ────────────────────────────────────────────────────────────────────────
    def build_survivor(self):
        """The hook's holes (on the body, few on the engines), coming up as we near. Where two of
        its marks would run together here, one is left out and the rest drawn a little larger."""
        engines = set(W.hit_points()["engines"])
        points = []
        for p in D.hook_holes():
            if p in engines or all(math.dist(p[:2], q[:2]) > 0.17 for q in points):
                points.append(p)
        self.hole_levels = []
        for k in range(1, 5):
            g = W.hits(points, r=0.052, opacity=k / 4)
            g.scale(SCALE, about_point=m.ORIGIN)
            self.hole_levels.append(C.Rig(g))
        self.rims = []
        for p in sorted((p for p in points if p not in engines), key=lambda p: -p[1]):  # nose to tail
            torn = W.hits([p], r=0.052).submobjects[2]  # that hole's own petals: their roots are its lip
            lip = np.array(torn.points, float)[22:44]
            levels = []
            for k in GLOWS:
                g = self.hot_rim(np.array(p, float), lip, k)
                g.scale(SCALE, about_point=m.ORIGIN)
                levels.append(C.Rig(g))
            self.rims.append(dict(levels=levels, y=p[1]))

    @staticmethod
    def hot_rim(p, lip, k):
        """One hole's torn edge, hot: a thin gold line hugging the lip, its heat fading in into the
        dark of the hole and out as a soft light on the metal and paint around it."""
        n = W._normal(p[0], p[1])
        centre = lip.mean(0)
        out = lip - centre
        long = np.linalg.norm(out, axis=1, keepdims=True)
        round_ = out / long * long.mean()  # the light spreads evenly, whatever the tear does
        hot = clip((k - 1) / 0.4)
        strength = min(k, 1.0)
        sides = len(lip)
        # (distance in lips, how far it follows the tear, colour, opacity)
        stops = ((0.62, 1.0, "#8A2000", 0.0), (0.88, 1.0, "#E8560A", 0.70), (1.02, 1.0, "#FFD45A", 1.0),
                 (1.17, 1.0, "#FFB21F", 1.0), (1.38, 0.7, "#FF8A0C", 0.52), (1.85, 0.2, "#FF8208", 0.24),
                 (2.8, 0.0, "#FF7A06", 0.0))
        spill = 1 + 0.25 * hot
        verts, cols, tris = [], [], []
        for r, follow, colour, opacity in stops:
            r_ = r * (spill if r > 1.3 else 1.0)
            verts.append(centre + n * 0.018 + r_ * (follow * out + (1 - follow) * round_))
            tone = lerp(W.rgb(colour), W.rgb("#FFF6C8"), 0.6 * hot if opacity > 0.6 else 0.0)
            cols.append(np.tile(np.r_[tone, opacity * strength], (sides, 1)))
        for j in range(len(stops) - 1):
            for i in range(sides):
                q, w = j * sides + i, j * sides + (i + 1) % sides
                tris += [[q, w, w + sides], [q, w + sides, q + sides]]
        return m.MeshMobject(np.vstack(verts) + n * 0.004, np.array(tris), vertex_colors=np.vstack(cols))

    def build_armour6(self):
        """The still's sleeves, and the hook's plate they come from."""
        self.pieces = []
        worn = self.worn_steel()
        for side, top_at, ring_at in ((1, CLAMPS[0], CLAMPS[2]), (-1, CLAMPS[1], CLAMPS[3])):
            x = side * W.ENG_X
            for y0, y1, a0, a1, gap, thick, at_, lift in ((0.22, 0.76, 22, 158, 0.012, 0.048, top_at, 0.20),
                                                          (0.80, 1.27, -25, 205, 0.010, 0.050, ring_at, 0.10)):
                g = W.sleeve(y0, y1, W.nacelle_profile, x0=x, a0=a0, a1=a1, gap=gap, thick=thick)
                self.wear(g, worn)
                kind = len(self.pieces) % 2
                # the hinge: three knuckles along the line the plate swings about
                rx_, rz_, zc = W.nacelle_profile((y0 + y1) / 2)
                h = math.radians(HINGE[kind])
                h = math.pi / 2 - side * (math.pi / 2 - h)
                hinge = np.array([x + (rx_ + gap + 0.5 * thick) * math.cos(h), 0.0,
                                  zc + (rz_ + gap + 0.5 * thick) * math.sin(h)])
                knuckles = [W._tube_mesh(np.array([hinge + [0, lerp(y0, y1, u), 0], hinge + [0, lerp(y0, y1, u + 0.16), 0]]),
                                         0.040, sides=10) for u in (0.04, 0.42, 0.80)]
                g.add(W.solid(knuckles, "#5A5F62", metallic=0.75, roughness=0.40))
                g.scale(SCALE, about_point=m.ORIGIN)
                self.pieces.append(dict(rig=C.Rig(g), side=side, y=(y0, y1), at=at_, kind=kind, hinge=hinge * SCALE,
                                        c=np.array([x, (y0 + y1) / 2, W.ENG_Z + lift]) * SCALE))
        plate = W.sleeve(-1.0, 0.2, W.fuselage_profile, a0=22, a1=150, gap=0.025, thick=0.075)
        self.wear(plate, worn)
        rim = []  # its edges rubbed to bare metal, to take the sun
        for ys, angles in ((np.full(40, -1.0), np.linspace(22, 150, 40)), (np.full(40, 0.2), np.linspace(22, 150, 40)),
                           (np.linspace(-1.0, 0.2, 20), np.full(20, 22.0)), (np.linspace(-1.0, 0.2, 20), np.full(20, 150.0))):
            rim.append(W._tube_mesh(np.array([self.plate_skin(y, a) for y, a in zip(ys, angles)]), 0.022))
        plate.add(W.solid(rim, "#C9C4B4", metallic=0.85, roughness=0.30))
        lo, hi = plate.get_critical_point(m.DL + m.IN), plate.get_critical_point(m.UR + m.OUT)
        self.plate_mid = (lo + hi) / 2 * SCALE * 1.28
        plate.scale(SCALE * 1.28, about_point=m.ORIGIN)
        self.hook_plate = C.Rig(plate)
        self.arm_layer = C.Layer()
        self.arm_lamps = C.Layer()
        self.scene.add(self.arm_layer.group, self.arm_lamps.group)
        self.arm_lamp = m.PointLight([0, 0, 0], color="#FFDDAA", intensity=1.0, radius=2.4)
        self.glint_tex = W.glow_texture("#FFFFFF", 0.95)
        self.clamp_tex = self.flash_hard()
        self.spark_tex = D.streak_texture()
        self.hot_tex = W.glow_texture("#FFB24A", 0.95)
        rng = np.random.default_rng([W.SEED, 602])
        for p in self.pieces:  # sparks off the seam where a plate meets the skin
            p["sparks"] = [(float(rng.uniform(-10, 190)), int(rng.integers(2)), rng.normal(0, 0.5, 3),
                            float(rng.uniform(1.1, 3.4)), float(rng.uniform(0.16, 0.40))) for _ in range(22)]

    @staticmethod
    def plate_skin(y, angle, extra=0.100):
        """A point on the hook plate's outer face, before it is scaled."""
        rx_, rz_, zc = W.fuselage_profile(y)
        a = math.radians(angle)
        return np.array([(rx_ + extra) * math.cos(a), y, zc + (rz_ + extra) * math.sin(a)])

    @staticmethod
    def wear(sleeve, tex):
        """The worn steel, and open ends: `W.sleeve` closes its ends with a fan from the middle,
        which fills the bend and makes a plate off the skin look like a can. Cap the thickness only."""
        body = sleeve.submobjects[0]
        body.paint = body.paint.but(texture=tex)
        tris = np.array(body.triangles)
        ring, rings = 80, 20  # W.sleeve: 40 angles outside, 40 back inside, at 20 stations
        assert len(body.points) == ring * rings + 2
        fans = tris >= ring * rings
        new = [tris[~fans.any(1)]]
        for end, centre in ((0, ring * rings), (rings - 1, ring * rings + 1)):
            t = next(t for t in tris if centre in t)
            i = list(t).index(centre)
            forward = (t[(i + 2) % 3] - t[(i + 1) % 3]) % ring == 1
            base = end * ring
            strip = []
            for j in range(39):
                o0, o1, i0, i1 = base + j, base + j + 1, base + 79 - j, base + 78 - j
                strip += [[o0, o1, i1], [o0, i1, i0]] if forward else [[o1, o0, i1], [i1, o0, i0]]
            new.append(np.array(strip))
        body.triangles = np.vstack(new)

    @staticmethod
    def worn_steel():
        """The hook's armour steel after hard use: more contrast, long bright scratches, soot, and
        edges chipped back to bare metal."""
        n = 512
        a = W.steel_plate_texture().astype(float)[..., :3] / 255
        a = np.clip((a - a.mean((0, 1))) * 1.35 + a.mean((0, 1)), 0, 1)
        yy, xx = np.mgrid[0:1:n * 1j, 0:1:n * 1j]
        soot = np.clip((W.fbm(n, n, 128, 611) - 0.56) * 4.0, 0, 1)[..., None]
        a = a * (1 - 0.55 * soot) + W.rgb("#2A241D") * 0.55 * soot
        rust = np.clip((W.fbm(n, n, 64, 617) - 0.62) * 4.5, 0, 1)[..., None]
        a = a * (1 - 0.5 * rust) + W.rgb("#8A5C38") * 0.5 * rust
        edge = np.minimum.reduce([xx, 1 - xx, yy, 1 - yy])
        chip = np.clip((0.055 + 0.16 * (W.fbm(n, n, 24, 623) - 0.55) - edge) / 0.012, 0, 1)[..., None]
        a = a * (1 - chip) + W.rgb("#D8D6CC") * chip
        im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
        over = Image.new("RGBA", im.size)
        d = ImageDraw.Draw(over)
        rng = np.random.default_rng([W.SEED, 629])
        for _ in range(46):
            x, y = rng.uniform(0, n, 2)
            ang, long = rng.normal(-0.6, 0.30), rng.uniform(50, 230)
            end = (x + long * math.cos(ang), y + long * math.sin(ang))
            d.line([(x, y + 3), (end[0], end[1] + 3)], fill=(24, 20, 16, 120), width=3)
            d.line([(x, y), end], fill=(232, 230, 220, int(rng.uniform(110, 215))), width=int(rng.integers(2, 4)))
        return W.frozen(np.asarray(Image.alpha_composite(im, over)).copy())

    @staticmethod
    def flash_hard():
        """Steel on steel: a white glint with a few thin uneven spikes, not a ball of fire."""
        yy, xx = np.mgrid[-1:1:128j, -1:1:128j]
        r, ang = np.hypot(xx, yy), np.arctan2(yy, xx)
        hot = np.clip((0.22 - r) / 0.10, 0, 1)
        spikes = sum(long * np.exp(-((np.angle(np.exp(1j * (ang - at))) * np.maximum(r, 0.05)) / 0.028) ** 2)
                     * np.clip(1 - r / long, 0, 1) ** 0.7
                     for at, long in ((0.15, 1.0), (1.35, 0.62), (2.25, 0.85), (3.35, 0.95), (4.30, 0.60), (5.30, 0.80)))
        halo = np.clip(1 - r / 0.6, 0, 1) ** 1.6 * 0.7
        a = np.clip(hot + spikes + halo, 0, 1)
        warm = np.clip((r - 0.18) / 0.45, 0, 1)[..., None]
        col = np.array([255, 254, 248.0]) * (1 - warm) + np.array([255, 206, 120.0]) * warm
        return W.frozen(np.dstack([col, a * 255]).astype(np.uint8))

    def build_light(self):
        """The reflected light, mixed in steps from the storm's panorama to the clear sky's."""
        a = Path(W.sky_hdr("storm")).read_bytes()
        b = Path(W.sky_hdr("clear")).read_bytes()
        head = a.index(b"+X") + a[a.index(b"+X"):].index(b"\n") + 1
        pa, pb = (np.frombuffer(x[head:], np.uint8).reshape(-1, 4).astype(float) for x in (a, b))
        linear = lambda p: p[:, :3] * (2.0 ** (p[:, 3:] - 136))
        la, lb = linear(pa), linear(pb)
        self.clear_envs = []
        for k in range(MIXES + 1):
            img = la * (1 - k / MIXES) + lb * (k / MIXES)
            e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
            rgbe = np.c_[np.clip(img / (2.0**e)[:, None] * 256, 0, 255), e + 128].astype(np.uint8)
            f = C.BUILD / f"env_s06_{k:02d}.hdr"
            f.write_bytes(a[:head] + rgbe.tobytes())
            self.clear_envs.append(m.EnvironmentLight(str(f), intensity=float(lerp(0.42, 0.38, k / MIXES))))

    # ── the survivor and the camera ─────────────────────────────────────────────────────
    def in_storm(self, s5, craft):
        """(px, py, d, R) of one of the twenty as S05's camera has it at its time s5."""
        px, py, d, R = self.twenty_pose(s5, craft)
        if craft.slot == S5.THE_ONE:
            return self.falling(s5, px, py, d, R)
        py, d = self.fly_on(s5, py, d)
        return px, py, d, R

    def survivor(self, s, s5):
        """The one we follow: it levels out, and shudders as each plate lands on it."""
        px, py, d, R = self.in_storm(s5, self.chosen)
        at = S5.place_at(s5, px, py, d)
        level = C.ry(2.2 * math.sin(2.1 * s) + C.ring_down(s, SNAP, 3.6, 7.0, 0.09)
                     + sum(C.ring_down(s, t, 2.4 * (-1) ** k, 8.0, 0.07) for k, t in enumerate(CLAMPS)))
        turn = Slerp([0, 1], Rotation.from_matrix([R, level]))(ramp(s, 0.10, 1.15)).as_matrix()
        return affine(turn, at), (px, py, d)

    def camera6(self, s, s5, M, where):
        """From S05's camera to the still's, about the aircraft's pin: in, round and down; then
        along the aircraft as LOOKS has it."""
        phi0, theta0, fpu0, eye0 = S5.storm_camera(s5)
        r0, u0, f0 = W.cam_basis(phi0, theta0)
        point, closer, seen_at, dphi, dtheta = LOOK_AT(s)
        target = M[:, :3] @ (point * SCALE) + M[:, 3]
        rel = target - eye0
        depth0 = float(rel @ f0)
        at0 = np.array([fpu0 * float(rel @ r0) / depth0, fpu0 * float(rel @ u0) / depth0])
        e, near = ramp(s, *SWING), float(CLOSE_IN(min(max(s, 0.0), CLOSE[-1][0])))
        phi = float(lerp(phi0, STILL[0] + dphi, e))
        theta = float(lerp(theta0, STILL[1] + dtheta, e))
        depth = depth0 * (STILL_DEPTH / depth0) ** near
        fpu = fpu0 * (STILL[2] * closer / fpu0) ** near
        at = lerp(at0, seen_at, near)
        for k, t in enumerate((*CLAMPS, SNAP)):
            at = at + C.ring_down(s, t, 0.09 if t == SNAP else 0.045, 11.0, 0.05) * np.array([(-1) ** k * 0.5, 1.0])
        right, up, fwd = W.cam_basis(phi, theta)
        eye = target - fwd * depth - (right * at[0] + up * at[1]) * depth / fpu
        return phi, theta, fpu, eye, depth, at

    # ── the sky and the light ───────────────────────────────────────────────────────────
    def clearing_sky(self, s, s5, phi, theta, fpu, focal):
        """One cloud sea all the way, its weather and light running from the storm's to the clear
        sky's while the view turns; the sun comes round from the right to the upper left."""
        k = ramp(s, *CLEARING)
        (a, va), (b, vb) = W.SKIES["storm"], W.SKIES["clear"]
        num = lambda name: round(float(lerp(getattr(a, name), getattr(b, name), k)), 4)
        pair = lambda name: (mix_hex(getattr(a, name)[0], getattr(b, name)[0], k),
                             round(float(lerp(getattr(a, name)[1], getattr(b, name)[1], k)), 4))
        heading = va["heading"] - 0.55 * (theta - S5.STILL_CAM[1])
        start = va["heading"] - 0.55 * (S5.storm_pose(self.t6 - self.t5)[1] - S5.STILL_CAM[1])
        sun = heading + float(lerp(a.sun_az - start, b.sun_az - vb["heading"], k))
        sky = W.C.replace(a, **{n: num(n) for n in ("cover", "top", "thick", "shape", "detail", "weather", "haze",
                                                    "sun_el", "glow", "disc", "exposure")},
                          **{n: mix_hex(getattr(a, n), getattr(b, n), k) for n in ("zenith", "middle", "horizon", "sea")},
                          **{n: pair(n) for n in ("sun", "ambient", "shadow")}, sun_az=round(sun, 3))
        pitch = lerp(va["pitch"] + 0.5 * (S5.STILL_CAM[0] - phi), vb["pitch"] + 0.5 * (STILL[0] - phi), k)
        along = np.radians(va["heading"] + S5.STILL_CAM[1] + 90)
        d = C.DRIFT * (s5 - S5.SETTLED) + FASTER * max(s - 1.0, 0.0) * ramp(s, 1.0, 1.8)  # low over the sea: it runs
        drift = np.array([d * np.sin(along), d * np.cos(along)])
        # the billows change size about the camera, not about the sea's origin (they would boil)
        xy = (np.array(va["pos"][:2]) + drift) * sky.shape / a.shape - drift
        view = dict(pitch=round(float(pitch), 3), heading=round(float(heading), 3),
                    pos=(round(float(xy[0]), 4), round(float(xy[1]), 4), round(float(lerp(va["pos"][2], vb["pos"][2], k)), 4)))
        self.paint_card(self.cached_sky(sky, view, (round(float(drift[0]), 4), round(float(drift[1]), 4))))
        self.place_card(phi, theta, fpu / focal, focal, 90.0)
        self.card_layer.show([self.card])

    def clearing_light(self, s, theta):
        k = ramp(s, *CLEARING)
        right, _, fwd = W.cam_basis(90, theta)
        ahead = S5.unit(fwd)
        warm = mix_hex(W.SKIES["storm"][0].sun[0], W.SKIES["clear"][0].sun[0], k)
        # the key goes round behind us to the other side, so the aircraft is never flat black
        turning = math.sin(math.pi * k)  # mid-turn the suns pass in front and behind: held down, no glare
        # the key drops a little before we back off, or the windscreen's flat top mirrors it into
        # the lens just short of the cut: one frame of white bloom
        low = 4.0 * ramp(s, 3.0, 3.6)
        for lamp, az, el, power in ((self.key, lerp(108, 252, k), 30 - low, lerp(1.7, 1.75, k) * (1 - 0.40 * turning)),
                                    (self.edge, lerp(40, -40, k), 14, lerp(1.87, 1.5, k) * (1 - 0.80 * turning)),
                                    (self.fill, lerp(-40, 40, k), -55, 0.3)):
            a, e = np.radians(float(az)), np.radians(el)
            lamp.move_to((right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8)
            lamp.intensity = float(power)
        self.key.light_color = m.ManimColor(warm)
        self.edge.light_color = m.ManimColor(warm)
        self.key.shadows = s >= CLAMPS[0]  # once we are alone (under the first flash): one map, one aircraft
        self.gap_suns.show([self.key, self.edge, self.fill])
        self.env.show([self.clear_envs[int(round(k * MIXES))]])
        self.gap_lamps.show([])

    # ── the others ──────────────────────────────────────────────────────────────────────
    def left_behind(self, s, s5, mine, M_mine, fpu, eye, right, up, fwd, planes, fx):
        """The other nineteen: from where S05 has them they slide outward and away behind."""
        a = ramp(s, *LEAVE)
        if a >= 0.999:
            self.lost_lamps.show([])
            return
        lamps = []
        rel = M_mine[:, 3] - eye  # the one we follow, as we see it now: the others keep station on it
        depth = float(rel @ fwd)
        cx, cy = ref_pixels(fpu * float(rel @ right) / depth, fpu * float(rel @ up) / depth)
        mx, my, md = mine
        others = [(c, *self.in_storm(s5, c)) for c in self.twenty if c is not self.chosen]
        for k in range(3):
            M5, (px, py, d) = self.five_pose(s5, k)
            others.append((self.five[k], px, py, d, M5[:, :3]))
        for craft, px, py, d, R in others:
            qx, qy = cx + (px - mx) * (1 + 7 * a), cy + (py - my) * (1 + 7 * a)
            if not (-300 < qx < 1380 and -300 < qy < 2220):
                continue
            far = min(depth * (S5.STORM_FD + d) / (S5.STORM_FD + md) * (1 + 5 * a), depth + 80.0)
            x, y = layout.to_units(qx, qy)
            M = affine(R, eye + fwd * far + (right * x + up * y) * far / fpu)
            planes += craft.show(s5, M, hit=True)
            if craft in self.five:
                rig, _ = self.kept_holes[self.five.index(craft)]
                rig.place(M)
                planes.append(rig.mob)
            elif craft.slot == S5.THE_ONE:
                craft.side = 1
                start = self.burning(s5, S5.DROP, M, craft, 1, right, up, fwd, fx, 90, reach=1.5)
                if start is not None:
                    self.fires[0].move_to(start + np.array([0.0, -0.45, 0.5]))
                    self.fires[0].intensity = float(0.55 * (1 - a))
                    lamps.append(self.fires[0])
        self.lost_lamps.show(lamps)

    # ── the armour ──────────────────────────────────────────────────────────────────────
    def plate_at(self, s, s5):
        """The hook's plate: in from the upper right, rocking, its worn face to us, to hang over
        the aircraft."""
        M, where = self.survivor(s, s5)
        phi, theta, fpu, eye, depth, at = self.camera6(s, s5, M, where)
        right, up, fwd = W.cam_basis(phi, theta)
        u = ramp(s, 0.0, SPLIT, "out3")
        cx, cy = ref_pixels(*at)
        px, py = lerp(1530, cx + 40, u), lerp(300, cy - 270, u)
        far = depth * float(lerp(0.20, 0.36, u))  # past the lens, big, then down to the aircraft
        x, y = layout.to_units(px, py)
        pos = eye + fwd * far + (right * x + up * y) * far / fpu
        w = 1 - u
        lie = math.radians(52 + 55 * w)  # its long side from upright
        along = up * math.cos(lie) + right * math.sin(lie)
        face = -fwd
        R = np.column_stack([np.cross(along, face), along, face])  # the outer face (its own +z) to us
        for axis, angle in ((up, 24 + 38 * w), (right, -20 - 22 * w)):  # rocking, never end on
            R = Rotation.from_rotvec(axis * math.radians(angle)).as_matrix() @ R
        return pos, R

    def before_lens(self, view, px, py, far):
        """The point drawn at reference pixel (px, py), `far` of the way to the aircraft."""
        phi, theta, fpu, eye, depth, at = view
        right, up, fwd = W.cam_basis(phi, theta)
        x, y = layout.to_units(px, py)
        d = depth * far
        return eye + fwd * d + (right * x + up * y) * d / fpu

    def flung(self, n, s, s5, view):
        """A piece flying free, wide of the aircraft, its face to us: turn and middle, in the world."""
        right, up, fwd = W.cam_basis(view[0], view[1])
        then_ = s5 - (s - SPLIT)
        M, _ = self.survivor(SPLIT, then_)
        cx, cy = ref_pixels(*self.camera6(SPLIT, then_, M, None)[5])
        x0, y0 = cx + 40, cy - 270  # where the plate broke
        out = ramp(s, SPLIT, SPLIT + FLING, "out3")
        t = max(s - SPLIT, 0.0)
        wx, wy = WIDE[n]
        # flung out, then circling the aircraft: never still while it is off the skin
        hx, hy = (wx - 515) / 360, (wy - 850) / 450
        turn = math.radians(-14 * t)
        gx = 515 + 360 * (hx * math.cos(turn) - hy * math.sin(turn))
        gy = 850 + 450 * (hx * math.sin(turn) + hy * math.cos(turn))
        px, py = float(lerp(x0, gx, out)), float(lerp(y0, gy, out))
        pos = self.before_lens(view, px, py, float(lerp(0.36, FAR[n], out)))
        lie = math.radians(float(lerp(52, LIE[n], out)) + (-1) ** n * 150 * t)
        along = up * math.cos(lie) + right * math.sin(lie)
        face = -fwd
        R = np.column_stack([np.cross(along, face), along, face])
        rock = float(lerp(24, 14 * (-1) ** n, out)) + 30 * out * math.sin(11 * t + 1.9 * n)
        nod = -20 + 24 * out * math.sin(8 * t + 1.3 * n)
        for axis, angle in ((up, rock), (right, nod)):
            R = Rotation.from_rotvec(axis * math.radians(angle)).as_matrix() @ R
        return R, pos

    def armour_now(self, s, s5, M, view, right, up, fwd, fx):
        shown = []
        lamps = []
        if s < SPLIT:
            pos, R = self.plate_at(s, s5)
            place = np.column_stack([R, pos - R @ self.plate_mid])
            self.hook_plate.place(place)
            shown.append(self.hook_plate.mob)
            self.arm_lamp.move_to(pos - fwd * 0.55 + up * 0.45 - right * 0.35)
            self.arm_lamp.intensity = float(1.3 * ramp(s, 0.0, 0.08))
            lamps.append(self.arm_lamp)
            u = (s - 0.04) / 0.25  # the sun runs along its rim as it turns
            if 0 < u < 1:
                edge = self.plate_skin(float(lerp(-1.0, 0.2, u)), 150.0, 0.13) * SCALE * 1.28
                edge = place[:, :3] @ edge + place[:, 3]
                fx.append(self.cards.face(self.clamp_tex, edge - fwd * 0.12, *(2 * [0.24 * math.sin(math.pi * u) + 0.004]),
                                          right, up))
        else:
            dim = 1 - ramp(s, SPLIT, SPLIT + 0.3)  # the lamp on the plate dies away as it parts
            if dim > 0:
                self.arm_lamp.intensity = float(1.3 * dim)
                lamps.append(self.arm_lamp)
            for n, p in enumerate(self.pieces):
                side, c, land, kind = p["side"], p["c"], p["at"], p["kind"]
                on = clip((s - land + SNAP_ON) / SNAP_ON)  # the dive from out there onto the engine
                T = M
                if on < 1:
                    R, pos = self.flung(n, s, s5, view)
                    if on > 0:  # it comes in from outside the skin, faster all the way
                        v = on**1.7
                        over = M[:, :3] @ (c + np.array([side * 0.30, 0.0, 0.70]) * SCALE) + M[:, 3]
                        seat = M[:, :3] @ c + M[:, 3]
                        pos = pos * (1 - v) ** 2 + over * 2 * v * (1 - v) + seat * v**2
                        turn = Slerp([0, 1], Rotation.from_matrix([R, M[:, :3]]))
                        R = turn(ramp(on, 0.0, 0.8)).as_matrix()
                    T = np.column_stack([R, pos - R @ c])
                if side > 0:  # swung open on its hinge, to bare the engine
                    late = 0.05 * (1 - kind)
                    opened = ramp(s, LIFT[0] + late, LIFT[1] + late, "back") * (1 - ramp(s, SNAP - 0.12, SNAP, "in3"))
                    if on >= 1:
                        T = then(affine(C.ry(OPEN[kind] * opened), about=p["hinge"]), M)
                elif on >= 1:
                    tight = math.sin(math.pi * clip((s - SNAP + 0.05) / 0.2))
                    T = then(affine(shift=(0.0, 0.0, 0.05 * SCALE * max(tight, 0.0))), M)
                p["rig"].place(T)
                shown.append(p["rig"].mob)
        self.arm_layer.show(shown)
        self.arm_lamps.show(lamps)
        self.clamp_fx(s, s5, M, view, right, up, fwd, fx)

    def skin_point(self, p, angle, y, lift=0.09):
        """A point on a sleeve, in the aircraft's own coordinates."""
        rx_, rz_, zc = W.nacelle_profile(y)
        a = math.radians(angle)
        return np.array([p["side"] * W.ENG_X + (rx_ + lift) * math.cos(a), y, zc + (rz_ + lift) * math.sin(a)]) * SCALE

    def clamp_fx(self, s, s5, M, view, right, up, fwd, fx):
        world = lambda q: M[:, :3] @ q + M[:, 3]
        face = lambda tex, c, half: fx.append(self.cards.face(tex, c - fwd * 0.22, half, half, right, up))
        for n, p in enumerate(self.pieces):
            mid = sum(p["y"]) / 2
            for hit, hard in ((p["at"], 1.0), (SNAP, 1.1)):
                if hit == SNAP and p["side"] < 0:
                    continue
                d = s - hit
                if not 0 <= d < 0.42:
                    continue
                if d < 0.18:
                    face(self.clamp_tex, world(self.skin_point(p, 142 if hit == SNAP else 90, mid, 0.16)),
                         (0.22 if hit == SNAP else 0.40) * (1 - d / 0.18) + 0.01)
                if hit != SNAP and d < 0.22:  # the seam glows where steel met skin (not close up: it reads as fire)
                    for angle in range(15, 180, 30):
                        face(self.hot_tex, world(self.skin_point(p, angle, p["y"][1], 0.07)),
                             0.050 * (1 - d / 0.22) + 0.004)
                for angle, end, jitter, speed, life in p["sparks"]:
                    if d >= life:
                        continue
                    y = p["y"][end]
                    if hit == SNAP:
                        angle = 142 + 0.30 * (angle - 90)
                    root = self.skin_point(p, angle, y, 0.07)
                    out = root - np.array([p["side"] * W.ENG_X, y, W.ENG_Z]) * SCALE
                    way = (S5.unit(out) + 0.45 * jitter + np.array([0.0, (-0.5, 0.5)[end], 0.0])) * speed * hard * SCALE
                    fly = lambda t, root=root, way=way: world(root + way * (t - 0.9 * t * t)
                                                              + np.array([0.0, 0.0, -4.2 * SCALE * t * t]))
                    a, b = fly(max(d - 0.05, 0.0)), fly(d + 0.006)
                    left = 1 - d / life
                    thin = 0.6 if hit == SNAP else 1.0  # the camera is twice as close there
                    fx.append(self.cards.strip(self.spark_tex, a - fwd * 0.12, b - fwd * 0.12,
                                               thin * (0.050 * left + 0.008), fwd))
                    face(self.hot_tex, b, thin * (0.022 * left + 0.002))
            # light running back to front over the steel as it lands
            u = (s - GLINT[0] - 0.07 * (n % 2)) / (GLINT[1] - GLINT[0] - 0.07)
            if 0 < u < 1:
                y = lerp(p["y"][0], p["y"][1], u)
                angle = 90 - p["side"] * 30 * math.cos(math.pi * u)
                face(self.glint_tex, world(self.skin_point(p, angle, float(y))), 0.26 * SCALE * math.sin(math.pi * u) + 0.004)

    def seen_now(self, s, M, planes):
        """"The survivors show": the torn metal of one hole after another catches and glows, nose
        to tail, and stays hot beside the bared engine until the plates slam on it."""
        ys = [h["y"] for h in self.rims]
        cool = 1 - ramp(s, SNAP - 0.02, SNAP + 0.22)
        for h in self.rims:
            born = SEEN[0] + (SEEN[1] - SEEN[0]) * (max(ys) - h["y"]) / (max(ys) - min(ys))
            u = s - born
            if u <= 0:
                continue
            k = ramp(u, 0.0, 0.12) * cool * (1 + 0.45 * math.sin(math.pi * clip(u / 0.30))
                                             + 0.07 * math.sin(11 * s + 5 * h["y"]))
            if k < 0.12:
                continue
            rig = h["levels"][min(range(len(GLOWS)), key=lambda i: abs(GLOWS[i] - k))]
            rig.place(M)
            planes.append(rig.mob)

    # ── one instant ─────────────────────────────────────────────────────────────────────
    def at(self, t):
        s = t - self.t6
        s5 = t - self.t5
        s4 = t - self.t4
        M, where = self.survivor(s, s5)
        phi, theta, fpu, eye, depth, at = self.camera6(s, s5, M, where)
        self.aim(phi, theta, fpu, eye, depth)
        right, up, fwd = W.cam_basis(phi, theta)
        self.hero_present(False)
        for layer in (self.field_layer, self.gear_layer, self.hero_shade_layer, self.gap_set, self.gap_holes, self.gap_skin,
                      self.gap_rain, self.gap_bar, self.gap_rack, self.gap_rounds, self.gap_fx, self.lost_door,
                      self.lost_ghosts, self.lost_far, self.cloud.layer):
            layer.show([])
        self.clearing_light(s, theta)
        self.clearing_sky(s, s5, phi, theta, fpu, depth)
        self.cards.start()
        planes, fx = list(self.chosen.show(s5, M)), []
        shrink = float(lerp(1.0, 0.24, ramp(s, 0.05, 0.55)))  # S05's big mark becomes one hole of many
        if s < 0.55:
            self.chosen.hole.place(then(affine(np.eye(3) * shrink, about=self.chosen.point), M))
            planes.append(self.chosen.hole.mob)
        level = int(math.ceil(4 * ramp(s, 0.18, 0.62)))
        if level:
            rig = self.hole_levels[level - 1]
            rig.place(M)
            planes.append(rig.mob)
        self.left_behind(s, s5, where, M, fpu, eye, right, up, fwd, planes, fx)
        self.armour_now(s, s5, M, (phi, theta, fpu, eye, depth, at), right, up, fwd, fx)
        self.seen_now(s, M, planes)
        self.lost_planes.show(planes)
        self.lost_fx.show(fx)
        self.leaving_words(s, s5, s4)

    def leaving_words(self, s, s5, s4):
        """S05's last number lifts away."""
        k = ramp(s, 0.0, 0.32, "in3")
        if k >= 1:
            self.hud.show([])
            return
        self.words_now(s5, s4)
        for mob in self.hud.shown:
            mob.shift(m.UP * 1.2 * k)
            self.fade(mob, 1 - k)


class S06Armour(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        s2 = self.load_state("S02Catch")
        s3 = self.load_state("S03Example")
        s4 = self.load_state("S04Gap")
        st = self.load_state("S05Lost")
        t0 = st["t_end"]
        C.drive(self, Armour(self, t0, s4["t_end"], s3["t_end"], s2["t_end"]), t0, st["carry"])
        self.beat("B06.1")
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1
        end = t0 + self.time
        self.save_state(t_end=end, carry=t0 + frames / fps - end)
