"""Lettering and grade for the cover: build/thumb/plate_d.png -> thumb_test.png + grid.png.
Road-works stencil letters: "CLOSED?" in white paint, "FASTER!" in lane yellow."""
import glob
from pathlib import Path

import manimgx_fonts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(T / "plate_d.png")).enhance(1.12)).enhance(1.32).convert("RGBA")

# a deeper sky behind the words
y = np.arange(im.height, dtype=float)
a = (np.clip((820 - y) / 620, 0, 1) ** 1.1 * 225).astype(np.uint8)
im.paste((6, 24, 62, 255), mask=Image.fromarray(np.repeat(a[:, None], im.width, 1), "L"))


def word(text, width, height, seed):
    f = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), 500)
    f.set_variation_by_axes([900])
    gap = 26  # between letters
    boxes = [f.getbbox(c) for c in text]
    top, bottom = min(b[1] for b in boxes), max(b[3] for b in boxes)
    mask = Image.new("L", (sum(b[2] - b[0] + gap for b in boxes), bottom - top))
    d = ImageDraw.Draw(mask)
    x = 0
    for c, b in zip(text, boxes):
        d.text((x - b[0], -top), c, font=f, fill=255)
        if c not in "?!":  # the stencil's bridge down each letter
            cx = x + (b[2] - b[0]) // 2
            d.rectangle([cx - 8, 0, cx + 8, mask.height * 0.27], fill=0)
            d.rectangle([cx - 8, mask.height * 0.73, cx + 8, mask.height], fill=0)
        x += b[2] - b[0] + gap
    mask = mask.crop(mask.getbbox()).resize((width, height), Image.LANCZOS)
    rng = np.random.default_rng(seed)  # worn paint: a few small chips
    chips = rng.random((height // 5, width // 5))
    chips = np.asarray(Image.fromarray((chips * 255).astype(np.uint8)).resize((width, height), Image.BICUBIC))
    return Image.fromarray(np.where(chips > 234, 0, np.asarray(mask)).astype(np.uint8), "L")


def place(mask, y, color):
    full = Image.new("L", im.size)
    full.paste(mask, ((im.width - mask.width) // 2, y))
    edge = full.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(2))
    shadow = edge.transform(full.size, Image.AFFINE, (1, 0, -8, 0, 1, -18)).filter(ImageFilter.GaussianBlur(18))
    im.paste((2, 8, 24, 255), mask=shadow.point(lambda a: int(a * 0.8)))
    im.paste((8, 14, 30, 255), mask=edge.point(lambda a: int(a * 0.85)))
    im.paste(color, mask=full)


place(word("CLOSED?", 860, 195, 3), 262, (250, 249, 242, 255))
place(word("FASTER!", 920, 228, 8), 484, (255, 200, 20, 255))
im.convert("RGB").save(T / "thumb_test.png")

# phone-card size, among the channel's covers
files = [str(T / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png")) if "braess" not in p)[:7]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
print(T / "thumb_test.png")
