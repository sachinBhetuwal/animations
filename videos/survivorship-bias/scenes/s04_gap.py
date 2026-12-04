"""S04 · The gap (B04.1-B04.4, from 19.73 s): the hits of every returned plane gather on one
bomber (202, in Wald's spread), which now stands in the hangar; they lift off, an even shower of
test rounds shows what random hits would do; the engines are 35 of the target's 130 blocks, so a
rack opens 54 places for them; the real hits come back and only 39 rounds leave the engines to
stand in it, 15 places empty.

Everything is a function of s, the time since the scene's start. The scene starts on
s03_example's last frame (`S3.Example`, continued past its own end) and ends on the approved S04
still's camera (board/lookdev.HeroS04, pushed in to zoom 1.08) with the hangar built round the
hero's parking place, `OFF`. S05 starts there.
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

import airfield as F
import hangar as H
import lookdev as D
import s03_example as S3  # the field as S03 leaves it; after editing it, render with --force
import world as W
from kit import layout, three
from look import LOOK

DEG = C.DEG
Q = C.Q
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then

Z = W.GROUND
HOME = S3.HOME
OFF = np.array([HOME[0], HOME[1], 0.0])  # the hangar and everything in it stands round this point

# ── times (s = seconds into the scene; beats and words from build/readthrough.json) ────────
B1, B2, B3, B4 = 0.0, 2.19, 5.28, 10.25
# B04.1, the camera pushes down onto the hero, drops low, and the hangar rises out of the apron
DIVE = (0.0, 0.82)  # down onto the plane, until little but it is in view
DROP = (0.76, 1.16)  # then low behind it, looking along the apron
SETTLE = (1.62, 2.02)  # and up to the view B04.2 starts from
FLOOR = (0.62, 0.84)  # the apron under the plane becomes the hangar's floor
CLEAR = 0.80  # the aircraft parked inside the hangar's footprint are gone (they are out of view)
LIGHT = (0.72, 1.45)  # the sun gives way to the lamps
RISE = (1.08, 1.66)  # the back wall, from under the floor to full height
OUTSIDE = 1.72  # the wall stands: the field behind it is not drawn any more
SPARK_FROM = 0.18  # the fleet gives up its hits while it is still in view
WAVES = (("fuselage", 0.94), ("fuel", 1.12), ("other", 1.30), ("engines", 1.48))
WAVE_LEN = 0.18
R_HOLE = 0.040  # 202 of them: a little smaller than the hook's 62
R_HERO = 0.045 * S3.S2.GROW

# ── cameras in the hangar: phi, theta, zoom, pin (plane coordinates), screen (units) ────────
FD = 24.0
CORE = C.CORE


def spot(dx, dy):
    return (CORE + np.array([dx, dy, 0.0]))[:2]


CAM_DIVE = (42.0, -90.0, 1.25, (0.0, 0.0, 0.0), spot(-0.16, -0.35))
CAM_LOW = (75.0, -90.0, 0.96, (0.0, 0.0, 0.0), spot(-0.16, -1.10))  # the wall comes up
CAM_LAND = (64.0, -90.0, 1.02, (0.0, -0.3, 0.2), spot(-0.16, -0.62))  # B04.1 lands here
CAM_RAIN = (55.0, -86.0, 0.98, (0.0, -0.3, 0.2), spot(-0.16, -0.70))
CAM_ENG = (60.0, -90.0, 1.13, (0.0, -0.9, 0.2), spot(-0.16, -0.45))
CAM_STILL = (69.0, -90.0, 1.02, (0.0, -0.9, 0.2), spot(-0.16, -0.75))  # HeroS04
PUSH_39 = 1.08

RACK = np.array([0.0, -3.9, Z + 0.1]) + OFF
RACK_COLS, RACK_PITCH = 18, 0.27
SLOTS = [RACK + [(i - (RACK_COLS - 1) / 2) * RACK_PITCH, (1 - j) * RACK_PITCH * 1.15, 0.082]
         for i in range(RACK_COLS) for j in range(3)]  # column by column: 39 filled, then 15 empty
BAR_COLS, BAR_ROWS, BAR_PITCH, BAR_LIT = 26, 5, 0.19, 7  # 130 blocks of target, 35 on the engines
BAR = np.array([0.0, -3.75, Z]) + OFF


def mix(a, b, k):
    return tuple(lerp(x, y, k) if np.ndim(x) else float(lerp(x, y, k)) for x, y in zip(a, b))


def pop(u, over=0.9):
    """A size that arrives `over` too big and settles."""
    return 1.0 + over * clip(1 - u) ** 2


def inflated(V, F_, d):
    """A mesh pushed out `d` along its vertex normals: a skin just over another."""
    n = np.zeros_like(V)
    face = np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]])
    for k in range(3):
        np.add.at(n, F_[:, k], face)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return V + n * d, F_


class Sheet:
    """A mesh whose cover is set per frame."""

    def __init__(self, mob):
        self.mob, self.level = mob, None

    def at(self, a):
        a = round(float(a), 2)
        if a <= 0.01:
            return []
        if a != self.level:
            self.mob.set_fill(opacity=a)
            self.level = a
        return [self.mob]


class Placed(C.Rig):
    """A Rig that only moves its geometry when the pose changes."""

    def __init__(self, mob):
        super().__init__(mob)
        self.key = None

    def to(self, M):
        key = np.round(M, 5).tobytes()
        if key != self.key:
            self.place(M)
            self.key = key
        return self.mob


class Gap(S3.Example):
    def __init__(self, scene, t4, t3):
        super().__init__(scene, t3)  # S03's director, whose own clock runs from t3
        self.t4 = t4
        self.gap_sizes: dict = {}
        self.gap_gold_cover = 1.0
        scene.remove(self.key, self.edge, self.fill, self.flash)  # shown only on the field
        self.gap_suns = C.Layer()
        self.gap_set = C.Layer()  # the hangar
        self.gap_holes = C.Layer()
        self.gap_skin = C.Layer()  # cyan over the airframe
        self.gap_rain = C.Layer()
        self.gap_bar = C.Layer()
        self.gap_rack = C.Layer()
        self.gap_rounds = C.Layer()
        self.gap_fx = C.Layer()
        self.gap_lamps = C.Layer()
        scene.add(*[x.group for x in (self.gap_suns, self.gap_set, self.gap_holes, self.gap_skin, self.gap_rain, self.gap_bar,
                                      self.gap_rack, self.gap_rounds, self.gap_fx, self.gap_lamps)])
        # the hero's props as S03 leaves them, then running down while it turns
        grid = np.linspace(0, 6, 6001)
        speed = np.array([1 - ramp(s, 0.8, 1.9) for s in grid])
        self.gap_prop = grid, np.r_[0, np.cumsum((speed[1:] + speed[:-1]) / 2 * np.diff(grid))]
        self.build_hangar()
        self.build_wald()
        self.build_gather()
        self.build_rain()
        self.build_engines()
        self.build_rack()

    # ── the hangar: the approved still's set and lamps, round the hero's place ──────────
    def build_hangar(self):
        class Take:
            def add(inner, *mobs):
                inner.mobs = list(mobs)

        take = Take()
        H.lights(take)
        self.gap_env, *lamps = take.mobs
        for lamp in lamps:
            if isinstance(lamp, m.PointLight):  # the spots; the sun only has a direction
                lamp.shift(OFF)
                lamp.toward = lamp.toward + OFF
        self.gap_hangar_lights = lamps
        self.gap_levels = [float(x.intensity) for x in lamps]
        wheels = [W.contact([x, y, Z + 0.02], 1.1, 0.8) for x, y in ((W.ENG_X, 0.2), (-W.ENG_X, 0.2), (0.0, 1.75))]
        self.gap_contacts = m.Group(W.contact([0.0, -0.3, Z + 0.015], 5.2, 3.6), *wheels).shift(OFF)
        # hangar.interior(), part by part, so that it can be put up
        room = H.room().shift(OFF).submobjects
        assert len(room) == 138 and len(H.trusses()) == 86, "hangar.py changed: re-index the parts"
        self.gap_floor, self.gap_spill = room[0], room[12]
        self.gap_front_truss = Placed(m.Group(*room[52:91]))

        def riser(parts, a, b, depth):
            return dict(rig=Placed(m.Group(*parts)), a=a, b=b, depth=depth)

        self.gap_risers = [riser([*room[1:12], *room[13:52], *room[91:99]], *RISE, 10.4),  # wall, doors, rear truss, posts
                           riser(room[99:116], 1.12, 1.64, 4.3),  # the bench
                           riser(room[128:138], 1.18, 1.70, 4.5)]  # the ladder
        self.gap_drum_shades = []
        for k in range(4):
            drum = room[116 + 3 * k: 119 + 3 * k]
            self.gap_risers.append(riser(drum[:2], 1.14 + 0.05 * k, 1.52 + 0.05 * k, 1.8))
            self.gap_drum_shades.append((1.14 + 0.05 * k, drum[2]))
        self.gap_lamp_bodies, pools = [], []
        for k, at in enumerate(((-3.2, 5.0, 4.75), (4.4, 5.0, 4.75))):
            lamp = H.lamp(*at).shift(OFF).submobjects
            self.gap_lamp_bodies.append((1.60 + 0.07 * k, Placed(m.Group(*lamp[:3])), lamp[3]))
            pools.append(lamp[4])
        self.gap_pools = pools
        # the floor coming in over the apron
        from PIL import Image

        tex = np.asarray(Image.fromarray(H.floor_texture()).resize((2048, 2048), Image.LANCZOS), float)
        self.gap_floor_fade = []
        for k in range(1, 6):
            a_ = tex.copy()
            a_[..., 3] *= k / 6
            self.gap_floor_fade.append(W.frozen(a_.astype(np.uint8)))
        self.gap_new_floor = W.quad(H.SPAN_X, H.SPAN_Y, self.gap_floor_fade[0], (0, H.MID_Y, Z + 0.003), roughness=0.46,
                                    nx=24, ny=24).shift(OFF)
        # the seam the wall comes up through: a dark slot and the shade at its foot
        v = np.linspace(0, 1, 96)  # from the wall (top row) out toward us
        dark = np.maximum(np.clip(1 - v, 0, 1) ** 1.4 * 0.80, np.where(v < 0.20, 0.97, 0.0))
        self.gap_seams = []
        for k in range(1, 7):
            rgba = np.zeros((96, 4, 4), np.uint8)
            rgba[..., 3] = (dark * k / 6 * 255).astype(np.uint8)[:, None]
            seam = W.frozen(rgba)
            self.gap_seams.append(seam)
        V = np.array([[-18, H.BACK + 0.2, Z + 0.025], [18, H.BACK + 0.2, Z + 0.025], [18, H.BACK - 2.6, Z + 0.025],
                      [-18, H.BACK - 2.6, Z + 0.025]], float) + OFF
        self.gap_seam = W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float),
                                   self.gap_seams[0], lit=False)
        # dust thrown up along the seam: a little as the wall breaks out, more as it stops
        rng = np.random.default_rng([W.SEED, 405])
        self.gap_dust_tex = dust = S3.S2.Dust(self.scene, lambda u: []).textures  # S02's tyre dust
        self.gap_dust = []
        for born, count, size in ((RISE[0] + 0.02, 18, 0.85), (RISE[0] + 0.24, 14, 0.9), (RISE[1] - 0.10, 20, 1.25)):
            for x in np.linspace(-8.5, 8.5, count):
                c = np.array([x + rng.uniform(-0.4, 0.4), H.BACK - 0.7, Z + 0.15]) + OFF
                self.gap_dust.append((born + rng.uniform(0, 0.08), c, np.array([rng.uniform(-0.6, 0.6), -rng.uniform(0.7, 2.2),
                                      rng.uniform(0.2, 1.1)]), size * rng.uniform(0.7, 1.3), int(rng.integers(3)),
                                      C.quad_mob(dust[0][5])))
        for born, x, y in ((1.14, -5.2, 9.4), (1.19, -4.1, 10.1), (1.24, -5.5, 8.1), (1.29, 5.7, 8.2), (1.12, 4.2, 11.4),
                           (1.12, 7.4, 11.4), (1.18, 4.0, 11.0)):
            for _ in range(4):
                c = np.array([x + rng.uniform(-0.8, 0.8), y - 0.5 + rng.uniform(-0.3, 0.3), Z + 0.1]) + OFF
                self.gap_dust.append((born + rng.uniform(0, 0.05), c, np.array([rng.uniform(-1.0, 1.0), rng.uniform(-1.4, 0.4),
                                      rng.uniform(0.2, 0.9)]), rng.uniform(0.45, 0.8), int(rng.integers(3)),
                                      C.quad_mob(dust[0][5])))
        self.gap_ground = Placed(self.static[0])
        self.gap_engine_lamps = [m.PointLight(np.array([side * W.ENG_X, 0.2, 1.5]) + OFF, color="#FFF0DA", intensity=0.0, radius=2.6)
                                 for side in (1, -1)]

    # ── Wald's 202 hits ─────────────────────────────────────────────────────────────────
    def build_wald(self):
        pts = W.hit_points()
        hero = set(D.hook_holes())  # the 62 the hero has worn since the hook
        rng = np.random.default_rng([W.SEED, 401])
        self.gap_hits = []
        for part, t in WAVES:
            order = rng.permutation(len(pts[part]))
            for rank, i in zip(order, range(len(pts[part]))):
                p = pts[part][i]
                n = W._normal(p[0], p[1])
                self.gap_hits.append(dict(
                    part=part, p=np.array(p), n=n, mine=p in hero, count=t + WAVE_LEN * rank / len(order),
                    rig=Placed(W.hits([p], r=R_HOLE))))
        assert len(self.gap_hits) == 202 and sum(h["mine"] for h in self.gap_hits) == len(hero)
        # the same hits as gold marks, for the time they are lifted off the skin
        ring, core = [], []
        for h in self.gap_hits:
            ring.append(W._disc(h["p"], h["n"], 0.030, 0.062, lift=0.02))
            core.append(W._disc(h["p"], h["n"], 0.0, 0.032, lift=0.022))
        self.gap_gold = C.Rig(m.Group(W.unlit(ring, Q("hits")), W.unlit(core, "#1A1408")))

    # ── B04.1: the hits gather ──────────────────────────────────────────────────────────
    def build_gather(self):
        """Every hit the hero does not wear yet comes as a brass round lifted off one of the
        aircraft in view: up off its owner, then across onto its place."""
        rng = np.random.default_rng([W.SEED, 402])
        gone = set(F.missing())
        places = [p for r, row in enumerate(F.rows()) for i, p in enumerate(row)
                  if (r, i) not in gone and (r, i) != S3.S2.PLACE and r < 7]
        new = [h for h in self.gap_hits if not h["mine"]]
        owner = np.r_[rng.permutation(len(places)), rng.integers(len(places), size=len(new))][: len(new)]
        case, tip = W.bullet((0, 0, -0.45), h=0.9, r=0.19)
        self.gap_gather = []
        for h, k in zip(new, owner):
            rig = Placed(m.Group(W.solid(case, "#FFB82E", metallic=0.7, roughness=0.3),
                                 W.solid(tip, "#FFE29A", metallic=0.6, roughness=0.25)))
            over = places[k] + [rng.uniform(-1.6, 1.6), rng.uniform(-1.2, 1.2), rng.uniform(1.8, 3.8)]
            start = float(rng.uniform(SPARK_FROM, 0.46))
            self.gap_gather.append(dict(hit=h, source=places[k] + [rng.uniform(-1.4, 1.4), rng.uniform(-0.6, 0.6), 0.4],
                                        over=over, start=start, away=min(start + 0.34, h["count"] - 0.16),
                                        lift=rng.uniform(1.0, 4.0), spin=rng.uniform(-1.0, 1.0, 2), rig=rig))
        gold = W.glow_texture(Q("hits"), 0.9)
        for h in self.gap_hits:
            h["glow"] = C.quad_mob(gold)

    # ── B04.2: random hits ──────────────────────────────────────────────────────────────
    def build_rain(self):
        """202 test rounds that land at random: the engines get their 54 (35 of the target's
        130), the rest fall evenly over wings, body and tail."""
        rng = np.random.default_rng([W.SEED, 403])

        def on_engine(x, y):
            return -0.45 <= y <= 1.28 and abs(abs(x) - W.ENG_X) < float(W.nacelle_profile(y)[0]) * 0.92

        def scatter(n, inside, box, gap):
            out, tries = [], 0
            while len(out) < n:
                tries += 1
                assert tries < 200000
                x, y = rng.uniform(*box[:2]), rng.uniform(*box[2:])
                z = W.surface_z(x, y)
                g = gap * (1.0 if tries < 40000 else 0.6)
                if z is None or not inside(x, y) or any((x - a) ** 2 + (y - b) ** 2 < g * g for a, b, _ in out):
                    continue
                out.append((x, y, z))
            return out

        spots = (scatter(54, on_engine, (-1.75, 1.75, -0.45, 1.28), 0.10)
                 + scatter(148, lambda x, y: not on_engine(x, y), (-3.1, 3.1, -2.4, 2.45), 0.15))
        assert len(spots) == 202
        part = ["engine" if i < 54 else "tail" if y < -1.7 else "wing" if abs(x) > 0.36 else "body"
                for i, (x, y, _) in enumerate(spots)]
        order = rng.permutation(202)
        n_batch = 24
        self.gap_batches = []
        case, tip = W.bullet((0, 0, 0), h=0.30, r=0.065)
        slug_v = np.vstack([case[0], tip[0]]) * [1, 1, -1] + [0, 0, 0.30]  # point down
        slug_f = np.vstack([case[1], tip[1] + len(case[0])])[:, ::-1]
        for b in range(n_batch):
            mine = [spots[i] for i in order[b::n_batch]]
            rim, dot, falling = [], [], []
            for x, y, z in mine:
                n = W._normal(x, y)
                rim.append(W._disc((x, y, z), n, 0.030, 0.060, lift=0.024))
                dot.append(W._disc((x, y, z), n, 0.0, 0.032, lift=0.027))
                falling.append((slug_v + np.array([x, y, z + rng.uniform(0.0, 0.5)]) + OFF, slug_f))
            marks = m.Group(W.solid(rim, "#D5DCE6", metallic=0.5, roughness=0.35), W.unlit(dot, "#2A313B")).shift(OFF)
            slugs = W.solid(falling, "#C3CBD6", metallic=0.65, roughness=0.32)
            land = 0.62 + (2.55 - 0.62) * b / (n_batch - 1)
            self.gap_batches.append(dict(land=land, marks=marks, level=None, slugs=Placed(slugs),
                                         wing=sum(part[i] == "wing" for i in order[b::n_batch]),
                                         tail=sum(part[i] == "tail" for i in order[b::n_batch])))
        # a tally beside the biggest part and beside the smallest: one disc a round
        t = np.linspace(0, 2 * np.pi, 21)[:-1]
        ring = lambda c, r, dz: c + np.c_[r * np.cos(t), r * np.sin(t), np.full(20, dz)]
        self.gap_tallies = []
        for name, at, px in (("wing", np.array([-2.35, -2.45, Z]) + OFF, (150, 1262)),
                             ("tail", np.array([1.75, -2.85, Z]) + OFF, (668, 1300))):
            total = sum(x[name] for x in self.gap_batches)
            discs = []
            for k in range(total):
                V, F_ = W.loft([ring(at, 0.30, 0.004 + 0.028 * k), ring(at, 0.30, 0.025 + 0.028 * k)])
                discs.append(W.solid((V[F_].reshape(-1, 3), np.arange(len(F_) * 3).reshape(-1, 3)),
                                     "#D5DCE6" if k % 2 else "#7F8A9C", metallic=0.5, roughness=0.35))  # one by one
            self.gap_tallies.append(dict(name=name, discs=discs, at=at, label=px))
        # the two parts, outlined as their tallies grow: the big one first
        def wing_edge(side):
            x = np.linspace(0.34, W.WING[-2, 0], 24)
            le, c = (np.interp(x, W.WING[:, 0], W.WING[:, k]) for k in (1, 2))
            pts = [(side * a, b) for a, b in zip(x, le)] + [(side * a, b - cc) for a, b, cc in zip(x[::-1], le[::-1], c[::-1])]
            return pts + pts[:1]

        def tail_edge():
            x = np.linspace(-W.TAIL_X, W.TAIL_X, 24)
            c = 0.66 - 0.2 * np.abs(x) / W.TAIL_X
            pts = [(a, W.TAIL_Y + cc / 2) for a, cc in zip(x, c)] + [(a, W.TAIL_Y - cc / 2) for a, cc in zip(x[::-1], c[::-1])]
            return pts + pts[:1]

        def outline(edges):
            parts = []
            for pts in edges:
                V = []
                for x, y in pts:
                    zs = [W.surface_z(float(x + dx), float(y + dy)) for dx in (-0.05, 0, 0.05) for dy in (-0.05, 0, 0.05)]
                    zs = [z for z in zs if z is not None]
                    V.append((x, y, (max(zs) if zs else 0.17) + 0.05))
                parts.append(W._tube_mesh(V, 0.028, 6))
            return Sheet(W.unlit(parts, Q("expected"), 1.0).shift(OFF))

        self.gap_parts = [(1.30, outline([wing_edge(1), wing_edge(-1)])), (1.95, outline([tail_edge()]))]

    # ── B04.3: the engines' share ───────────────────────────────────────────────────────
    def build_engines(self):
        skins, rings = [], []
        for side in (1, -1):
            skins.append(inflated(*W.nacelle_mesh(side), 0.016))
            skins.append(inflated(*W.revolve(side * W.ENG_X, W.ENG_Z, W.COWL, caps=False), 0.016))
            rings.append(W.engine_halo(side, color=Q("expected"), radius=0.45, tube_r=0.016, y=0.98))
        self.gap_engine_skin = Sheet(W.unlit(skins, Q("expected"), 0.4).shift(OFF))
        self.gap_engine_ring = [Sheet(r.shift(OFF)) for r in rings]
        # the bar: the whole target as 130 blocks, a column at a time
        w = BAR_PITCH * 0.80
        self.gap_columns = []
        for i in range(BAR_COLS):
            def column(color):
                parts = []
                for j in range(BAR_ROWS):
                    c = BAR + [(i - (BAR_COLS - 1) / 2) * BAR_PITCH, (j - (BAR_ROWS - 1) / 2) * BAR_PITCH, 0.09]
                    V, F_ = W.loft(list(W.box(*c, w, w, 0.14, 0.02)))
                    parts.append((V[F_].reshape(-1, 3), np.arange(len(F_) * 3).reshape(-1, 3)))
                V, F_ = W.join(parts)
                face = np.cross(V[F_[:, 1]] - V[F_[:, 0]], V[F_[:, 2]] - V[F_[:, 0]])
                face /= np.maximum(np.linalg.norm(face, axis=1, keepdims=True), 1e-12)
                tone = np.clip(0.58 + 0.42 * face[:, 2] + 0.12 * face[:, 0], 0.5, 1.0)  # bright tops, darker sides
                col = W.rgb(color) * np.repeat(tone, 3)[:, None]  # the vertices are three to a face
                return Placed(m.MeshMobject(V, F_, vertex_colors=np.c_[col, np.ones(len(V))]))

            self.gap_columns.append((column("#9AA6BA"), column(Q("expected")) if i < BAR_LIT else None))

    def build_rack(self):
        ring = W.box(*RACK, RACK_COLS * RACK_PITCH + 0.2, 3 * RACK_PITCH * 1.15 + 0.2, 0.16, 0.05)
        V, F_ = W.loft(list(ring))
        self.gap_tray = Placed(W.solid((V[F_].reshape(-1, 3), np.arange(len(F_) * 3).reshape(-1, 3)), "#2C3242", metallic=0.7, roughness=0.4))
        t = np.linspace(0, 2 * np.pi, 25)
        self.gap_sockets = []
        for p in SLOTS:
            circle = lambda q, dz: p + [0, 0, dz] + np.c_[q * np.cos(t), q * np.sin(t), 0 * t]
            discs = []
            for q, dz in ((0.11, 0.003), (0.062, 0.006)):
                vv = np.vstack([circle(q, dz), p + [0, 0, dz]])
                discs.append((vv, np.array([[i, i + 1, 25] for i in range(24)])))
            lip = W.loft([circle(0.14, 0.002), circle(0.118, 0.055), circle(0.1, 0.006)], closed=False, caps=False)
            self.gap_sockets.append(Placed(m.Group(W.unlit(discs[0], "#020608"), W.unlit(discs[1], Q("expected"), 0.85),
                                                   W.solid(lip, "#8C97A8", metallic=0.9, roughness=0.3))))
        # the empty places call: a ring opening out from each
        self.gap_calls = []
        for p in SLOTS[39:]:
            V_, Fa = W._disc((0, 0, 0), np.array([0.0, 0.0, 1.0]), 0.106, 0.138, k=24, lift=0.0)
            self.gap_calls.append((p, Placed(W.unlit((V_, Fa), "#A8F4FF", 0.9))))
        # the 39: each leaves one hole on an engine for one place in the rack
        engine = sorted((h for h in self.gap_hits if h["part"] == "engines"), key=lambda h: (h["p"][0], -h["p"][1]))
        self.gap_flyers = []
        for side in (-1, 1):
            mine = [(slot, h) for slot, h in enumerate(engine) if h["p"][0] * side > 0]
            for rank, (slot, h) in enumerate(mine):
                case, tip = W.bullet((0, 0, 0), h=0.34, r=0.075)
                mob = m.Group(W.solid(case, "#FFB82E", metallic=0.75, roughness=0.28), W.solid(tip, "#FFE29A", metallic=0.7, roughness=0.22))
                leave = 1.07 + 0.27 * rank / max(len(mine) - 1, 1)
                h["leaves"] = leave
                self.gap_flyers.append(dict(hit=h, slot=SLOTS[slot], leave=leave, rig=Placed(mob)))
        assert len(self.gap_flyers) == 39

    # ── the camera ──────────────────────────────────────────────────────────────────────
    @staticmethod
    def pinned_pose(cam):
        """(phi, theta, fpu, eye) of a camera given by its pin."""
        phi, theta, zoom, pin, screen = cam
        pin = np.asarray(pin, float) + OFF
        r, u = three.camera_basis(phi * DEG, theta * DEG)
        centre = pin - (screen[0] * r + screen[1] * u) / zoom
        return phi, theta, zoom * FD, centre - W.cam_basis(phi, theta)[2] * FD

    def hangar_camera(self, s):
        """From B04.2 on."""
        if s < B3:
            cam = mix(CAM_LAND, CAM_RAIN, ramp(s, B2, B3))
            cam = (float(lerp(CAM_LAND[0], CAM_RAIN[0], ramp(s, B2 - 0.05, B2 + 0.85))), *cam[1:])
        elif s < B3 + 2.0:
            cam = mix(CAM_RAIN, CAM_ENG, ramp(s, B3, B3 + 1.5))
        else:
            cam = mix(CAM_ENG, CAM_STILL, ramp(s, B3 + 2.0, B3 + 2.85))
        phi, theta, zoom, pin, screen = cam
        zoom += (PUSH_39 - CAM_STILL[2]) * ramp(s, B4 + 1.30, B4 + 1.42, "out3")
        return (*self.pinned_pose((phi, theta, zoom, pin, screen)), FD)

    @staticmethod
    def steered(a, b, e):
        """`e` of the way from camera a to camera b, steered by where the hero is on screen."""
        if e <= 0:
            return a
        if e >= 1:
            return b

        def seen(cam):
            phi, theta, fpu, eye = cam
            right, up, fwd = W.cam_basis(phi, theta)
            rel = OFF - eye
            depth = float(rel @ fwd)
            return depth, fpu * np.array([rel @ right, rel @ up]) / depth

        (d0, s0), (d1, s1) = seen(a), seen(b)
        phi, theta = float(lerp(a[0], b[0], e)), float(lerp(a[1], b[1], e))
        fpu = a[2] * (b[2] / a[2]) ** e
        depth = d0 * (d1 / d0) ** e
        screen = lerp(s0, s1, e)
        right, up, fwd = W.cam_basis(phi, theta)
        return phi, theta, fpu, OFF - fwd * depth - (right * screen[0] + up * screen[1]) * depth / fpu

    def entry_camera(self, s):
        """B04.1: out of S03's creep, down onto the hero, low for the rising wall, then up."""
        phi, theta, fpu, eye, focal = self.camera(self.t4 - self.t0)
        u = min(s, 0.8)
        eye = eye + np.array([0.0, 0.47 * (u - u * u / 1.6), 0.0])  # the creep dies away
        cam = self.steered((phi, theta, fpu, eye), self.pinned_pose(CAM_DIVE), ramp(s, *DIVE))
        cam = self.steered(cam, self.pinned_pose(CAM_LOW), ramp(s, *DROP))
        cam = self.steered(cam, self.pinned_pose(CAM_LAND), ramp(s, *SETTLE))
        phi, theta, fpu, eye = cam
        d = s - RISE[1]
        if 0 <= d < 0.14:  # the wall stops: the floor is felt
            eye = eye + np.array([0.0, 0.0, 0.14 * (1 - d / 0.14) * math.sin(2 * math.pi * d / 0.06)])
        return phi, theta, fpu, eye, float(lerp(focal, FD, ramp(s, *DIVE)))

    # ── the set going up ────────────────────────────────────────────────────────────────
    def apron_now(self, s, s3, turn):
        """What is left of the field: all of it, then what the wall has not yet hidden."""
        self.gap_ground.to(affine(shift=(0.0, 0.0, -0.04 if s >= FLOOR[0] else 0.0)))
        if s >= OUTSIDE:
            return []
        if s < CLEAR:
            shown = self.field(s3, turn)
            k = ramp(s, FLOOR[0] - 0.04, CLEAR - 0.02, "linear")
            if k > 0:
                for r in (0, 1):
                    if r not in self.bay:
                        continue
                    painted, chocks, rig, _ = self.bay[r]
                    level = int(round(6 * (1 - k)))
                    for mob, fades in painted:
                        if level:
                            mob.paint = mob.paint.but(texture=fades[level - 1])
                        else:
                            shown = [x for x in shown if x is not mob]
                    rig.place(affine(shift=(0.0, 0.0, -0.55 * k)))  # the chocks go down with the apron
            return shown
        shown = list(self.static[:-5])
        for r in sorted(self.back):
            if r < 2:
                continue
            if self.back[r]:
                plane, jits = self.back[r]
                h, away, side, pitch = (np.array(v) for v in zip(*[self.returned(r, s3, j) for j in jits]))
                shown += plane.place(h, away, turn if r < 3 else 0.0, pitch, side)
            if r in self.bay:
                painted, chocks, _, _ = self.bay[r]
                shown += [mob for mob, _ in painted] + [chocks]
        return shown + self.static[-5:]

    def hangar_now(self, s, phi, theta):
        shown = []
        if s < FLOOR[0]:
            return shown
        k = ramp(s, *FLOOR, "linear")
        if k < 1:
            level = min(int(k * 5), 4)
            self.gap_new_floor.paint = self.gap_new_floor.paint.but(texture=self.gap_floor_fade[level])
            shown.append(self.gap_new_floor)
        else:
            shown.append(self.gap_floor)
        if s >= 0.78:
            shown.append(self.gap_contacts)
        if s >= 1.50:  # the truss overhead comes down into place
            shown.append(self.gap_front_truss.to(affine(shift=(0.0, 0.0, 7.0 * (1 - ramp(s, 1.50, 1.92, "out3"))))))
        if s >= RISE[0] - 0.04:
            fresh = ramp(s, RISE[0] - 0.04, RISE[0] + 0.08) * (1 - 0.45 * ramp(s, RISE[1] + 0.1, RISE[1] + 0.8))
            self.gap_seam.paint = self.gap_seam.paint.but(texture=self.gap_seams[max(int(round(6 * fresh)) - 1, 0)])
            shown.append(self.gap_seam)
        for r in self.gap_risers:
            if s <= r["a"]:
                continue
            u = ramp(s, r["a"], r["b"])
            d = s - r["b"]
            settle = -0.035 * r["depth"] ** 0.6 * math.sin(math.pi * d / 0.16) if 0 < d < 0.16 else 0.0
            shown.append(r["rig"].to(affine(shift=(0.0, 0.0, -r["depth"] * (1 - u) + settle))))
        shown += [shade for t, shade in self.gap_drum_shades if s >= t + 0.1]
        for (t, rig, cone), pool in zip(self.gap_lamp_bodies, self.gap_pools):  # let down on their rods, then lit
            if s >= t:
                shown.append(rig.to(affine(shift=(0.0, 0.0, 6.0 * (1 - ramp(s, t, t + 0.34, "back"))))))
            if s >= t + 0.26:
                shown += [cone, pool]
        if s >= RISE[1]:
            shown.append(self.gap_spill)
        right, up, _ = W.cam_basis(phi, theta)
        for born, at, drift, size, v, mob in self.gap_dust:
            d = (s - born) / 0.6
            if not 0 <= d < 1:
                continue
            c = at + drift * 0.6 * (1 - (1 - d) ** 2)
            half = size * (0.35 + 0.9 * (1 - (1 - d) ** 2.5))
            mob.points = np.array([c - right * half + up * half, c + right * half + up * half,
                                   c + right * half - up * half, c - right * half - up * half])
            mob.paint = mob.paint.but(texture=self.gap_dust_tex[v][max(int(round(5 * (1 - d) ** 0.9)) - 1, 0)])
            shown.append(mob)
        return shown

    # ── the hero ────────────────────────────────────────────────────────────────────────
    def hero_matrix(self, s):
        turn = ramp(s, 0.2, 1.35)
        yaw = S3.YAW0 * (1 - turn)
        return affine(C.rz(yaw), OFF)

    def place_plane(self, s, M):
        self.body.place(M)
        s3 = self.t4 - self.t0  # S03's clock at our first frame
        phase = self.t0 + float(np.interp(s3, *self.prop_clock)) + float(np.interp(s, *self.gap_prop))
        turn = C.PROP_RATE * (phase - C.T_HERO1)
        for k, rig in enumerate(self.props):
            side = 1 if k < 3 else -1
            hub = (side * W.ENG_X, 1.40, W.ENG_Z)
            rig.place(then(affine(C.ry(-turn), about=hub), M))
        self.gear.place(M)
        self.gear_layer.show([self.gear.mob])

    def marks_at(self, s, M):
        """The marks on the skin (or lifted off it), as the beat has them."""
        shown = []
        lifted = None  # the height of the gold layer, while the hits are off the skin
        up = s - B2 - 0.02
        back = s - B4 - 0.15
        cover = 1.0
        if back >= 0.36:
            pass
        elif back >= 0:
            lifted = 1.5 * (1 - ramp(back, 0.0, 0.36, "in3"))
            cover = ramp(back, 0.0, 0.12)
        elif up >= 0:
            lifted = 1.0 * ramp(up, 0.0, 0.45, "out3") if up < 0.55 else False
            cover = 1 - ramp(up, 0.26, 0.55)
        if lifted is None:
            first = ramp(s, 0.2, 1.2)  # the hero's own holes shrink to the size of all 202
            for h in self.gap_hits:
                if not h["mine"] and s < h["count"]:
                    continue
                if s >= B4 and h.get("leaves") is not None and s - B4 >= h["leaves"]:
                    continue  # it has become a round
                k = float(lerp(R_HERO / R_HOLE, 1.0, first)) if h["mine"] else 1.0
                if 0 <= s - h["count"] < 0.14:
                    k *= pop((s - h["count"]) / 0.14, 1.1)
                about = h["p"] + h["n"] * 0.012
                shown.append(h["rig"].to(then(affine(np.eye(3) * k, about=about), M)))
        elif lifted is not False:
            if round(cover, 2) != self.gap_gold_cover:
                self.gap_gold_cover = round(cover, 2)
                for leaf in self.gap_gold.mob.submobjects:
                    leaf.set_fill(opacity=self.gap_gold_cover)
            self.gap_gold.place(then(M, affine(shift=(0.0, 0.0, lifted))))
            shown.append(self.gap_gold.mob)
        self.gap_holes.show(shown)

    # ── effects ─────────────────────────────────────────────────────────────────────────
    def gather(self, s, M, eye, fpu, right, up, fwd):
        shown = []
        if s > B2:
            return shown
        for k in self.gap_gather:
            h = k["hit"]
            if not k["start"] <= s < h["count"]:
                continue
            end = M[:, :3] @ (h["p"] + h["n"] * 0.15) + M[:, 3]
            ctrl = (k["over"] + end) / 2 + [0.0, 0.0, k["lift"]]

            def at(t):
                if t < k["away"]:
                    v = clip((t - k["start"]) / (k["away"] - k["start"]))
                    return lerp(k["source"], k["over"], 1 - (1 - v) ** 2)
                v = clip((t - k["away"]) / (h["count"] - k["away"])) ** 1.5
                return (1 - v) ** 2 * k["over"] + 2 * v * (1 - v) * ctrl + v * v * end

            p = at(s)
            go = p - at(s - 0.03)
            go = go / max(float(np.linalg.norm(go)), 1e-9)
            turn = clip((s - k["away"]) / 0.12)  # upright off the aircraft, then nose first
            axis = lerp([0.25 * k["spin"][0], 0.25 * k["spin"][1], 1.0], go, turn)
            axis = axis / max(float(np.linalg.norm(axis)), 1e-9)
            side = np.cross(axis, [0.0, 1.0, 0.3])
            side = side / max(float(np.linalg.norm(side)), 1e-9)
            R = np.column_stack([side, np.cross(axis, side), axis])
            size = (0.2 + 0.8 * ramp(s, k["start"], k["start"] + 0.14)) * (1 - 0.7 * ramp(s, h["count"] - 0.3, h["count"]))
            shown.append(k["rig"].to(affine(R * size, p)))
        for h in self.gap_hits:
            u = (s - h["count"]) / 0.2
            if not 0 <= u < 1:
                continue
            c = M[:, :3] @ (h["p"] + h["n"] * 0.09) + M[:, 3] - fwd * 0.1
            half = 0.20 * (1 - u) ** 1.4 + 0.004
            h["glow"].points = np.array([c - right * half + up * half, c + right * half + up * half,
                                         c + right * half - up * half, c - right * half - up * half])
            shown.append(h["glow"])
        return shown

    def rain(self, s):
        b = s - B2
        shown, skins = [], []
        fade = 1 - ramp(b, 2.78, 3.02)
        counts = {"wing": 0, "tail": 0}
        if 0.3 <= b < 3.02:
            for batch in self.gap_batches:
                u = (b - (batch["land"] - 0.24)) / 0.24
                if 0 <= u < 1:
                    shown.append(batch["slugs"].to(affine(shift=(0.0, 0.0, 4.2 * (1 - u)))))
                elif u >= 1:
                    for name in counts:
                        counts[name] += batch[name]
                    level = round(fade, 2)
                    if level != batch["level"]:
                        rim, dot = batch["marks"].submobjects
                        rim.set_fill(opacity=level)
                        dot.set_fill(opacity=round(level**3, 3))
                        batch["level"] = level
                    if level > 0:
                        shown.append(batch["marks"])
            for t, sheet in self.gap_parts:
                a = ramp(b, t, t + 0.14, "out3") * (1 - ramp(b, 2.78, 2.98))
                skins += sheet.at(a)
            sink = ramp(b, 2.76, 3.02, "in3")
            for tally in self.gap_tallies:
                n = counts[tally["name"]]
                if n and sink < 1:
                    shown += tally["discs"][: max(int(round(n * (1 - sink))), 0)]
        self.gap_rain.show(shown)
        return skins

    def engines(self, s):
        c, d = s - B3, s - B4
        skins = []
        if c >= 0.22:
            glow = ramp(c, 0.22, 0.50, "out3") * (1 - ramp(d, 0.0, 0.35))
            beat = 1 + 0.30 * math.sin(math.pi * clip((c - 0.95) / 0.35))  # "a quarter"
            skins += self.gap_engine_skin.at(0.42 * glow * beat)
            flash = math.sin(math.pi * clip((d - 1.02) / 0.40))  # the cowls speak as the rounds leave
            ring = ramp(c, 0.22, 0.50, "out3") * (1 - 0.45 * ramp(d, 0.0, 0.35) * (1 - flash))
            for sheet in self.gap_engine_ring:
                skins += sheet.at(ring)
        return skins

    def bar(self, s):
        c = s - B3
        shown = []
        if not 0.68 <= c < 2.85:
            self.gap_bar.show([])
            return
        for i, (grey, lit) in enumerate(self.gap_columns):
            t = 0.68 + 0.34 * i / (BAR_COLS - 1)
            if c < t:
                continue
            rise = ramp(c, t, t + 0.16, "back")
            on = lit is not None and c >= 1.05 + 0.05 * i
            # "So": the columns close up, slide back to the rack and sink into the tray
            fold = ramp(c, 2.02 + 0.006 * abs(i - 12), 2.55 + 0.006 * abs(i - 12))
            x = (i - (BAR_COLS - 1) / 2) * BAR_PITCH
            squeeze = np.diag([1.0, float(lerp(1.0, 0.92, fold)), float(max(rise * (1 - 0.92 * fold), 0.02))])
            hop = 0.14 * math.sin(math.pi * clip((c - (1.05 + 0.05 * i)) / 0.2)) if lit is not None else 0.0
            M = affine(squeeze, (x * 0.01 * fold, (RACK[1] - BAR[1]) * fold, hop + 0.5 * math.sin(math.pi * fold)),
                       about=(OFF[0] + x, BAR[1], Z))
            if c < 2.62 + 0.006 * abs(i - 12):
                shown.append((lit if on else grey).to(M))
        self.gap_bar.show(shown)

    def rack(self, s):
        c, d = s - B3, s - B4
        shown = []
        if c >= 2.2:
            k = ramp(c, 2.2, 2.7, "back")
            shown.append(self.gap_tray.to(affine(shift=(0.0, 0.0, -0.26 * (1 - k)))))
            for i, socket in enumerate(self.gap_sockets):
                t = 3.16 + 1.0 * i / 53
                if c < t:
                    continue
                u = clip((c - t) / 0.12)
                size = (0.3 + 0.7 * u) * (1 + 0.35 * math.sin(math.pi * u))
                if d >= 0 and i >= 39:
                    size *= 1 + 0.16 * math.sin(math.pi * clip((d - 1.62 - 0.006 * (i - 39)) / 0.22))
                shown.append(socket.to(affine(np.eye(3) * size, about=SLOTS[i])))
        self.gap_rack.show(shown)
        shown = []
        for f in self.gap_flyers:
            u = (d - f["leave"]) / 0.29
            if u < 0:
                continue
            h = f["hit"]
            start = h["p"] + h["n"] * 0.05 + OFF
            v = clip(u)
            k = v * v * (1.6 - 0.6 * v)  # slow out of the cowl, then down
            a = start + [0.0, -0.35, 0.65]  # up off the cowl
            b = f["slot"] + [0.0, 0.25, 0.85]  # and down on its place
            p = ((1 - k) ** 3 * start + 3 * k * (1 - k) ** 2 * a + 3 * k * k * (1 - k) * b + k**3 * f["slot"])
            size = 0.40 + 0.60 * ramp(v, 0.15, 0.75)
            hop = 0.09 * math.sin(math.pi * clip((u - 1) / 0.35))
            shown.append(f["rig"].to(affine(np.eye(3) * size, p + [0.0, 0.0, hop])))
        self.gap_rounds.show(shown)

    def calls(self, s):
        d = s - B4
        shown = []
        for i, (p, rig) in enumerate(self.gap_calls):
            u = (d - 1.62 - 0.006 * i) / 0.30
            if u >= 0:  # one ring opens out and settles on the lip, where it stays
                size = 1 + 0.75 * math.sin(math.pi * clip(u))
                shown.append(rig.to(affine(np.eye(3) * size, p + [0.0, 0.0, 0.062 + 0.07 * math.sin(math.pi * clip(u))])))
        return shown

    # ── lights ──────────────────────────────────────────────────────────────────────────
    def set_lights(self, s, s3):
        k = ramp(s, *LIGHT)  # field > hangar
        d = s - B4
        dim = 1 - 0.4 * ramp(d, 0.45, 0.95)
        suns = []
        if k < 1:
            self.light(s3, 0.0)  # S03's sun and sky light
            self.key.intensity *= 1 - k
            self.edge.intensity *= 1 - k
            self.fill.intensity *= 1 - k
            suns += [self.key, self.edge] + ([self.fill] if k == 0 else [])  # eight lights at most
        if k < 0.5:
            self.field_env.intensity = float(lerp(0.55, 0.16, k))
            self.env.show([self.field_env])
        else:
            self.gap_env.intensity = float(lerp(0.55, 0.16, k) * dim)
            self.env.show([self.gap_env])
        if k > 0:
            # front key, daylight through the door, the two pendants, the cool fill. The door's light
            # waits for the lamps that shade it (it blows out the floor without them); theirs
            # come on as they settle
            up = (1.0, ramp(s, 1.86, 2.18), ramp(s, 1.86, 2.04), ramp(s, 1.93, 2.11), 1.0)
            for lamp, level, on_ in zip(self.gap_hangar_lights, self.gap_levels, up):
                lamp.intensity = float(level * k * dim * on_)
            suns += self.gap_hangar_lights
        self.gap_suns.show(suns)
        on = ramp(d, 0.45, 0.95)
        for lamp in self.gap_engine_lamps:
            lamp.intensity = float(2.6 * on)
        self.gap_lamps.show(self.gap_engine_lamps if on > 0.01 else [])

    # ── the overlays ────────────────────────────────────────────────────────────────────
    def words_at(self, px, py, key, make, alpha=1.0, size=1.0):
        mob, k = self.cached_word(("gap", key), lambda: make()), 1.0
        x, y = layout.to_units(px, py)
        was = self.gap_sizes.get(key, 1.0)
        if abs(size - was) > 1e-6:
            mob.scale(size / was)
            self.gap_sizes[key] = size
        mob.move_to([x, y, 0])
        self.fade(mob, alpha)
        return mob

    def captions_top(self, s):
        shown = []
        c, d = s - B3, s - B4
        # S03's counts leave; its "example numbers" stays, and moves as the numbers need room
        note_y = float(lerp(425, 622, ramp(c, 2.94, 3.18)))
        shown.append(self.words_at(470, note_y, "note",
                                   lambda: D.text("example numbers", "small", LOOK.highlight, "MEDIUM", stroke=4)))
        count = sum(1 for h in self.gap_hits if s >= h["count"])
        if count and s >= 1.22 and c < 2.98:
            def counter(n=count):
                a = D.text(str(n), 120, Q("hits"), "BOLD")
                b = D.text("hits", "label", Q("hits"), "BOLD", stroke=5)
                b.next_to(a, m.RIGHT, buff=0.22).align_to(a, m.DOWN)
                return m.VGroup(a, b)

            quiet = ramp(s - B2, 0.1, 0.4) * (1 - ramp(c, 0.0, 0.3))  # it steps back while the test runs
            alpha = ramp(s, 1.22, 1.34) * (1 - 0.62 * quiet) * (1 - ramp(c, 2.76, 2.96))
            shown.append(self.words_at(470, 330, ("n", count), counter, alpha=alpha,
                                       size=1 + 0.14 * math.sin(math.pi * clip((s - 1.66) / 0.2))))
        if 1.05 <= c < 2.98:
            shown.append(self.words_at(470, 520, "share",
                                       lambda: D.text("engines: 27% of the target", "small", Q("expected"), "BOLD", stroke=5),
                                       alpha=ramp(c, 1.05, 1.25) * (1 - ramp(c, 2.76, 2.96))))
        if c >= 3.0:
            x = ramp(c, 3.0, 3.18, "out3")
            shown.append(self.words_at(285, 312 + 30 * (1 - x), "expected",
                                       lambda: D.text("expected", 62, Q("expected")), alpha=x))
            shown.append(self.words_at(285, 545, "of",
                                       lambda: D.text("27% of 202", "small", Q("expected"), "BOLD", stroke=5), alpha=x))
        if s - B2 >= 1.2:  # which part each tally counts
            gone = 1 - ramp(s - B2, 2.76, 2.96)
            for tally, t in zip(self.gap_tallies, (1.30, 1.95)):
                a = ramp(s - B2, t, t + 0.18) * gone
                if a > 0:
                    word = "wings" if tally["name"] == "wing" else "tail"
                    shown.append(self.words_at(*tally["label"], ("tally", word),
                                               lambda w=word: D.text(w, "small", Q("expected"), "BOLD", stroke=5), alpha=a))
        sockets = sum(1 for i in range(54) if c >= 3.16 + 1.0 * i / 53)
        if sockets:
            shown.append(self.words_at(285, 432, ("e", sockets),
                                       lambda n=sockets: D.text(str(n), 170, Q("expected"), "BOLD"),
                                       size=1 + 0.12 * math.sin(math.pi * clip((c - 4.16) / 0.2))))
        if d >= 1.30:
            u = clip((d - 1.30) / 0.14)
            size = pop(u, 0.5)
            shown.append(self.words_at(660, 312, "seen", lambda: D.text("seen", 62, Q("hits")), alpha=clip((d - 1.30) / 0.06)))
            shown.append(self.words_at(660, 432, "39", lambda: D.text("39", 170, Q("hits"), "BOLD"),
                                       alpha=clip((d - 1.30) / 0.06), size=size))
        return shown

    # ── one instant ─────────────────────────────────────────────────────────────────────
    def at(self, t):
        s = t - self.t4
        s3 = t - self.t0
        phi, theta, fpu, eye, focal = self.entry_camera(s) if s < B2 else self.hangar_camera(s)
        self.aim(phi, theta, fpu, eye, focal)
        M = self.hero_matrix(s)
        self.place_plane(s, M)
        right, up, fwd = W.cam_basis(phi, theta)
        top = []
        x = max(s3 - (S3.FLY - 0.55), 0.0)
        turn = C.PROP_RATE * (x - 0.55 / 2)  # S03's front rows, still running
        self.set_lights(s, s3)
        self.field_layer.show(self.apron_now(s, s3, turn))
        self.gap_set.show(self.hangar_now(s, phi, theta))
        if s < 0.80:  # the soft patch every parked plane has, until the hangar's takes over
            if not self.hero_shade_layer.shown:
                V, tri, uv = F._quads([(HOME[0] - 0.15, HOME[1] - 0.25, 7.0, 5.4)], Z + 0.013)
                self.hero_shade_layer.show([W.textured(V, tri, uv, self.hero_shades[7], lit=False)])
        else:
            self.hero_shade_layer.show([])
        if s < OUTSIDE:
            self.sky(phi, theta, fpu, focal)
        else:
            self.card_layer.show([])
        self.marks_at(s, M)
        skins = self.rain(s) + self.engines(s)
        self.gap_skin.show(skins)
        self.bar(s)
        self.rack(s)
        self.gap_fx.show(self.gather(s, M, eye, fpu, right, up, fwd) + self.calls(s))
        if s < 0.3:  # S03's two counts lift away
            self.overlays(s3)
            old = [x for x in self.hud.shown if x is not self.words.get("note")]
            for mob in old:
                k = ramp(s, 0.02, 0.28, "in3")
                mob.shift(m.UP * 0.9 * k)
                self.fade(mob, 1 - k)
            top = old
        self.hud.show(top + self.captions_top(s))


class S04Gap(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        prev = self.load_state("S02Catch")
        st = self.load_state("S03Example")
        t0 = st["t_end"]
        C.drive(self, Gap(self, t0, prev["t_end"]), t0, st["carry"])
        for beat, start in (("B04.1", B1), ("B04.2", B2), ("B04.3", B3), ("B04.4", B4)):
            assert abs(self.time - start) < 0.08, f"{beat} starts at {self.time:.3f} s into the scene, not {start}"
            self.beat(beat)
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1
        end = t0 + self.time
        self.save_state(t_end=end, carry=t0 + frames / fps - end)
