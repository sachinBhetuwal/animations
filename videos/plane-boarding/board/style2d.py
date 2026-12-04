"""Three 2D style options for one frame (the race, both clocks at 2:10), to pick a look before
any 2D stills. Same content in each: two cabin mock-ups, the sorted and the mixed line in the
centre gap, seated people, a stow, an aisle jam, the gate signs. Real sim state from race.py.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/style2d.py
Writes board/style_a.png, style_b.png, style_c.png and board/style_sheet.png.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import cabin as K
import race as RC
from look import LOOK

X = LOOK.extra
SS = 2                                  # supersampling
WF, HF = 1080, 1920
FONT = str(Path.home() / ".local/share/fonts/bahnschrift.ttf")
CLOCK = 130                             # 2:10 into both races
TICK = {"btf": round(CLOCK / 414 * RC.duration("btf")), "random": round(CLOCK / 284 * RC.duration("random"))}
GOLD, RED, INK = LOOK.q("stow"), LOOK.q("wait"), X["sign"]["ink"]
rng0 = np.random.default_rng(3)


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, size * SS)
    f.set_variation_by_name(weight)
    return f


def rgb(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(h, k):
    c = np.array(rgb(h)[:3], float)
    c = c * k if k < 1 else c + (255 - c) * (k - 1)
    return "#%02x%02x%02x" % tuple(np.clip(c, 0, 255).astype(int))


def state(method):
    """(seated seats, aisle [(pos, seat, stowing f or None, blocked)], waiting seats)."""
    sn = RC.run(method)[TICK[method]]
    aisle = []
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        stowing = (1 - left / max(total, 1)) if (i == seat[0] and left is not None) else None
        blocked = stowing is None and i < K.ROWS and sn.aisle[i + 1] is not None
        aisle.append((i, seat, stowing, blocked))
    return sn.seated, aisle, sn.waiting


def traits(seed):
    r = np.random.default_rng(seed * 7 + 1)
    return {"skin": X["skin"][r.integers(len(X["skin"]))], "hair": X["hair"][r.integers(len(X["hair"]))],
            "bag": X["bags"][r.integers(len(X["bags"]))], "legs": X["legs"][r.integers(len(X["legs"]))],
            "bald": r.random() < 0.12}


def sign_img(name, clock, w, ink=INK):
    """The gate sign face (same carrier as the 3D look): name on charcoal, amber clock panel."""
    W_, H_ = w * SS, int(w * 0.36) * SS
    im = Image.new("RGBA", (W_, H_), rgb(X["sign"]["face"]))
    d = ImageDraw.Draw(im)
    d.text((int(W_ * 0.05), int(H_ * 0.25)), name, font=font(int(w * 0.075)), fill=rgb(ink), anchor="lm")
    d.rectangle([int(W_ * 0.04), int(H_ * 0.45), int(W_ * 0.96), int(H_ * 0.92)], fill=(10, 10, 12, 255))
    glow = Image.new("RGBA", (W_, H_), (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((W_ // 2, int(H_ * 0.69)), clock, font=font(int(w * 0.13), "Bold SemiCondensed"),
                              fill=(255, 196, 60, 255), anchor="mm")
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(6 * SS)))
    im.alpha_composite(glow)
    return im


def finish(img):
    return img.resize((WF, HF), Image.LANCZOS).convert("RGB")


# ═══ A and C: top-down plan, 79 px per metre ═════════════════════════════════════════════
S = 79
CX = {"btf": 218, "random": 723}       # cabin centres (px), the gap 376..565 holds the lines
YF = 520                               # screen y of the cabin front wall (y = 6.3 m)


def P(cxp, x, y):
    return ((cxp + x * S) * SS, (YF + (K.Y_FRONT - y) * S) * SS)


def top_people(meth):
    """Every person's plan position: (x_px, y_px, seat, kind, extra)."""
    cxp = CX[meth]
    seated, aisle, waiting = state(meth)
    out = []
    for seat in seated:
        x, y, _ = K.seat_pos(*seat)
        out.append((*P(cxp, x, y + 0.05), seat, "sit", None))
    for i, seat, f, blocked in aisle:
        y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
        side = -1 if seat[1] in "ABC" else 1
        out.append((*P(cxp, side * 0.06 if f is not None else 0.0, y), seat, "stow" if f is not None else
                    ("jam" if blocked else "walk"), side))
    door = 1 if meth == "btf" else -1  # the inner wall's front door
    lane = (430 if meth == "btf" else 511) - cxp
    pts = [(door * 2.35, 5.65)]
    pts += [(lane / S, 5.65 - 0.62 * k) for k in range(1, 40)]
    for k, seat in enumerate(waiting[:len(pts)]):
        x, y = pts[k]
        if YF + (K.Y_FRONT - y) * S > HF + 40:
            break
        out.append((*P(cxp, x, y), seat, "queue", None))
    return out


def draw_person_top(d, x, y, seat, kind, side, paper=False, jit=None):
    """Seen from above: bag, shoulders in the zone shirt, head with hair."""
    t = traits(RC.seed_of(seat))
    sh = RC.shirt(seat)
    s = SS
    j = jit or (lambda pts: pts)
    if kind in ("walk", "jam", "queue"):
        bx, by = x + 15 * s, y - 4 * s
        d.rounded_rectangle([bx - 7 * s, by - 10 * s, bx + 7 * s, by + 10 * s], 3 * s, fill=t["bag"])
    if kind == "stow":  # bag held up over the bin, gold
        bx = x + side * 26 * s
        d.rounded_rectangle([bx - 12 * s, y - 9 * s, bx + 12 * s, y + 9 * s], 3 * s, fill=t["bag"], outline=GOLD,
                            width=3 * s)
        for dy in (-6, 6):
            d.line([(x + side * 9 * s, y + dy * s), (bx - side * 8 * s, y + dy * s)], fill=t["skin"], width=4 * s)
    w, h = (17, 9) if kind != "sit" else (15, 8)
    face = -1 if kind == "sit" else 1          # seated people face the front (up), the rest walk aft (down)
    for ax in (-1, 1):                         # arms: skin at the shoulder ends
        d.ellipse([x + ax * (w - 3) * s - 4 * s, y - 4 * s + face * 3 * s, x + ax * (w - 3) * s + 4 * s,
                   y + 4 * s + face * 3 * s], fill=t["skin"])
    d.rounded_rectangle([x - w * s, y - h * s, x + w * s, y + h * s], h * s, fill=sh)
    d.rounded_rectangle([x - w * s, y + (0 if face > 0 else -h) * s, x + w * s, y + (h if face > 0 else 0) * s],
                        h * s // 2, fill=shade(sh, 0.86))      # the shaded half of the shoulders
    hr = 9 * s
    hy = y + face * 2 * s
    d.ellipse([x - hr, hy - hr, x + hr, hy + hr], fill=t["skin"])
    if not t["bald"]:  # hair covers the back of the head; the face side shows skin
        d.chord([x - hr, hy - hr, x + hr, hy + hr], 180 if face > 0 else 0, 360 if face > 0 else 180, fill=t["hair"])
        d.ellipse([x - hr * 0.8, hy - hr * 0.8, x + hr * 0.8, hy + hr * 0.8], fill=t["hair"]) if kind == "sit" else None
    if kind == "jam":
        d.ellipse([x - 22 * s, y + 8 * s, x + 22 * s, y + 18 * s], outline=RED, width=3 * s)


def plan_scene(paper=False):
    rng = np.random.default_rng(5)
    pal = dict(apron="#B9AE9C", line="#E2B93B", shell="#F3EFE7", floor=X["carpet"], seat=X["seat"],
               cover=X["cover"], bin="#DCD7CD", wall="#CFC9BE", shadow=(40, 28, 16, 120))
    if paper:
        pal.update(apron="#C7A979", line="#F1D27A", shell="#F6EEDC", floor="#4A5168", seat="#34466B",
                   cover="#F2E9D6", bin="#E6DCC7", wall="#D8CDB6", shadow=(60, 38, 18, 150))
    img = Image.new("RGBA", (WF * SS, HF * SS), rgb(pal["apron"]))
    # apron texture and paint
    n = rng.normal(0, 1, (HF // 8, WF // 8)).astype(np.float32)
    tex = Image.fromarray(np.uint8(np.clip(128 + n * (10 if paper else 6), 0, 255))).resize((WF * SS, HF * SS),
                                                                                          Image.BICUBIC)
    ap = np.asarray(img, float)
    ap[..., :3] += (np.asarray(tex, float)[..., None] - 128) * 0.5
    img = Image.fromarray(np.uint8(np.clip(ap, 0, 255)))
    d = ImageDraw.Draw(img)
    for yy in range(0, HF, 230):  # expansion joints
        d.line([(0, (yy + 90) * SS), (WF * SS, (yy + 90) * SS)], fill=shade(pal["apron"], 0.9), width=2 * SS)
    for xx in (30, 1050):
        d.line([(xx * SS, 0), (xx * SS, HF * SS)], fill=pal["line"], width=6 * SS)

    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    off = (14 * SS, 18 * SS) if not paper else (9 * SS, 11 * SS)

    def jit(pts, a=1.6):
        return [(px + rng.normal(0, a * SS), py + rng.normal(0, a * SS)) for px, py in pts] if paper else pts

    def body(meth):
        cxp = CX[meth]
        top, bot = P(cxp, 0, K.Y_FRONT)[1], P(cxp, 0, K.Y_BACK)[1]
        l, r = (cxp - 2.0 * S) * SS, (cxp + 2.0 * S) * SS
        # nose cone + tube outline (a mock-up: the roof is off)
        nose = [(l, top)] + [(cxp * SS + 2.0 * S * SS * np.sin(a), top - 2.2 * S * SS * np.cos(a) ** 0.8)
                             for a in np.linspace(-np.pi / 2, np.pi / 2, 30)] + [(r, top)]
        tail = [(r, bot)] + [(cxp * SS + 2.0 * S * SS * np.sin(a), bot + 1.5 * S * SS * np.cos(a))
                             for a in np.linspace(np.pi / 2, -np.pi / 2, 30)] + [(l, bot)]
        outline = jit(nose + tail, 1.2)
        sd.polygon([(x + off[0], y + off[1]) for x, y in outline], fill=pal["shadow"])
        return outline, l, r, top, bot

    bodies = {m_: body(m_) for m_ in CX}
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10 * SS if not paper else 4 * SS)))
    d = ImageDraw.Draw(img)
    for meth, (outline, l, r, top, bot) in bodies.items():
        cxp = CX[meth]
        d.polygon(outline, fill=pal["shell"], outline=shade(pal["shell"], 0.75))
        wall = 0.14 * S * SS
        d.rectangle([l + wall, top - 0.2 * S * SS, r - wall, bot + 0.2 * S * SS], fill=pal["floor"])
        # windows on the wall top, cockpit glass on the nose
        for k in range(14):
            yy = top + (0.3 + k * 0.8) * S * SS
            for xx in (l + wall / 2, r - wall / 2):
                d.rounded_rectangle([xx - 2 * SS, yy, xx + 2 * SS, yy + 9 * SS], 2 * SS, fill="#3A4A62")
        d.arc([cxp * SS - 1.3 * S * SS, top - 2.0 * S * SS, cxp * SS + 1.3 * S * SS, top - 0.2 * S * SS], 215, 325,
              fill="#3A4A62", width=7 * SS)
        # aisle runner and door gaps
        d.rectangle([(cxp - 0.24 * S) * SS, top, (cxp + 0.24 * S) * SS, bot], fill=shade(pal["floor"], 1.12))
        door = 1 if meth == "btf" else -1
        dx = r - wall if door > 0 else l
        d.rectangle([dx, P(cxp, 0, 5.95)[1], dx + wall, P(cxp, 0, 5.35)[1]], fill=shade(pal["floor"], 1.12))
        # seats (row numbers on the bins come later; here the seats carry the rows)
        seated, aisle, _ = state(meth)
        for r_ in range(1, K.ROWS + 1):
            for s_ in "ABCDEF":
                x, y, _ = K.seat_pos(r_, s_)
                cx_, cy_ = P(cxp, x, y)
                w2, h2 = 0.21 * S * SS, 0.25 * S * SS
                d.rounded_rectangle([cx_ - w2, cy_ - h2, cx_ + w2, cy_ + h2], 6 * SS, fill=shade(pal["seat"], 1.15))
                d.rounded_rectangle([cx_ - w2, cy_ + h2 * 0.3, cx_ + w2, cy_ + h2], 5 * SS, fill=pal["seat"])
                d.rounded_rectangle([cx_ - w2 * 0.55, cy_ + h2 * 0.45, cx_ + w2 * 0.55, cy_ + h2 * 0.85], 3 * SS,
                                    fill=pal["cover"])
        # overhead bins: a band along each wall; the row being stowed glows gold
        stows = {(-1 if s[1] in "ABC" else 1, i) for i, s, f, b in aisle if f is not None}
        for side in (-1, 1):
            for r_ in range(1, K.ROWS + 1):
                x0 = side * 1.62
                a_ = P(cxp, x0 - 0.13, K.row_y(r_) + 0.39)
                b_ = P(cxp, x0 + 0.13, K.row_y(r_) - 0.37)
                if (side, r_) in stows:  # bins stay off the plan; only a stowing row's bin shows, gold
                    d.rounded_rectangle([a_[0], a_[1], b_[0], b_[1]], 4 * SS, fill=GOLD)
        # jam marks on the aisle floor
    for meth in CX:
        for x, y, seat, kind, extra in top_people(meth):
            draw_person_top(d, x, y, seat, kind, extra, paper)
    # gate signs on posts in front of each nose
    for meth, name in (("btf", "BACK TO FRONT"), ("random", "RANDOM")):
        cxp = CX[meth]
        sg = sign_img(name, "2:10", 300)
        x0, y0 = int((cxp - 150) * SS), int(250 * SS)
        for px_ in (x0 + 20 * SS, x0 + sg.width - 26 * SS):
            d.rectangle([px_, y0 + sg.height, px_ + 6 * SS, y0 + sg.height + 46 * SS], fill="#2C3036")
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle([x0 + off[0], y0 + off[1], x0 + sg.width + off[0], y0 + sg.height + off[1]],
                                     fill=pal["shadow"])
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8 * SS)))
        img.alpha_composite(sg, (x0, y0))
        d = ImageDraw.Draw(img)
    if paper:  # card grain over everything
        g = rng.normal(0, 1, (HF * SS // 2, WF * SS // 2)).astype(np.float32)
        g = Image.fromarray(np.uint8(np.clip(128 + g * 14, 0, 255))).resize(img.size, Image.BICUBIC)
        a = np.asarray(img, float)
        a[..., :3] *= (1 + (np.asarray(g, float)[..., None] - 128) / 128 * 0.06)
        img = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    else:  # golden-hour wash from the upper left
        yy, xx = np.mgrid[0:img.size[1], 0:img.size[0]]
        k = np.clip(1 - (xx / img.size[0] * 0.5 + yy / img.size[1] * 0.8), 0, 1)[..., None]
        a = np.asarray(img, float)
        a[..., :3] = a[..., :3] * (0.9 + 0.18 * k) + np.array([40, 22, 0]) * k * 0.5
        img = Image.fromarray(np.uint8(np.clip(a, 0, 255)))
    return finish(img)


# ═══ B: 3/4 axonometric diorama (drawn flat, with depth) ════════════════════════════════
SB = 64
EX, EY, EZ = np.array([0.94, 0.30]), np.array([0.26, -0.78]), np.array([0.0, -0.92])
ORG = np.array([470.0, 1060.0])
CXM = {"btf": -2.9, "random": 2.9}


def pb(x, y, z):
    v = ORG + (EX * x + EY * y + EZ * z) * SB
    return (v[0] * SS, v[1] * SS)


def depth(x, y, z=0.0):
    return -y * 0.78 + x * 0.30 + z * 0.01


def box_faces(c, size, col):
    (x, y, z), (w, l, h) = c, size
    x0, x1, y0, y1, z0, z1 = x - w / 2, x + w / 2, y - l / 2, y + l / 2, z, z + h
    return [(depth(x, y0, z), [pb(x0, y0, z0), pb(x1, y0, z0), pb(x1, y0, z1), pb(x0, y0, z1)], shade(col, 0.78)),
            (depth(x1, y, z), [pb(x1, y0, z0), pb(x1, y1, z0), pb(x1, y1, z1), pb(x1, y0, z1)], shade(col, 0.62)),
            (depth(x, y, z1) + 0.001, [pb(x0, y0, z1), pb(x1, y0, z1), pb(x1, y1, z1), pb(x0, y1, z1)], col)]


def diorama():
    img = Image.new("RGBA", (WF * SS, HF * SS), rgb("#C4B6A0"))
    d = ImageDraw.Draw(img)
    # sky band at the top, far hangar line, then apron
    for k in range(40):
        c = np.array(rgb("#F6B27A")[:3]) * (1 - k / 40) + np.array(rgb("#C4B6A0")[:3]) * (k / 40)
        d.rectangle([0, k * 9 * SS, WF * SS, (k + 1) * 9 * SS], fill=tuple(int(v) for v in c))
    for m_ in (-30, 30):
        d.line([pb(m_ * 0.5 - 6, -40, 0), pb(m_ * 0.5 - 6, 40, 0)], fill="#E2B93B", width=4 * SS)
    items = []  # (depth, kind, payload)
    shadows = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadows)
    sun = np.array([0.55, 0.35])  # shadow direction on the ground (metres per metre of height)

    def ground_shadow(c, size):
        (x, y, z), (w, l, h) = c, size
        x0, x1, y0, y1 = x - w / 2, x + w / 2, y - l / 2, y + l / 2
        dx, dy = sun * (z + h)
        sd.polygon([pb(x0, y0, 0), pb(x1, y0, 0), pb(x1 + dx, y0 - dy, 0), pb(x1 + dx, y1 - dy, 0),
                    pb(x0 + dx, y1 - dy, 0), pb(x0, y1, 0)], fill=(50, 30, 10, 110))

    for meth, cx in CXM.items():
        L_, F_ = K.Y_BACK - 0.6, K.Y_FRONT + 0.3
        ground_shadow((cx, (L_ + F_) / 2, 0), (4.0, F_ - L_, 1.3))
        items.append((depth(cx, L_ + 30, -1), "poly", ([pb(cx - 2, L_, 0.02), pb(cx + 2, L_, 0.02),
                                                        pb(cx + 2, F_, 0.02), pb(cx - 2, F_, 0.02)], X["carpet"])))
        # walls: the far (left, front) walls tall, the near ones cut low so the cabin reads
        for f in box_faces((cx - 1.95, (L_ + F_) / 2, 0), (0.1, F_ - L_, 1.3), "#F1EDE5"):
            items.append((depth(cx - 1.95, F_, 0) - 5, "poly", (f[1], f[2])))
        for f in box_faces((cx, F_, 0), (4.0, 0.1, 1.3), "#F1EDE5"):
            items.append((depth(cx, F_, 0) - 5, "poly", (f[1], f[2])))
        for f in box_faces((cx + 1.95, (L_ + F_) / 2, 0), (0.1, F_ - L_, 0.45), "#F1EDE5"):
            items.append((depth(cx + 1.95, L_, 0) + 5, "poly", (f[1], f[2])))
        for f in box_faces((cx, L_, 0), (4.0, 0.1, 0.45), "#F1EDE5"):
            items.append((depth(cx, L_, 0) + 6, "poly", (f[1], f[2])))
        seated, aisle, waiting = state(meth)
        sset = set(seated)
        for r_ in range(1, K.ROWS + 1):
            for s_ in "ABCDEF":
                x, y, _ = K.seat_pos(r_, s_)
                for f in box_faces((cx + x, y, 0), (0.4, 0.42, 0.42), X["seat"]):
                    items.append((f[0], "poly", (f[1], f[2])))
                for f in box_faces((cx + x, y - 0.17, 0.42), (0.4, 0.1, 0.5), X["seat"]):
                    items.append((f[0], "poly", (f[1], f[2])))
                if (r_, s_) in sset:
                    items.append((depth(cx + x, y + 0.02, 0.5), "person", (cx + x, y + 0.02, (r_, s_), "sit", None)))
        stows = {(-1 if s[1] in "ABC" else 1, i) for i, s, f, b in aisle if f is not None}
        for side in (-1, 1):
            for r_ in range(1, K.ROWS + 1):
                col = GOLD if (side, r_) in stows else "#E4E0D8"
                if side < 0 or (side, r_) in stows:
                    for f in box_faces((cx + side * 1.6, K.row_y(r_), 1.35), (0.5, 0.76, 0.3), col):
                        items.append((f[0] + (0 if side < 0 else 2), "poly", (f[1], f[2])))
        for i, seat, f, blocked in aisle:
            y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
            side = -1 if seat[1] in "ABC" else 1
            kind = "stow" if f is not None else ("jam" if blocked else "walk")
            items.append((depth(cx, y, 0), "person", (cx, y, seat, kind, side)))
        door = 1 if meth == "btf" else -1
        lane = -0.55 if meth == "btf" else 0.55
        pts = [(cx + door * 2.3, 5.6)] + [(lane, 5.6 - 0.62 * k) for k in range(1, 40)]
        for k, seat in enumerate(waiting[:len(pts)]):
            x, y = pts[k]
            items.append((depth(x, y, 0), "person", (x, y, seat, "queue", None)))
            ground_shadow((x, y, 0), (0.4, 0.3, 1.6))
    img.alpha_composite(shadows.filter(ImageFilter.GaussianBlur(5 * SS)))
    d = ImageDraw.Draw(img)
    for _, kind, pay in sorted(items, key=lambda t: t[0]):
        if kind == "poly":
            d.polygon(pay[0], fill=pay[1])
        else:
            iso_person(d, *pay)
    for meth, name in (("btf", "BACK TO FRONT"), ("random", "RANDOM")):
        sg = sign_img(name, "2:10", 290)
        x0 = int(pb(CXM[meth], K.Y_FRONT + 1.2, 3.2)[0] - sg.width / 2)
        y0 = int(pb(CXM[meth], K.Y_FRONT + 1.2, 3.2)[1] - sg.height / 2)
        for px_ in (x0 + 20 * SS, x0 + sg.width - 26 * SS):
            d.rectangle([px_, y0 + sg.height, px_ + 6 * SS, y0 + sg.height + 150 * SS], fill="#2C3036")
        img.alpha_composite(sg, (x0, y0))
        d = ImageDraw.Draw(img)
    return finish(img)


def iso_person(d, x, y, seat, kind, side):
    t = traits(RC.seed_of(seat))
    sh = RC.shirt(seat)
    s = SS
    base = pb(x, y, 0.0 if kind != "sit" else 0.42)
    bx, by = base
    if kind == "sit":
        d.rounded_rectangle([bx - 9 * s, by - 26 * s, bx + 9 * s, by - 2 * s], 6 * s, fill=sh)
        d.ellipse([bx - 7 * s, by - 40 * s, bx + 7 * s, by - 26 * s], fill=t["hair"])
        return
    lift = kind == "stow"
    if kind in ("walk", "jam", "queue"):
        d.rounded_rectangle([bx + 8 * s, by - 26 * s, bx + 20 * s, by - 2 * s], 3 * s, fill=t["bag"])
    d.rectangle([bx - 7 * s, by - 34 * s, bx + 7 * s, by], fill=t["legs"])
    d.rounded_rectangle([bx - 10 * s, by - 62 * s, bx + 10 * s, by - 30 * s], 7 * s, fill=sh)
    d.ellipse([bx - 8 * s, by - 80 * s, bx + 8 * s, by - 62 * s], fill=t["skin"])
    d.chord([bx - 8 * s, by - 81 * s, bx + 8 * s, by - 66 * s], 180, 360, fill=t["hair"])
    if lift:
        d.line([(bx - 8 * s, by - 58 * s), (bx - 10 * s, by - 92 * s)], fill=t["skin"], width=4 * s)
        d.line([(bx + 8 * s, by - 58 * s), (bx + 10 * s, by - 92 * s)], fill=t["skin"], width=4 * s)
        d.rounded_rectangle([bx - 18 * s, by - 112 * s, bx + 18 * s, by - 88 * s], 4 * s, fill=t["bag"],
                            outline=GOLD, width=3 * s)
    if kind == "jam":
        d.ellipse([bx - 16 * s, by - 5 * s, bx + 16 * s, by + 5 * s], outline=RED, width=3 * s)


if __name__ == "__main__":
    shots = {"a": plan_scene(False), "b": diorama(), "c": plan_scene(True)}
    for k, im in shots.items():
        im.save(HERE / f"style_{k}.png")
    sheet = Image.new("RGB", (3 * 540 + 40, 960 + 70), "#0E0C0A")
    names = {"a": "A  Flat plan, golden hour", "b": "B  3/4 diorama", "c": "C  Paper cut-out plan"}
    dd = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(FONT, 30)
    for i, (k, im) in enumerate(shots.items()):
        sheet.paste(im.resize((540, 960), Image.LANCZOS), (i * 560, 0))
        dd.text((i * 560 + 14, 975), names[k], font=f, fill=(255, 248, 236))
    sheet.save(HERE / "style_sheet.png")
    print(HERE / "style_sheet.png")
