"""Lettering and grade for the poster: build/thumb/plate_<v>.png -> thumb_test.png + grid.png.
Two stencil-cut words in sprayed paint, and a thin grease-pencil ring round each untouched engine.
    python board/thumb_letter.py [variant]
"""
import glob
import json
import sys
from pathlib import Path

import manimgx_fonts
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
KEY = sys.argv[1] if len(sys.argv) > 1 else "l"
im = Image.open(T / f"plate_{KEY}.png").convert("RGB").resize((1080, 1920), Image.LANCZOS)
im = ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(1.1)).enhance(1.15).convert("RGBA")
rng = np.random.default_rng(1943)

# where each glyph's stencil bridges fall (fraction of its width)
BRIDGE = {"A": (0.5,), "R": (0.37,), "O": (0.5,), "U": (0.5,), "E": (0.34,), "H": (), "M": (), "W": (), "?": ()}


def word(text, width, height):
    f = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), 400)
    f.set_variation_by_axes([900])
    top, bottom = f.getbbox("H")[1], f.getbbox("H")[3]
    glyphs = []
    for ch in text:
        l, _, r, _ = f.getbbox(ch)
        g = Image.new("L", (r - l, bottom - top + 12))
        d = ImageDraw.Draw(g)
        d.text((-l, 6 - top), ch, font=f, fill=255)
        for u in BRIDGE.get(ch, ()):
            x = u * g.width
            d.rectangle([x - 9, 0, x + 9, g.height], fill=0)
        if ch == "?":
            d.rectangle([0, g.height * 0.22, g.width * 0.36, g.height * 0.27], fill=0)
        glyphs.append(g)
    gap = 20
    line = Image.new("L", (sum(g.width for g in glyphs) + gap * (len(glyphs) - 1), glyphs[0].height))
    x = 0
    for g in glyphs:
        line.paste(g, (x, 0))
        x += g.width + gap
    return line.resize((width, height), Image.LANCZOS)


def grain(size, cell, seed):
    r = np.random.default_rng(seed)
    a = r.random((size[1] // cell + 2, size[0] // cell + 2))
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize(size, Image.BICUBIC), float) / 255


def place(mask, x, y, color):
    full = Image.new("L", im.size)
    full.paste(mask, (x, y))
    shadow = full.filter(ImageFilter.MaxFilter(9)).transform(full.size, Image.AFFINE, (1, 0, -8, 0, 1, -14)).filter(ImageFilter.GaussianBlur(14))
    im.paste((3, 8, 18, 255), mask=shadow.point(lambda a: int(a * 0.85)))
    a = np.asarray(full, float)
    spray = np.asarray(full.filter(ImageFilter.GaussianBlur(7)), float) * (grain(im.size, 2, 7) > 0.66) * 0.55
    worn = 1 - 0.75 * np.clip((grain(im.size, 5, 11) * grain(im.size, 38, 12) - 0.50) * 5, 0, 1)  # chipped paint
    alpha = np.maximum(a * worn, spray)
    im.paste(color, mask=Image.fromarray(alpha.astype(np.uint8)))


def rings():
    k = 4
    layer = Image.new("L", (1080 * k, 1920 * k))
    d = ImageDraw.Draw(layer)
    for pts in json.loads((T / f"plate_{KEY}.json").read_text()):
        p = np.array(pts)
        c = p.mean(0)
        # a circle round the whole cowling and propeller hub, drawn by hand: a turn and a bit
        r = np.abs(p - c).max() * 1.22
        t = np.linspace(-2.2, -2.2 + 2 * np.pi * 1.07, 220)
        rr = r * (1 + 0.045 * np.linspace(-0.6, 1, 220) + 0.012 * np.sin(3 * t))
        line = np.stack([c[0] + rr * np.cos(t), c[1] - 14 + rr * np.sin(t)], -1) * k
        d.line([tuple(q) for q in line], fill=255, width=9 * k, joint="curve")
        for q in (line[0], line[-1]):
            d.ellipse([*(q - 4.5 * k), *(q + 4.5 * k)], fill=255)
    return layer.resize(im.size, Image.LANCZOS)


ring = rings()
im.paste((2, 10, 24, 255), mask=ring.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(5)).point(lambda a: int(a * 0.8)))
im.paste((90, 236, 255, 255), mask=ring)

place(word("ARMOUR", 870, 180), 80, 250, (244, 236, 214, 255))
place(word("WHERE?", 740, 176), 80, 446, (255, 192, 36, 255))
im.convert("RGB").save(T / "thumb_test.png")

files = [str(V / "deliver" / "cover.png"), str(T / "thumb_test.png")] + [
    str(V.parent / n / "deliver" / "cover.png") for n in ("airplane-lift", "newton-moon", "perlin-minecraft", "honest-map", "ocean-waves")]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
