"""Side-by-side contact sheet of the hero stills (Gate C): board/hero_sheet.png.

    python videos/honest-map/board/sheet.py
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
NAMES = ["hero_s01", "hero_s02", "hero_s03", "hero_s04", "hero_s05", "hero_s06", "hero_s07", "lookdev"]


def main(out=HERE / "hero_sheet.png", w=360, cols=4):
    ims = [(n, Image.open(HERE / f"{n}.png").convert("RGB")) for n in NAMES if (HERE / f"{n}.png").exists()]
    h = int(w * 1920 / 1080)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w + (cols + 1) * 12, rows * (h + 40) + 12), (12, 14, 20))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("arial.ttf", 22)
    except OSError:
        font = ImageFont.load_default()
    for k, (n, im) in enumerate(ims):
        x, y = 12 + (k % cols) * (w + 12), 12 + (k // cols) * (h + 40)
        sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y + 30))
        d.text((x, y + 2), n, fill=(230, 230, 230), font=font)
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
