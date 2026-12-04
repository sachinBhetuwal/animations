"""Flat top-down 16:9 sketches of three CITY layouts (user, 2026-11-29: "a city kinda layout + a paper"),
plus the paper street map the 2D layer would draw from option 1.
Same rule as layouts.py: narrow one-lane streets are the direct, short links (home -> A, B -> work);
the wide expressways take the long way round (A -> work, home -> B); the shortcut A -> B is short,
wide and crosses nothing (no river, no bridges).
    python3 videos/braess-long/board/layout_sketches/city_layouts.py   -> city_layouts.png
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

K, W, H, U = 3, 960, 540, 60
NARROW, WIDE, SHORT = 0.16, 0.42, 0.34
OUT = Path(__file__).with_name("city_layouts.png")
HOME, WORK, A, B = (-6.3, 0.0), (6.3, 0.0), (-0.45, 0.62), (0.45, -0.62)


def spline(ctrl, n=60):
    c = np.asarray(ctrl, float); c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]]); out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(c[-2][None]); return np.concatenate(out)


def length(p): return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())


def dist(pt, pts): return float(np.min(np.linalg.norm(pts - np.asarray(pt), axis=1)))


def _font(size, w=700):
    f = ImageFont.truetype("/home/sachin/.local/share/uv/tools/manimgx/lib/python3.14/site-packages/manimgx_fonts/NotoSans[wght].ttf", size); f.set_variation_by_axes([w]); return f


class Panel:
    def __init__(self, ground, seed=3):
        self.im = Image.new("RGB", (W * K, H * K), ground); self.d = ImageDraw.Draw(self.im)
        self.rng = np.random.default_rng(seed); self.font = _font(17 * K)

    def px(self, p): return (W * K / 2 + p[0] * U * K, H * K / 2 - p[1] * U * K)

    def rect(self, c, w, h, fill, outline=None, ow=1):
        self.d.rectangle([self.px((c[0] - w / 2, c[1] + h / 2)), self.px((c[0] + w / 2, c[1] - h / 2))], fill=fill, outline=outline, width=ow * K)

    def poly(self, pts, fill, outline=None): self.d.polygon([self.px(q) for q in pts], fill=fill, outline=outline)

    def road(self, pts, width, fill, edge="#3b3b3b"):
        p = [self.px(q) for q in pts]
        self.d.line(p, fill=edge, width=int((width + 0.06) * U * K), joint="curve")
        self.d.line(p, fill=fill, width=int(width * U * K), joint="curve")
        for q in (p[0], p[-1]):
            r = (width + 0.06) * U * K / 2; self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=edge)

    def lanes(self, pts, width, n, col="#e9e4d4"):
        d = np.gradient(pts, axis=0); nrm = np.stack([-d[:, 1], d[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
        for k in range(1, n):
            q = pts + nrm * (-width / 2 + width * k / n)
            for i in range(0, len(q) - 1, 6):
                self.d.line([self.px(q[i]), self.px(q[min(i + 3, len(q) - 1)])], fill=col, width=2 * K)

    def tree(self, c, r=0.1, col="#4a7a35"):
        q = self.px(c); rr = r * U * K; self.d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)

    def label(self, p, text, fill="#ffffff"):
        self.d.text(self.px(p), text, fill=fill, font=self.font, anchor="mm", stroke_width=3 * K, stroke_fill="#222222")

    def done(self, title):
        im = self.im.resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W, 38], fill="#1d1d1d"); d.text((14, 6), title, fill="#ffffff", font=_font(19)); return im


def routes(n1, h1, h2, n2):
    return (spline([HOME, *n1, A]), spline([B, *n2, WORK]), spline([A, *h1, WORK]), spline([HOME, *h2, B]), spline([A, B], 8))


def clear(c, roads, pad):
    return all(dist(c, pts) > wd / 2 + pad for pts, wd in roads)


def district(p, c, roads, kind):
    """Block fill by district: houses (home), towers (work), mid-rise elsewhere."""
    x, y = c
    if kind == "home":
        p.rect(c, 0.62, 0.62, "#d9cfb8")
        for dx in (-0.16, 0.16):
            for dy in (-0.16, 0.16):
                p.rect((x + dx, y + dy), 0.2, 0.17, p.rng.choice(["#c4573f", "#b84a36", "#d77a52"]), "#6a3a2a")
        if p.rng.random() < 0.5: p.tree((x, y), 0.07)
    elif kind == "work":
        p.rect((x + 0.05, y - 0.05), 0.56, 0.56, "#8f9aa6")  # shadow
        p.rect(c, 0.52, 0.52, p.rng.choice(["#b9c6d4", "#cfd8e2", "#9fb0c2", "#e4e8ec"]), "#4f5d6c", 2)
        p.rect(c, 0.24, 0.24, "#ffffff", "#7d8a98")
    else:
        p.rect(c, 0.6, 0.6, "#d6cfc3")
        p.rect((x - 0.13, y + 0.1), 0.28, 0.32, p.rng.choice(["#c9b79c", "#b9a688", "#d8c8ad", "#a9b6c0"]), "#6f6556")
        p.rect((x + 0.15, y - 0.12), 0.26, 0.28, p.rng.choice(["#c9b79c", "#e0d4bd", "#a9b6c0"]), "#6f6556")


def grid_city(p, roads, park=None, oldtown=None, step=0.8):
    for x in np.arange(-7.6, 7.7, step):
        for y in np.arange(-4.4, 4.5, step):
            c = (x, y)
            if park and abs(x - park[0][0]) < park[1] and abs(y - park[0][1]) < park[2]: continue
            if oldtown and np.hypot((x - oldtown[0][0]) / oldtown[1], (y - oldtown[0][1]) / oldtown[2]) < 1: continue
            if not clear(c, roads, 0.36): continue
            kind = "home" if np.hypot(x - HOME[0], (y - HOME[1]) * 0.8) < 2.6 else "work" if np.hypot(x - WORK[0], (y - WORK[1]) * 0.8) < 2.4 else "mid"
            district(p, c, roads, kind)


def draw_roads(p, n1, n2, h1, h2, sc, labels=True):
    for pts in (h1, h2): p.road(pts, WIDE, "#5f6266", "#2b2d30"); p.lanes(pts, WIDE, 3)
    for pts in (n1, n2): p.road(pts, NARROW, "#9a8f7e", "#4a4339")
    p.road(sc, SHORT, "#6f7377", edge="#f2c14e"); p.lanes(sc, SHORT, 2)
    if labels:
        p.label((HOME[0] + 0.2, HOME[1] + 0.95), "HOME"); p.label((WORK[0] - 0.2, WORK[1] - 0.95), "WORK")
        p.label((0.95 + 0.4, 0.0), "shortcut", "#f2c14e")
        m1, m2 = n1[len(n1) // 2], n2[len(n2) // 2]; p.label((m1[0], m1[1] + 0.42), "narrow"); p.label((m2[0], m2[1] - 0.42), "narrow")
        k1, k2 = h1[len(h1) // 2], h2[len(h2) // 2]; p.label((k1[0], k1[1] + 0.55), "expressway"); p.label((k2[0], k2[1] - 0.55), "expressway")
    return f"narrow {length(n1):.1f}/{length(n2):.1f}  expressway {length(h1):.1f}/{length(h2):.1f}  shortcut {length(sc):.1f}"


def opt1():
    """Grid city: a straight street grid; the shortcut is a new avenue across the central plaza."""
    p = Panel("#bdb6aa", 5)
    n1, n2, h1, h2, sc = routes([(-4.0, 0.0), (-1.6, 0.05)], [(0.4, 2.5), (3.2, 3.05), (5.6, 1.4)],
                                [(-5.6, -1.6), (-3.2, -3.05), (-0.4, -2.5)], [(1.6, -0.05), (4.0, 0.0)])
    roads = [(n1, NARROW), (n2, NARROW), (h1, WIDE), (h2, WIDE), (sc, SHORT)]
    grid_city(p, roads, park=((0, 0), 0.9, 0.9))
    p.rect((0, 0), 1.7, 1.7, "#e3dccd", "#8a8172")  # plaza
    for c in ((-0.6, -0.6), (0.6, 0.6), (-0.65, 0.2), (0.65, -0.2)): p.tree(c, 0.12)
    s = draw_roads(p, n1, n2, h1, h2, sc)
    return p.done(f"1. Grid city: shortcut = new avenue across the plaza")


def opt2():
    """Old quarter in the middle: narrow old streets cut through it, a ring expressway goes round."""
    p = Panel("#bdb6aa", 8)
    n1, n2, h1, h2, sc = routes([(-4.3, 0.35), (-2.2, 0.75)], [(0.6, 2.55), (3.4, 2.95), (5.7, 1.4)],
                                [(-5.7, -1.4), (-3.4, -2.95), (-0.6, -2.55)], [(2.2, -0.75), (4.3, -0.35)])
    roads = [(n1, NARROW), (n2, NARROW), (h1, WIDE), (h2, WIDE), (sc, SHORT)]
    grid_city(p, roads, oldtown=((0, 0), 3.0, 2.2))
    for _ in range(260):  # small irregular old blocks
        a, r = p.rng.uniform(0, 2 * np.pi), np.sqrt(p.rng.uniform(0, 1))
        c = (2.9 * r * np.cos(a), 2.1 * r * np.sin(a))
        if not clear(c, roads, 0.16) or np.hypot(*c) < 0.55: continue
        s = p.rng.uniform(0.12, 0.22); t = p.rng.uniform(-0.6, 0.6)
        pts = [(c[0] + s * np.cos(t + k * np.pi / 2 + p.rng.uniform(-.2, .2)), c[1] + s * np.sin(t + k * np.pi / 2 + p.rng.uniform(-.2, .2))) for k in range(4)]
        p.poly(pts, p.rng.choice(["#c98a62", "#b5664a", "#d9b48a", "#a5704f"]), "#5a3a2a")
    p.d.ellipse([p.px((-0.55, 0.45)), p.px((0.55, -0.45))], fill="#e2d6bf")  # market square
    s = draw_roads(p, n1, n2, h1, h2, sc)
    return p.done(f"2. Old quarter: old one-lane streets, ring expressway")


def opt3():
    """City park in the middle: the shortcut is a new road cut through the park."""
    p = Panel("#bdb6aa", 11)
    n1, n2, h1, h2, sc = routes([(-4.1, -0.15), (-2.0, 0.35)], [(0.9, 2.4), (3.4, 3.0), (5.6, 1.7)],
                                [(-5.6, -1.7), (-3.4, -3.0), (-0.9, -2.4)], [(2.0, -0.35), (4.1, 0.15)])
    roads = [(n1, NARROW), (n2, NARROW), (h1, WIDE), (h2, WIDE), (sc, SHORT)]
    grid_city(p, roads, park=((0, 0), 1.9, 1.5))
    p.rect((0, 0), 3.5, 2.7, "#7fae5a", "#4f7a36", 2)
    p.d.ellipse([p.px((0.6, 1.1)), p.px((1.5, 0.5))], fill="#7fb0cf")  # pond (not crossed)
    for _ in range(70):
        c = (p.rng.uniform(-1.6, 1.6), p.rng.uniform(-1.2, 1.2))
        if clear(c, roads, 0.12) and not (0.5 < c[0] < 1.6 and 0.4 < c[1] < 1.2): p.tree(c, p.rng.uniform(0.07, 0.12), "#3f6b2e")
    s = draw_roads(p, n1, n2, h1, h2, sc)
    return p.done(f"3. City park: shortcut = new road cut through the park")


def paper1():
    """How the 2D layer (A paper) redraws option 1 as a printed street map."""
    p = Panel("#f4efe4", 5)
    n1, n2, h1, h2, sc = routes([(-4.0, 0.0), (-1.6, 0.05)], [(0.4, 2.5), (3.2, 3.05), (5.6, 1.4)],
                                [(-5.6, -1.6), (-3.2, -3.05), (-0.4, -2.5)], [(1.6, -0.05), (4.0, 0.0)])
    roads = [(n1, NARROW), (n2, NARROW), (h1, WIDE), (h2, WIDE), (sc, SHORT)]
    for x in np.arange(-7.6, 7.7, 0.8):
        for y in np.arange(-4.4, 4.5, 0.8):
            if clear((x, y), roads, 0.36) and not (abs(x) < 0.9 and abs(y) < 0.9):
                p.rect((x, y), 0.62, 0.62, "#ebe3d3", "#d6ccb8")
    col = {"n": "#d9822b", "h": "#3f6e9e", "s": "#2e9c6a"}
    for pts, c, wd in ((h1, col["h"], 0.16), (h2, col["h"], 0.16), (n1, col["n"], 0.07), (n2, col["n"], 0.07), (sc, col["s"], 0.12)):
        p.d.line([p.px(q) for q in pts], fill=c, width=int(wd * U * K), joint="curve")
    for q, r in ((HOME, 0.2), (WORK, 0.2), (A, 0.09), (B, 0.09)):
        c = p.px(q); rr = r * U * K; p.d.ellipse([c[0] - rr, c[1] - rr, c[0] + rr, c[1] + rr], fill="#2b2b2b")
    f = _font(30 * K); fs = _font(16 * K, 600)
    for q, t, c in (((-3.3, 0.55), "20", col["n"]), ((3.3, -0.55), "20", col["n"]), ((2.6, 3.4), "45", col["h"]),
                    ((-2.6, -3.4), "45", col["h"]), ((0.75, 0.3), "0", col["s"])):
        p.d.text(p.px(q), t, fill=c, font=f, anchor="mm")
    p.d.text(p.px((HOME[0], HOME[1] + 0.55)), "home", fill="#2b2b2b", font=fs, anchor="mm")
    p.d.text(p.px((WORK[0], WORK[1] - 0.55)), "work", fill="#2b2b2b", font=fs, anchor="mm")
    return p.done("4. Paper look (A): option 1 as a printed street map")


panels = [opt1(), opt2(), opt3(), paper1()]
sheet = Image.new("RGB", (W * 2 + 10, H * 2 + 10), "#111111")
for i, im in enumerate(panels): sheet.paste(im, ((i % 2) * (W + 10), (i // 2) * (H + 10)))
sheet.save(OUT); print(OUT)
