"""Burned-in, word-synced captions.

Two styles (kit.look.CaptionStyle): "pop" (1–3 big words, the spoken word highlighted) and
"boxed" (streaming/YouTube-CC style: a phrase per line on a translucent box). A chunk shows
from its first word's start. Drawn in ManimGX, pinned to the frame, inside layout.CAPTION."""

from __future__ import annotations

import re

from kit import layout
from kit.look import CaptionStyle

_NO_DESCENDER = set("aceimnorsuvwxzACEFHIKLMNORSTUVWXZ0123456789")


def _text(ws) -> str:
    return " ".join(w.text for w in ws)


def _clauses(words, style: CaptionStyle) -> list[list]:
    """Split at sentence ends, and at commas once the clause isn't tiny."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        end = re.search(r"[.!?;:]$", w.text) is not None
        comma = style.break_at_comma and w.text.endswith(",") and len(_text(cur)) >= 14
        if end or comma:
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def _balanced(clause: list, style: CaptionStyle) -> list[list]:
    """The fewest lines within max_chars/max_words, split where the line lengths are most
    even (no one-word orphans such as "cuts." or "can?"): exhaustive over break points,
    which is cheap for a clause of a dozen words."""
    import itertools
    import math

    n_words = len(clause)
    n = max(math.ceil(len(_text(clause)) / style.max_chars), math.ceil(n_words / style.max_words), 1)
    while n <= n_words:
        best, best_cost = None, None
        for cuts in itertools.combinations(range(1, n_words), n - 1):
            lines = [clause[a:b] for a, b in zip((0, *cuts), (*cuts, n_words))]
            lens = [len(_text(ln)) for ln in lines]
            if max(lens) > style.max_chars or max(len(ln) for ln in lines) > style.max_words:
                continue
            cost = max(lens) - min(lens)
            if best_cost is None or cost < best_cost:
                best, best_cost = lines, cost
        if best:
            return best
        n += 1
    return [[w] for w in clause]


def chunks(words, style: CaptionStyle) -> list[list]:
    """Group timed words (objects with .text) into caption chunks. Boxed style: clauses, each
    split into balanced lines. Pop style: short greedy chunks of ≤ max_words."""
    if style.box:
        return [ln for cl in _clauses(words, style) for ln in _balanced(cl, style)]
    out, cur = [], []
    for w in words:
        if cur and len(_text(cur + [w])) > style.max_chars:
            out.append(cur)
            cur = []
        cur.append(w)
        if len(cur) >= style.max_words or re.search(r"[.,!?;:]$", w.text):
            out.append(cur)
            cur = []
    return out + ([cur] if cur else [])


def chunk_mobject(tokens: list[str], active: int | None, style: CaptionStyle):
    """One caption chunk, placed in CAPTION: a Text (word `active` highlighted when the style
    highlights), on a box for the boxed style."""
    import manimgx as m

    px = layout.UNIT
    # one Text keeps a true shared baseline (per-word Texts aligned by their boxes do not:
    # "up" and "why" ride high); it has one glyph per non-space character, so word k is a
    # slice of its glyphs
    line = m.Text(" ".join(tokens), font=style.font, weight=getattr(m, style.weight),
                  font_size=style.size, color=style.color)
    if style.stroke_px:
        line.set_stroke(style.stroke, width=style.stroke_px, background=True)
    if active is not None and style.active:
        a = sum(len(t) for t in tokens[:active])
        line[a : a + len(tokens[active])].set_fill(style.active)
    if not style.box:
        layout.place(line, "CAPTION")
        return line
    # boxed: a fixed-height box (same for every line, so it never jumps), text on a baseline.
    # font_size is not pixels: metrics come from a probe ("H" sits on the baseline, "g" and
    # "H" give the full line height).
    probe = m.Text("Hg", font=style.font, weight=getattr(m, style.weight), font_size=style.size)
    base_to_mid = probe.get_center()[1] - probe[0].get_bottom()[1]
    x0, y0, x1, y1 = layout.CAPTION.units
    k = min(1.0, (x1 - x0 - 2 * style.pad_x / px) / line.width)  # never wider than the band
    chars = "".join(tokens)
    flat = [i for i, c in enumerate(chars) if c in _NO_DESCENDER]
    baseline = line[flat[0]].get_bottom()[1] if flat else line.get_bottom()[1]
    h = k * probe.height + 2 * style.pad_y / px
    w = k * line.width + 2 * style.pad_x / px
    box = m.RoundedRectangle(corner_radius=style.corner / px, width=w, height=h, fill_color=style.box_color,
                             fill_opacity=style.box_opacity, stroke_width=0)
    centre = [(x0 + x1) / 2, (y0 + y1) / 2, 0]
    box.move_to(centre)
    line.shift([0, -baseline, 0]).scale(k, about_point=[line.get_center()[0], 0, 0])
    line.shift([centre[0] - line.get_center()[0], centre[1] - k * base_to_mid, 0])
    return m.VGroup(box, line)


def word_slices(tokens: list[str]) -> list[slice]:
    """Each token's glyph slice in the chunk's Text."""
    out, a = [], 0
    for t in tokens:
        out.append(slice(a, a + len(t)))
        a += len(t)
    return out
