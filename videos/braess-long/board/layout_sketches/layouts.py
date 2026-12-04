"""Flat top-down 16:9 sketches of three town layouts, to pick one before any 3D work.
Rule: narrow one-lane roads are the direct, short links (home -> A, B -> work); the wide highways
take the long way round (A -> work, home -> B); the shortcut A -> B is short, wide and crosses nothing.
    python3 videos/braess-long/board/layout_sketches/layouts.py   -> layouts.png
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

K, W, H, U = 3, 960, 540, 60            # supersample, panel px, px per world unit (frame 16 x 9 units)
NARROW, WIDE, SHORT = 0.16, 0.42, 0.34  # road widths in world units (highway 2.6x the narrow road)
OUT = Path(__file__).with_name("layouts.png")


def spline(ctrl, n=60):
    c = np.asarray(ctrl, float); c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]]); out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(c[-2][None]); return np.concatenate(out)


def _font(size):
    f = ImageFont.truetype("/home/sachin/.local/share/uv/tools/manimgx/lib/python3.14/site-packages/manimgx_fonts/NotoSans[wght].ttf", size); f.set_variation_by_axes([700]); return f


def length(p): return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())


class Panel:
    def __init__(self, ground):
        self.im = Image.new("RGB", (W * K, H * K), ground); self.d = ImageDraw.Draw(self.im)
        self.rng = np.random.default_rng(3)
        self.font = _font(17 * K)

    def px(self, p): return (W * K / 2 + p[0] * U * K, H * K / 2 - p[1] * U * K)

    def blob(self, c, r, fill, n=28, wob=0.18):
        a = np.linspace(0, 2 * np.pi, n, endpoint=False); rr = r * (1 + wob * self.rng.uniform(-1, 1, n))
        pts = [self.px((c[0] + rr[i] * np.cos(a[i]), c[1] + 0.8 * rr[i] * np.sin(a[i]))) for i in range(n)]
        self.d.polygon(pts, fill=fill)

    def road(self, pts, width, fill, edge="#3b3b3b"):
        p = [self.px(q) for q in pts]
        self.d.line(p, fill=edge, width=int((width + 0.06) * U * K), joint="curve")
        self.d.line(p, fill=fill, width=int(width * U * K), joint="curve")
        for q in (p[0], p[-1]):
            r = (width + 0.06) * U * K / 2; self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=edge)

    def lanes(self, pts, width, n):
        for k in range(1, n):
            off = -width / 2 + width * k / n
            d = np.gradient(pts, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
            q = pts + nrm * off
            for i in range(0, len(q) - 1, 6):
                self.d.line([self.px(q[i]), self.px(q[min(i + 3, len(q) - 1)])], fill="#e9e4d4", width=2 * K)

    def town(self, c, n, spread, colours=("#d8c7a8", "#c95f4a", "#e8dcc6", "#7c8fa6")):
        for _ in range(n):
            x, y = c[0] + self.rng.normal(0, spread), c[1] + self.rng.normal(0, spread * 0.7)
            s = self.rng.uniform(0.12, 0.22); p0, p1 = self.px((x - s, y + s * 0.8)), self.px((x + s, y - s * 0.8))
            self.d.rectangle([p0, p1], fill=self.rng.choice(colours), outline="#5a4a3a", width=K)

    def trees(self, c, n, spread):
        for _ in range(n):
            x, y = c[0] + self.rng.normal(0, spread), c[1] + self.rng.normal(0, spread * 0.7); r = self.rng.uniform(0.09, 0.16)
            q = self.px((x, y)); rr = r * U * K; self.d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill="#3f6b2e")

    def label(self, p, text, fill="#ffffff"):
        q = self.px(p); self.d.text(q, text, fill=fill, font=self.font, anchor="mm", stroke_width=3 * K, stroke_fill="#222222")

    def done(self, title):
        im = self.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
        f = _font(20)
        d.rectangle([0, 0, W, 38], fill="#1d1d1d"); d.text((14, 6), title, fill="#ffffff", font=f); return im


def draw(name, ground, hills, home, work, A, B, narrow1, hw1, hw2, narrow2, extras):
    p = Panel(ground)
    for c, r, col in hills: p.blob(c, r, col)
    extras(p)
    n1, n2 = spline([home, *narrow1, A]), spline([B, *narrow2, work])
    h1, h2 = spline([A, *hw1, work]), spline([home, *hw2, B])
    sc = spline([A, B], 8)
    for pts in (h1, h2): p.road(pts, WIDE, "#6d6d6d"); p.lanes(pts, WIDE, 3)
    for pts in (n1, n2): p.road(pts, NARROW, "#8a7d6b")
    p.road(sc, SHORT, "#7a7a7a", edge="#f2c14e"); p.lanes(sc, SHORT, 2)
    p.town(home, 14, 0.45); p.town(work, 10, 0.35, ("#9fb2c8", "#c9d3dd", "#6f8296", "#e3e3e3"))
    p.label((home[0], home[1] - 0.9), "HOME"); p.label((work[0], work[1] - 0.9), "WORK")
    p.label(((A[0] + B[0]) / 2 + 0.75, (A[1] + B[1]) / 2), "shortcut", "#f2c14e")
    m1, m2 = n1[len(n1) // 2], n2[len(n2) // 2]; p.label((m1[0], m1[1] + 0.4), "narrow"); p.label((m2[0], m2[1] - 0.4), "narrow")
    k1, k2 = h1[len(h1) // 2], h2[len(h2) // 2]; p.label((k1[0], k1[1] + 0.55), "highway"); p.label((k2[0], k2[1] - 0.55), "highway")
    L = lambda q: length(q)
    return p.done(f"{name}   narrow {L(n1):.1f}/{L(n2):.1f}  highway {L(h1):.1f}/{L(h2):.1f}  shortcut {L(sc):.1f} (world units)")


def ex1(p):
    p.trees((-3.2, 1.0), 35, 0.9); p.trees((3.2, -1.0), 35, 0.9)
def ex2(p):
    p.blob((0, 0), 2.1, "#b9a98a", wob=0.12); p.town((0, 0), 30, 0.85, ("#c9a27a", "#b5523b", "#e2cfae", "#a0785a")); p.trees((-4, 3), 25, 0.9); p.trees((4, -3), 25, 0.9)
def ex3(p):
    p.blob((-1.2, 3.0), 1.4, "#88a0b8", wob=0.1); p.blob((1.4, -3.1), 1.3, "#88a0b8", wob=0.1)
    for c in ((-4.5, 2.5), (4.0, 2.8), (-4, -2.8), (3.5, -1.5)): p.blob(c, 1.0, "#9bb35a", wob=0.25)
    p.trees((-2, -1.5), 20, 0.7); p.trees((2.2, 1.6), 20, 0.7)

panels = [
    draw("1. Two hills: narrow passes through, highways round", "#6f9a45",
         [((-3.2, 0.9), 1.9, "#5c7f3a"), ((-3.3, 1.6), 1.0, "#4f6f31"), ((-3.0, -0.2), 0.8, "#4f6f31"), ((3.2, -0.9), 1.9, "#5c7f3a"), ((3.3, -1.6), 1.0, "#4f6f31"), ((3.0, 0.2), 0.8, "#4f6f31")],
         (-6.4, -0.1), (6.4, 0.2), (-0.35, 0.75), (0.45, -0.7),
         [(-4.6, 0.1), (-2.4, 0.7)], [(0.6, 2.6), (2.8, 3.4), (5.3, 1.8)], [(-5.2, -1.9), (-2.8, -3.5), (-0.6, -2.4)], [(2.4, -0.6), (4.6, 0.0)], ex1),
    draw("2. Old town: narrow lanes cross it, ring highways go round", "#7aa04c", [],
         (-6.5, 0.4), (6.5, -0.3), (-0.5, 0.55), (0.5, -0.55),
         [(-4.4, 1.1), (-2.2, 0.4)], [(0.2, 2.4), (2.6, 3.3), (5.4, 1.6)], [(-5.4, -2.0), (-2.6, -3.3), (-0.3, -2.3)], [(2.3, -0.3), (4.5, -0.9)], ex2),
    draw("3. Lakes and farms: country lanes direct, motorways sweep wide", "#8db35c", [],
         (-6.5, -0.4), (6.5, 0.5), (-0.7, 0.6), (0.6, -0.6),
         [(-4.8, 0.7), (-2.6, 0.2)], [(0.8, 1.4), (2.0, 3.7), (5.2, 2.6)], [(-5.6, -1.4), (-3.4, -3.8), (-1.0, -1.8)], [(2.8, -0.2), (4.6, 0.8)], ex3),
]
sheet = Image.new("RGB", (W, H * 3 + 20), "#111111")
for i, im in enumerate(panels): sheet.paste(im, (0, i * (H + 10)))
sheet.save(OUT); print(OUT)
