"""newton-moon hero stills, round 2: realistic props (props.py), ideas as solid props.

    python -m kit.stills videos/newton-moon/board/heroes.py HeroS01 end videos/newton-moon/board/hero2_s01.png
    ... HeroS02, HeroS03Fire, HeroS03, S04Left, S04Right, HeroS04, HeroS05
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import props as P
from kit import captions, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = "#000000"
DEG = m.DEGREES
X, Q = LOOK.extra, LOOK.q
O, S = X["orchard"], X["space"]


def dirn(az, el):
    a, e = az * DEG, el * DEG
    return np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])


def aim(scene, eye, target, zoom, screen=(0.0, 0.0)):
    """Camera at `eye` looking at `target` (drawn at `screen`); zoom is the lens."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    fd = float(np.linalg.norm(d))
    d /= fd
    scene.set_camera_orientation(phi=float(np.arccos(d[2])), theta=float(np.arctan2(d[1], d[0])), zoom=zoom,
                                 focal_distance=fd)
    three.pin_to_screen(scene, target, np.array([*screen, 0.0])[:2])
    return d  # toward the camera


def caption(scene, text):
    scene.add_fixed_in_frame_mobjects(captions.chunk_mobject(text.split(), None, LOOK.captions))


def letter(text, color, size=52):
    L = X["lettering"]
    t = m.Text(text, font=L["font"], weight=m.BOLD, font_size=size, color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


# ── orchard world ───────────────────────────────────────────────────────────────
HOUSE = dict(center=(-11.0, 15.0, 0.0), yaw=0.35)
TREE_SEED = 3


def hills(Xg, Yg):
    return 2.4 * np.clip((Yg - 22) / 30, 0, 1) ** 1.3 * (0.6 + 0.4 * np.sin(Xg * 0.07 + 1))


def orchard(scene, look, key_az=-150.0, key_el=35.0, key_i=1.7, env=0.6, exposure=1.4, eye=(0, -12, 1.5),
            rows=True, house=True, grass_c=(0, -4), grass_size=(16, 16), grass_n=220000, near_cut=1.0, clear=(),
            tree_kw=None, grass_h=(0.07, 0.26)):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure
    cam.bloom = 0.05
    import os
    cam.ambient_occlusion = 0.0 if "ssao" in os.environ.get("DROP", "") else 0.8
    look = np.asarray(look, float)
    kd = dirn(key_az, key_el)
    import os
    drop = os.environ.get("DROP", "")
    if "env" not in drop:  # uniform night-sky fill (an EnvironmentLight picture hides a "sun": glints)
        scene.add(m.AmbientLight(color="#6F86C0", intensity=0.22 * env / 0.6))
    scene.add(m.SpotLight(look + kd * 60, toward=look, color=O["key"], intensity=key_i * 3600,
                          radius=3000, angle=40 * DEG, softness=0.5))
    if "rim" not in drop:
        scene.add(m.SunLight(dirn(60, 25), color=O["rim"], intensity=0.25, shadows=False))
    if "dome" not in drop:
        scene.add(P.sky_dome(450))
    scene.add(P.ground(size=(120.0, 120.0), tile=2.5, hills=hills))
    e = np.asarray(eye, float)
    scene.add(P.grass(center=(*grass_c, 0), size=grass_size, n=grass_n, falloff=(e[:2], 6, 15), h=grass_h,
                      keep=lambda Qp: (np.hypot(Qp[:, 0], Qp[:, 1]) > 0.3)
                      & (np.hypot(Qp[:, 0] - e[0], Qp[:, 1] - e[1]) > near_cut)
                      & np.all([np.hypot(Qp[:, 0] - cx, Qp[:, 1] - cy) > cr for cx, cy, cr in clear] or [True], axis=0)))
    tree = P.AppleTree(root=(0, 0, 0), seed=TREE_SEED, **(tree_kw or {}))
    scene.add(tree.mobject())
    if house:
        h = P.Farmhouse(**HOUSE)
        scene.add(h.mobject())
        for p in h.window_points()[:2]:
            scene.add(m.PointLight(p, color="#FFB874", intensity=2.0, radius=10))
    if rows and "rows" not in drop:
        rng = np.random.default_rng(11)
        for row, y in enumerate([12.0, 19.0, 26.0, 33.0]):
            for x in np.arange(-28, 29, 7.0) + (row % 2) * 3.5:
                if abs(x) < 4 and y < 14:
                    continue
                if np.hypot(x - HOUSE["center"][0], y - HOUSE["center"][1]) < 9:
                    continue
                pos = np.array([x + rng.normal(0, 0.6), y + rng.normal(0, 0.6), 0.0])
                pos[2] = hills(pos[0], pos[1])
                if "only" in drop and np.hypot(pos[0] - 7.0, pos[1] - 26) > 2.5:
                    rng.integers(1e6); rng.uniform(0.8, 1.05)
                    continue
                if "only" in drop:
                    print("ONLY TREE", pos)
                far = P.AppleTree(root=pos, seed=int(rng.integers(1e6)), max_level=2, leaves_per_spur=10,
                                  leaf_L=0.22, n_apples=0, scale=rng.uniform(0.8, 1.05))
                far.haze = float(np.clip((y - 8) / 45, 0, 0.6))
                fm = far.mobject(apples=False)
                if "farwood" in drop:
                    fm = fm.submobjects[0]
                elif "farleaves" in drop:
                    fm = fm.submobjects[1]
                scene.add(fm)
    return tree


def fallen_apples(scene, pts, R=0.045, seed=2):
    rng = np.random.default_rng(seed)
    for p in pts:
        a = P.apple(R * rng.uniform(0.85, 1.1), (p[0], p[1], R * 0.85), n=(40, 64))
        a.rotate(rng.uniform(0.5, 2.0), axis=P.unit(rng.normal(0, 1, 3)), about_point=np.array([p[0], p[1], R * 0.85]))
        scene.add(a)


def strobe(scene, top, bottom_z, R, k=6, t_frac=1.0, ghost=0.22):
    """The apple's fall as a strobe: equal time steps, so the gaps grow (t^2): solid apples,
    the last one solid, the earlier ones fading ghosts."""
    top = np.asarray(top, float)
    drop = top[2] - bottom_z
    for i in range(k):
        t = (i + 1) / k * t_frac
        c = top - np.array([0, 0, drop * t * t])
        a = P.apple(R, c, n=(48, 80))
        if i < k - 1:
            a.set_opacity(ghost + 0.5 * (i / k) ** 2)
        scene.add(a)
    return top - np.array([0, 0, drop * t_frac ** 2])


# ── S01 / S05: the orchard, the falling apple, the Moon ─────────────────────────
class HeroS01(m.ThreeDScene):
    """B01.2 'does [the Moon] fall too?': low under the tree; one apple caught mid-fall below
    the branch it left (a short motion streak above it, its shadow on the grass), the tree
    filling the frame, back-lit by the real Moon above it (shadows run toward us)."""

    CAP = "does the Moon fall too?"

    def construct(self):
        import os
        drop = os.environ.get("DROP", "")
        eye = np.array([0.9, -6.6, 1.35])
        target = np.array([0.2, 0.0, 2.85])
        aim(self, eye, target, 1.4, (0.0, 0.1))
        md = dirn(101, 43)
        tree = orchard(self, target, eye=eye, grass_c=(0, -5), grass_size=(14, 12), house="house" not in drop,
                       key_az=8, key_el=30, key_i=2.0, near_cut=2.2, grass_h=(0.05, 0.18),
                       tree_kw=dict(leaf_L=0.14))
        # a low limb reaching toward us; the apple that left it is caught mid-fall below
        rng = np.random.default_rng(9)
        s_ = np.linspace(0, 1, 30)[:, None]
        a_, b_ = np.array([0.3, -1.2, 2.45]), np.array([1.45, -4.85, 1.95])
        limb = a_ + (b_ - a_) * s_ + np.array([0, 0, 0.12]) * np.sin(np.pi * s_)
        V, F, U = P.tube_blocks(limb, lambda t: 0.03 - 0.022 * t, 14, 0.12)
        self.add(P.mesh(V, F, uvs=U, texture=P.bark_texture(0.0), material="matte", roughness=0.95, reflectance=0.04))
        anch = limb[rng.integers(4, 29, 160)] + rng.normal(0, 0.06, (160, 3))  # leafy right out to the tip
        self.add(P.leaves_textured(anch, P.unit(rng.normal(0, 1, (160, 3)) + [0, 0, 0.6]), L=0.10, rng=rng, nu=5, nv=10))
        j = 21
        a0 = limb[j] - np.array([0, 0, 0.06])
        V, F, U = P.tube_blocks(np.array([limb[j], a0]), lambda t: 0.003 + 0 * t, 8, 0.1)  # the empty stem
        self.add(P.mesh(V, F, uvs=U, texture=P.bark_texture(0.0), material="matte", roughness=0.9, reflectance=0.04))
        R = 0.048
        c = a0 - np.array([0, 0, 0.42])  # just let go: a short way below its stem
        self.add(P.apple(R, c, n=(72, 128), roughness=0.45, reflectance=0.4))
        self.add(dotted(np.array([a0 - [0, 0, 0.03], c + [0, 0, R * 1.9]]), 0.009, Q("pull"), 0.055))
        if "fallen" not in drop:
            fallen_apples(self, [(-0.8, -2.6), (1.6, -1.1), (-1.5, -0.4), (0.2, -4.2)])
        self.add(P.moon(14.0, md * 400, face=-md, lit=False, gain=1.45))
        caption(self, self.CAP)
        self.wait(0.1)


class HeroS05(m.ThreeDScene):
    """B05.1 'It just never lands.': the bookend: the apple has landed, big in the grass at our
    feet; up the frame, past the tree, the Moon sails on, still falling, never landing."""

    def construct(self):
        eye = np.array([1.3, -5.9, 0.5])
        target = np.array([0.3, 0.0, 1.6])
        aim(self, eye, target, 1.4, (0.0, 0.3))
        md = dirn(119, 41)  # clear sky left of the canopy
        rest = np.array([1.25, -5.0, 0.045])
        orchard(self, target, eye=eye, grass_c=(0.5, -4.5), grass_size=(12, 10), key_az=250, key_el=32, key_i=2.0,
                near_cut=0.6, clear=[(rest[0], rest[1], 0.16)], grass_h=(0.04, 0.13), tree_kw=dict(leaf_L=0.14))
        a = P.apple(0.05, rest, n=(72, 128), roughness=0.5, reflectance=0.35)
        a.rotate(0.5, axis=np.array([1.0, 0.3, 0]), about_point=rest)
        self.add(a)
        fallen_apples(self, [(0.3, -3.2), (2.2, -2.6), (-1.2, -1.5)])
        self.add(P.moon(14.0, md * 400, face=-md, lit=False, gain=1.45))
        caption(self, "It just never lands.")
        self.wait(0.1)

# ── S02: the apple hangs in front of the Moon ───────────────────────────────────
class HeroS02(m.ThreeDScene):
    """B02.3 'The Moon?': telephoto from under the canopy; a twig with leaves and one apple
    silhouetted against a huge real Moon: the same question, apple and Moon in one frame."""

    def construct(self):
        md = dirn(72, 44)
        eye = np.array([0.6, -3.0, 1.2])
        moonc = eye + md * 400
        target = eye + md * 3.0
        aim(self, eye, target, 12.0, (0.0, 0.9))
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure = 1.5
        cam.bloom = 0.06
        cam.ambient_occlusion = 0.6
        kd = dirn(-150, 35)
        self.add(m.EnvironmentLight(str(P.sky_hdr(0.5)), intensity=0.5, shadows=False),
                 m.SpotLight(target + kd * 30, toward=target, color=O["key"], intensity=0.35 * 900,
                             radius=1000, angle=25 * DEG, softness=0.5),
                 m.SunLight(md + np.array([0, 0, 0.15]), color="#DCE6FF", intensity=3.0, shadows=False))  # moonlit rim from behind
        self.add(P.sky_dome(450, stars=False))
        self.add(P.moon(22.0, moonc, face=-md, lit=False, gain=1.5))
        self.add(P.star_card(eye + md * 440, eye, 140.0, alpha=True))
        # the branch: crosses in front of the Moon's lower half, apple hanging on the disc
        side = P.unit(np.cross(md, [0, 0, 1]))
        up = np.cross(side, md)
        rng = np.random.default_rng(4)
        bark = P.bark_texture(0.0)

        def twig(a, b, r0, r1, bow=0.05, n=30):
            s = np.linspace(0, 1, n)[:, None]
            pts = a + (b - a) * s + up * (bow * np.sin(np.pi * s)) + rng.normal(0, 0.003, (n, 3)).cumsum(0) * 0.3
            V, F, U = P.tube_blocks(pts, lambda t: r0 + (r1 - r0) * t, 16, 0.06)
            self.add(P.mesh(V, F, uvs=U, texture=bark, material="matte", roughness=0.95, reflectance=0.04))
            return pts

        main = twig(target + side * 0.75 - up * 0.36, target - side * 0.45 + up * 0.04, 0.016, 0.005)
        shoots = [twig(main[k], main[k] + P.unit(up * 0.8 + side * sgn + md * 0.1) * ln, 0.006, 0.002, 0.01, 14)
                  for k, sgn, ln in ((8, 0.6, 0.18), (15, -0.4, 0.14), (22, 0.3, 0.16))]
        anchors, outs = [], []
        for pts in [main] + shoots:
            for k in range(3, len(pts), 3):
                for j in range(2):
                    anchors.append(pts[k] + rng.normal(0, 0.006, 3))
                    outs.append(P.unit(rng.normal(0, 1, 3) + up * 0.5 - md * 0.5))
        self.add(P.leaves_textured(np.array(anchors), np.array(outs), L=0.075, rng=rng))
        hang = main[17]
        ac = hang - up * 0.10 - md * 0.02
        ap = P.apple(0.044, ac, n=(72, 128), roughness=0.4, reflectance=0.5)[0]
        ap.rotate(-0.45, axis=side, about_point=ac)  # tip the top toward us: the stem cavity shows
        self.add(ap)
        # warm fill from the farmhouse side (front-left, low): the apple reads red-gold, the
        # leaves read green with veins instead of black cut-outs
        fp = ac - md * 1.6 - side * 0.9 - up * 0.3
        self.add(m.SpotLight(fp, toward=ac, color="#FFC48A", intensity=1.5 * 1.9 ** 2, radius=20, angle=30 * DEG,
                             softness=0.6))
        stem = np.array([hang + up * 0.002, hang - up * 0.03 + side * 0.006, ac + up * 0.028])
        stem = np.array([stem[0], (stem[0] + stem[1]) / 2, stem[1], (stem[1] + stem[2]) / 2, stem[2]])
        V, F, U = P.tube_blocks(stem, lambda t: 0.0035 - 0.001 * t, 10, 0.05)
        self.add(P.mesh(V, F, uvs=U, texture=bark, material="matte", roughness=0.9, reflectance=0.04))
        # a second spray from the upper left frames the disc
        main2 = twig(target - side * 0.55 + up * 0.45 + md * 0.4, target - side * 0.12 + up * 0.22 + md * 0.4, 0.010, 0.004)
        a2 = main2[rng.integers(3, 30, 18)] + rng.normal(0, 0.008, (18, 3))
        self.add(P.leaves_textured(a2, P.unit(rng.normal(0, 1, (18, 3)) - up * 0.3 - md * 0.4), L=0.08, rng=rng))
        caption(self, "The Moon?")
        self.wait(0.1)


# ── space world ─────────────────────────────────────────────────────────────────
def space(scene, target, exposure=1.25, dist=40.0, angle=7.0, stars_r=220.0):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure
    cam.bloom = 0.04
    cam.ambient_occlusion = 0.5
    sun = P.unit(np.array(S["sun"], float))
    target = np.asarray(target, float)
    scene.add(m.EnvironmentLight(intensity=0.05),
              m.SpotLight(target + sun * dist, toward=target, color=S["sun_color"], intensity=S["sun_i"] * dist ** 2,
                          radius=10 * dist, angle=angle * DEG, softness=0.3),
              m.SunLight(np.array(S["fill"], float), color=S["fill_color"], intensity=S["fill_i"], shadows=False))
    if stars_r:
        scene.add(P.star_dome(stars_r))
    return sun


def atmosphere(center, R, toward_cam, opacity=1.0):
    """Soft atmosphere: a camera-facing glow quad centred just behind the globe, fading out
    from the limb (no hard ring)."""
    size = 2 * R / 0.8
    return P.sprite(np.asarray(center, float) - P.unit(toward_cam) * 0.05, size, P.halo_texture(), toward_cam,
                    opacity=opacity)


def rgb(color):
    return np.asarray(m.ManimColor(color).to_rgb() if isinstance(color, str) else color, float)


def dotted(pts, r, color, gap, start=0.0, upto=None):
    """A thin dotted path: evenly spaced small dots of one size, flat colour (an abstract
    line, not a lit tube; bloom kept low so they don't glow)."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    at = np.arange(start, s[-1] if upto is None else min(upto, s[-1]), gap)
    C = np.stack([np.interp(at, s, pts[:, i]) for i in range(3)], 1)
    D, UV, F = P.sphere_grid(8, 14)
    V = (C[:, None, :] + D[None] * r).reshape(-1, 3)
    FF = (F[None] + (np.arange(len(C)) * len(D))[:, None, None]).reshape(-1, 3)
    return P.mesh(V, FF, colors=np.r_[rgb(color), 1.0], lit=False)


GOLD = [0.92, 0.66, 0.20]


def dim_line(a, b, tick, r, color=GOLD):
    """A thin dimension line a-b with short end ticks along `tick` (a half-length vector)."""
    a, b, tick = (np.asarray(v, float) for v in (a, b, tick))
    parts = [P.tube_blocks(np.array([a, b]), lambda t: r + 0 * t, 10, 100.0)]
    for p in (a, b):
        parts.append(P.tube_blocks(np.array([p - tick, p + tick]), lambda t: r + 0 * t, 10, 100.0))
    V, F, U = P.merge(parts)
    return P.mesh(V, F, colors=np.r_[rgb(color), 1.0], lit=False)


def ball(c, r):
    """One solid cast-iron ball (dark, with a lit sheen so it reads against space)."""
    D, UV, F = P.sphere_grid(48, 96)
    return P.mesh(np.asarray(c) + D * r, F, colors=[0.20, 0.20, 0.21], material="satin", roughness=0.32, reflectance=0.7)


def trail(pts, r_head, color, tail=0.0, opacity=1.0):
    """A solid tapered ribbon behind a moving prop: thin at the tail, the prop's width at its
    head (lit, not glowing)."""
    pts = np.asarray(pts, float)
    V, F, U = P.tube_blocks(pts, lambda t: r_head * (tail + (1 - tail) * t ** 1.3), 20, 10.0, rings_per_tile=400)
    mob = P.mesh(V, F, colors=np.r_[color, 1.0], material="satin", roughness=0.5, reflectance=0.4)
    if opacity < 1:
        mob.set_opacity(opacity)
    return mob


SMOKE = [0.72, 0.72, 0.74]
PATH = [0.25, 0.62, 0.70]  # the path colour, muted: a lit solid, not a glow line


def throw_path(v_frac, start, R=1.6, turns=1.0, n=1400):
    p = np.asarray(start, float).copy()
    r0 = np.linalg.norm(p)
    v = v_frac * np.sqrt(1.0 / r0) * np.array([1.0, 0, 0])
    T = 2 * np.pi * np.sqrt(r0 ** 3)
    dt = T * turns / n
    pts, ang = [p.copy()], 0.0
    for _ in range(n):
        a = -p / np.linalg.norm(p) ** 3
        v = v + a * dt * 0.5
        q = p + v * dt
        v = v + (-q / np.linalg.norm(q) ** 3) * dt * 0.5
        ang += np.arccos(np.clip(p @ q / np.linalg.norm(p) / np.linalg.norm(q), -1, 1))
        p = q
        if np.linalg.norm(p) < R * 1.003:
            pts.append(p / np.linalg.norm(p) * R * 1.003)
            break
        pts.append(p.copy())
        if ang >= 2 * np.pi * turns:
            break
    return np.array(pts)


CANNON_S = 0.12  # stylised: the gun reads at Earth scale ("fired from here")
MOUNT_H = 0.6  # Newton's mountain, exaggerated
DOT_R, DOT_GAP = 0.03, 0.16  # space-scale dots (~7 px wide, ~20 px apart at 1080)


def dots_behind(path, k, n, gap=DOT_GAP, r=DOT_R, color=None, clear=0.0):
    """`n` dots on `path` behind index k (the ball's position), the first `clear` back."""
    seg = np.linalg.norm(np.diff(path[: k + 1], axis=0), axis=1)
    s = np.r_[0, np.cumsum(seg)]
    hi = s[-1] - clear
    start = hi - gap * (n - 1)
    if start < 0.1:  # the whole way back to the gun: keep the spacing anchored at the ball
        start = 0.1 + (hi - 0.1) % gap
    return dotted(path[: k + 1], r, color or Q("path"), gap, start=start, upto=hi + 1e-6)


class HeroS03Fire(m.ThreeDScene):
    """B03.3 'Fire.': the cannon on Newton's (dark, rocky) mountain fires over the Earth; a short
    orange flash and smoke, the iron ball just out with a few dots behind it."""

    def construct(self):
        top = P.summit(h=MOUNT_H)
        target = top + np.array([0.14, 0, 0.08])
        eye = target + P.unit(np.array([-0.30, -1.0, 0.04])) * 6.0
        toward = aim(self, eye, target, 8.0, (0.35, 1.3))
        space(self, target, exposure=0.8)
        self.add(P.earth(lon0=-15))
        self.add(atmosphere((0, 0, 0), 1.6, toward))
        self.add(P.mountain(h=MOUNT_H, snow_r=-0.4))
        gun, muzzle, d = P.cannon(origin=top - [0, 0, 0.004], scale=CANNON_S, recoil=0.05)
        self.add(gun)
        self.add(P.smoke(muzzle, d, toward, n=14, scale=CANNON_S * 1.8, age=0.8))
        self.add(P.sprite(muzzle + d * 0.03, 0.16, P.burst_texture(), toward))
        self.add(m.PointLight(muzzle + d * 0.05, color="#FFB060", intensity=0.2, radius=0.8))
        path = throw_path(0.45, muzzle)
        k = int(len(path) * 0.33)
        self.add(ball(path[k], 0.035))
        self.add(dots_behind(path, k, 8, gap=0.042, r=0.008, clear=0.06))
        self.add(P.star_card(target - toward * 40, eye, 12.0))
        caption(self, "Fire.")
        self.wait(0.1)


class HeroS03(m.ThreeDScene):
    """B03.4 'It falls all the way around.': the Earth with the mountain and cannon on top;
    the two slower shots land (thin dotted arcs), the fast one goes three-quarters round as
    dots, the iron ball at the head; the lit Moon upper left."""

    def construct(self):
        target = np.array([0.0, 0.0, 0.25])
        eye = target + P.unit(np.array([0.0, -1.0, 0.2])) * 30
        toward = aim(self, eye, target, 1.3, (-0.3, 1.0))
        space(self, target, dist=40, angle=9)
        self.add(P.earth(lon0=-15))
        self.add(atmosphere((0, 0, 0), 1.6, toward))
        self.add(P.mountain(h=MOUNT_H, snow_r=-0.4))
        top = P.summit(h=MOUNT_H)
        gun, muzzle, d = P.cannon(origin=top - [0, 0, 0.004], scale=CANNON_S)
        self.add(gun)
        for f in (0.45, 0.72):  # the slower shots land
            arc = throw_path(f, muzzle)
            self.add(dotted(arc[1:], DOT_R, Q("path"), DOT_GAP, start=0.12))
        orbit = throw_path(1.0, muzzle, turns=1.0)
        k = int(0.76 * len(orbit))
        self.add(dots_behind(orbit, k, 999, clear=0.2))
        self.add(ball(orbit[k], 0.16))
        mc = np.array([-1.5, 2.0, 3.3])
        self.add(P.moon(0.44, mc, relief=6.0, face=P.unit(eye - mc), n=(128, 256)))
        caption(self, "It falls all the way around.")
        self.wait(0.1)


# ── S04: one second vs one minute ───────────────────────────────────────────────
def gold_ruler(scene, base, height=5.0, w=0.07, ticks=True):
    """A solid gold post, metre bands engraved (darker rings), standing at `base`."""
    base = np.asarray(base, float)
    V, F, U = P.merge(P.box_quads(base + [0, 0, height / 2], (w, w, height), 100.0, k=2))
    post = P.mesh(V, F, colors=[1.0, 0.70, 0.18], material="satin", roughness=0.3, reflectance=0.6)
    scene.add(post)
    if ticks:
        for z in range(int(height) + 1):
            V, F, U = P.merge(P.box_quads(base + [0, 0, z], (w * 1.9, w * 1.9, 0.035), 100.0, k=2))
            scene.add(P.mesh(V, F, colors=[0.85, 0.55, 0.12], material="satin", roughness=0.35, reflectance=0.6))


class S04Left(m.ThreeDScene):
    """Left half of B04.6: the apple's 5 m in 1 second, as a strobe beside a gold 5 m post."""

    ROWS = True

    def construct(self):
        x, y = 1.6, -2.2
        eye = np.array([x + 0.3, y - 5.6, 2.6])
        target = np.array([x + 0.2, y, 2.55])
        aim(self, eye, target, 1.55, (0.0, 1.37))
        orchard(self, target, eye=eye, grass_c=(x, y - 4), grass_size=(12, 10), rows=self.ROWS, house=False,
                exposure=1.05)
        R = 0.09
        c = np.array([x, y, R * 0.9])
        self.add(P.apple(R, c, n=(72, 128)))
        # its second: dots from where it let go (5 m up) down to the apple
        self.add(dotted(np.array([[x, y, 5.0], c + [0, 0, R * 1.6]]), 0.026, Q("pull"), 0.2))
        self.add(dim_line([x + 0.45, y, 0.0], [x + 0.45, y, 5.0], [0.12, 0, 0], 0.012))
        self.wait(0.1)


class S04LeftAnim(m.ThreeDScene):
    """S04's left panel as a frame sequence for scenes/s04_check.py: the apple lets go 5 m up at
    t 0.2 and falls for real (1.01 s to the grass), gold dots appearing behind it; then the gold
    dimension line grows up beside it (t 1.35-1.75). Grab t = 0, 1/30, ... 1.8."""

    def construct(self):
        x, y = 1.6, -2.2
        eye = np.array([x + 0.3, y - 5.6, 2.6])
        target = np.array([x + 0.2, y, 2.55])
        aim(self, eye, target, 1.55, (0.0, 1.37))
        orchard(self, target, eye=eye, grass_c=(x, y - 4), grass_size=(12, 10), house=False, exposure=1.05)
        R = 0.09
        top, rest = np.array([x, y, 5.0]), np.array([x, y, R * 0.9])
        ap = P.apple(R, top, n=(72, 128))
        self.add(ap)
        V0 = [f.points.copy() for f in ap.get_family() if len(getattr(f, "points", [])) > 0]
        fam = [f for f in ap.get_family() if len(getattr(f, "points", [])) > 0]
        g = 9.81
        T = np.sqrt(2 * (top[2] - rest[2]) / g)
        holder = m.Group()
        self.add(holder)

        def upd(_):
            t = self.time
            tau = min(max(t - 0.2, 0.0), T)
            z = top[2] - 0.5 * g * tau ** 2
            for f, v in zip(fam, V0):
                f.points = v + np.array([0, 0, z - top[2]])
            holder.remove(*holder.submobjects)
            if tau > 0.02 and top[2] - z > 0.3:
                holder.add(dotted(np.array([top, np.array([x, y, z + R * 1.6])]), 0.026, Q("pull"), 0.2))
            k = min(max((t - 1.35) / 0.4, 0.0), 1.0)
            if k > 0.03:
                holder.add(dim_line([x + 0.45, y, 0.0], [x + 0.45, y, 5.0 * k], [0.12, 0, 0], 0.012))

        driver = m.Mobject()
        driver.add_updater(upd)
        self.add(driver)
        self.wait(1.85)


class S04LeftNoRows(S04Left):
    ROWS = False


class S04Right(m.ThreeDScene):
    """Right half of B04.6: the Moon's minute: from the Moon, a straight mint rod (where it
    would go), the cyan path bending below it, and a gold ruler for the drop between them
    (drawn as tall as the apple's 5 m: exaggerated on purpose); the Earth's limb below."""

    def construct(self):
        # near-orthographic: world x/z = screen x/y (portrait frame 8 x 14.2 units at zoom 1).
        # The drop spans the same screen height as the apple's 5 m post in S04Left.
        ztop, zbot, xm, xa = 5.25, -2.51, -1.6, 0.15
        eye = np.array([0, -60.0, 0])
        aim(self, eye, np.zeros(3), 1.0, (0.0, 0.0))
        space(self, np.array([0.0, 3.0, -4.0]), dist=60, angle=26)
        mc = np.array([xa, -0.6, zbot])  # where the Moon is after its minute: the drop bar's foot
        self.add(P.moon(0.5, mc, relief=6.0, face=P.unit(eye - mc), n=(128, 256)))
        Re = 10.0
        self.add(P.earth(center=(0.5, 6.0, zbot - 2.0 - Re), lon0=-60, R=Re))
        xs = np.linspace(xm, xa, 400)
        path = np.c_[xs, 0 * xs, ztop - (ztop - zbot) * ((xs - xm) / (xa - xm)) ** 2]
        edge = np.linalg.norm(path - [xa, 0, zbot], axis=1) > 0.5 + 0.1  # stop at the Moon's edge
        self.add(dotted(path[edge], DOT_R, Q("path"), DOT_GAP))
        self.add(dotted(np.array([[xm, 0, ztop], [xa + 0.9, 0, ztop]]), DOT_R, Q("sideways"), DOT_GAP))
        self.add(dim_line([xa + 0.75, 0, ztop], [xa + 0.75, 0, zbot], [0.13, 0, 0], 0.014))
        self.wait(0.1)

class HeroS04(m.Scene):
    """The split: S04Left | S04Right (pre-rendered halves), lettering, caption."""

    def construct(self):
        from PIL import Image

        for name, edge, cx in (("s04_left.png", m.LEFT, -1), ("s04_right.png", m.RIGHT, 1)):
            img = np.array(Image.open(HERE / name).convert("RGBA"))
            h, w = img.shape[:2]
            crop = img[:, w // 4: w // 4 + w // 2].copy()
            crop.flags.writeable = False
            panel = m.ImageMobject(crop)
            panel.height = m.config.frame_height
            panel.to_edge(edge, buff=0)
            self.add(panel)
        fw = m.config.frame_width
        rule = m.Line(m.UP * 8, m.DOWN * 8, color=LOOK.highlight, stroke_width=3, stroke_opacity=0.5)
        t1 = letter("1 second", LOOK.text, 46).move_to(np.array([-fw / 4, 6.25, 0]))
        t2 = letter("1 minute", LOOK.text, 46).move_to(np.array([fw / 4, 6.25, 0]))
        g1 = letter("5 m", Q("pull"), 44).move_to(np.array([-0.85, 4.3, 0]))
        g2 = letter("5 m", Q("pull"), 44).move_to(np.array([3.4, 1.4, 0]))
        self.add(rule, t1, t2, g1, g2)
        self.add(captions.chunk_mobject("the Moon falls about five metres too.".split(), None, LOOK.captions))
        self.wait(0.1)


class FireflyHunt(m.ThreeDScene):
    """Debug: the far tree that shows a bloom firefly in HeroS01, leaves subset by $LEAFSEL=a:b."""

    def construct(self):
        import os
        eye = np.array([0.9, -6.4, 1.15])
        target = np.array([0.0, 0.0, 2.7])
        aim(self, eye, target, 1.0, (0.0, 0.6))
        cam = self.camera
        cam.tone_mapping = "agx"; cam.exposure = 1.4; cam.bloom = 0.10; cam.ambient_occlusion = 0.8
        kd = dirn(-150, 35)
        self.add(m.AmbientLight(color="#6F86C0", intensity=0.22),
                 m.SpotLight(target + kd * 60, toward=target, color=O["key"], intensity=1.7 * 3600,
                             radius=3000, angle=40 * DEG, softness=0.5))
        pos = np.array([6.84974719, 26.46891362, 0.20160059])
        t = P.AppleTree(root=pos, seed=89237, max_level=2, leaves_per_spur=10, leaf_L=0.22, n_apples=0,
                        scale=0.9165757993007914)
        t.haze = float(np.clip((26.0 - 8) / 45, 0, 0.6))
        lm = t.leaf_mesh()
        a, b = (int(x) for x in os.environ.get("LEAFSEL", "0:99999").split(":"))
        V = np.asarray(lm.points, float); F = np.asarray(lm.triangles)
        keep = (F[:, 0] // 36 >= a) & (F[:, 0] // 36 < b)
        if "real" in os.environ.get("DROP", ""):
            lm.triangles = F[keep]
            self.add(lm)
        else:
            sub = m.MeshMobject(V, F[keep], vertex_colors=np.full((len(V), 4), [0.2, 0.3, 0.1, 1.0]), shade_in_3d=True)
            sub.paint = sub.paint.but(material=three.material("matte", roughness=1.0, reflectance=0.0))
            self.add(sub)
        if "ground" in os.environ.get("DROP", ""):
            self.add(P.ground(size=(120.0, 120.0), tile=2.5, hills=hills))
        if "dome" in os.environ.get("DROP", ""):
            self.add(P.sky_dome(450))
        self.wait(0.1)
