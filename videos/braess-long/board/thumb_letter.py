"""Lettering for the braess-long cover: road-sign letters (a DIN-style condensed face, like the
lettering on real direction signs), white with a dark rim, 'TOO MANY' in the barrier's red.
build/thumb/plate.png -> build/thumb/thumb_test.png (+ small.png, the phone-card size)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
FONT = str(Path.home() / ".local/share/fonts/bahnschrift.ttf")


def word(text, height):
    f = ImageFont.truetype(FONT, 400)
    f.set_variation_by_axes([700, 75])  # weight, width: bold condensed
    box = f.getbbox(text)
    mask = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(mask).text((-box[0], -box[1]), text, font=f, fill=255)
    w = round(mask.width * height / mask.height)
    return mask.resize((w, height), Image.LANCZOS)


def put(im, mask, xy, rgb):
    face = Image.new("L", im.size)
    face.paste(mask, xy)
    rim = face.filter(ImageFilter.MaxFilter(13))
    shadow = rim.filter(ImageFilter.GaussianBlur(22))
    off = Image.new("L", im.size)
    off.paste(shadow, (10, 14))
    im.paste((10, 8, 20, 255), mask=off.point(lambda a: int(a * 0.7)))
    im.paste((22, 18, 28, 255), mask=rim)
    im.paste((*rgb, 255), mask=face)


im = Image.open(T / "plate.png")
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.08)).enhance(1.15).convert("RGBA")
W, H = im.size
s = W / 1920
# darken the sky a touch behind the words
y = np.arange(H, dtype=float)
a = (np.clip((H * 0.55 - y) / (H * 0.45), 0, 1) * 70).astype(np.uint8)
im.paste((40, 18, 30, 255), mask=Image.fromarray(np.repeat(a[:, None], W, 1), "L"))
l1, l2 = word("ONE ROAD", int(190 * s)), word("TOO MANY", int(190 * s))
x0, y0 = int(70 * s), int(60 * s)
put(im, l1, (x0, y0), (255, 250, 240))
put(im, l2, (x0, y0 + l1.height + int(40 * s)), (255, 92, 70))
im = im.convert("RGB")
im.save(T / "thumb_test.png")
im.resize((320, 180), Image.LANCZOS).save(T / "small.png")
print(T / "thumb_test.png")
