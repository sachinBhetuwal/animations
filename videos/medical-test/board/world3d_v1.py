"""medical-test world: a bright studio table seen from just above. Real 3D phone, paper lab
slips and 3D people. 1 world unit = 135 reference px of the 1080x1920 layout."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from kit import layout, three

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.frame_height = 8.0 * 16 / 9
TABLE = "#E9E9EA"
m.config.background_color = TABLE
INK, GREY, RED, AMBER, BLUE, CLEARED = "#161B26", "#6B7280", "#E0343A", "#FF9A0E", "#4D7FB5", "#C3C7CF"
INTER = "/usr/share/fonts/rsms-inter-fonts/Inter.ttc"
U = 135.0


def W(px, py, z=0.0):
    return np.array([(px - 540) / U, (960 - py) / U, z])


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
    path = HERE.parent / "assets" / "table.png"
    if not path.exists():
        rng = np.random.default_rng(5)
        n = 2048
        a = np.zeros((n, n, 3)) + np.array((233, 233, 234.0))
        for cell, amp in ((256, 0.5), (32, 0.4), (4, 0.9), (1, 0.8)):
            g = rng.normal(0, 1, (n // cell + 1, n // cell + 1)).astype(np.float32)
            a += amp * np.array(Image.fromarray(g).resize((n + cell, n + cell), Image.BICUBIC))[:n, :n, None]
        path.parent.mkdir(exist_ok=True)
        Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(path)
    return face(44, 44, 0.1, Image.open(path), -0.001, three.material("matte"))


# ── the phone ────────────────────────────────────────────────────────────────────────────

def screen_image(w=900, h=1850, stamp=1.0, common=1.0, accuracy=1.0, glow=0.0, spin=0.0):
    S = 1
    im = Image.new("RGB", (w, h), "#F3F4F7")
    d = ImageDraw.Draw(im)
    d.text((70, 48), "9:41", font=font(44, "SemiBold"), fill=INK)
    d.rounded_rectangle((w // 2 - 135, 34, w // 2 + 135, 112), 39, fill="#05060A")
    for k in range(4):
        d.rounded_rectangle((w - 232 + k * 20, 84 - 12 - k * 8, w - 220 + k * 20, 90), 3, fill=INK)
    d.rounded_rectangle((w - 132, 54, w - 60, 90), 10, outline=INK, width=4)
    d.rounded_rectangle((w - 125, 61, w - 76, 83), 5, fill=INK)
    d.text((70, 190), "Lab results", font=font(76, "Bold"), fill=INK)
    d.text((70, 296), "New result available", font=font(42, "Medium"), fill=GREY)
    d.rounded_rectangle((44, 400, w - 44, 880), 56, fill="white")
    d.text((w / 2, 485), "Rare disease screening", font=font(46, "SemiBold"), fill=INK, anchor="mm")
    if stamp <= 0:  # still loading
        d.rounded_rectangle((100, 560, w - 100, 790), 44, fill="#EEF0F4")
        for k in range(3):
            on = (int(spin * 6) % 3) == k
            r = 24 if on else 17
            cx = w / 2 + (k - 1) * 90
            d.ellipse((cx - r, 675 - r, cx + r, 675 + r), fill="#4B5563" if on else "#B8BEC8")
    else:
        d.rounded_rectangle((100, 560, w - 100, 790), 44, fill="#FFF0D9")
        d.text((w / 2, 675), "POSITIVE", font=font(round(138 * stamp), "ExtraBold"), fill="#D97300", anchor="mm")
    typed = "1 in 1,000"[: round(common * 10)]
    amber = np.array((255, 240, 217)) * glow + 255 * (1 - glow)
    for y, label, value, size, show in ((940, "How common", typed, 88, common),
                                       (1290, "Test accuracy", "99%", round(170 * max(accuracy, 0.01)), accuracy)):
        if show <= 0:  # grey placeholder bars while the details load
            d.rounded_rectangle((44, y, w - 44, y + 310), 56, fill="#FAFAFC")
            d.rounded_rectangle((w // 2 - 150, y + 70, w // 2 + 150, y + 106), 18, fill="#E3E6EC")
            d.rounded_rectangle((w // 2 - 230, y + 170, w // 2 + 230, y + 240), 35, fill="#E3E6EC")
            continue
        fill = tuple(int(c) for c in amber) if y > 1000 else "white"
        d.rounded_rectangle((44, y, w - 44, y + 310), 56, fill=fill)
        d.text((w / 2, y + 66), label, font=font(44, "Medium"), fill=GREY, anchor="mm")
        if value:
            d.text((w / 2, y + 195), value, font=font(max(size, 4), "ExtraBold"), fill=INK, anchor="mm")
    d.rounded_rectangle((w // 2 - 160, h - 40, w // 2 + 160, h - 24), 8, fill=INK)
    shine = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    shine = np.clip(1 - np.abs((xx + yy * 0.55) - 420) / 360, 0, 1) * 16
    a = np.array(im, np.float32) + shine[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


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
