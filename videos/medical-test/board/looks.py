"""Three quick look options (flat mock-ups, 2 frames each): python board/looks.py -> board/look_options.png"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "sun-black-hole"))
from ink import FONT, INK, NOTO, Canvas, P, ell, rrect  # noqa: E402

W, H = 1080, 1920
SICK = (11, 27)
FALSE = [(2, 6), (4, 33), (6, 17), (9, 3), (10, 36), (14, 12), (16, 24), (18, 8), (20, 31), (22, 19)]
CELLS = [(r, c, 115 + 21.8 * c, 560 + 31 * r) for r in range(25) for c in range(40)]


def notebook(frame):
    c = Canvas(dy=0)
    red, amber, blue, faint = (206, 54, 44), (236, 150, 12), (62, 112, 162), (112, 102, 134)
    if frame == 0:
        c.shape(rrect(250, 300, 830, 1230, 70), (214, 222, 230), 0.35, 8)
        c.line(P((470, 345), (610, 345)), 16, passes=1)
        c.text("Your test result", 540, 450, 46, faint)
        c.text("POSITIVE", 540, 590, 92, amber, -3)
        c.line(ell(540, 590, 250, 100, rot=-3), 6, amber)
        c.text("rare disease: 1 in 1,000", 540, 780, 38)
        c.text("test accuracy", 540, 920, 42, faint)
        c.text("99%", 540, 1050, 150)
    else:
        c.text("1,000 people", 540, 340, 80)
        c.text("test wrong: 1 in 100", 540, 440, 50, faint)
        for r, k, x, y in CELLS:
            if (r, k) in FALSE:
                c.dot(x, y, 17, amber)
                c.line(ell(x, y, 21), 3.5, passes=1, jitter=0.5)
            elif (r, k) == SICK:
                c.dot(x, y, 17, red)
                c.line(ell(x, y, 28), 4.5, red, passes=1, jitter=0.6)
            else:
                c.dot(x, y, 6.2, blue, 0.55)
        c.text("10 healthy, but positive", 430, 1410 - 60, 50, amber, -2)
    return c.finish()


def font(px, w=800):
    f = ImageFont.truetype(NOTO, px)
    f.set_variation_by_axes([w])
    return f


def base(top, bottom, grain, glow=None):
    y, x = np.mgrid[0:H, 0:W].astype(float)
    a = np.array(top, float) + (np.array(bottom, float) - top) * (y / H)[..., None]
    if glow:
        a += np.exp(-(((x - 540) / 620) ** 2 + ((y - 850) / 760) ** 2))[..., None] * np.array(glow, float)
    a += np.random.default_rng(3).normal(0, grain, (H, W))[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")


def circle(d, x, y, r, fill=None, outline=None, width=1):
    d.ellipse((x - r, y - r, x + r, y + r), fill=fill, outline=outline, width=width)


def poster(frame):
    im = base((247, 241, 230), (236, 227, 212), 2.2)
    d = ImageDraw.Draw(im)
    ink, red, amber, blue = (22, 24, 34), (230, 57, 70), (255, 159, 28), (52, 101, 164)
    if frame == 0:
        d.rectangle((0, 0, W, 760), fill=ink)
        d.text((540, 330), "your result", font=font(56, 500), fill=(190, 196, 210), anchor="mm")
        d.text((540, 520), "POSITIVE", font=font(190, 900), fill=amber, anchor="mm")
        d.text((540, 900), "the test is", font=font(60, 500), fill=ink, anchor="mm")
        d.text((540, 1080), "99%", font=font(300, 900), fill=ink, anchor="mm")
        d.text((540, 1250), "accurate", font=font(60, 500), fill=ink, anchor="mm")
    else:
        d.text((100, 300), "1,000 people", font=font(104, 900), fill=ink, anchor="lm")
        d.text((100, 420), "test wrong for 1 in 100", font=font(54, 500), fill=ink, anchor="lm")
        for r, k, x, y in CELLS:
            if (r, k) in FALSE:
                circle(d, x, y, 18, amber)
            elif (r, k) == SICK:
                circle(d, x, y, 18, red)
                circle(d, x, y, 29, outline=ink, width=6)
            else:
                circle(d, x, y, 7, (*blue, 255))
    return im.convert("RGB")


def night(frame):
    im = base((8, 12, 24), (4, 6, 12), 1.4, (14, 24, 46))
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sharp = Image.new("RGBA", im.size, (0, 0, 0, 0))
    g, d = ImageDraw.Draw(glow), ImageDraw.Draw(sharp)
    white, red, amber, blue = (236, 242, 255), (255, 82, 96), (255, 188, 60), (86, 150, 220)

    def say(x, y, s, px, col, w=600, lit=False):
        d.text((x, y), s, font=font(px, w), fill=col, anchor="mm")
        if lit:
            g.text((x, y), s, font=font(px, w), fill=col, anchor="mm")

    if frame == 0:
        d.rounded_rectangle((250, 300, 830, 1230), 80, outline=(120, 140, 180), width=4)
        say(540, 450, "your test result", 46, (150, 165, 195), 400)
        say(540, 600, "POSITIVE", 112, amber, 800, True)
        say(540, 790, "rare disease: 1 in 1,000", 40, white, 400)
        say(540, 930, "test accuracy", 44, (150, 165, 195), 400)
        say(540, 1070, "99%", 170, white, 800, True)
    else:
        say(540, 340, "1,000 people", 88, white, 700)
        say(540, 440, "test wrong: 1 in 100", 48, (150, 165, 195), 400)
        for r, k, x, y in CELLS:
            if (r, k) in FALSE:
                circle(g, x, y, 30, amber)
                circle(d, x, y, 15, amber)
            elif (r, k) == SICK:
                circle(g, x, y, 32, red)
                circle(d, x, y, 15, red)
                circle(d, x, y, 29, outline=white, width=4)
            else:
                circle(d, x, y, 5.5, (*blue, 170))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18)))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6)))
    im.alpha_composite(sharp)
    return im.convert("RGB")


looks = [("A  Notebook", notebook), ("B  Bold poster", poster), ("C  Dark glow", night)]
cw, ch = 432, int((1480 - 220) * 0.4)
sheet = Image.new("RGB", (cw * 3 + 32, 70 + ch * 2 + 12), (28, 28, 30))
d = ImageDraw.Draw(sheet)
for i, (name, fn) in enumerate(looks):
    x = i * (cw + 16)
    d.text((x + cw / 2, 35), name, font=font(34, 700), fill="white", anchor="mm")
    for k in range(2):
        img = fn(k)
        img.save(HERE / f"look_{name[0]}{k}.png")
        sheet.paste(img.crop((0, 220, W, 1480)).resize((cw, ch), Image.LANCZOS), (x, 70 + k * (ch + 12)))
sheet.save(HERE / "look_options.png")
