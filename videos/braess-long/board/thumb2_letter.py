"""Lettering for round two (same road-sign face and red accent as thumb_letter.py):
  cover_split.png : the town before | after, torn on a diagonal; a white 65 over the flowing half,
                    a red 80 over the jammed half with the new road
  cover_snip.png  : giant scissors over the jammed new road, 'FASTER?' in red
and compare.png (all three at feed size, 320x180)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

from thumb_letter import put, word

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
RED, WHITE = (255, 92, 70), (255, 250, 240)


def load(name, color=1.15, contrast=1.08):
    im = Image.open(T / f"plate_{name}.png")
    return ImageEnhance.Color(ImageEnhance.Contrast(im).enhance(contrast)).enhance(color).convert("RGBA")


# ── split ──────────────────────────────────────────────────────────────────────────────────
a, b = load("split_a"), load("split_b")
W, H = a.size
yy, xx = np.mgrid[0:H, 0:W]
edge = W * 0.56 - (yy - H / 2) * 0.32  # the tear: a slanted line
mask = Image.fromarray(((xx > edge) * 255).astype(np.uint8), "L")
b_t = b.copy()
b_t.paste((150, 20, 10, 255), mask=Image.new("L", b.size, 60))  # a red cast on the jammed half
im = a.copy()
im.paste(b_t, mask=mask)
d = ImageDraw.Draw(im)
x0, x1 = W * 0.56 + H / 2 * 0.32, W * 0.56 - H / 2 * 0.32
d.line([(x0, 0), (x1, H)], fill=(255, 250, 240, 255), width=int(14 * W / 1920))
put(im, word("65", int(420 * W / 1920)), (int(150 * W / 1920), int(90 * W / 1920)), WHITE)
n80 = word("80", int(420 * W / 1920))
put(im, n80, (W - n80.width - int(110 * W / 1920), int(90 * W / 1920)), RED)
im.convert("RGB").save(T / "cover_split.png")

# ── snip ───────────────────────────────────────────────────────────────────────────────────
im = load("snip")
W, H = im.size
f = word("FASTER?", int(300 * W / 1920))
put(im, f, (W - f.width - int(70 * W / 1920), int(50 * W / 1920)), RED)
im.convert("RGB").save(T / "cover_snip.png")

# ── at feed size ───────────────────────────────────────────────────────────────────────────
row = Image.new("RGB", (3 * 330 + 10, 200), "white")
for i, n in enumerate(("thumb_test", "cover_split", "cover_snip")):
    row.paste(Image.open(T / f"{n}.png").convert("RGB").resize((320, 180), Image.LANCZOS), (10 + 330 * i, 10))
row.save(T / "compare.png")
print(T / "compare.png")
