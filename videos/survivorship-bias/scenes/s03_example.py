"""S03 · The example (B03.1-B03.3, 10.44-19.73 s): the camera dives onto the holed survivor, which
is picked up and set down as a model on Wald's desk (memo, pencil, three rounds); it lifts off,
the desk slides away, and Wald's example is counted out on the airfield: 400 planes, all take off,
359 land again, and the 41 that do not leave their painted, empty places.

One aircraft all the way: the hero keeps its true size, and the desk is built around it (the
approved still's desk, `lookdev.HeroWald`, is 1/0.55 bigger here, which is the same picture).
Everything is a function of s, the time since the scene's start (10.44 s of the video).

It starts on s02_catch's last frame (`S2.fleet`, `S2.HOME`) and ends on the S03 still's field,
seen PUSH units further on: the static set, `Example.back` at rest, `Example.bay` fully painted,
and the hero at HOME. S04 starts there.
"""

import math
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import common as C  # sets the render profile (before manimgx) and blocks new Gemini requests
import kit.short as ks
import manimgx as m
import numpy as np

import airfield as F
import lookdev as D
import s02_catch as S2  # the set, the hero's place; after editing it, render with --force
import world as W
from kit import layout, three
from look import LOOK

DEG = C.DEG
Q = C.Q
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then

HOME = S2.HOME
YAW0 = float(np.degrees(F.YAW))  # the hero's heading on the apron
Z = W.GROUND

# ── the desk: the still's, K times bigger so that the hero stays its true size ────────────
K = 1 / 0.55
RISE = 3.5  # its top above the apron: clear of every parked aircraft's tail
ZD = Z + RISE
MODEL = np.array([1.90, 2.60])  # where the hero stands on the desk
MEMO = np.array([-0.55, -0.90, -0.22])
O = np.array([HOME[0], HOME[1]]) - K * MODEL  # the desk point (0, 0)
OFF_FRAME = 8.2  # frame units from the middle: just past the top or bottom
DESK_ZOOM = 0.97 / K
DESK_FD = 20.0 * K
DESK_PIN = (C.CORE + np.array([0.08, 0.05, 0]))[:2]

# ── times (s = seconds into the scene; words from build/readthrough.json) ─────────────────
IN_A, IN_B = 0.60, 1.24  # the desk's near edge comes down the frame, from the far side
OUT_A, OUT_B = 3.98, 4.50  # and goes back up it
WAVE, WAVE_STEP, BINS = 4.55, 0.055, 12  # "400": the count sweeps the field, left to right
SWAP_ROWS = 5.44  # same aircraft, grouped by rows from here
FLY = 5.98
TAKEOFF = 5.66  # the front row leaves the ground: it is well up on "fly"
CLIMBING = 0.75  # an aircraft's way up
LAND = 6.79  # "359": rows come down, front first
LANDING = 0.6  # a row's way down
LAND_STEP = 0.026
GONE = 8.46  # "41": the lost ones leave, the big one in front first
LEAVING = 0.72  # its way out of the frame
BAYS = 8.58
PUSH = 2.0  # how far the camera creeps forward over the last 4 s, in units
SHADE_H = 14.0  # the height at which a shadow is at its faintest
CLIMB = 7.0  # degrees the camera tips up after the fleet, to set its front against the sky
NOSE = np.array([math.sin(-F.YAW), math.cos(F.YAW)])  # the way the parked noses point, (x, y)
STILL = dict(delay=0.0, land=0.0, dx=0.0, dy=0.0, dh=0.0)
# the front row keeps a loose vee: its outer two lower and drawn in, the middle one above them
HERO_JIT = dict(STILL, dx=0.8, dh=-1.0)
WING_JIT = dict(STILL, delay=0.03, dx=-0.8, dh=-1.0)
ONE_JIT = dict(STILL, dy=2.0, dh=1.5)  # the one in front that does not come back


def at_desk(p):
    """A point given in the still's desk coordinates (its top at z = -0.3), in the world."""
    p = np.asarray(p, float)
    return np.array([O[0] + K * p[0], O[1] + K * p[1], ZD + K * (p[2] + 0.3)])


def into_world(mob):
    return mob.scale(K, about_point=m.ORIGIN).shift([O[0], O[1], ZD + 0.3 * K])


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def flat(x0, y0, x1, y1, z, tex, uv=((0, 1), (1, 1), (1, 0), (0, 0)), lit=False, **mat):
    V = np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array(uv, float), tex, lit=lit, **mat)


# ── the aircraft of the example ───────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def shade(level):
    """The soft shadow at `level` eighths of its strength."""
    a = W.shadow_texture().astype(float)
    a[..., 3] *= level / 8
    return W.frozen(a.astype(np.uint8))


def shade_level(height):
    return int(round(8 - 5.5 * clip(height / SHADE_H)))


_tints: dict = {}


def tinted(leaf, k):
    """The same painted, lit part with `k` of coral over its paint."""
    red = W.rgb(Q("danger"))
    tex = leaf.paint.texture
    if tex is not None:
        key = (id(tex), k)
        if key not in _tints:
            a = np.array(tex, float)
            a[..., :3] = a[..., :3] * (1 - k) + 255 * red * k
            _tints[key] = W.frozen(a.astype(np.uint8))
        g = leaf.copy()
        g.paint = g.paint.but(texture=_tints[key])
        return g
    col = W.rgb(leaf.get_fill_color()) * (1 - k) + red * k
    return W.solid((np.asarray(leaf.points), np.asarray(leaf.triangles).reshape(-1, 3)),
                   "#" + "".join(f"{int(v * 255 + 0.5):02X}" for v in col), metallic=0.3, roughness=0.5,
                   opacity=float(leaf.get_fill_opacity()))


class Flight:
    """A set of parked aircraft: their shadows (which slide over the apron under them), the
    airframes, and the spinning props of the full models in the front rows. They move together
    or each on its own."""

    def __init__(self, places, coral=0.0):
        """`places`: (row, x, y), full models or mini ones but not both. `coral`: the lost
        ones' blink."""
        spin = {"#17181B", "#E3AE2E", "#C9CFDE"}  # blades, tips, motion smear
        c, s = np.cos(F.YAW), np.sin(F.YAW)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        plain = coral == 0
        self.at_x = np.array([x for _, x, _ in places], float)
        self.at_y = np.array([y for _, _, y in places], float)
        mobs, self.parts, self.merged, far = [], [], [], []
        full = None
        for j, (r, x, y) in enumerate(places):
            if r >= 3:
                far.append((j, x, y))
                continue
            full = full or W.bomber(prop_angle=0.35, gear=True)
            g = full.copy()
            g.rotate(F.YAW, axis=m.OUT, about_point=m.ORIGIN).shift([x, y, 0])
            for leaf in g.family_members_with_points():
                turns = str(leaf.get_fill_color().to_hex()).upper()[:7] in spin
                part = leaf if plain else tinted(leaf, coral)
                hub = None
                if turns:
                    side = np.sign((R.T @ (np.asarray(leaf.points).mean(0) - [x, y, 0]))[0])
                    hub = R @ np.array([side * W.ENG_X, 1.40, W.ENG_Z]) + [x, y, 0]
                self.parts.append((j, C.Rig(part), hub))
                mobs.append(part)
        self.R = R
        if far:
            mini = W.mini_parts()
            scale = 6.4
            off = np.array([0.0, 0.0, Z + 0.103 * scale])
            looks = (("#6F7740", dict(roughness=0.6, reflectance=0.35)), ("#1C2830", dict(metallic=0.4, roughness=0.35, reflectance=0.4)),
                     ("#B9BEC4", dict(metallic=0.7, roughness=0.4, reflectance=0.4)))
            red = W.rgb(Q("danger"))
            for (V, T), (base, mat) in zip(mini, looks):
                VV = np.vstack([(V @ R.T) * scale + np.array([x, y, 0]) + off for _, x, y in far])
                TT = [T + k * len(V) for k in range(len(far))]
                cols = [np.tile(np.r_[W.rgb(F.hazed(base, y)) * (1 - coral) + red * coral, 1.0], (len(V), 1)) for _, _, y in far]
                mob = m.MeshMobject(VV, np.vstack(TT), vertex_colors=np.vstack(cols))
                mob.set_material(m.Material(**mat))
                mobs.append(mob)
                self.merged.append((mob, VV, np.repeat([j for j, _, _ in far], len(V))))
        self.mobs = mobs
        V, T, uv = F._quads([(x - 0.15, y - 0.25, 7.0, 5.4) for _, x, y in places], Z + 0.012)
        self.shadow = W.textured(V, T, uv, shade(8), lit=False)
        self.shadow_rest, self.level = V, 8
        self.where = None

    def place(self, lift=0.0, away=0.0, turn=0.0, pitch=0.0, side=0.0, roll=0.0, dim=0.0):
        """`lift` above the apron, `away` along +y and `side` along x, `pitch` degrees about the
        aircraft's place (negative: noses up), each one number or one per aircraft; `roll`
        degrees about the nose (full models), props turned `turn` degrees; `dim` 0..1 takes the
        shadows away. Returns what is to be drawn."""
        n = len(self.at_x)
        lift, away, pitch, side = (np.broadcast_to(np.round(np.asarray(v, float), 4), (n,)) for v in (lift, away, pitch, side))
        where = (lift.tobytes(), away.tobytes(), pitch.tobytes(), side.tobytes(), round(float(roll), 3))
        level = int(round(shade_level(float(lift.mean())) * (1 - clip(dim))))
        if level and level != self.level:
            self.shadow.paint = self.shadow.paint.but(texture=shade(level))
            self.level = level
        moved = where != self.where
        if moved:
            step = np.stack([side, away, np.zeros(n)], 1)
            self.shadow.points = self.shadow_rest + np.repeat(step, 4, axis=0)
            for mob, rest, who in self.merged:
                a = np.radians(pitch)[who]
                y, z = rest[:, 1] - self.at_y[who], rest[:, 2]
                P = np.stack([rest[:, 0] + side[who],
                              self.at_y[who] + y * np.cos(a) - z * np.sin(a) + away[who],
                              y * np.sin(a) + z * np.cos(a) + lift[who]], 1)
                mob.points = P
            self.where = where
        moves = {}
        for j, rig, hub in self.parts:
            if hub is None and not moved:
                continue
            if j not in moves:
                bank = affine(self.R @ C.ry(float(roll)) @ self.R.T, about=(self.at_x[j], self.at_y[j], Z + 1.0))
                tip = affine(C.rx(float(pitch[j])), about=(0.0, self.at_y[j], 0.0))
                moves[j] = then(then(bank, tip), affine(shift=(side[j], away[j], lift[j])))
            if hub is None:
                rig.place(moves[j])
            else:
                rig.place(then(affine(self.R @ C.ry(-turn) @ self.R.T, about=hub), moves[j]))
        return ([self.shadow] if level else []) + self.mobs


# ── the director ──────────────────────────────────────────────────────────────────────────
class Example(S2.Catch):
    def __init__(self, scene, t0):
        C.Stage.__init__(self, scene)  # the hero, its holes, the lamps and the sky card
        self.t0 = t0
        self.build_field()  # S02's set and rows
        self.shadow_cast = S2.CastShadow(scene)
        scene.remove(self.card)
        self.card_layer = C.Layer()
        scene.add(self.card_layer.group)
        self.flash.intensity = 0.0
        # props: spinning, stopped on the desk, spinning again for the example
        grid = np.linspace(0, 12, 12001)
        v = np.array([1 - ramp(s, 0.1, 1.2) + ramp(s, 4.1, 4.9) for s in grid])
        self.prop_clock = grid, np.r_[0, np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(grid))]
        self.build_example()
        self.build_desk()
        self.build_hud()
        self.desk_layer = C.Layer()
        self.desk_light_layer = C.Layer()
        self.hero_desk_shade = C.Layer()
        scene.add(self.desk_layer.group, self.desk_light_layer.group, self.hero_desk_shade.group)

    # ── the example's aircraft ──────────────────────────────────────────────────────────
    def build_example(self):
        rows, gone = F.rows(), set(F.missing())
        places = [(r, float(p[0]), float(p[1]), (r, i) in gone) for r, row in enumerate(rows)
                  for i, p in enumerate(row) if (r, i) != S2.PLACE]
        u = np.array([x / y for _, x, y, _ in places] + [HOME[0] / HOME[1]])
        edges = np.linspace(u.min(), u.max() + 1e-6, BINS + 1)
        which = np.clip(np.searchsorted(edges, u, side="right") - 1, 0, BINS - 1)
        self.hero_bin = int(which[-1])
        self.bin_count = np.bincount(which, minlength=BINS)
        assert self.bin_count.sum() == 400
        self.bins = []
        for b in range(BINS):
            mine = [p for p, k in zip(places, which) if k == b]
            here = [(r, x, y) for r, x, y, lost in mine if not lost]
            away = [(r, x, y) for r, x, y, lost in mine if lost]
            marks = None
            if away:
                bays = F.empty_bays([np.array([x, y, 0.0]) for _, x, y in away])
                marks = m.Group(bays[1], bays[3], bays[4])
            self.bins.append((Flight(here) if here else None, Flight(away) if away else None, marks))
        self.back, self.lost, self.bay = {}, {}, {}
        rng = np.random.default_rng([W.SEED, 303])

        def loose(r, n):
            """Each aircraft's own start and station in the air, so the fleet is no lattice."""
            if r == 0:
                return [WING_JIT] * n
            return [dict(delay=rng.uniform(0, 0.09), land=rng.uniform(0, 0.05), dx=rng.uniform(-1.3, 1.3),
                         dy=rng.uniform(-2.6, 2.6), dh=rng.uniform(-1.1, 1.1)) for _ in range(n)]

        for r in range(len(rows)):
            here = [(r, x, y) for rr, x, y, lost in places if rr == r and not lost]
            away = [(r, x, y) for rr, x, y, lost in places if rr == r and lost]
            self.back[r] = (Flight(here), loose(r, len(here))) if here else None
            if away:
                if r == 0:  # the big one in front
                    assert len(away) == 1
                    self.one = Flight(away), Flight(away, coral=0.38)
                else:
                    self.lost[r] = loose(r, len(away)), Flight(away), Flight(away, coral=0.4)
                bays = F.empty_bays([np.array([x, y, 0.0]) for _, x, y in away])
                painted = [(bays[k], self.fades(bays[k])) for k in (0, 1, 2)]
                self.bay[r] = (painted, m.Group(bays[3], bays[4]), C.Rig(m.Group(bays[3], bays[4])), len(away))
        self.bay_at = {r: BAYS + 0.016 * min(k, 20) for k, r in enumerate(sorted(self.bay))}
        assert sum(v[3] for v in self.bay.values()) == 41
        assert sum(len([p for p in places if p[0] == r and not p[3]]) for r in range(len(rows))) + 1 == 359

    @staticmethod
    def fades(mob):
        """A painted mark's texture at 1/6 … 6/6 of its cover."""
        tex = np.array(mob.paint.texture, float)
        out = []
        for k in range(1, 7):
            a = tex.copy()
            a[..., 3] *= k / 6
            out.append(W.frozen(a.astype(np.uint8)))
        return out

    # ── the desk ────────────────────────────────────────────────────────────────────────
    def build_desk(self):
        wood = D.wood()
        self.near = self.under_frame(3.9, -9.0)  # world y of the near edge while the desk is at rest
        low = (self.near - O[1]) / K  # the same in desk coordinates
        planks = []
        for i in (-1, 0, 1):
            for j in (0, 1, 2):
                u0, u1 = (1, 0) if i % 2 else (0, 1)  # mirrored neighbours leave no seam
                v0, v1 = (1, 0) if j % 2 else (0, 1)
                y0 = low + 28 * j
                planks.append(into_world(flat(24 * i - 12, y0, 24 * i + 12, y0 + 28, -0.3, wood,
                                              uv=((u0, v1), (u1, v1), (u1, v0), (u0, v0)), lit=True,
                                              roughness=0.42, reflectance=0.4)))
        near = self.near
        x0, x1 = O[0] - K * 36, O[0] + K * 36
        grain = np.array(wood[:96, :, :], float)
        side = grain.copy()
        side[..., :3] *= 0.42  # the slab's side, away from the lamp
        V = np.array([[x0, near, ZD - 1.3], [x1, near, ZD - 1.3], [x1, near, ZD], [x0, near, ZD]])
        planks.append(W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 1], [4, 1], [4, 0], [0, 0]], float),
                                 W.frozen(side.astype(np.uint8)), lit=False))
        arris = grain.copy()
        arris[..., :3] = np.clip(arris[..., :3] * 1.45 + 14, 0, 255)  # its rounded top edge catches the light
        planks.append(flat(x0, near, x1, near + 0.5, ZD + 0.02, W.frozen(arris.astype(np.uint8)), lit=False))
        planks += self.desk_things()
        self.board = C.Rig(m.Group(*planks))
        fade = np.zeros((64, 4, 4), np.uint8)
        # dark from under the slab out to well in front of its edge, then fading
        out = np.r_[np.ones(34), np.linspace(1, 0, 30) ** 1.3]
        fade[..., 3] = (out * 205).astype(np.uint8)[:, None]
        self.edge_shade = C.Rig(flat(x0, -9.0, x1, 11.0, Z + 0.03, W.frozen(fade)))
        # the memo and the sheet under it, built flat at the origin
        self.pages = {}
        self.memo = W.quad(4.3 * K, 5.65 * K, self.page(0, 0, 0.0, False), (0, 0, 0), roughness=0.9)
        under = W.quad(4.3 * K, 5.65 * K, W.frozen(np.full((8, 8, 4), (196, 184, 158, 255), np.uint8)), (0, 0, 0), roughness=0.9)
        self.memo_rig, self.under_rig = C.Rig(self.memo), C.Rig(under)
        self.under = under
        # the pencil: its tip at the origin, pointing along +x
        x = np.array([1.0, 0, 0])
        length = float(np.linalg.norm(np.array([1.4, 2.65])))
        ring = lambda at, r: D.circle(x * at * K, x, r * K)
        pencil = m.Group(
            W.solid(W._tube_mesh([x * -(0.43 + length) * K, x * -0.43 * K], 0.1 * K, 6), "#D9A12E", roughness=0.4),
            W.solid(W.loft([ring(-0.43, 0.1), ring(-0.09, 0.026)]), "#D8B68A", roughness=0.8),
            W.solid(W.loft([ring(-0.09, 0.026), ring(0.0, 0.002)]), "#2A2A2E", roughness=0.5),
            W.solid(W._tube_mesh([x * -(0.71 + length) * K, x * -(0.43 + length) * K], 0.105 * K, 14), "#C97D7D", roughness=0.7))
        self.pencil, self.pencil_rig = pencil, C.Rig(pencil)
        self.rounds = []
        for px, py in ((-2.55, 2.75), (-2.1, 3.0), (-2.85, 3.2)):
            case, tip = W.bullet((px, py, -0.29), h=0.55, r=0.095)
            g = into_world(m.Group(W.solid(case, "#C99A3C", metallic=0.9, roughness=0.25),
                                   W.solid(tip, "#B7794A", metallic=0.9, roughness=0.25)))
            self.rounds.append((g, C.Rig(g)))
        shade = W.shadow_texture()
        self.desk_shades = [W.frozen(np.dstack([shade[..., :3], (shade[..., 3] * k / 8).astype(np.uint8)])) for k in range(1, 9)]
        self.desk_env = m.EnvironmentLight(intensity=0.45)
        self.lamp = m.PointLight(at_desk((-1.5, 1.5, 2.2)), color="#FFC873", intensity=0.0, radius=8 * K)

    def under_frame(self, s, v):
        """World y where the ray through the middle column, `v` frame units above the centre,
        meets the desk's height."""
        phi, theta, fpu, eye, _ = self.camera(s)
        _, up, fwd = W.cam_basis(phi, theta)
        ray = fwd + up * v / fpu
        if ray[2] > -0.05:
            return 300.0
        return float(eye[1] + (ZD - eye[2]) / ray[2] * ray[1])

    @staticmethod
    def desk_things():
        """A slide rule below the memo and a bottle of ink beside it: part of the desk."""
        from PIL import Image, ImageDraw

        w, h = 1024, 144
        im = Image.new("RGBA", (w, h), (226, 213, 178, 255))
        d = ImageDraw.Draw(im)
        for y in (44, 100):
            d.line([(0, y), (w, y)], fill=(90, 70, 48, 255), width=4)
        for k in range(0, 97):
            x = 24 + (w - 48) * math.log10(1 + 9 * k / 96)
            tall = 30 if k % 8 == 0 else 17
            d.line([(x, 44), (x, 44 - tall)], fill=(46, 36, 28, 255), width=3)
            d.line([(x, 100), (x, 100 + tall)], fill=(46, 36, 28, 255), width=3)
        d.rectangle([600, 4, 700, h - 4], outline=(150, 156, 164, 255), width=9)  # the cursor
        d.line([(650, 8), (650, h - 8)], fill=(150, 40, 30, 255), width=3)
        rule = W.quad(4.4, 0.62, W.frozen(np.asarray(im)), (0, 0, 0), roughness=0.45)
        rule.rotate(9 * DEG, axis=m.OUT, about_point=m.ORIGIN).shift([-0.75, -4.95, -0.22])
        c = (2.75, -3.75, -0.3)
        glass = W.revolve_z(c, [(0.0, 0.40), (0.06, 0.46), (0.50, 0.46), (0.62, 0.36), (0.66, 0.20), (0.78, 0.19)], n=36)
        cap = W.revolve_z(c, [(0.76, 0.24), (0.80, 0.25), (0.96, 0.24), (0.98, 0.02)], n=36)
        return [into_world(x) for x in (W.contact((-0.75, -4.95, -0.27), 5.0, 1.0), rule, W.contact((2.85, -3.8, -0.28), 1.6, 1.5),
                                        W.solid(glass, "#16243C", metallic=0.5, roughness=0.12),
                                        W.solid(cap, "#B8924A", metallic=0.9, roughness=0.3))]

    def page(self, lines, rows, ticks, body):
        key = (lines, rows, ticks, body)
        if key not in self.pages:
            from PIL import Image

            page = Image.fromarray(D.memo_page(lines, rows, ticks, body, rule=5))
            w = int(round(m.config.pixel_width * 0.8))  # about 1.5 texels a screen pixel
            page = page.resize((w, round(w * page.height / page.width)), Image.LANCZOS)
            self.pages[key] = W.frozen(np.asarray(page))
        return self.pages[key]

    @staticmethod
    def on_page(px, py, lift=0.015):
        """A page pixel of the memo (1200 x 1576) at rest, in desk coordinates."""
        local = np.array([(px / 1200 - 0.5) * 4.3, (0.5 - py / 1576) * 5.65, 0.0])
        return C.rz(1.2) @ local + MEMO + [0.0, 0.0, lift]

    def pencil_pose(self, s):
        """(tip, direction) in desk coordinates."""
        a, b = np.array([1.35, -3.1, -0.14]), np.array([2.75, -0.45, -0.14])
        rest_d = unit(b - a)
        rest = b + rest_d * 0.43
        write_d = unit([-0.62, 0.50, -0.60])
        row = lambda i, f: self.on_page(*(np.array([D.TICK_X, D.MEMO_ROW0 + D.MEMO_ROW * (i + 1)]) + D.tick_path(f)[-1]))
        starts = [3.00 + 0.11 * i for i in range(5)]
        if s < 2.62:  # put down from the right, with a small bounce
            k = ramp(s, 1.42, 1.88, "out3")
            drop = 1.3 * (1 - clip((s - 1.42) / 0.46) ** 2) + 0.12 * math.sin(math.pi * clip((s - 1.88) / 0.14))
            return rest + np.array([4.6, -2.4, drop]) * [1 - k, 1 - k, 1.0], unit(C.rz(46 * (1 - k)) @ rest_d)
        if s < starts[0]:
            k = ramp(s, 2.62, starts[0])
            return lerp(rest, row(0, 0.001), k) + [0, 0, 0.5 * np.sin(np.pi * k)], unit(lerp(rest_d, write_d, k))
        for i, t in enumerate(starts):
            if s < t + 0.09:
                return row(i, max((s - t) / 0.09, 0.001)), write_d
            if i < 4 and s < starts[i + 1]:
                k = (s - t - 0.09) / (starts[i + 1] - t - 0.09)
                return lerp(row(i, 1.0), row(i + 1, 0.001), k) + [0, 0, 0.12 * np.sin(np.pi * k)], write_d
        k = ramp(s, starts[4] + 0.09, 3.92)
        return lerp(row(4, 1.0), rest, k) + [0, 0, 0.45 * np.sin(np.pi * k)], unit(lerp(write_d, rest_d, k))

    def update_desk(self, s, edge):
        if edge is None:
            self.desk_layer.show([])
            return
        slid = affine(shift=(0.0, edge - self.near if s > 2.8 else 0.0, 0.0))  # what lies on it leaves with it
        self.board.place(affine(shift=(0.0, edge - self.near, 0.0)))
        shown = [self.board.mob]
        if edge > self.near + 1.0:
            self.edge_shade.place(affine(shift=(0.0, edge, 0.0)))
            shown.append(self.edge_shade.mob)
        if s >= 1.50:
            for k, (g, rig) in enumerate(self.rounds):
                t = 1.50 + 0.13 * k
                if s < t:
                    continue
                x = ramp(s, t, t + 0.40, "out3")  # slid in from the left
                hop = 0.18 * math.sin(math.pi * clip((s - t - 0.40) / 0.12))
                rig.place(then(affine(shift=(-3.6 * K * (1 - x), 0.0, hop)), slid))
                shown.append(g)
        if s >= 1.35:
            k = ramp(s, 1.35, 2.45, "out3")
            for mob, rig, c, angle, start, spin in ((self.under, self.under_rig, MEMO + [0.3, 0.15, -0.04], -7.0, (-5.2, -2.0), -22.0),
                                                    (self.memo, self.memo_rig, MEMO, 1.2, (-5.6, -1.5), 15.0)):
                centre = np.array(c) + np.array([*start, 0.0]) * (1 - k)
                rig.place(then(affine(C.rz(angle + spin * (1 - k)), at_desk(centre)), slid))
                shown.append(mob)
            lines = 0 if s < 2.05 else min(int((s - 2.05) / 0.16) + 1, 4)
            rows = 0 if s < 2.89 else 1 if s < 2.92 else min(2 + int((s - 2.92) / 0.09), 6)
            ticks = sum(clip((s - 3.00 - 0.11 * i) / 0.09) for i in range(5))
            self.memo.paint = self.memo.paint.but(texture=self.page(max(lines, 0), rows, round(ticks * 3) / 3, s >= 3.50))
        if s >= 1.42:
            tip, d = self.pencil_pose(s)
            side = unit(np.cross([0, 0, 1], d))
            R = np.column_stack([d, side, np.cross(d, side)])
            self.pencil_rig.place(then(affine(R, at_desk(tip)), slid))
            shown.append(self.pencil)
        self.desk_layer.show(shown)

    # ── lights: the airfield's sun turns into the desk lamp ─────────────────────────────
    def light(self, s, k):
        """k: 0 on the airfield, 1 at the desk."""
        right, _, fwd = W.cam_basis(90, F.THETA)
        ahead = unit(fwd)

        def toward(az, el):
            a, e = np.radians(az), np.radians(el)
            return right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])

        for lamp, field, desk, i0, i1 in ((self.key, toward(252, 30), unit((-4, 1, 5)), 1.9, 1.7),
                                          (self.edge, toward(-40, 14), unit((-6, -3, 2.5)), 2.09, 0.9),
                                          (self.fill, toward(40, -55), toward(40, -55), 0.3, 0.0)):
            lamp.move_to(unit(lerp(field, desk, k)) * 8)
            lamp.intensity = float(i0 + (i1 - i0) * k)
        for lamp, to in ((self.key, LOOK.extra["light"]["key_color"]), (self.edge, LOOK.extra["light"]["rim_color"])):
            rgb = lerp(W.rgb(self.home_sun), W.rgb(to), k)
            lamp.light_color = m.ManimColor("#" + "".join(f"{int(v * 255 + 0.5):02X}" for v in rgb))
        if k < 0.5:
            self.field_env.intensity = float(0.55 - 0.5 * k)
            self.env.show([self.field_env])
        else:
            self.desk_env.intensity = float(0.15 + 0.30 * k)
            self.env.show([self.desk_env])
        self.lamp.intensity = float(2.0 * K * K * k * (0.45 + 0.55 * ramp(s, 2.45, 2.75)))
        self.desk_light_layer.show([self.lamp] if k > 0.01 else [])

    home_sun = W.SKIES["home"][0].sun[0]  # the colour S02's lamps were built with

    # ── the hero ────────────────────────────────────────────────────────────────────────
    def desk_edge(self, s):
        """World y of the desk's near edge (the desk runs from there away from us), or None.
        While it moves, the edge is steered by where it is on screen, so it is seen to travel at
        an even pace whatever the camera is doing."""
        if not IN_A < s < OUT_B:
            return None
        if IN_B <= s <= OUT_A:
            return self.near
        if s < IN_B:  # all the way down to where it rests, so what is on the desk arrives with it
            phi, theta, fpu, eye, _ = self.camera(IN_B)
            _, up, fwd = W.cam_basis(phi, theta)
            rel = np.array([eye[0], self.near, ZD]) - eye
            rest = fpu * float(rel @ up) / float(rel @ fwd)
            v = OFF_FRAME + (rest - OFF_FRAME) * ramp(s, IN_A, IN_B, "linear")
        else:
            v = OFF_FRAME * (2 * ramp(s, OUT_A, OUT_B, "linear") - 1)
        return min(max(self.under_frame(s, v), self.near), 300.0)

    def hero_at(self, s):
        """(height of its origin above where it parks, yaw, drift along +y, pitch, drift
        along x)."""
        yaw = YAW0 + 172.0 * ramp(s, 0.35, 1.12) - 20.0 * ramp(s, 3.20, 3.80) - 152.0 * ramp(s, 4.00, 4.75)
        away = pitch = side = 0.0
        if s < 4.0:  # straight up first, then round and down onto the desk
            h = 6.5 * ramp(s, 0.05, 0.55) - (6.5 - RISE) * ramp(s, 0.74, 1.15, "in3")
            if 1.15 < s < 1.30:
                h += 0.14 * math.sin(math.pi * (s - 1.15) / 0.15)
        elif s < SWAP_ROWS:
            h = RISE + 2.5 * ramp(s, 4.0, 4.35) - (RISE + 2.5) * ramp(s, 4.55, 5.00)
            h = max(h, self.hop(s, self.hero_bin))
        else:
            h, away, side, pitch = self.returned(0, s, HERO_JIT)
        return float(h), float(yaw), float(away), float(pitch), float(side)

    @staticmethod
    def hop(s, b):
        x = clip((s - WAVE - WAVE_STEP * b) / 0.28)
        return 1.4 * math.sin(math.pi * x) if 0 < x < 1 else 0.0

    # ── the flight: take-off, a short run toward us, and down again ─────────────────────
    @staticmethod
    def aloft(r, s, j):
        """(height, drift along +y, drift along x, pitch) of an aircraft of row r in the
        take-off and after it. The noses point toward us (-y): it flies that way. The fleet
        stays below the camera, so it never crosses the horizon or the counts."""
        t = TAKEOFF + 0.014 * r + j["delay"]
        u = clip((s - t) / CLIMBING)
        k = u * u * (3 - 2 * u)
        top = 5.0 + 10.5 * math.exp(-r / 3.0) + j["dh"]  # the front highest: against the sky
        h = top * k + 0.18 * math.sin(2 * math.pi * (0.9 * (s - FLY) - 0.17 * r - 0.3 * j["dx"])) * k
        away = (-4.0 + j["dy"]) * k - 1.0 * clip((s - t - 0.5) / 1.0)
        return h, away, j["dx"] * k, -10.0 * math.sin(math.pi * clip((s - t) / CLIMBING))

    def returned(self, r, s, j):
        t = LAND + LAND_STEP * r + j["land"]
        if s <= t:
            return self.aloft(r, s, j)
        x = clip((s - t) / LANDING)
        if x < 1:
            h, away, side, _ = self.aloft(r, t, j)
            left = 1 - x * x * (3 - 2 * x)
            return h * (1 - x**1.7), away * left, side * left, -7.0 * math.sin(math.pi * x)
        return 0.35 * math.sin(math.pi * clip((s - t - LANDING) / 0.14)), 0.0, 0.0, 0.0

    @staticmethod
    def gone(h, away, side, u, far):
        """`u` of the way out: off along the nose, climbing."""
        q = u**1.5
        return h + (min(h + 5.0, 11.5) - h) * q, away + far * q * NOSE[1], side + far * q * NOSE[0]

    def the_one(self, s, turn):
        """The lost aircraft in the middle of the front row: up with the others, it hangs in
        the air in front of its place while they land, then turns red and leaves, close by."""
        if s <= LAND:
            h, away, side, pitch = self.aloft(0, s, ONE_JIT)
        else:
            h, away, side, pitch = self.aloft(0, LAND, ONE_JIT)
            w = ramp(s, LAND + 0.15, LAND + 1.45)
            h = float(lerp(h, 7.0, w)) + 0.16 * math.sin(2 * math.pi * 1.1 * (s - LAND)) * w
            away = float(lerp(away, -9.0, w))  # nearer than its place: it hangs back, large
        u = clip((s - GONE) / LEAVING)
        if u >= 1:
            return []
        h, away, side = self.gone(h, away, side, u, 16.0)
        d = s - GONE
        red = d >= 0 and not (0.08 <= d < 0.16)  # on, off, on
        plane = self.one[1 if red else 0]
        low = 0.75 * ramp(s, LAND + 0.15, LAND + 1.1)  # far under it by now, its shadow all but goes
        return plane.place(h, away, turn, pitch - 5.0 * math.sin(math.pi * u), side, roll=-26.0 * ramp(u, 0.0, 0.6),
                           dim=max(low, u / 0.45))

    def the_others(self, r, s, turn):
        """The other lost aircraft of row r: they sink a little while the rest land, and leave
        just after the big one."""
        jits, whole, coral = self.lost[r]
        x = clip((s - GONE - 0.02 - 0.003 * r) / 0.46)
        if x >= 1 or (x > 0.7 and int((s - GONE) / 0.04) % 2):  # they blink out
            return []
        w = ramp(s, LAND, LAND + 1.1)
        poses = []
        for j in jits:
            h, away, side, pitch = self.aloft(r, min(s, LAND + 0.45), j)
            poses.append((*self.gone(h * (1 - 0.3 * w), away, side, x, 14.0), pitch if s < LAND + 0.45 else 0.0))
        h, away, side, pitch = (np.array(v) for v in zip(*poses))
        plane = whole if x <= 0 or (x < 0.7 and int((s - GONE) / 0.08) % 2) else coral
        return plane.place(h, away, turn if r < 3 else 0.0, pitch, side, dim=x / 0.35)

    # ── the field ───────────────────────────────────────────────────────────────────────
    def field(self, s, turn):
        shown = list(self.static[:-5])
        if s < WAVE:  # as S02 left it: 358 and the hero, the lost places with their chocks
            for _, planes, marks in self.rows:
                shown += [planes] + ([marks] if marks is not None else [])
        elif s < SWAP_ROWS:  # the count: each column hops, the empty places fill from above
            for b, (here, away, marks) in enumerate(self.bins):
                t = WAVE + WAVE_STEP * b
                if here:
                    shown += here.place(round(self.hop(s, b), 4))
                if marks is not None and s < t + 0.2:
                    shown.append(marks)
                if away and s >= t:
                    x = clip((s - t) / 0.24)
                    shown += away.place(round(6.0 * (1 - x) ** 2, 4))
        else:
            for r, back in self.back.items():
                if back:
                    plane, jits = back
                    h, away, side, pitch = (np.array(v) for v in zip(*[self.returned(r, s, j) for j in jits]))
                    shown += plane.place(h, away, turn if r < 3 else 0.0, pitch, side)
            # far rows first, the big one last
            for r in sorted(self.lost, reverse=True):
                shown += self.the_others(r, s, turn)
            shown += self.the_one(s, turn)
            for r, (painted, chocks, rig, _) in self.bay.items():
                t = self.bay_at[r]
                if s < t:
                    continue
                level = min(int(6 * clip((s - t) / 0.18)), 5)
                for mob, fades in painted:
                    mob.paint = mob.paint.but(texture=fades[level])
                    shown.append(mob)
                if s >= t + 0.1:
                    x = clip((s - t - 0.1) / 0.2)
                    rig.place(affine(shift=(0.0, 0.0, 2.4 * (1 - x * x))))
                    shown.append(chocks)
        shown += self.static[-5:]
        return shown

    # ── the camera ──────────────────────────────────────────────────────────────────────
    def desk_camera(self, s):
        slide = ramp(s, 1.2, 3.9, "linear")
        phi, theta = 33.0, -90.0 + 3.0 * slide
        close = 1 - ramp(s, 1.75, 2.55)  # we arrive close on the model, then draw back for the memo
        zoom = DESK_ZOOM * (1 + 0.03 * slide) * (1 + 0.36 * close)
        pin = at_desk(lerp((0.05, 0.30, 0.0), (*MODEL, 0.05), close))
        screen = lerp(DESK_PIN, layout.to_units(485, 770), close)
        r, u = three.camera_basis(phi * DEG, theta * DEG)
        centre = pin - (screen[0] * r + screen[1] * u) / zoom
        fwd = W.cam_basis(phi, theta)[2]
        return phi, theta, zoom * DESK_FD, centre - fwd * DESK_FD

    def camera(self, s):
        """(phi, theta, fpu, eye, focal): the airfield view, the desk, and the way between,
        steered by where the hero is on screen."""
        e = ramp(s, 0.0, 1.12) if s < 3.0 else 1 - ramp(s, OUT_A, 5.05)
        # one slow push from the landing of the camera to the end: the held 400 never stands still
        field_eye = F.EYE + np.array([0.0, PUSH * clip((s - 5.0) / 4.29), 0.0])
        d = s - GONE
        if 0 <= d < 0.12:  # the thump on "41"
            field_eye = field_eye + np.array([0.0, 0.0, 0.16 * (1 - d / 0.12) * math.sin(2 * math.pi * d / 0.05)])
        up = ramp(s, TAKEOFF, TAKEOFF + 0.75) * (1 - ramp(s, LAND + 0.2, LAND + 1.1))
        field = (F.PHI + CLIMB * up, F.THETA, F.ZOOM * F.FD, field_eye)
        if e <= 0:
            return (*field, F.FD)
        desk = self.desk_camera(s)
        if e >= 1:
            return (*desk, DESK_FD)
        home = np.array([HOME[0], HOME[1], 0.0])

        def seen(cam, anchor):
            phi, theta, fpu, eye = cam
            right, up, fwd = W.cam_basis(phi, theta)
            rel = anchor - eye
            depth = float(rel @ fwd)
            return depth, fpu * np.array([rel @ right, rel @ up]) / depth

        (d0, s0), (d1, s1) = seen(field, home), seen(desk, home + [0, 0, RISE])
        phi, theta = lerp([field[0], field[1]], [desk[0], desk[1]], e)
        fpu = field[2] * (desk[2] / field[2]) ** e
        depth = d0 * (d1 / d0) ** e
        screen = lerp(s0, s1, e)
        right, up, fwd = W.cam_basis(phi, theta)
        eye = home + [0, 0, RISE * e] - fwd * depth - (right * screen[0] + up * screen[1]) * depth / fpu
        return float(phi), float(theta), fpu, eye, F.FD + (DESK_FD - F.FD) * e

    def sky(self, phi, theta, fpu, focal):
        half_v = float(np.degrees(np.arctan(m.config.frame_height / 2 / fpu)))
        if (90 - phi) - half_v > 3.0:  # looking too far down for any sky
            self.card_layer.show([])
            return
        sky, view = W.SKIES["field"]
        view = dict(view, pitch=round(float(90 - phi), 3), half_v=round(half_v, 3))
        self.place_card(phi, theta, fpu / focal, focal, 3200.0)
        self.paint_card(self.cached_sky(sky, view, (0.0, 0.0)))
        self.card_layer.show([self.card])

    # ── the overlays ────────────────────────────────────────────────────────────────────
    def build_hud(self):
        self.hud = C.Layer()
        self.scene.camera.add_fixed_in_frame_mobjects(self.hud.group)
        self.scene.add(self.hud.group)
        self.words = {}
        name = self.pinned(D.at(D.text("Abraham Wald", 96, LOOK.text, "BOLD"), 470, 330))
        sub = self.pinned(D.at(D.text("mathematician · 1943", "small", LOOK.highlight, "MEDIUM"), 470, 438))
        letters = lambda t: [(g, g.get_center().copy()) for g in t.family_members_with_points()]
        self.name = letters(name)
        glyphs = letters(sub)
        self.role, self.year = glyphs[:-4], glyphs[-4:]
        for g, _ in self.name + glyphs:
            self.pinned(g)
        years = m.VGroup(*[g for g, _ in self.year])
        self.year_home, self.year_height = years.get_center().copy(), float(years.height)
        self.big_year = self.pinned(D.text("1943", 96, LOOK.highlight, "BOLD"))
        self.big_height = float(self.big_year.height)
        self.big_scale = 1.0
        a = D.text("359 came back", "label", LOOK.highlight, stroke=5)
        b = D.text("41 didn't", "label", Q("expected"), stroke=5)
        row = D.at(m.VGroup(a, b).arrange(m.RIGHT, buff=0.55), 470, 345)
        self.left_a, self.left_b = a.get_left().copy(), row[1].get_left().copy()

    def pinned(self, mob):
        self.scene.camera.add_fixed_in_frame_mobjects(mob)
        return mob

    def cached_word(self, key, make):
        if key not in self.words:
            self.words[key] = self.pinned(make())
        return self.words[key]

    @staticmethod
    def fade(mob, a):
        mob.set_fill(opacity=a).set_stroke(opacity=0.65 * a, background=True)

    def overlays(self, s):
        shown = []
        rise = m.UP * 1.1 * ramp(s, 3.84, 4.08, "in3")
        left = 1 - ramp(s, 3.88, 4.08)
        if s < 4.08:
            if 0.19 <= s < 1.62:
                pop = ramp(s, 0.19, 0.40, "back")
                down = ramp(s, 1.30, 1.62)
                k = float(lerp(0.7 + 0.3 * pop, self.year_height / self.big_height, down))
                self.big_year.scale(k / self.big_scale)
                self.big_scale = k
                self.big_year.move_to(lerp(np.r_[layout.to_units(470, 345), 0.0], self.year_home, down))
                self.fade(self.big_year, clip((s - 0.19) / 0.12))
                shown.append(self.big_year)
            for glyphs, t0, step in ((self.year, 1.62, 0.0), (self.role, 1.42, 0.03), (self.name, 2.05, 0.045)):
                for k, (g, home) in enumerate(glyphs):
                    t = t0 + step * k
                    if s < t:
                        continue
                    x = ramp(s, t, t + 0.16, "out3") if glyphs is not self.year else 1.0
                    g.move_to(home + m.DOWN * 0.22 * (1 - x) + rise)
                    self.fade(g, (clip((s - t) / 0.1) if glyphs is not self.year else 1.0) * left)
                    shown.append(g)
        count = int(round(sum(n * clip((s - WAVE - WAVE_STEP * b) / 0.14) for b, n in enumerate(self.bin_count))))
        if count and s < LAND + 0.4:
            mob = self.cached_word(("n", count), lambda: D.at(D.text(str(count), 120, Q("hits"), "BOLD"), 470, 330))
            gone = ramp(s, LAND + 0.18, LAND + 0.4, "in3")
            mob.move_to([layout.to_units(470, 330)[0], layout.to_units(470, 330)[1] + 0.9 * gone, 0])
            self.fade(mob, 1 - gone)
            shown.append(mob)
        if s >= 4.42:
            note = self.cached_word("note", lambda: D.at(D.text("example numbers", "small", LOOK.highlight, "MEDIUM", stroke=4), 470, 425))
            x = ramp(s, 4.42, 4.62, "out3")
            note.move_to([layout.to_units(470, 425)[0], layout.to_units(470, 425)[1] - 0.2 * (1 - x), 0])
            self.fade(note, x)
            shown.append(note)
        landed = 0
        if s >= LAND:
            landed = sum(len(F.rows()[r]) - (self.bay[r][3] if r in self.bay else 0)
                         for r in self.back if s >= LAND + LAND_STEP * r + LANDING - 0.05)
        if landed:
            mob = self.cached_word(("back", landed), lambda: D.text(f"{landed} came back", "label", LOOK.highlight, stroke=5))
            # in the middle while it is alone, then it makes room for the other count
            mid = np.r_[layout.to_units(470, 345), 0.0]
            left = np.array([self.left_a[0] + mob.width / 2, mid[1], 0.0])
            mob.move_to(lerp(mid, left, ramp(s, GONE - 0.05, BAYS + 0.04)))
            self.fade(mob, ramp(s, LAND + 0.4, LAND + 0.5))
            shown.append(mob)
        lost = sum(v[3] for r, v in self.bay.items() if s >= self.bay_at[r])
        if lost:
            mob = self.cached_word(("lost", lost), lambda: D.text(f"{lost} didn't", "label", Q("expected"), stroke=5))
            mob.move_to(self.left_b, aligned_edge=m.LEFT)
            self.fade(mob, ramp(s, BAYS, BAYS + 0.1))
            shown.append(mob)
        self.hud.show(shown)

    # ── one instant ─────────────────────────────────────────────────────────────────────
    def at(self, t):
        s = t - self.t0
        phi, theta, fpu, eye, focal = self.camera(s)
        self.aim(phi, theta, fpu, eye, focal)
        edge = self.desk_edge(s)
        desk = ramp(s, IN_A + 0.1, IN_B) if s < 3.0 else 1 - ramp(s, OUT_A, 4.62)
        self.light(s, desk)
        h, yaw, away, pitch, side = self.hero_at(s)
        tp = self.t0 + float(np.interp(s, *self.prop_clock))
        M = affine(C.rx(pitch) @ C.rz(yaw), (HOME[0] + side, HOME[1] + away, h))
        self.place_hero(tp, M)
        self.gear.place(M)
        self.gear_layer.show([self.gear.mob])
        covered = IN_B <= s <= OUT_A
        # the front rows' props wind up before "fly" and then run
        wind = 0.55  # seconds from rest to full speed
        x = max(s - (FLY - wind), 0.0)
        turn = C.PROP_RATE * (x * x / (2 * wind) if x < wind else x - wind / 2)
        self.field_layer.show([] if covered else self.field(s, turn))
        self.update_desk(s, edge)
        under_hero = edge is not None and edge < HOME[1] - 1.0
        # the soft patch under the hero: on the apron (it stays while the fleet is up) or the desk
        k = shade_level(h) if s >= TAKEOFF else int(round(8 * clip(1 - h / 2.5)))
        if k and not covered and not under_hero:
            V, tri, uv = F._quads([(HOME[0] - 0.15 + side, HOME[1] - 0.25 + away, 7.0, 5.4)], Z + 0.013)
            self.hero_shade_layer.show([W.textured(V, tri, uv, self.hero_shades[k - 1], lit=False)])
        else:
            self.hero_shade_layer.show([])
        k = int(round(8 * clip(1 - (h - RISE) / 3.4)))
        if under_hero and k > 0:
            c = at_desk((*(MODEL - [0.05, 0.0]), -0.19))
            V, tri, uv = F._quads([(c[0], c[1], 3.8 * K, 2.2 * K)], c[2])
            self.hero_desk_shade.show([W.textured(V, tri, uv, self.desk_shades[k - 1], lit=False)])
        else:
            self.hero_desk_shade.show([])
        resting = not covered and not under_hero
        cast = (0.105 + 0.27 * clip(h / 1.5)) * (1 - clip(h / 9.0))
        self.shadow_cast.update([self.body, self.gear], cast if resting and s < TAKEOFF else 0.0, h)
        if covered:
            self.card_layer.show([])
        else:
            self.sky(phi, theta, fpu, focal)
        self.overlays(s)


class S03Example(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        st = self.load_state("S02Catch")
        t0 = st["t_end"]
        C.drive(self, Example(self, t0), t0, st["carry"])
        for beat, start in (("B03.1", 0.0), ("B03.2", 3.93), ("B03.3", 6.75)):
            assert abs(self.time - start) < 0.08, f"{beat} starts at {self.time:.3f} s into the scene, not {start}"
            self.beat(beat)
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1
        end = t0 + self.time
        self.save_state(t_end=end, carry=t0 + frames / fps - end)
