"""Cover lettering over build/plate2.png -> deliver/cover.png and board/poster.png."""
from pathlib import Path
import manimgx_fonts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
FONT = str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf")
im = Image.open(V / "build/plate2.png").convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.22)).enhance(1.2)
y = np.arange(im.height, dtype=float)
a = np.clip((y - 1330) / 220, 0, 1) * 200
im.paste((8, 6, 14), mask=Image.fromarray(np.repeat(a.astype(np.uint8)[:, None], im.width, 1), "L"))
im = im.convert("RGBA")


def word(text, width, height, top, fill, glow):
    f = ImageFont.truetype(FONT, 500)
    f.set_variation_by_axes([900])
    b = f.getbbox(text)
    m = Image.new("L", (b[2] - b[0], b[3] - b[1]))
    ImageDraw.Draw(m).text((-b[0], -b[1]), text, font=f, fill=255)
    mask = Image.new("L", im.size)
    mask.paste(m.resize((width, height), Image.LANCZOS), ((im.width - width) // 2, top))
    shadow = mask.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.GaussianBlur(22))
    im.paste((0, 0, 0, 255), (0, 16), shadow.point(lambda v: int(v * 0.8)))
    halo = mask.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(24))
    im.paste((*glow, 255), mask=halo.point(lambda v: int(v * 0.75)))
    shade = np.linspace(1.0, 0.82, height)
    col = np.zeros((im.height, im.width, 4), np.uint8)
    col[..., 3] = 255
    col[top:top + height, :, :3] = (shade[:, None, None] * np.array(fill)).astype(np.uint8)
    im.paste(Image.fromarray(col, "RGBA"), mask=mask)


word("HEAVIER?", 990, 220, 1458, (255, 205, 30), (255, 90, 0))
out = im.convert("RGB")
out.save(V / "deliver/cover.png")
out.save(V / "board/poster.png")
out.resize((270, 480), Image.LANCZOS).save(V / "build/cover_small.png")
