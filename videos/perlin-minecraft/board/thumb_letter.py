"""Blocky lettering and grade for the poster: build/thumb/plate_j.png -> thumb_test.png + grid.png."""
import glob
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
im = ImageEnhance.Color(ImageEnhance.Contrast(Image.open(T / "plate_j.png")).enhance(1.06)).enhance(1.1).convert("RGB")

# snow: lift the pale, unsaturated pixels to a clean bright white (sky and grass are saturated)
a = np.asarray(im, float)
hi, lo = a.max(2), a.min(2)
w = np.clip((hi - 125) / 40, 0, 1) * np.clip((0.24 - (hi - lo) / np.maximum(hi, 1)) / 0.08, 0, 1)
white = 255 - (255 - a) * 0.42
white[..., 0] *= 0.975
im = Image.fromarray(np.clip(a + w[..., None] * (white - a), 0, 255).astype(np.uint8)).convert("RGBA")

FONT = {  # 5 x 7 block letters
    "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "S": ".#### #.... #.... .###. ....# ....# ####.",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "N": "##..# ##..# ###.# #.#.# #.### #..## #..##",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "I": "### .#. .#. .#. .#. .#. ###",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "?": ".###. #...# ....# ...#. ..#.. ..... ..#..",
    "!": "## ## ## ## ## .. ##",
}


def word(text, cell, y, top, side):
    glyphs = [FONT[c].split() for c in text]
    cols = sum(len(g[0]) for g in glyphs) + len(glyphs) - 1
    x = (im.width - cols * cell) // 2
    px = []
    for g in glyphs:
        px += [(x + i * cell, y + j * cell, j) for j, row in enumerate(g) for i, c in enumerate(row) if c == "#"]
        x += (len(g[0]) + 1) * cell
    depth = round(cell * 0.62)
    body = Image.new("L", im.size)
    d = ImageDraw.Draw(body)
    for a, b, _ in px:
        for k in range(depth + 1):
            d.rectangle([a + k // 2, b + k, a + k // 2 + cell - 1, b + k + cell - 1], fill=255)
    edge = body.filter(ImageFilter.MaxFilter(15))
    shadow = edge.transform(im.size, Image.AFFINE, (1, 0, -8, 0, 1, -18)).filter(ImageFilter.GaussianBlur(14))
    im.paste((2, 14, 45, 255), mask=shadow.point(lambda v: int(v * 0.6)))
    im.paste((14, 16, 34, 255), mask=edge)  # dark outline round the whole block letter
    d = ImageDraw.Draw(im)
    for k in range(depth, 0, -1):  # extruded sides
        c = tuple(int(v * (1.0 - 0.45 * k / depth)) for v in side)
        for a, b, _ in px:
            d.rectangle([a + k // 2, b + k, a + k // 2 + cell - 1, b + k + cell - 1], fill=c)
    rng = np.random.default_rng(3)
    for a, b, j in px:  # front faces: one tone per block, like the terrain
        f = (1.04 - 0.022 * j) * rng.uniform(0.95, 1.03)
        c = tuple(min(255, int(v * f)) for v in top)
        d.rectangle([a, b, a + cell - 1, b + cell - 1], fill=c)
        light = tuple(min(255, int(v * 0.5 + 128)) for v in c)
        d.rectangle([a, b, a + cell - 1, b + 3], fill=light)
        d.rectangle([a, b, a + 2, b + cell - 1], fill=light)


word("JUST", 27, 262, (255, 255, 255), (150, 166, 200))
word("NOISE?!", 27, 505, (255, 204, 28), (214, 112, 8))
im.convert("RGB").save(T / "thumb_test.png")

# phone-card size, beside the current covers (old first, then new)
files = [str(V / "deliver" / "cover.png"), str(T / "thumb_test.png"),
         str(V.parent / "airplane-lift" / "build" / "thumb" / "thumb_test.png")] + sorted(
    p for p in glob.glob(str(V.parent / "*" / "deliver" / "cover.png")) if "perlin" not in p)[:5]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
