"""B · Word build: each word appears as it is spoken; only key words are gold."""
from common import *
CH = chunked(3, 18)
BASE = 76 / SIZE
KEY = {"same", "newton", "sixty", "3,600", "second", "five", "metres", "minute", "predicted", "law", "moon", "apple"}

def draw(frame, t):
    if not (hit := current(CH, t)): return
    c, start = hit
    adv = [font.getlength(w[0]) * BASE for w in c]; gap = SIZE * 0.4 * BASE
    total = sum(adv) + gap * (len(c) - 1); fit = min(1, MAXW / (total * 1.06))
    x = -total / 2
    for k, w in enumerate(c):
        if w[1] <= t:
            z = 0.75 + 0.25 * back((t - w[1]) / 0.2, 1.8)
            key = re.sub(r"[^\w,]", "", w[0].lower()).strip(",") in KEY
            paste(frame, sprite(w[0], GOLD if key else WHITE), CX + (x + adv[k] / 2) * fit, CY,
                  BASE * fit * z, min(1, (t - w[1]) / 0.07))
        x += adv[k] + gap

if __name__ == "__main__": render(draw, "B_word_build")
