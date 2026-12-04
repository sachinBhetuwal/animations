"""2D passengers for the flat look: back view (walking, waiting, lifting), profile (lifting,
waiting), seated facing the camera. Feet at (fx, fy), H = height in px. Light comes from the
left (the sunset windows): lit left edges, a warm rim, cool right sides.
"""
import numpy as np

from flat import shade
from look import LOOK

X = LOOK.extra
GOLD = LOOK.q("stow")
HAIR_STYLES = ["short", "long", "bun", "curly", "short", "long", "bald", "crop"]


def traits(seed):
    r = np.random.default_rng(seed * 7 + 3)
    return {"skin": X["skin"][r.integers(len(X["skin"]))], "hair": X["hair"][r.integers(len(X["hair"]))],
            "legs": X["legs"][r.integers(len(X["legs"]))], "bag": X["bags"][r.integers(len(X["bags"]))],
            "style": HAIR_STYLES[r.integers(len(HAIR_STYLES))], "shoe": ["#1C1C22", "#E9E4DA", "#5A3A26"][r.integers(3)],
            "build": r.uniform(0.92, 1.1)}


def lit(col, a=1.22, b=0.7):
    return shade(col, a), shade(col, b)


# ── pieces ───────────────────────────────────────────────────────────────────────────
def roller_bag(c, x, fy, u, col, handle=True):
    w, h = 0.21 * u, 0.34 * u
    x0, y0 = x - w / 2, fy - 0.02 * u - h
    c.ellipse((x0 - 0.01 * u, fy - 0.03 * u, x0 + w + 0.03 * u, fy + 0.012 * u), "#0B0C14", 0.3, blur=0.01 * u)
    if handle:
        for hx in (x0 + 0.05 * w, x0 + 0.17 * w):
            c.poly([(hx, y0), (hx + 0.012 * u, y0), (hx + 0.012 * u, y0 - 0.17 * u), (hx, y0 - 0.17 * u)], "#3A3D46")
        c.rrect((x0 + 0.02 * w, y0 - 0.185 * u, x0 + 0.24 * w, y0 - 0.16 * u), 0.008 * u, "#26282E")
    a, b = lit(col, 1.3, 0.72)
    c.rrect((x0, y0, x0 + w, y0 + h), 0.03 * u, grad=(a, b, (x0, y0), (x0 + w, y0 + h)))
    c.rrect((x0 + 0.12 * w, y0 + 0.14 * h, x0 + 0.88 * w, y0 + 0.86 * h), 0.02 * u, shade(col, 0.9))
    c.poly([(x0 + 0.12 * w, y0 + 0.5 * h - 1), (x0 + 0.88 * w, y0 + 0.5 * h - 1), (x0 + 0.88 * w, y0 + 0.5 * h + 1),
            (x0 + 0.12 * w, y0 + 0.5 * h + 1)], shade(col, 0.6))
    c.poly([(x0 + 0.03 * w, y0 + 0.06 * h), (x0 + 0.09 * w, y0 + 0.06 * h), (x0 + 0.09 * w, y0 + 0.94 * h),
            (x0 + 0.03 * w, y0 + 0.94 * h)], shade(col, 1.45), 0.6)          # rim light, left edge
    for wx in (x0 + 0.15 * w, x0 + 0.85 * w):
        c.ellipse((wx - 0.02 * u, fy - 0.035 * u, wx + 0.02 * u, fy + 0.005 * u), "#15161B")


def hair_back(c, cx, cy, u, t):
    """Head seen from behind: hair over the back of the head, by style."""
    hair = t["hair"]
    hl = shade(hair, 1.6)
    st = t["style"]
    if st == "bald":
        c.ellipse((cx - 0.058 * u, cy - 0.072 * u, cx + 0.058 * u, cy + 0.066 * u), grad=lit(t["skin"], 1.12, 0.82) +
                  ((cx - 0.06 * u, 0), (cx + 0.06 * u, 0)))
        c.ellipse((cx - 0.042 * u, cy - 0.062 * u, cx - 0.005 * u, cy - 0.03 * u), "#FFFFFF", 0.18)
        return
    if st == "long":
        c.rrect((cx - 0.066 * u, cy - 0.03 * u, cx + 0.066 * u, cy + 0.17 * u), 0.05 * u,
                grad=(shade(hair, 1.2), shade(hair, 0.8), (cx - 0.07 * u, 0), (cx + 0.07 * u, 0)))
    if st == "curly":
        for a in np.linspace(0, 2 * np.pi, 11, endpoint=False):
            px, py = cx + 0.052 * u * np.cos(a), cy - 0.015 * u + 0.055 * u * np.sin(a)
            c.ellipse((px - 0.026 * u, py - 0.026 * u, px + 0.026 * u, py + 0.026 * u), hair)
    top = cy + (0.035 if st == "crop" else 0.05) * u
    c.ellipse((cx - 0.063 * u, cy - 0.08 * u, cx + 0.063 * u, top),
              grad=(shade(hair, 1.25), shade(hair, 0.85), (cx - 0.06 * u, cy - 0.08 * u), (cx + 0.06 * u, top)))
    if st == "bun":
        c.ellipse((cx - 0.032 * u, cy - 0.115 * u, cx + 0.032 * u, cy - 0.05 * u), shade(hair, 1.1))
    c.poly([(cx - 0.05 * u, cy - 0.06 * u), (cx - 0.02 * u, cy - 0.074 * u), (cx - 0.04 * u, cy - 0.045 * u)], hl, 0.55)


def arm(c, sh, el, hand, u, skin, shirt, sleeve=0.42, near=True):
    k = 1.0 if near else 0.82
    c.capsule(sh, el, 0.052 * u, 0.044 * u, shade(skin, k))
    c.capsule(el, hand, 0.044 * u, 0.038 * u, shade(skin, k * 0.97))
    sp = (sh[0] + (el[0] - sh[0]) * sleeve * 2, sh[1] + (el[1] - sh[1]) * sleeve * 2)
    c.capsule(sh, sp, 0.07 * u, 0.062 * u, shade(shirt, 0.95 * k))
    c.ellipse((hand[0] - 0.026 * u, hand[1] - 0.026 * u, hand[0] + 0.026 * u, hand[1] + 0.026 * u), shade(skin, k * 0.95))


# ── back view ────────────────────────────────────────────────────────────────────────
def person_back(c, fx, fy, H, shirt, seed, pose="stand", bag=True, step=0.0):
    t = traits(seed)
    u = H
    bw = t["build"]
    c.ellipse((fx - 0.2 * u, fy - 0.025 * u, fx + 0.24 * u, fy + 0.03 * u), "#0B0C16", 0.35, blur=0.02 * u)
    if bag and pose != "lift":
        roller_bag(c, fx + 0.21 * u, fy, u, t["bag"])
    hip, knee, ys = fy - 0.48 * u, fy - 0.26 * u, fy - 0.8 * u
    sw = 0.035 * u * np.sin(step * 2 * np.pi)
    for sx, lift in ((1, -sw), (-1, sw)):  # far (right, darker) leg first
        col = t["legs"] if sx < 0 else shade(t["legs"], 0.78)
        hp = (fx + sx * 0.052 * u * bw, hip)
        kn = (fx + sx * 0.05 * u, knee - max(lift, 0) * 0.5)
        an = (fx + sx * 0.046 * u, fy - 0.045 * u - max(lift, 0))
        c.capsule(hp, kn, 0.095 * u * bw, 0.072 * u, col)
        c.capsule(kn, an, 0.072 * u, 0.056 * u, col)
        c.rrect((an[0] - 0.042 * u, an[1] - 0.01 * u, an[0] + 0.042 * u, an[1] + 0.045 * u), 0.022 * u, t["shoe"])
        c.rrect((an[0] - 0.042 * u, an[1] + 0.03 * u, an[0] + 0.042 * u, an[1] + 0.045 * u), 0.01 * u, "#121216")
    c.poly([(fx - 0.105 * u * bw, hip - 0.01 * u), (fx + 0.105 * u * bw, hip - 0.01 * u),
            (fx + 0.1 * u * bw, hip + 0.06 * u), (fx - 0.1 * u * bw, hip + 0.06 * u)],
           grad=(shade(t["legs"], 1.1), shade(t["legs"], 0.7), (fx - 0.1 * u, 0), (fx + 0.1 * u, 0)))
    arms = []
    for sx in (-1, 1):
        sh = (fx + sx * 0.122 * u * bw, ys + 0.045 * u)
        if pose == "lift":
            el, hand = (fx + sx * 0.2 * u, ys - 0.13 * u), (fx + sx * 0.12 * u, fy - 1.12 * u)
        else:
            el = (fx + sx * 0.15 * u * bw, ys + 0.2 * u)
            hand = (fx + sx * 0.15 * u * bw, hip + 0.02 * u) if not (bag and sx > 0) else (fx + 0.19 * u, hip - 0.02 * u)
        arms.append((sx, sh, el, hand))
    if pose == "lift":  # arms behind the head, drawn first
        for sx, sh, el, hand in arms:
            arm(c, sh, el, hand, u, t["skin"], shirt, near=sx < 0)
    w = 0.125 * u * bw
    torso = [(fx - 0.07 * u, ys - 0.012 * u), (fx - w, ys + 0.012 * u), (fx - w - 0.012 * u, ys + 0.07 * u),
             (fx - w + 0.012 * u, ys + 0.2 * u), (fx - 0.1 * u * bw, hip + 0.01 * u), (fx - 0.108 * u * bw, hip + 0.045 * u),
             (fx + 0.108 * u * bw, hip + 0.045 * u), (fx + 0.1 * u * bw, hip + 0.01 * u), (fx + w - 0.012 * u, ys + 0.2 * u),
             (fx + w + 0.012 * u, ys + 0.07 * u), (fx + w, ys + 0.012 * u), (fx + 0.07 * u, ys - 0.012 * u)]
    c.poly(torso, grad=(shade(shirt, 1.2), shade(shirt, 0.68), (fx - w, ys), (fx + w, hip)))
    c.poly([(fx - w, ys + 0.015 * u), (fx - w + 0.02 * u, ys + 0.02 * u), (fx - 0.088 * u * bw, hip + 0.03 * u),
            (fx - 0.104 * u * bw, hip + 0.04 * u)], shade(shirt, 1.55), 0.55)          # warm rim, left
    for k, dx in enumerate((-0.03, 0.04)):  # cloth folds at the small of the back
        c.poly([(fx + dx * u, hip - 0.12 * u), (fx + (dx + 0.01) * u, hip - 0.12 * u), (fx + (dx + 0.025) * u, hip + 0.03 * u),
                (fx + (dx + 0.012) * u, hip + 0.03 * u)], shade(shirt, 0.82), 0.6)
    if pose != "lift":
        for sx, sh, el, hand in arms:
            arm(c, sh, el, hand, u, t["skin"], shirt, near=sx < 0)
    c.capsule((fx, ys + 0.01 * u), (fx, ys - 0.05 * u), 0.058 * u, 0.052 * u, shade(t["skin"], 0.8))
    c.ellipse((fx - 0.055 * u, ys - 0.02 * u, fx + 0.055 * u, ys + 0.012 * u), shade(shirt, 0.8))  # collar
    cx, cy = fx, ys - 0.118 * u
    for sx in (-1, 1):
        c.ellipse((cx + sx * 0.06 * u - 0.015 * u, cy - 0.018 * u, cx + sx * 0.06 * u + 0.015 * u, cy + 0.022 * u),
                  shade(t["skin"], 0.9))
    c.ellipse((cx - 0.058 * u, cy - 0.072 * u, cx + 0.058 * u, cy + 0.066 * u), grad=lit(t["skin"], 1.1, 0.8) +
              ((cx - 0.06 * u, 0), (cx + 0.06 * u, 0)))
    hair_back(c, cx, cy, u, t)
    if pose == "lift":  # the bag goes up between the hands
        by = fy - 1.2 * u
        a, b = lit(t["bag"], 1.3, 0.75)
        c.rrect((fx - 0.2 * u, by - 0.1 * u, fx + 0.2 * u, by + 0.1 * u), 0.035 * u, grad=(a, b, (0, by - 0.1 * u), (0, by + 0.1 * u)))
        c.rrect((fx - 0.17 * u, by - 0.08 * u, fx + 0.17 * u, by - 0.06 * u), 0.01 * u, shade(t["bag"], 1.5))
        for sx in (-1, 1):
            hx = fx + sx * 0.12 * u
            c.ellipse((hx - 0.028 * u, by + 0.06 * u, hx + 0.028 * u, by + 0.115 * u), t["skin"])


# ── seated, facing the camera ────────────────────────────────────────────────────────
def person_seated_front(c, fx, fy, H, shirt, seed, cushion):
    t = traits(seed)
    u = H
    hip = fy - cushion
    for sx in (-1, 1):
        x0 = fx + sx * 0.06 * u
        col = t["legs"] if sx < 0 else shade(t["legs"], 0.8)
        c.capsule((x0, hip), (x0 + sx * 0.01 * u, hip + 0.11 * u), 0.1 * u, 0.085 * u, col)
        c.capsule((x0 + sx * 0.01 * u, hip + 0.11 * u), (x0 + sx * 0.012 * u, fy - 0.03 * u), 0.075 * u, 0.06 * u,
                  shade(col, 0.85))
        c.rrect((x0 - 0.035 * u, fy - 0.04 * u, x0 + 0.05 * u, fy), 0.02 * u, t["shoe"])
    top = hip - 0.36 * u
    c.poly([(fx - 0.13 * u, top + 0.03 * u), (fx - 0.1 * u, top), (fx + 0.1 * u, top), (fx + 0.13 * u, top + 0.03 * u),
            (fx + 0.115 * u, hip), (fx - 0.115 * u, hip)],
           grad=(shade(shirt, 1.18), shade(shirt, 0.72), (fx - 0.13 * u, 0), (fx + 0.13 * u, 0)))
    c.poly([(fx - 0.04 * u, top), (fx + 0.04 * u, top), (fx, top + 0.05 * u)], shade(t["skin"], 0.9))  # open collar
    for sx in (-1, 1):
        sh = (fx + sx * 0.12 * u, top + 0.05 * u)
        el = (fx + sx * 0.15 * u, hip - 0.1 * u)
        arm(c, sh, el, (fx + sx * 0.07 * u, hip - 0.02 * u), u, t["skin"], shirt, near=sx < 0)
    c.capsule((fx, top + 0.01 * u), (fx, top - 0.04 * u), 0.055 * u, 0.05 * u, shade(t["skin"], 0.8))
    cx, cy = fx, top - 0.1 * u
    hair = t["hair"]
    if t["style"] == "long":
        c.rrect((cx - 0.07 * u, cy - 0.05 * u, cx + 0.07 * u, cy + 0.13 * u), 0.05 * u, shade(hair, 0.9))
    c.ellipse((cx - 0.056 * u, cy - 0.068 * u, cx + 0.056 * u, cy + 0.066 * u),
              grad=lit(t["skin"], 1.12, 0.82) + ((cx - 0.05 * u, 0), (cx + 0.05 * u, 0)))
    if t["style"] != "bald":
        c.poly([(cx - 0.062 * u, cy + 0.01 * u), (cx - 0.062 * u, cy - 0.05 * u), (cx - 0.02 * u, cy - 0.085 * u),
                (cx + 0.035 * u, cy - 0.082 * u), (cx + 0.062 * u, cy - 0.05 * u), (cx + 0.062 * u, cy + 0.01 * u),
                (cx + 0.045 * u, cy - 0.035 * u), (cx - 0.01 * u, cy - 0.045 * u), (cx - 0.045 * u, cy - 0.03 * u)],
               grad=(shade(hair, 1.3), hair, (cx - 0.06 * u, 0), (cx + 0.06 * u, 0)))
    for sx in (-1, 1):  # eyes: two small dots, enough to give the face a direction
        c.ellipse((cx + sx * 0.022 * u - 0.007 * u, cy + 0.0, cx + sx * 0.022 * u + 0.007 * u, cy + 0.014 * u), "#1A1416")


# ── profile ──────────────────────────────────────────────────────────────────────────
def person_side(c, fx, fy, H, shirt, seed, facing=1, pose="lift", rim="#FFB874"):
    """Seen side-on, facing +x (facing=1) or -x; backlit by the windows behind: warm rim on the back."""
    t = traits(seed)
    u, s = H, facing
    X_ = lambda dx: fx + s * dx * u
    c.ellipse((fx - 0.24 * u, fy - 0.02 * u, fx + 0.24 * u, fy + 0.025 * u), "#0B0C16", 0.35, blur=0.02 * u)
    hip, knee, ys = fy - 0.48 * u, fy - 0.26 * u, fy - 0.8 * u
    legs = [(-0.035, shade(t["legs"], 0.72)), (0.025, t["legs"])]
    for dx, col in legs:
        hp, kn, an = (X_(dx), hip), (X_(dx + 0.022), knee), (X_(dx), fy - 0.045 * u)
        c.capsule(hp, kn, 0.1 * u, 0.074 * u, col)
        c.capsule(kn, an, 0.074 * u, 0.058 * u, col)
        x0, x1 = sorted((X_(dx - 0.035), X_(dx + 0.085)))
        c.rrect((x0, fy - 0.05 * u, x1, fy), 0.022 * u, t["shoe"])
    if pose == "lift":
        arm(c, (X_(-0.01), ys + 0.05 * u), (X_(0.1), ys - 0.13 * u), (X_(0.17), fy - 1.12 * u), u, t["skin"], shirt, near=False)
    torso = [(X_(0.03), ys - 0.012 * u), (X_(0.08), ys + 0.06 * u), (X_(0.09), ys + 0.16 * u), (X_(0.075), hip),
             (X_(0.08), hip + 0.045 * u), (X_(-0.085), hip + 0.045 * u), (X_(-0.075), hip - 0.05 * u),
             (X_(-0.09), ys + 0.1 * u), (X_(-0.06), ys - 0.012 * u)]
    c.poly(torso, grad=(shade(shirt, 0.72), shade(shirt, 1.12), (X_(0.09), 0), (X_(-0.09), 0)))
    c.poly([(X_(-0.06), ys - 0.01 * u), (X_(-0.09), ys + 0.1 * u), (X_(-0.075), hip - 0.05 * u),
            (X_(-0.06), hip - 0.05 * u), (X_(-0.072), ys + 0.1 * u), (X_(-0.048), ys + 0.0)], rim, 0.65)  # rim
    c.poly([(X_(-0.085), hip - 0.005 * u), (X_(0.08), hip - 0.005 * u), (X_(0.08), hip + 0.05 * u),
            (X_(-0.085), hip + 0.05 * u)], shade(t["legs"], 0.85))
    if pose == "lift":
        arm(c, (X_(0.005), ys + 0.05 * u), (X_(0.12), ys - 0.12 * u), (X_(0.2), fy - 1.1 * u), u, t["skin"], shirt)
    else:  # arm down, hand on the bag's handle beside the leg
        arm(c, (X_(0.0), ys + 0.05 * u), (X_(0.025), ys + 0.21 * u), (X_(0.1), hip + 0.0 * u), u, t["skin"], shirt)
    c.capsule((X_(0.0), ys + 0.01 * u), (X_(0.012), ys - 0.05 * u), 0.06 * u, 0.054 * u, shade(t["skin"], 0.82))
    cx, cy = X_(0.015), ys - 0.115 * u
    c.ellipse((cx - 0.06 * u, cy - 0.07 * u, cx + 0.06 * u, cy + 0.068 * u), grad=lit(t["skin"], 0.85, 1.1) +
              ((cx - s * 0.06 * u, 0), (cx + s * 0.06 * u, 0)))
    c.poly([(X_(0.07), cy - 0.005 * u), (X_(0.088), cy + 0.022 * u), (X_(0.066), cy + 0.03 * u)], shade(t["skin"], 0.92))  # nose
    c.ellipse((X_(0.04) - 0.007 * u, cy - 0.012 * u, X_(0.04) + 0.007 * u, cy + 0.002 * u), "#1A1416")  # eye
    hair = t["hair"]
    if t["style"] != "bald":
        back = [(X_(0.05), cy - 0.06 * u), (X_(0.0), cy - 0.082 * u), (X_(-0.05), cy - 0.065 * u), (X_(-0.068), cy - 0.01 * u),
                (X_(-0.06), cy + 0.045 * u), (X_(-0.02), cy + 0.03 * u), (X_(-0.01), cy - 0.02 * u), (X_(0.03), cy - 0.04 * u),
                (X_(0.062), cy - 0.035 * u)]
        if t["style"] == "long":
            back += [(X_(-0.02), cy + 0.03 * u), (X_(-0.03), cy + 0.16 * u), (X_(-0.08), cy + 0.15 * u)]
        c.poly(back, grad=(shade(hair, 1.25), shade(hair, 0.85), (cx, cy - 0.08 * u), (cx, cy + 0.06 * u)))
        if t["style"] == "bun":
            c.ellipse((X_(-0.085) - 0.03 * u, cy - 0.06 * u, X_(-0.085) + 0.03 * u, cy), hair)
        c.poly([(X_(-0.05), cy - 0.065 * u), (X_(-0.068), cy - 0.01 * u), (X_(-0.058), cy - 0.01 * u),
                (X_(-0.04), cy - 0.06 * u)], rim, 0.6)
    c.ellipse((X_(-0.012) - 0.014 * u, cy - 0.01 * u, X_(-0.012) + 0.014 * u, cy + 0.025 * u), shade(t["skin"], 0.85))  # ear
    if pose != "lift":
        roller_bag(c, X_(0.15), fy, u, t["bag"])
