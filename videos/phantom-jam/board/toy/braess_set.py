"""Stills (2026-11-30): the ring built only from the braess-paradox video's own models (its cars,
trees, houses, mountains, barn, windmill, fields, asphalt, sign, sky, light), at braess scale.

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/toy/braess_set.py wide close you
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
BRAESS = ROOT / "videos" / "braess-paradox"
sys.path[:0] = [str(BRAESS), str(ROOT)]  # braess first: its own look, cars and town

import kit.short as ks

ks.configure(str(BRAESS / "scenes" / "x.py"), "final")
import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import cars as C  # noqa: E402
import horizon as H  # noqa: E402
import marks as K  # noqa: E402
import shapes as G  # noqa: E402
import signs as SG  # noqa: E402
import stage  # noqa: E402
import town  # noqa: E402
from kit import stills  # noqa: E402

m.config.pixel_width, m.config.pixel_height = 1080, 1920
R, HALF, CAR = 4.8, 0.27, 0.43
A0 = np.radians(-90)

# flat land, and the two mountains moved well outside the ring
town.height = lambda X, Y: np.zeros(np.broadcast(X, Y).shape)
town.hill_height_ring = town.hill_height
town.HILLS = ((-8.3, 7.4, 1.5, 2.4, np.radians(25), 2.6), (8.0, 9.2, 1.8, 2.9, np.radians(-30), 3.2))

VILLAGE = [(x, y, yaw) for x, y, yaw in ((-3.2, 7.0, 0.1), (-2.3, 7.3, 0.0), (-1.35, 7.1, -0.05), (-2.8, 8.2, 0.08),
                                          (-1.8, 8.4, 0.0), (2.0, 7.2, -0.1), (2.95, 7.0, -0.15), (3.9, 6.7, -0.2),
                                          (2.5, 8.3, -0.05), (7.2, 1.4, -1.4), (7.5, 0.35, -1.5), (-7.3, -0.4, 1.5),
                                          (-7.1, 0.75, 1.4), (-7.6, -1.5, 1.55))]
FARM, MILL = (-6.8, 3.9), (6.6, 4.4)


def ground():
    ppu = 150
    x0, x1, y0, y1 = town.EXT
    w, h = int((x1 - x0) * ppu), int((y1 - y0) * ppu)
    XX, YY = np.meshgrid((x0 + (np.arange(w, dtype=np.float32) + 0.5) / ppu).astype(np.float32),
                         (y1 - (np.arange(h, dtype=np.float32) + 0.5) / ppu).astype(np.float32))
    r = np.hypot(XX, YY)
    broad, mid, fine = G.fbm(h, w, 260, 1, 4), G.fbm(h, w, 40, 3, 3), G.noise(h, w, 3, 2)
    a, b = G.rgb("#4E7A2E").astype(np.float32), G.rgb("#7DA63F").astype(np.float32)
    meadow = a + (b - a) * np.clip((broad * 0.75 + mid * 0.25 - 0.3) * 2.1, 0, 1)[..., None]
    stripe = 0.5 + 0.5 * np.sign(np.sin((XX * 0.8 + YY * 0.6) * 2 * np.pi / 0.62))
    meadow *= (0.94 + 0.09 * stripe + 0.16 * (G.noise(h, w, 11, 4) - 0.5))[..., None]
    code, edge, _ = town.fields(XX, YY)
    farmed = r > 7.0
    tones = np.array([G.rgb(t) for t in ("#D9B54A", "#9C6F42", "#4F7D2C", "#E2C96C", "#6E9A36", "#B98E4C", "#88AD3C",
                                         "#5C8A30")], np.float32)
    base = tones[code % len(tones)]
    along = np.where(code % 2 == 0, XX + 0.16 * YY, YY - 0.16 * XX)
    furrow = 0.5 + 0.5 * np.sin(along * 2 * np.pi / 0.14)
    field = base * (1 - 0.14 * furrow)[..., None] * (0.92 + 0.16 * mid)[..., None]
    col = np.where(farmed[..., None], field, meadow).astype(np.float32)
    hedge = np.clip((0.075 - edge) / 0.02, 0, 1) * farmed
    col = col * (1 - hedge[..., None]) + G.rgb("#2F4E22").astype(np.float32) * (0.8 + 0.4 * fine)[..., None] * hedge[..., None]
    col *= (0.95 + 0.10 * fine)[..., None]
    q = G.quad_parts([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)])
    return G.textured(*q, G.rgba8(col), roughness=0.95, reflectance=0.2)


def ann(r0, r1, z, a0=0.0, a1=2 * np.pi, n=480):
    a = np.linspace(a0, a1, n)
    V = np.r_[np.c_[r0 * np.cos(a), r0 * np.sin(a), np.full(n, z)], np.c_[r1 * np.cos(a), r1 * np.sin(a), np.full(n, z)]]
    i = np.arange(n - 1)
    return V, np.r_[np.c_[i, i + n, i + n + 1], np.c_[i, i + n + 1, i + 1]]


def road():
    """The braess long road's asphalt, kerbs and centre-free edge lines, bent into the ring."""
    V, F = ann(R - HALF, R + HALF, 0.018)
    n = len(V) // 2
    s = np.linspace(0, 2 * np.pi * R / (4 * HALF), n)
    uv = np.r_[np.c_[np.zeros(n), s % 1000], np.c_[np.ones(n), s % 1000]]
    uv[:, 1] = uv[:, 1] / uv[:, 1].max()
    surface = m.Group()
    tex = town.asphalt("plain")
    for k in range(10):  # the texture repeats ten times round
        a0, a1 = 2 * np.pi * k / 10, 2 * np.pi * (k + 1) / 10
        v, f = ann(R - HALF, R + HALF, 0.018, a0, a1, 60)
        u = np.r_[np.c_[np.zeros(60), np.linspace(0, 1, 60)], np.c_[np.ones(60), np.linspace(0, 1, 60)]]
        surface.add(G.textured(v, f, u, tex, roughness=0.9, reflectance=0.25))
    kerb = G.solid([ann(R - HALF - 0.065, R + HALF + 0.065, 0.012)], "#CFC3A4", roughness=0.95)
    return m.Group(kerb, surface)


def tree_sites():
    rng = np.random.default_rng(11)
    sites = []

    def free(x, y):
        r = np.hypot(x, y)
        if r < 6.0 or town.hill_height_ring(x, y) > 0.3:
            return False
        if any(np.hypot(x - a, y - b) < 0.55 for a, b, _ in VILLAGE):
            return False
        if np.hypot(x - FARM[0], y - FARM[1]) < 0.9 or np.hypot(x - MILL[0], y - MILL[1]) < 0.8:
            return False
        return not any(np.hypot(x - a, y - b) < 0.22 for a, b in sites)

    woods = [(6.4 * np.cos(a), 6.4 * np.sin(a), int(rng.integers(5, 12))) for a in np.linspace(0, 2 * np.pi, 16)]
    woods += [(rng.uniform(-11, 11), rng.uniform(-11, 13), int(rng.integers(4, 12))) for _ in range(46)]
    for cx, cy, n in woods:
        for _ in range(n * 2):
            x, y = cx + rng.normal(0, 0.1 + 0.032 * n), cy + rng.normal(0, 0.08 + 0.028 * n)
            if abs(x) < 11 and -11.4 < y < 13.4 and free(x, y):
                sites.append((x, y))
    for a in (0.4, 0.9, 2.1, 2.6, 3.7, 5.6):  # a few clumps in the infield
        for _ in range(4):
            sites.append((2.9 * np.cos(a) + rng.normal(0, 0.3), 2.9 * np.sin(a) + rng.normal(0, 0.3)))
    return sites


def world(look_az=90.0):
    town._tree_sites = tree_sites
    hh = town.hill_height
    town.hill_height = lambda x, y: 0.0
    trees = town.trees()
    town.hill_height = hh
    walls = ["#F3E8CF", "#E4D2B8", "#F6EFE0", "#D5E0DC", "#EFD6A6", "#E9C9B5"]
    roofs = ["#B8472F", "#4F5F70", "#C8603A", "#8E3A32", "#6A4636", "#556A52"]
    homes = [town.house(x, y, yaw, 0.56, 0.42, walls[i % 6], roofs[(i * 5 + 1) % 6], kind=town.HOUSE_TYPES[i])
             for i, (x, y, yaw) in enumerate(VILLAGE)]
    return m.Group(ground(), road(), town.mountains(), trees, *homes, town.barn(*FARM), town.windmill(*MILL),
                   H.country(), H.sky(look_az, spread=100))


def ring_pt(a, r=R, z=0.02):
    return np.array([r * np.cos(a), r * np.sin(a), z])


def jam():
    knot = [A0 - 0.34 + 0.115 * k for k in range(7)]
    rest = np.linspace(knot[-1] + 0.24, knot[0] - 0.24 + 2 * np.pi, 23)
    return np.r_[knot, rest], np.r_[np.ones(7), np.zeros(23)]


def traffic(ang, br, you=3):
    cs = [C.Car(*ring_pt(a)[:2], 0.02, a + np.pi / 2, CAR, "#2D62E8" if i == you else "#F6F3EA", kind="hatch",
                brake=bool(b > 0.5), girth=1.12) for i, (a, b) in enumerate(zip(ang, br))]
    k = np.nonzero(br > 0.5)[0]
    red = G.solid([ann(R - HALF + 0.02, R + HALF - 0.02, 0.021, ang[k].min() - 0.06, ang[k].max() + 0.06, 80)],
                  "#FF4A47", lit=False, opacity=0.72)
    p = ring_pt(ang[you])
    return m.Group(red, K.ring(p[0], p[1], 0.035, r=0.34), C.fleet(cs))


SG.FONT.setdefault("C", "01110 10001 10000 10000 10000 10001 01110")


def sign(n=30):
    face = SG.dots((("CARS", SG.AMBER, 1), (str(n), SG.AMBER, 2)))
    return SG.board((0.0, 1.5, 1.15), 1.7, face, phi=62, posts=2, ground=0.0)


VIEWS = {
    "wide": dict(eye=(0.0, -12.0, 15.0), target=(0.0, -0.3, 0.0), fov=57, at=(540, 920)),
    "close": dict(eye=ring_pt(A0 - 0.42, R + 1.55, 0.7), target=ring_pt(A0 + 0.06, R - 0.15, 0.12), fov=46, at=(540, 1010)),
    "you": dict(eye=ring_pt(A0 - 0.55, R + 0.1, 0.75), target=ring_pt(A0 + 0.18, R - 0.1, 0.12), fov=52, at=(540, 960)),
}


def still(name):
    class S(m.ThreeDScene):
        def construct(self):
            env = stage.env_hdr(HERE / "env_braess.hdr")
            stage.lights(self, env, "town")
            ang, br = jam()
            v = VIEWS[name]
            d = np.asarray(v["target"], float) - np.asarray(v["eye"], float)
            self.add(world(float(np.degrees(np.arctan2(d[1], d[0])))), sign(), traffic(ang, br))
            stage.aim(self, stage.shot(**VIEWS[name]), "town")
            self.wait(0.1)

    stills.grab(S, ["end"])["end"].convert("RGB").save(HERE / f"b_{name}.png")


if __name__ == "__main__":
    import time
    for n in sys.argv[1:]:
        t = time.time()
        still(n)
        print(n, round(time.time() - t, 1), "s", flush=True)
    import subprocess
    done = [str(HERE / f"b_{n}.png") for n in ("wide", "close", "you") if (HERE / f"b_{n}.png").exists()]
    if len(done) == 3:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", done[0], "-i", done[1], "-i", done[2], "-filter_complex",
                        "[0]scale=540:-1[a];[1]scale=540:-1[b];[2]scale=540:-1[c];[a][b][c]hstack=3",
                        str(HERE.parent / "braess_sheet.png")], check=True)
