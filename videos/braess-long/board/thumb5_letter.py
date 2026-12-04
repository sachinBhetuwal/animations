"""Round five (user 2026-11-30: '3d on left, drawing on right; white on colour, red text on white'):
left the lit 3D town before the shortcut (65, white), right the same view as the planner's pen
drawing with the new road in green and both narrow roads jammed red (80, red).
plate_split_a.png + plan_lines_after.png -> build/thumb/cover_mix.png (+ mix_small.png)"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from thumb_letter import word

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
RED, WHITE, INK = (226, 60, 40), (255, 250, 240), (43, 43, 43)


def zoom(im):
    W, H = im.size
    box = (int(W * 0.125), int(H * 0.167), int(W * 0.875), int(H * 0.917))
    return im.crop(box).resize((W, H), Image.LANCZOS)


def put(im, mask, xy, face, rim, shadow=True):
    m = Image.new("L", im.size)
    m.paste(mask, xy)
    r = m.filter(ImageFilter.MaxFilter(13))
    if shadow:
        off = Image.new("L", im.size)
        off.paste(r.filter(ImageFilter.GaussianBlur(22)), (10, 14))
        im.paste((10, 8, 20, 255), mask=off.point(lambda a: int(a * 0.6)))
    im.paste((*rim, 255), mask=r)
    im.paste((*face, 255), mask=m)


real = zoom(Image.open(T / "plate_split_a.png").convert("RGB"))
real = ImageEnhance.Color(ImageEnhance.Contrast(real).enhance(1.1)).enhance(1.2).convert("RGBA")
plan = zoom(Image.open(T / "plan_lines_after.png").convert("RGB")).convert("RGBA")
W, H = real.size
s = W / 1920
xt, xb = 0.43 * W, 0.24 * W  # the seam: the new road lies wholly on the drawing's side
yy, xx = np.mgrid[0:H, 0:W]
seam = xt + (xb - xt) * yy / H
mask = Image.fromarray(((xx > seam) * 255).astype(np.uint8), "L")
im = real.copy()
im.paste(plan, mask=mask)
# the paper's edge lifts off the render: a soft shadow on the 3D side, a crisp ink edge
sh = np.clip(1 - (seam - xx) / (26 * s), 0, 1) * (xx <= seam)
im.paste((0, 0, 0, 255), mask=Image.fromarray((sh ** 2 * 120).astype(np.uint8), "L"))
ImageDraw.Draw(im).line([(xt, 0), (xb, H)], fill=(*INK, 255), width=max(2, int(4 * s)))
# darken the top of the 3D side for the white words
g = (np.clip((H * 0.34 - yy) / (H * 0.34), 0, 1) * 120 * (xx <= seam)).astype(np.uint8)
im.paste((20, 10, 18, 255), mask=Image.fromarray(g, "L"))
h = int(150 * s)
w1, w2 = word("ONE ROAD", h), word("TOO MANY?", h)
gap = int(30 * s)
x1 = int(xt - w1.width - gap * 0.6)  # 'ONE ROAD' ends just before the seam, 'TOO MANY?' starts after it
x1 = max(int(40 * s), x1)
put(im, w1, (x1, int(40 * s)), WHITE, (22, 18, 28))
put(im, w2, (x1 + w1.width + gap, int(40 * s)), RED, WHITE, shadow=False)
n65, n80 = word("65", int(300 * s)), word("80", int(300 * s))
put(im, n65, (int(60 * s), H - n65.height - int(50 * s)), WHITE, (22, 18, 28))
put(im, n80, (W - n80.width - int(70 * s), H - n80.height - int(50 * s)), RED, WHITE, shadow=False)
im = im.convert("RGB")
im.save(T / "cover_mix.png")
im.resize((320, 180), Image.LANCZOS).save(T / "mix_small.png")
print(T / "cover_mix.png")
