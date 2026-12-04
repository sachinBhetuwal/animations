"""S07 · Your feed (B07.1-B07.4, from 46.45 s): the term writes over the armoured survivor and
three empty planes drift behind it; the bomber pulls up at the lens, its underside fills the frame,
and behind it is the night studio. The clock swings in, ON AIR lights; the speaker rises into the
warm light, headphones on, nods to the mic while the clock spins to 4:00; the others rise out of the
dark behind and lose their light; the mic snaps back to the one; and the bomber comes over our
shoulder, covers the studio and flies on into the first frame of the video.

Three sets, one on stage at a time: S06's sky (`S6.Armour`), the approved still's studio
(`studio.py`, board/lookdev.HeroS07) and the hook's stage (`common.Stage`) for the loop. They are
swapped on a frame the bomber covers completely. Both transitions are the user's choice of
2026-11-26 ("Bomber wipes", "Bomber wipes back"). s is the time since the scene's start.
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import common as C  # sets the render profile (before manimgx) and blocks new Gemini requests
import kit.short as ks
import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation, Slerp

import figures as P
import lookdev as D
import s05_lost as S5  # after editing it or s06_armour, render with --force
import s06_armour as S6
import studio as S
import world as W
from kit import layout, three

DEG = C.DEG
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then
SCALE = S5.SCALE

# ── times (s = seconds into the scene; words from build/readthrough.json) ──────────────────
STARTS = {"B07.1": 0.0, "B07.2": 3.50, "B07.3": 6.15, "B07.4": 8.45}
END = 10.60  # the last frame; a short breath after "podcast" for the bomber to arrive
LOOP = END + 1 / 30  # the video's time 0, as this scene counts: the frame after the last
TERM = (0.43, 1.00)  # "survivorship bias" writes
TERM_OFF = (3.45, 3.80)
# born, x, y, how far (in the survivor's distance), and where each goes as the survivor comes at us
GHOSTS = ((0.43, 215, 585, 2.2, (-900, -330)), (0.55, 860, 545, 2.4, (900, -330)), (0.67, 520, 435, 3.0, (-1150, -60)))
LEAVE_GHOSTS = (1.40, 1.98)
W0, SW1 = 1.50, 68 / 30  # the bomber pulls up; the frame the studio is first behind it
CLOCK_IN = (2.36, 3.02)
ON_AIR = ((2.80, 2.87), (2.95, 9.50), (9.57, 9.66), (9.72, 99.0))  # lit between these
RISE = (3.52, 4.12)  # "millionaire"
PHONES = (3.86, 4.18)
SPIN = (4.58, 5.38)  # "waking up at 4 AM": the hands run to 4:00
NOD = 4.16  # "swears": one clear nod to the mic
CLOSE_UP = (4.36, 4.98, 5.80, 6.46)  # in on the clock while it runs and rings, and out again
BELLS = (5.36, 6.05)
ROWS = (6.36, 6.62, 6.88)  # "many": front row first
DRAIN = (8.32, 8.07, 7.82)  # "went broke": their light goes out in three hard steps, back row first (front, mid, back)
SINK = (8.56, 8.70, 8.84)  # "Nobody": they drop behind the table, front row first (each takes SINKS s, SUNK units down)
SINKS, SUNK = 0.52, 1.8
REACH = (6.50, 7.70, 8.50, 8.95)  # the mic turns away to the others, and whips back on "Nobody"
RUSH = 1.3  # s of extra cloud drift at the start, dying away: S06's rush does not stop dead
L0, SW2 = 9.62, 300 / 30  # the bomber over our shoulder; the frame the sky is first behind it

# the part of the fuselage that crosses the middle of the lens, going out and coming back
ANCHOR = np.array([0.0, -0.20, 0.0])
BACK = np.array([0.0, 0.10, 0.0])
UNDER = np.array([[-1.0, 0, 0], [0, 1.0, 0], [0, 0, 1.0]])  # in (right, up, ahead): belly to us, nose up
OVER = np.array([[1.0, 0, 0], [0, 1.0, 0], [0, 0, -1.0]])  # its back to us, nose up
OVER_K = 13.5  # frame units to one of its own as it fills the frame on the way back
# on the way back it is headed up and to the right, as in the first frame, so the glass nose passes beside the lens
HEADING = math.radians(38)
OVER = np.array([[math.cos(HEADING), math.sin(HEADING), 0], [-math.sin(HEADING), math.cos(HEADING), 0], [0, 0, 1.0]]) @ OVER
LAMPS = (("#FFE4C2", 2.6, (-0.9, 0.7, -1.0)), ("#8FB2FF", 1.5, (1.0, -0.6, -0.8)))  # colour, power, place by the aim


def path(*keys):
    """A smooth monotone-between-keys curve through (time, value) pairs, held at both ends."""
    t, v = np.array(keys, float).T
    f = PchipInterpolator(t, v)
    return lambda s: float(f(min(max(s, t[0]), t[-1])))


def bump(s, at, long):
    u = (s - at) / long
    return math.sin(math.pi * u) ** 2 if 0 < u < 1 else 0.0


def seen(view, M, anchor):
    """Where the camera `view` draws the anchor of an aircraft at M: x, y in frame units, and how
    many frame units one of its own units covers there."""
    phi, theta, fpu, eye = view
    right, up, fwd = W.cam_basis(phi, theta)
    rel = M[:, :3] @ anchor + M[:, 3] - eye
    d = float(rel @ fwd)
    return fpu * float(rel @ right) / d, fpu * float(rel @ up) / d, fpu / d


def placed(view, x, y, k, R, anchor):
    """The other way: the transform that draws the anchor at (x, y), k units to one, turned R."""
    phi, theta, fpu, eye = view
    right, up, fwd = W.cam_basis(phi, theta)
    p = eye + fwd * fpu / k + (right * x + up * y) / k
    return np.column_stack([R, p - R @ anchor])


def turned_to(view, local):
    """A world rotation from one given in the camera's (right, up, ahead)."""
    return np.column_stack(W.cam_basis(view[0], view[1])) @ local


def between(a, b, u):
    return Slerp([0, 1], Rotation.from_matrix([a, b]))(clip(u)).as_matrix()


class Grab:
    """Takes what a builder would add to the scene."""

    def __init__(self):
        self.items = []

    def add(self, *mobs):
        self.items += list(mobs)


def normals(V, F) -> np.ndarray:
    """Outward unit normals at the vertices of a closed-enough mesh."""
    face = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], face)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    return N if np.sum((V - V.mean(0)) * N) > 0 else -N


def edge_colours(N, toward) -> np.ndarray:
    """A warm key from `toward` as it shows on an edge: white-gold where it faces the light,
    deeper gold as it turns off, nothing on the far side."""
    L = np.asarray(toward, float) / np.linalg.norm(toward)
    w = np.clip((N @ L + 0.30) / 1.05, 0, 1)
    col = lerp(W.rgb("#FF9A1F"), W.rgb("#FFE08A"), np.clip(w * 1.5 - 0.5, 0, 1)[:, None])
    return np.c_[col, np.clip(w * 1.6, 0, 1)]


def behind(M, far, eye=S.EYE) -> np.ndarray:
    """M, then `far` of the way farther from the eye: drawn in the same place, but behind. A
    slightly swollen copy of a thing moved so shows only as a bright edge round it."""
    eye = np.asarray(eye, float)
    return np.column_stack([(1 + far) * M[:, :3], (1 + far) * M[:, 3] - far * eye])


class Figure:
    """A silhouette that moves, bends its head and changes light without new data each frame (a
    frame's own copy of every vertex ran the machine out of memory). The vertices that bend are a
    mesh of their own; each bend and each shade is made once, in steps, and used again; moving is a
    transform of the same data."""

    def __init__(self, mob, weight=None, pivot=None, axis=None, key_from=None):
        V, col = np.array(mob.points, float), np.array(mob._vertex_colors, float)
        F = np.array(mob.triangles).reshape(-1, 3)
        weight = np.zeros(len(V)) if weight is None else np.asarray(weight, float)
        self.pivot = pivot
        self.axis = None if axis is None else np.asarray(axis, float) / np.linalg.norm(axis)
        moving = (weight[F] > 0).any(1)
        self.parts, self.rims = [], []
        N = None if key_from is None else normals(V, F)
        for faces in (F[~moving], F[moving]):
            if not len(faces):
                continue
            used, index = np.unique(faces, return_inverse=True)
            part = m.MeshMobject(V[used], index.reshape(-1, 3), vertex_colors=col[used])
            self.parts.append(dict(mob=part, V=V[used], col=col[used], w=weight[used], bends=bool(weight[used].any()),
                                   shapes={0: part._geometry}, paints={}))
            if N is not None:
                swollen = V[used] + N[used] * 0.042
                colours = edge_colours(N[used], key_from)
                rim = m.MeshMobject(swollen, index.reshape(-1, 3), vertex_colors=colours)
                self.rims.append(dict(mob=rim, V=swollen, col=colours, w=weight[used], bends=bool(weight[used].any()),
                                      shapes={0: rim._geometry}, paints={}))
        self.edges = m.Group(*[p["mob"] for p in self.rims])
        self.group = m.Group(*[p["mob"] for p in self.parts])
        lo, hi = np.percentile(col[:, :3].mean(1), (45, 98))
        for p in self.parts:  # where the baked light catches its edges
            p["rim"] = np.clip((p["col"][:, :3].mean(1) - lo) / max(hi - lo, 1e-6), 0, 1)[:, None] ** 1.2

    def bent(self, p, degrees):
        if degrees not in p["shapes"]:
            rel = p["V"] - self.pivot
            a = (math.radians(degrees) * p["w"])[:, None]
            cos, sin = np.cos(a), np.sin(a)
            p["mob"].points = (self.pivot + rel * cos + np.cross(self.axis, rel) * sin
                               + self.axis * (rel @ self.axis)[:, None] * (1 - cos))
            p["shapes"][degrees] = p["mob"]._geometry
        return p["shapes"][degrees]

    def pose(self, shift=(0.0, 0.0, 0.0), bend=0.0, light=1.0, flat=None, f=0.0, gold=0.0):
        """`gold`: how far it is warmly lit, edges and body (its `key_from` side)."""
        step = int(round(bend))  # degrees
        shade = (int(round(light * 24)), int(round(f * 16)), int(round(gold * 8)))
        move = affine(shift=shift)
        for p in self.parts:
            p["mob"]._geometry = self.bent(p, step if p["bends"] else 0).transformed(move)
            if shade not in p["paints"]:
                col = p["col"].copy()
                col[:, :3] *= shade[0] / 24
                warm = W.rgb("#B8742E")[None] * (0.20 + 0.62 * p["rim"]) * shade[2] / 8
                col[:, :3] = np.clip(col[:, :3] + warm, 0, 1)
                if flat is not None:
                    col[:, :3] = col[:, :3] * (1 - shade[1] / 16) + W.rgb(flat)[None] * (shade[1] / 16)
                p["paints"][shade] = p["mob"].paint.but(fill=col)
            p["mob"].paint = p["paints"][shade]
        if shade[2]:
            far = behind(move, 0.030)
            for p in self.rims:
                p["mob"]._geometry = self.bent(p, step if p["bends"] else 0).transformed(far)
                if shade[2] not in p["paints"]:
                    col = p["col"].copy()
                    col[:, 3] *= shade[2] / 8
                    p["paints"][shade[2]] = p["mob"].paint.but(fill=col)
                p["mob"].paint = p["paints"][shade[2]]


def panelled(im, doors=False) -> Image.Image:
    """Seams and rivets on a picture of the whole airframe seen from above (twice the paint's
    size), where the paint has them, drawn soft so nothing steps when the lens is close."""
    w, h = im.size
    u = lambda x: (x + W.TEX_X) / (2 * W.TEX_X) * w
    v = lambda y: (W.TEX_Y1 - y) / (W.TEX_Y1 - W.TEX_Y0) * h
    over = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(over)

    def seam(p0, p1):
        d.line([p0, p1], fill=(22, 26, 14, 190), width=7)
        d.line([(p0[0] + 6, p0[1] + 6), (p1[0] + 6, p1[1] + 6)], fill=(214, 216, 170, 110), width=4)
        n = max(int(np.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 30), 1)
        for k in range(n + 1):
            x, y = p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n
            d.ellipse([x - 5, y + 13, x + 5, y + 23], fill=(20, 22, 12, 170))
            d.ellipse([x - 4, y + 13, x + 2, y + 19], fill=(205, 208, 165, 130))

    for side in (1, -1):
        for frac in (0.22, 0.48, 0.70):
            pts = [(u(side * x), v(le - c * frac)) for x, le, c, *_ in W.WING[:5]]
            for p0, p1 in zip(pts, pts[1:]):
                seam(p0, p1)
        for x in (0.30, 0.62, 0.95, 1.55, 1.9, 2.35, 2.75):
            le, c = np.interp(x, W.WING[:, 0], W.WING[:, 1]), np.interp(x, W.WING[:, 0], W.WING[:, 2])
            seam((u(side * x), v(le - 0.03)), (u(side * x), v(le - c + 0.02)))
        if doors:  # bay doors and hatches
            for y0 in (-1.55, -0.62, 0.42, 1.18):
                x0, x1 = sorted((u(side * 0.03), u(side * 0.19)))
                d.rounded_rectangle([x0, v(y0 + 0.34), x1, v(y0)], 18, outline=(18, 22, 12, 210), width=8)
        else:  # control surfaces and the black de-icer boot along the leading edge
            d.line([(u(side * 1.55), v(-0.22)), (u(side * 2.95), v(-0.08))], fill=(10, 12, 6, 230), width=12)
            d.line([(u(side * 0.4), v(-0.30)), (u(side * 0.82), v(-0.26))], fill=(10, 12, 6, 230), width=12)
            edge = [(x, le) for x, le, *_ in W.WING if x > 0.4]
            inner = [(x, le - max(0.07 * c, 0.025)) for x, le, c, *_ in W.WING if x > 0.4]
            d.polygon([(u(side * x), v(y)) for x, y in edge + inner[::-1]], fill=(16, 17, 18, 235))
    for y in np.arange(-2.4, 2.1, 0.32):
        rx = float(np.interp(y, W.FUSE[:, 0], W.FUSE[:, 1]))
        seam((u(-rx), v(y)), (u(rx), v(y)))
    for side in (1, -1):  # the engine nacelles: ring seams, long seams and the cowl flaps
        ex = side * W.ENG_X
        for y in (-0.18, 0.14, 0.48, 0.78, 1.02, 1.22):
            r = float(W.nacelle_profile(y)[0])
            seam((u(ex - r), v(y)), (u(ex + r), v(y)))
        for dx in (-0.17, 0.0, 0.17):
            seam((u(ex + dx), v(-0.05)), (u(ex + dx), v(0.76)))
        for dx in np.arange(-0.28, 0.29, 0.08):
            seam((u(ex + dx), v(0.78)), (u(ex + dx), v(0.92)))
    for fr in (0.45, 0.72):  # the tailplane
        y = W.TAIL_Y + 0.3 - 0.55 * fr
        seam((u(-1.1), v(y)), (u(1.1), v(y)))
    for x in np.arange(-0.9, 0.91, 0.30):
        seam((u(x), v(W.TAIL_Y + 0.27)), (u(x), v(W.TAIL_Y - 0.25)))
    if not doors:  # the anti-glare panel ahead of the glass
        d.polygon([(u(x), v(y)) for x, y in ((-0.12, 2.0), (0.12, 2.0), (0.19, 1.55), (-0.19, 1.55))], fill=(18, 20, 16, 235))
    return Image.alpha_composite(im, over).filter(ImageFilter.GaussianBlur(1.2))


def belly_paint() -> np.ndarray:
    """The underside, clean and twice as fine as the top: no patches or chips."""
    w, h = 2 * W.TW, 2 * W.TH
    tone = (W.fbm(h, w, 512, 701) - 0.5) * 0.30 + (W.fbm(h, w, 48, 702) - 0.5) * 0.12
    a = np.clip(W.rgb("#646C45")[None, None] * (1 + tone)[..., None], 0, 1)
    return W.frozen(np.asarray(panelled(Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA"), doors=True)))


def add_belly(craft) -> None:
    """Give the faces that look down their own clean paint (the top's patches and chips are
    projected straight through onto them)."""
    tex = belly_paint()
    for leaf, rest in list(craft.body.rest):
        paint = getattr(leaf.paint, "texture", None)
        if paint is None or paint.shape[:2] != (W.TH, W.TW) or getattr(leaf, "uvs", None) is None:
            continue
        now, leaf._geometry = leaf._geometry, rest
        V, F = np.array(leaf.points), np.array(leaf.triangles).reshape(-1, 3)
        n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        # the mesh's own winding: faces that point one way up sit higher than those that point the other
        high = lambda side: np.average(V[F[side]].mean(1)[:, 2], weights=np.abs(n[side, 2]) + 1e-12)
        out = np.sign(high(n[:, 2] > 0) - high(n[:, 2] < 0)) if (n[:, 2] > 0).any() and (n[:, 2] < 0).any() else 1.0
        down = out * n[:, 2] < -0.25 * np.maximum(np.linalg.norm(n, axis=1), 1e-12)
        if down.any():
            under = W.textured(V, F[down], np.array(leaf.uvs), tex, roughness=0.42, reflectance=0.55)
            leaf.triangles = F[~down]
            craft.mob.add(under)  # what the craft shows
            craft.body.rest.append((under, under._geometry))
        leaf._geometry = now


def soft_paint(tex) -> np.ndarray:
    """The top's paint for the pass close by: its tones and soot kept, its small patches and chips
    smoothed away, and the seams drawn afresh at twice the size."""
    im = Image.fromarray(np.asarray(tex)).filter(ImageFilter.GaussianBlur(11))
    return W.frozen(np.asarray(panelled(im.resize((im.width * 2, im.height * 2), Image.BILINEAR).convert("RGBA"))))


def close_parts() -> list:
    """What the pass close by needs and the far views do not: a banded, seamed spinner on each
    engine and the dorsal turret's frame, gun ring and slots."""
    parts, metal = [], dict(metallic=0.15, roughness=0.5, reflectance=0.6)
    a = np.linspace(0, 2 * np.pi, 40)
    for side in (1, -1):
        x = side * W.ENG_X
        for y, r, thick in ((1.362, 0.0705, 0.0045), (1.452, 0.056, 0.0035), (1.34, 0.093, 0.008)):
            ring = np.c_[x + r * np.cos(a), np.full(40, y), W.ENG_Z + r * np.sin(a)]
            parts.append(W.solid(W._tube_mesh(ring, thick), "#2A2D30", **metal))
        parts.append(W.solid(W.revolve(x, W.ENG_Z, [(1.382, 0.0712), (1.425, 0.0650)], caps=False), "#C8452F", **metal))
    c, size = np.array([0.0, -0.55, 0.34]), np.array([0.17, 0.19, 0.17]) * 1.025
    frame = []
    for turn in np.linspace(0, 2 * np.pi, 9)[:-1] + np.pi / 8:
        e = np.linspace(0.0, np.pi / 2 - 0.05, 16)
        arc = c + size * np.c_[np.cos(turn) * np.cos(e), np.sin(turn) * np.cos(e), np.sin(e)]
        frame.append(W._tube_mesh(arc, 0.0075))
    for e, thick in ((0.02, 0.020), (0.72, 0.0075), (1.50, 0.012)):
        ring = c + size * np.c_[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.full(40, np.sin(e))]
        frame.append(W._tube_mesh(ring, thick))
    parts.append(W.solid(frame, "#6A7248", **metal))
    for dx in (-0.055, 0.055):  # the guns' sleeves
        parts.append(W.solid(W._tube_mesh([[dx, -0.66, 0.438], [dx, -0.86, 0.446]], 0.026), "#3A3F2C", **metal))
    return parts


def chair(at, eye) -> m.MeshMobject:
    """The empty chair: a padded back in three rolls, a headrest on two stems, arms on posts."""

    def field(p):
        b = P.turned(p, P.BODY_TURN)
        d = None
        for z, high, wide in ((0.92, 0.30, 0.80), (1.52, 0.31, 0.82), (2.10, 0.28, 0.74)):  # the rolls
            roll = P.rounded_box(b, (0, 0.76, z), (wide, 0.17, high), 0.16)
            d = roll if d is None else np.minimum(d, roll)
        d = np.minimum(d, P.rounded_box(b, (0, 0.86, 1.45), (0.62, 0.08, 0.95), 0.07))  # the shell behind
        d = np.minimum(d, P.rounded_box(b, (0, 0.74, 2.76), (0.44, 0.15, 0.19), 0.14))
        for s in (-1, 1):
            d = np.minimum(d, P.cone(b, (s * 0.2, 0.80, 2.30), (s * 0.2, 0.78, 2.64), 0.045, 0.045))
            d = np.minimum(d, P.chain(b, [(s * 0.80, 0.72, 1.32), (s * 1.08, 0.45, 1.24), (s * 1.08, -0.18, 1.20)], [0.075, 0.095, 0.105], 0.05))
            d = np.minimum(d, P.cone(b, (s * 1.08, -0.02, 1.20), (s * 1.02, 0.02, 0.35), 0.055, 0.065))
        return np.maximum(d, (P.TABLE - 0.1) - p[..., 2])

    V, F, N = P.mesh(field, (-1.6, -0.8, 0.32), (1.6, 1.5, 3.05), 0.028)
    return P.shaded(V + at, F, N, eye, base="#120F16", cool=("#6F94F0", 1.35), warm=("#F0A055", 1.25), front=0.10, sharp=1.8)


# ── the studio ──────────────────────────────────────────────────────────────────
def far_dark() -> m.MeshMobject:
    """The table's far end falling away into the dark: the others rise out of it, not out of wood."""
    n = 128
    y = np.linspace(7.0, 1.0, n)  # the top row is the far end
    a = np.clip((y - 1.1) / 1.9, 0, 1)
    a = a * a * (3 - 2 * a) * 0.97
    col = np.tile(W.rgb("#070A18"), (n, 8, 1))
    tex = W.frozen((np.dstack([col, np.tile(a[:, None], (1, 8))]) * 255).astype(np.uint8))
    z = P.TABLE + 0.012
    V = np.array([[-9, 7.0, z], [9, 7.0, z], [9, 1.0, z], [-9, 1.0, z]], float)
    return W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), tex, lit=False)


def bare_clock_face() -> np.ndarray:
    """`W.clock_face(True)` without its hands, which here are their own meshes."""
    n = 512
    im = Image.new("RGBA", (n, n))
    d = ImageDraw.Draw(im)
    ink = (42, 26, 20, 255)
    d.ellipse([0, 0, n - 1, n - 1], fill=(252, 238, 204, 255))
    font = ImageFont.truetype(str(W.FONTS / "NotoSans[wght].ttf"), 58)
    font.set_variation_by_axes([800])
    c = n / 2
    for k in range(60):
        a = k * np.pi / 30
        r0 = 220 if k % 5 == 0 else 232
        d.line([(c + r0 * np.sin(a), c - r0 * np.cos(a)), (c + 246 * np.sin(a), c - 246 * np.cos(a))], fill=ink,
               width=8 if k % 5 == 0 else 3)
    for h in range(1, 13):
        a = h * np.pi / 6
        d.text((c + 180 * np.sin(a), c - 180 * np.cos(a)), str(h), font=font, anchor="mm", fill=ink)
    return W.frozen(np.asarray(im))


class Studio:
    """`studio.room`, with the things that move kept apart."""

    CLOCK = np.array([-1.55, -1.85, P.TABLE])
    S_CLOCK = 0.98
    AT = np.array([0.35, 0.1, 0.0])  # the speaker
    ZOOM = staticmethod(path((SW1, 1.07), (2.9, 1.13), (3.50, 1.20), (4.75, 1.29), (6.00, 1.36), (6.20, 1.357),
                (6.70, 1.30), (7.80, 1.215), (8.45, 1.245), (9.95, 1.50)))

    def __init__(self, scene):
        self.scene = scene
        at, eye = self.AT, S.EYE
        grab = Grab()
        S.lights(grab)
        self.env_light, self.sun = grab.items[0], grab.items[1]
        assert isinstance(self.sun, m.SunLight), "studio.lights changed"
        grab.items.remove(self.sun)
        # eight lights at most: the faint front sun gives its place to the mic's lamp, and to the bomber's two
        self.extra = C.Layer()
        self.mic_lamp = m.PointLight([0, 0, 0], color="#FFC27A", intensity=0.0, radius=2.4)
        room = [W.sky_dome(night=0.9), W.foam_wall(9.8, 24, -1.5, 13), S.gloom()]
        people = S.audience()  # back row, veil, middle row, veil, front row
        self.rows = [self.figures(people[k]) for k in (4, 2, 0)]  # front first
        self.row_layers = [C.Layer() for _ in range(3)]
        self.halo_tex = [W.glow_texture("#FFA95C", 0.62 * k / 8) for k in range(9)]
        # light low on the wall, so that the others show against it as they go dark and drop
        self.wall_tex = [W.glow_texture("#3E68F0", 0.60 * k / 8) for k in range(9)]
        self.wall = W.billboard((0.0, 9.3, 3.5), 12.0, 6.0, self.wall_tex[0], S.PHI, S.THETA)
        self.halo = W.billboard(at + [0.35, 1.5, 2.75], 4.6, 4.4, self.halo_tex[0], S.PHI, S.THETA)

        _, body, phones = P.speaker(at, eye).submobjects
        pivot = at + [0.0, 0.07, 2.52]
        tip_to = (0.41, -0.91, 0.0)  # tips the face (turned toward the mic) down to it
        w = np.clip((np.array(body.points)[:, 2] - 2.42) / 0.34, 0, 1)
        self.body = Figure(body, w * w * (3 - 2 * w), pivot, tip_to)
        self.phones = Figure(phones, np.ones(len(phones.points)), pivot, tip_to)
        self.speaker_layer = C.Layer()

        mouth = at + [-0.36, -0.12, 2.76]
        tip = mouth + [-0.27, -0.10, -0.03]
        mic = S.microphone(tip, mouth, 0.76)
        ax = (tip - mouth) / np.linalg.norm(tip - mouth)
        elbow = tip + 0.76 * ax + np.array([-0.55, 0.15, -0.95])
        self.mic_foot = np.array([elbow[0] - 1.5, elbow[1] + 0.1, P.TABLE + 0.05])
        # the boom's upper part turns on its elbow; its own gold edge shows as it comes back
        assert len(mic.submobjects) == 6, "studio.microphone changed"
        grille, body_, rings, arm, joint, mount = mic.submobjects
        tris, n = np.array(arm.triangles).reshape(-1, 3), len(arm.points)
        upper = (tris < 2 * n // 3).all(1)
        assert n % 3 == 0 and upper.any() and not upper.all()
        lower = arm.copy()
        arm.triangles, lower.triangles = tris[upper], tris[~upper]
        mic.add(lower)
        self.mic_upper = C.Rig(m.Group(grille, body_, rings, arm, mount))
        self.mic_all = C.Rig(m.Group(joint, lower))
        self.mic_elbow = elbow
        shells = []
        for part in (grille, body_, arm, mount):
            V, F = np.array(part.points, float), np.array(part.triangles).reshape(-1, 3)
            used, index = np.unique(F, return_inverse=True)
            V, F = V[used], index.reshape(-1, 3)
            N = normals(V, F)
            shells.append(m.MeshMobject(V + N * 0.028, F, vertex_colors=edge_colours(N, (-0.2, -0.3, 0.9))))
        self.mic_edge = m.Group(*shells)
        self.mic_edge_rig = C.Rig(self.mic_edge)
        self.mic_edge_layer = C.Layer()
        self.mic_tip = tip

        self.build_clock()
        sign = S.on_air(1.75, 2.6, 4.75)
        case, self.sign, self.glow = sign.submobjects
        lit = W.on_air_texture()
        self.sign_tex = [W.frozen(np.dstack([(lit[..., :3] * k).astype(np.uint8), lit[..., 3]])) for k in (0.24, 1.0)]
        self.glow_tex = [W.glow_texture("#FF5A40", a) for a in (0.0, 0.38)]

        self.items = [*grab.items, self.extra.group, *room, self.wall, self.row_layers[2].group, people[1], self.row_layers[1].group, people[3],
                      self.row_layers[0].group, self.halo, chair(at, eye), self.speaker_layer.group, self.mic_edge_layer.group, S.table(D.wood()), far_dark(),
                      W.contact((0.35, -0.55, P.TABLE + 0.006), 3.6, 1.7), mic, self.clock_shade, self.clock,
                      S.mug(1.75, -2.35), S.papers(0.15, -2.9), case, self.sign, self.glow]

    @staticmethod
    def figures(row):
        out = []
        for k, mob in enumerate(row.submobjects):
            V = np.array(mob.points, float)
            top = V[:, 2].max()
            head = V[V[:, 2] > top - 0.6]
            neck = np.array([head[:, 0].mean(), head[:, 1].mean(), top - 0.95])
            w = np.clip((V[:, 2] - (top - 1.10)) / 0.35, 0, 1)
            # heads drop forward and to one side; the key comes from above, on the speaker's side
            lean = 0.65 if k % 2 else -0.65
            key = (0.55 if neck[0] < 0.35 else -0.55, -0.15, 0.80)
            out.append(Figure(mob, w, neck, (1.0, lean, 0.0), key_from=key))
        return out

    def build_clock(self):
        x, y, z = self.CLOCK
        s = self.S_CLOCK
        clock = W.alarm_clock(x, y, z, s, lit=True)
        _, _, face, bells, rods = clock.submobjects
        face.paint = face.paint.but(texture=bare_clock_face())
        c = np.array([x, y - 0.192 * s, z + 0.60 * s])
        self.hub = c

        def hand(long, wide, tail):
            V = c + s * np.array([[-wide / 2, 0, -tail], [wide / 2, 0, -tail], [wide / 2, 0, long], [-wide / 2, 0, long]])
            return W.unlit((V, np.array([[0, 1, 2], [0, 2, 3]])), "#2A1A14")

        hour, minute = hand(0.180, 0.038, 0.02), hand(0.272, 0.021, 0.03)
        a = np.linspace(0, 2 * np.pi, 25)[:-1]
        V = np.vstack([c + [0, -0.006, 0], c + [0, -0.006, 0] + 0.032 * s * np.c_[np.cos(a), np.zeros(24), np.sin(a)]])
        dot = W.unlit((V, np.array([[0, i + 1, (i + 1) % 24 + 1] for i in range(24)])), "#DC4632")
        minute.shift([0, -0.003, 0])
        hammer = W.solid(W.revolve_x((x, y, z + 1.31 * s), [(-0.085 * s, 0.045 * s), (-0.06 * s, 0.07 * s), (0.06 * s, 0.07 * s), (0.085 * s, 0.045 * s)]),
                         "#E8EAF0", metallic=0.85, roughness=0.28)
        clock.add(hour, minute, dot, hammer)
        self.hammer = C.Rig(hammer)
        self.clock = clock
        self.clock_rig = C.Rig(m.Group(*[p for p in clock.submobjects if p not in (bells, rods, hour, minute, hammer)]))
        self.ringers = C.Rig(m.Group(bells, rods))
        self.hands = [(C.Rig(hour), 12.0), (C.Rig(minute), 1.0)]  # hours a turn
        self.clock_shade = W.contact((x, y, P.TABLE + 0.01), 2.1, 1.0)
        self.shade_rig = C.Rig(self.clock_shade)

    # ── one instant ─────────────────────────────────────────────────────────────
    def camera(self, s):
        e = ramp(s, CLOSE_UP[0], CLOSE_UP[1]) * (1 - ramp(s, CLOSE_UP[2], CLOSE_UP[3]))
        close = float(lerp(1.78, 1.92, ramp(s, CLOSE_UP[1], CLOSE_UP[2])))
        zoom = self.ZOOM(s) ** (1 - e) * close**e
        screen = (layout.STAGE_CORE.center + np.array([-0.12, -0.5, 0]))[:2]
        screen = lerp(screen, layout.to_units(400, 930)[:2], e)
        last = ramp(s, 8.50, 9.95)  # in on the one who is left, and the mic
        pin = lerp(S.PIN + np.array([-0.22, 0.0, 0.22]) * last, self.CLOCK + [0.30, 0.0, 0.90], e)
        r, u = three.camera_basis(S.PHI * DEG, S.THETA * DEG)
        centre = pin - (screen[0] * r + screen[1] * u) / zoom
        _, _, fwd = W.cam_basis(S.PHI, S.THETA)
        cam = self.scene.camera
        cam.phi_tracker.set_value(S.PHI * DEG)
        cam.theta_tracker.set_value(S.THETA * DEG)
        cam.focal_distance_tracker.set_value(S.FD)
        cam.zoom_tracker.set_value(zoom)
        cam.frame.move_to(centre)
        return S.PHI, S.THETA, zoom * S.FD, centre - fwd * S.FD

    def at(self, s, dark, lamps):
        """`dark`: how far the room's own light is off the bomber (0..1); `lamps`: the bomber's."""
        self.clock_now(s)
        self.speaker_now(s)
        self.crowd_now(s)
        reach = ramp(s, REACH[0], REACH[1]) * (1 - ramp(s, REACH[2], REACH[3], "back"))
        swing = affine(C.rz(-34 * (1 - ramp(s, 3.56, 4.36, "back"))), about=self.mic_foot)
        bent = affine(C.rz(70 * reach) @ C.ry(-20 * reach), about=self.mic_elbow)  # up, and round to the others
        both = then(bent, swing)
        self.mic_all.place(swing)
        self.mic_upper.place(both)
        glow = ramp(s, 7.9, 8.45) * (1 - ramp(s, 9.20, 9.55))
        if glow > 0.02:
            self.mic_edge_rig.place(behind(both, 0.012))
            self.mic_edge_layer.show([self.mic_edge])
        else:
            self.mic_edge_layer.show([])
        here = both[:, :3] @ self.mic_tip + both[:, 3]
        self.mic_lamp.move_to(here + np.array([0.20, -0.65, 0.50]))
        self.mic_lamp.intensity = float(6.5 * glow)
        self.wall.paint = self.wall.paint.but(texture=self.wall_tex[int(round(8 * ramp(s, 7.65, 8.35)))])
        self.env_light.intensity = float(0.16 * (1 - dark))
        if lamps:
            self.extra.show(lamps)
        elif glow > 0.001:
            self.extra.show([self.mic_lamp])
        else:
            self.sun.intensity = float(0.12 * (1 - ramp(s, 7.5, 7.7)) if s < 8.5 else 0.12 * ramp(s, 9.50, 9.60))
            self.extra.show([self.sun])
        warm = max(ramp(s, 3.46, 4.25), 0.2)
        self.halo.paint = self.halo.paint.but(texture=self.halo_tex[int(round(8 * warm))])
        on = int(any(a <= s < b for a, b in ON_AIR))
        self.sign.paint = self.sign.paint.but(texture=self.sign_tex[on])
        self.glow.paint = self.glow.paint.but(texture=self.glow_tex[on])

    def clock_now(self, s):
        u = ramp(s, *CLOCK_IN, "out3")
        base = self.CLOCK
        wobble = C.ring_down(s, CLOCK_IN[1], 9.0, 4.0, 0.12)
        ring = 0.0
        if BELLS[0] <= s < BELLS[1]:
            ring = math.sin(math.pi * (s - BELLS[0]) / (BELLS[1] - BELLS[0])) ** 0.4
        t = s - BELLS[0]
        hop = 0.17 * ring * abs(math.sin(math.pi * 5.0 * t))  # it jumps on the table as it rings
        shake = 8.0 * ring * math.sin(2 * np.pi * 7.3 * t)
        slide = np.array([-4.2 * (1 - u), 0.0, 0.0])
        move = affine(C.ry(-40 * (1 - u) + wobble + shake), shift=slide + [0.0, 0.0, 1.1 * math.sin(math.pi * u) + hop],
                      about=base)
        self.clock_rig.place(move)
        bells = affine(C.ry(9.0 * ring * math.sin(2 * np.pi * 13.0 * s + 1.0)), about=base + [0, 0, 0.6 * self.S_CLOCK])
        self.ringers.place(then(bells, move))
        beat = affine(C.ry(24.0 * ring * math.sin(2 * np.pi * 11.0 * s)), about=base + [0, 0, 1.02 * self.S_CLOCK])
        self.hammer.place(then(beat, move))
        hours = float(lerp(22.9, 28.0, ramp(s, *SPIN))) + 0.06 * C.ring_down(s, SPIN[1], 1.0, 5.0, 0.09)
        for rig, turn in self.hands:
            spin = affine(C.ry(360 * (hours % turn) / turn), about=self.hub)
            rig.place(then(spin, move))
        self.shade_rig.place(affine(shift=slide))

    def speaker_now(self, s):
        if s < RISE[0]:
            self.speaker_layer.show([])
            return
        up = ramp(s, *RISE, "out3")
        lit = float(lerp(0.6, 1.0, ramp(s, RISE[0], RISE[1] + 0.12)))
        nod = 22.0 * bump(s, NOD, 0.46)
        sink = -0.95 * (1 - up)
        self.body.pose((0.0, 0.0, sink), nod, lit)
        shown = [self.body.group]
        if s >= PHONES[0]:
            drop = 0.75 * (1 - ramp(s, *PHONES, "back"))
            self.phones.pose((0.0, 0.0, sink + drop), nod, lit)
            shown.append(self.phones.group)
        self.speaker_layer.show(shown)

    def crowd_now(self, s):
        for j, (row, layer) in enumerate(zip(self.rows, self.row_layers)):
            if s < ROWS[j]:
                layer.show([])
                continue
            under = ramp(s, SINK[j], SINK[j] + SINKS)
            off = s >= DRAIN[j]  # a hard step: out
            drop = ramp(s, DRAIN[j] + 0.02, DRAIN[j] + 0.20, "out3")
            shown = []
            for k, figure in enumerate(row):
                born = ROWS[j] + 0.035 * ((k * 3) % len(row))
                up = ramp(s, born, born + 0.55, "out3")
                gold = 0.0 if off else float((1.0 - 0.12 * j) * up)
                figure.pose((0.0, 0.0, -2.6 * (1 - up) - 0.16 * drop - SUNK * under), 36.0 * drop,
                            float(lerp(0.3, 1.0, up)), "#020308", 0.97 if off else 0.0, gold)
                shown.append(figure.group)
                if round(gold * 8) >= 1:  # only when `pose` has placed and shaded them
                    shown.append(figure.edges)
            layer.show(shown)


# ── the director ────────────────────────────────────────────────────────────────
class Feed(S6.Armour):
    def __init__(self, scene, t7, t6, t5, t4, t3):
        super().__init__(scene, t6, t5, t4, t3)
        self.t7 = t7
        self.hero_present(False)
        self.hud.show([])
        frame = scene.camera.frame
        sky = [x for x in scene.mobjects if x is not frame]
        scene.remove(*sky)
        self.ghost_craft = [S5.Craft(k + 3, skin=True) for k in range(len(GHOSTS))]
        for craft in self.ghost_craft:
            craft.shades = {}

        studio = Studio(scene)
        before = list(scene.mobjects)
        self.loop = C.Stage(scene)
        added = [x for x in scene.mobjects if not any(x is y for y in before) and x is not frame]
        scene.remove(*added)
        leaf = self.loop.body.mob.submobjects[0]
        plane = [x for x in added if any(y is leaf for y in x.submobjects)]
        assert len(plane) == 1
        self.loop_plane = plane[0]

        self.sets = [(C.Layer(), sky), (C.Layer(), studio.items),
                     (C.Layer(), [x for x in added if x is not self.loop_plane])]
        self.studio = studio
        self.wipe = C.Layer()
        self.lamp_layer = C.Layer()  # the bomber's own two lamps, the same in every set
        self.lamps = [m.PointLight([0, 0, 0], color=colour, intensity=0.0, radius=1.0) for colour, _, _ in LAMPS]
        add_belly(self.chosen)
        textured = [x for x in self.loop_plane.family_members_with_points()
                    if getattr(x.paint, "texture", None) is not None and x.paint.texture.shape[:2] == (W.TH, W.TW)]
        soft = soft_paint(textured[0].paint.texture)
        self.loop_paints = [(x, x.paint, x.paint.but(texture=soft)) for x in textured]
        # up close, with no sky to mirror, bare metal is black: paint it dull for the pass
        for leaf in self.loop_plane.family_members_with_points():
            mat = getattr(leaf.paint, "material", None)
            if mat is None or mat.metallic < 0.5 or any(leaf is x for x in textured):
                continue
            col = np.array(leaf.paint.fill, float)
            dark = col[..., :3].mean() < 0.15  # the blades
            if dark:
                col[..., :3] = np.clip(col[..., :3] * 1.9, 0, 1)
            dull = leaf.paint.but(material=m.Material(metallic=0.12, roughness=0.42 if dark else 0.5, reflectance=0.65), fill=col)
            self.loop_paints.append((leaf, leaf.paint, dull))
        self.loop_extra = m.Group(*close_parts())
        self.loop_extra_rig = C.Rig(self.loop_extra)
        # the camera of the first frame, run back before video time 0 at its opening speed
        v0 = C.keys(0.0, C.CAM)
        slope = (C.keys(0.001, C.CAM) - v0) / 0.001
        C.CAM = [(-1.0, list(v0 - slope), "linear"), (0.0, C.CAM[0][1], "linear"), *C.CAM[1:]]
        self.ghost_layer = C.Layer()
        scene.add(*[layer.group for layer, _ in self.sets], self.wipe.group, self.lamp_layer.group)
        self.build_term()
        self.sets[0][1].append(self.ghost_layer.group)
        self.wipe_from = None

    # ── the earlier scenes' sets, never seen here: not built ───────────────────────────────
    # (S03's four hundred aircraft alone take 3.4 GB, and with them this scene runs out of memory)
    def build_field(self):
        self.field_layer, self.gear_layer, self.hero_shade_layer = C.Layer(), C.Layer(), C.Layer()

    def build_hud(self):
        self.hud = C.Layer()

    def unseen(self):
        pass

    build_example = build_desk = build_hangar = build_wald = build_gather = unseen
    build_rain = build_engines = build_rack = build_door = build_ghosts = unseen

    def build_term(self):
        word = D.at(D.text("survivorship bias", 104, C.Q("hits"), "BOLD", stroke=5), 470, 300)
        self.glyphs = word.family_members_with_points()
        self.term = word
        self.term_layer = C.Layer()
        self.scene.camera.add_fixed_in_frame_mobjects(word, self.term_layer.group)
        self.scene.add(self.term_layer.group)

    def term_now(self, s):
        left = 1 - ramp(s, *TERM_OFF)
        if s < TERM[0] or left <= 0.01:
            self.term_layer.show([])
            return
        n = len(self.glyphs)
        for i, g in enumerate(self.glyphs):
            born = TERM[0] + (TERM[1] - TERM[0] - 0.14) * i / max(n - 1, 1)
            self.fade(g, ramp(s, born, born + 0.14) * left)
        self.term_layer.show([self.term])

    def lit_close(self, w, view, M, anchor, size):
        """The bomber's own lamps, `w` of full, placed by the part of it that passes the lens: the
        same in the sky and in the studio, so its light cannot jump when the set behind it does."""
        if w <= 0.001:
            return []
        right, up, fwd = W.cam_basis(view[0], view[1])
        at = M[:, :3] @ anchor + M[:, 3]
        for lamp, (_, power, (a, b, c)) in zip(self.lamps, LAMPS):
            lamp.move_to(at + (right * a + up * b + fwd * c) * size)
            lamp.intensity = float(w * power * size**2)
            lamp.radius = float(5.0 * size)
        return self.lamps

    def stage_set(self, which):
        for k, (layer, items) in enumerate(self.sets):
            layer.show(items if k == which else [])

    # ── the sky ─────────────────────────────────────────────────────────────────
    def sky_camera(self, s6, s5, s):
        """S06's camera carried on: its back-off settles here (S6.LOOK_AT runs past S06's end) as
        a slow turn takes over."""
        M, where = self.survivor(s6, s5)
        point, closer, at, dphi, dtheta = S6.LOOK_AT(s6)
        u = clip(s / 2.2)
        g = u * u * (6 - 8 * u + 3 * u * u)  # from rest: S06's move is still dying away
        phi, theta = S6.STILL[0] + dphi - 4.0 * g, S6.STILL[1] + dtheta + 11.0 * g
        fpu, depth = S6.STILL[2] * closer, S6.STILL_DEPTH
        at = at + np.array([0.0, -0.42 * g])
        target = M[:, :3] @ (point * SCALE) + M[:, 3]
        right, up, fwd = W.cam_basis(phi, theta)
        eye = target - fwd * depth - (right * at[0] + up * at[1]) * depth / fpu
        return M, (phi, theta, fpu, eye, depth, at)

    CLIMB = staticmethod(path((SW1 - 0.04, -0.9), (SW1, 0.2), (SW1 + 0.06, 7.0), (SW1 + 0.12, 22.0), (SW1 + 0.25, 60.0)))

    def start_of_climb(self):
        """(x, y, k) of the survivor on screen as it starts to pull up."""
        if self.wipe_from is None:
            t = self.t7 + W0
            M, view = self.sky_camera(t - self.t6, t - self.t5, W0)
            self.wipe_from = seen(view[:4], M, ANCHOR * SCALE)
        return self.wipe_from

    def climb_pose(self, s):
        """(x, y, k) of the bomber as it pulls up at the lens and goes over it."""
        x0, y0, k0 = self.start_of_climb()
        kc = 27.0  # close enough to leave no gap on either frame of the swap
        grow = math.log(kc / k0)
        lk = path((W0, math.log(k0)), (1.80, math.log(k0) + 0.20 * grow), (2.08, math.log(k0) + 0.52 * grow),
                  (SW1 - 0.05, math.log(kc)), (SW1, math.log(kc)), (SW1 + 0.45, math.log(kc * 1.15)))(s)
        x = path((W0, x0), (2.00, 0.35 * x0), (SW1 - 0.05, 0.0))(s)
        if s < SW1 - 0.04:
            y = path((W0, y0), (1.95, y0 - 0.55), (SW1 - 0.04, -0.9))(s)
        else:
            y = self.CLIMB(s)
        return x, y, math.exp(lk)

    def pulled_up(self, s, view, M):
        """From where it flies, up at the lens: belly to us, nose up, filling the frame."""
        R = between(M[:, :3], turned_to(view, UNDER), ramp(s, W0, SW1 - 0.06))
        return placed(view, *self.climb_pose(s), R, ANCHOR * SCALE)

    def dressed(self, s6, s5, M, view, fx):
        """The survivor, its holes and its armour at M."""
        phi, theta = view[0], view[1]
        right, up, fwd = W.cam_basis(phi, theta)
        planes = list(self.chosen.show(s5, M))
        rig = self.hole_levels[-1]
        rig.place(M)
        planes.append(rig.mob)
        self.armour_now(s6, s5, M, view, right, up, fwd, fx)
        return planes

    def sky_now(self, t, s):
        s6, s5 = t - self.t6, t - self.t5
        M, view = self.sky_camera(s6, s5, s)
        phi, theta, fpu, eye, depth, at = view
        self.aim(phi, theta, fpu, eye, depth)
        right, up, fwd = W.cam_basis(phi, theta)
        for layer in (self.field_layer, self.gear_layer, self.hero_shade_layer, self.gap_set, self.gap_holes, self.gap_skin,
                      self.gap_rain, self.gap_bar, self.gap_rack, self.gap_rounds, self.gap_fx, self.lost_door,
                      self.lost_ghosts, self.lost_far, self.cloud.layer, self.lost_lamps):
            layer.show([])
        self.clearing_light(s6, theta)
        close = ramp(s, SW1 - 0.50, SW1 - 0.07)  # from the sky's light to the bomber's own
        self.key.intensity = float(self.key.intensity * (1 - close))
        self.edge.intensity = float(self.edge.intensity * (1 - close))
        self.fill.intensity = float(0.3 * (1 - close))
        self.clear_envs[-1].intensity = float(0.38 * (1 - close))
        self.clearing_sky(s6, s5 + RUSH * (1 - math.exp(-max(s, 0.0) / 0.35)), phi, theta, fpu, depth)
        self.cards.start()
        fx = []
        drawn = self.pulled_up(s, view[:4], M) if s > W0 else M
        planes = self.dressed(s6, s5, drawn, view, fx)
        self.lamp_layer.show(self.lit_close(close, view[:4], drawn, ANCHOR * SCALE, SCALE))
        self.lost_planes.show(planes)
        self.lost_fx.show(fx)
        self.empty_places(s, view, M)

    def empty_places(self, s, view, M):
        """Three blue empty planes behind the one that came home."""
        phi, theta, fpu, eye, depth, at = view
        right, up, fwd = W.cam_basis(phi, theta)
        shown = []
        for k, (craft, (born, px, py, far, (ox, oy))) in enumerate(zip(self.ghost_craft, GHOSTS)):
            a = ramp(s, born, born + 0.22)
            go = ramp(s, LEAVE_GHOSTS[0] + 0.04 * k, LEAVE_GHOSTS[1] + 0.04 * k, "in3")  # peeled off, out of frame
            if a <= 0.01 or go >= 0.999:
                continue
            u, come = s - born, 1 - ramp(s, born, born + 0.40, "out3")
            x, y = layout.to_units(px + (px - 520) * (0.45 * come + 0.05 * u) + ox * go, py - 22 * u + 60 * come + oy * go)
            d = depth * far * (1 + 0.06 * u + 0.25 * come)
            p = eye + fwd * d + (right * x + up * y) * d / fpu
            craft.skin_rig.place(np.column_stack([M[:, :3], p]))
            step = max(int(round(8 * a)), 4)
            if step not in craft.shades:
                craft.skin.mob.set_fill(opacity=0.88 * step / 8)
                craft.shades[step] = craft.skin.mob.paint
            craft.skin.mob.paint = craft.shades[step]
            shown.append(craft.skin.mob)
        self.ghost_layer.show(shown)

    # ── the loop sky ────────────────────────────────────────────────────────────
    def stage_view(self):
        cam = self.scene.camera
        phi = cam.phi_tracker.get_value() / DEG
        theta = cam.theta_tracker.get_value() / DEG
        zoom = cam.zoom_tracker.get_value()
        _, _, fwd = W.cam_basis(phi, theta)
        return phi, theta, zoom * C.FOCAL, cam.frame.get_center() - fwd * C.FOCAL

    def place_loop_plane(self, t, M):
        stage = self.loop
        stage.body.place(M)
        self.loop_extra_rig.place(M)
        turn = C.PROP_RATE * (t - C.T_HERO1)
        for k, rig in enumerate(stage.props):
            side = 1 if k < 3 else -1
            rig.place(then(affine(C.ry(-turn), about=(side * W.ENG_X, 1.40, W.ENG_Z)), M))

    def loop_now(self, s):
        """The video's first moments, run up to: the stage at times just before 0, the aircraft
        arriving from over our shoulder into its first-frame place."""
        t = s - LOOP
        stage = self.loop
        self.scene.camera.focal_distance_tracker.set_value(C.FOCAL)
        stage.at(t)
        close = 1 - ramp(s, SW2 + 0.02, SW2 + 0.36)  # from the bomber's own light to the sky's
        stage.key.intensity = float(stage.key.intensity * (1 - close))
        stage.edge.intensity = float(1.87 * (1 - close))
        stage.fill.intensity = float(0.3 * (1 - close))
        stage.envs[0].intensity = float(0.38 * (1 - close))
        self.paint_loop(s < SW2 + 0.44)
        view = self.stage_view()
        right, up, _ = W.cam_basis(55, -66)
        before = (1 - t / 1.25) ** 2 - clip(1 - t / 1.25) ** 2  # it was already coming, from lower left
        M = C.plane_pose(t)[0].copy()
        M[:, 3] = M[:, 3] + (-0.22 * right - 1.20 * up) * before
        if t < 0:  # still rolling level, as it goes on doing from the first frame
            M[:, :3] = C.ry(18.0 - 22.5 * t)
        u = clip((s - SW2) / (LOOP - SW2))
        w = (1 - u) ** 2.2
        if w > 1e-4:
            x, y, k = seen(view, M, BACK)
            x, y = float(lerp(x, 0.0, w)), float(lerp(y, -0.9, w) + 22.0 * (s - SW2) * (1 - u) ** 5)  # still rising
            k = math.exp(float(lerp(math.log(k), math.log(OVER_K), w)))
            R = between(M[:, :3], turned_to(view, OVER), (1 - u) ** 2)
            M = placed(view, x, y, k, R, BACK)
        self.place_loop_plane(t, M)
        self.lamp_layer.show(self.lit_close(close, view, M, BACK, 1.0))

    def paint_loop(self, soft):
        for leaf, sharp, gentle in self.loop_paints:
            leaf.paint = gentle if soft else sharp

    def over_shoulder(self, s, view):
        """Still in the studio: the bomber comes in under the lens, its back to us, and fills it."""
        y = path((L0, -58.0), (9.80, -24.0), (SW2 - 0.07, -6.0), (SW2 - 0.033, -2.2), (SW2, -0.9))(s)
        k = path((L0, 18.0), (SW2 - 0.07, 14.0), (SW2, OVER_K))(s)
        M = placed(view, 0.0, y, k, turned_to(view, OVER), BACK)
        self.paint_loop(True)
        self.place_loop_plane(s - LOOP, M)
        return M

    # ── one instant ─────────────────────────────────────────────────────────────
    def at(self, t):
        s = t - self.t7
        if s < SW1 - 1e-4:
            self.stage_set(0)
            self.wipe.show([])
            self.sky_now(t, s)
        elif s < SW2 - 1e-4:
            self.lost_planes.show([])
            self.arm_layer.show([])
            self.stage_set(1)
            view = self.studio.camera(s)
            lamps, dark = [], 0.0
            if s < SW1 + 0.36:  # the same bomber, on its way out over the top of the frame
                phi, theta, fpu, eye = view
                s6, s5 = t - self.t6, t - self.t5
                v6 = (phi, theta, fpu, eye, S.FD, np.zeros(2))
                self.cards.start()
                M = placed(view, *self.climb_pose(s), turned_to(view, UNDER), ANCHOR * SCALE)
                planes = self.dressed(s6, s5, M, v6, [])
                self.arm_layer.show([])
                self.wipe.show(planes + [p["rig"].mob for p in self.pieces])
                dark = 1 - ramp(s, SW1, SW1 + 0.12)  # the room comes up at once as the shadow lifts
                lamps = self.lit_close(1 - ramp(s, SW1 + 0.10, SW1 + 0.34), view, M, ANCHOR * SCALE, SCALE)
            elif s >= L0:
                M = self.over_shoulder(s, view)
                self.wipe.show([self.loop_plane, self.loop_extra])
                dark = ramp(s, L0 + 0.06, SW2 - 0.08)
                lamps = self.lit_close(dark, view, M, BACK, 1.0)
            else:
                self.wipe.show([])
            self.lamp_layer.show([])
            self.studio.at(s, dark, lamps)
        else:
            self.stage_set(2)
            self.loop_now(s)
            self.wipe.show([self.loop_plane] + ([self.loop_extra] if s < SW2 + 0.44 else []))
        self.term_now(s)


class S07Feed(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        s2 = self.load_state("S02Catch")
        s3 = self.load_state("S03Example")
        s4 = self.load_state("S04Gap")
        s5 = self.load_state("S05Lost")
        st = self.load_state("S06Armour")
        t0 = st["t_end"]
        feed = Feed(self, t0, s5["t_end"], s4["t_end"], s3["t_end"], s2["t_end"])
        C.drive(self, feed, t0, st["carry"])
        for beat, start in STARTS.items():
            assert abs(self.time - start) < 0.08, f"{beat} starts at {self.time:.3f} s into the scene, not {start}"
            self.beat(beat)
        assert self.time < END, f"the speech runs to {self.time:.3f} s, past the scene's end at {END}"
        self.wait(END - self.time)
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1
        end = t0 + self.time
        self.save_state(t_end=end, carry=t0 + frames / fps - end)
