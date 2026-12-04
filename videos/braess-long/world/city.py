"""A Manhattan crosstown block as a model: 42nd Street running up the frame, a parallel street each
side, cross avenues, brick, stone and glass towers with roof tanks, striped barriers and the green
street sign. World units, z up; the camera stands to the south."""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import cars as C
import shapes as G
from look import LOOK

X = LOOK.extra
MAIN = 1.28  # half width of the middle street
LANES = (-0.76, 0.0, 0.76)
SIDE_X, SIDE_HALF = 3.0, 0.58  # the parallel streets
AVENUES = (-5.6, 5.4, 13.0, 21.5)
AVE_HALF = 0.72
EXT = (-8.0, 8.0, -9.0, 25.0)
PPU = 104
CAR_L = 0.88
BARRIER_Y = -1.05


@lru_cache(maxsize=None)
def street_texture() -> np.ndarray:
    w, h = int((EXT[1] - EXT[0]) * PPU), int((EXT[3] - EXT[2]) * PPU)
    base = G.rgb("#3F4248").astype(np.float32)
    col = base[None, None] * (0.84 + 0.32 * G.noise(h, w, 2, 81))[..., None]
    col *= (0.88 + 0.24 * G.fbm(h, w, 90, 83, 4))[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)

    def P(x, y):
        return ((x - EXT[0]) * PPU, (EXT[3] - y) * PPU)

    def rect(x0, y0, x1, y1, fill):
        d.rectangle([*P(x0, y1), *P(x1, y0)], fill=fill)

    ys = [EXT[2]] + [v for a in AVENUES for v in (a - AVE_HALF, a + AVE_HALF)] + [EXT[3]]
    spans = list(zip(ys[::2], ys[1::2]))  # the blocks between the avenues
    inner, outer = SIDE_X - SIDE_HALF, SIDE_X + SIDE_HALF
    for y0, y1 in spans:
        for x0, x1 in ((MAIN, inner), (-inner, -MAIN), (outer, EXT[1]), (EXT[0], -outer)):
            rect(x0, y0, x1, y1, (166, 160, 150))
            for yy in np.arange(y0, y1, 0.34):
                d.line([P(x0, yy), P(x1, yy)], fill=(132, 126, 116), width=2)
            d.rectangle([*P(x0, y1), *P(x1, y0)], outline=(205, 198, 184), width=6)
    for x in (-0.38, 0.38):  # lane lines
        for yy in np.arange(EXT[2], EXT[3], 0.62):
            rect(x - 0.016, yy, x + 0.016, yy + 0.34, (222, 220, 210))
    for x in (-SIDE_X, SIDE_X):
        for yy in np.arange(EXT[2], EXT[3], 0.62):
            rect(x - 0.016, yy, x + 0.016, yy + 0.34, (226, 186, 62))
    for a in AVENUES:
        for xx in np.arange(EXT[0], EXT[1], 0.62):
            rect(xx, a - 0.016, xx + 0.34, a + 0.016, (226, 186, 62))
        for edge in (a - AVE_HALF - 0.36, a + AVE_HALF + 0.06):  # crossings
            for x0, x1 in ((-MAIN, MAIN), (inner, outer), (-outer, -inner)):
                for xx in np.arange(x0 + 0.08, x1 - 0.1, 0.22):
                    rect(xx, edge, xx + 0.11, edge + 0.3, (214, 212, 204))
    col = np.asarray(im, np.float32) / 255
    col *= (0.94 + 0.12 * G.noise(h, w, 2, 87))[..., None]
    Y = EXT[3] - (np.arange(h) + 0.5) / PPU
    haze = np.clip((Y - 12) / 18, 0, 1)[:, None, None] * 0.6
    col = col * (1 - haze) + G.rgb("#C9CED4") * haze
    return G.rgba8(col)


def ground() -> m.Group:
    x0, x1, y0, y1 = EXT
    v, f, u = G.quad_parts([(x0, y1, 0), (x1, y1, 0), (x1, y0, 0), (x0, y0, 0)])
    return m.Group(G.textured(v, f, u, street_texture(), roughness=0.9, reflectance=0.25))


# ── towers ───────────────────────────────────────────────────────────────────────────────
STYLES = {  # wall, window dark, window light, frame, window width share, height share
    "brick": ("#9A4F3B", "#27384A", "#E9C98A", "#E4D6C0", 0.50, 0.62),
    "red": ("#7E3B30", "#223040", "#D8C08A", "#CDB9A4", 0.46, 0.60),
    "lime": ("#D6C6A6", "#34485C", "#F0D9A0", "#B8A788", 0.52, 0.66),
    "tan": ("#BC9A72", "#2C3F52", "#F2D294", "#E6D8BC", 0.44, 0.64),
    "glass": ("#6F96B4", "#2F5470", "#A9CCE0", "#C9DCE8", 0.88, 0.84),
    "steel": ("#5A6672", "#1E2C3A", "#8FB0C6", "#7E8B97", 0.80, 0.72),
}


@lru_cache(maxsize=None)
def facade(style: str, hazy: int = 0) -> np.ndarray:
    """Four windows by four floors, seamless side to side."""
    wall, dark, light, frame, ww, wh = STYLES[style]
    s = 256
    col = G.rgb(wall)[None, None] * (0.86 + 0.28 * G.noise(s, s, 3, 91))[..., None]
    if style in ("brick", "red", "tan"):
        row = (np.arange(s) % 7) < 1
        col[row] *= 0.82
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng([G.SEED, sum(map(ord, style))])
    cell = s // 4
    for j in range(4):
        for i in range(4):
            w, h = cell * ww, cell * wh
            x, y = i * cell + (cell - w) / 2, j * cell + (cell - h) / 2
            r = rng.random()
            tone = light if r < 0.14 else G.mix(dark, light, 0.35 * rng.random())
            d.rectangle([x, y, x + w, y + h], fill=tone, outline=frame, width=3)
            d.line([(x + w / 2, y), (x + w / 2, y + h)], fill=frame, width=2)
            if style in ("brick", "red", "lime", "tan"):
                d.rectangle([x - 3, y + h, x + w + 3, y + h + 5], fill=G.mix(frame, "#000000", 0.15))
            else:
                d.line([(x + 4, y + h - 8), (x + w * 0.55, y + 5)], fill=G.mix(tone, "#FFFFFF", 0.25), width=3)
    out = np.asarray(im, np.float32) / 255
    if hazy:
        k = 0.22 * hazy
        out = out * (1 - k) + G.rgb("#C3CEDA") * k
    return G.rgba8(out)


def _faces(x0, x1, y0, y1, z0, z1, tile=0.84):
    """The four walls as quads that each show one whole picture (or the top part of it)."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    out = []
    for i in range(4):
        a, b = np.array(corners[i]), np.array(corners[(i + 1) % 4])
        L = float(np.linalg.norm(b - a))
        nx, nz = max(1, round(L / tile)), max(1, int(np.ceil((z1 - z0) / tile - 1e-6)))
        for k in range(nx):
            p, q = a + (b - a) * k / nx, a + (b - a) * (k + 1) / nx
            for j in range(nz):
                lo, hi = z0 + j * tile, min(z0 + (j + 1) * tile, z1)
                frac = (hi - lo) / tile
                out.append(G.quad_parts([(*p, hi), (*q, hi), (*q, lo), (*p, lo)],
                                        ((0, 0), (1, 0), (1, frac), (0, frac))))
    return out


@lru_cache(maxsize=None)
def roof_texture(kind: int) -> np.ndarray:
    """Tar, gravel or old membrane: seams, patches and stains."""
    s = 256
    base = G.rgb(("#4A4845", "#8D8474", "#6E4F44", "#5C646A")[kind])
    col = base[None, None] * (0.78 + 0.44 * G.noise(s, s, 2, 120 + kind))[..., None]
    col *= (0.82 + 0.36 * G.fbm(s, s, 60, 124 + kind, 3))[..., None]
    im = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).convert("RGB")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng([G.SEED, 128 + kind])
    for x in range(30, s, 52):  # seams between the rolls
        d.line([(x, 0), (x, s)], fill=G.hexa(base * 0.55), width=3)
    for _ in range(5):
        x, y = rng.uniform(10, s - 70, 2)
        d.rectangle([x, y, x + rng.uniform(22, 60), y + rng.uniform(18, 46)], fill=G.hexa(base * rng.uniform(0.6, 1.2)))
    d.rectangle([0, 0, s - 1, s - 1], outline=G.hexa(base * 0.45), width=14)
    return G.rgba8(np.asarray(im, np.float32) / 255)


def _roof(x0, x1, y0, y1, z, rng, tank: bool, surfaces: dict):
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    surfaces.setdefault(int(rng.integers(4)), []).append(
        G.quad_parts([(x0, y1, z + 0.012), (x1, y1, z + 0.012), (x1, y0, z + 0.012), (x0, y0, z + 0.012)]))
    parts = []
    stone = ["#D8CFC0", "#B7A893", "#9C6A55", "#C9C3B8"][rng.integers(4)]
    for dx, dy, sw, sd in ((0, -d / 2 + 0.025, w, 0.05), (0, d / 2 - 0.025, w, 0.05), (-w / 2 + 0.025, 0, 0.05, d),
                           (w / 2 - 0.025, 0, 0.05, d)):
        parts.append((G.box((cx + dx, cy + dy, z + 0.06), (sw, sd, 0.09)), stone))
    bx, by = cx + rng.uniform(-0.18, 0.18) * w, cy + rng.uniform(0.05, 0.28) * d  # the stair house
    parts.append((G.box((bx, by, z + 0.13), (0.3 * w, 0.22 * d, 0.24)), "#A89884"))
    parts.append((G.box((bx, by, z + 0.265), (0.34 * w, 0.26 * d, 0.035)), "#4C4642"))
    parts.append((G.box((bx, by - 0.115 * d, z + 0.09), (0.09, 0.012, 0.15)), "#33302E"))
    for _ in range(int(rng.integers(2, 5))):
        ax, ay = cx + rng.uniform(-0.32, 0.32) * w, cy + rng.uniform(-0.34, 0.0) * d
        if rng.random() < 0.5:  # a cooling unit with its dark fan
            parts.append((G.box((ax, ay, z + 0.065), (0.17, 0.14, 0.1)), "#B6BCC0"))
            parts.append((G.cyl((ax, ay, z + 0.122), 0.05, 0.014, n=12), "#34393E"))
        elif rng.random() < 0.5:  # a skylight
            parts.append((G.box((ax, ay, z + 0.04), (0.2, 0.13, 0.05)), "#2F4A5E"))
        else:  # a vent pipe
            parts.append((G.cyl((ax, ay, z + 0.09), 0.025, 0.17, n=8), "#6A6560"))
    if tank:
        tx, ty = cx + rng.uniform(-0.2, 0.2) * w, cy + rng.uniform(-0.2, 0.2) * d
        for sx in (-1, 1):
            for sy in (-1, 1):
                parts.append((G.beam((tx + sx * 0.1, ty + sy * 0.1, z), (tx + sx * 0.085, ty + sy * 0.085, z + 0.24), 0.022, 0.022),
                              "#3D3A38"))
        parts.append((G.cyl((tx, ty, z + 0.40), 0.15, 0.32, n=14), "#8A5E3E"))
        for zz in (0.30, 0.40, 0.50):
            parts.append((G.cyl((tx, ty, z + zz), 0.156, 0.016, n=14), "#4E382A"))
        parts.append((G.cyl((tx, ty, z + 0.63), 0.17, 0.14, n=14, r1=0.012), "#55453C"))
    return parts


@lru_cache(maxsize=None)
def plan():
    """(x0, x1, y0, y1, height, style) for every building."""
    rng = np.random.default_rng([G.SEED, 95])
    names = list(STYLES)
    ys = [EXT[2]] + [v for a in AVENUES for v in (a - AVE_HALF, a + AVE_HALF)] + [EXT[3]]
    inner, outer = SIDE_X - SIDE_HALF, SIDE_X + SIDE_HALF
    out = []
    for y0, y1 in zip(ys[::2], ys[1::2]):
        for lo, hi, near_h, far_h in ((MAIN + 0.24, inner - 0.14, (0.5, 1.5), (1.4, 3.4)),
                                      (outer + 0.14, outer + 1.5, (0.9, 2.6), (2.0, 5.5)),
                                      (outer + 1.62, EXT[1] - 0.1, (1.0, 3.0), (2.5, 6.5))):
            for side in (-1, 1):
                y = y0 + 0.16
                while y < y1 - 0.5:
                    depth = min(rng.uniform(0.9, 1.9), y1 - 0.16 - y)
                    a, b = sorted((side * lo, side * hi))
                    far = np.clip((y - 2) / 14, 0, 1)
                    h = rng.uniform(*near_h) * (1 - far) + rng.uniform(*far_h) * far
                    out.append((a, b, y, y + depth, float(h), names[rng.integers(len(names))]))
                    y += depth + 0.07
    return out


def towers(sink: float = 0.0) -> m.Group:
    """Every building; `sink` (0..1) takes them down into the ground."""
    rng = np.random.default_rng([G.SEED, 96])
    walls: dict[tuple, list] = {}
    roofs, bases = [], []
    surfaces: dict[int, list] = {}
    awnings = ["#B5463C", "#2F6F62", "#27456E", "#C98A2E", "#6B3F5B"]
    for x0, x1, y0, y1, h, style in plan():
        h = h * (1 - sink)
        if h < 0.05:
            continue
        hazy = int(np.clip((y0 - 9) / 6, 0, 2.99))
        setback = h > 2.4 and rng.random() < 0.6
        low = h * (0.66 if setback else 1.0)
        walls.setdefault((style, hazy), []).extend(_faces(x0, x1, y0, y1, 0.2, low))
        bases.append((G.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.1), (x1 - x0, y1 - y0, 0.2)),
                      ["#D9CDB4", "#4A423C", "#8C8378"][rng.integers(3)]))
        if y0 < 8:
            face = x0 - 0.05 if x0 > 0 else x1 + 0.05
            bases.append((G.box((face, (y0 + y1) / 2, 0.2), (0.12, (y1 - y0) * 0.7, 0.03)),
                          awnings[rng.integers(len(awnings))]))
        roofs += _roof(x0, x1, y0, y1, low, rng, not setback and rng.random() < 0.4 and h < 3.5, surfaces)
        if setback:
            in_x, in_y = (x1 - x0) * 0.16, (y1 - y0) * 0.16
            walls.setdefault((style, hazy), []).extend(_faces(x0 + in_x, x1 - in_x, y0 + in_y, y1 - in_y, low, h))
            roofs += _roof(x0 + in_x, x1 - in_x, y0 + in_y, y1 - in_y, h, rng, rng.random() < 0.35, surfaces)
    g = m.Group()
    for (style, hazy), qs in walls.items():
        gloss = style in ("glass", "steel")
        g.add(G.quads(qs, facade(style, hazy), roughness=0.25 if gloss else 0.8, reflectance=0.7 if gloss else 0.3))
    for kind, qs in surfaces.items():
        g.add(G.quads(qs, roof_texture(kind), roughness=0.95, reflectance=0.2))
    if roofs:
        g.add(G.coloured(roofs), G.coloured(bases))
    return g


# ── street furniture ─────────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def stripes() -> np.ndarray:
    w, h = 384, 96
    yy, xx = np.mgrid[0:h, 0:w]
    on = ((xx + yy) % 96) < 48
    col = np.where(on[..., None], G.rgb("#FF6A12"), G.rgb("#FFF8EC"))
    col = col * (0.94 + 0.12 * G.noise(h, w, 4, 97))[..., None]
    col[:5], col[-5:] = G.rgb("#3A2A20"), G.rgb("#3A2A20")
    return G.rgba8(col)


def barrier_row(y: float, drop: float = 0.0, half: float = MAIN, n: int = 3, yaw: float = 0.0, center=(0.0, None),
                scale: float = 1.0, lamps: bool = True, lit: bool = True) -> m.Group:
    """`n` sawhorse barriers across a road; `drop` is their height above where they land."""
    cx = center[0]
    cy = y if center[1] is None else center[1]
    c, s = np.cos(yaw), np.sin(yaw)
    each = 2 * half / n
    boards, frame, glow = [], [], []
    for i in range(n):
        u = -half + each * (i + 0.5)
        lift = drop * (1 + 0.22 * i)

        def P(du, dv, z):
            a, b = u + du * scale, dv * scale
            return np.array([cx + a * c - b * s, cy + a * s + b * c, z * scale + lift])

        bw = (each / scale) * 0.46
        for z0, z1 in ((0.34, 0.52), (0.14, 0.25)):
            boards.append(G.quad_parts([P(-bw, -0.035, z1), P(bw, -0.035, z1), P(bw, -0.035, z0), P(-bw, -0.035, z0)],
                                       ((0, 0), (1, 0), (1, 1), (0, 1))))
            frame.append((G.beam(P(-bw, 0.0, (z0 + z1) / 2), P(bw, 0.0, (z0 + z1) / 2), 0.045 * scale, (z1 - z0) * scale), "#E4DACB"))
        for su in (-bw * 0.86, bw * 0.86):
            for dv in (-0.2, 0.2):
                frame.append((G.beam(P(su, dv, 0.0), P(su, 0.0, 0.55), 0.04 * scale, 0.04 * scale), "#2E3136"))
        if lamps:
            for su in (-bw * 0.8, bw * 0.8):
                glow.append((G.cyl(tuple(P(su, -0.02, 0.60)), 0.036 * scale, 0.06 * scale, n=12), "#FFB21E"))
                frame.append((G.cyl(tuple(P(su, -0.02, 0.56)), 0.042 * scale, 0.025 * scale, n=12), "#2E3136"))
    g = m.Group(G.quads(boards, stripes(), roughness=0.55, lit=lit), G.coloured(frame, roughness=0.5))
    if glow:
        g.add(G.coloured(glow, lit=False))
    return g


@lru_cache(maxsize=None)
def sign_texture(text: str = "W 42 St", sub: str = "→") -> np.ndarray:
    w, h = 768, 208
    im = Image.new("RGB", (w, h), (10, 104, 70))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, w - 11, h - 11], outline=(244, 248, 244), width=8)
    font = ImageFont.truetype(G.font_file(), 132)
    font.set_variation_by_name("Bold")
    d.text((w / 2, h / 2 - 4), text, font=font, fill=(248, 252, 248), anchor="mm")
    return G.frozen(np.dstack([np.asarray(im), np.full((h, w), 255, np.uint8)]))


def street_sign(base, height: float, width: float, phi: float, yaw: float = 0.0, reach: float = 0.0) -> m.Group:
    """The sign on its post: its plate leans back by 90 - phi and is turned by `yaw`."""
    x, y, _ = base
    p = np.radians(phi)
    c_, s_ = np.cos(yaw), np.sin(yaw)
    right = np.array([c_, s_, 0.0])
    back_ = np.array([-s_, c_, 0.0])
    up = back_ * np.cos(p) + np.array([0.0, 0.0, np.sin(p)])
    c = np.array([x + reach, y, height])
    hw, hh = width / 2, width * 208 / 768 / 2
    face = G.quad_parts([c - right * hw + up * hh, c + right * hw + up * hh, c + right * hw - up * hh,
                         c - right * hw - up * hh])
    plate = G.beam(c - right * hw * 1.02 + back_ * 0.035, c + right * hw * 1.02 + back_ * 0.035, 0.05, hh * 2.06)
    post = [(G.cyl((x, y + 0.08, (height - hh) / 2), 0.05, height - hh * 0.3, n=12), "#6E767E"),
            (G.cyl((x, y + 0.08, 0.05), 0.09, 0.1, n=12), "#41474D"), (plate, "#0A5A3E")]
    if reach:
        post.append((G.beam((x, y + 0.08, height - hh * 0.2), (x + reach, y + 0.08, height - hh * 0.2), 0.05, 0.05), "#6E767E"))
    return m.Group(G.quads([face], sign_texture(), lit=False), G.coloured(post, roughness=0.4, metallic=0.5))


# ── traffic ──────────────────────────────────────────────────────────────────────────────
def traffic(t: float = 0.0, near: str = "jam", far: str = "jam", side: str = "slow", cross: bool = True,
            offset: float = 0.0, gap_at_barrier: float = 0.5) -> list[C.Car]:
    """Cars by state. near/far = the middle street this side of / beyond the barriers: "jam",
    "thin", "empty". side = the parallel streets: "slow", "queue", "flow"."""
    rng = np.random.default_rng([G.SEED, 99])
    muted = X["cars"]
    out = []

    def kind(p_cab):
        if rng.random() < p_cab:
            return "cab", X["cab"]
        k = ("sedan", "hatch", "suv", "luxury", "van", "sports", "delivery", "truck")[rng.integers(8)]
        return k, muted[rng.integers(len(muted))]

    north = np.pi / 2
    for li, lx in enumerate(LANES):
        y = -6.2 + rng.uniform(0, 0.5)
        while y < 24:
            k, col = kind(0.72)
            gap = rng.uniform(1.12, 1.26)
            state = near if y < BARRIER_Y else far
            keep = state == "jam" or (state == "thin" and rng.random() < 0.35)
            if keep and abs(y - BARRIER_Y) > gap_at_barrier:
                jitter = rng.normal(0, 0.025)
                out.append(C.Car(lx + jitter, y + offset, 0.0, north + rng.normal(0, 0.025), CAR_L, col, k,
                                 brake=state == "jam"))
            y += gap
    step = {"slow": 1.75, "queue": 1.04, "flow": 2.3}[side]
    for sx in (-SIDE_X, SIDE_X):
        for lane, dirn in ((-0.27, 1), (0.27, -1)):
            if side == "queue":
                dirn = 1
            y = -7 + rng.uniform(0, 1.0)
            while y < 24:
                k, col = kind(0.35)
                out.append(C.Car(sx + lane, y + dirn * offset, 0.0, north * dirn, CAR_L * 0.86, col, k,
                                 brake=side == "queue"))
                y += step * rng.uniform(0.95, 1.2)
    if cross:
        for a in AVENUES[:3]:
            for lane, dirn in ((-0.32, 1), (0.32, -1)):
                for x in (-6.4, -4.4, 4.5, 6.2):
                    k, col = kind(0.45)
                    out.append(C.Car(x + rng.uniform(-0.5, 0.5) + dirn * offset, a + lane, 0.0,
                                     0.0 if dirn > 0 else np.pi, CAR_L * 0.86, col, k))
    return out
