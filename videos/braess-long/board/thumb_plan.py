"""The town as a pen drawing, through the very camera of plate_split_a (thumb2.py AERIAL): the
toy world's own roads, junctions, buildings, houses, trees and cars, projected and drawn as ink
lines on the video's paper (hidden lines removed by painting far to near). No 3D render needed.

    cd videos/braess-long && PYTHONPATH=../.. <python> board/thumb_plan.py [1920x1080]
    -> build/thumb/plan_lines.png (+ plan_check.png: the lines over the render, to check alignment)
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import toydev as T  # noqa: E402  (paths, config)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import toy  # noqa: E402
from heroes import traffic  # noqa: E402
from look import LOOK  # noqa: E402
from thumb2 import AERIAL  # noqa: E402

PA = LOOK.extra["paper"]
SS = 2  # supersampling
W, H = T.W * SS, T.H * SS
EYE, TARGET, FOV = (np.asarray(v, float) for v in AERIAL[:2]), None, AERIAL[2]
EYE, TARGET = np.asarray(AERIAL[0], float), np.asarray(AERIAL[1], float)
AT = np.array([W / 2, H * 0.55])  # as in thumb2.plate('split_a')
fwd = (TARGET - EYE) / np.linalg.norm(TARGET - EYE)
right = np.cross(fwd, [0, 0, 1.0])
right /= np.linalg.norm(right)
up = np.cross(right, fwd)
F = (H / 2) / np.tan(np.radians(FOV) / 2)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def proj(p):
    p = np.atleast_2d(np.asarray(p, float))
    if p.shape[1] == 2:
        p = np.c_[p, np.zeros(len(p))]
    v = p - EYE
    d = v @ fwd
    return np.c_[AT[0] + F * (v @ right) / d, AT[1] - F * (v @ up) / d]


def depth(p):
    return float((np.asarray(p, float) - EYE) @ fwd)


INK, MUTED, PAPER = rgb(PA["ink"]), rgb(PA["muted"]), rgb(PA["paper"])
SIDE, BLOCK = rgb("#E6DDCB"), rgb(PA["block"])
LW = 3 * SS


def pts(a):
    return [tuple(map(float, q)) for q in a]


def offset(p, off):
    return toy._offset(np.asarray(p, float), off)


def draw(after=False):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    # minor streets: two thin muted kerb lines each
    for a, b in toy.minor_streets():
        seg = np.linspace(a, b, 40)
        for off in (-toy.HALF["minor"], toy.HALF["minor"]):
            d.line(pts(proj(offset(seg, off))), fill=MUTED, width=SS)
    # the story roads (no shortcut: the plan before it), kerbs in ink, the role colour down the middle
    for name in ("narrow_top", "express_top", "express_bot", "narrow_bot") + (("shortcut",) if after else ()):
        r = toy.ROADS[name]
        ring = np.vstack([offset(r.p, r.half), offset(r.p, -r.half)[::-1]])
        d.polygon(pts(proj(ring)), fill=PAPER)
        for off in (r.half, -r.half):
            d.line(pts(proj(offset(r.p, off))), fill=INK, width=LW)
        col = rgb({"narrow": PA["jam"] if after else PA["narrow"], "express": PA["express"],
                   "shortcut": PA["shortcut"]}[r.kind])
        d.line(pts(proj(r.p)), fill=col, width=int(2.5 * LW))
    # junctions: a ring road round an island
    for node in (toy.H, toy.A, toy.B, toy.W):
        for rad, fill in ((toy.JUNCTION_R, PAPER), (0.42, BLOCK)):
            c = np.array([[node[0] + rad * np.cos(q), node[1] + rad * np.sin(q)] for q in np.linspace(0, 2 * np.pi, 48)])
            d.polygon(pts(proj(c)), fill=fill, outline=INK, width=LW)
    # cars, buildings, houses, trees: far to near, each its visible faces filled then outlined
    global CAR_TOP, CAR_SIDE
    CAR_TOP, CAR_SIDE = ((rgb("#F2A497"), rgb("#D9705F")) if after else (rgb("#FFFFFF"), rgb("#F1ECE2")))
    things = []
    for kind, fn in (("bld", toy.buildings), ("house", toy.houses), ("tree", toy.trees)):
        toy.CASTERS.clear()
        fn()
        things += [(kind, b) for b in toy.CASTERS]
    for c in traffic("all" if after else "split"):
        if c.x > 1.0 or True:
            things.append(("car", c))
    def key(t):
        kind, b = t
        if kind == "car":
            return depth([b.x, b.y, 0.1])
        x0, x1, y0, y1, h = b
        return depth([(x0 + x1) / 2, (y0 + y1) / 2, h / 2])
    def visible(t):
        kind, b = t
        if kind == "car":
            c = [[b.x, b.y, 0.1]]
        else:
            x0, x1, y0, y1, h = b
            c = [[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (0, h)]
        if min(depth(q) for q in c) < 1.0:
            return False
        q = proj(c)
        return q[:, 0].max() > -50 and q[:, 0].min() < W + 50 and q[:, 1].max() > -50 and q[:, 1].min() < H + 50
    things = [t for t in things if visible(t)]
    for kind, b in sorted(things, key=key, reverse=True):
        if kind == "car":
            L, Wd, h = b.length, b.length * 0.48, b.length * 0.42
            cy, sy = np.cos(b.yaw), np.sin(b.yaw)
            fx, fy = np.array([cy, sy]) * L / 2, np.array([-sy, cy]) * Wd / 2
            c = np.array([b.x, b.y])
            foot = [c + fx + fy, c + fx - fy, c - fx - fy, c - fx + fy]
            box(d, foot, h, CAR_TOP, CAR_SIDE)
        elif kind == "tree":
            x0, x1, y0, y1, h = b
            x, y, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 1.5
            d.line(pts(proj([[x, y, 0], [x, y, h * 0.45]])), fill=INK, width=LW)
            ring = np.array([[x + r * np.cos(q), y + r * np.sin(q), h * 0.62] for q in np.linspace(0, 2 * np.pi, 24)])
            d.polygon(pts(proj(ring)), fill=rgb("#E3E9D2"), outline=INK, width=LW)
        else:
            x0, x1, y0, y1, h = b
            box(d, [np.array(v) for v in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], h, PAPER, SIDE)
    return im.resize((T.W, T.H), Image.LANCZOS)


def cross2(u, v):
    return float(u[0] * v[1] - u[1] * v[0])


def box(d, foot, h, top_fill, side_fill):
    n = len(foot)
    for i in range(n):  # the sides that face the camera
        a, b = foot[i], foot[(i + 1) % n]
        mid = np.r_[(a + b) / 2, h / 2]
        nrm = np.r_[b[1] - a[1], -(b[0] - a[0]), 0.0]
        if np.dot(nrm, EYE - mid) * np.sign(cross2(foot[1] - foot[0], foot[2] - foot[1])) < 0:
            continue
        q = proj([[*a, 0], [*b, 0], [*b, h], [*a, h]])
        d.polygon(pts(q), fill=side_fill, outline=INK, width=LW)
    d.polygon(pts(proj([[*v, h] for v in foot])), fill=top_fill, outline=INK, width=LW)


if __name__ == "__main__":
    out = HERE.parent / "build" / "thumb"
    im = draw()
    im.save(out / "plan_lines.png")
    draw(after=True).save(out / "plan_lines_after.png")
    ren = Image.open(out / "plate_split_a.png").convert("RGB").resize(im.size)
    Image.blend(ren, im, 0.5).save(out / "plan_check.png")
    print(out / "plan_lines.png")
