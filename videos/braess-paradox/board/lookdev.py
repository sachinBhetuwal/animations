"""Gate C stills in the final renderer, 1080×1920: one hero per section and a before / after pair
for every beat, each from its own camera position. From the video's folder:

    PYTHONPATH=<workspace> <manimgx python> board/lookdev.py                 # every still
    PYTHONPATH=<workspace> <manimgx python> board/lookdev.py key_B02.4_b     # some of them
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import cars as C
import city
import horizon as H
import marks as K
import signs
import stage
import town
from kit import layout, stills
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
ENV = stage.env_hdr(HERE.parent / "build" / "env_morning.hdr")
ENV_CITY = stage.env_hdr(HERE.parent / "build" / "env_city.hdr", ((0.16, 0.13, 0.12), (0.42, 0.34, 0.28)))
CAR, SPACE = 0.47, 0.475  # town car length and bumper-to-bumper spacing
TOWN_KINDS = ("sedan", "hatch", "suv", "sedan", "luxury", "hatch", "sports", "suv")
ROADS4 = ("bridge_l", "long_l", "long_r", "bridge_r")


# ── town traffic ─────────────────────────────────────────────────────────────────────────
def car(road, share, i=0, brake=False, color=None, length=CAR, kind=None):
    x, y, z, yaw, pitch = town.place(road, share * town.ROADS[road].length,
                                     0.16 if road.startswith("long") else 0.0)
    return C.Car(x, y, z, yaw, length, color or X["town_cars"][i % len(X["town_cars"])], pitch=pitch, brake=brake,
                 kind=kind or TOWN_KINDS[i % len(TOWN_KINDS)], girth=1.2)


def spread(road, n, start=0.16, end=0.84, i=0, brake=False):
    shares = np.linspace(start, end, n) if n > 1 else [(start + end) / 2]
    return [car(road, k, i + j, brake) for j, k in enumerate(shares)]


def split():
    """Before the shortcut: four on each road."""
    out = []
    for r, road in enumerate(ROADS4):
        out += [car(road, k, r * 4 + j, length=0.54) for j, k in enumerate(np.linspace(0.16, 0.84, 4))]
    return out


def jam(road, n=8, i=0):
    """n cars bumper to bumper, from the far end of a bridge backwards."""
    L = town.ROADS[road].length
    return [car(road, (L - 0.3 - SPACE * j) / L, i + j, True) for j in range(n)]


def full_jam():
    return jam("bridge_l") + jam("bridge_r", 8, 3)


def you(road, share, ring=True):
    c = car(road, share, color=X["you"], length=0.54, kind="sports")
    mine = [C.fleet([c])]
    if ring:
        mine.append(K.ring(c.x, c.y, c.z, 0.46, "#FFFFFF", 0.026))
    return m.Group(*mine)


def spot(road, share):
    x, y, z, *_ = town.place(road, share * town.ROADS[road].length, 0.16 if road.startswith("long") else 0.0)
    return np.array([x, y, z])


# ── cameras ──────────────────────────────────────────────────────────────────────────────
def S(eye, target, fov, at=(540, 960)):
    return stage.shot(eye, target, fov, at)


def chase(road, share, back=1.8, up=1.1, ahead=0.9, side=0.25, fov=48, at=(540, 1000)):
    """Behind a car, looking the way it drives."""
    s = share * town.ROADS[road].length
    *_, yaw, _p = town.place(road, s)
    d = np.array([np.cos(yaw), np.sin(yaw), 0.0])
    right = np.array([d[1], -d[0], 0.0])
    p = spot(road, share)
    return S(p - d * back + right * side + [0, 0, up], p + d * ahead + [0, 0, 0.1], fov, at)


WIDE = stage.view_of("town_wide")
MAP_BEFORE = stage.view_of("town_mid", zoom=1.35, pin=(-1.35, 0.1, 0), at=(515, 950))
MAP_NOW = stage.view_of("town_mid", zoom=1.25, phi=30, pin=(0.2, -0.2, 0), at=(480, 950))


# ── signs: objects in the model, placed so the frame has room for them ───────────────────
def facing(v):
    return dict(phi=min(v["phi"], 88), yaw=np.radians(v["theta"] + 90))


def place(v, face, px, py, width_px, dist=1.0, posts=2, **kw):
    """A sign seen at pixel (px, py), `width_px` wide, standing `dist` of the way to the camera's
    target (above 1: behind the subject)."""
    phi, th = np.radians(v["phi"]), np.radians(v["theta"])
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
    out = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
    f, zoom = v["focal"], v["zoom"]
    ax, ay = layout.to_units(*v["at"])
    eye = np.asarray(v["pin"], float) - (ax * right + ay * up) / zoom + f * out
    ux, uy = layout.to_units(px, py)
    D = f * dist
    for _ in range(40):
        k = D / (f * zoom)
        centre = eye - out * D + (right * ux + up * uy) * k
        width = width_px / layout.UNIT * k
        height = width * face.shape[0] / face.shape[1]
        if centre[2] > height / 2 + 0.12:
            break
        D *= 0.93
    return signs.board(centre, width, face, posts=posts, **facing(v), **kw)


def trip_face(value, color=None):
    return signs.dots((("TRIP TIME", color or signs.AMBER, 1), (f"{value} MIN", color or signs.AMBER, 2)))


def clock(value="65", color=None):
    """The big sign in its place behind the village (the wide view)."""
    x, y = town.SIGN_SITES["trip"]
    return lambda v: signs.board((x, y, 1.4), 3.5, trip_face(value, color), v["phi"], yaw=np.radians(v["theta"] + 90))


def count(n, which, color=None):
    """The count beside a bridge: always the same post, on the grass inside that loop."""
    face = signs.dots(((str(n), color or signs.AMBER, 2),))

    def build(v):
        x, y = town.SIGN_SITES[{"l": "left", "r": "right"}[which]]
        return signs.board((x, y, 0.7), 0.7, face, min(v["phi"], 88), yaw=np.radians(v["theta"] + 90), posts=1)

    return build


def word(text, px, py, width_px, color=None):
    face = signs.dots(((text, color or signs.AMBER, 2),))
    return lambda v: place(v, face, px, py, width_px, 1.0)


def green(lines, px, py, width_px, dist=1.0, posts=1):
    face = signs.green(lines)
    return lambda v: place(v, face, px, py, width_px, dist, posts=posts, frame="#E8EDE8", glow=True, rim=0.012)


def places():
    def build(v):
        out = []
        for name in ("home", "work"):
            x, y = town.SIGN_SITES[name]
            out.append(signs.board((x, y, 1.0), 2.0, signs.green(((name.upper(), 150),)), v["phi"], posts=1,
                                   yaw=np.radians(v["theta"] + 90),
                                   frame="#E8EDE8", glow=False, rim=0.015))
        return m.Group(*out)

    return build


# ── the two sets ─────────────────────────────────────────────────────────────────────────
ROLE = {"bridge_l": (Q("bridge"), 1.0), "bridge_r": (Q("bridge"), 1.0), "long_l": (Q("long"), 1.0),
        "long_r": (Q("long"), 1.0)}
GOLD = {k: v for k, v in ROLE.items() if k.startswith("bridge")}
MINT = (Q("shortcut"), 1.0, 0.06)
OPEN = {**GOLD, "short": MINT}
RED = {"bridge_l": (Q("jam"), 1.0, 0.075), "bridge_r": (Q("jam"), 1.0, 0.075), "short": MINT}


def jam_decks(op=0.5):
    return [K.deck("bridge_l", Q("jam"), op), K.deck("bridge_r", Q("jam"), op)]


def barriers_on_short(drop=0.0):
    path = town.ROADS["short"]
    out = []
    for s, aside in ((0.75, 1), (path.length - 0.75, -1)):
        p, yaw = path.at(s)
        out.append(city.barrier_row(0.0, drop=drop, half=0.42, n=3, yaw=np.radians(-48), center=(p[0], p[1]),
                                    scale=0.42, lit=False))
        if not drop:
            for k in (-0.34, 0.0, 0.34):
                q = np.array(p) + [0.5 * aside + 0.12 * k, k]
                out.append(town.prop("roads", "construction_pylon", q[0], q[1], size=1.5, z=0.03))
    return out


def town_shot(scene, v, cars=(), strips=None, short=None, mine=None, extra=(), signs_=(), sun=1.0, warm=True, fill=0.0):
    stage.aim(scene, v, "town")
    stage.lights(scene, ENV, "town", sun=sun, warm=warm)
    scene.add(town.scenery())
    if fill:  # a warm kick from behind the camera, no shadows
        th = np.radians(v["theta"])
        scene.add(m.SunLight(np.array([np.cos(th), np.sin(th), 0.7]) * 6, color="#FFD3A0", intensity=fill, shadows=False))
    if stage.sky_in(v):  # a low shot: the country and the sky behind it
        scene.add(H.country(), H.sky(v["theta"] + 180, spread=40))
    elif stage.top_angle(v) > 60 or abs(v["theta"] + 90) > 4:  # no horizon, but the frame reaches past the painted ground
        scene.add(H.country())
    if short is not None:  # height above where it lands
        road = m.Group(town.kerb("short"), town.road("short"))
        road.shift(short * m.OUT)
        scene.add(road)
        if short:
            under = town.ribbon("short", 0.15, town.ROADS["short"].length - 0.15, town.WIDTH["short"] / 2, lift=0.004)
            scene.add(K._flat(town._strip(*under), "#101C10", 0.45))
    for name, spec in (strips or {}).items():
        s = town.strips(name, *spec)
        if name == "short" and short:
            s.shift(short * m.OUT)
        scene.add(s)
    for e in extra:
        scene.add(e)
    if cars:
        scene.add(C.fleet(list(cars)))
    if mine is not None:
        scene.add(mine)
    for build in signs_:
        scene.add(build(v))


STREET = ((-1.44, 0.75, 0), 2.05, 1.05, 24, 0.62)  # the street sign: post on the pavement, height, width, turn, reach


def city_shot(scene, v, traffic, barriers=0.0, marks=(), sign=STREET, signs_=()):
    stage.aim(scene, v, "city")
    stage.lights(scene, ENV_CITY, "city")
    scene.add(city.ground(), city.towers(), C.fleet(traffic))
    if stage.sky_in(v):
        scene.add(H.skyline(), H.sky(v["theta"] + 180, centre=(0, 6)))
    if barriers is not None:
        scene.add(city.barrier_row(city.BARRIER_Y, drop=barriers))
        if barriers:
            for k, half in ((0.2, 0.26), (0.2, 0.15)):
                scene.add(K.band([[-city.MAIN, city.BARRIER_Y, 0.012], [city.MAIN, city.BARRIER_Y, 0.012]], half,
                                 "#07090C", k))
    for side in (-1, 1):
        for y in (-3.4, 1.6, 8.0):
            scene.add(town.prop("roads", "light_curved", side * (city.MAIN + 0.12), y, 0.0 if side < 0 else np.pi, 1.9))
    if sign:
        base, height, width, turn, reach = sign
        scene.add(city.street_sign(base, height, width, 90, yaw=np.radians(turn), reach=reach))
    for e in marks:
        scene.add(e)
    for build in signs_:
        scene.add(build(v))


def side_lines(color, opacity=0.95):
    out = []
    for sx in (-city.SIDE_X, city.SIDE_X):
        for dx in (-city.SIDE_HALF + 0.05, city.SIDE_HALF - 0.05):
            y = np.linspace(-8, 22, 120)
            out.append(K.band(np.c_[np.full_like(y, sx + dx), y, np.full_like(y, 0.03)], 0.04, color, opacity))
    return out


def T(v, **kw):
    return lambda scene: town_shot(scene, v() if callable(v) else v,
                                   **{k: (x() if callable(x) else x) for k, x in kw.items()})


def Cy(v, traffic, **kw):
    return lambda scene: city_shot(scene, v, city.traffic(**traffic),
                                   **{k: (x() if callable(x) else x) for k, x in kw.items()})


SHOTS = {}


def beat(name, a, b):
    SHOTS[f"key_{name}_a"], SHOTS[f"key_{name}_b"] = a, b


# ── S01 hook: down on the street ─────────────────────────────────────────────────────────
FRAME0 = S((0.45, -6.9, 2.7), (0.0, 0.1, 0.95), 52)
beat("B01.1", Cy(FRAME0, dict(near="jam", far="jam", side="slow", gap_at_barrier=1.45), barriers=0.35),
     Cy(S((0.2, -6.0, 5.4), (0.0, 0.9, 0.2), 50), dict(near="jam", far="thin", side="slow")))
beat("B01.2", Cy(S((0.1, -5.9, 11.2), (0.0, 3.1, 0.0), 55, (540, 815)), dict(near="jam", far="empty", side="flow"),
                 sign=None),
     Cy(S((0.0, -0.9, 5.2), (0.0, 2.5, 0.0), 46), dict(near="thin", far="empty", side="slow"), sign=None,
        marks=lambda: [signs.paint((0.0, 2.55, 0.012), 2.15, "?")]))
beat("B01.3", Cy(S((3.6, -4.6, 1.9), (2.85, 0.4, 0.35), 48), dict(near="empty", far="empty", side="queue"),
                 marks=lambda: side_lines(Q("jam")), sign=None),
     T(WIDE, cars=split))

# ── S02 two ways ─────────────────────────────────────────────────────────────────────────
HOME_CAM = S((2.2, 0.8, 2.35), (-0.15, 3.75, 0.2), 38, (540, 920))
beat("B02.1", T(HOME_CAM, cars=lambda: [car("bridge_l", 0.07, 0), car("bridge_l", 0.22, 1),
                                        car("long_r", 0.07, 4, length=0.54), car("long_r", 0.2, 5, length=0.54)],
                signs_=lambda: [green((("HOME", 150),), 760, 330, 300, 1.15)]),
     T(stage.view_of("town_wide", theta=-95, phi=32), cars=split, signs_=lambda: [places()],
       extra=lambda: [K.band(K.route([("bridge_l", 0, 1), ("long_l", 0, 1)], 0.2), 0.045, "#FFFFFF", 0.85),
                      K.band(K.route([("long_r", 0, 1), ("bridge_r", 0, 1)], 0.2), 0.045, "#FFFFFF", 0.85)]))
beat("B02.2", T(S((-3.7, 0.2, 2.1), (-1.15, 2.15, 0.35), 40), strips=GOLD,
                cars=lambda: [car("bridge_l", 0.3, 0), car("bridge_l", 0.68, 3)]),
     T(S((4.7, -0.7, 2.0), (2.55, 2.45, 0.15), 46), strips=ROLE,
       cars=lambda: spread("long_r", 4, 0.2, 0.82, 4)))
beat("B02.3", T(S((2.3, -1.9, 2.15), (-1.2, 2.1, 0.35), 40, (540, 1090)), strips=ROLE,
                cars=lambda: [car("bridge_l", 0.42, 0), car("bridge_l", 0.64, 3)],
                extra=lambda: [K.band(K.route([("bridge_l", a - 0.3, a - 0.075)], z + 0.12) + [dx, dx, 0], 0.014,
                                      "#FFFFFF", 0.9, True)
                               for a in (0.42, 0.64) for dx, z in ((-0.06, 0.1), (0.0, 0.2), (0.06, 0.08))]),
     T(S((-3.55, -0.35, 1.25), (-1.25, 2.1, 0.32), 40), cars=lambda: jam("bridge_l"),
       strips={**ROLE, "bridge_l": (Q("jam"), 1.0, 0.075)}, extra=lambda: [K.deck("bridge_l", Q("jam"))]))
beat("B02.4", T(S((0.15, -0.3, 3.5), (0.0, 3.2, 0.1), 46), strips=ROLE,
                cars=lambda: spread("bridge_l", 3, 0.08, 0.5) + spread("long_r", 3, 0.06, 0.4, 4)),
     T(WIDE, strips=ROLE, cars=split, signs_=lambda: [count(4, "l"), count(4, "r"), clock("65")]))

# ── S03 the shortcut ─────────────────────────────────────────────────────────────────────
beat("B03.1", T(S((-4.7, -0.75, 2.5), (-0.5, 0.12, 0.55), 44, (540, 920)), strips=ROLE, cars=split, short=0.85),
     T(S((0.0, -3.2, 9.0), (0.0, 0.05, 0.0), 62), strips={**ROLE, "short": MINT}, cars=split, short=0.0,
       extra=lambda: [K.ring(*town.A, 0.03, 0.5, Q("bridge"), 0.06), K.ring(*town.B, 0.03, 0.5, Q("bridge"), 0.06)]))
beat("B03.2", T(lambda: chase("bridge_l", 0.56, back=0.78, up=1.15, ahead=0.5, side=-0.1, fov=54, at=(540, 820)),
                strips={**ROLE, "short": MINT}, short=0.0, mine=lambda: you("bridge_l", 0.56), fill=1.1,
                extra=lambda: [K.band(K.route([("bridge_l", 0.66, 1.0)], 0.1)[::-1], 0.05, Q("shortcut"), 0.95, True)]),
     T(lambda: chase("short", 0.42, back=1.75, up=1.05, ahead=1.2, side=0.35), strips=OPEN, short=0.0,
       mine=lambda: you("short", 0.42),
       extra=lambda: [K.dim("long_l"), K.dim("long_r"),
                      K.band(K.route([("short", 0.55, 1.0)], 0.12)[::-1], 0.07, Q("shortcut"), 0.95, True)]))
beat("B03.3", T(S((0.35, -3.4, 9.4), (0.3, 1.35, 0.0), 64), strips={**ROLE, "short": MINT}, short=0.0,
                cars=lambda: jam("bridge_l", 6) + [car("long_r", 0.5, 6)],
                extra=lambda: [K.ring(*spot("bridge_l", 0.9), 0.36, Q("bridge"), 0.05),
                               K.ring(*spot("long_r", 0.5), 0.36, Q("long"), 0.05)]),
     T(S((-3.2, 2.85, 2.3), (-1.85, -0.2, 0.1), 52), strips={**ROLE, "short": MINT}, short=0.0,
       mine=lambda: you("bridge_l", 0.9),
       extra=lambda: [K.arrow(K.route([("bridge_l", 0.99, 1.0), ("short", 0.0, 0.34)], 0.2)[8:], Q("shortcut"), 0.05, 0.3),
                      K.arrow(K.route([("long_l", 0.0, 0.28)], 0.2)[4:], Q("long"), 0.05, 0.3)]))
beat("B03.4", T(lambda: chase("short", 0.17, back=1.5, up=1.15, ahead=1.1, side=-0.3, fov=50),
                strips={**ROLE, "short": MINT}, short=0.0, mine=lambda: you("short", 0.17),
                cars=lambda: spread("long_l", 3, 0.3, 0.8, 3),
                extra=lambda: [K.arrow(K.route([("short", 0.34, 0.7)], 0.22), Q("shortcut"), 0.05, 0.3)]),
     T(S((-2.2, -4.3, 4.3), (0.45, 0.15, 0.0), 54), strips=OPEN, short=0.0, mine=lambda: you("short", 0.8),
       cars=lambda: spread("bridge_l", 6, 0.1, 0.9) + spread("short", 4, 0.08, 0.62, 6)
       + [car("long_l", 0.86, 2), car("bridge_r", 0.2, 5)]))

# ── S04 the trap (the sun cools while the jam is on) ─────────────────────────────────────
DIM = dict(sun=0.85, warm=False)
beat("B04.1", T(S((-4.9, -2.4, 4.2), (-1.05, 1.65, 0.15), 50), strips=OPEN, short=0.0,
                cars=lambda: spread("bridge_l", 6, 0.08, 0.8) + spread("bridge_r", 6, 0.08, 0.8, 3)),
     T(S((-0.75, -4.55, 1.35), (1.45, -1.75, 0.35), 44), strips=RED, short=0.0, cars=full_jam, extra=jam_decks, **DIM))
beat("B04.2", T(MAP_BEFORE, strips=GOLD, short=0.0, **DIM,
                extra=lambda: [K.band(K.route([("bridge_l", 0, 1), ("long_l", 0, 0.2)], 0.14), 0.07, "#FFFFFF", 0.85, True),
                               C.fleet([car("long_l", 0.27, color=X["you"], length=0.66, kind="sports")], ghost="#EAF4FF",
                                       opacity=0.8),
                               K.ring(*spot("long_l", 0.27), 0.55, "#EAF4FF", 0.032)],
                signs_=lambda: [word("BEFORE", 420, 320, 400), count(1, "l")]),
     T(MAP_NOW, strips=OPEN, short=0.0, mine=lambda: you("bridge_r", 0.41), **DIM,
       extra=lambda: [K.band(K.route([("bridge_l", 0, 1), ("short", 0, 1), ("bridge_r", 0, 0.35)], 0.14), 0.09,
                             Q("shortcut"), 0.95, True)],
       signs_=lambda: [word("NOW", 640, 300, 250, Q("shortcut")), count(1, "l"), count(1, "r")]))
NEAR_L = S((-4.5, -1.4, 4.3), (-0.75, 1.6, 0.15), 50, (540, 900))
PAIR = stage.view_of("town_mid", phi=47, theta=-77, zoom=1.06, at=(480, 930))
beat("B04.3", T(NEAR_L, strips=OPEN, short=0.0, cars=lambda: spread("bridge_l", 4), **DIM,
                signs_=lambda: [count(4, "l")]),
     T(PAIR, strips=RED, short=0.0, cars=full_jam, extra=jam_decks, **DIM,
       signs_=lambda: [count(8, "l", Q("jam")), count(8, "r", Q("jam"))]))
SIGN_CAM = S((-3.2, -2.0, 1.35), (-0.55, 3.2, 1.0), 48)


def sky_sign(value, color=None):
    face = trip_face(value, color)

    def build(v):
        x, y = town.SIGN_SITES["trip"]
        return signs.board((x + 0.35, y - 0.6, 2.2), 2.9, face, **facing(v))

    return build


JAMKW = dict(strips=RED, short=0.0, cars=full_jam, extra=jam_decks, **DIM)
beat("B04.4", T(SIGN_CAM, signs_=lambda: [sky_sign("65")], **JAMKW),
     T(S((-3.0, -1.7, 1.2), (-0.55, 3.2, 1.0), 45), signs_=lambda: [sky_sign("80", Q("jam"))], **JAMKW))
beat("B04.5", T(lambda: chase("bridge_l", 0.51, back=0.66, up=1.1, ahead=0.55, side=0.08, fov=58, at=(540, 800)), strips=RED, short=0.0,
                cars=lambda: jam("bridge_l", 3, 1) + jam("bridge_r", 8, 3), mine=lambda: you("bridge_l", 0.5),
                extra=jam_decks, fill=1.1, **DIM),
     T(lambda: chase("long_l", 0.42, back=1.9, up=1.15, ahead=0.9, side=0.25, fov=50),
       strips={**RED, "long_l": (Q("long"), 1.0, 0.05)}, short=0.0,
       cars=lambda: jam("bridge_l") + jam("bridge_r", 7, 3), mine=lambda: you("long_l", 0.42), extra=jam_decks, **DIM))
beat("B04.6", T(lambda: S(spot("long_l", 0.84) + [0.75, -2.5, 1.55], spot("long_l", 0.84) + [0.15, 0.2, 0.2], 46, (540, 910)), strips={**RED, "long_l": (Q("long"), 1.0, 0.05)},
                short=0.0, cars=lambda: jam("bridge_l", 7) + jam("bridge_r", 8, 3), mine=lambda: you("long_l", 0.84),
                extra=lambda: [*jam_decks(), K.ring(*spot("long_l", 0.84), 0.58, Q("jam"), 0.032)], **DIM),
     T(stage.view_of("town_wide", phi=22, zoom=0.86), strips=RED, short=0.0, cars=full_jam, **DIM,
       extra=lambda: [*jam_decks(), *[K.arrow(K.route([leg], 0.42), Q("shortcut"), 0.045, 0.24) for leg in
                                      (("bridge_l", 0.55, 0.95), ("short", 0.1, 0.9), ("bridge_r", 0.05, 0.45))]],
       signs_=lambda: [clock("80", Q("jam"))]))

# ── S05 one road less ────────────────────────────────────────────────────────────────────
SHUT = S((-3.45, 0.95, 1.05), (-1.3, 0.28, 0.14), 38)
beat("B05.1", T(SHUT, strips=RED, short=0.0, cars=lambda: jam("bridge_l", 8) + jam("bridge_r", 6, 3),
                extra=lambda: [*jam_decks(), *barriers_on_short(0.45)]),
     T(stage.view_of("town_wide", theta=-83, phi=41), strips={"bridge_l": (Q("clear"), 1.0, 0.075), "bridge_r": (Q("clear"), 1.0, 0.075),
                     "long_l": (Q("long"), 1.0), "long_r": (Q("long"), 1.0)}, short=0.0, cars=split,
       extra=lambda: [K.deck("bridge_l", Q("clear"), 0.4), K.deck("bridge_r", Q("clear"), 0.4), *barriers_on_short()],
       signs_=lambda: [count(4, "l", Q("clear")), count(4, "r", Q("clear")), clock("65", Q("clear"))]))
beat("B05.2", T(S((-0.3, -2.85, 2.25), (0.0, 2.7, 1.25), 58), strips=ROLE, short=0.0, cars=split,
                extra=barriers_on_short,
                signs_=lambda: [lambda v: signs.board((0.0, 4.0, 2.55), 3.0,
                                                      signs.green((("BRAESS'S", 190), ("PARADOX", 190))),
                                                      frame="#E8EDE8", glow=True, rim=0.02, **facing(v))]),
     Cy(S((0.3, -6.4, 3.4), (0.0, 0.5, 0.7), 52), dict(near="empty", far="empty", side="flow")))
beat("B05.3", Cy(S((0.95, -5.8, 3.0), (-0.1, 0.4, 0.5), 52), dict(near="empty", far="empty", side="flow"),
                 marks=lambda: side_lines(Q("clear"), 0.7)),
     Cy(FRAME0, dict(near="jam", far="thin", side="slow", gap_at_barrier=1.45), barriers=1.2))


SHOTS = {"hero_s01": SHOTS["key_B01.1_a"], "hero_s02": SHOTS["key_B02.4_b"], "hero_s03": SHOTS["key_B03.1_b"],
         "hero_s04": SHOTS["key_B04.4_b"], "hero_s05": SHOTS["key_B05.1_b"], **SHOTS}


def render(name):
    build = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build(self)
            self.wait(0.1)

    stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in sys.argv[1:] or list(SHOTS):
        render(n)
