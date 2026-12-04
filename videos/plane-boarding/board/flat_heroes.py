"""2D look hero frames (flat illustration, lit): the aisle (hook), the race from above, the bin
close-up. From the workspace root:
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/flat_heroes.py [aisle race bin]
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import numpy as np
from PIL import ImageFont

from flat import SS, Canvas, mix, shade
from look import LOOK

X = LOOK.extra
FONT = str(Path.home() / ".local/share/fonts/bahnschrift.ttf")
PINK, VIOLET, CYAN, GREEN = (LOOK.q(k) for k in ("z4", "z3", "z2", "z1"))
GOLD, RED = LOOK.q("stow"), LOOK.q("wait")


def font(size, weight="Bold"):
    f = ImageFont.truetype(FONT, int(size * SS))
    f.set_variation_by_name(weight)
    return f


def look_of(seed):
    r = np.random.default_rng(seed * 7 + 3)
    return {"skin": X["skin"][r.integers(len(X["skin"]))], "hair": X["hair"][r.integers(len(X["hair"]))],
            "legs": X["legs"][r.integers(len(X["legs"]))], "bag": X["bags"][r.integers(len(X["bags"]))],
            "long": r.random() < 0.45}


# ── people (feet at fx, fy; H = height in px; light from the left) ───────────────────────
def person_back(c, fx, fy, H, shirt, seed, pose="stand", bag=True, step=0.0):
    t = look_of(seed)
    c.ellipse((fx - 0.2 * H, fy - 0.025 * H, fx + 0.22 * H, fy + 0.03 * H), "#0E0F1A", 0.35, blur=0.02 * H)
    sw = 0.045 * H * np.sin(step * 2 * np.pi)
    for sx, lift, col in ((-1, sw, t["legs"]), (1, -sw, shade(t["legs"], 0.8))):
        x0 = fx + sx * 0.012 * H - (0.075 * H if sx < 0 else 0)
        c.rrect((x0, fy - 0.47 * H, x0 + 0.075 * H, fy - 0.02 * H - lift), 0.03 * H, col)
        c.rrect((x0 - 0.005 * H, fy - 0.045 * H - lift, x0 + 0.08 * H, fy - lift), 0.02 * H, "#1C1C22")
    if bag and pose != "lift":  # roller bag, trailing on the right
        bx = fx + 0.2 * H
        c.rrect((bx - 0.1 * H, fy - 0.36 * H, bx + 0.1 * H, fy - 0.02 * H), 0.03 * H,
                grad=(shade(t["bag"], 1.25), shade(t["bag"], 0.75), (bx - 0.1 * H, 0), (bx + 0.1 * H, 0)))
        c.line([(bx - 0.03 * H, fy - 0.36 * H), (bx - 0.05 * H, fy - 0.5 * H)], "#2A2A30", 0.012 * H)
    top, waist = fy - 0.81 * H, fy - 0.46 * H
    torso = [(fx - 0.125 * H, top + 0.03 * H), (fx - 0.1 * H, top), (fx + 0.1 * H, top), (fx + 0.125 * H, top + 0.03 * H),
             (fx + 0.095 * H, waist), (fx - 0.095 * H, waist)]
    arms = []
    if pose == "lift":
        for sx in (-1, 1):
            sh = (fx + sx * 0.11 * H, top + 0.04 * H)
            hand = (fx + sx * 0.13 * H, fy - 1.13 * H)
            arms.append((sh, hand))
    else:
        for sx in (-1, 1):
            arms.append(((fx + sx * 0.12 * H, top + 0.04 * H), (fx + sx * 0.15 * H, fy - 0.47 * H)))
    for (sh, hand), col in zip(arms, (t["skin"], shade(t["skin"], 0.85))):
        c.line([sh, hand], col, 0.052 * H)
        c.line([sh, (sh[0] + (hand[0] - sh[0]) * 0.3, sh[1] + (hand[1] - sh[1]) * 0.3)], shade(shirt, 0.9), 0.06 * H)
    c.poly(torso, grad=(shade(shirt, 1.18), shade(shirt, 0.72), (fx - 0.13 * H, 0), (fx + 0.13 * H, 0)))
    c.poly([(fx - 0.1 * H, waist - 0.01 * H), (fx + 0.1 * H, waist - 0.01 * H), (fx + 0.1 * H, waist + 0.02 * H),
            (fx - 0.1 * H, waist + 0.02 * H)], shade(t["legs"], 0.7))
    c.rrect((fx - 0.03 * H, top - 0.045 * H, fx + 0.03 * H, top + 0.01 * H), 0.01 * H, shade(t["skin"], 0.8))
    hx, hy = fx, top - 0.105 * H
    c.ellipse((hx - 0.058 * H, hy - 0.07 * H, hx + 0.058 * H, hy + 0.068 * H), t["skin"])
    c.ellipse((hx - 0.062 * H, hy - 0.078 * H, hx + 0.062 * H, hy + 0.05 * H),
              grad=(shade(t["hair"], 1.35), t["hair"], (hx - 0.06 * H, hy - 0.07 * H), (hx + 0.05 * H, hy + 0.05 * H)))
    if t["long"]:
        c.rrect((hx - 0.064 * H, hy - 0.02 * H, hx + 0.064 * H, hy + 0.14 * H), 0.04 * H, t["hair"])
    if pose == "lift":  # the bag goes up between the hands
        by = fy - 1.2 * H
        c.rrect((fx - 0.2 * H, by - 0.1 * H, fx + 0.2 * H, by + 0.1 * H), 0.035 * H,
                grad=(shade(t["bag"], 1.3), shade(t["bag"], 0.8), (0, by - 0.1 * H), (0, by + 0.1 * H)))
        c.light("rrect", (fx - 0.2 * H, by - 0.1 * H, fx + 0.2 * H, by - 0.08 * H, 0.02 * H), GOLD, 0.6)


def person_seated_front(c, fx, fy, H, shirt, seed, cushion):
    """Facing the camera, sitting: torso above the cushion, knees toward us, feet on the floor."""
    t = look_of(seed)
    hip = fy - cushion
    for sx in (-1, 1):
        x0 = fx + sx * 0.06 * H
        c.rrect((x0 - 0.05 * H, hip - 0.02 * H, x0 + 0.05 * H, hip + 0.12 * H), 0.03 * H, shade(t["legs"], 1.05 if sx < 0 else 0.85))
        c.rrect((x0 - 0.042 * H, hip + 0.1 * H, x0 + 0.042 * H, fy - 0.01 * H), 0.03 * H, shade(t["legs"], 0.8))
    top = hip - 0.36 * H
    c.poly([(fx - 0.13 * H, top + 0.03 * H), (fx - 0.1 * H, top), (fx + 0.1 * H, top), (fx + 0.13 * H, top + 0.03 * H),
            (fx + 0.11 * H, hip), (fx - 0.11 * H, hip)],
           grad=(shade(shirt, 1.15), shade(shirt, 0.75), (fx - 0.13 * H, 0), (fx + 0.13 * H, 0)))
    for sx in (-1, 1):
        c.line([(fx + sx * 0.12 * H, top + 0.05 * H), (fx + sx * 0.14 * H, hip - 0.02 * H)], shade(shirt, 0.85), 0.05 * H)
        c.ellipse((fx + sx * 0.14 * H - 0.025 * H, hip - 0.04 * H, fx + sx * 0.14 * H + 0.025 * H, hip + 0.01 * H), t["skin"])
    c.rrect((fx - 0.03 * H, top - 0.04 * H, fx + 0.03 * H, top + 0.01 * H), 0.01 * H, shade(t["skin"], 0.8))
    hx, hy = fx, top - 0.1 * H
    c.ellipse((hx - 0.056 * H, hy - 0.068 * H, hx + 0.056 * H, hy + 0.066 * H),
              grad=(shade(t["skin"], 1.1), shade(t["skin"], 0.85), (hx - 0.05 * H, 0), (hx + 0.05 * H, 0)))
    c.poly([(hx - 0.062 * H, hy + 0.0), (hx - 0.06 * H, hy - 0.05 * H), (hx, hy - 0.082 * H), (hx + 0.06 * H, hy - 0.05 * H),
            (hx + 0.062 * H, hy + 0.0), (hx + 0.04 * H, hy - 0.035 * H), (hx - 0.04 * H, hy - 0.035 * H)], t["hair"])
    if t["long"]:
        for sx in (-1, 1):
            c.rrect((hx + sx * 0.05 * H - 0.02 * H, hy - 0.04 * H, hx + sx * 0.05 * H + 0.02 * H, hy + 0.1 * H), 0.02 * H, t["hair"])


# ═══ aisle (hook): the camera stands at the front, looking aft ════════════════════════
F, VPX, VPY, CAMH = 1100.0, 540.0, 330.0, 2.06
ROWZ = [1.7 + 0.8 * k for k in range(12)]       # row 1 nearest
END = ROWZ[-1] + 0.75


def pa(Xw, Hh, Z):
    return (VPX + F * Xw / Z, VPY + F * (CAMH - Hh) / Z)


# the cabin section: (X, H) round the wall from the left floor edge to the right
PROFILE = [(-1.72, 0.0), (-1.9, 0.5), (-1.98, 1.0), (-1.93, 1.45), (-1.82, 1.66), (-1.0, 1.7), (-1.0, 2.0),
           (-0.6, 2.16), (0.6, 2.16), (1.0, 2.0), (1.0, 1.7), (1.82, 1.66), (1.93, 1.45), (1.98, 1.0), (1.9, 0.5),
           (1.72, 0.0)]


def aisle():
    c = Canvas(bg="#2A2433")
    WALL, CEIL, BIN = "#EADFCF", "#F2E9DC", "#E6DCCB"
    # end wall (galley) with its door
    c.poly([pa(x, h, END) for x, h in PROFILE], grad=("#E9DCC8", "#CDBFAA", (0, 520), (0, 760)))
    d0, d1 = pa(-0.35, 1.9, END), pa(0.35, 0.0, END)
    c.rrect((d0[0], d0[1], d1[0], d1[1]), 4, "#B9A890")
    c.radial(VPX, VPY + 20, 90, 60, "#FFD9A0", 0.35)
    # side walls + ceiling + floor as strips between consecutive profile points
    for (x0, h0), (x1, h1) in zip(PROFILE[:-1], PROFILE[1:]):
        if abs(x0) == 1.0 and abs(x1) == 1.0:
            continue
        quad = [pa(x0, h0, 0.3), pa(x1, h1, 0.3), pa(x1, h1, END), pa(x0, h0, END)]
        side = "L" if x0 + x1 < 0 else "R"
        hm = (h0 + h1) / 2
        col = CEIL if hm > 1.9 else (BIN if hm > 1.6 else WALL)
        k = 0.97 if side == "L" else 0.86
        c.poly(quad, grad=(shade(col, k), shade(col, k * 0.78), (0, quad[0][1]), (VPX, VPY)))
    # bin faces toward the aisle (vertical, X = +-1.0 from H 1.7 to 2.0), per row: doors
    open_rows = {("L", 5): "stow", ("R", 8): "open", ("L", 10): "open", ("R", 11): "open"}
    for side, sx in (("L", -1), ("R", 1)):
        for k in range(11, -1, -1):
            z0, z1 = ROWZ[k] - 0.38, ROWZ[k] + 0.4
            st = open_rows.get((side, k + 1))
            q = [pa(sx * 1.0, 2.0, z0), pa(sx * 1.0, 2.0, z1), pa(sx * 1.0, 1.7, z1), pa(sx * 1.0, 1.7, z0)]
            if st:
                c.poly(q, "#2A2530")
                inner = [pa(sx * 1.75, 1.95, z0 + 0.05), pa(sx * 1.75, 1.95, z1 - 0.05), pa(sx * 1.0, 1.72, z1 - 0.05),
                         pa(sx * 1.0, 1.72, z0 + 0.05)]
                if st == "stow":
                    c.poly(inner, grad=(GOLD, "#8A5A10", (0, inner[2][1]), (0, inner[0][1])))
                    c.light("poly", inner, GOLD, 0.55, blur=18)
                else:
                    c.poly(inner, grad=("#5A5060", "#2A2530", (0, inner[2][1]), (0, inner[0][1])))
                door = [pa(sx * 1.0, 2.0, z0), pa(sx * 1.0, 2.0, z1), pa(sx * 0.7, 2.18, z1), pa(sx * 0.7, 2.18, z0)]
                c.poly(door, shade(BIN, 1.04))
            else:
                c.poly(q, grad=(shade(BIN, 1.03), shade(BIN, 0.9), (0, q[0][1]), (0, q[2][1])))
                c.line([q[1], q[2]], shade(BIN, 0.7), 1.2)
                c.line([(q[2][0] * 0.5 + q[3][0] * 0.5, q[2][1] * 0.5 + q[3][1] * 0.5 - 6),
                        (q[2][0] * 0.4 + q[3][0] * 0.6, q[2][1] * 0.4 + q[3][1] * 0.6 - 6)], "#8C8070", 2)
    # ceiling light strip
    for k in range(40):  # ceiling panel seams and air vents, one per 0.6 m
        z = 0.5 + k * 0.6
        if z > END:
            break
        c.line([pa(-0.95, 2.03, z), pa(-0.6, 2.16, z), pa(0.6, 2.16, z), pa(0.95, 2.03, z)], "#CFC3B0", max(0.6, 4 / z))
        for sx in (-1, 1):
            v = pa(sx * 0.4, 2.16, z + 0.3)
            r = 30 / (z + 0.3)
            c.ellipse((v[0] - r, v[1] - r * 0.35, v[0] + r, v[1] + r * 0.35), "#B9AD9A")
    strip = [pa(-0.05, 2.16, 2.6), pa(0.05, 2.16, 2.6), pa(0.05, 2.16, END), pa(-0.05, 2.16, END)]
    c.poly(strip, "#FFF1D6")
    c.light("poly", strip, "#FFC98A", 0.22, blur=14)
    for sx in (-1, 1):  # warm cove light where the bins meet the ceiling
        cove = [pa(sx * 1.0, 2.0, 0.7), pa(sx * 0.93, 2.04, 0.7), pa(sx * 0.93, 2.04, END), pa(sx * 1.0, 2.0, END)]
        c.poly(cove, "#FFE3B0")
        c.light("poly", cove, "#FFB46A", 0.45, blur=30)
    # windows: dusk outside, light spilling in from the left
    for side, sx in (("L", -1), ("R", 1)):
        for k in range(12):
            z = ROWZ[k] + 0.25
            w = [pa(sx * 1.97, 1.36, z - 0.13), pa(sx * 1.97, 1.36, z + 0.13), pa(sx * 1.97, 1.0, z + 0.13),
                 pa(sx * 1.97, 1.0, z - 0.13)]
            xs = [p[0] for p in w]
            ys = [p[1] for p in w]
            box = (min(xs), min(ys), max(xs), max(ys))
            c.rrect(box, (box[2] - box[0]) * 0.45, "#7A6A62")
            inset = (box[0] + 1.5, box[1] + 1.5, box[2] - 1.5, box[3] - 1.5)
            c.rrect(inset, (box[2] - box[0]) * 0.4, grad=("#6E5BA6", "#FFB26B", (0, inset[1]), (0, inset[3])))
            if sx < 0:
                fl = pa(-1.4, 0.0, z)
                c.radial(fl[0], fl[1], 260 / z, 60 / z, "#FF9F5A", 0.22)
    # floor: carpet with the aisle runner
    fl = [pa(-1.72, 0.0, 0.6), pa(1.72, 0.0, 0.6), pa(1.72, 0.0, END), pa(-1.72, 0.0, END)]
    c.poly(fl, grad=("#2E3550", "#4A4A62", (0, 1920), (0, VPY)))
    run = [pa(-0.26, 0.0, 0.6), pa(0.26, 0.0, 0.6), pa(0.26, 0.0, END), pa(-0.26, 0.0, END)]
    c.poly(run, grad=("#3C4466", "#5B5873", (0, 1920), (0, VPY)))
    for k in range(60):  # woven motif along the runner
        z = 0.8 + k * 0.18
        for xw in (-0.13, 0.0, 0.13):
            p = pa(xw + (0.065 if k % 2 else 0.0), 0.0, z)
            r = 22 / z
            c.poly([(p[0] - r, p[1]), (p[0], p[1] - r * 0.35), (p[0] + r, p[1]), (p[0], p[1] + r * 0.35)], "#6A6684", 0.35)
    # who is where (aisle positions as Z): two sit-downs done at the back, a lift at row 4,
    # one waiting behind her (red path lights), one more walking in at the front
    seated = {(12, "A"): PINK, (12, "B"): PINK, (12, "E"): PINK, (11, "F"): PINK, (11, "C"): PINK, (11, "D"): PINK,
              (10, "A"): PINK, (10, "F"): PINK, (12, "D"): PINK, (10, "C"): PINK}
    walkers = [(ROWZ[4] + 0.1, "lift", PINK, 66, -0.42), (ROWZ[2] + 0.15, "wait", PINK, 61, 0.1),
               (ROWZ[7] + 0.2, "walk", PINK, 64, 0.0)]
    waits = {round(ROWZ[2] + 0.15, 2)}
    for k in range(48):  # path lights at the aisle edges
        z = 0.9 + k * 0.22
        red = any(abs(z - w) < 0.45 for w in waits)
        for sx in (-1, 1):
            p = pa(sx * 0.27, 0.0, z)
            r = max(1.2, 9 / z)
            col = RED if red else "#FFE7B8"
            c.ellipse((p[0] - r, p[1] - r * 0.5, p[0] + r, p[1] + r * 0.5), col)
            c.light("ellipse", (p[0] - 3 * r, p[1] - 1.5 * r, p[0] + 3 * r, p[1] + 1.5 * r), col, 0.5, blur=3 * r)
    draws = []
    SX = {"A": -1.38, "B": -0.93, "C": -0.48, "D": 0.48, "E": 0.93, "F": 1.38}
    for k in range(12):
        for s_, xw in SX.items():
            draws.append((ROWZ[k], "seat", (xw, ROWZ[k])))
            if (k + 1, s_) in seated:
                draws.append((ROWZ[k] - 0.01, "sit", (xw, ROWZ[k], seated[(k + 1, s_)], (k + 1) * 6 + ord(s_))))
    for z, pose, col, seed, xo in walkers:
        draws.append((z, pose, (z, col, seed, xo)))
    for z, kind, pay in sorted(draws, key=lambda d: -d[0]):
        if kind == "seat":
            seat_front(c, *pay)
        elif kind == "sit":
            xw, z_, col, seed = pay
            f = pa(xw, 0.0, z_ - 0.25)
            H = F * 1.72 / (z_ - 0.25)
            person_seated_front(c, f[0], f[1], H, col, seed, (pa(xw, 0.0, z_)[1] - pa(xw, 0.45, z_)[1]))
            seat_front(c, xw, z_, front_only=True)
        else:
            z_, col, seed, xo = pay
            f = pa(xo, 0.0, z_)
            H = F * 1.72 / z_
            person_back(c, f[0], f[1], H, col, seed, "lift" if kind == "lift" else "stand", bag=kind != "lift",
                        step=0.25 if kind == "walk" else 0.0)
    # dusk light: shafts from the left windows falling aft across the aisle, glow at each window
    for k in range(1, 10):
        z = ROWZ[k] + 0.25
        w0, w1 = pa(-1.97, 1.36, z - 0.12), pa(-1.97, 1.0, z + 0.12)
        f0, f1 = pa(0.2, 0.0, z + 1.2), pa(0.6, 0.0, z + 1.6)
        c.light("poly", [w0, (w0[0], w1[1]), f1, f0], "#FF9A55", 0.17, blur=28 / z * 3)
        wc = pa(-1.97, 1.18, z)
        c.radial(wc[0], wc[1], 120 / z * 3, 160 / z * 3, "#FF8C4A", 0.18)
        wc = pa(1.97, 1.18, z)
        c.radial(wc[0], wc[1], 90 / z * 3, 120 / z * 3, "#B48CFF", 0.10)
    rng = np.random.default_rng(4)
    for _ in range(140):  # dust in the sunlight
        z = rng.uniform(2.0, 9.0)
        p = pa(rng.uniform(-1.6, 0.4), rng.uniform(0.4, 1.9), z)
        r = rng.uniform(0.8, 2.2) * 4 / z
        c.light("ellipse", (p[0] - r, p[1] - r, p[0] + r, p[1] + r), "#FFD2A0", rng.uniform(0.3, 0.8), blur=r * 0.6)
    c.radial(80, 900, 700, 900, "#FF8A45", 0.13)       # the sunset side
    c.radial(1060, 900, 600, 900, "#6E7BFF", 0.06)     # cool fill from the far side
    c.bloom(225, 22, 0.45)
    c.grade(warm=(1.05, 0.99, 0.93), vignette=0.5, grain=4.0)
    return c.image()


def seat_front(c, xw, z, front_only=False):
    """One seat facing the camera: backrest with its headrest cover, cushion, armrest."""
    NAVY, NAVY_L, COVER = "#2B3854", "#41557E", "#D9D0C0"
    b0, b1 = pa(xw - 0.22, 1.12, z + 0.05), pa(xw + 0.22, 0.45, z + 0.05)
    lit = 1.08 if xw < 0 else 0.92
    if not front_only:
        c.rrect((b0[0], b0[1], b1[0], b1[1]), (b1[0] - b0[0]) * 0.18,
                grad=(shade(NAVY_L, lit), shade(NAVY, lit * 0.85), (0, b0[1]), (0, b1[1])))
        for hh in (0.62, 0.8):  # stitched panels in the fabric
            c.line([pa(xw - 0.19, hh, z + 0.045), pa(xw + 0.19, hh, z + 0.045)], shade(NAVY, lit * 0.7), max(0.8, 2.2 / z))
        c.line([pa(xw - 0.2, 1.08, z + 0.045), pa(xw - 0.2, 0.5, z + 0.045)], shade(NAVY_L, lit * 1.25), max(0.8, 2.5 / z),
               alpha=0.5)
        h0, h1 = pa(xw - 0.17, 1.1, z + 0.04), pa(xw + 0.17, 0.92, z + 0.04)
        c.rrect((h0[0], h0[1], h1[0], h1[1]), (h1[0] - h0[0]) * 0.2, shade(COVER, lit))
    # cushion toward the camera (drawn after a sitter: their thighs sit on it)
    q0, q1 = pa(xw - 0.22, 0.47, z - 0.4), pa(xw + 0.22, 0.42, z - 0.4)
    t0 = pa(xw - 0.22, 0.47, z)
    if not front_only:  # the cushion's front edge under the backrest, and the seat's legs
        e0, e1 = pa(xw - 0.21, 0.47, z + 0.04), pa(xw + 0.21, 0.4, z + 0.04)
        c.rrect((e0[0], e0[1], e1[0], e1[1]), 3, shade(NAVY, lit * 0.75))
        for lx in (-0.15, 0.15):
            l0, l1 = pa(xw + lx - 0.015, 0.4, z + 0.04), pa(xw + lx + 0.015, 0.0, z + 0.04)
            c.poly([l0, (l1[0], l0[1]), l1, (l0[0], l1[1])], "#1A1E2C")
    a0, a1 = pa(xw + 0.225, 0.66, z - 0.3), pa(xw + 0.24, 0.62, z)
    c.poly([a0, (a1[0], a0[1]), a1, (a0[0], a1[1])], "#232A40")



# ═══ race from above: the hangar at night, work lights, the two lines in the centre gap ════
import cabin as K
import race as RC

PX = 79.0                                  # px per metre
RCX = {"btf": 218.0, "random": 723.0}
RYF = 540.0                                # screen y of the cabin's front wall
CLOCK = 130


def rp(cxp, x, y):
    return (cxp + x * PX, RYF + (K.Y_FRONT - y) * PX)


def race_state(meth):
    tick = round(CLOCK / (414 if meth == "btf" else 284) * RC.duration(meth))
    sn = RC.run(meth)[tick]
    aisle = []
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        stowing = i == seat[0] and left is not None
        blocked = not stowing and i < K.ROWS and sn.aisle[i + 1] is not None
        aisle.append((i, seat, stowing, blocked))
    return sn.seated, aisle, sn.waiting


def person_top(c, x, y, shirt, seed, face=1, kind="stand", side=0):
    """From above: soft shadow, bag, shoulders with a lit edge, head with hair; face = +1 walks down the frame."""
    t = look_of(seed)
    c.ellipse((x - 12, y - 6, x + 26, y + 16), "#05060C", 0.35, blur=5)
    if kind in ("walk", "jam", "queue"):
        c.rrect((x + 13, y - 12 * face - 4, x + 25, y - 12 * face + 14), 3,
                grad=(shade(t["bag"], 1.3), shade(t["bag"], 0.8), (x + 13, 0), (x + 25, 0)))
    if kind == "stow":
        bx = x + side * 24
        c.rrect((bx - 12, y - 9, bx + 12, y + 9), 3, t["bag"])
        c.light("rrect", (bx - 15, y - 12, bx + 15, y + 12, 5), GOLD, 0.7, blur=6)
        for dy in (-6, 6):
            c.line([(x + side * 9, y + dy), (bx - side * 8, y + dy)], t["skin"], 4)
    for ax in (-1, 1):
        c.ellipse((x + ax * 14 - 4, y - 4 + face * 3, x + ax * 14 + 4, y + 4 + face * 3), t["skin"])
    c.rrect((x - 17, y - 9, x + 17, y + 9), 9, grad=(shade(shirt, 1.25), shade(shirt, 0.7), (x - 17, y - 9), (x + 17, y + 9)))
    hy = y + face * 2
    c.ellipse((x - 9, hy - 9, x + 9, hy + 9), t["skin"])
    if face > 0:
        c.ellipse((x - 9, hy - 10, x + 9, hy + 6), grad=(shade(t["hair"], 1.5), t["hair"], (x - 9, hy - 10), (x + 9, hy + 6)))
    else:
        c.ellipse((x - 9, hy - 6, x + 9, hy + 10), grad=(shade(t["hair"], 1.5), t["hair"], (x - 9, hy - 6), (x + 9, hy + 10)))
    if kind == "jam":
        c.light("ellipse", (x - 22, y + 12, x + 22, y + 22), RED, 0.9, blur=4)


def race():
    c = Canvas(bg="#1B1F2C")
    rng = np.random.default_rng(11)
    # polished hangar floor: slabs, worn paint, reflections of the lights
    c.poly([(0, 0), (1080, 0), (1080, 1920), (0, 1920)], grad=("#2A2F3F", "#171A26", (0, 0), (0, 1920)))
    for yy in range(-40, 1920, 260):
        c.line([(0, yy), (1080, yy + 30)], "#11131C", 2, alpha=0.6)
    for xx in (-150, 470, 1090):
        c.line([(xx, 0), (xx - 30, 1920)], "#11131C", 2, alpha=0.6)
    for xx in (22, 1058):
        c.line([(xx, 0), (xx, 1920)], "#C9A23A", 7, alpha=0.75)
    c.line([(60, 1830), (1020, 1830)], "#C9A23A", 6, alpha=0.6)
    for k in range(70):  # scuffs
        x0, y0 = rng.uniform(0, 1080), rng.uniform(0, 1920)
        c.line([(x0, y0), (x0 + rng.uniform(-60, 60), y0 + rng.uniform(-8, 8))], "#3A3F52", rng.uniform(1, 3), alpha=0.35)
    # work lights on stands: warm pools
    stands = [(40, 260), (1040, 300), (30, 1250), (1050, 1300), (1040, 1800)]
    for x, y in stands:
        c.radial(x, y, 620, 620, "#FFB46A", 0.35, power=2.2)
    c.radial(470, 900, 700, 1100, "#FFD9A6", 0.12, power=1.4)
    for meth, cxp in RCX.items():  # each fuselage: long shadow, shell, warm interior, seats, people
        top, bot = rp(cxp, 0, K.Y_FRONT)[1], rp(cxp, 0, K.Y_BACK)[1]
        l, r = cxp - 2.0 * PX, cxp + 2.0 * PX
        nose = [(cxp + 2.0 * PX * np.sin(a), top - 2.0 * PX * np.cos(a) ** 0.85) for a in np.linspace(-np.pi / 2, np.pi / 2, 36)]
        tt = np.linspace(0, 1, 24)
        half = 2.0 * (1 - 0.82 * tt ** 1.6)
        tail = [(cxp + half[i] * PX, bot + 2.4 * tt[i] * PX) for i in range(24)] + \
               [(cxp - half[i] * PX, bot + 2.4 * tt[i] * PX) for i in range(23, -1, -1)]
        shell = nose + tail
        for side in (-1, 1):  # wing roots, cut short (it is a test section): swept back
            w0 = cxp + side * 2.0 * PX
            span = (0.45 if (side > 0) == (meth == "btf") else 1.3) * PX
            yA, yB = rp(cxp, 0, 1.6)[1], rp(cxp, 0, -1.4)[1]
            wing = [(w0, yA), (w0 + side * span, yA + 0.5 * span), (w0 + side * span, yB + 0.2 * span), (w0, yB)]
            c.poly([(x + 30, y + 36) for x, y in wing], "#05060A", 0.5, blur=12)
            c.poly(wing, grad=("#C9CDD4", "#7D828C", (w0, yA), (w0 + side * span, yB)))
            c.line([wing[1], wing[2]], "#5A5F69", 3)
            for f in (0.35, 0.7):
                c.line([(w0, yA + (yB - yA) * f), (w0 + side * span, yA + 0.5 * span + (yB + 0.2 * span - yA - 0.5 * span) * f)],
                       "#9AA0AA", 1.5)
        c.poly([(x + 30, y + 36) for x, y in shell], "#05060A", 0.55, blur=16)
        c.poly(shell, grad=("#FBF6EC", "#9C978F", (l, 0), (r, 0)))
        c.poly(nose, grad=("#FFFFFF", "#B9B3A8", (l, top - 2 * PX), (r, top)))
        for k, a in enumerate(np.linspace(-0.75, 0.75, 4)):  # cockpit windows round the nose
            wx, wy = cxp + 1.45 * PX * np.sin(a), top - 1.55 * PX * np.cos(a) ** 0.85
            c.poly([(wx - 9, wy - 6), (wx + 9, wy - 6 + 3 * np.sign(a)), (wx + 8, wy + 6), (wx - 8, wy + 6 - 3 * np.sign(a))],
                   "#26344E")
        wall = 0.16 * PX
        inner = (l + wall, top - 0.1 * PX, r - wall, bot + 0.1 * PX)
        c.rrect(inner, 8, grad=("#4A4258", "#2E2C3E", (0, inner[1]), (0, inner[3])))
        c.radial(cxp, (top + bot) / 2, 1.9 * PX, (bot - top) * 0.6, "#FFB36B", 0.22)
        c.rrect((cxp - 0.24 * PX, inner[1], cxp + 0.24 * PX, inner[3]), 4, "#5E5470")
        for k in range(14):  # windows glowing out onto the floor
            yy = top + (0.35 + k * 0.8) * PX
            for side, xx in ((-1, l + wall / 2), (1, r - wall / 2)):
                c.rrect((xx - 2.5, yy, xx + 2.5, yy + 10), 2, "#FFD08A")
                c.light("ellipse", (xx + side * 4 - 16, yy - 4, xx + side * 4 + 16, yy + 16), "#FF9F4A", 0.25, blur=8)
        door = 1 if meth == "btf" else -1
        dx = r if door > 0 else l
        dy0, dy1 = rp(cxp, 0, 5.95)[1], rp(cxp, 0, 5.3)[1]
        c.rrect((dx - wall, dy0, dx + 2, dy1) if door > 0 else (dx - 2, dy0, dx + wall, dy1), 2, "#5E5470")
        sx0 = dx if door > 0 else dx - 0.85 * PX  # the airstair, its steps catching the light
        c.rrect((sx0, dy0 - 4, sx0 + 0.85 * PX, dy1 + 4), 4, grad=("#8B909C", "#4D525E", (sx0, 0), (sx0 + 0.85 * PX, 0)))
        for k in range(5):
            xx = sx0 + (k + 0.5) * 0.85 * PX / 5
            c.line([(xx, dy0), (xx, dy1)], "#B4B9C4", 2)
        seated, aisle, waiting = race_state(meth)
        stows = {(-1 if s[1] in "ABC" else 1, i) for i, s, st, b in aisle if st}
        for side in (-1, 1):
            for r_ in range(1, K.ROWS + 1):
                if (side, r_) in stows:
                    a_, b_ = rp(cxp, side * 1.62 - 0.14, K.row_y(r_) + 0.38), rp(cxp, side * 1.62 + 0.14, K.row_y(r_) - 0.38)
                    c.rrect((a_[0], a_[1], b_[0], b_[1]), 4, GOLD)
                    c.light("rrect", (a_[0] - 10, a_[1] - 10, b_[0] + 10, b_[1] + 10, 8), GOLD, 0.6, blur=10)
        sset = {s: True for s in seated}
        for r_ in range(1, K.ROWS + 1):
            for s_ in "ABCDEF":
                x, y, _ = K.seat_pos(r_, s_)
                cx_, cy_ = rp(cxp, x, y)
                w2, h2 = 0.21 * PX, 0.25 * PX
                c.ellipse((cx_ - w2, cy_ - h2 + 4, cx_ + w2 + 4, cy_ + h2 + 8), "#0B0C14", 0.4, blur=3)
                c.rrect((cx_ - w2, cy_ - h2, cx_ + w2, cy_ + h2), 6, grad=("#4A5E8C", "#26314C", (0, cy_ - h2), (0, cy_ + h2)))
                c.rrect((cx_ - w2, cy_ + h2 * 0.3, cx_ + w2, cy_ + h2), 5, "#25304A")
                c.rrect((cx_ - w2 * 0.55, cy_ + h2 * 0.45, cx_ + w2 * 0.55, cy_ + h2 * 0.85), 3, "#D8CFBE")
                if (r_, s_) in sset:
                    person_top(c, cx_, cy_ - 2, RC.shirt((r_, s_)), RC.seed_of((r_, s_)), face=-1, kind="sit")
        for i, seat, st, blocked in aisle:
            y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
            side = -1 if seat[1] in "ABC" else 1
            p = rp(cxp, side * 0.06 if st else 0.0, y)
            person_top(c, *p, RC.shirt(seat), RC.seed_of(seat), 1, "stow" if st else ("jam" if blocked else "walk"), side)
        lane = (430.0 if meth == "btf" else 511.0)
        pts = [(sx0 + 0.42 * PX, (dy0 + dy1) / 2)] + [(lane + 3 * np.sin(k * 1.7), (dy0 + dy1) / 2 + 30 + 49 * k) for k in range(1, 40)]
        for k, seat in enumerate(waiting[:len(pts)]):
            x, y = pts[k]
            if y > 1960:
                break
            person_top(c, x, y, RC.shirt(seat), RC.seed_of(seat), -1, "queue")
    for x, y in stands:  # the stands themselves, lamp heads glowing
        for a in (0.3, 2.4, 4.5):
            c.line([(x, y), (x + 34 * np.cos(a), y + 34 * np.sin(a))], "#2A2D36", 4)
        c.ellipse((x - 13, y - 13, x + 13, y + 13), "#FFF1D0")
        c.light("ellipse", (x - 40, y - 40, x + 40, y + 40), "#FFC27A", 0.9, blur=18)
    for meth, name in (("btf", "BACK TO FRONT"), ("random", "RANDOM")):
        gate_sign_flat(c, RCX[meth], 190, name, "2:10")
    c.bloom(215, 20, 0.5)
    c.grade(warm=(1.04, 1.0, 0.95), vignette=0.5, grain=4.0, split=0.25)
    return c.image()


def gate_sign_flat(c, cx, y, name, clock, w=300):
    """The gate sign, hanging over the cabin's nose: name in sign yellow, a glowing amber clock."""
    h = w * 0.38
    x0 = cx - w / 2
    c.rrect((x0 + 14, y + 18, x0 + w + 14, y + h + 18), 8, "#000000", 0.5, blur=12)
    c.line([(x0 + 30, y - 200), (x0 + 30, y)], "#3A3E48", 3)
    c.line([(x0 + w - 30, y - 200), (x0 + w - 30, y)], "#3A3E48", 3)
    c.rrect((x0, y, x0 + w, y + h), 8, grad=("#2E3138", "#1B1D22", (0, y), (0, y + h)))
    c.text((x0 + 18, y + h * 0.22), name, font(w * 0.072), X["sign"]["ink"], anchor="lm")
    c.rrect((x0 + 14, y + h * 0.42, x0 + w - 14, y + h - 12), 4, "#0A0A0C")
    c.text((cx, y + h * 0.71), clock, font(w * 0.15, "Bold SemiCondensed"), "#FFC43C", glow=6)


# ═══ bin close-up: side view across the aisle, the bag going up into the gold-lit bin ════
def person_side(c, fx, fy, H, shirt, seed, facing=1, pose="lift"):
    t = look_of(seed)
    s = facing
    c.ellipse((fx - 0.22 * H, fy - 0.02 * H, fx + 0.22 * H, fy + 0.025 * H), "#0E0F1A", 0.35, blur=0.02 * H)
    for k, col in ((0, shade(t["legs"], 0.8)), (1, t["legs"])):
        off = (k - 0.5) * 0.05 * H
        c.rrect((fx + off - 0.045 * H, fy - 0.47 * H, fx + off + 0.045 * H, fy - 0.02 * H), 0.03 * H, col)
        c.rrect((fx + off - 0.05 * H + s * 0.02 * H, fy - 0.045 * H, fx + off + 0.06 * H + s * 0.03 * H, fy), 0.02 * H, "#1C1C22")
    top, waist = fy - 0.81 * H, fy - 0.46 * H
    torso = [(fx - 0.075 * H, top), (fx + 0.07 * H, top), (fx + s * 0.02 * H + 0.075 * H, top + 0.15 * H),
             (fx + 0.065 * H, waist), (fx - 0.07 * H, waist), (fx - 0.085 * H, top + 0.15 * H)]
    if s < 0:
        torso = [(2 * fx - x, y) for x, y in torso]
    hx, hy = fx + s * 0.02 * H, top - 0.1 * H
    if pose == "lift":
        sh = (fx, top + 0.04 * H)
        hand = (fx + s * 0.16 * H, fy - 1.14 * H)
        c.line([sh, hand], shade(t["skin"], 0.85), 0.05 * H)
    c.poly(torso, grad=(shade(shirt, 1.2), shade(shirt, 0.75), (fx - s * 0.08 * H, top), (fx + s * 0.08 * H, waist)))
    c.rrect((fx - 0.025 * H, top - 0.04 * H, fx + 0.03 * H, top + 0.01 * H), 0.01 * H, shade(t["skin"], 0.8))
    c.ellipse((hx - 0.06 * H, hy - 0.068 * H, hx + 0.06 * H, hy + 0.068 * H), t["skin"])
    c.ellipse((hx + s * 0.045 * H - 0.015 * H, hy - 0.005 * H, hx + s * 0.045 * H + 0.03 * H, hy + 0.02 * H), shade(t["skin"], 0.95))
    c.poly([(hx - s * 0.065 * H, hy + 0.04 * H), (hx - s * 0.07 * H, hy - 0.03 * H), (hx - s * 0.02 * H, hy - 0.08 * H),
            (hx + s * 0.05 * H, hy - 0.07 * H), (hx + s * 0.065 * H, hy - 0.03 * H), (hx + s * 0.01 * H, hy - 0.04 * H),
            (hx - s * 0.02 * H, hy + 0.02 * H)], t["hair"])
    if t["long"]:
        c.rrect((hx - s * 0.07 * H - 0.02 * H, hy - 0.03 * H, hx - s * 0.03 * H + 0.02 * H, hy + 0.14 * H), 0.02 * H, t["hair"])
    if pose == "lift":
        sh = (fx + s * 0.01 * H, top + 0.04 * H)
        hand = (fx + s * 0.2 * H, fy - 1.12 * H)
        c.line([sh, hand], t["skin"], 0.05 * H)
        c.line([sh, (sh[0] + (hand[0] - sh[0]) * 0.3, sh[1] + (hand[1] - sh[1]) * 0.3)], shade(shirt, 0.9), 0.06 * H)
    else:  # waiting, arms down, bag handle in the hand
        c.line([(fx, top + 0.04 * H), (fx + s * 0.03 * H, fy - 0.48 * H)], t["skin"], 0.05 * H)
        bx = fx + s * 0.13 * H
        c.rrect((bx - 0.09 * H, fy - 0.36 * H, bx + 0.09 * H, fy - 0.02 * H), 0.03 * H,
                grad=(shade(t["bag"], 1.25), shade(t["bag"], 0.75), (bx - 0.09 * H, 0), (bx + 0.09 * H, 0)))
        c.line([(bx - s * 0.05 * H, fy - 0.36 * H), (fx + s * 0.04 * H, fy - 0.48 * H)], "#2A2A30", 0.012 * H)


def bin_():
    c = Canvas(bg="#2A2433")
    H = 1180.0                       # a person's height in px: we are close
    FY = 1720.0                      # the aisle floor line
    # far wall of the cabin: windows full of sunset, then the bins above
    c.poly([(0, 0), (1080, 0), (1080, 1920), (0, 1920)], grad=("#CDBDA6", "#8E7F6E", (0, 300), (0, 1500)))
    for k, wx in enumerate((-120, 330, 780)):
        box = (wx + 60, 820, wx + 250, 1110)
        c.rrect((box[0] - 14, box[1] - 14, box[2] + 14, box[3] + 14), 80, "#D7C8B2")
        c.rrect(box, 72, grad=("#5B4C9C", "#FF9D5C", (0, box[1]), (0, box[3])))
        c.ellipse((box[0] + 40, box[3] - 120, box[0] + 150, box[3] - 10), "#FFE2A8", 0.9, blur=10)  # the sun low
        c.poly([(box[0], box[3] - 60), (box[2], box[3] - 100), (box[2], box[3]), (box[0], box[3])], "#3B2E58", 0.8)
        c.light("rrect", (box[0] - 30, box[1] - 30, box[2] + 30, box[3] + 30, 90), "#FF9A55", 0.14, blur=30)
        c.light("poly", [(box[0], box[1]), (box[2], box[1]), (box[2] + 520, 1920), (box[0] + 380, 1920)], "#FF9A55", 0.05, blur=40)
    # the overhead bin: a long body along the top, one door swung up, gold light inside
    c.rrect((-40, 300, 1120, 640), 30, grad=("#E6DDD0", "#AFA493", (0, 300), (0, 640)))
    c.rrect((-40, 600, 1120, 660), 20, "#B9AE9C")
    open0, open1 = 330, 860
    c.rrect((open0, 340, open1, 630), 14, grad=("#FFD36A", "#B8741A", (0, 340), (0, 630)))
    c.light("rrect", (open0 - 40, 320, open1 + 40, 680, 40), GOLD, 0.22, blur=40)
    c.rrect((open0 + 40, 470, open0 + 230, 625), 14, grad=("#6B2430", "#3A1218", (0, 470), (0, 625)))  # a bag already in
    c.poly([(open0, 300), (open1, 300), (open1 - 40, 150), (open0 + 40, 150)], grad=("#FBF7F0", "#D8CFC2", (0, 300), (0, 150)))
    for x in (0, 1080 - 10):
        c.line([(x + 5, 300), (x + 5, 640)], "#B9AE9C", 3)
    c.text((open1 - 40, 620), "14", font(34), "#4A4238", anchor="rb")
    # headrests of the row in front, lower edge (the seats we look across)
    for k, sx in enumerate((-60, 250, 560, 870)):
        c.rrect((sx, 1460, sx + 270, 1960), 60, grad=("#41557E", "#1E2740", (0, 1460), (0, 1900)))
        c.rrect((sx + 40, 1480, sx + 230, 1600), 36, "#D9D0C0")
    # the aisle: the waiting passenger (red path lights), then the one lifting the bag
    person_side(c, 140, FY, H * 0.92, PINK, 61, facing=1, pose="wait")
    for k in range(6):
        x = 40 + k * 70
        c.ellipse((x - 9, FY + 26, x + 9, FY + 36), RED)
        c.light("ellipse", (x - 40, FY + 10, x + 40, FY + 52), RED, 0.6, blur=14)
    person_side(c, 560, FY + 30, H, PINK, 66, facing=1, pose="lift")
    # the bag in her hands, going in
    bx0, by0 = 520, 360
    c.rrect((bx0, by0, bx0 + 330, by0 + 210), 36, grad=("#3B5A8A", "#1C2B48", (0, by0), (0, by0 + 210)))
    c.rrect((bx0 + 20, by0 + 18, bx0 + 310, by0 + 40), 10, "#5A7BB0")
    c.light("rrect", (bx0, by0, bx0 + 330, by0 + 30, 20), GOLD, 0.25, blur=12)
    c.radial(560, 900, 600, 900, "#FF8A45", 0.06)
    c.bloom(240, 26, 0.3)
    c.grade(warm=(1.04, 0.99, 0.94), vignette=0.5, grain=4.0)
    return c.image()

from people2d import person_back, person_seated_front, person_side  # the polished people

if __name__ == "__main__":
    which = sys.argv[1:] or ["aisle"]
    for w in which:
        im = globals()[w]()
        out = HERE / f"flat_{w.strip('_')}.png"
        im.save(out)
        print(out)
