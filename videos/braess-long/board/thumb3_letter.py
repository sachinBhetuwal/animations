"""Round three (user 2026-11-30: the 65 | 80 split scene, with 'one road too many?' as the hook):
the same aerial before | after, zoomed on the plaza, torn so the new road and its jam sit wholly on
the 80 side; 'ONE ROAD TOO MANY?' across the top, 65 and 80 low on each half.
build/thumb/plate_split_a.png + plate_split_b.png -> build/thumb/cover_split2.png (+ compare2.png)"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

from thumb_letter import put, word

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
RED, WHITE = (255, 92, 70), (255, 250, 240)


def load(name):
    im = Image.open(T / f"plate_{name}.png")
    W, H = im.size
    box = (int(W * 0.125), int(H * 0.167), int(W * 0.875), int(H * 0.917))  # same zoom on both
    im = im.crop(box).resize((W, H), Image.LANCZOS)
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.18).convert("RGBA")


a, b = load("split_a"), load("split_b")
W, H = a.size
s = W / 1920
xt, xb = 0.43 * W, 0.24 * W  # the tear, top and bottom
yy, xx = np.mgrid[0:H, 0:W]
mask = Image.fromarray(((xx > xt + (xb - xt) * yy / H) * 255).astype(np.uint8), "L")
b.paste((150, 20, 10, 255), mask=Image.new("L", b.size, 26))  # a red cast on the jammed half
im = a.copy()
im.paste(b, mask=mask)
# darken the top for the words
g = (np.clip((H * 0.36 - yy[:, :1]) / (H * 0.36), 0, 1) * 120).astype(np.uint8)
im.paste((20, 10, 18, 255), mask=Image.fromarray(np.repeat(g, W, 1), "L"))
d = ImageDraw.Draw(im)
d.line([(xt, 0), (xb, H)], fill=(*WHITE, 255), width=int(12 * s))
# the hook across the top
h = int(150 * s)
w1, w2 = word("ONE ROAD", h), word("TOO MANY?", h)
gap = int(36 * s)
x = (W - (w1.width + gap + w2.width)) // 2
put(im, w1, (x, int(40 * s)), WHITE)
put(im, w2, (x + w1.width + gap, int(40 * s)), RED)
# the minutes, low on each half
n65, n80 = word("65", int(300 * s)), word("80", int(300 * s))
put(im, n65, (int(60 * s), H - n65.height - int(50 * s)), WHITE)
put(im, n80, (W - n80.width - int(70 * s), H - n80.height - int(50 * s)), RED)
im = im.convert("RGB")
im.save(T / "cover_split2.png")
row = Image.new("RGB", (2 * 330 + 10, 200), "white")
for i, n in enumerate(("cover_split2", "cover_split")):
    row.paste(Image.open(T / f"{n}.png").convert("RGB").resize((320, 180), Image.LANCZOS), (10 + 330 * i, 10))
row.save(T / "compare2.png")
print(T / "cover_split2.png")
