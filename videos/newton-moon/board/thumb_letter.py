"""Lettering, fall lines and grade for the poster: build/thumb/plate_g.png -> thumb_test.png + grid.png."""
import glob
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
FONT = "/usr/share/fonts/google-noto-vf/NotoSerif[wght].ttf"
im = Image.open(T / "plate_g.png").convert("RGB")
im = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.07)).enhance(1.12)).enhance(1.12)
im = im.convert("RGBA")


def fall_lines(lines):
    """Thin air lines trailing upward: faint at the top, bright where they meet the falling thing."""
    S = 2
    mask = np.zeros((im.height * S, im.width * S), np.float32)
    for x, y0, y1, w, a in lines:
        n = (y1 - y0) * S
        t = np.linspace(0, 1, n)
        for i, ti in enumerate(t):
            half = max(1, int(round(w * S * (0.25 + 0.75 * ti) / 2)))
            fade = ti ** 1.6 * min(1.0, (1 - ti) / 0.06 + 0.15)
            mask[y0 * S + i, x * S - half:x * S + half] = a * fade
    m = Image.fromarray((mask * 255).astype(np.uint8)).resize(im.size, Image.LANCZOS)
    im.paste((235, 244, 255, 255), mask=m)


# the apple (over the Moon's face) and the Moon's two shoulders
fall_lines([(112, 800, 1170, 8, 0.8), (205, 700, 1105, 10, 0.95), (318, 850, 1100, 7, 0.75),
            (52, 520, 830, 7, 0.7), (130, 430, 700, 5, 0.6),
            (962, 410, 700, 7, 0.75), (1035, 530, 860, 8, 0.8), (880, 440, 600, 5, 0.55)])


def glyph(ch, size):
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([900])
    box = f.getbbox(ch)
    mask = Image.new("L", (box[2] - box[0] + 60, size * 2))
    ImageDraw.Draw(mask).text((30 - box[0], size // 3), ch, font=f, fill=255)
    return mask, f.getlength(ch)


def word(text, width, y, drops=None, angles=None, color=(255, 214, 92), top_color=(255, 244, 205)):
    """Heavy old-book serif; the letters of a falling word slip lower and tip over, one by one."""
    drops, angles = drops or [0] * len(text), angles or [0] * len(text)
    probe = ImageFont.truetype(FONT, 200)
    probe.set_variation_by_axes([900])
    size = int(200 * width / probe.getlength(text))
    full = Image.new("L", im.size)
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_axes([900])
    x = (im.width - f.getlength(text)) / 2
    cap = f.getbbox("H")
    for ch, dy, ang in zip(text, drops, angles):
        mask, adv = glyph(ch, size)
        if ch != " ":
            cy = size // 3 + (cap[1] + cap[3]) // 2
            mask = mask.rotate(ang, Image.BICUBIC, center=(mask.width // 2, cy))
            layer = Image.new("L", im.size)
            layer.paste(mask, (round(x) - 30, round(y + dy - size // 3 - cap[1])))
            full = Image.fromarray(np.maximum(np.asarray(full), np.asarray(layer)))
        x += adv
    edge = full.filter(ImageFilter.MaxFilter(9))
    shadow = edge.transform(im.size, Image.AFFINE, (1, 0, -8, 0, 1, -18)).filter(ImageFilter.GaussianBlur(16))
    im.paste((3, 8, 38, 255), mask=shadow.point(lambda a: int(a * 0.8)))
    im.paste((22, 14, 40, 255), mask=edge.filter(ImageFilter.GaussianBlur(1)))
    box = full.getbbox()
    k = np.clip((np.arange(im.height) - box[1]) / max(box[3] - box[1], 1), 0, 1)[:, None, None]
    grad = np.array(top_color) * (1 - k) + np.array(color) * k
    grad = Image.fromarray(np.broadcast_to(grad, (im.height, im.width, 3)).astype(np.uint8)).convert("RGBA")
    im.paste(grad, mask=full)
    print(text, box)


word("IT FALLS", 940, 270)
word("TOO?!", 700, 480, drops=[0, 22, 46, 72, 94], angles=[0, -5, -10, -15, -20], color=(255, 176, 40), top_color=(255, 224, 110))
im.convert("RGB").save(T / "thumb_test.png")

# phone-card size, beside the old cover, the approved poster and the other covers
files = [str(V / "deliver" / "cover.png"), str(T / "thumb_test.png"),
         str(V.parent / "airplane-lift" / "build" / "thumb" / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png"))
    if "newton" not in p and "airplane" not in p)[:5]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
