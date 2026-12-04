"""PLANNER medium (user, 2026-11-29: "we can also use the image you made for planning in the video"):
the city planner's drawing, in the flat style of board/layout_sketches, drawn from world/toy.py's
geometry and at the paper map's scale. B03.1: the shortcut appears on the plan as a proposal
(dashed gold outline, NEW LINK), before it is built in 3D.

    python board/planner.py   -> planner_b031.png, planner_b081.png
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "world"), str(HERE.parent)]

import glob

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import toy

KS, W, H = 3, 1280, 720
K = 8.0 / (2 * 50.0 * np.tan(np.radians(13.5)))  # scene units per world unit (paper map, top-down)
PX = H / 8.0 * K  # pixels per world unit
FONT = glob.glob("/home/sachin/.local/share/uv/tools/manimgx/lib/python3.14/site-packages/manimgx_fonts/NotoSans*wght*.ttf")[0]


def font(size, w=700):
    f = ImageFont.truetype(FONT, size * KS)
    f.set_variation_by_axes([w])
    return f


def Q(x, y, at=(0.0, 0.0), k=1.0):
    return ((W / 2 + (x * k + at[0]) * PX) * KS, (H / 2 - (y * k + at[1]) * PX) * KS)


def line(d, pts, width, fill, at=(0, 0), k=1.0, dash=None):
    q = [Q(*p, at, k) for p in pts]
    if not dash:
        r = width * PX * k * KS / 2
        d.line(q, fill=fill, width=int(2 * r), joint="curve")
        for c in q[::2]:  # stamp discs so thick curves have no seams
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=fill)
        return
    p = np.asarray(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    t = 0.0
    while t < s[-1]:
        idx = np.where((s >= t) & (s <= t + dash))[0]
        if len(idx) > 1:
            d.line([Q(*p[i], at, k) for i in idx], fill=fill, width=int(width * PX * k * KS))
        t += 2 * dash


def plan(d, at=(0.0, 0.0), k=1.0, shortcut="proposed", extra_road=None):
    hb = toy.P / 2 - toy.HALF["minor"] - 0.12
    rng = np.random.default_rng(3)
    for cx in np.arange(-35, 36, toy.P):
        for cy in np.arange(-23, 24, toy.P):
            if toy.in_plaza(cx, cy):
                continue
            fill = (214, 208, 196)
            if cx < -8:
                fill = (196, 214, 170)
            elif 8 < cx < 21 and abs(cy) < 10:
                fill = (190, 204, 218)
            d.rectangle([*Q(cx - hb, cy + hb, at, k), *Q(cx + hb, cy - hb, at, k)], fill=fill, outline=(150, 145, 135), width=KS)
            if cx < -8:  # houses as little red roofs
                for dx in (-hb / 2, hb / 2):
                    for dy in (-hb / 2, hb / 2):
                        d.rectangle([*Q(cx + dx - 0.2, cy + dy + 0.16, at, k), *Q(cx + dx + 0.2, cy + dy - 0.16, at, k)],
                                    fill=(201, 95, 74), outline=(120, 60, 45), width=KS)
            elif not (8 < cx < 21 and abs(cy) < 10) and rng.random() < 0.7:
                d.rectangle([*Q(cx - hb * 0.8, cy + hb * 0.8, at, k), *Q(cx + hb * 0.8, cy - hb * 0.8, at, k)],
                            fill=(226, 214, 192), outline=(140, 125, 105), width=KS)
            else:
                d.rectangle([*Q(cx - hb * 0.7, cy + hb * 0.7, at, k), *Q(cx + hb * 0.7, cy - hb * 0.7, at, k)],
                            fill=(160, 184, 206), outline=(90, 110, 130), width=KS)
    px0, px1, py0, py1 = toy.PLAZA
    d.rectangle([*Q(px0 + 0.2, py1 - 0.2, at, k), *Q(px1 - 0.2, py0 + 0.2, at, k)], fill=(232, 214, 186), outline=(150, 130, 100), width=KS)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = Q(sx * 1.0, sy * 1.0, at, k)
            r = 0.45 * PX * k * KS
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(120, 170, 90))
    for n in ("express_top", "express_bot"):
        line(d, toy.ROADS[n].p, 1.9, (92, 96, 104), at, k)
        line(d, toy.ROADS[n].p, 0.07, (242, 193, 78), at, k, dash=0.4)
    for n in ("narrow_top", "narrow_bot"):
        line(d, toy.ROADS[n].p, 0.64, (140, 136, 131), at, k)
    for node in (toy.H, toy.A, toy.B, toy.W):
        c, r = Q(*node, at, k), toy.JUNCTION_R * PX * k * KS
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=(92, 96, 104))
    sc = toy.ROADS["shortcut"].p
    if shortcut == "proposed":  # pale gold fill + dashed outline: a road that does not exist yet
        line(d, sc, 1.24, (250, 226, 160), at, k)
        for off in (-0.62, 0.62):
            line(d, toy._offset(sc, off), 0.07, (214, 150, 20), at, k, dash=0.22)
    elif shortcut == "built":
        line(d, sc, 1.24, (58, 62, 70), at, k)
    if extra_road is not None:
        p = toy._fillet(extra_road, 1.2)
        line(d, p, 0.9, (250, 226, 160), at, k)
        for off in (-0.45, 0.45):
            line(d, toy._offset(p, off), 0.09, (214, 150, 20), at, k, dash=0.25)


def sheet():
    im = Image.new("RGB", (W * KS, H * KS), (238, 236, 228))
    d = ImageDraw.Draw(im)
    for x in range(0, W * KS, 40 * KS):  # faint drafting grid
        d.line([(x, 0), (x, H * KS)], fill=(226, 228, 224), width=KS)
    for y in range(0, H * KS, 40 * KS):
        d.line([(0, y), (W * KS, y)], fill=(226, 228, 224), width=KS)
    return im, d


def title_block(d, lines):
    x0, y0, x1, y1 = (W - 420) * KS, (H - 140) * KS, (W - 24) * KS, (H - 20) * KS
    d.rectangle([x0, y0, x1, y1], fill=(250, 249, 244), outline=(60, 60, 60), width=2 * KS)
    d.line([(x0, y0 + 34 * KS), (x1, y0 + 34 * KS)], fill=(60, 60, 60), width=KS)
    d.text((x0 + 14 * KS, y0 + 7 * KS), lines[0], font=font(18), fill=(40, 40, 40))
    for i, t in enumerate(lines[1:]):
        d.text((x0 + 14 * KS, y0 + (44 + 22 * i) * KS), t, font=font(15, 500), fill=(70, 70, 70))


def north(d):
    cx, cy = 60 * KS, 70 * KS
    d.polygon([(cx, cy - 30 * KS), (cx - 12 * KS, cy + 10 * KS), (cx, cy + 2 * KS)], fill=(40, 40, 40))
    d.polygon([(cx, cy - 30 * KS), (cx + 12 * KS, cy + 10 * KS), (cx, cy + 2 * KS)], fill=(160, 160, 160))
    d.text((cx, cy + 24 * KS), "N", font=font(16), fill=(40, 40, 40), anchor="mm")


def b031():
    im, d = sheet()
    plan(d, shortcut="proposed")
    a, b = Q(*toy.A), Q(*toy.B)
    mid = ((a[0] + b[0]) / 2 + 70 * KS, (a[1] + b[1]) / 2 - 10 * KS)
    d.text(mid, "NEW LINK", font=font(20), fill=(176, 110, 10), anchor="lm")
    north(d)
    title_block(d, ["CITY ROADS · PLAN 12", "Proposed: new link between the two", "narrow streets, across the plaza", "Status: approved for construction"])
    im.resize((W, H), Image.LANCZOS).save(HERE / "planner_b031.png")


def b081():
    """B08.1: two plans side by side. Left: a new road that is a separate third way, round the top
    of everything (it crosses nothing and shares no narrow street): it helps. Right: the shortcut
    linking the two narrow streets: it hurts."""
    third = [(-14.0, 2.0), (-14.0, 10.5), (16.5, 10.5), (16.5, -2.0), (14.0, -2.0)]
    panels = []
    for kw in (dict(shortcut=None, extra_road=third), dict(shortcut="proposed")):
        im, d = sheet()
        plan(d, **kw)
        x0, y0 = Q(-18.5, 12.0)
        x1, y1 = Q(19.5, -10.5)
        panels.append(im.crop((int(x0), int(y0), int(x1), int(y1))))
    out, d = sheet()
    pw = (W - 60) // 2
    for i, (pnl, t) in enumerate(zip(panels, ("A third way of its own", "A link between the narrow streets"))):
        ph = int(pw * pnl.height / pnl.width)
        x, y = (20 + i * (pw + 20)) * KS, (H - ph) // 2 * KS + 20 * KS
        out.paste(pnl.resize((pw * KS, ph * KS), Image.LANCZOS), (x, y))
        d.rectangle([x, y, x + pw * KS, y + ph * KS], outline=(60, 60, 60), width=2 * KS)
        d.text((x + pw * KS / 2, y - 26 * KS), t, font=font(22), fill=(40, 40, 40), anchor="mm")
    out.resize((W, H), Image.LANCZOS).save(HERE / "planner_b081.png")


if __name__ == "__main__":
    b031()
    b081()
    print("ok")
