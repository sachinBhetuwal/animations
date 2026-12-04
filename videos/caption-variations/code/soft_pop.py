"""A · Soft pop: 3 words spring in gently; the spoken word turns gold."""
from common import *
CH = chunked(3, 16)

def draw(frame, t):
    if not (hit := current(CH, t)): return
    c, start = hit
    adv = [font.getlength(w[0]) for w in c]; gap = SIZE * 0.4
    total = sum(adv) + gap * (len(c) - 1); fit = min(1, MAXW / (total * 1.06))
    z = 0.84 + 0.16 * back((t - start) / 0.22, 1.7); a = min(1, (t - start) / 0.08)
    spoken = max([k for k, w in enumerate(c) if w[1] <= t], default=-1)
    x = -total / 2
    for k, w in enumerate(c):
        paste(frame, sprite(w[0], GOLD if k == spoken else WHITE), CX + (x + adv[k] / 2) * fit * z, CY, fit * z, a)
        x += adv[k] + gap

if __name__ == "__main__": render(draw, "A_soft_pop")
