"""F · Glass pop: boxed pop, smaller, on a see-through dark box, key words in gold."""
from functools import lru_cache
from common import *
CH = json.loads((SRC / "chunks_boxed.json").read_text())
TEXT = load_font(54, 600)
PAD_X, PAD_TOP, PAD_BOTTOM = 30, 23, 17     # space above the tall letters / below the descenders
RADIUS, BOX_ALPHA = 20, 128            # 0 = invisible, 255 = solid black
KEY = {"same", "newton", "sixty", "3,600", "weaker", "second", "five", "metres", "minute", "predicted", "law", "moon", "apple", "apple's"}
POP_FROM, POP_TIME, OVERSHOOT = 0.72, 0.24, 2.2

@lru_cache(maxsize=None)
def box(text):
    asc = -TEXT.getbbox("Hbdhl", anchor="ls")[1]
    desc = TEXT.getbbox("gpqy", anchor="ls")[3]
    w = round(TEXT.getlength(text)) + 2 * PAD_X
    h = PAD_TOP + asc + desc + PAD_BOTTOM
    k = 3                                     # supersample for smooth corners
    im = Image.new("RGBA", (w * k, h * k))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * k - 1, h * k - 1], RADIUS * k, fill=(0, 0, 0, BOX_ALPHA))
    im = im.resize((w, h), Image.LANCZOS)
    d, before = ImageDraw.Draw(im), ""
    for word in text.split():
        key = re.sub(r"[^\w,']", "", word.lower()).strip(",") in KEY
        d.text((PAD_X + TEXT.getlength(before), PAD_TOP + asc), word, font=TEXT, anchor="ls", fill=GOLD if key else WHITE)
        before += word + " "
    return im

def draw(frame, t):
    if not (hit := current(CH, t, hold=0.6)): return
    c, start = hit
    im = box(" ".join(w[0] for w in c))
    z = POP_FROM + (1 - POP_FROM) * back((t - start) / POP_TIME, OVERSHOOT)
    paste(frame, im, CX, CY, min(1, MAXW / im.width) * z, min(1, (t - start) / 0.08))

if __name__ == "__main__": render(draw, "F_glass_pop")
