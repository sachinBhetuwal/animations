"""Lettering for the top-down cover: SLOWER painted on the shortcut itself (worn white road paint,
reading along the road), 'THIS ROAD' in the corner and a red marker arrow onto the shortcut.
build/thumb/plate_top.png -> build/thumb/cover_top.png (+ top_small.png at feed size)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter
from scipy import ndimage

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from thumb_letter import word  # noqa: E402
from thumb5_letter import put  # noqa: E402  (white-on-colour / red-on-white helper)

V = HERE.parent
T = V / "build" / "thumb"
RED, WHITE = (226, 60, 40), (255, 250, 240)
EYE, TARGET, FOV = np.array([0.0, -0.3, 15.5]), np.array([0.0, 0.0, 0.0]), 29  # = thumb_top.py

im = Image.open(T / "plate_top.png").convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.06)).enhance(1.12).convert("RGBA")
W, H = im.size
s = W / 1920
fwd = (TARGET - EYE) / np.linalg.norm(TARGET - EYE)
right = np.cross(fwd, [0, 0, 1.0])
right /= np.linalg.norm(right)
up = np.cross(right, fwd)
Fp = (H / 2) / np.tan(np.radians(FOV) / 2)


def proj(p):
    v = np.r_[p, 0.0][:3] - EYE
    d = v @ fwd
    return np.array([W / 2 + Fp * (v @ right) / d, H / 2 - Fp * (v @ up) / d])


# the shortcut's middle stretch, between its crossings, in pixels
sys.path.insert(0, str(V / "world"))
import toy  # noqa: E402

r = toy.ROADS["shortcut"]
a, b = proj(r.at(r.length * 0.3)[:2]), proj(r.at(r.length * 0.7)[:2])
width = np.linalg.norm(proj(r.at(r.length / 2)[:2] + np.array([0, r.half])) - proj(r.at(r.length / 2)[:2]))  # half width px
ang = np.degrees(np.arctan2(-(b[1] - a[1]), b[0] - a[0]))
L = np.linalg.norm(b - a)

# road paint: letters stretched along the road, worn
txt = word("SLOWER", int(width * 1.45))
txt = txt.resize((int(L * 1.05), txt.height), Image.LANCZOS)
rng = np.random.default_rng(5)
wear = ndimage.gaussian_filter(rng.random(txt.size[::-1]), 3.0)
wear = Image.fromarray((np.clip(0.55 + (wear - 0.3) * 4, 0, 1) * 255).astype(np.uint8), "L")
paint = ImageChops.multiply(txt, wear)
paint = paint.rotate(ang, resample=Image.BICUBIC, expand=True)
c = (a + b) / 2
pos = (int(c[0] - paint.width / 2), int(c[1] - paint.height / 2))
layer = Image.new("L", im.size)
layer.paste(paint, pos)
im.paste((*RED, 255), mask=layer.point(lambda v: int(v * 0.96)))

# the hook in the corner and a red marker arrow onto the road
w1 = word("THIS ROAD", int(170 * s))
put(im, w1, (int(60 * s), int(50 * s)), WHITE, (22, 18, 28))
d = ImageDraw.Draw(im)
start = np.array([60 * s + w1.width + 28 * s, 50 * s + w1.height * 0.5])
u = (b - a) / np.linalg.norm(b - a)
side = np.array([u[1], -u[0]])  # across the road, toward its upper-right kerb
end = proj(r.at(r.length * 0.3)[:2]) + side * width * 1.55
ctrl = np.array([end[0] + 20 * s, start[1] - 10 * s])
t = np.linspace(0, 1, 60)[:, None]
curve = (1 - t) ** 2 * start + 2 * (1 - t) * t * ctrl + t ** 2 * end
lw = int(22 * s)
for col, wdt in (((22, 18, 28, 255), lw + int(12 * s)), ((*RED, 255), lw)):
    d.line([tuple(p) for p in curve], fill=col, width=wdt, joint="curve")
    tip = curve[-1]
    dirv = (curve[-1] - curve[-6]) / np.linalg.norm(curve[-1] - curve[-6])
    nrm = np.array([-dirv[1], dirv[0]])
    head = [tuple(tip + dirv * 30 * s), tuple(tip - dirv * 50 * s + nrm * 42 * s), tuple(tip - dirv * 50 * s - nrm * 42 * s)]
    d.polygon(head, fill=col)
im = im.convert("RGB")
im.save(T / "cover_top.png")
im.resize((320, 180), Image.LANCZOS).save(T / "top_small.png")
print(T / "cover_top.png")
