"""medical-test world: a bright studio table seen from just above. Real 3D phone, paper lab
slips and 3D people. 1 world unit = 135 reference px of the 1080x1920 layout."""
import os
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from kit import layout, three

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.frame_height = 8.0 * 16 / 9
TABLE = os.environ.get("TABLE", "#C6C0EC")  # lavender (user pick)
TABLE_RGB = tuple(int(TABLE[i:i + 2], 16) for i in (1, 3, 5))
m.config.background_color = TABLE
INK, GREY, RED, AMBER, BLUE, CLEARED = "#161B26", "#6B7280", "#E0343A", "#FF9A0E", "#4D7FB5", "#C3C7CF"
INTER = "/usr/share/fonts/rsms-inter-fonts/Inter.ttc"
U = 135.0


def W(px, py, z=0.0):
    return np.array([(px - 540) / U, (960 - py) / U, z])


@lru_cache(maxsize=None)
def font(px, weight="Bold"):
    import subprocess
    path = subprocess.run(["fc-match", "-f", "%{file}|%{index}", f"Inter:style={weight}"],
                          capture_output=True, text=True).stdout
    file, index = path.split("|")
    f = ImageFont.truetype(file, px, index=int(index) & 0xFFFF)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def setup(scene, phi=24, zoom=1.0, aim=(540, 900)):
    cam = scene.camera
    cam.exposure = 0.82
    cam.ambient_occlusion = 0.6
    scene.set_camera_orientation(phi=phi * m.DEGREES, theta=-90 * m.DEGREES, zoom=zoom, focal_distance=48)
    scene.add(m.EnvironmentLight(intensity=0.72), m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05))
    three.pin_to_screen(scene, W(*aim), layout.STAGE_CORE.center * 0 + np.array((0.0, (960 - aim[1]) / U, 0.0)))
    scene.add(table())


# ── meshes ───────────────────────────────────────────────────────────────────────────────

def outline(w, h, r, n=14):
    """Rounded rectangle, counter-clockwise, centred."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        a = np.radians(np.linspace(a0, a0 + 90, n))
        pts.append(np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1))
    return np.vstack(pts)


def slab(w, h, r, levels, color, mat):
    """A rounded slab. levels: [(inset, z), ...] bottom to top (the edge profile)."""
    rings = []
    for inset, z in levels:
        o = outline(w - 2 * inset, h - 2 * inset, max(r - inset, 0.01))
        rings.append(np.c_[o, np.full(len(o), z)])
    n = len(rings[0])
    V = np.vstack(rings)
    F = []
    for k in range(len(rings) - 1):
        a, b = k * n, (k + 1) * n
        for i in range(n):
            j = (i + 1) % n
            F += [(a + i, a + j, b + j), (a + i, b + j, b + i)]
    top = len(V)
    V = np.vstack([V, rings[-1], [0, 0, levels[-1][1]]])
    c = top + n
    F += [(c, top + i, top + (i + 1) % n) for i in range(n)]
    return m.MeshMobject(V, np.array(F), fill_color=color, material=mat)


def face(w, h, r, image, z, mat=None):
    """A rounded, textured flat face lying on the table, facing up."""
    o = outline(w, h, r)
    n = len(o)
    V = np.vstack([np.c_[o, np.full(n, z)], [0, 0, z]])
    uv = np.c_[V[:, 0] / w + 0.5, 0.5 - V[:, 1] / h]
    F = np.array([(n, i, (i + 1) % n) for i in range(n)])
    kw = dict(material=mat) if mat else {}
    return m.MeshMobject(V, F, uvs=uv, texture=np.ascontiguousarray(np.array(image.convert("RGBA"))), **kw)


def table():
    path = HERE.parent / "assets" / f"table_{TABLE[1:]}.png"
    if not path.exists():
        rng = np.random.default_rng(5)
        n = 2048
        a = np.zeros((n, n, 3)) + np.array(tuple(map(float, TABLE_RGB)))
        for cell, amp in ((256, 0.5), (32, 0.4), (4, 0.9), (1, 0.8)):
            g = rng.normal(0, 1, (n // cell + 1, n // cell + 1)).astype(np.float32)
            a += amp * np.array(Image.fromarray(g).resize((n + cell, n + cell), Image.BICUBIC))[:n, :n, None]
        path.parent.mkdir(exist_ok=True)
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(path)
    return face(44, 44, 0.1, Image.open(path), -0.001, three.material("matte"))


# ── the phone ────────────────────────────────────────────────────────────────────────────

def screen_image(w=900, h=1850, stamp=1.0, common=1.0, accuracy=1.0, glow=0.0, spin=0.0):
    """The result screen of a made-up health app, drawn at twice the size and scaled down."""
    S = 2
    mix = lambda a, b, t: tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))
    yy = np.linspace(0, 1, h * S)[:, None, None]
    page = np.array((244, 245, 250.0)) * np.ones((h * S, w * S, 3))
    head = np.array((28, 31, 74.0)) + (np.array((74, 84, 178.0)) - (28, 31, 74)) * np.clip(yy / (560 / h), 0, 1)
    page[:560 * S] = head[:560 * S]
    im = Image.fromarray(page.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    B = lambda *v: [x * S for x in v]

    def text(x, y, value, size, color, weight="Bold", anchor="lm"):
        d.text((x * S, y * S), value, font=font(size * S, weight), fill=color, anchor=anchor)

    def rrect(box, r, fill, outline=None, width=0):
        d.rounded_rectangle(B(*box), r * S, fill=fill, outline=outline, width=width * S)

    def circle(x, y, r, fill=None, outline=None, width=0):
        d.ellipse(B(x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=width * S)

    def card(box, fill=(255, 255, 255)):
        nonlocal d
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle(B(box[0] + 6, box[1] + 18, box[2] - 6, box[3] + 20), 56 * S,
                                             fill=(30, 36, 90, 46))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20 * S)))
        d = ImageDraw.Draw(im)
        rrect(box, 56, fill)

    # status bar and app header
    white, soft = (255, 255, 255), (188, 196, 240)
    text(76, 74, "9:41", 40, white, "SemiBold")
    rrect((w // 2 - 130, 34, w // 2 + 130, 112), 39, (4, 5, 9))
    for k in range(4):
        rrect((w - 238 + k * 19, 80 - k * 8, w - 226 + k * 19, 92), 3, white)
    rrect((w - 138, 58, w - 68, 92), 10, None, white, 3)
    rrect((w - 131, 65, w - 82, 85), 5, white)
    circle(106, 206, 44, (64, 214, 190))
    rrect((97, 180, 115, 232), 6, (17, 40, 70))
    rrect((80, 197, 132, 215), 6, (17, 40, 70))
    text(172, 206, "MyLab", 46, white, "Bold")
    circle(w - 108, 206, 44, (255, 255, 255, 255))
    circle(w - 108, 193, 15, (74, 84, 178))
    d.pieslice(B(w - 137, 212, w - 79, 262), 180, 360, fill=(74, 84, 178))
    text(66, 330, "Your results", 78, white, "ExtraBold")
    text(68, 408, "Screening test \u00b7 today", 40, soft, "Medium")

    # the result
    card((44, 470, w - 44, 960))
    text(w / 2, 540, "RARE DISEASE SCREEN", 34, (110, 118, 140), "Bold", "mm")
    if stamp <= 0:
        circle(w / 2, 705, 92, None, (231, 233, 243), 22)
        a0 = spin * 360
        d.arc(B(w / 2 - 92, 705 - 92, w / 2 + 92, 705 + 92), a0, a0 + 100, fill=(74, 84, 178), width=22 * S)
        text(w / 2, 865, "Analysing sample\u2026", 46, (80, 88, 112), "SemiBold", "mm")
    else:
        k = stamp
        circle(w / 2, 660, 92 * k, (255, 236, 204))
        circle(w / 2, 660, 66 * k, (255, 154, 14))
        rrect((w / 2 - 9 * k, 660 - 36 * k, w / 2 + 9 * k, 660 + 10 * k), 9, white)
        circle(w / 2, 660 + 32 * k, 11 * k, white)
        text(w / 2, 842, "POSITIVE", round(132 * k), (214, 106, 0), "ExtraBold", "mm")
        text(w / 2, 922, "Marker detected", 36, (150, 112, 70), "Medium", "mm")

    # how common it is
    card((44, 992, w - 44, 1300))
    if common <= 0:
        circle(170, 1146, 74, (236, 238, 245))
        rrect((290, 1086, 560, 1120), 17, (231, 233, 241))
        rrect((290, 1160, 720, 1224), 32, (231, 233, 241))
    else:
        circle(170, 1146, 74, (230, 233, 255))
        for dx, k in ((-34, 0.72), (34, 0.72), (0, 1.0)):
            col = (74, 84, 178) if dx == 0 else (150, 158, 220)
            circle(170 + dx, 1146 - 22 * k, 17 * k, col)
            d.pieslice(B(170 + dx - 30 * k, 1146 + 2, 170 + dx + 30 * k, 1146 + 2 + 66 * k), 180, 360, fill=col)
        text(290, 1086, "How common", 42, (110, 118, 140), "SemiBold")
        text(288, 1188, "1 in 1,000"[: round(common * 10)], 100, (22, 27, 38), "ExtraBold")

    # how accurate the test is: a ring that fills up
    card((44, 1332, w - 44, 1706), mix((255, 255, 255), (255, 238, 208), glow))
    cx, cy, r = 262, 1519, 150
    circle(cx, cy, r, None, mix((231, 233, 243), (250, 222, 180), glow), 30)
    if accuracy <= 0:
        rrect((480, 1460, 780, 1494), 17, (231, 233, 241))
        rrect((480, 1540, 700, 1574), 17, (231, 233, 241))
    else:
        sweep = 360 * 0.99 * min(accuracy, 1.0)
        d.arc(B(cx - r, cy - r, cx + r, cy + r), -90, -90 + sweep, fill=(26, 176, 150), width=30 * S)
        text(cx + 3, cy, "99%", max(round(94 * accuracy), 4), (22, 27, 38), "ExtraBold", "mm")
        text(478, 1482, "Test", 70, (22, 27, 38), "ExtraBold")
        text(478, 1564, "accuracy", 70, (22, 27, 38), "ExtraBold")

    # tab bar
    rrect((0, 1742, w, h + 60), 0, (255, 255, 255))
    for k, x in enumerate((140, 345, 555, 760)):
        col = (74, 84, 178) if k == 1 else (178, 183, 200)
        if k == 0:
            d.polygon(B(x - 26, 1778, x, 1756, x + 26, 1778), fill=col)
            rrect((x - 19, 1774, x + 19, 1800), 5, col)
        elif k == 1:
            rrect((x - 21, 1756, x + 21, 1802), 8, col)
            for j in range(3):
                rrect((x - 11, 1766 + j * 11, x + 11, 1771 + j * 11), 2, white)
        elif k == 2:
            rrect((x - 25, 1760, x + 25, 1802), 8, col)
            rrect((x - 25, 1772, x + 25, 1777), 1, white)
        else:
            circle(x, 1768, 13, col)
            d.pieslice(B(x - 25, 1784, x + 25, 1826), 180, 360, fill=col)
    rrect((w // 2 - 150, h - 24, w // 2 + 150, h - 10), 7, (22, 27, 38))
    return im.convert("RGB").resize((w, h), Image.LANCZOS)


def phone(px, py, height=900, angle=0.0):
    """A 3D phone lying on the table, its centre at (px, py), `height` reference px long."""
    h = height / U
    w = h * 0.487
    t = h * 0.045
    r = w * 0.17
    metal = three.material("brushed", roughness=0.32)
    body = slab(w, h, r, [(0.07, 0.01), (0.02, 0.04), (0, 0.09), (0, t - 0.06), (0.015, t - 0.02), (0.05, t)], "#A9ADB6", metal)
    glass = slab(w - 0.1, h - 0.1, r - 0.05, [(0, t - 0.01), (0.008, t + 0.012)], "#07080C", three.material("satin", roughness=0.2))
    img = screen_image()
    sw = w - 0.28
    scr = face(sw, sw * img.height / img.width, r - 0.14, img, t + 0.016)
    keys = m.Group(*[slab(0.09, kh, 0.04, [(0, t * 0.25), (0, t * 0.7), (0.015, t * 0.76)], "#8D919B", metal)
                     .shift(np.array((s * (w / 2 + 0.015), ky, 0)))
                     for s, ky, kh in ((-1, h * 0.22, 0.5), (-1, h * 0.12, 0.5), (1, h * 0.17, 0.75))])
    g = m.Group(keys, body, glass, scr)
    return g.rotate(angle * m.DEGREES, axis=m.OUT, about_point=m.ORIGIN).shift(W(px, py))


# ── paper slips ──────────────────────────────────────────────────────────────────────────

def slip(lines, px, py, w, h, angle=0.0, z=0.0, strike=False):
    """A thick paper card. lines: [(text, px size, dy from centre, colour)]."""
    k = 2
    im = Image.new("RGB", (w * k, h * k), "#FFFFFF")
    d = ImageDraw.Draw(im)
    for s, size, dy, color in lines:
        d.text((w * k / 2, h * k / 2 + dy * k), s, font=font(size * k, "ExtraBold" if size >= 60 else "Bold"),
               fill=color, anchor="mm")
    if strike:
        d.line((w * k * 0.14, h * k * 0.74, w * k * 0.86, h * k * 0.26), fill=RED, width=22)
    card = slab(w / U, h / U, 0.16, [(0.012, z), (0, z + 0.012), (0, z + 0.07), (0.012, z + 0.082)], "#F7F6F2", three.material("matte"))
    top = face(w / U - 0.03, h / U - 0.03, 0.15, im, z + 0.084)
    return m.Group(card, top).rotate(angle * m.DEGREES, axis=m.OUT, about_point=m.ORIGIN).shift(W(px, py))


# ── people ───────────────────────────────────────────────────────────────────────────────

def revolve(profile, n):
    """A solid of revolution about z from [(radius, z), ...], bottom to top."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    V = np.array([(r * np.cos(t), r * np.sin(t), z) for r, z in profile for t in a])
    F = []
    for k in range(len(profile) - 1):
        for i in range(n):
            j = (i + 1) % n
            F += [(k * n + i, k * n + j, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, (k + 1) * n + i)]
    return V, np.array(F)


def figure(s, n):
    """One person, `s` reference px tall on the page: rounded body and a head."""
    h = s / U
    body = [(0.001, 0), (0.25, 0), (0.27, 0.05), (0.25, 0.28), (0.20, 0.42), (0.12, 0.50), (0.001, 0.53)]
    head = [(0.001 + 0.19 * np.sin(t), 0.72 - 0.19 * np.cos(t)) for t in np.linspace(0, np.pi, 8)]
    Vb, Fb = revolve(body, n)
    Vh, Fh = revolve(head, n)
    return np.vstack([Vb, Vh]) * h, np.vstack([Fb, Fh + len(Vb)])


def people(spots, s, color, n=10):
    """All the people of one colour as one mesh. spots: [(px, py), ...]."""
    V, F = figure(s, n)
    allV = np.vstack([V + W(x, y) for x, y in spots])
    allF = np.vstack([F + k * len(V) for k in range(len(spots))])
    return m.MeshMobject(allV, allF, fill_color=color, material=three.material("satin"))


def halo(px, py, r, color=INK, width=7):
    """A flat ring on the table around someone."""
    a = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    V = np.array([(q / U * np.cos(t), q / U * np.sin(t), 0.012) for q in (r - width, r) for t in a])
    n = len(a)
    F = [f for i in range(n) for f in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n))]
    return m.MeshMobject(V + W(px, py), np.array(F), fill_color=color)
