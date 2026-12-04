"""Cover lettering, "99% SICK?" pressed on like a lab stamp.  python board/thumb_letter.py"""
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parents[1]
D = HERE / "build" / "thumb"


def font(px):
    path = subprocess.run(["fc-match", "-f", "%{file}|%{index}", "Inter:style=Black"], capture_output=True,
                          text=True).stdout.split("|")
    f = ImageFont.truetype(path[0], px, index=int(path[1]) & 0xFFFF)
    try:
        f.set_variation_by_name("Black")
    except Exception:
        pass
    return f


def word(canvas, s, width, y, color, angle, seed):
    f = font(400)
    box = f.getbbox(s)
    f = font(int(400 * width / (box[2] - box[0])))
    l, t, r, b = f.getbbox(s)
    pad = 80
    mask = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(mask).text((pad - l, pad - t), s, font=f, fill=255)
    # ink that did not quite take: fine speckle inside the letters
    rng = np.random.default_rng(seed)
    n = rng.random((mask.height // 4 + 1, mask.width // 4 + 1)).astype(np.float32)
    n = np.array(Image.fromarray(n).resize((mask.width + 4, mask.height + 4), Image.BICUBIC))[:mask.height, :mask.width]
    a = np.array(mask, float) * np.where(n > 0.86, 0.35, 1.0)
    mask = Image.fromarray(a.astype(np.uint8)).rotate(angle, resample=Image.BICUBIC, expand=True)
    x = (1080 - mask.width) // 2
    top = y - mask.height // 2
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.paste((6, 3, 30, 230), (x + 10, top + 18), mask)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(14)))
    ink = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ink.paste(color, (x, top), mask)
    canvas.alpha_composite(ink)


im = Image.open(D / "plate.png").convert("RGBA")
word(im, "99%", 740, 410, (255, 255, 255, 255), 4, 1)
word(im, "SICK?", 860, 690, (255, 178, 36, 255), 4, 2)
im.convert("RGB").save(D / "thumb_test.png")
im.convert("RGB").resize((180, 320), Image.LANCZOS).save(D / "thumb_small.png")
