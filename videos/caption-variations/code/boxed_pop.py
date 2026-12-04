"""E · Boxed pop: the original boxed captions (same line breaks), roomier padding,
and the whole box pops in as one piece."""
from functools import lru_cache
from common import *
CH = json.loads((SRC / "chunks_boxed.json").read_text())
TEXT = load_font(64, 600)
PAD_X, PAD_TOP, PAD_BOTTOM = 36, 28, 20     # space above the tall letters / below the descenders
RADIUS, BOX_ALPHA = 24, 205
POP_FROM, POP_TIME, OVERSHOOT = 0.72, 0.24, 2.2

@lru_cache(maxsize=None)
def box(text):
    asc = -TEXT.getbbox("Hbdhl", anchor="ls")[1]
    desc = TEXT.getbbox("gpqy", anchor="ls")[3]
    w = round(TEXT.getlength(text)) + 2 * PAD_X
    h = PAD_TOP + asc + desc + PAD_BOTTOM
    k = 3                                     # supersample for smooth corners
    im = Image.new("RGBA", (w * k, h * k))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * k - 1, h * k - 1], RADIUS * k, fill=(34, 40, 56, BOX_ALPHA))
    im = im.resize((w, h), Image.LANCZOS)
    ImageDraw.Draw(im).text((PAD_X, PAD_TOP + asc), text, font=TEXT, anchor="ls", fill=WHITE)
    return im

def draw(frame, t):
    if not (hit := current(CH, t, hold=0.6)): return
    c, start = hit
    im = box(" ".join(w[0] for w in c))
    z = POP_FROM + (1 - POP_FROM) * back((t - start) / POP_TIME, OVERSHOOT)
    paste(frame, im, CX, CY, min(1, MAXW / im.width) * z, min(1, (t - start) / 0.08))

if __name__ == "__main__": render(draw, "E_boxed_pop")
