"""Gate C hero stills, one per section, in the final renderer (1280x720), on the toy city.

    cd videos/braess-long && PYTHONPATH=../.. <manimgx python> board/heroes.py [hero_s01 ...]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import toydev as T  # sets config, paths, shot(), car(), sky()
import manimgx as m
import numpy as np

import cars as C
import shapes as G
import signs
import toy
import workshop as WS
from kit import stills
from look import LOOK

X = LOOK.extra
AMB, BLU, GRN, RED, WHT = signs.AMBER, "#5CC4FF", "#57E39A", "#FF5544", "#FFF3DC"
LIGHT = {  # key position (from the target), colour, intensity, env, exposure; low warm key to one side
    "morning": ((5.0, 4.0, 2.6), "#FFE6C0", 1.15, 0.38, 1.0),
    "golden": ((-6.5, 2.5, 1.5), "#FFB060", 1.25, 0.3, 1.0),
    "late": ((-3.0, 6.0, 1.3), "#FF9A68", 1.25, 0.3, 1.0),
}


def light(scene, kind="morning"):
    key, col, i, env, exp = LIGHT[kind]
    scene.add(m.EnvironmentLight(T.ENV, intensity=env),
              m.SunLight(np.array(key, float), color=col, intensity=i, shadows=False),  # shadows are baked (toy.baked)
              m.SunLight(np.array([-3.0, 6.0, 3.0]), color="#8FB4FF", intensity=0.35, shadows=False))
    return exp


def trip_board(rows, x=-7.6, title="TRIP MINUTES", y=None, yaw=-np.pi / 2, z=1.3, width=1.5, title_scale=1):
    """An overhead gantry across the top narrow street near home, facing the drivers (west);
    with y/yaw/width it becomes a roadside display facing another way."""
    tex = signs.sum_face(rows, title, title_scale)
    return signs.board((x, toy.H[1] if y is None else y, z), width, tex, 84, ground=0.0, posts=2, yaw=yaw, rim=0.04, depth=0.06)


def street_sign(name, minutes, cars, color=AMB):
    """A pole sign beside a narrow street: its minutes now (review c1: no car icons)."""
    r = toy.ROADS[name]
    x, y, _ = r.at(r.length * 0.8)
    side = 0.75 if name == "narrow_top" else -0.75
    return signs.board((x, y + side, 0.8), 0.5, signs.dots(((str(minutes), color, 2), ("MIN", color, 1))), 82, ground=0.0, posts=1,
                       yaw=-np.pi / 2 if name == "narrow_top" else np.pi / 2, rim=0.02, depth=0.04)


def paints():
    out = m.Group()
    for name, s, text in (("express_top", 0.5, "45"), ("express_bot", 0.5, "45")):
        x, y, yaw = toy.ROADS[name].at(toy.ROADS[name].length * s)
        out.add(signs.paint((x, y, 0.004), 0.85, text, "#7FC4FF", 520))
    return out


def traffic(state, you=None, extra=()):
    """split: half the crowd each way; all: everyone narrow-shortcut-narrow (queues)."""
    out, i = [], 0
    for name in ("narrow_top", "narrow_bot"):
        r = toy.ROADS[name]
        gap = 1.0 if state == "split" else 0.56
        for s in np.arange(1.6, r.length - 1.4, gap):
            if you and you[0] == name and abs(s - you[1]) < 0.9:
                continue
            out.append(T.car(name, s, i, brake=state == "all")); i += 1
    if state == "split":
        for name in ("express_top", "express_bot"):
            r = toy.ROADS[name]
            rng = np.random.default_rng(len(name))
            for s in np.arange(1.8, r.length - 1.6, 2.1):
                out.append(T.car(name, s + rng.uniform(-0.3, 0.3), i, lane=rng.choice([-0.7, -0.25, 0.25, 0.7]))); i += 1
    else:
        r = toy.ROADS["shortcut"]
        for s in np.arange(1.6, r.length - 1.4, 0.6):
            out.append(T.car("shortcut", s, i, lane=0.3, brake=True)); i += 1
    if you:
        out.append(T.car(you[0], you[1], 0, color=X["you"], kind="sedan"))
    return out + list(extra)


SKY = {"morning": ("#F2D9B8", "#A9CDEB", "#5A8FD0"), "golden": ("#FFD3A0", "#F2C9A8", "#7E9CC8"),
       "late": ("#FFB27A", "#F09A86", "#5A6FA8")}


def _sky_texture(kind, skyline, seed=7):
    """Sky gradient + clouds, with an optional hazy painted skyline along the bottom (the far city,
    so the lit scene can stay small and its sun shadows crisp)."""
    from PIL import Image, ImageDraw
    horizon, mid, top = SKY[kind]
    W_, H_ = 2048, 1024
    el = np.degrees(np.arctan(np.linspace(2.2, -0.16, H_)))[:, None]  # elevation of each row (wall z / radius)
    stops = [(-9, horizon), (0.4, horizon), (5, G.mix(horizon, mid, 0.65)), (12, mid), (30, top), (90, top)]
    col = np.stack([np.interp(el, [q[0] for q in stops], [G.rgb(q[1])[c] for q in stops]) for c in range(3)], -1)
    col = np.repeat(col, W_, 1)
    n = G.fbm(H_, W_, 60, seed, 5) * 0.74 + G.fbm(H_, W_, 20, seed + 9, 4) * 0.26
    k = np.clip((n - 0.52) * 3.6, 0, 1) * np.clip((el - 6.0) / 6, 0, 1)
    col = col * (1 - k[..., None]) + G.rgb("#FFF6EA") * k[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    if skyline:
        d = ImageDraw.Draw(im)
        rng = np.random.default_rng(seed)
        base = int(H_ * 2.2 / 2.36)  # the horizon row
        haze = [tuple(int(v * 255) for v in G.rgb(G.mix(horizon, c, 0.45))) for c in ("#B9C9D8", "#CFC3B8", "#D7CFC4")]
        for layer, (hmin, hmax, wmin, wmax) in enumerate(((60, 200, 30, 70), (20, 80, 20, 50))):
            x = int(rng.integers(0, 30))
            while x < W_:
                w, h = int(rng.integers(wmin, wmax)), int(rng.integers(hmin, hmax))
                c = haze[layer + (1 if rng.random() < 0.3 else 0)]
                d.rectangle([x, base - h, x + w, base + 4], fill=c)
                for wy in range(base - h + 8, base - 4, 12):
                    d.line([(x + 4, wy), (x + w - 4, wy)], fill=tuple(min(255, v + 10) for v in c), width=2)
                x += w + int(rng.integers(2, 12))
    return G.rgba8(np.asarray(im, np.float32) / 255)


def sky_wall(look_az, kind="morning", radius=40.0, centre=(0.0, 0.0), spread=85.0, skyline=False):
    """A curved, textured sky only on the side the camera faces (a full dome would shade the
    whole city: every mobject casts, and the sun's shadow map is fitted to everything)."""
    nu = 120
    az = np.radians(np.linspace(look_az - spread, look_az + spread, nu))
    z0, z1 = -0.04 * radius * 4, radius * 2.2
    V, F, U = [], [], []
    for i in range(nu):
        for z in (z1, z0):
            V.append((centre[0] + radius * np.cos(az[i]), centre[1] + radius * np.sin(az[i]), z))
            U.append((i / (nu - 1), 0.0 if z == z1 else 1.0))
    a = np.arange(nu - 1) * 2
    F = np.concatenate([np.stack([a, a + 2, a + 1], 1), np.stack([a + 1, a + 2, a + 3], 1)])
    return G.textured(np.array(V), F, np.array(U), _sky_texture(kind, skyline), lit=False)


def view(scene, eye, target, fov, kind="morning", at=(640, 360), exposure=1.05, near=None):
    """Camera + the sky wall it looks at. `near` = a radius: a close wall round the camera with
    the far city painted on it (street-level shots, with a tight REGION); else a far plain sky."""
    d = np.asarray(target, float) - np.asarray(eye, float)
    az = float(np.degrees(np.arctan2(d[1], d[0])))
    if near:
        scene.add(sky_wall(az, kind, radius=near, centre=(eye[0], eye[1]), skyline=True))
    else:
        scene.add(sky_wall(az, kind, radius=40.0, centre=(eye[0], eye[1])))
    T.shot(scene, eye, target, fov, at=at, exposure=exposure)


def car_shadows(cars, sun, alpha=0.5):
    """Each car's projected shadow on the road (unlit, translucent), plus a soft contact pad."""
    parts = []
    for c in cars:
        L, Wd, Ht = c.length, c.length * 0.48, c.length * 0.42
        cy, sy = np.cos(c.yaw), np.sin(c.yaw)
        fx, fy = np.array([cy, sy]) * L / 2, np.array([-sy, cy]) * Wd / 2
        ctr = np.array([c.x, c.y])
        corners = [ctr + a * fx + b * fy for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        xs, ys = [q[0] for q in corners], [q[1] for q in corners]
        poly = toy.shadow_polys([(min(xs), max(xs), min(ys), max(ys), Ht)], sun)[0]
        n = len(poly)
        V = np.c_[poly, np.full(n, 0.006)]
        F = np.array([[0, i, i + 1] for i in range(1, n - 1)])
        parts.append((V, F))
    V, F = G.join(parts)
    return m.MeshMobject(V, F, vertex_colors=np.tile(np.r_[G.rgb("#141A33"), alpha], (len(V), 1)))


def city(scene, shortcut=True, barrier=1.0, kind="morning", state="split", you=None, roles=True, region=None):
    toy.REGION = region
    toy.SUN = LIGHT[kind][0]
    scene.add(toy.scenery(shortcut))
    if shortcut:
        scene.add(toy.barriers(barrier))
    if roles:
        for name in ("narrow_top", "narrow_bot", "express_top", "express_bot") + (("shortcut",) if shortcut else ()):
            scene.add(toy.role_lines(name))
    cars = traffic(state, you)
    scene.add(paints(), car_shadows(cars, LIGHT[kind][0]), C.fleet(cars))
    return light(scene, kind)


# ── S01 frame 0: behind your car, your drive takes 65; the shortcut is still shut ahead ─────
def hero_s01(scene):
    exp = city(scene, shortcut=True, barrier=0.0, state="split", you=("narrow_top", 4.2))
    scene.add(trip_board((signs.trip_row("20", "45", "65", AMB, BLU, WHT),)),
              street_sign("narrow_top", 20, 3))
    x, y, _ = toy.ROADS["narrow_top"].at(4.2)
    view(scene, (x - 2.3, y - 0.45, 0.95), (x + 3.0, y + 0.05, 0.75), 42, at=(640, 330), kind="morning", exposure=exp)


# ── S02 hero (B02.4): close on the narrow street, one lane, the queue stacks; its sign fills ──
def hero_s02q(scene):
    exp = city(scene, shortcut=False, state="all", roles=True)
    scene.add(street_sign("narrow_top", 40, 6, AMB))
    r = toy.ROADS["narrow_top"]
    x, y, _ = r.at(r.length * 0.62)
    view(scene, (x - 3.2, y - 2.2, 1.1), (x + 0.6, y + 0.4, 0.35), 40, at=(640, 380), kind="morning", exposure=exp)


# ── S03 hero (B03.7): everyone on both narrow streets, golden light, the board says 80 ─────
def hero_s03(scene):
    exp = city(scene, shortcut=True, barrier=1.0, kind="golden", state="all")
    yaw = 0.735  # a roadside display beside the top narrow street, turned to this camera
    scene.add(trip_board((signs.trip_row("20", "45", "65", AMB, BLU, "#8C8070"),
                          (("40", RED), ("+", WHT), ("0", GRN), ("+", WHT), ("40", RED), ("=", WHT), ("80", RED))),
                         x=-6.6, y=0.5, yaw=yaw, z=2.4, width=4.2, title="TRIP", title_scale=2))
    view(scene, (3.0, -9.5, 7.5), (-2.8, 0.8, 0.2), 52, at=(640, 400), kind="golden", exposure=exp)


# ── S05 hero (B05.1/2): booms down, traffic splits again, the board back to 65 ───────────
def hero_s05(scene):
    exp = city(scene, shortcut=True, barrier=0.0, state="split")
    scene.add(trip_board((signs.trip_row("20", "45", "65", AMB, BLU, WHT),)))
    view(scene, (-11.6, 0.4, 1.45), (-2.2, 1.6, 0.75), 44, at=(640, 380), kind="morning", exposure=exp)


# ── S06 hero (B06.5): the cut, the weight risen above the chalk line ─────────────────────
def hero_s06(scene):
    scene.add(m.EnvironmentLight(T.ENV, intensity=0.42),
              m.SunLight(np.array([4.0, -5.0, 3.0]), color="#FFEBD2", intensity=1.1, shadows=True),
              m.SunLight(np.array([-3.0, -2.0, 4.0]), color="#9FC0FF", intensity=0.2, shadows=False))
    scene.add(WS.room(chalk_z=WS.weight_bottom(0.0)), WS.rig(1.0))
    T.shot(scene, (1.2, -8.2, 2.8), (0.0, 0.0, 2.55), 38, exposure=1.0)


# ── S09 hero (B09.1/2): frame 0 again in late light, the shortcut shut for good ──────────
def hero_s09(scene):
    exp = city(scene, shortcut=True, barrier=0.0, kind="late", state="split", you=("narrow_top", 4.2))
    scene.add(trip_board((signs.trip_row("20", "45", "65", AMB, BLU, WHT),)), street_sign("narrow_top", 20, 3))
    x, y, _ = toy.ROADS["narrow_top"].at(4.2)
    view(scene, (x - 2.3, y - 0.45, 0.95), (x + 3.0, y + 0.05, 0.75), 42, at=(640, 330), kind="late", exposure=exp)


def hero_s06_before(scene):  # B06.4: before the cut, for the pair
    scene.add(m.EnvironmentLight(T.ENV, intensity=0.42),
              m.SunLight(np.array([4.0, -5.0, 3.0]), color="#FFEBD2", intensity=1.1, shadows=True),
              m.SunLight(np.array([-3.0, -2.0, 4.0]), color="#9FC0FF", intensity=0.2, shadows=False))
    scene.add(WS.room(chalk_z=WS.weight_bottom(0.0)), WS.rig(0.0))
    T.shot(scene, (1.2, -8.2, 2.8), (0.0, 0.0, 2.55), 38, exposure=1.0)


def cast_lineup(scene):  # the cast, side by side, each in a different expression
    import people as P
    scene.add(m.EnvironmentLight(T.ENV, intensity=0.45),
              m.SunLight(np.array([-3.0, -5.0, 4.0]), color="#FFEBD2", intensity=1.1, shadows=True),
              m.SunLight(np.array([4.0, 2.0, 3.0]), color="#9FC0FF", intensity=0.3, shadows=False))
    scene.add(G.solid(G.box((0, 2.0, 1.5), (14, 0.2, 5)), "#E6DCCB"), G.solid(G.box((0, -1, -0.05), (14, 6, 0.1)), "#CBBFA8"))
    for i, (n, e) in enumerate((("you", "happy"), ("neighbour", "surprised"), ("planner", "determined"), ("q_cap", "annoyed"),
                                ("q_beard", "tired"), ("q_pony", "smug"), ("q_tache", "relieved"))):
        scene.add(P.person(n, e, at=((i - 3) * 0.95, 0.0, 0.0)))
    T.shot(scene, (0.0, -7.5, 1.6), (0.0, 0.0, 1.0), 30, exposure=1.0)


def cast_closeup(scene):  # a close-up face
    import people as P
    scene.add(m.EnvironmentLight(T.ENV, intensity=0.45),
              m.SunLight(np.array([-3.0, -5.0, 4.0]), color="#FFEBD2", intensity=1.1, shadows=True))
    scene.add(G.solid(G.box((0, 2.0, 1.5), (14, 0.2, 5)), "#E6DCCB"))
    scene.add(P.person("you", "smug"), P.person("neighbour", "surprised", at=(0.9, 0.6, 0.0), turn=-0.3))
    T.shot(scene, (0.25, -2.6, 1.6), (0.25, 0.0, 1.5), 30, exposure=1.0)


SHOTS = {k: v for k, v in globals().items() if k.startswith("hero_s") or k.startswith("cast_")}

if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if "x" not in a] or list(SHOTS):
        build = SHOTS[n]

        class Still(m.ThreeDScene):
            def construct(self, build=build):
                build(self)
                self.wait(0.1)

        stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{n}.png")
        print(n, flush=True)
