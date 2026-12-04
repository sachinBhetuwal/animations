"""0 · Word pop: up to 3 big words spring up; the spoken word turns gold, grows and lifts."""
from common import *
CH = chunked(3, 16)

def draw(frame, t):
    if not (hit := current(CH, t)): return
    c, start = hit
    adv = [font.getlength(w[0]) for w in c]; gap = SIZE * 0.42
    total = sum(adv) + gap * (len(c) - 1); fit = min(1, MAXW / (total * 1.1))
    pop = 0.55 + 0.45 * back((t - start) / 0.22); a = min(1, (t - start) / 0.08)
    x = -total / 2
    for k, w in enumerate(c):
        on = w[1] <= t and (k == len(c) - 1 or t < c[k + 1][1])
        bump = 1 + 0.14 * back((t - w[1]) / 0.18) if on else 1
        paste(frame, sprite(w[0], GOLD if on else WHITE), CX + (x + adv[k] / 2) * fit * pop,
              CY - (10 * fit if on else 0) + (1 - min(1, pop)) * 60, fit * pop * bump, a)
        x += adv[k] + gap

if __name__ == "__main__": render(draw, "0_word_pop")
