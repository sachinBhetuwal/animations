"""Flat style options for the look change (2026-11-30): the same moment (30 cars, the jam) three ways."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
S = 2
W, H = 540 * S, 960 * S
import sys
sys.path.insert(0, str(HERE.parents[1] / "braess-paradox"))
import shapes as G
def font(n):
    f = ImageFont.truetype(G.font_file(), n * S); f.set_variation_by_name("Bold"); return f
def P(*v): return [x * S for x in v]
def text(d, xy, s, n, fill, **k): d.text(P(*xy), s, font=font(n), fill=fill, anchor="mm", **k)

def angles():
    jam = [-1.95 + 0.115 * k for k in range(7)]
    rest = np.linspace(jam[-1] + 0.24, jam[0] - 0.24 + 2 * np.pi, 23)
    return jam + list(rest), 7

def ring_xy(a): return 270 + 225 * np.cos(a), 500 - 190 * np.sin(a)

def oriented(d, a, L, Wd, fill, outline=None, glass=None, tail=None):
    x, y = ring_xy(a)
    t = np.array([-225 * np.sin(a), -190 * np.cos(a)]); t /= np.linalg.norm(t)
    n = np.array([-t[1], t[0]])
    k = 1.0 + 0.22 * (y - 500) / 190
    def box(u0, u1, w, col, r, ol=None):
        pts = []
        for cu, cv, a0 in ((u1 - r, w - r, 0), (u0 + r, w - r, 90), (u0 + r, -w + r, 180), (u1 - r, -w + r, 270)):
            for th in np.radians(np.linspace(a0, a0 + 90, 8)):
                u, v = cu + r * np.cos(th), cv + r * np.sin(th)
                p = np.array([x, y]) + (t * u + n * v) * k
                pts.append((p[0] * S, p[1] * S))
        d.polygon(pts, fill=col, outline=ol, width=3 * S if ol else 1)
    box(-L / 2, L / 2, Wd / 2, fill, Wd * 0.35, outline)
    if glass:
        box(L * 0.04, L * 0.24, Wd * 0.34, glass, 3)
        box(-L * 0.34, -L * 0.2, Wd * 0.34, glass, 2)
    if tail:
        for s in (-1, 1):
            p = np.array([x, y]) + (t * (-L / 2) + n * s * Wd * 0.28) * k
            r = 4.2 * k
            d.ellipse(P(p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=tail)

def oval(d, grow, **k): d.ellipse(P(270 - 225 - grow, 500 - 190 - grow, 270 + 225 + grow, 500 + 190 + grow), **k)

def caption(d, s, bg, fg):
    d.rounded_rectangle(P(100, 748, 440, 808), 18 * S, fill=bg); text(d, (270, 778), s, 30, fg)

def night():
    im = Image.new("RGB", (W, H), "#0B1026"); d = ImageDraw.Draw(im)
    oval(d, 30, outline="#3B4A8C", width=3 * S); oval(d, -30, outline="#3B4A8C", width=3 * S)
    A, nj = angles()
    glow = Image.new("RGB", (W, H), "black"); g = ImageDraw.Draw(glow)
    for a in A[:nj]:
        x, y = ring_xy(a); g.ellipse(P(x - 32, y - 32, x + 32, y + 32), fill="#B01A22")
    from PIL import ImageChops
    im = ImageChops.screen(im, glow.filter(ImageFilter.GaussianBlur(16 * S))); d = ImageDraw.Draw(im)
    for i, a in enumerate(A):
        oriented(d, a, 36, 21, "#FF9A1F" if i == 3 else "#E9F0FF", glass="#17214A", tail="#FF2E3A" if i < nj else None)
    text(d, (270, 175), "30", 150, "#FFFFFF"); text(d, (270, 265), "CARS", 36, "#7F92E0")
    caption(d, "traffic STOPPED", "#000000", "#FFD54A")
    return im

def toy():
    im = Image.new("RGB", (W, H), "#FFE8BF"); d = ImageDraw.Draw(im)
    oval(d, 40, fill="#3C4258"); oval(d, -40, fill="#7BCB6B")
    for a in np.linspace(0, 2 * np.pi, 48, endpoint=False):
        p = [P(*ring_xy(a + s)) for s in (0, 0.04)]
        q = lambda s, r: (270 + (225 + r) * np.cos(a + s), 500 - (190 + r) * np.sin(a + s))
        d.line(P(*q(0, 32), *q(0.05, 32)), fill="#FFFFFF", width=3 * S)
    A, nj = angles()
    for i, a in enumerate(A):
        col = "#FF7A1A" if i == 3 else "#FF4B55" if i < nj else "#FFFFFF"
        oriented(d, a, 39, 25, col, outline="#1D2133", glass="#7FD3F7", tail="#C4001A" if i < nj else None)
    d.rounded_rectangle(P(160, 105, 380, 290), 34 * S, fill="#1D2133")
    text(d, (270, 180), "30", 120, "#FFFFFF"); text(d, (270, 258), "CARS", 32, "#FFC93C")
    caption(d, "traffic STOPPED", "#1D2133", "#FFFFFF")
    return im

def side():
    im = Image.new("RGB", (W, H), "#8FD6F5"); d = ImageDraw.Draw(im)
    d.pieslice(P(-200, 430, 420, 900), 180, 360, fill="#6CC08B"); d.pieslice(P(220, 470, 760, 900), 180, 360, fill="#55AA77")
    d.rectangle(P(0, 590, 540, 960), fill="#3C4258"); d.rectangle(P(0, 582, 540, 598), fill="#FFFFFF")
    def car(x, y, k, col, brake):
        Q = lambda *v: [(x + v[i] * k if i % 2 == 0 else y + v[i] * k) * S for i in range(len(v))]
        ink = "#1D2133"
        d.polygon(Q(-62, -50, -42, -98, 34, -98, 66, -50), fill=col, outline=ink, width=int(5 * S * k))
        d.polygon(Q(-45, -55, -31, -87, -6, -87, -6, -55), fill="#CFEFFF", outline=ink, width=int(3 * S * k))
        d.polygon(Q(7, -55, 7, -87, 28, -87, 49, -55), fill="#CFEFFF", outline=ink, width=int(3 * S * k))
        d.rounded_rectangle(Q(-95, -56, 98, 0), int(24 * S * k), fill=col, outline=ink, width=int(5 * S * k))
        for wx in (-55, 55):
            d.ellipse(Q(wx - 27, -25, wx + 27, 29), fill=ink); d.ellipse(Q(wx - 11, -9, wx + 11, 13), fill="#C9CEDA")
        if brake:
            for r, c in ((22, "#FF8A8A"), (13, "#FF1F33")):
                d.ellipse(Q(-95 - r * .6, -38 - r * .6, -95 + r * .6, -38 + r * .6), fill=c)
    car(40, 675, 1.0, "#FFFFFF", True); car(262, 675, 1.0, "#FF7A1A", True); car(478, 675, 1.0, "#FFFFFF", True)
    d.ellipse(P(165, 120, 375, 330), outline="#1D2133", width=26 * S)
    for i in range(30):
        a = 2 * np.pi * i / 30 - 1.9 - (0 if i < 7 else 0)
        x, y = 270 + 92 * np.cos(a), 225 - 92 * np.sin(a)
        d.ellipse(P(x - 7, y - 7, x + 7, y + 7), fill="#FF2438" if i < 7 else "#FFFFFF")
    text(d, (270, 225), "30", 70, "#1D2133")
    caption(d, "traffic STOPPED", "#1D2133", "#FFFFFF")
    return im

panels = [night(), toy(), side()]
sheet = Image.new("RGB", (540 * 3 + 80, 1040), "#808080"); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype(G.font_file(), 40); f.set_variation_by_name("Bold")
for i, (p, name) in enumerate(zip(panels, ("A · Night neon", "B · Bright toy", "C · Cartoon side-on"))):
    x = 20 + i * 560
    sheet.paste(p.resize((540, 960), Image.LANCZOS), (x, 60)); d.text((x + 270, 32), name, font=f, fill="white", anchor="mm")
sheet.save(HERE / "style_options.png")
