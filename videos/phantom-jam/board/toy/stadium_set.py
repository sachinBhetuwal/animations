"""Stills (2026-11-30): the stadium is back (world.py's bowl, wall and gate, open to a braess sky),
lit like the paradox video, with a choice of car models.

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/toy/stadium_set.py lineup
    ... stadium_set.py <model> wide close you
"""
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]

import numpy as np

import world as W  # our stadium (and braess on the path)
import kit.short as ks

ks.configure(str(HERE / "x.py"), "final")
import manimgx as m  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import cars as C
import horizon as H
import marks as K
import models as MD
import shapes as G
import signs as SG
import stage
import town
from kit import stills

m.config.pixel_width, m.config.pixel_height = 1080, 1920
R, HALF, L = W.R, 0.7, 1.05
A0 = np.radians(-90)
WHITE, YOU = "#F6F3EA", "#2D62E8"
MODELS = {  # key: (label, source, name)
    "sedan": ("1  Sedan (ours)", "ours", "sedan"),
    "sports": ("2  Sports (ours)", "ours", "sports"),
    "suv": ("3  SUV (ours)", "ours", "suv"),
    "k-sedan": ("4  Sedan (pack)", "pack", "sedan"),
    "k-hatch": ("5  Sporty hatch (pack)", "pack", "hatchback-sports"),
    "k-suv": ("6  SUV (pack)", "pack", "suv"),
}


def ring_pt(a, r=R, z=0.02):
    return np.array([r * np.cos(a), r * np.sin(a), z])


def pack_car(name, x, y, yaw, color, brake):
    V, F, Cc, _, _ = MD.load("car", name)
    col = MD.repaint(Cc, MD.body_mask("car", name), G.rgb(color))
    size = L / float(np.ptp(V[:, 0]))
    c, s = np.cos(yaw), np.sin(yaw)
    Wv = V * size @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + [x, y, 0.02]
    mob = m.MeshMobject(Wv, F, vertex_colors=np.c_[col, np.ones(len(V))])
    mob.set_material(m.Material(roughness=0.4, reflectance=0.5))
    out = [mob]
    if brake:  # lit lamps on the tail
        d = np.array([c, s, 0.0])
        side = np.array([-s, c, 0.0])
        tail = np.array([x, y, 0.02]) - d * (L / 2 + 0.008)
        w = float(np.ptp(V[:, 1])) * size
        zz = float(V[:, 2].max()) * size * 0.45
        out.append(G.solid([G.box(tail + side * k * w * 0.3 + [0, 0, zz], (0.025, 0.12, 0.07), yaw=yaw) for k in (-1, 1)],
                           "#FF2A1F", lit=False))
    return out


def fleet(model, poses):
    """poses: (x, y, yaw, colour, brake)."""
    _, src, name = MODELS[model]
    if src == "ours":
        return m.Group(C.fleet([C.Car(x, y, 0.02, yaw, L, col, kind=name, brake=br, girth=1.1)
                                for x, y, yaw, col, br in poses]))
    return m.Group(*[mob for p in poses for mob in pack_car(name, *p)])


def ann(r0, r1, z, a0=0.0, a1=2 * np.pi, n=480):
    return W.annulus(r0, r1, a0, a1, z, n)


@lru_cache(maxsize=None)
def ground():
    """Mown grass inside the ring, a clay warning track to the wall, meadow outside."""
    n, E = 4096, 44.0
    ys, xs = np.mgrid[0:n, 0:n].astype(np.float32)
    x, y = (xs / n * 2 - 1) * E, (1 - ys / n * 2) * E
    r = np.hypot(x, y)
    broad, mid, fine = G.fbm(n, n, 300, 1, 4), G.fbm(n, n, 60, 3, 3), G.noise(n, n, 3, 2)
    a, b = G.rgb("#4E7A2E").astype(np.float32), G.rgb("#7DA63F").astype(np.float32)
    grass = a + (b - a) * np.clip((broad * 0.75 + mid * 0.25 - 0.3) * 2.1, 0, 1)[..., None]
    stripe = 0.5 + 0.5 * np.sign(np.sin((x * 0.8 + y * 0.6) * 2 * np.pi / 2.2))
    grass *= (0.92 + 0.14 * stripe)[..., None]
    clay = G.rgb("#C08A55") * (0.88 + 0.2 * mid + 0.08 * (fine - 0.5))[..., None]
    col = np.where(((r > 14.6) & (r < 17.5))[..., None], clay, grass) * (0.95 + 0.1 * fine)[..., None]
    q = G.quad_parts([(-E, E, -0.01), (E, E, -0.01), (E, -E, -0.01), (-E, -E, -0.01)])
    return G.textured(*q, G.rgba8(col), roughness=0.95, reflectance=0.2)


@lru_cache(maxsize=None)
def road():
    tex = town.asphalt("plain")
    surf = []
    for k in range(40):
        a0, a1 = 2 * np.pi * k / 40, 2 * np.pi * (k + 1) / 40
        V, F = ann(R - HALF, R + HALF, 0.012, a0, a1, 24)
        v = np.linspace(0, 1, 24)
        U = np.r_[np.c_[np.zeros(24), v], np.c_[np.ones(24), v]]
        surf.append(G.textured(V, F, U, tex, roughness=0.9, reflectance=0.25))
    kerb = G.solid([ann(R - HALF - 0.17, R + HALF + 0.17, 0.006)], "#CFC3A4", roughness=0.95)
    return m.Group(kerb, *surf)


def world(look_az):
    return m.Group(ground(), road(), W.stands(), W.wall(), W.gate(False, 1.0), H.sky(look_az, spread=120, radius=60.0))


def sign(n=30):
    face = SG.dots((("CARS", SG.AMBER, 1), (str(n), SG.AMBER, 2)))
    return SG.board((0.0, 4.5, 3.0), 4.4, face, phi=68, posts=2, ground=0.0)


def jam():
    knot = [A0 - 0.34 + 0.115 * k for k in range(7)]
    rest = np.linspace(knot[-1] + 0.24, knot[0] - 0.24 + 2 * np.pi, 23)
    return np.r_[knot, rest], np.r_[np.ones(7), np.zeros(23)]


VIEWS = {
    "wide": dict(eye=(0.0, -28.0, 27.0), target=(0.0, -1.2, 0.0), fov=68, at=(540, 940)),
    "close": dict(eye=ring_pt(A0 - 0.36, R + 3.6, 1.7), target=ring_pt(A0 + 0.05, R - 0.4, 0.3), fov=46, at=(540, 1010)),
    "you": dict(eye=ring_pt(A0 - 0.44, R + 0.2, 1.9), target=ring_pt(A0 + 0.16, R - 0.2, 0.3), fov=52, at=(540, 960)),
}


def shoot(path, view, cars_of, with_sign=True):
    d = np.asarray(view["target"], float) - np.asarray(view["eye"], float)
    az = float(np.degrees(np.arctan2(d[1], d[0])))

    class S(m.ThreeDScene):
        def construct(self):
            env = stage.env_hdr(HERE / "env_braess.hdr")
            self.add(m.EnvironmentLight(env, intensity=0.34),
                     m.SunLight(np.array((-6.0, -3.4, 4.6)), color="#FFC878", intensity=3.2, shadows=True),
                     m.SunLight(np.array((3.0, 6.0, 2.5)), color="#9FC0FF", intensity=0.6, shadows=False))
            self.add(world(az), cars_of())
            if with_sign:
                self.add(sign())
            W.aim(self, W.shot(**view), 0.9)
            self.camera.bloom, self.camera.ambient_occlusion = 0.05, 0.6
            self.wait(0.1)

    stills.grab(S, ["end"])["end"].convert("RGB").save(path)


def stadium(model, name):
    def cars_of():
        ang, br = jam()
        cs = fleet(model, [(*ring_pt(a)[:2], a + np.pi / 2, YOU if i == 3 else WHITE, bool(b))
                           for i, (a, b) in enumerate(zip(ang, br))])
        k = np.nonzero(br > 0.5)[0]
        red = G.solid([ann(R - HALF + 0.05, R + HALF - 0.05, 0.016, ang[k].min() - 0.055, ang[k].max() + 0.055, 90)],
                      "#FF4A47", lit=False, opacity=0.72)
        p = ring_pt(ang[3])
        return m.Group(red, K.ring(p[0], p[1], 0.04, r=0.85, width=0.07), W.contact([C.Car(
            *ring_pt(a)[:2], 0.02, a + np.pi / 2, L, WHITE) for a in ang]), cs)

    shoot(HERE / f"s_{model}_{name}.png", VIEWS[name], cars_of)


def lineup():
    view = dict(eye=ring_pt(A0 - 0.12, R + 2.2, 1.05), target=ring_pt(A0, R, 0.25), fov=62, at=(540, 960))
    tiles = []
    for key, (label, _, _) in MODELS.items():
        path = HERE / f"car_{key}.png"
        shoot(path, view, lambda key=key: fleet(key, [(*ring_pt(A0)[:2], A0 + np.pi / 2, "#D93A2E", False)]), False)
        im = Image.open(path).crop((0, 560, 1080, 1360)).resize((540, 400), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(G.font_file(), 34)
        f.set_variation_by_name("Bold")
        d.rectangle([0, 0, 540, 52], fill="#111111")
        d.text((16, 26), label, font=f, fill="white", anchor="lm")
        tiles.append(im)
    sheet = Image.new("RGB", (1090, 1220), "#808080")
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % 2) * 550, (i // 2) * 410))
    sheet.save(HERE.parent / "car_lineup.png")


if __name__ == "__main__":
    if sys.argv[1] == "lineup":
        lineup()
    else:
        model, names = sys.argv[1], sys.argv[2:]
        for n in names:
            stadium(model, n)
        paths = [str(HERE / f"s_{model}_{n}.png") for n in names]
        if len(paths) == 3:
            import subprocess
            subprocess.run(["ffmpeg", "-v", "error", "-y", *sum([["-i", p] for p in paths], []), "-filter_complex",
                            "[0]scale=540:-1[a];[1]scale=540:-1[b];[2]scale=540:-1[c];[a][b][c]hstack=3",
                            str(HERE.parent / "stadium_sheet.png")], check=True)
    print("ok")
