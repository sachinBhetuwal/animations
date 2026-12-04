"""C · Gliding underline: the phrase slides up; a gold line glides under the spoken word."""
from common import *
CH = chunked(4, 22)
BASE = 76 / SIZE

def draw(frame, t):
    if not (hit := current(CH, t)): return
    c, start = hit
    adv = [font.getlength(w[0]) * BASE for w in c]; gap = SIZE * 0.4 * BASE
    total = sum(adv) + gap * (len(c) - 1); fit = min(1, MAXW / (total * 1.06))
    dy = 28 * (1 - ease((t - start) / 0.22)); a = ease((t - start) / 0.18)
    x, xs = -total / 2, []
    for k, w in enumerate(c):
        xs.append(x + adv[k] / 2); x += adv[k] + gap
        paste(frame, sprite(w[0], WHITE), CX + xs[k] * fit, CY + dy, BASE * fit, a)
    k = max([i for i, w in enumerate(c) if w[1] <= t], default=-1)
    if k >= 0:
        p = max(k - 1, 0); m = ease((t - c[k][1]) / 0.14)
        mid = (xs[p] + (xs[k] - xs[p]) * m) * fit; half = (adv[p] + (adv[k] - adv[p]) * m) * fit / 2
        y = CY + dy + SIZE * BASE * fit * 0.62
        ImageDraw.Draw(frame).rounded_rectangle([CX + mid - half, y, CX + mid + half, y + 10], 5, fill=GOLD + (int(255 * a),))

if __name__ == "__main__": render(draw, "C_gliding_underline")
