"""Contact sheet: python board/sheet.py out.png a.png b.png ... (labels = file stems)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

out, files = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert("RGB") for f in files]
w = 360
h = int(ims[0].height * w / ims[0].width)
cols = min(len(ims), 6)
rows = (len(ims) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 24)), "#111")
d = ImageDraw.Draw(sheet)
for i, (f, im) in enumerate(zip(files, ims)):
    x, y = (i % cols) * w, (i // cols) * (h + 24)
    sheet.paste(im.resize((w, h)), (x, y + 24))
    d.text((x + 6, y + 5), Path(f).stem, fill="#ddd")
sheet.save(out)
print(out)
