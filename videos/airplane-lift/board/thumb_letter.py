"""Lettering and grade for the poster test: build/thumb/plate_d.png -> thumb_test.png + grid.png."""
import glob
from pathlib import Path

import manimgx_fonts
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(T / "plate_d.png")).enhance(1.12)).enhance(1.18).convert("RGBA")


def word(text, width):
    f = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), 500)
    f.set_variation_by_axes([900])
    box = f.getbbox(text)
    mask = Image.new("L", (box[2] - box[0] + 80, box[3] - box[1] + 80))
    ImageDraw.Draw(mask).text((40 - box[0], 40 - box[1]), text, font=f, fill=255)
    mask = mask.transform(mask.size, Image.AFFINE, (1, 0.14, -0.07 * mask.height, 0, 1, 0), Image.BICUBIC)  # lean: speed
    mask = mask.crop(mask.getbbox())
    return mask.resize((width, round(mask.height * width / mask.width)), Image.LANCZOS)


def place(mask, y, color):
    full = Image.new("L", im.size)
    full.paste(mask, ((im.width - mask.width) // 2, y))
    shadow = full.transform(full.size, Image.AFFINE, (1, 0, -10, 0, 1, -16)).filter(ImageFilter.GaussianBlur(16))
    im.paste((2, 14, 45, 255), mask=shadow.point(lambda a: int(a * 0.75)))
    im.paste(color, mask=full)


top = word("HOW?!", 900)
place(top, 330, (255, 196, 40, 255))
im.convert("RGB").save(T / "thumb_test.png")

# phone-card size, among the current covers (airplane first: old, then new)
files = [str(V / "deliver" / "cover.png"), str(T / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png")) if "airplane" not in p)[:6]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
