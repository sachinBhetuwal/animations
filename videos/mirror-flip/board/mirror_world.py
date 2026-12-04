"""A true mirror made of geometry: the mirror stands in the plane y = 0, and every reflection is the
object's own vertices with y negated, behind a tinted pane. x right, y away from the camera, z up."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import world3d as w3  # sets the 9:16 pixel size and the table

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

from kit import three

REFLECT = np.diag((1.0, -1.0, 1.0))
TURN_SIDE = np.diag((-1.0, -1.0, 1.0))  # about the upright axis
TURN_OVER = np.diag((1.0, -1.0, -1.0))  # top over bottom
KEEP = np.eye(3)
MW, MH = 6.4, 6.2  # mirror glass


def setup(scene, phi=63, zoom=1.0, aim=(0.0, -0.6, 1.7), screen_y=790, theta=-90):
    cam = scene.camera
    cam.exposure, cam.ambient_occlusion = 0.82, 0.6
    scene.set_camera_orientation(phi=phi * m.DEGREES, theta=theta * m.DEGREES, zoom=zoom, focal_distance=36)
    scene.add(m.EnvironmentLight(intensity=0.75),
              m.SunLight(np.array((-4.0, -0.2, 9.0)), color="#FFFAF2", intensity=1.0))
    three.pin_to_screen(scene, np.array(aim, float), np.array((0.0, (960 - screen_y) / 135, 0.0)))
    scene.add(w3.table())


def quad(corners, uv, **kw):
    return m.MeshMobject(np.array(corners, float), np.array(((0, 1, 2), (0, 2, 3))), uvs=np.array(uv, float), **kw)


UV = ((0, 1), (1, 1), (1, 0), (0, 0))


def plate(centre, w, h, turn=KEEP, image=None, color="#FFFFFF", opacity=1.0, lift=0.0, mirrored=False):
    """An upright rectangle whose front faces the camera (-y) before `turn`, turned about its centre.
    mirrored=True draws its reflection."""
    c = np.array(centre, float)
    local = np.array(((-w / 2, -lift, -h / 2), (w / 2, -lift, -h / 2), (w / 2, -lift, h / 2), (-w / 2, -lift, h / 2)))
    v = local @ turn.T + c
    if mirrored:
        v = v @ REFLECT
    if image is None:
        return m.MeshMobject(v, np.array(((0, 1, 2), (0, 2, 3))), fill_color=color, fill_opacity=opacity)
    return quad(v, UV, texture=np.ascontiguousarray(np.array(image.convert("RGBA"))))


def word_image(word="FRESH", bg=(255, 255, 255, 255), ink=(22, 27, 38, 255), border=True):
    im = Image.new("RGBA", (1100, 640), bg)
    d = ImageDraw.Draw(im)
    if border:
        d.rounded_rectangle((18, 18, 1082, 622), 40, outline=(232, 90, 60, 255), width=22)
    f = w3.font(290, "Black")
    d.text((550, 320), word, font=f, fill=ink, anchor="mm")
    return im


def back_image():
    im = Image.new("RGBA", (1100, 640), (244, 238, 225, 255))
    d = ImageDraw.Draw(im)
    for y in range(90, 640, 90):
        d.line((70, y, 1030, y), fill=(196, 208, 222, 255), width=6)
    return im


def rounded_face(centre, w, h, r, image, turn, lift, mirrored):
    c = np.array(centre, float)
    o = w3.outline(w, h, r, 10)
    n = len(o)
    local = np.vstack([np.c_[o[:, 0], np.full(n, -lift), o[:, 1]], (0, -lift, 0)])
    uv = np.c_[local[:, 0] / w + 0.5, 0.5 - local[:, 2] / h]
    v = local @ turn.T + c
    if mirrored:
        v = v @ REFLECT
    F = np.array([(n, i, (i + 1) % n) for i in range(n)])
    return m.MeshMobject(v, F, uvs=uv, texture=np.ascontiguousarray(np.array(image.convert("RGBA"))))


def card(centre, turn=KEEP, w=3.0, h=1.75, word="FRESH", reflection=True, real=True):
    """The word card, thick rounded stock. Its printed face is towards the camera when turn is KEEP;
    TURN_SIDE / TURN_OVER show it to the mirror."""
    out = []
    t, r = 0.07, 0.14
    for mirrored in ([False] if real else []) + ([True] if reflection else []):
        c = np.array(centre, float) * (1, -1 if mirrored else 1, 1)
        out.append(upright(w, h, t, c, "#F6F1E6", "matte", r=r))
        out.append(rounded_face(centre, w - 0.03, h - 0.03, r - 0.015, word_image(word), turn, t / 2 + 0.004, mirrored))
        out.append(rounded_face(centre, w - 0.03, h - 0.03, r - 0.015, back_image(), turn, -t / 2 - 0.004, mirrored))
    return m.Group(*out)


def clear_sheet(centre, w=3.0, h=1.75, word="FRESH"):
    img = word_image(word, bg=(210, 236, 255, 70), border=False)
    ImageDraw.Draw(img).rectangle((6, 6, 1094, 634), outline=(120, 170, 215, 255), width=12)
    return m.Group(*[plate(centre, w, h, KEEP, img, mirrored=r) for r in (False, True)])


def upright(w, h, d, centre, color, mat="satin", r=0.1):
    """A rounded upright slab, thickness d along y."""
    r = min(r, w / 2.05, h / 2.05)
    bev = min(0.035, d / 3, r / 2)
    s = w3.slab(w, h, r, [(bev, -d / 2), (bev * 0.3, -d / 2 + bev * 0.4), (0, -d / 2 + bev),
                          (0, d / 2 - bev), (bev * 0.3, d / 2 - bev * 0.4), (bev, d / 2)], color, three.material(mat))
    return s.rotate(90 * m.DEGREES, axis=m.RIGHT, about_point=m.ORIGIN).shift(np.array(centre, float))


def wood_image(w=1024, h=128, seed=3):
    rng = np.random.default_rng(seed)
    grain = np.zeros((h, w))
    for sx, sy, a in ((320, 7, 1.0), (90, 3, 0.55), (14, 1, 0.3)):
        n = rng.random((h // sy + 2, w // sx + 2)).astype(np.float32)
        grain += a * np.array(Image.fromarray(n).resize((w + 2 * sx, h + 2 * sy), Image.BICUBIC))[:h, :w]
    grain = (grain - grain.mean()) / grain.std()
    img = np.array((139, 88, 54.0))[None, None] * (1 + 0.13 * grain)[..., None]
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert("RGBA")


def mirror():
    """A standing wooden mirror: grained, bevelled frame, brass lip, two feet; the pane lies over the reflections."""
    t, z0 = 0.30, 0.34
    zc = z0 + MH / 2
    wood, dark, brass = "#8B5836", "#6E432A", "#D2A64E"
    parts = []
    grain = np.ascontiguousarray(np.array(wood_image()))
    for cx, cz, w, h in ((0, z0 + MH + t / 2, MW + 2 * t, t), (0, z0 - t / 2, MW + 2 * t, t),
                         (-(MW + t) / 2, zc, t, MH), ((MW + t) / 2, zc, t, MH)):
        parts.append(upright(w, h, 0.30, (cx, 0, cz), wood, r=0.09))
        # grain along the long side of each rail, on the front face
        long, short = max(w, h) - 0.12, min(w, h) - 0.10
        ax = np.array((1, 0, 0.0)) if w > h else np.array((0, 0, 1.0))
        bx = np.array((0, 0, 1.0)) if w > h else np.array((-1, 0, 0.0))
        c = np.array((cx, -0.153, cz))
        v = [c + ax * sa * long / 2 + bx * sb * short / 2 for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        parts.append(quad(v, UV, texture=grain, material=three.material("satin")))
    for cx, cz, w, h in ((0, z0 + MH - 0.03, MW, 0.07), (0, z0 + 0.03, MW, 0.07),
                         (-MW / 2 + 0.03, zc, 0.07, MH), (MW / 2 - 0.03, zc, 0.07, MH)):
        parts.append(upright(w, h, 0.07, (cx, -0.17, cz), brass, "gold", r=0.03))
    for s in (-1, 1):
        x = s * (MW / 2 + t / 2)
        parts.append(w3.slab(0.52, 1.35, 0.2, [(0.05, 0.0), (0, 0.04), (0, 0.15), (0.07, 0.2)], dark,
                             three.material("satin")).shift(np.array((x, 0, 0))))
        for px, pz in ((x, z0 - t / 2), (x, z0 + MH + t / 2)):
            parts.append(upright(0.14, 0.14, 0.06, (px, -0.19, pz), brass, "gold", r=0.068))
    pane = plate((0, 0, zc), MW, MH, color="#8FC6DA", opacity=0.13)
    shine = Image.new("RGBA", (640, 620), (255, 255, 255, 0))
    d = ImageDraw.Draw(shine)
    for x, wd, a in ((90, 70, 34), (200, 26, 26), (470, 40, 20)):
        d.polygon([(x, 0), (x + wd, 0), (x + wd - 230, 620), (x - 230, 620)], fill=(255, 255, 255, a))
    gloss = plate((0, 0, zc), MW, MH, image=shine, lift=0.03)
    return m.Group(pane, gloss, *parts)


def figure(x, y, turn="away", over=False, color="#4D7FB5", s=2.2, mirrored=False, arm="side"):
    """A pawn person facing +y ("away", like the viewer) or -y, one arm out with a coloured hand."""
    V, F = w3.figure(s * 135, 32)
    parts = [(V, F, color)]
    face = 1.0 if turn == "away" else -1.0
    if arm:
        tip = np.array((face * 0.55 * s, 0, 0.42 * s)) if arm == "side" else np.array((0, face * 0.55 * s, 0.42 * s))
        start = np.array((0, 0, 0.42 * s))
        for pts, col, r in (((start, tip), color, 0.055 * s), ((tip, tip), "#FF9A0E", 0.12 * s)):
            a, b = pts
            if np.allclose(a, b):
                hv, hf = w3.revolve([(0.001 + r * np.sin(t), -r * np.cos(t)) for t in np.linspace(0, np.pi, 10)], 20)
                parts.append((hv + a, hf, col))
            else:
                d = (b - a) / np.linalg.norm(b - a)
                u = np.cross(d, (0, 0, 1))
                u /= np.linalg.norm(u)
                v = np.cross(d, u)
                ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
                ring = np.array([r * (np.cos(t) * u + np.sin(t) * v) for t in ang])
                av = np.vstack([ring + a, ring + b])
                af = np.array([f for i in range(16) for f in ((i, (i + 1) % 16, 16 + (i + 1) % 16), (i, 16 + (i + 1) % 16, 16 + i))])
                parts.append((av, af, col))
    out = []
    for v, f, col in parts:
        v = v + np.array((x, y, 0.0))
        if mirrored:
            v = v @ REFLECT
        out.append(m.MeshMobject(v, f, fill_color=col, material=three.material("satin")))
    return m.Group(*out)


def arrow(a, b, color, r=0.07):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    ang = np.linspace(0, 2 * np.pi, 20, endpoint=False)
    ring = lambda p, rad: np.array([p + rad * (np.cos(t) * u + np.sin(t) * v) for t in ang])
    neck = b - d * r * 5
    V = np.vstack([ring(a, r), ring(neck, r), ring(neck, r * 2.6), ring(b, 0.004)])
    F = [f for k in range(3) for i in range(20)
         for f in ((k * 20 + i, k * 20 + (i + 1) % 20, (k + 1) * 20 + (i + 1) % 20),
                   (k * 20 + i, (k + 1) * 20 + (i + 1) % 20, (k + 1) * 20 + i))]
    return m.MeshMobject(V, np.array(F), fill_color=color)


def chip(label, px, py, size=64, w=250, h=150, angle=0.0):
    """A paper card lying on the table at page position (px, py), in front of the mirror."""
    return w3.slip([(label, size, 0, w3.INK)], px, py, w, h, angle)
