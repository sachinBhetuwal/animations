"""D · Karaoke fade: the phrase fades up; upcoming words are dim and brighten when spoken."""
from common import *
CH = chunked(4, 21)
BASE = 76 / SIZE

def draw(frame, t):
    if not (hit := current(CH, t)): return
    c, start = hit
    adv = [font.getlength(w[0]) * BASE for w in c]; gap = SIZE * 0.4 * BASE
    total = sum(adv) + gap * (len(c) - 1); fit = min(1, MAXW / (total * 1.06))
    dy = 28 * (1 - ease((t - start) / 0.22)); a = ease((t - start) / 0.18)
    x = -total / 2
    for k, w in enumerate(c):
        paste(frame, sprite(w[0], WHITE), CX + (x + adv[k] / 2) * fit, CY + dy, BASE * fit, a * (0.38 if w[1] > t else 1))
        x += adv[k] + gap

if __name__ == "__main__": render(draw, "D_karaoke_fade")
