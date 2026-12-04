"""Lettering for the map-view cover (same language as thumb_top_letter.py): 'THIS ROAD' in white top
left, a red marker arrow onto the red-glowing shortcut, and a big red 'SLOWER' laid along the
shortcut's own slant beside it. build/thumb/plate_map.png -> build/thumb/cover_map.png (+ map_small.png)"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "world"))
from thumb_letter import word  # noqa: E402
from thumb5_letter import put  # noqa: E402
import toy  # noqa: E402

T = HERE.parent / "build" / "thumb"
RED, WHITE, DARK = (226, 60, 40), (255, 250, 240), (22, 18, 28)
EYE, TARGET, FOV = np.array([0.0, -6.0, 36.0]), np.array([0.0, 0.3, 0.0]), 36.0  # = thumb_map.py

im = Image.open(T / "plate_map.png").convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.05)).enhance(1.08).convert("RGBA")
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


r = toy.ROADS["shortcut"]
a, b = proj(r.at(r.length * 0.2)[:2]), proj(r.at(r.length * 0.8)[:2])
mid = proj(r.at(r.length * 0.5)[:2])
u = (b - a) / np.linalg.norm(b - a)
across = np.array([u[1], -u[0]])  # toward the upper right of the road
ang = np.degrees(np.arctan2(-u[1], u[0]))

# soft darkening under the words, so white reads on the busy town
yy, xx = np.mgrid[0:H, 0:W]
shade = np.clip(1 - np.hypot((xx - 420 * s) / (700 * s), (yy - 120 * s) / (330 * s)), 0, 1) * 150
im.paste((14, 12, 24, 255), mask=Image.fromarray(shade.astype(np.uint8), "L"))

# 'SLOWER' level, inside the lower highway loop, right under the shortcut
sl = word("SLOWER", int(190 * s))
inner = proj((-6.0, -6.5))  # the lower loop's open middle
put(im, sl, (int((inner[0] + mid[0]) / 2 - sl.width / 2 - 110 * s), int(mid[1] + 110 * s)), RED, WHITE)

# 'THIS ROAD' and the arrow onto the shortcut
w1 = word("THIS ROAD", int(170 * s))
put(im, w1, (int(60 * s), int(50 * s)), WHITE, DARK)
d = ImageDraw.Draw(im)
start = np.array([60 * s + w1.width + 28 * s, 50 * s + w1.height * 0.5])
end = proj(r.at(r.length * 0.35)[:2]) + across * 70 * s
ctrl = np.array([end[0] - 30 * s, start[1]])
t = np.linspace(0, 1, 60)[:, None]
curve = (1 - t) ** 2 * start + 2 * (1 - t) * t * ctrl + t ** 2 * end
lw = int(22 * s)
for col, wdt in (((*DARK, 255), lw + int(12 * s)), ((*RED, 255), lw)):
    d.line([tuple(p) for p in curve], fill=col, width=wdt, joint="curve")
    tip = curve[-1]
    dirv = (curve[-1] - curve[-6]) / np.linalg.norm(curve[-1] - curve[-6])
    nrm = np.array([-dirv[1], dirv[0]])
    d.polygon([tuple(tip + dirv * 30 * s), tuple(tip - dirv * 50 * s + nrm * 42 * s), tuple(tip - dirv * 50 * s - nrm * 42 * s)],
              fill=col)
im = im.convert("RGB")
im.save(T / "cover_map.png")
im.resize((320, 180), Image.LANCZOS).save(T / "map_small.png")
print(T / "cover_map.png")
