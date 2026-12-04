"""Cover lettering: 'WHO BRAKED?' as neon, whiter than its red glow (user, 2026-11-30).

    python board/thumb_letter.py [shot]   -> build/thumb/thumb_test.png
"""
import sys
from pathlib import Path

import manimgx_fonts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
FONT = str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf")
name = sys.argv[1] if len(sys.argv) > 1 else "low"

im = Image.open(T / f"plate_{name}.png").convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.14)).enhance(1.18).convert("RGBA")
# a dusk-dark top so the lit letters carry
y = np.arange(im.height, dtype=float)
a = (np.clip((900 - y) / 620, 0, 1) * 215).astype(np.uint8)
im.paste((9, 12, 30, 255), mask=Image.fromarray(np.repeat(a[:, None], im.width, 1), "L"))


def word(text, width, height):
    f = ImageFont.truetype(FONT, 500)
    f.set_variation_by_axes([900])
    box = f.getbbox(text)
    mask = Image.new("L", (box[2] - box[0], box[3] - box[1]))
    ImageDraw.Draw(mask).text((-box[0], -box[1]), text, font=f, fill=255)
    return mask.resize((width, height), Image.LANCZOS)


mask = Image.new("L", im.size)
mask.paste(word("WHO", 640, 220), ((im.width - 640) // 2, 262))
mask.paste(word("BRAKED?", 960, 250), ((im.width - 960) // 2, 508))
# neon: a dark halo so the light has something to stand on, wide red spill, tight pink bloom, a nearly white tube
back = mask.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(30))
im.paste((14, 2, 10, 255), mask=back.point(lambda v: int(v * 0.6)))
for grow, blur, color, amount in ((25, 48, (255, 18, 30), 0.95), (17, 18, (255, 36, 52), 1.0),
                                  (9, 6, (255, 92, 104), 1.0)):
    glow = mask.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur))
    im.paste((*color, 255), mask=glow.point(lambda v: int(v * amount)))
im.paste((255, 188, 190, 255), mask=mask.filter(ImageFilter.GaussianBlur(1.2)))
core = mask.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(4))
im.paste((255, 244, 240, 255), mask=core)
im.convert("RGB").save(T / "thumb_test.png")
im.convert("RGB").resize((180, 320), Image.LANCZOS).save(T / "thumb_small.png")
print(T / "thumb_test.png")
