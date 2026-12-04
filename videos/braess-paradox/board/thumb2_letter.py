"""Lettering for the second round: plate_drop -> cover_drop.png (tilted block letters),
plate_town -> cover_town.png (the video's lamp-sign dots), and grid2.png beside the other covers."""
import glob
from pathlib import Path

import manimgx_fonts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
FONT = str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf")


def plate(name, color, contrast):
    p = Image.open(T / f"plate_{name}.png")
    return ImageEnhance.Color(ImageEnhance.Contrast(p).enhance(contrast)).enhance(color).convert("RGBA")


def sky_down(im, rgb, bottom, strength):
    y = np.arange(im.height, dtype=float)
    a = (np.clip((bottom - y) / (bottom * 0.75), 0, 1) * strength).astype(np.uint8)
    im.paste((*rgb, 255), mask=Image.fromarray(np.repeat(a[:, None], im.width, 1), "L"))


def word(text, width, height):
    f = ImageFont.truetype(FONT, 500)
    f.set_variation_by_axes([900])
    box = f.getbbox(text)
    mask = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(mask).text((-box[0], -box[1]), text, font=f, fill=255)
    return mask.resize((width, height), Image.LANCZOS)


def layer(size, mask, xy):
    full = Image.new("L", size)
    full.paste(mask, xy)
    return full


# ── the drop: thick letters with a red side, tilted like the falling barrier ─────────────
im = plate("drop", 1.28, 1.12)
sky_down(im, (10, 34, 92), 760, 150)
block = Image.new("L", (im.width, 520))
for text, w, h, y in (("CLOSE", 760, 188, 20), ("IT!", 500, 218, 230)):
    block.paste(word(text, w, h), ((im.width - w) // 2, y))
block = block.rotate(8, resample=Image.BICUBIC, expand=True)
at = ((im.width - block.width) // 2 - 50, 205)
face = layer(im.size, block, at)
edge = face.filter(ImageFilter.MaxFilter(15))
side = Image.new("L", im.size)
for k in range(1, 27):  # the extrusion, down and to the left
    side.paste(255, (-k // 2, k), edge)
shadow = side.filter(ImageFilter.GaussianBlur(20))
im.paste((3, 8, 28, 255), mask=shadow.point(lambda a: int(a * 0.55)))
im.paste((150, 28, 10, 255), mask=side)
im.paste((38, 8, 6, 255), mask=edge)
grad = np.linspace(0, 1, im.height)[:, None, None]
top, low = np.array([255, 232, 70.0]), np.array([255, 160, 10.0])
t = np.clip((grad - 0.12) / 0.26, 0, 1)
fill = Image.fromarray(np.repeat(top * (1 - t) + low * t, im.width, 1).astype(np.uint8), "RGB")
im.paste(fill, mask=face)
im.convert("RGB").save(T / "cover_drop.png")


# ── the town: the words in lamps, like the video's own signs ─────────────────────────────
def lamps(im, text, width, y, color, cell):
    f = ImageFont.truetype(FONT, 200)
    f.set_variation_by_axes([800])
    box = f.getbbox(text)
    cols = width // cell
    rows = round(cols * (box[3] - box[1]) / (box[2] - box[0]) * 1.12)
    small = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(small).text((-box[0], -box[1]), text, font=f, fill=255)
    grid = np.asarray(small.resize((cols, rows), Image.LANCZOS)) > 115
    dots = Image.new("L", im.size)
    d = ImageDraw.Draw(dots)
    x0 = (im.width - cols * cell) // 2
    for r, c in zip(*np.nonzero(grid)):
        cx, cy = x0 + c * cell + cell / 2, y + r * cell + cell / 2
        d.ellipse([cx - cell * 0.47, cy - cell * 0.47, cx + cell * 0.47, cy + cell * 0.47], fill=255)
    back = dots.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(14))
    im.paste((4, 6, 16, 255), mask=back.point(lambda a: int(a * 0.88)))
    glow = dots.filter(ImageFilter.GaussianBlur(11))
    im.paste((*color, 255), mask=glow.point(lambda a: int(a * 0.55)))
    im.paste((*color, 255), mask=dots)
    return y + rows * cell


im = plate("town", 1.18, 1.1)
sky_down(im, (8, 16, 52), 820, 232)
end = lamps(im, "ONE ROAD", 960, 280, (255, 244, 220), 15)
lamps(im, "LESS", 760, end + 38, (255, 176, 20), 19)
im.convert("RGB").save(T / "cover_town.png")

files = [str(T / "cover_drop.png"), str(T / "cover_town.png"), str(T / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png")) if "braess" not in p)[:5]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid2.png")
pair = Image.new("RGB", (1080 * 2 + 40, 1920), "white")
pair.paste(Image.open(T / "cover_drop.png"), (0, 0))
pair.paste(Image.open(T / "cover_town.png"), (1120, 0))
pair.resize((pair.width // 2, pair.height // 2), Image.LANCZOS).save(T / "pair.png")
print(T / "pair.png")
