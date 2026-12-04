"""S05 · The lost planes (B05.1-B05.3, from 32.02 s): the empty places in the rack ask "why so
few?"; the camera flies over the bomber and out through the open hangar door to the flight line,
where ghosts rise from the empty places, many with an engine burning; it climbs after them
through cloud (grey undersides, puffs at several depths sweeping past, the followed ghost a dim
shape inside, the tops dropping away) and comes out above a storm. The burning ghost falls back
into the cloud as five aircraft come on; they take one engine hit each and two go down; then twenty
take one fuselage hit each and one goes down.

Everything is a function of s, the time since the scene's start. The scene starts on s04_gap's
last frame (`S4.Gap`, continued past its own end). The two transitions are the user's choices
of 2026-11-26: "Fly out the door" and "Climb through cloud" (S02's cloud, run backwards).
The formation passes through the approved still `board/hero_s05.png` (board/lookdev.HeroS05).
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
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

import airfield as F
import hangar as H
import lookdev as D
import s04_gap as S4  # the hangar as S04 leaves it; after editing it, render with --force
import world as W
from kit import layout, three
from look import LOOK

S2 = S4.S3.S2
DEG = C.DEG
Q = C.Q
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then

Z = W.GROUND
OFF = S4.OFF

# ── times (s = seconds into the scene; beats and words from build/readthrough.json) ────────
B1, B2, B3 = 0.0, 3.69, 7.98
# B05.1
ASK = 0.25  # the empty places ask
COUNTS_OFF = (0.35, 0.75)  # S04's numbers lift away
FLIGHT = (0.42, 2.20)  # over the plane, out through the door, up to look along the flight line
DOOR_SWAP = (0.30, 0.55)  # the painted view through the door gives way to the real field
DAY = (0.78, 1.38)  # lamps > sun
CONES_OFF = 0.55
DIM = (1.75, 2.35)  # the apron dims
GHOSTS = 0.85  # the first ghost rises, seen through the doorway
FLARES = 2.00  # their engines light
FOLLOW = (2.72, 3.36)  # the camera tips up after the nearest ghost, until the apron is out of view
CLIMB = (2.90, 4.75)  # the cloud is drawn
SWAP = 3.62  # the sets change in full cloud
# B05.2
SOLID = (4.05, 4.75)  # the ghosts turn solid in formation
SETTLED = 4.75
SHOTS = (4.98, 5.14, 5.30, 5.46, 5.62)  # one engine hit each, "one engine hit"
BURN = 6.43  # "about 2 times in 5"
DIVED = 7.45
STAMP_25 = 6.73
FALL_AWAY = (7.62, 8.35)  # the two sink back into the cloud deck
# B05.3
PULL = (7.98, 8.90)
JOIN = (8.03, 8.14, 8.25)  # the newcomers come down into their places in three waves
JOINING = 0.55  # each
WAVES = (8.90, 9.04, 9.18, 9.32)  # one fuselage hit each, five at a time, the front ones first
DROP = 9.45
STAMP_20 = 9.58


def spot(dx, dy):
    return (S4.CORE + np.array([dx, dy, 0.0]))[:2]


def unit(v):
    return v / np.linalg.norm(v)


# ── cameras ────────────────────────────────────────────────────────────────────────────────
def door_flight():
    """s -> (phi, theta, fpu, eye): from S04's last view over the bomber, through the doorway
    (x -6.5..-3.4 off the hangar's middle, 13 deep), up to the view along the flight line."""
    phi0, theta0, fpu0, eye0 = S4.Gap.pinned_pose((*S4.CAM_STILL[:2], S4.PUSH_39, *S4.CAM_STILL[3:]))
    rel = eye0 - OFF
    #        s      eye (x, y off OFF; z)       phi    theta   fpu
    keys = [(0.20, rel, phi0, theta0, fpu0),
            (FLIGHT[0], rel, phi0, theta0, fpu0),
            (0.80, (-0.8, -13.0, 6.4), 76.0, -85.0, 20.0),
            (1.15, (-4.0, -2.4, 4.4), 89.0, -83.0, 17.5),
            (1.45, (-4.9, 7.0, 3.7), 91.0, -86.5, 16.0),
            (1.68, (-4.95, 13.2, 3.3), 86.0, -90.0, 14.5),
            (2.25, (-6.0, 14.2, 8.4), 68.0, -90.0, 15.0),
            (FOLLOW[0], (-6.35, 14.8, 8.2), 68.5, -90.0, 16.0),
            (FOLLOW[1], (-6.3, 17.0, 11.0), 121.0, -90.0, 16.0),
            (SWAP + 0.1, (-6.3, 17.6, 12.2), 125.0, -90.0, 16.0)]
    t = [k[0] for k in keys]
    cols = np.array([[*k[1], k[2], k[3], k[4]] for k in keys])
    path = PchipInterpolator(t, cols, axis=0)

    def at(s):
        x, y, z, phi, theta, fpu = path(min(max(s, t[0]), t[-1]))
        return float(phi), float(theta), float(fpu), np.array([x, y, z]) + OFF

    return at


STILL_CAM = (58.0, -74.0, 1.03)  # HeroS05
STORM_FD = 22.0
STORM_PIN = spot(-0.15, -0.35)


def storm_pose(s):
    """(phi, theta, zoom) above the storm."""
    e = ramp(s, SWAP, SETTLED)  # out of the cloud looking up a little, then over and down
    phi = float(lerp(96.0, 58.0, e))
    theta = float(lerp(-90.0, -74.0, e))
    zoom = float(lerp(0.91, 1.03, e))
    theta += 2.6 * max(min(s, PULL[0] + 0.4) - SETTLED, 0.0)  # the slow orbit
    k = ramp(s, *PULL)
    phi = float(lerp(phi, 56.0, k))
    theta = float(lerp(theta, -70.0, k)) + 0.8 * max(s - PULL[1], 0.0)
    zoom = float(zoom * (0.46 / zoom) ** k)
    return phi, theta, zoom


def storm_camera(s):
    phi, theta, zoom = storm_pose(s)
    r, u = three.camera_basis(phi * DEG, theta * DEG)
    centre = -(STORM_PIN[0] * r + STORM_PIN[1] * u) / zoom
    return phi, theta, zoom * STORM_FD, centre - W.cam_basis(phi, theta)[2] * STORM_FD


def ghost_mesh(V, T, view=(0.05, 0.92, -0.39), alpha=0.5):
    """An aircraft as a ghost: pale where the skin turns away from the viewer, deeper blue where
    it faces us, so it keeps its form though it is see-through."""
    P = np.asarray(V, float)[np.asarray(T)].reshape(-1, 3)
    faces = np.arange(len(P)).reshape(-1, 3)
    n = np.cross(P[1::3] - P[::3], P[2::3] - P[::3])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    edge = (1 - np.abs(n @ unit(np.array(view)))) ** 1.3
    top = np.clip(0.5 + 0.5 * n[:, 2], 0, 1)
    col = lerp(W.rgb("#1B8FBF"), W.rgb("#E6FDFF"), np.clip(0.75 * edge + 0.35 * top - 0.05, 0, 1)[:, None])
    col = np.repeat(col, 3, axis=0)
    return m.MeshMobject(P, faces, vertex_colors=np.c_[col, np.full(len(P), alpha)])


def place_at(s, px, py, d):
    """The world point drawn at reference pixel (px, py), `d` beyond the look-at depth, at s."""
    phi, theta, fpu, eye = storm_camera(s)
    right, up, fwd = W.cam_basis(phi, theta)
    x, y = layout.to_units(px, py)
    depth = STORM_FD + d
    return eye + fwd * depth + (right * x + up * y) * depth / fpu


# ── the formation ─────────────────────────────────────────────────────────────────────────
SCALE = 0.52  # one size for every aircraft over the storm; depth makes the far ones small


def far(size):
    """The depth at which an aircraft looks as big as the still's `size` one did."""
    return STORM_FD * (SCALE / size - 1)


# px, py, d: the still's three level ones (far, farther, big in front), then the two that go down
FIVE = [(290, 665, far(0.30 * 22 / 26)), (705, 615, far(0.27 * 22 / 28)), (415, 1170, far(0.55 * 22 / 20)),
        (225, 905, far(0.45)), (730, 890, far(0.52))]
DIVE_TO = {3: (255, 860, far(0.45)), 4: (695, 975, far(0.52))}  # the still's two
ENGINE_SIDE = (1, -1, -1, None, None)  # which engine each one's hit goes into
FRONT = 2  # the big one in front
ROWS = ((622, 5.0, 184), (755, 2.6, 194), (893, 0.2, 204), (1042, -1.6, 212), (1200, -3.2, 218))  # y, depth, spacing
GRID = [(480 + (c - 1.5) * sx + (30 if r % 2 else -30), y + (22 if c % 2 else -22), d + (0.7 if c % 2 else -0.7))
        for r, (y, d, sx) in enumerate(ROWS) for c in range(4)]
TIP = 15.0  # the twenty fly nose a little up, so that their wings read from this far
NEAR_ZOOM = 0.46
KEPT = {0: 1, 1: 3, 2: 17}  # where the three that fly on go in the twenty
THE_ONE = 5  # the one of twenty that goes down: high up, so its fall ends clear of the caption


SINK = (3.90, 4.70)  # the burning one falls back into the cloud as the five break out past it


def track_keys():
    """s -> (px, py, size) of the ghost we follow, from the apron up into the cloud: it never
    stops moving; we close on it, and above it peels off, falls back and is gone into the deck."""
    keys = np.array([(FOLLOW[0], 520, 640, 0.50), (3.05, 540, 740, 0.60), (FOLLOW[1], 515, 800, 0.70),
                     (SWAP, 480, 885, 0.84), (SINK[0], 520, 990, 0.78), (4.30, 700, 1170, 0.48),
                     (SINK[1], 820, 1290, 0.10)], float)
    return PchipInterpolator(keys[:, 0], keys[:, 1:], axis=0)


TRACK = track_keys()


def track(s):
    return tuple(float(v) for v in TRACK(min(max(s, FOLLOW[0]), SINK[1])))


def in_view(s, px, py):
    """A place in the twenty as it is seen at s: while the camera is still close, the formation is
    as much wider as its aircraft look bigger, so that they never crowd each other."""
    spread = max(storm_pose(s)[2] / NEAR_ZOOM, 1.0)
    return 482 + (px - 482) * spread, 900 + (py - 900) * spread


def front_turn(s):
    """The front one's attitude: nose up and banked as it climbs out of the cloud, then level."""
    e = 1 - ramp(s, SWAP, SETTLED)
    sway = 9.0 * math.sin(5.2 * (s - 3.0)) * ramp(s, 3.0, 3.3) * (1 - ramp(s, 4.2, SETTLED))
    return C.ry(3.0 * math.sin(1.9 * s + FRONT) + 24.0 * e + sway) @ C.rx(26.0 * e)


class Craft:
    """A bomber over the storm: body and spinning props on one pose, the hole it takes, and a
    blue skin that is all there is of it while it is still a ghost."""

    def __init__(self, k, hole=None, skin=False, hole_r=0.19):
        plane = W.bomber(prop_angle=0.3 + 1.1 * k)
        plane.scale(SCALE, about_point=m.ORIGIN)
        spin = {"#17181B", "#E3AE2E", "#C9CFDE"}
        props = [p for p in plane.submobjects if str(p.get_fill_color().to_hex()).upper()[:7] in spin]
        self.mob = plane
        self.body = C.Rig(m.Group(*[p for p in plane.submobjects if p not in props]))
        self.props = []
        for p in props:
            side = 1 if np.asarray(p.points)[:, 0].mean() > 0 else -1
            self.props.append((C.Rig(p), np.array([side * W.ENG_X, 1.40, W.ENG_Z]) * SCALE))
        self.hole = None
        if hole is not None:
            self.point = np.array(hole) * SCALE
            g = W.hits([hole], r=hole_r)
            g.scale(SCALE, about_point=m.ORIGIN)
            self.hole = C.Rig(g)
        self.skin = None
        if skin:
            leaves = [leaf for leaf in plane.family_members_with_points() if hasattr(leaf, "triangles")]
            V, T = W.join([(np.asarray(leaf.points), np.asarray(leaf.triangles).reshape(-1, 3)) for leaf in leaves])
            self.skin = S4.Sheet(ghost_mesh(*S4.inflated(V, T, 0.012), view=(0.35, 0.75, -0.56), alpha=0.7))
            self.skin_rig = C.Rig(self.skin.mob)
        self.phase = 0.13 * k

    def show(self, s, M, hit=False, ghost=0.0):
        self.body.place(M)
        turn = C.PROP_RATE * (s + self.phase)
        for rig, hub in self.props:
            rig.place(then(affine(C.ry(-turn), about=hub), M))
        out = [self.mob]
        if hit and self.hole is not None:
            self.hole.place(M)
            out.append(self.hole.mob)
        if self.skin is not None and ghost > 0.01:
            self.skin_rig.place(M)
            out += self.skin.at(0.75 * ghost)
        return out


class Cards:
    """A pool of textured quads that face the camera, re-used every frame."""

    def __init__(self):
        self.pool, self.n = [], 0

    def start(self):
        self.n = 0

    def put(self, tex, points):
        if self.n == len(self.pool):
            self.pool.append(C.quad_mob(tex))
        mob = self.pool[self.n]
        self.n += 1
        mob.points = np.asarray(points)
        mob.paint = mob.paint.but(texture=tex)
        return mob

    def face(self, tex, c, half_w, half_h, right, up):
        return self.put(tex, [c - right * half_w + up * half_h, c + right * half_w + up * half_h,
                              c + right * half_w - up * half_h, c - right * half_w - up * half_h])

    def strip(self, tex, a, b, width, fwd):
        """From a (the texture's bottom) to b (its top), turned to the camera."""
        side = np.cross(b - a, fwd)
        side = side / max(float(np.linalg.norm(side)), 1e-9) * width / 2
        return self.put(tex, [b - side, b + side, a + side, a - side])


class Lost(S4.Gap):
    def __init__(self, scene, t5, t4, t3):
        super().__init__(scene, t4, t3)  # S04's director, whose own clock runs from t4
        self.t5 = t5
        self.lost_far = C.Layer()  # cloud behind the aircraft
        self.lost_door = C.Layer()
        self.lost_ghosts = C.Layer()
        self.lost_planes = C.Layer()
        self.lost_fx = C.Layer()
        self.lost_lamps = C.Layer()
        scene.add(self.lost_far.group, self.lost_door.group, self.lost_ghosts.group, self.lost_planes.group, self.lost_fx.group,
                  self.lost_lamps.group)
        self.cards = Cards()
        self.exit_at = door_flight()
        self.hero_mobs = [x for x in scene.mobjects if self.body.mob.submobjects[0] in x.submobjects]
        assert len(self.hero_mobs) == 1
        self.hero_in = True
        self.build_door()
        self.build_ghosts()
        self.build_textures()
        self.build_formation()
        self.build_cloud()

    # ── the door ────────────────────────────────────────────────────────────────────────
    def build_door(self):
        group = self.gap_risers[0]["rig"].mob  # room[1:12] first: the painted view is the eighth
        self.door_card = group.submobjects[7]
        assert getattr(self.door_card.paint, "texture", None) is not None, "hangar.py changed: re-index the door"
        group.remove(self.door_card)
        tex = np.array(self.door_card.paint.texture, float)
        self.door_fades = []
        for k in range(1, 7):
            a = tex.copy()
            a[..., 3] *= k / 7
            self.door_fades.append(W.frozen(a.astype(np.uint8)))
        self.door_full = self.door_card.paint.texture

    # ── the ghosts on the flight line ───────────────────────────────────────────────────
    def build_ghosts(self):
        rows, gone = F.rows(), sorted(F.missing())
        rng = np.random.default_rng([W.SEED, 501])
        c, s_ = np.cos(F.YAW), np.sin(F.YAW)
        R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
        full = W.bomber(prop_angle=0.35, gear=True)
        leaves = [leaf for leaf in full.family_members_with_points() if hasattr(leaf, "triangles")]
        full_V, full_T = W.join([(np.asarray(leaf.points), np.asarray(leaf.triangles).reshape(-1, 3)) for leaf in leaves])
        mini_V, mini_T = W.join(list(W.mini_parts()))
        mini_V = mini_V * 6.4 + np.array([0.0, 0.0, Z + 0.103 * 6.4])
        places = [(r, rows[r][i]) for r, i in gone if r >= 2]  # the two nearer ones are under the hangar
        burning = set(rng.permutation(len(places))[: round(0.7 * len(places))].tolist())
        near = np.array([-6.8, 24.0, 0.0]) + OFF  # the first to rise: straight ahead of the door
        self.ghosts = []
        for k, (r, p) in enumerate(places):
            V, T = (full_V, full_T) if r < 6 else (mini_V, mini_T)
            V = V @ R.T
            mob = ghost_mesh(V + p, T)
            away = float(np.linalg.norm((p - near)[:2]))
            born = GHOSTS + 0.05 + min(away / 110.0, 0.9) + float(rng.uniform(0, 0.12))
            engines = []
            if k in burning:
                side = 1 if rng.random() < 0.5 else -1
                engines = [R @ np.array([side * W.ENG_X, 0.75, W.ENG_Z + 0.2])]
            self.ghosts.append(dict(p=p, rig=S4.Placed(mob), mob=mob, level=None, born=born, engines=engines,
                                    flare=FLARES + float(rng.uniform(0, 0.55)), wobble=float(rng.uniform(0, 6.3))))
        self.followed = min(self.ghosts, key=lambda g: float(np.linalg.norm((g["p"] - near)[:2])))
        side = 1
        self.followed["engines"] = [R @ np.array([side * W.ENG_X, 0.75, W.ENG_Z + 0.2])]
        self.followed["born"], self.followed["flare"] = GHOSTS, FLARES
        self.yaw = R

    def follow(self, s, g, M, phi, theta, fpu, eye):
        """The nearest ghost, which the camera goes up after: from where it floats onto its track
        (`track`), turning to fly away from us, drawn at the change of sets exactly as the front
        aircraft of the five is drawn then."""
        e = ramp(s, *FOLLOW)
        if e <= 0:
            return M
        right, up, fwd = W.cam_basis(phi, theta)
        c0 = np.array([0.0, 0.0, 0.1])
        c = g["p"] + c0
        free_at = M[:, :3] @ c + M[:, 3]
        free_turn = M[:, :3] @ self.yaw
        rel = free_at - eye
        depth0 = max(float(rel @ fwd), 3.0)
        x0, y0 = fpu * float(rel @ right) / depth0, fpu * float(rel @ up) / depth0
        px, py, size = track(s)
        x1, y1 = layout.to_units(px, py)
        depth1 = fpu / size
        x, y = lerp(x0, x1, e), lerp(y0, y1, e)
        depth = depth0 * (depth1 / depth0) ** e
        at = eye + fwd * depth + (right * x + up * y) * depth / fpu
        # as the storm camera will see the front one at the change
        sr, su, sf = W.cam_basis(*storm_pose(SWAP)[:2])
        seen = np.column_stack([sr, su, sf]).T @ front_turn(s)
        turned = np.column_stack([right, up, fwd]) @ seen
        R = Slerp([0, 1], Rotation.from_matrix([free_turn, turned]))(e).as_matrix()
        A = R @ self.yaw.T
        return np.column_stack([A, at - R @ c0 - A @ g["p"]])

    def ghosts_now(self, s, phi, theta, fpu, eye):
        right, up, fwd = W.cam_basis(phi, theta)
        shown, flames = [], []
        for g in self.ghosts:
            u = s - g["born"]
            if u <= 0 or s >= SWAP:
                continue
            rise = 2.5 * ramp(u, 0.0, 0.85, "out3") + 0.3 * max(u - 0.85, 0.0)
            climb = max(s - (FOLLOW[0] - 0.1) - 0.1 * math.sin(g["wobble"]) ** 2, 0.0)
            rise += 13.0 * climb**2
            nose = -14.0 * ramp(climb, 0.0, 0.45)  # noses up into the climb
            pivot = g["p"]
            tip = affine(C.rx(-nose), about=pivot)
            move = affine(shift=(0.0, 5.0 * climb**2, rise + 0.09 * math.sin(3.1 * s + g["wobble"])))  # up and away
            M = then(tip, move)
            if g is self.followed:
                M = self.follow(s, g, M, phi, theta, fpu, eye)
            level = round(0.62 * ramp(u, 0.0, 0.35), 2)
            if level < 0.01:
                continue
            if level != g["level"]:
                g["mob"].set_fill(opacity=level)
                g["level"] = level
            shown.append(g["rig"].to(M))
            a = ramp(s, g["flare"], g["flare"] + 0.18)
            if a > 0:
                for e in g["engines"]:
                    q = M[:, :3] @ (g["p"] + e) + M[:, 3] - fwd * 0.6
                    back = unit(M[:, :3] @ (self.yaw @ np.array([0.0, -1.0, 0.0])) + np.array([0.0, 0.0, 0.35]))
                    if g is self.followed:
                        back = self.trail(back, ramp(s, *FOLLOW), right, up, fwd)
                    self.engine_fire(s, q, back, a, 1.0, g["wobble"], right, up, fwd, flames)
        return shown, flames

    @staticmethod
    def trail(back, k, right, up, fwd):
        """Seen from behind, a true wake points into the lens and hides its own flame: turn it
        down the frame."""
        return unit(back * (1 - k) + unit(right * 0.42 - up * 0.90 + fwd * 0.10) * k)

    def engine_fire(self, s, q, back, a, k, wobble, right, up, fwd, flames):
        """A burning engine at q, its smoke streaming `back`; `a` how alight, `k` the aircraft's size."""
        beat = 1 + 0.18 * math.sin(23 * s + wobble)
        for j in range(5, 0, -1):  # smoke streaming from the cowl
            v = (j / 5 + 1.3 * s) % 1.0
            half = (0.3 + 0.9 * v) * a * k
            flames.append(self.cards.face(self.smoke[min(1 + int(v * 4), 4)][j % 3], q + back * (0.6 + 3.2 * v) * k,
                                          half, half, right, up))
        for j, (long, wide) in enumerate(((2.3, 0.95), (1.5, 0.7))):
            flames.append(self.cards.strip(self.flames[(int(s * 14 + wobble) + 3 * j) % 8], q - back * 0.15 * k,
                                           q + back * long * a * beat * k, wide * a * k, fwd))
        flames.append(self.cards.face(self.flare_tex, q, 0.5 * a * beat * k, 0.5 * a * beat * k, right, up))

    # ── textures ────────────────────────────────────────────────────────────────────────
    def build_textures(self):
        self.flare_tex = W.glow_texture(Q("danger"), 0.95)
        self.ask_tex = W.glow_texture(Q("expected"), 0.9)
        self.flash_tex = W.glow_texture("#FFE9C4", 0.95)
        yy, xx = np.mgrid[-1:1:128j, -1:1:128j]
        r = np.hypot(xx, yy)
        self.core_texs = []
        for v in range(4):  # a lumpy ball of fire round a white middle, never the same twice
            coarse, fine = (W.fbm(128, 128, cell, 680 + 7 * v + cell, 3) for cell in (32, 12))
            k = r + 1.3 * (coarse - coarse.mean()) + 0.7 * (fine - fine.mean())
            warm = np.clip((k - 0.16) / 0.34, 0, 1)[..., None]
            core = np.array([255, 250, 228.0]) * (1 - warm) + np.array([240, 108, 22.0]) * warm
            alpha = np.clip((0.72 - k) / 0.22, 0, 1) * np.clip((1 - r) / 0.2, 0, 1)
            self.core_texs.append(W.frozen(np.dstack([core, alpha * 255]).astype(np.uint8)))
        self.flames = [D.flame_tongue(j) for j in range(8)]
        self.smoke = [[D.smoke_puff(k, v) for v in range(3)] for k in range(5)]
        streak = np.array(D.streak_texture(), float)
        red = W.rgb(Q("danger")) * 255
        heat = streak[..., :3].mean(-1, keepdims=True) / 255
        white = np.clip((heat - 0.72) / 0.28, 0, 1)
        streak[..., :3] = red * (1 - white) + 255 * white
        self.tracer_tex = W.frozen(streak.astype(np.uint8))

    # ── the formation ───────────────────────────────────────────────────────────────────
    def build_formation(self):
        points = W.hit_points()
        self.five = []
        for k in range(5):
            if k < 3:
                side = ENGINE_SIDE[k]
                hole = [q for q in points["engines"] if q[0] * side > 0 and q[1] > 0.3][3 + k]
            else:
                side = 1 if k == 3 else -1  # the diving pair: the engine on the outer side
                turn = self.dive_turn(k)
                right, up, _ = W.cam_basis(*storm_pose(DIVED)[:2])
                outer = -1 if k == 3 else 1
                side = int(np.sign(turn[:, 0] @ (right * outer + up * 0.5)))
                hole = [q for q in points["engines"] if q[0] * side > 0 and q[1] > 0.3][k]
            self.five.append(Craft(k, hole=hole, skin=True))
            self.five[-1].side = side
        self.lost_one = Craft(FRONT, skin=True)  # the ghost we follow, once we are over the storm
        spine = sorted(points["fuselage"], key=lambda p: p[1])
        rng = np.random.default_rng([W.SEED, 502])
        picks = [p for p in spine if -1.6 < p[1] < 0.9]
        self.twenty = []
        order = [i for i in range(20) if i not in KEPT.values()]
        nearest_first = sorted(order, key=lambda i: (-(i // 4), i % 4))
        for j, slot in enumerate(order):
            hole = picks[int(rng.integers(len(picks)))]
            craft = Craft(5 + j, hole=hole, hole_r=0.23)
            craft.bank = float(rng.uniform(-9, 9))
            craft.slot = slot
            wave = nearest_first.index(slot) * len(JOIN) // len(order)  # the near rows pass down first
            craft.start = JOIN[wave] + float(rng.uniform(0, 0.05))
            self.twenty.append(craft)
        self.kept_holes = {}
        for k, slot in KEPT.items():  # the three that flew on take their fuselage hit too
            p = picks[int(rng.integers(len(picks)))]
            g = W.hits([p], r=0.23)
            g.scale(SCALE, about_point=m.ORIGIN)
            self.kept_holes[k] = (C.Rig(g), np.array(p) * SCALE)
        front_first = sorted(range(20), key=lambda i: (-(i // 4), i % 4))
        self.shot_order = {slot: rank for rank, slot in enumerate(front_first)}
        self.storm_env = m.EnvironmentLight(W.sky_hdr("storm"), intensity=0.42)
        self.fires = [m.PointLight(m.OUT * 3, color="#FF8A2A", intensity=0.0, radius=1.4) for _ in range(2)]

    @staticmethod
    def dive_turn(k):
        """The still's attitude for the two that go down: banked so the wings read, nose low."""
        right, up, fwd = W.cam_basis(*storm_pose(DIVED)[:2])
        side = -1 if k == 3 else 1
        nose = unit(right * -side * 0.62 - up * 0.52 + fwd * 0.45)  # diving toward the middle
        back = unit(-fwd * 0.72 + up * 0.62 + right * side * 0.30)
        back = unit(back - nose * (back @ nose))
        return np.column_stack([np.cross(nose, back), nose, back])

    def five_pose(self, s, k):
        """(M, screen spot) of one of the five."""
        px, py, d = FIVE[k]
        bob = math.sin(2.3 * s + 1.7 * k)
        arrive = 1 - ramp(s, SWAP, SETTLED, "out3")  # they come on from the climb
        py = py + 7.0 * bob + (130 * arrive if k != FRONT else 0.0)
        if k == FRONT:  # it overtakes us, coming up out of the cloud tops from below
            late = 1 - ramp(s, SINK[0], SETTLED, "out3")
            px, py, d = px - 300 * late, py + 900 * late, d - 4.0 * late
        roll = 3.0 * math.sin(1.9 * s + k)
        climbing = 1 - ramp(s, SWAP, SETTLED)
        R = C.ry(roll + 15.0 * climbing) @ C.rx(20.0 * climbing) if k != FRONT else front_turn(s)
        if k in DIVE_TO:
            side = -1 if k == 3 else 1
            e = ramp(s, BURN + 0.04, DIVED, "smooth")
            tx, ty, td = DIVE_TO[k]
            px, py, d = lerp(px, tx, e), lerp(py, ty, e), lerp(d, td, e)
            turn = self.dive_turn(k)
            R = Slerp([0, 1], Rotation.from_matrix([R, turn]))(ramp(s, BURN, DIVED - 0.1)).as_matrix()
            creep = clip((s - DIVED) / (FALL_AWAY[0] - DIVED))
            py = py + 34 * creep
            gone = ramp(s, *FALL_AWAY, "in3")  # away and down into the deck, behind which they vanish
            px, py, d = px - side * 45 * gone, py + 230 * gone, d + 105 * gone
        else:
            kick = s - SHOTS[k]
            if 0 <= kick < 0.35:  # the hit shakes it
                R = C.ry(11 * math.sin(kick * 28) * (1 - kick / 0.35)) @ R
            slot = KEPT[k]
            e = ramp(s, PULL[0], PULL[1])
            gx, gy, gd = GRID[slot]
            gx, gy = in_view(s, gx, gy + 6.0 * bob)
            px, py, d = lerp(px, gx, e), lerp(py, gy, e), lerp(d, gd, e)
            R = C.rx(TIP * e) @ R
            py, d = self.fly_on(s, py, d)
        return affine(R, place_at(s, px, py, d)), (px, py, d)

    def twenty_pose(self, s, craft):
        """From above the frame and far off in the haze, down into its place. While the camera is
        still close they are as much farther off as aircraft look bigger, so that every one is in
        view from the top edge on and none crowds another."""
        gx, gy, gd = GRID[craft.slot]
        k = craft.slot
        e = ramp(s, craft.start, craft.start + JOINING, "out3")
        px = lerp(480 + (gx - 480) * 0.6, gx, e)
        py = lerp(-260 + (gy - 622) * 0.25, gy + 6.0 * math.sin(2.3 * s + 1.7 * k), e)
        spread = max(storm_pose(s)[2] / NEAR_ZOOM, 1.0)
        d = min((STORM_FD + gd) * spread * (1 + 0.9 * (1 - e)) - STORM_FD, 85.0)
        R = C.rx(TIP - 14.0 * (1 - e)) @ C.ry(craft.bank + 3.0 * math.sin(1.9 * s + k))
        return px, py, d, R

    @staticmethod
    def fly_on(s, py, d):
        """The nineteen draw ahead and away while the one drops out below them."""
        e = ramp(s, DROP + 0.05, DROP + 1.0)
        return py - (80 + 0.14 * (py - 622)) * e, d + 5.0 * e  # up and closer together, leaving room below

    def falling(self, s, px, py, d, R):
        """The one of the twenty that goes down: it rolls, drops its nose and falls out of the
        formation toward us, growing as the others draw away; it stays above the caption."""
        u = max(s - DROP, 0.0)
        e = ramp(u, 0.0, 0.45)
        R = C.ry(-55 * e - 28 * u) @ C.rx(-30 * e) @ R
        px = px + 35 * u  # down into the gap in the rows below
        py = py + 255 * u + 90 * u**2
        d = lerp(d, -7.5, ramp(u, 0.0, 0.8))  # out of the formation, toward us
        return px, py, d, R

    # ── effects over the storm ──────────────────────────────────────────────────────────
    def tracer(self, s, hit_at, target, width, right, up, fwd, shown):
        """A short, thick tracer round coming down from high on the right, a lit head on it."""
        u = (s - (hit_at - 0.2)) / 0.2
        if not 0 <= u < 1:
            return
        way = unit(right * 0.62 + up * 0.78)  # toward where it was fired from
        head = target + way * 4.2 * (1 - u)
        shown.append(self.cards.strip(self.tracer_tex, head + way * min(4.2 * u + 0.2, 1.3), head, width, fwd))
        shown.append(self.cards.face(self.flash_tex, head - fwd * 0.05, width * 0.35, width * 0.35, right, up))

    def burst(self, s, hit_at, point, size, right, up, fwd, shown, heavy=False):
        """Where it lands: a flash, bits of metal thrown off, and a puff that hangs a moment.
        `heavy`: a hard white core for three frames, to be seen on an aircraft far off."""
        d = s - hit_at
        if not 0 <= d < 0.75:
            return
        v = d / 0.75
        c = point - fwd * 0.5
        if heavy and d < 0.11:
            half = size * (0.74 - 1.4 * d)
            tex = self.core_texs[int(hit_at * 1000 + d * 30) % 4]
            shown.append(self.cards.face(tex, c - fwd * 0.12, half, half * 0.82, right, up))
        shown.append(self.cards.face(self.smoke[min(1 + int(v * 4), 4)][1], c + up * 0.5 * v, size * (0.35 + 0.55 * v),
                                     size * (0.35 + 0.55 * v), right, up))
        u = d / 0.32
        if u >= 1:
            return
        half = size * (0.35 + 0.65 * min(u * 3, 1)) * (1 - u) ** 0.8
        shown.append(self.cards.face(self.flash_tex, c - fwd * 0.05, half, half, right, up))
        for j in range(8):
            a = j * 2.4 + hit_at * 7
            way = right * math.cos(a) + up * math.sin(a)
            q = c + way * size * (0.2 + (1.2 + 0.25 * (j % 3)) * u) - up * 0.7 * u * u
            bit = size * 0.11 * (1 - u)
            shown.append(self.cards.face(self.smoke[0][j % 3], q, bit, bit, right, up))
            shown.append(self.cards.strip(self.tracer_tex, q - way * size * 0.4 * (1 - u), q, size * 0.1, fwd))

    def burning(self, s, born, M, craft, outer, right, up, fwd, shown, count, reach=1.0):
        """Flame from an engine and the smoke streaming from it, as in the still."""
        age = s - born
        if age <= 0:
            return None
        start = M[:, :3] @ (np.array([craft.side * W.ENG_X, 0.62, 0.22]) * SCALE) + M[:, 3]
        away = unit(right * outer + up * 0.85)
        across = unit(right * -outer * 0.85 + up * 1.0)
        grow = ramp(age, 0.0, 0.75, "out3") * reach
        puffs = []
        for j in range(count):
            u = (j / count + 0.55 * age) % 1.0
            if u > grow / max(reach, 1e-6):
                continue
            noise = np.array([math.sin(j * 12.9898 + k * 4.1) for k in range(3)])
            c = start + (away * (0.30 + 2.7 * u * reach) + up * 0.35 * u**2 + noise * (0.03 + 0.17 * u)) - fwd * 0.05 * (j % 3)
            size = (0.15 + 0.55 * u) * (0.8 + 0.4 * abs(math.sin(j * 7.7))) * ramp(age, 0.0, 0.2)
            size *= clip(u / 0.05) * (1 - 0.35 * ramp(u, 0.75, 1.0))
            puffs.append((float(c @ fwd), c, size, self.smoke[min(int(u * 5), 4)][j % 3]))
        for _, c, size, tex in sorted(puffs, key=lambda p: -p[0]):
            shown.append(self.cards.face(tex, c, size / 2, size / 2, right, up))
        lick = ramp(age, 0.0, 0.16, "back")
        for j, (spread, long, wide) in enumerate(((0.0, 1.55, 0.46), (0.10, 1.15, 0.34), (-0.12, 1.0, 0.30), (0.02, 0.7, 0.36))):
            beat = 1 + 0.16 * math.sin(31 * s + 2.1 * j + outer)
            base = start - away * 0.08 + across * spread * 0.9 - fwd * (0.30 + 0.02 * j)
            tip = base + (away * long + across * spread * 1.4) * lick * beat * reach
            shown.append(self.cards.strip(self.flames[(j + (outer > 0) * 4 + int(s * 15)) % 8], base, tip, wide * lick * reach, fwd))
        if age < 0.3:
            half = 0.9 * (1 - age / 0.3) * reach + 0.01
            shown.append(self.cards.face(self.flash_tex, start - fwd * 0.6, half, half, right, up))
        return start

    # ── the storm sky and its light ─────────────────────────────────────────────────────
    def storm_sky(self, s, phi, theta, zoom):
        sky, view = W.SKIES["storm"]
        view = dict(view)
        h0 = view["heading"]
        view["heading"] = round(h0 - 0.55 * (theta - STILL_CAM[1]), 3)
        view["pitch"] = round(view["pitch"] + 0.5 * (STILL_CAM[0] - phi), 3)
        along = np.radians(h0 + STILL_CAM[1] + 90)
        d = C.DRIFT * (s - SETTLED)
        drift = (round(float(d * np.sin(along)), 4), round(float(d * np.cos(along)), 4))
        self.paint_card(self.cached_sky(sky, view, drift))
        self.place_card(phi, theta, zoom, STORM_FD, 90.0)
        self.card_layer.show([self.card])

    def storm_lights(self, theta):
        sky, view = W.SKIES["storm"]
        right, _, fwd = W.cam_basis(90, theta)
        ahead = unit(fwd)
        side = np.sign((sky.sun_az - view["heading"] + 180) % 360 - 180)
        warm = m.ManimColor(sky.sun[0])
        for lamp, az, el, power in ((self.key, 108, 30, 1.7), (self.edge, 40, 14, 1.87), (self.fill, -40, -55, 0.3)):
            a, e = np.radians(side * az), np.radians(el)
            lamp.move_to((right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8)
            lamp.intensity = float(power)
        self.key.light_color = warm
        self.edge.light_color = warm
        self.key.shadows = False  # the one shadow map cannot hold twenty: smoke blacks out neighbours
        self.gap_suns.show([self.key, self.edge, self.fill])
        self.env.show([self.storm_env])
        self.gap_lamps.show([])

    # ── B05.1: out of the hangar ────────────────────────────────────────────────────────
    def exit_lights(self, s, s3):
        h = 1 - ramp(s, *DAY)  # 1 in the hangar's light
        dim = 1 - 0.50 * ramp(s, *DIM)
        suns = []
        if h < 1:
            self.light(s3, 0.0)  # S03's sun and sky light
            for lamp, k in ((self.key, dim), (self.edge, dim), (self.fill, dim)):
                lamp.intensity *= (1 - h) * k
            suns += [self.key, self.edge] + ([self.fill] if h == 0 else [])  # eight lights at most
        if h > 0.5:
            self.gap_env.intensity = float(lerp(0.55, 0.16, h) * lerp(1.0, 0.6, h))  # S04 ends at 0.16 x 0.6
            self.env.show([self.gap_env])
        else:
            self.field_env.intensity = float(lerp(0.55, 0.16, h * 0.6) * (1 - 0.45 * ramp(s, *DIM)))
            self.env.show([self.field_env])
        if h > 0:
            # the daylight lamp in the doorway goes first: without the painted view behind it, it
            # floods the floor
            up = (1.0, 1 - ramp(s, 0.05, DOOR_SWAP[0]), 1.0, 1.0, 1.0)
            for lamp, level, on_ in zip(self.gap_hangar_lights, self.gap_levels, up):
                lamp.intensity = float(level * 0.6 * h * on_)
            suns += self.gap_hangar_lights
        self.gap_suns.show(suns)
        on = 1 - ramp(s, 0.35, 0.72)
        for lamp in self.gap_engine_lamps:
            lamp.intensity = float(2.6 * on)
        self.gap_lamps.show(self.gap_engine_lamps if on > 0.01 else [])

    def apron(self, s, s3, turn, inside):
        """The flight line beyond the hangar: the rows from the third on."""
        self.gap_ground.to(affine(shift=(0.0, 0.0, -0.04 if inside else 0.0)))
        if s < DOOR_SWAP[0] - 0.05:
            return []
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

    def field_card(self, phi, theta, fpu, focal, s):
        half_v = float(np.degrees(np.arctan(m.config.frame_height / 2 / fpu)))
        sky, view = W.SKIES["field"]
        view = dict(view, pitch=round(float(90 - phi), 2), half_v=round(half_v, 2))
        img = self.cached_sky(sky, view, (0.0, 0.0))
        k = 0.42 * ramp(s, *DIM)
        if k > 0:
            img = (img * (1 - k * np.array([1.0, 0.92, 0.72]))).astype(np.uint8)
        k = 0.45 * ramp(s, *FOLLOW)  # tipping up: a hazy daytime blue, not a flat navy overhead
        if k > 0:
            img = (img * (1 - k) + np.array([86, 134, 190.0]) * k).astype(np.uint8)
        self.place_card(phi, theta, fpu / focal, focal, 3200.0)
        self.paint_card(img)
        self.card_layer.show([self.card])

    def question(self, s, right, up):
        """The fifteen empty places ask: their rings open out twice."""
        shown = []
        for i, (p, rig) in enumerate(self.gap_calls):
            size, lift = 1.0, 0.0
            for t in (ASK, ASK + 0.30):
                u = (s - t - 0.012 * i) / 0.34
                if 0 < u < 1:
                    size += 0.8 * math.sin(math.pi * u)
                    lift += 0.2 * math.sin(math.pi * u)
            shown.append(rig.to(affine(np.eye(3) * size, p + [0.0, 0.0, 0.062 + lift])))
            glow = min((size - 1) / 0.8, 1.0)
            if glow > 0.05:
                shown.append(self.cards.face(self.ask_tex, p + [0.0, 0.0, 0.16 + lift], 0.34 * glow, 0.34 * glow, right, up))
        return shown

    def hero_present(self, on):
        if on != self.hero_in:
            (self.scene.add if on else self.scene.remove)(*self.hero_mobs)
            self.hero_in = on

    def exit_phase(self, s, s3, s4):
        phi, theta, fpu, eye = self.exit_at(s)
        focal = S4.FD
        self.aim(phi, theta, fpu, eye, focal)
        right, up, fwd = W.cam_basis(phi, theta)
        inside = eye[1] - OFF[1] < H.BACK + 0.1
        self.exit_lights(s, s3)
        x = max(s3 - (S4.S3.FLY - 0.55), 0.0)
        turn = C.PROP_RATE * (x - 0.55 / 2)
        self.field_layer.show(self.apron(s, s3, turn, inside))
        if s >= DOOR_SWAP[0] - 0.05:
            self.field_card(phi, theta, fpu, focal, s)
        else:
            self.card_layer.show([])
        self.hero_present(inside)
        hangar, door, skins = [], [], []
        if inside:
            M = self.hero_matrix(s4)
            self.place_plane(s4, M)
            self.marks_at(s4, M)
            hangar = self.hangar_now(s4, phi, theta)
            if s >= CONES_OFF:  # daylight: the lamps' cones and pools go out
                out = {id(cone) for _, _, cone in self.gap_lamp_bodies} | {id(p) for p in self.gap_pools}
                hangar = [x_ for x_ in hangar if id(x_) not in out]
            k = ramp(s, *DOOR_SWAP, "linear")
            if k < 1:
                level = int(round(7 * (1 - k)))
                if level >= 7:
                    self.door_card.paint = self.door_card.paint.but(texture=self.door_full)
                    door = [self.door_card]
                elif level:
                    self.door_card.paint = self.door_card.paint.but(texture=self.door_fades[level - 1])
                    door = [self.door_card]
            skins = self.engines(s4)
            self.bar(s4)
            self.rack(s4)
        else:
            self.gear_layer.show([])
            for layer in (self.gap_holes, self.gap_bar, self.gap_rack, self.gap_rounds):
                layer.show([])
        self.gap_set.show(hangar)
        self.lost_door.show(door)
        self.gap_skin.show(skins)
        self.hero_shade_layer.show([])
        self.gap_rain.show([])
        self.cards.start()
        ghosts, flames = self.ghosts_now(s, phi, theta, fpu, eye)
        self.lost_ghosts.show(ghosts)
        self.gap_fx.show(self.question(s, right, up) if inside else [])
        self.lost_fx.show(flames)
        self.lost_planes.show([])
        self.lost_lamps.show([])
        return phi, theta, fpu, eye

    # ── B05.2 and B05.3: over the storm ─────────────────────────────────────────────────
    def storm_phase(self, s):
        phi, theta, fpu, eye = storm_camera(s)
        zoom = fpu / STORM_FD
        self.aim(phi, theta, fpu, eye, STORM_FD)
        right, up, fwd = W.cam_basis(phi, theta)
        self.hero_present(False)
        for layer in (self.field_layer, self.gear_layer, self.hero_shade_layer, self.gap_set, self.gap_holes, self.gap_skin,
                      self.gap_rain, self.gap_bar, self.gap_rack, self.gap_rounds, self.gap_fx, self.lost_door,
                      self.lost_ghosts):
            layer.show([])
        self.storm_lights(theta)
        self.storm_sky(s, phi, theta, zoom)
        self.cards.start()
        planes, fx, fires = [], [], []
        ghost = 1 - ramp(s, *SOLID)
        screen = []
        for k, craft in enumerate(self.five):
            if (k in DIVE_TO and s >= FALL_AWAY[1]) or (k == FRONT and s < SINK[0]):
                continue
            M, where = self.five_pose(s, k)
            fuse = k < 3 and s >= self.shot_time(KEPT[k])
            planes += craft.show(s, M, hit=SHOTS[k] <= s < PULL[0] + 0.15, ghost=ghost)
            target = M[:, :3] @ (craft.point + [0, 0, 0.05]) + M[:, 3]
            self.tracer(s, SHOTS[k], target, 0.40 if k != 1 else 0.55, right, up, fwd, fx)
            self.burst(s, SHOTS[k], target, 0.75 if k != 1 else 0.95, right, up, fwd, fx)
            if k < 3:
                rig, p = self.kept_holes[k]
                t = self.shot_time(KEPT[k])
                target = M[:, :3] @ (p + [0, 0, 0.05]) + M[:, 3]
                self.tracer(s, t, target, 0.95, right, up, fwd, fx)
                self.burst(s, t, target, 1.35, right, up, fwd, fx, heavy=True)
                if fuse:
                    rig.place(M)
                    planes.append(rig.mob)
            else:
                # smoking from the hit, bursting into flame on the word
                outer = -1 if k == 3 else 1
                if SHOTS[k] + 0.08 <= s < BURN:
                    self.burning(s, SHOTS[k] + 0.08, M, craft, outer, right, up, fwd, fx, 14, reach=0.30)
                start = self.burning(s, BURN + 0.06 * (k - 3), M, craft, outer, right, up, fwd, fx, 100,
                                     reach=1 - 0.75 * ramp(s, FALL_AWAY[0] + 0.25, FALL_AWAY[1]))
                if start is not None:
                    fires.append((self.fires[k - 3], start, ramp(s, BURN, BURN + 0.2) * (1 - ramp(s, *FALL_AWAY))))
        if s < SINK[1]:
            self.lost_now(s, planes, fx, right, up, fwd)
        if s >= JOIN[0]:
            for craft in self.twenty:
                if s < craft.start:
                    continue
                px, py, d, R = self.twenty_pose(s, craft)
                one = craft.slot == THE_ONE
                if one and s >= DROP:
                    px, py, d, R = self.falling(s, px, py, d, R)
                else:
                    py, d = self.fly_on(s, py, d)
                t = self.shot_time(craft.slot)
                kick = s - t
                if 0 <= kick < 0.28 and not one:
                    R = C.ry(13 * math.sin(kick * 30) * (1 - kick / 0.28)) @ R
                M = affine(R, place_at(s, px, py, d))
                planes += craft.show(s, M, hit=s >= t)
                target = M[:, :3] @ (craft.point + [0, 0, 0.05]) + M[:, 3]
                self.tracer(s, t, target, 0.95, right, up, fwd, fx)
                self.burst(s, t, target, 1.35, right, up, fwd, fx, heavy=True)
                if one and s >= DROP:
                    craft.side = 1
                    start = self.burning(s, DROP, M, craft, 1, right, up, fwd, fx, 90, reach=1.5)
                    if start is not None:
                        fires.append((self.fires[0], start, ramp(s, DROP, DROP + 0.2)))
        self.lost_planes.show(planes)
        for lamp, start, level in fires:
            lamp.move_to(start + np.array([0.0, -0.45, 0.5]))
            lamp.intensity = float(0.55 * level)
        self.lost_lamps.show([lamp for lamp, _, level in fires if level > 0.01])
        self.lost_fx.show(fx)
        return phi, theta, fpu, eye

    def shot_time(self, slot):
        rank = self.shot_order[slot]
        return WAVES[rank // 5] + 0.012 * (rank % 5)

    def lost_now(self, s, planes, fx, right, up, fwd):
        """The ghost we followed, still burning: it banks away, drops its nose and sinks into the
        cloud, its flame and smoke going with it."""
        px, py, size = track(s)
        d = SCALE * storm_pose(s)[2] * STORM_FD / size - STORM_FD
        sink = ramp(s, SINK[0] - 0.15, SINK[1])
        R = C.ry(38 * sink) @ C.rx(-34 * sink) @ front_turn(s)
        M = affine(R, place_at(s, px, py, d))
        self.lost_one.body.place(M)  # posed, but not drawn: a ghost is its skin alone
        self.lost_one.skin_rig.place(M)
        alight = 1 - ramp(s, SINK[1] - 0.30, SINK[1])
        planes += self.lost_one.skin.at(0.72 * alight)
        if alight > 0.01:
            q = M[:, :3] @ (np.array([W.ENG_X, 0.75, W.ENG_Z + 0.2]) * SCALE) + M[:, 3] - fwd * 0.6 * SCALE
            # its wake lies behind it: below while it climbs, above and inboard once it falls
            way = unit(lerp(np.array([0.42, -0.90]), np.array([-0.86, 0.51]), sink))
            back = unit(right * way[0] + up * way[1] + fwd * 0.10)
            self.engine_fire(s, q, back, alight, SCALE, self.followed["wobble"], right, up, fwd, fx)

    # ── the cloud between the two ───────────────────────────────────────────────────────
    # windows cut from S02's two cloud sheets: sheet, left, top, right, bottom (frame fractions)
    CUTS = ((0, 0.03, 0.14, 0.97, 0.36), (0, 0.25, 0.29, 0.97, 0.53), (0, 0.04, 0.57, 0.75, 0.90),
            (0, 0.02, 0.42, 0.58, 0.68), (1, 0.54, 0.08, 0.98, 0.28), (1, 0.01, 0.12, 0.72, 0.42),
            (1, 0.03, 0.50, 0.72, 0.84))
    # each puff, as it is placed at the moment it is looked at: second, screen x, y, width
    # (reference pixels), depth, in front of the aircraft?, strength
    PUFFS = (
        # grey undersides that come down on us from overhead
        (3.20, 230, 170, 950, 30, False, 1.0), (3.22, 900, 330, 800, 36, False, 1.0),
        (3.34, 540, -40, 1250, 27, False, 1.0), (3.42, 90, 640, 720, 42, False, 0.95),
        (3.46, 960, 720, 660, 32, False, 0.95),
        # in among them: near ones sweep down past us, one of them across the aircraft
        (3.34, 1060, 230, 700, 12, True, 0.95), (3.44, -20, 380, 800, 11, True, 0.95),
        (3.56, 560, 800, 900, 11, True, 0.55), (3.64, -40, 1250, 1000, 10, True, 0.90),
        (3.72, 1180, 900, 760, 9, True, 0.85), (3.76, -90, 520, 760, 13, True, 0.80),
        (3.88, 40, 1500, 1000, 11, True, 0.90), (3.94, 1040, 1560, 900, 9, True, 0.90),
        # the tops, dropping away below as we come out
        (3.92, 760, 1330, 720, 30, False, 0.95), (4.04, 260, 1720, 950, 20, True, 0.95),
        (4.10, 860, 1640, 820, 24, False, 1.0), (4.16, 100, 1500, 700, 28, False, 1.0),
        (4.24, 640, 1820, 1000, 18, True, 0.95), (4.20, 60, 1860, 760, 22, False, 1.0))
    LENS = 1500.0  # reference pixels at depth 1
    FALL = (0.72, 0.55)  # how a puff moves toward us, down and nearer, per unit we climb

    def build_cloud(self):
        self.cloud = S2.Cloud(self.scene)  # added last: its layer is in front of everything
        w, h = self.cloud.size
        self.climbed = PchipInterpolator([CLIMB[0], 3.15, 3.40, 3.65, 3.90, 4.20, 4.60, 5.20],
                                         [0.0, 2.5, 8.0, 16.0, 24.0, 31.0, 36.0, 38.0])
        self.sprites = []
        for n, (sheet, u0, v0, u1, v1) in enumerate(self.CUTS):
            cut = self.cloud.sheets[sheet][int(v0 * h):int(v1 * h), int(u0 * w):int(u1 * w)]
            hh, ww = cut.shape[:2]
            yy, xx = np.mgrid[-1:1:hh * 1j, -1:1:ww * 1j]
            noise = W.fbm(hh, ww, max(ww // 5, 8), 660 + n, 4)
            r = np.hypot(xx, yy) + 0.9 * (noise - noise.mean())
            border = np.clip((1 - np.maximum(np.abs(xx), np.abs(yy))) / 0.18, 0, 1)  # no straight edge, ever
            alpha = np.clip(cut[..., 3] * 1.2, 0, 1) * np.clip((0.98 - r) / 0.42, 0, 1) * border
            solid = cut[..., 3] > 0.3
            col = np.where((cut[..., 3] > 0.15)[..., None], cut[..., :3], cut[..., :3][solid].mean(0))
            low = (0.35 + 0.40 * (yy + 1) / 2)[..., None]  # seen from below: shaded, darkest at the base
            under = col * np.array([0.78, 0.83, 0.92]) * (1 - low) + W.rgb("#4A5B76") * 255 * low
            top = col * np.array([0.95, 0.97, 1.0])
            self.sprites.append([Image.fromarray(np.dstack([np.clip(c, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
                                 for c in (under, top)])
        self.fog_noise = W.fbm(h * 3, w, max(w // 3, 8), 671, 4).astype(np.float32)
        self.fog_noise -= self.fog_noise.mean()
        self.far_card = C.quad_mob(W.frozen(np.zeros((h, w, 4), np.uint8)))

    def fog(self, s, climbed, light, strength):
        """The grey we are inside: never one flat tone, and streaming down past us."""
        w, h = self.cloud.size
        top = int(np.clip(2 * h - climbed * 0.05 * h, 0, 2 * h))
        n = self.fog_noise[top:top + h]
        base = lerp(W.rgb("#62748F"), W.rgb("#C6D0DD"), light) * 255
        col = np.clip(base + (n * 120)[..., None], 0, 255)
        a = np.clip(strength * (1 + 1.1 * n), 0, 1)
        return Image.fromarray(np.dstack([col, a * 255]).astype(np.uint8), "RGBA")

    def puffs(self, canvas, s, near, light):
        w, h = self.cloud.size
        k = w / 1080.0
        now = float(self.climbed(s))
        fall_y, fall_z = self.FALL
        seen = []
        for n, (t, sx, sy, wide, depth, front, strength) in enumerate(self.PUFFS):
            if front != near:
                continue
            then_ = float(self.climbed(t))
            z = depth + fall_z * (then_ - now)
            on = ramp(s, CLIMB[0] + 0.05, CLIMB[0] + 0.3) if t < 3.5 else ramp(s, t - 0.40, t - 0.18)
            gone = ramp(s, t + 0.24, t + 0.50)  # passed: it is below and behind us
            a = strength * on * clip((z - 3.0) / 3.0) * (1 - gone)
            if a < 0.02:
                continue
            y = (960 - sy) * depth / self.LENS + fall_y * (then_ - now)
            x = (sx - 540) * depth / self.LENS
            cx, cy = (540 + self.LENS * x / z) * k, (960 - self.LENS * y / z) * k
            seen.append((z, n, cx, cy, wide * depth / z * k, a))
        for z, n, cx, cy, wide, a in sorted(seen, reverse=True):
            under, top = self.sprites[n % len(self.sprites)]
            sw, sh = under.size
            tall = wide * sh / sw
            x0, y0 = cx - wide / 2, cy - tall / 2
            if x0 >= w or y0 >= h or x0 + wide <= 0 or y0 + tall <= 0:
                continue
            sprite = Image.blend(under, top, light)
            if n % 2:
                sprite = sprite.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            im = sprite.transform((w, h), Image.Transform.AFFINE,
                                  (sw / wide, 0, -x0 * sw / wide, 0, sh / tall, -y0 * sh / tall),
                                  Image.Resampling.BILINEAR)
            im.putalpha(im.getchannel("A").point(lambda v, a=a: int(v * a + 0.5)))
            canvas.alpha_composite(im)

    def cloud_card(self, layer, card, canvas, depth, eye, phi, theta, fpu, below):
        tex = np.array(canvas)
        if below is not None:  # on the ground side of the horizon there is no cloud, ever
            h = tex.shape[0]
            y = np.arange(h, dtype=np.float32) * 1920 / h
            tex[..., 3] = (tex[..., 3] * np.clip((below - 40 - y) / 240, 0, 1)[:, None]).astype(np.uint8)
        if tex[..., 3].max() < 3:
            layer.show([])
            return
        tex.flags.writeable = False
        right, up, fwd = W.cam_basis(phi, theta)
        c = eye + fwd * depth
        hw, hh = (x / 2 * depth / fpu * 1.01 for x in (m.config.frame_width, m.config.frame_height))
        card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh,
                                c + right * hw - up * hh, c - right * hw - up * hh])
        card.paint = card.paint.but(texture=tex)
        layer.show([card])

    def cloud_now(self, s, eye, phi, theta, fpu):
        """Up through the cloud: grey undersides come down from overhead, we are among them while
        the followed ghost is only a dim shape, and their tops drop away below us."""
        if not CLIMB[0] < s < CLIMB[1]:
            self.lost_far.show([])
            self.cloud.layer.show([])
            return
        w, h = self.cloud.size
        climbed = float(self.climbed(s))
        light = ramp(s, 3.55, 4.10)
        thick = float(np.interp(s, [3.22, 3.52, 3.72, 4.12], [0.0, 1.35, 1.35, 0.0]))  # behind: hides the change
        veil = float(np.interp(s, [3.36, 3.52, 3.72, 3.96], [0.0, 0.42, 0.42, 0.0]))  # in front of the ghost
        # the horizon, in reference pixels, while the apron may be in view
        below = None
        if s < SWAP and phi < 150:
            below = 960 + fpu * math.tan(math.radians(phi - 90)) * 1920 / m.config.frame_height
        far_ = Image.new("RGBA", (w, h))
        self.puffs(far_, s, False, light)
        if thick > 0:
            far_.alpha_composite(self.fog(s, climbed, light, thick))
        near = self.fog(s, climbed * 1.5, light, veil) if veil > 0 else Image.new("RGBA", (w, h))
        self.puffs(near, s, True, light)
        self.cloud_card(self.lost_far, self.far_card, far_, 70.0, eye, phi, theta, fpu, below)
        self.cloud_card(self.cloud.layer, self.cloud.card, near, 3.0, eye, phi, theta, fpu, below)

    # ── the overlays ────────────────────────────────────────────────────────────────────
    def words_now(self, s, s4):
        shown = []
        if s < COUNTS_OFF[1]:  # S04's numbers lift away, and the label that went with them
            old = self.captions_top(s4)
            k = ramp(s, *COUNTS_OFF, "in3")
            for mob in old:
                mob.shift(m.UP * 1.0 * k)
                self.fade(mob, 1 - k)
                shown.append(mob)

        def ratio(key, big, color, label, t, gone):
            if not t <= s < gone + 0.22:
                return
            left = 1 - ramp(s, gone, gone + 0.22)
            u = clip((s - t) / 0.16)
            shown.append(self.words_at(470, 340, (key, "big"), lambda: D.text(big, 180, color, "BOLD", stroke=4),
                                       alpha=clip((s - t) / 0.07) * left, size=S4.pop(u, 0.5)))
            shown.append(self.words_at(470, 478, (key, "sub"),
                                       lambda: D.text(label, "small", LOOK.text, "MEDIUM", stroke=3),
                                       alpha=ramp(s, t + 0.12, t + 0.30) * left))

        ratio("engine", "2 in 5", Q("danger"), "one engine hit · example estimate", STAMP_25, B3 - 0.06)
        ratio("fuselage", "1 in 20", LOOK.text, "one fuselage hit · example estimate", STAMP_20, 99.0)
        self.hud.show(shown)

    # ── one instant ─────────────────────────────────────────────────────────────────────
    def at(self, t):
        s = t - self.t5
        s4 = t - self.t4
        s3 = t - self.t0
        if s < SWAP:
            phi, theta, fpu, eye = self.exit_phase(s, s3, s4)
        else:
            phi, theta, fpu, eye = self.storm_phase(s)
        self.cloud_now(s, eye, phi, theta, fpu)
        self.words_now(s, s4)


class S05Lost(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        s2 = self.load_state("S02Catch")
        s3 = self.load_state("S03Example")
        st = self.load_state("S04Gap")
        t0 = st["t_end"]
        C.drive(self, Lost(self, t0, s3["t_end"], s2["t_end"]), t0, st["carry"])
        for beat, start in (("B05.1", B1), ("B05.2", B2), ("B05.3", B3)):
            assert abs(self.time - start) < 0.08, f"{beat} starts at {self.time:.3f} s into the scene, not {start}"
            self.beat(beat)
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1
        end = t0 + self.time
        self.save_state(t_end=end, carry=t0 + frames / fps - end)
