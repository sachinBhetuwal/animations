"""Gate C look-dev stills of the TOY grid city (v2, world/toy.py), 16:9 in the final renderer (1280x720).

    cd videos/braess-long && PYTHONPATH=../.. <manimgx python> board/lookdev.py [names...]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD / "world"), str(VD), str(VD.parents[1])]

import manimgx as m
import numpy as np

import cars as C
import toy as grid
import shapes as G
from kit import stills, three
from look import LOOK

W, H = (int(v) for v in (sys.argv[1].split("x") if len(sys.argv) > 1 and "x" in sys.argv[1] else (1280, 720)))
m.config.pixel_width, m.config.pixel_height = W, H
m.config.frame_height = 8.0

m.config.background_color = LOOK.background
X = LOOK.extra
ENV = grid.env_hdr(VD / "build" / "env_toy.hdr")
KINDS = ("sedan", "hatch", "suv", "sedan", "luxury", "hatch", "van", "suv")


def shot(scene, eye, target, fov, at=(640, 360), exposure=None):
    """Camera at `eye` looking at `target`, `fov` degrees across the frame's height; target drawn at pixel `at`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    cam = scene.camera
    cam.tone_mapping = "linear"
    cam.exposure = exposure or 1.05
    cam.bloom = 0.02
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=np.arccos(d[2] / f), theta=np.arctan2(d[1], d[0]),
                                 zoom=4.0 / (f * np.tan(np.radians(fov) / 2)), focal_distance=f)
    sx = (at[0] / W - 0.5) * m.config.frame_width
    sy = (0.5 - at[1] / H) * 8.0
    three.pin_to_screen(scene, target, np.array([sx, sy, 0.0]))


def lights(scene, sun=1.0):
    rig = X["light"]["city"]
    scene.add(m.EnvironmentLight(ENV, intensity=rig["env"]),
              m.SunLight(np.array(rig["key"], float), color=rig["color"], intensity=rig["i"] * sun, shadows=True),
              m.SunLight(np.array(rig["rim"], float), color=rig["rim_color"], intensity=rig["rim_i"], shadows=False))


def car(road, s, i, lane=0.0, color=None, brake=False, kind=None):
    x, y, yaw = grid.place(road, s, lane)
    return C.Car(x, y, 0.0, yaw, 0.5, color or X["cars"][i % len(X["cars"])],
                 kind=kind or KINDS[i % len(KINDS)], brake=brake, girth=1.15)


def traffic(state="before", you=None):
    """before: half the cars each way (narrow roads moving, expressways spaced);
    after: everyone on narrow + shortcut, expressways empty."""
    out, i = [], 0
    for name in ("narrow_top", "narrow_bot"):
        r = grid.ROADS[name]
        gap = 1.1 if state == "before" else 0.62
        for s in np.arange(0.9, r.length - 0.6, gap):
            out.append(car(name, s, i, brake=state != "before")); i += 1
    for name in ("express_top", "express_bot"):
        r = grid.ROADS[name]
        if state == "after":
            continue
        rng = np.random.default_rng(len(name))
        for s in np.arange(1.2, r.length - 1.0, 1.9):
            lane = rng.choice([-0.7, -0.25, 0.25, 0.7])
            out.append(car(name, s + rng.uniform(-0.3, 0.3), i, lane=lane)); i += 1
    if state == "after":
        r = grid.ROADS["shortcut"]
        for s in np.arange(0.5, r.length - 0.4, 0.7):
            out.append(car("shortcut", s, i, lane=0.3, brake=True)); i += 1
    if you:
        out.append(car(you[0], you[1], 0, color=X["you"], kind="sedan"))
    return out


def sky():
    return G.sky_dome(radius=60.0)


def city(scene, state="before", shortcut=0.0, barrier=1.0, strips=True, you=None):
    scene.add(sky(), grid.scenery(shortcut > 0))
    if shortcut > 0:
        scene.add(grid.barriers(barrier))
    if strips:
        for name in ("narrow_top", "narrow_bot", "express_top", "express_bot"):
            scene.add(grid.role_lines(name))
        if shortcut > 0:
            scene.add(grid.role_lines("shortcut", shortcut))
    scene.add(C.fleet(traffic(state, you)))
    lights(scene)


def aerial(scene):  # the whole city, oblique from the south
    city(scene, "before")
    shot(scene, (-4.0, -27.0, 14.0), (0.0, 0.5, 0.0), 44, at=(640, 400))


def aerial_after(scene):
    city(scene, "after", shortcut=1.0)
    shot(scene, (3.0, -25.0, 15.0), (0.0, 0.5, 0.0), 44)


def street(scene):  # frame 0: low behind your car on the narrow street, the new shortcut ahead
    r = grid.ROADS["narrow_top"]
    s = r.length - 2.6
    x, y, yaw = r.at(s)
    city(scene, "before", shortcut=1.0, you=("narrow_top", s))
    back = np.array([-np.cos(yaw), -np.sin(yaw)])
    mx, my, _ = grid.ROADS["shortcut"].at(grid.ROADS["shortcut"].length * 0.6)
    shot(scene, (x + back[0] * 1.5 + 0.3, y + back[1] * 1.5 + 0.35, 0.75), (mx, my, 0.1), 46, at=(700, 420))


def junction(scene):  # close top-down-ish look at A, where the shortcut meets the narrow street and the expressway
    city(scene, "before", shortcut=1.0)
    shot(scene, (-1.0, -5.5, 9.0), (-0.6, 1.2, 0.0), 40)


def shop(scene, k):
    import workshop as WS
    rig = X["light"]["city"]
    scene.add(m.EnvironmentLight(ENV, intensity=0.5),
              m.SunLight(np.array([3.0, -4.0, 4.0]), color="#FFE2B8", intensity=3.4, shadows=True),
              m.SunLight(np.array([-3.0, 2.0, 3.0]), color="#9FC0FF", intensity=0.6, shadows=False))
    scene.add(WS.room(chalk_z=WS.weight_bottom(0.0)), WS.rig(k))
    shot(scene, (1.0, -7.0, 2.4), (0.0, 0.0, 2.4), 44)


def shop_before(scene):
    shop(scene, 0.0)


def shop_after(scene):
    shop(scene, 1.0)


def topdown(scene):  # the handover to the paper map
    city(scene, "before", shortcut=1.0)
    shot(scene, (0.0, -0.01, 50.0), (0.0, 0.0, 0.0), 27, exposure=1.35)


SHOTS = {"toy_aerial": aerial, "toy_aerial_after": aerial_after, "toy_street": street, "toy_topdown": topdown, "toy_junction": junction, "shop_before": shop_before, "shop_after": shop_after}
_OLD = {"ld_aerial": aerial, "ld_aerial_after": aerial_after, "ld_street": street, "ld_topdown": topdown}


def render(name):
    build = SHOTS[name]

    class Still(m.ThreeDScene):
        def construct(self):
            build(self)
            self.wait(0.1)

    stills.grab(Still, ["end"])["end"].convert("RGB").save(HERE / f"{name}.png")
    print(name, flush=True)


if __name__ == "__main__":
    for n in [a for a in sys.argv[1:] if "x" not in a] or list(SHOTS):
        render(n)
