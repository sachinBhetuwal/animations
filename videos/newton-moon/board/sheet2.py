"""hero2_sheet.png: the six round-2+ hero stills as a 3 x 2 contact sheet (Gate C)."""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
names = ("hero2_s01.png", "hero2_s02.png", "hero2_s03_fire.png", "hero2_s03.png", "hero2_s04.png", "hero2_s05.png")
W, H, G = 360, 640, 10
sheet = Image.new("RGB", (3 * W + 4 * G, 2 * H + 3 * G), (20, 20, 24))
for i, n in enumerate(names):
    im = Image.open(HERE / n).convert("RGB").resize((W, H), Image.LANCZOS)
    sheet.paste(im, (G + (i % 3) * (W + G), G + (i // 3) * (H + G)))
sheet.save(HERE / "hero2_sheet.png")
print(HERE / "hero2_sheet.png")
