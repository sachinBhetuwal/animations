"""Notebook captions (this video only): words inked straight onto the page as they are spoken,
key words swiped with a yellow highlighter. On dark pages the ink turns to chalk.
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.ndimage import gaussian_filter1d

from ink import FONT, INK, PAPER, WD

SIZE, MAX_W, LINE_H, TOP = 70, 820, 102, 1352
CHALK = (244, 247, 255)
MARKER = (255, 212, 52)


def _font():
    return ImageFont.truetype(FONT, SIZE)


def _layout(tokens):
    """Centred lines: a list of (x, y) for each token."""
    f = _font()
    gap = f.getlength(" ") * 1.05
    lines, cur, width = [], [], 0.0
    for i, tok in enumerate(tokens):
        w = f.getlength(tok)
        if cur and width + gap + w > MAX_W:
            lines.append((cur, width))
            cur, width = [], 0.0
        width += (gap if cur else 0) + w
        cur.append((i, w))
    lines.append((cur, width))
    pos = {}
    for row, (items, width) in enumerate(lines):
        x = (WD - width) / 2
        for i, w in items:
            pos[i] = (x, TOP + row * LINE_H, w)
            x += w + gap
    return pos


@lru_cache(None)
def _word(token, color, halo):
    """One word on its own layer, with a soft halo that lifts it off the grid."""
    f = _font()
    pad = 24
    w, h = int(f.getlength(token)) + 2 * pad, int(SIZE * 1.35) + 2 * pad
    glyph = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glyph).text((pad, pad + SIZE), token, font=f, fill=255, anchor="ls", stroke_width=1, stroke_fill=255)
    soft = glyph.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))
    out = Image.new("RGBA", (w, h), halo + (0,))
    out.putalpha(soft.point(lambda v: int(v * 0.85)))
    ink = Image.new("RGBA", (w, h), color + (0,))
    ink.putalpha(glyph)
    out.alpha_composite(ink)
    return out


@lru_cache(None)
def _swipe(width, seed):
    """A highlighter stroke: slanted ends, uneven edges, a darker second pass."""
    pad = 20
    w, h = int(width) + 2 * pad, 90
    g = np.random.default_rng(seed)
    xs = np.linspace(4, w - 4, 40)
    wob = lambda: gaussian_filter1d(g.normal(size=40), 3) * 7
    top = np.stack([xs + 5, 16 + wob() - (xs - w / 2) * 0.012], 1)
    bot = np.stack([xs - 7, 68 + wob() - (xs - w / 2) * 0.012], 1)
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)
    d.polygon([tuple(p) for p in np.vstack([top, bot[::-1]])], fill=225)
    d.line([tuple(p) for p in (top + (0, 30))], fill=255, width=16)
    out = Image.new("RGBA", (w, h), MARKER + (0,))
    out.putalpha(im.filter(ImageFilter.GaussianBlur(1.2)))
    return out


def draw(im, t, chunks):
    """chunks: (start, stop, [(token, spoken_at, is_key), ...]); draws onto the RGBA page."""
    for start, stop, words in chunks:
        if not start <= t < stop:
            continue
        pos = _layout([w[0] for w in words])
        under = np.asarray(im.crop((140, TOP - 10, WD - 140, TOP + 2 * LINE_H)).convert("L"))
        dark = under.mean() < 140
        for i, (token, at, key) in enumerate(words):
            u = float(np.clip((t - at + 0.04) / 0.14, 0, 1))
            if u <= 0:
                continue
            x, y, w = pos[i]
            if key:
                k = float(np.clip((t - at) / 0.22, 0, 1))
                mark = _swipe(w, 7 + i)
                cut = int(mark.width * (1 - (1 - k) ** 2))
                if cut > 4:
                    im.alpha_composite(mark.crop((0, 0, cut, mark.height)), (int(x) - 20, int(y) + 6))
                art = _strip_halo(token)
            else:
                art = _word(token, CHALK, (14, 20, 52)) if dark else _word(token, INK, PAPER)
            # written on from the left, settling into place
            cut = max(int(art.width * u), 1)
            im.alpha_composite(art.crop((0, 0, cut, art.height)), (int(x) - 24, int(y) - 24 + int(10 * (1 - u))))


@lru_cache(None)
def _strip_halo(token):
    """Key words sit on the marker: ink only."""
    f = _font()
    pad = 24
    w, h = int(f.getlength(token)) + 2 * pad, int(SIZE * 1.35) + 2 * pad
    glyph = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glyph).text((pad, pad + SIZE), token, font=f, fill=255, anchor="ls", stroke_width=1, stroke_fill=255)
    out = Image.new("RGBA", (w, h), INK + (0,))
    out.putalpha(glyph)
    return out
