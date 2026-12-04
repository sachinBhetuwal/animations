"""hero_sheet.png: the five hero stills side by side (Gate C)."""

from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
files = [HERE / f for f in ("hero_s01.png", "hero_s02.png", "hero_s03_fire.png", "hero_s03.png", "hero_s04.png", "hero_s05.png")]
ims = [Image.open(f).convert("RGB").resize((540, 960), Image.LANCZOS) for f in files]
sheet = Image.new("RGB", (540 * len(ims) + 20 * (len(ims) - 1), 960), (14, 16, 22))
for i, im in enumerate(ims):
    sheet.paste(im, (i * 560, 0))
sheet.save(HERE / "hero_sheet.png")
print(HERE / "hero_sheet.png")
