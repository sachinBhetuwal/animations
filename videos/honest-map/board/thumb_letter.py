"""Lettering and grade for the poster: build/thumb/plate_i.png -> thumb_test.png + grid.png.
Old-atlas lettering (Georgia bold, the video's map font): cream "YOUR MAP", huge orange "LIES"."""
import glob
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
FONTS = Path.home() / ".local/share/fonts"
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(T / "plate_i.png")).enhance(1.08)).enhance(1.1).convert("RGBA")


def word(text, width, font):
    f = ImageFont.truetype(str(FONTS / font), 500)
    box = f.getbbox(text)
    mask = Image.new("L", (box[2] - box[0] + 40, box[3] - box[1] + 40))
    ImageDraw.Draw(mask).text((20 - box[0], 20 - box[1]), text, font=f, fill=255)
    mask = mask.crop(mask.getbbox())
    return mask.resize((width, round(mask.height * width / mask.width)), Image.LANCZOS)


def place(mask, y, color):
    full = Image.new("L", im.size)
    full.paste(mask, ((im.width - mask.width) // 2, y))
    shadow = full.filter(ImageFilter.MaxFilter(9)).transform(full.size, Image.AFFINE, (1, 0, -6, 0, 1, -12)).filter(
        ImageFilter.GaussianBlur(14))
    im.paste((0, 2, 10, 255), mask=shadow.point(lambda a: int(a * 0.85)))
    im.paste(color, mask=full)
    return y + mask.height


bold = next(n for n in ("georgiaz.ttf", "georgiab.ttf", "georgia.ttf") if (FONTS / n).exists())
end = place(word("YOUR MAP", 710, bold), 250, (255, 241, 214, 255))
end = place(word("LIES", 710, bold), end + 28, (255, 134, 24, 255))
print("text ends at y", end)
im.convert("RGB").save(T / "thumb_test.png")

# phone-card size: old cover first, then the new one, then the other videos' covers
files = [str(V / "deliver" / "cover.png"), str(T / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png")) if "honest-map" not in p)[:6]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
