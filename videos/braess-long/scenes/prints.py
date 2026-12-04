"""The B05.3 prints (the 1968 paper's English title page and Braess's photo), shared with S06 so its
first frame matches S05's last. Copied from s05_close.py (kept there so S05's approved render stays put)."""

from pathlib import Path

import manimgx as m
import numpy as np

import paper as PP


def title_print():
    """Braess 1968's title page, set as type on a print (our own setting; no scan is used)."""
    W, H = 7.6, 4.7
    card = m.RoundedRectangle(width=W, height=H, corner_radius=0.06).set_fill("#FFFFFF", 1).set_stroke("#D8D2C4", 1.5)
    page = m.Rectangle(width=W - 0.36, height=H - 0.36).set_fill("#FBF8F0", 1).set_stroke(width=0)
    shadow = m.RoundedRectangle(width=W, height=H, corner_radius=0.06).set_fill("#000000", 0.16).set_stroke(width=0).shift([0.1, -0.12, 0])
    journal = PP.T("1968 · vol. 12 · pp. 258–268 · English translation", "#6A6458", 20, bold=False)
    t1 = PP.T("On a", "#222222", 40)
    t2 = PP.T("Paradox", "#222222", 40)
    t3 = PP.T("of Traffic Planning", "#222222", 40)
    line1 = m.VGroup(t1, t2).arrange(m.RIGHT, buff=0.22)
    title = m.VGroup(line1, t3).arrange(m.DOWN, buff=0.16)
    by = PP.T("by D. Braess, Münster", "#3A3630", 26, bold=False)
    body = m.VGroup(*[m.Line([-3.0, 0, 0], [3.0 - 0.6 * (i % 3), 0, 0]).set_stroke("#C9C2B2", 3) for i in range(6)]).arrange(m.DOWN, buff=0.16)
    col = m.VGroup(journal, title, by, body).arrange(m.DOWN, buff=0.32)
    col.move_to(page.get_center())
    return m.VGroup(shadow, card, page, col), t2, title


def face_card():
    """Braess's photo as a print: a white-bordered portrait (Oberwolfach 2005, R. Schmid / MFO,
    CC BY-SA 2.0 de; assets/media/CREDITS.md)."""
    from PIL import Image
    src = Path(__file__).resolve().parent.parent / "assets" / "media" / "braess_oberwolfach_2005.jpg"
    im = Image.open(src).convert("RGBA").crop((190, 40, 650, 597))
    img = m.ImageMobject(np.asarray(im, dtype=np.uint8).copy())
    img.scale_to_fit_width(4.0 * 460 / 557)
    # images draw under vector shapes here, so the white border is a frame (a thick stroke), not a fill
    w0, h0 = img.width, 4.0
    shadow = m.Rectangle(width=w0 + 0.34, height=h0 + 0.34).set_fill(opacity=0).set_stroke("#000000", 14, opacity=0.14).shift([0.1, -0.12, 0])
    card = m.Rectangle(width=w0 + 0.17, height=h0 + 0.17).set_fill(opacity=0).set_stroke("#FFFFFF", 16)
    return m.VGroup(shadow, card), img


