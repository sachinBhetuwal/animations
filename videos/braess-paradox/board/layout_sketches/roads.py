"""Flat top-down sketches of road shapes, to pick one before any 3D work."""

import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

K, W, H, U = 3, 540, 960, 74  # supersampling, panel size, pixels per world unit
LONG, NARROW = 0.82, 0.24


def spline(ctrl, n=40):
    c = np.asarray(ctrl, float)
    c = np.vstack([2 * c[0] - c[1], c, 2 * c[-1] - c[-2]])
    out = []
    for i in range(1, len(c) - 2):
        p0, p1, p2, p3 = c[i - 1], c[i], c[i + 1], c[i + 2]
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t**2
                          + (3 * p1 - p0 - 3 * p2 + p3) * t**3))
    out.append(c[-2][None])
    return np.concatenate(out)


def length(p):
    return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())


def turn(p):
    """The same shape rotated half a turn and run backwards: the other way's long road."""
    return [(-x, -y) for x, y in p[::-1]]


class Panel:
    def __init__(self):
        self.im = Image.new("RGB", (W * K, H * K), "#5E8A34")
        self.d = ImageDraw.Draw(self.im)
        self.rng = np.random.default_rng(5)

    def px(self, p):
        return [((x * U + W / 2) * K, (H / 2 - y * U) * K) for x, y in np.atleast_2d(p)]

    def dot(self, x, y, r, color):
        (cx, cy), = self.px((x, y))
        self.d.ellipse([cx - r * U * K, cy - r * U * K, cx + r * U * K, cy + r * U * K], fill=color)

    def stroke(self, p, width, color, taper=None):
        q = np.vstack([p[:1]] + [a + (b - a) * np.linspace(0, 1, 2 + int(np.linalg.norm(b - a) / 0.02))[1:, None]
                                 for a, b in zip(p[:-1], p[1:])])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        for (x, y), d in zip(q, run):
            w = width
            if taper is not None:
                k = min(1.0, min(d, run[-1] - d) / 0.9)
                w = width - (LONG - taper) * (1 - k * k * (3 - 2 * k))
            self.dot(x, y, w / 2, color)

    def blob(self, ctrl, color, edge=None):
        p = spline(list(ctrl) + list(ctrl[:3]))[40:-40]
        if edge:
            self.d.line(self.px(np.vstack([p, p[:2]])), fill=edge, width=9 * K, joint="curve")
        self.d.polygon(self.px(p), fill=color)

    def trees(self, keep_off):
        pts = np.concatenate(keep_off)
        for _ in range(900):
            x, y = self.rng.uniform(-3.7, 3.7), self.rng.uniform(-6.5, 6.5)
            if np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - y)) < 0.85:
                continue
            if self.im.getpixel(tuple(int(min(max(v, 0), m - 1)) for v, m in zip(self.px((x, y))[0], self.im.size)))[2] > 90:
                continue
            r = self.rng.uniform(0.07, 0.13)
            self.dot(x + 0.04, y - 0.05, r, "#45682A")
            self.dot(x, y, r, "#2F5A28")

    def block(self, x, y, w, h, color):
        (a, b), (c, d) = self.px([(x - w / 2, y + h / 2), (x + w / 2, y - h / 2)])
        self.d.rounded_rectangle([a, b, c, d], radius=3 * K, fill=color, outline="#F3EBD8", width=K)

    def label(self, text, x, y):
        f = ImageFont.truetype("/usr/share/fonts/google-noto/NotoSans-Bold.ttf", 24 * K) if FONT is None else FONT
        (cx, cy), = self.px((x, y))
        box = self.d.textbbox((cx, cy), text, font=f, anchor="mm")
        self.d.rounded_rectangle([box[0] - 10 * K, box[1] - 7 * K, box[2] + 10 * K, box[3] + 7 * K], 6 * K, fill="#1F5C3A")
        self.d.text((cx, cy), text, font=f, fill="white", anchor="mm")


def font():
    import subprocess
    path = subprocess.run(["fc-match", "-f", "%{file}", "Noto Sans:bold"], capture_output=True, text=True).stdout
    return ImageFont.truetype(path, 24 * K)


FONT = font()


def draw(name, water, hills, S, A, B, E, long_r, long_l, narrow_l, narrow_r, span_l, span_r, home, work):
    c = Panel()
    for w in water:
        c.blob(w, "#2B7F9C", "#D8C391")
    for h in hills:
        c.blob(h, "#7B8F4A")
        mid = np.mean(h, axis=0)
        c.blob([tuple(mid + (np.array(q) - mid) * 0.55 + (0, 0.1)) for q in h], "#A39B7C")
        c.blob([tuple(mid + (np.array(q) - mid) * 0.22 + (0, 0.18)) for q in h], "#D9D5C6")
    lr, ll = spline(long_r), spline(long_l)
    nl, nr = spline(narrow_l), spline(narrow_r)
    short = spline([A, B])
    c.trees([lr, ll, nl, nr, short, spline([home, S]), spline([E, work])])
    c.stroke(spline([(home[0], home[1] + 0.2), S]), 0.34, "#8C857A")
    c.stroke(spline([E, (work[0], work[1] + 0.1)]), 0.34, "#8C857A")
    for p in (lr, ll):  # the broad roads: two lanes
        c.stroke(p, LONG + 0.12, "#EDE6D2", NARROW + 0.08)
    for p in (lr, ll):
        c.stroke(p, LONG, "#4A4D54", NARROW + 0.08)
        for i in range(30, len(p) - 36, 12):
            c.d.line(c.px(p[i:i + 6]), fill="#D9D4C2", width=2 * K)
    for p in (nl, nr):
        c.stroke(p, NARROW + 0.07, "#EDE6D2")
        c.stroke(p, NARROW, "#4A4D54")
    for p in (spline(span_l), spline(span_r)):  # the bridge decks: thin, bright rails
        c.stroke(p, NARROW + 0.14, "#E89A06")
        c.stroke(p, NARROW - 0.02, "#55585F")
    for i in range(0, len(short) - 3, 8):  # the road that comes later
        c.d.line(c.px(short[i:i + 5]), fill="#46E0BE", width=9 * K)
    for dx, dy in ((-0.75, 0.15), (-0.3, 0.42), (0.28, 0.4), (0.75, 0.12), (-0.52, 0.75), (0.5, 0.74), (0.0, 0.86)):
        c.block(home[0] + dx, home[1] + dy, 0.36, 0.26, ("#C8603A", "#8E3A32", "#4F5F70")[int((dx + 1) * 3) % 3])
    for i, dx in enumerate((-0.75, -0.25, 0.25, 0.75)):
        h = (0.5, 0.72, 0.56, 0.62)[i]
        c.block(work[0] + dx, work[1] - h / 2, 0.42, h, ("#9BB3C2", "#C9BA9C", "#9C5A45", "#7F97A8")[i])
    c.label("HOME", home[0] - 1.65, home[1] + 0.45)
    c.label("WORK", work[0] + (1.7 if work[0] < 0.5 else -1.7), work[1] - 0.35)
    b = length(spline(span_l))
    narrow = length(nl)
    print(name, "long", round(length(lr), 1), round(length(ll), 1), "narrow", round(narrow, 1), "span", round(b, 1),
          "short", round(length(short), 1), "ratio", round(length(lr) / narrow, 1))
    return c.im.resize((W, H), Image.LANCZOS)


panels = []

# 1: switchbacks. Both broad roads zigzag out to the edge and back.
S, A, B, E = (-0.55, 3.0), (-0.55, 0.55), (0.55, -0.55), (0.55, -3.0)
zig = [S, (-0.1, 3.85), (1.2, 3.95), (2.55, 3.65), (2.85, 3.0), (2.35, 2.45), (1.3, 2.3), (0.55, 1.9), (0.7, 1.25),
       (1.55, 1.05), (2.55, 0.85), (2.9, 0.15), (2.45, -0.5), (1.55, -0.65), B]
panels.append(draw(
    "switchbacks",
    water=[[(-3.9, 2.35), (-2.3, 2.5), (-1.0, 2.25), (0.05, 1.9), (-0.15, 1.35), (-1.3, 1.1), (-2.6, 1.0), (-3.9, 1.2)],
           [(3.9, -2.35), (2.3, -2.5), (1.0, -2.25), (-0.05, -1.9), (0.15, -1.35), (1.3, -1.1), (2.6, -1.35), (3.9, -1.2)]],
    hills=[], S=S, A=A, B=B, E=E, long_r=zig, long_l=turn(zig),
    narrow_l=[S, (-0.58, 1.8), A], narrow_r=[B, (0.58, -1.8), E],
    span_l=[(-0.57, 2.35), (-0.57, 0.95)], span_r=[(0.57, -0.95), (0.57, -2.35)], home=(-0.55, 4.8), work=(0.55, -4.8)))

# 2: a wide country road: one huge uneven sweep around each side's mountain.
S, A, B, E = (-0.2, 3.45), (-0.65, 0.6), (0.65, -0.35), (0.25, -3.4)
r = [S, (0.55, 4.25), (1.6, 4.45), (2.5, 3.95), (2.55, 3.1), (1.95, 2.35), (2.25, 1.5), (2.95, 0.75), (2.75, -0.15),
     (1.75, -0.6), B]
l = [A, (-1.55, 0.75), (-2.4, 0.35), (-2.9, -0.55), (-2.35, -1.35), (-1.85, -2.2), (-2.55, -3.0), (-2.5, -3.9),
     (-1.55, -4.35), (-0.45, -4.15), E]
panels.append(draw(
    "mountain sweep",
    water=[[(-3.9, 2.8), (-2.2, 2.65), (-0.9, 2.55), (0.35, 2.35), (0.2, 1.7), (-1.0, 1.5), (-2.4, 1.65), (-3.9, 1.5)],
           [(3.9, -2.75), (2.2, -2.55), (0.95, -2.5), (-0.4, -2.25), (-0.25, -1.6), (1.1, -1.35), (2.5, -1.55), (3.9, -1.4)]],
    hills=[[(0.65, 3.4), (1.45, 3.65), (1.5, 2.75), (1.15, 1.8), (0.7, 1.15), (0.45, 2.1)],
           [(-0.75, -3.35), (-1.45, -3.6), (-1.55, -2.75), (-1.2, -1.65), (-0.75, -1.15), (-0.55, -2.15)]],
    S=S, A=A, B=B, E=E, long_r=r, long_l=l,
    narrow_l=[S, (-0.45, 2.0), A], narrow_r=[B, (0.45, -1.9), E],
    span_l=[(-0.39, 2.65), (-0.54, 1.3)], span_r=[(0.53, -1.2), (0.38, -2.55)], home=(-1.45, 4.35), work=(1.35, -4.35)))

# 3: far round: each broad road leaves for the edge of the map and comes back from the other end.
S, A, B, E = (0.0, 3.1), (-0.5, 0.35), (0.5, -0.35), (0.0, -3.1)
far = [S, (0.75, 2.75), (1.1, 1.95), (0.9, 1.15), (1.35, 0.55), (2.2, 0.85), (2.35, 1.8), (1.95, 2.7), (2.4, 3.45),
       (2.95, 2.9), (3.1, 1.6), (3.05, 0.2), (2.7, -0.85), (1.7, -1.05), B]
far = [S, (0.8, 3.75), (1.95, 4.1), (2.85, 3.45), (2.7, 2.45), (1.65, 2.1), (1.05, 1.45), (1.5, 0.8), (2.55, 1.0),
       (3.0, 0.25), (2.8, -0.65), (1.85, -0.9), (1.05, -0.7), B]
panels.append(draw(
    "winding",
    water=[[(-3.9, 2.75), (-2.6, 2.45), (-1.35, 2.55), (0.3, 2.15), (0.3, 1.6), (-0.9, 1.5), (-2.1, 1.65), (-3.9, 1.5)],
           [(3.9, -2.75), (2.6, -2.45), (1.35, -2.55), (-0.3, -2.15), (-0.3, -1.6), (0.9, -1.5), (2.1, -1.65), (3.9, -1.5)]],
    hills=[], S=S, A=A, B=B, E=E, long_r=far, long_l=turn(far),
    narrow_l=[S, (-0.35, 1.75), A], narrow_r=[B, (0.35, -1.75), E],
    span_l=[(-0.26, 2.3), (-0.42, 1.05)], span_r=[(0.42, -1.05), (0.26, -2.3)], home=(-0.2, 4.85), work=(0.2, -4.85)))

sheet = Image.new("RGB", (W * 3 + 40, H + 56), "#111111")
d = ImageDraw.Draw(sheet)
big = ImageFont.truetype(FONT.path, 30)
for i, (p, name) in enumerate(zip(panels, ("1  Switchbacks", "2  Round the mountains", "3  Winding"))):
    sheet.paste(p, (i * (W + 20), 56))
    d.text((i * (W + 20) + W / 2, 28), name, font=big, fill="white", anchor="mm")
    p.save(f"{sys.argv[1]}/shape_{i + 1}.png")
sheet.save(f"{sys.argv[1]}/shapes.png")
