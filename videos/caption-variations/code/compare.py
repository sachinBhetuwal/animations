"""All styles side by side (4 x 2), one audio track."""
from common import *
import word_pop, soft_pop, word_build, gliding_underline, karaoke_fade, boxed_pop, glass_pop

STYLES = [("0  word pop", word_pop), ("A  soft pop", soft_pop), ("B  word build", word_build),
          ("C  underline", gliding_underline), ("D  karaoke", karaoke_fade), ("E  boxed pop", boxed_pop), ("F  glass pop", glass_pop)]
CW, CH_ = 360, 640
tag = load_font(34, 700)
enc = writer(OUT / "compare.mp4", CW * 4, CH_ * 2)
for n, clean in enumerate(clean_frames()):
    grid = Image.new("RGBA", (CW * 4, CH_ * 2))
    for i, (name, mod) in enumerate(STYLES):
        f = clean.copy(); mod.draw(f, n / FPS)
        cell = f.resize((CW, CH_), Image.LANCZOS)
        ImageDraw.Draw(cell).text((CW // 2, 590), name, font=tag, anchor="mm", fill=(150, 200, 255), stroke_width=4, stroke_fill=(0, 0, 0))
        grid.paste(cell, (i % 4 * CW, i // 4 * CH_))
    d = ImageDraw.Draw(grid)
    for x in (CW, 2 * CW, 3 * CW): d.line([(x, 0), (x, 2 * CH_)], fill=(90, 90, 90, 255), width=3)
    d.line([(0, CH_), (4 * CW, CH_)], fill=(90, 90, 90, 255), width=3)
    enc.stdin.write(grid.tobytes())
enc.stdin.close(); enc.wait()
