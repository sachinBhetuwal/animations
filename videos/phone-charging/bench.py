"""The 3D world and assets for phone-charging:
1. Warm oak workbench, textured silicone test mat, studio horizon backdrop with detailed bench
   power-supply / oscilloscope unit.
2. Smartphone on an angled brushed-aluminum charging dock with recessed battery cavity, 10 glowing
   3D battery blocks, removable glass screen cover, smooth cubic-Bezier USB-C cable with glowing
   translucent current sleeve, 20W FAST & 100W LAPTOP charger bricks, and twin physical desktop
   OLED timer modules.
3. Cutaway lithium-ion battery cell housing the 6-story x 5-bay graphite carbon parking garage
   with mitred metallic shelf rims, recessed hexagonal parking bays, copper current collector
   pillars, hardware telemetry OLED panel, porous separator membrane, cathode wall, glowing
   vertex-shaded golden lithium ion spheres, and smooth branching silver dendrite crystals.
"""

from __future__ import annotations

from functools import lru_cache

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import shapes as G
from look import LOOK

X = LOOK.extra
Q = LOOK.q


def _font(size: int, weight: str = "Bold"):
    f = ImageFont.truetype(G.font_file(), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


# ── Procedural textures ──────────────────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def wood_tex() -> np.ndarray:
    """Warm oak workbench planks with wood grain, plank seams, and subtle knots."""
    h, w = 1024, 1024
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    n_low = G.fbm(h, w, 64, 10, 4)
    n_grain = G.fbm(h, w, 12, 20, 3)
    rings = 0.5 + 0.5 * np.sin((y / 14.0) + 5.5 * n_low + 1.2 * n_grain)
    base = G.rgb("#784C2C")
    dark = G.rgb("#4A2B16")
    light = G.rgb("#9A653D")
    col = base * (0.78 + 0.32 * rings[..., None]) + (light - dark) * (n_grain[..., None] - 0.5) * 0.25
    plank_h = 170
    for idx, py in enumerate(range(0, h, plank_h)):
        tint = 0.92 + 0.14 * ((idx * 37) % 5) / 4.0
        col[py : min(py + plank_h, h), :] *= tint
        col[py : min(py + 5, h), :] *= 0.38
    return G.rgba8(col)


@lru_cache(maxsize=None)
def mat_tex() -> np.ndarray:
    """Dark charcoal electronics test mat with a technical millimetre grid, corner brackets, and labels."""
    W, H = 1200, 900
    base = G.rgb("#1C222C")
    n = G.fbm(H, W, 24, 33, 3)[..., None]
    arr = np.clip(base * (0.94 + 0.12 * n) * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 24, W - 25, H - 25], radius=22, outline=(68, 82, 102), width=4)
    for gx in range(80, W - 60, 80):
        d.line([(gx, 40), (gx, H - 40)], fill=(38, 47, 60), width=2)
    for gy in range(80, H - 60, 80):
        d.line([(40, gy), (W - 40, gy)], fill=(38, 47, 60), width=2)
    for gx in range(160, W - 120, 160):
        for gy in range(160, H - 120, 160):
            d.line([(gx - 10, gy), (gx + 10, gy)], fill=(82, 100, 124), width=2)
            d.line([(gx, gy - 10), (gx, gy + 10)], fill=(82, 100, 124), width=2)
    # Place the mat technical stencil cleanly on the lower-right quadrant (under the OLED timers, away from the charger brick)
    d.text((W - 60, H - 64), "LI-ION CHARGE BENCH · CC/CV TEST BAY", font=_font(26), fill=(125, 144, 170), anchor="rm")
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


@lru_cache(maxsize=None)
def graphite_tex(variant: int = 1) -> np.ndarray:
    """Top/bottom texture for the graphite carbon shelves: dark metallic slate with a recessed hexagonal carbon lattice."""
    W, H = 1024, 512
    base = G.rgb("#272D38" if variant == 1 else "#1F2633")
    n = G.fbm(H, W, 18, 45, 3)[..., None]
    arr = np.clip(base * (0.90 + 0.22 * n) * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(im)
    r = 26.0
    dx = 1.5 * r
    dy = np.sqrt(3) * r
    line_col = (74, 88, 110) if variant == 1 else (105, 130, 166)
    for col_i in range(int(W / dx) + 2):
        cx = col_i * dx
        for row_i in range(int(H / dy) + 2):
            cy = row_i * dy + (dy / 2 if col_i % 2 else 0.0)
            pts = [
                (cx + r * np.cos(a), cy + r * np.sin(a))
                for a in np.linspace(0, 2 * np.pi, 7)[:-1]
            ]
            d.polygon(pts, outline=line_col, width=2)
    d.rectangle([6, 6, W - 7, H - 7], outline=(112, 132, 160), width=6)
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


@lru_cache(maxsize=None)
def cell_backplate_tex() -> np.ndarray:
    """Textured dark metallic inner backplate of the cutaway battery cell: machined ribs, copper traces,
    and subtle measurement grid so close-ups inside the battery never sit over a plain dark void."""
    W, H = 1024, 1024
    base = G.rgb("#1C222D")
    n = G.fbm(H, W, 32, 61, 3)[..., None]
    arr = np.clip(base * (0.90 + 0.20 * n) * 255, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, "RGB")
    d = ImageDraw.Draw(im)
    for y in range(32, H, 64):
        d.line([(0, y), (W, y)], fill=(38, 46, 60), width=3)
    for x in range(64, W, 128):
        d.line([(x, 0), (x, H)], fill=(34, 42, 54), width=2)
        d.ellipse([x - 8, 48, x + 8, 64], fill=(95, 108, 128))
        d.ellipse([x - 8, H - 64, x + 8, H - 48], fill=(95, 108, 128))
    for x in (192, 512, 832):
        d.line([(x, 80), (x, H - 80)], fill=(125, 74, 44), width=4)
    return G.frozen(np.dstack([np.asarray(im), np.full((H, W), 255, np.uint8)]))


@lru_cache(maxsize=None)
def oled_face_tex(title: str, value: str, sub: str = "", accent: str = "#FFD23F", bar_frac: float = -1.0) -> np.ndarray:
    """Crisp glowing OLED instrument screen texture with clean vertical separation between value, subtitle, and bar."""
    W, H = 840, 480
    im = Image.new("RGB", (W, H), (12, 15, 20))
    d = ImageDraw.Draw(im)
    acc_rgb = tuple(int(v * 255) for v in G.rgb(accent))
    dim_rgb = tuple(int(v * 0.35) for v in acc_rgb)
    d.rounded_rectangle([12, 12, W - 13, H - 13], radius=24, fill=(16, 20, 27), outline=dim_rgb, width=6)
    d.rounded_rectangle([28, 24, W - 29, 104], radius=14, fill=(24, 30, 40))
    d.text((48, 64), title, font=_font(50), fill=(235, 240, 248), anchor="lm")
    glow = Image.new("RGB", (W, H), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    has_both = bool(sub) and (bar_frac >= 0.0)
    val_y = 198 if has_both else (230 if (sub or bar_frac >= 0.0) else 270)
    val_size = 132 if len(value) <= 8 else (102 if len(value) <= 13 else 82)
    gd.text((W // 2, val_y), value, font=_font(val_size), fill=acc_rgb, anchor="mm")
    if sub:
        sub_y = 315 if has_both else 375
        d.text((W // 2, sub_y), sub, font=_font(44), fill=(212, 224, 240), anchor="mm")
    if bar_frac >= 0.0:
        bx0, by0, bx1, by1 = 54, 378, W - 54, 434
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=12, fill=(28, 34, 44), outline=(70, 82, 100), width=3)
        fw = int((bx1 - bx0 - 12) * np.clip(bar_frac, 0.04, 1.0))
        gd.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 6 + fw, by1 - 6], radius=9, fill=acc_rgb)
    blur = glow.filter(ImageFilter.GaussianBlur(10))
    arr = np.asarray(im, float) + np.asarray(blur, float) * 0.55 + np.asarray(glow, float)
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    return G.frozen(np.dstack([np.asarray(out), np.full((H, W), 255, np.uint8)]))


@lru_cache(maxsize=None)
def stencil_tex(text: str, fg: str = "#FFD23F", bg: str = "#222732", w: int = 240, h: int = 120) -> np.ndarray:
    """In-world stencil label plate (for shelf floors L1..L6 and bay numbers 1..5)."""
    im = Image.new("RGB", (w, h), tuple(int(v * 255) for v in G.rgb(bg)))
    d = ImageDraw.Draw(im)
    fg_rgb = tuple(int(v * 255) for v in G.rgb(fg))
    d.rounded_rectangle([6, 6, w - 7, h - 7], radius=14, outline=fg_rgb, width=4)
    fsize = 74 if len(text) <= 2 else 54
    d.text((w // 2, h // 2 + 2), text, font=_font(fsize), fill=fg_rgb, anchor="mm")
    return G.frozen(np.dstack([np.asarray(im), np.full((h, w), 255, np.uint8)]))


# ── Backdrop & Workbench Environment ─────────────────────────────────────────────────────
@lru_cache(maxsize=None)
def studio_backdrop(look_az: float = 90.0, spread: float = 95.0, radius: float = 24.0) -> m.Group:
    """Curved warm workshop wall & studio horizon behind the camera view, with a warm wooden
    wainscot ledge and a detailed bench power-supply unit in the far distance."""
    nu, nv = 140, 96
    az = np.radians(np.linspace(look_az - spread, look_az + spread, nu))
    z = np.linspace(-8.0, 16.0, nv)
    A, Z = np.meshgrid(az, z, indexing="ij")
    P = np.stack([radius * np.cos(A), radius * np.sin(A), Z], -1)
    el = np.degrees(np.arctan2(Z, radius))
    stops = [
        (-20, "#3D291A"),
        (-4,  "#5A3C26"),
        (3,   "#9E6A42"),
        (14,  "#3E4F6C"),
        (30,  "#1F2B3E"),
    ]
    col = np.stack([np.interp(el, [s[0] for s in stops], [G.rgb(s[1])[c] for s in stops]) for c in range(3)], -1)
    for az_c, el_c, rad_deg, tint, strength in (
        (look_az - 20.0, 6.5, 12.0, "#FFD194", 0.48),
        (look_az + 18.0, 9.0, 14.0, "#7AB8FF", 0.32),
        (look_az - 1.0,  1.5, 10.0, "#FFB86C", 0.40),
    ):
        da = (np.degrees(A) - az_c) / rad_deg
        de = (el - el_c) / (rad_deg * 0.65)
        k = np.exp(-0.5 * (da**2 + de**2))[..., None] * strength
        col = col * (1 - k) + G.rgb(tint) * k
    a = (np.arange(nu - 1)[:, None] * nv + np.arange(nv - 1)[None]).ravel()
    F = np.concatenate([np.stack([a, a + nv, a + nv + 1], 1), np.stack([a, a + nv + 1, a + 1], 1)])
    wall = m.MeshMobject(P.reshape(-1, 3), F, vertex_colors=np.c_[np.clip(col, 0, 1).reshape(-1, 3), np.ones(nu * nv)])

    # Clean wooden back ledge along the rear of the workbench (no unshaded primitive boxes or cylinders)
    ledge_parts = [
        (G.box((0.0, 5.2, 0.45), (19.0, 0.35, 1.05)), "#473222"),
        (G.box((0.0, 5.0, 0.98), (19.0, 0.48, 0.12)), "#63442C"),
    ]
    return m.Group(wall, G.coloured(ledge_parts, roughness=0.6))


@lru_cache(maxsize=None)
def workbench() -> m.Group:
    """The oak tabletop at z = 0 and the bevelled charcoal silicone test mat at z = 0.028."""
    g = m.Group()
    x0, x1, y0, y1 = -9.5, 9.5, -7.5, 5.5
    q_wood = G.quad_parts(
        [(x0, y1, 0.0), (x1, y1, 0.0), (x1, y0, 0.0), (x0, y0, 0.0)],
        uv=((0, 0), (2.2, 0), (2.2, 2.2), (0, 2.2)),
    )
    g.add(G.quads([q_wood], wood_tex(), roughness=0.52, reflectance=0.42))
    g.add(G.solid(G.box((0.0, y0, -0.15), (x1 - x0, 0.12, 0.30)), "#4E301A", roughness=0.6))

    mx0, mx1, my0, my1, mz = -3.4, 3.4, -3.1, 2.9, 0.028
    g.add(G.solid(G.rounded_box(((mx0 + mx1) / 2, (my0 + my1) / 2, mz / 2), (mx1 - mx0, my1 - my0, mz), radius=0.18, n_arc=10), "#1B2029", roughness=0.82))
    q_mat = G.quad_parts(
        [(mx0 + 0.08, my1 - 0.08, mz + 0.003), (mx1 - 0.08, my1 - 0.08, mz + 0.003),
         (mx1 - 0.08, my0 + 0.08, mz + 0.003), (mx0 + 0.08, my0 + 0.08, mz + 0.003)],
        uv=((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    g.add(G.quads([q_mat], mat_tex(), roughness=0.85, reflectance=0.25))
    return g


# ── Asset 1: Smartphone on Dock + Twin OLED Timers + Charger Brick ──────────────────────
def oled_module(
    center,
    size,
    title: str,
    value: str,
    sub: str = "",
    accent: str = "#FFD23F",
    bar_frac: float = -1.0,
    pitch_deg: float = 34.0,
    yaw_deg: float = 0.0,
    variant: int = 1,
) -> m.Group:
    """A physical desktop hardware OLED meter/timer module with anodized casing, rubber feet,
    and an angled glowing OLED display face."""
    cx, cy, cz = center
    w, d, h = size
    pitch = np.radians(pitch_deg)
    yaw = np.radians(yaw_deg)
    g = m.Group()
    g.add(G.solid(G.rounded_box((cx, cy, cz - h * 0.32), (w * 1.04, d * 1.08, h * 0.36), radius=0.06, n_arc=8, yaw=yaw), "#2B323E" if variant == 1 else "#363E4D", roughness=0.38, metallic=0.75))
    body_col = "#1D222B" if variant == 1 else "#252C38"
    g.add(G.solid(G.rounded_box((cx, cy, cz + h * 0.12), (w, d, h * 0.72), radius=0.07, n_arc=8, pitch=pitch, yaw=yaw), body_col, roughness=0.42, metallic=0.6))
    g.add(G.solid(G.box((cx, cy + d * 0.35, cz + h * 0.45), (w * 0.88, 0.07, 0.06), pitch=pitch, yaw=yaw), accent, lit=False))

    cp, sp = np.cos(pitch), np.sin(pitch)
    cy_, sy_ = np.cos(yaw), np.sin(yaw)
    Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    Ry = np.array([[cy_, -sy_, 0], [sy_, cy_, 0], [0, 0, 1]])
    R = Ry @ Rp
    fw, fd = w * 0.44, d * 0.42
    z_top = h * 0.36 + 0.025
    local_corners = [
        np.array([-fw,  fd, z_top]),
        np.array([ fw,  fd, z_top]),
        np.array([ fw, -fd, z_top]),
        np.array([-fw, -fd, z_top]),
    ]
    world_corners = [R @ p + np.array([cx, cy, cz + h * 0.12]) for p in local_corners]
    tex = oled_face_tex(title, value, sub, accent, bar_frac)
    g.add(G.quads([G.quad_parts(world_corners)], tex, lit=False))
    return g


def timer_column_3d(center, max_h: float, frac: float, color: str, label_blocks: int = 6) -> m.Group:
    """A physical vertical 3D segmented light column rising from a timer dock to compare
    0-80% time vs 80-100% time visually."""
    cx, cy, cz = center
    g = m.Group()
    g.add(G.solid(G.box((cx, cy + 0.12, cz + max_h / 2), (0.36, 0.10, max_h + 0.12)), "#2C3340", roughness=0.35, metallic=0.8))
    bh = (max_h - 0.08) / label_blocks
    lit_parts, dim_parts = [], []
    active_n = int(round(frac * label_blocks))
    for i in range(label_blocks):
        bz = cz + 0.06 + (i + 0.5) * bh
        blk = G.rounded_box((cx, cy, bz), (0.28, 0.15, bh * 0.78), radius=0.03, n_arc=6)
        if i < active_n:
            lit_parts.append((blk, color))
        else:
            dim_parts.append((blk, "#232934"))
    if dim_parts:
        g.add(G.coloured(dim_parts, roughness=0.6, metallic=0.2))
    if lit_parts:
        g.add(G.coloured(lit_parts, lit=False))
    return g


def smartphone_dock(
    center=(-0.82, 0.05, 0.03),
    charge_pct: int = 80,
    lid_open: float = 0.0,
    fast_tail_red: bool = False,
    header_sub: str = "FAST CHARGING",
    variant: int = 1,
) -> m.Group:
    """The hero smartphone on an angled brushed-aluminum desk dock.
    Features a high-resolution chamfered metallic outer bezel, raised inner battery bay walls
    forming a recessed cavity, 10 3D glowing charge segments inside the cavity, a recessed
    bottom USB-C port bezel, side buttons, and an OLED status display."""
    cx, cy, cz = center
    pitch_deg = 28.0 if variant == 1 else 24.0
    pitch = np.radians(pitch_deg)
    cp, sp = np.cos(pitch), np.sin(pitch)
    Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])

    def to_world(lx, ly, lz):
        return Rp @ np.array([lx, ly, lz], float) + np.array([cx, cy, cz + 1.02])

    g = m.Group()
    # Heavy brushed-aluminum desk stand / dock
    dock_parts = [
        (G.rounded_box((cx, cy + 0.1, cz + 0.07), (1.75, 1.45, 0.14), radius=0.10, n_arc=10), "#AEB8C6"),
        (G.box((cx, cy + 0.25, cz + 0.52), (1.05, 0.26, 0.88), pitch=-0.25), "#8E99A8"),
        (G.rounded_box((cx, cy - 0.58, cz + 0.18), (1.85, 0.26, 0.20), radius=0.06, n_arc=8), "#768292"),
    ]
    g.add(G.coloured(dock_parts, roughness=0.30, metallic=0.85))

    # Smartphone outer anodized chassis (smooth 14-segment corner arcs, metallic frame)
    pw, pd, ph = 2.05, 3.85, 0.32
    chassis_col = "#C8D0DC" if variant == 1 else "#4A566A"
    g.add(G.solid(G.rounded_box((cx, cy, cz + 1.02), (pw, pd, ph), radius=0.24, n_arc=14, pitch=pitch), chassis_col, roughness=0.25, metallic=0.90))

    # Side volume & power buttons on the outer aluminum frame
    btn_parts = [
        (G.rounded_box(to_world(-pw * 0.51,  0.65, 0.0), (0.06, 0.42, 0.10), radius=0.02, pitch=pitch), "#8C96A6"),
        (G.rounded_box(to_world(-pw * 0.51,  0.10, 0.0), (0.06, 0.42, 0.10), radius=0.02, pitch=pitch), "#8C96A6"),
        (G.rounded_box(to_world( pw * 0.51,  0.40, 0.0), (0.06, 0.52, 0.10), radius=0.02, pitch=pitch), "#8C96A6"),
    ]
    g.add(G.coloured(btn_parts, roughness=0.3, metallic=0.85))

    # Dark inner display/battery bay recess floor
    g.add(G.solid(G.rounded_box(to_world(0, 0, 0.02), (pw * 0.88, pd * 0.90, ph * 0.65), radius=0.14, n_arc=10, pitch=pitch), "#10141C", roughness=0.70))

    # Physical raised inner battery-bay walls creating a real recessed 3D cavity around the 10 charge blocks
    wall_z = ph * 0.44
    bay_w = pw * 0.78
    by0, by1 = -pd * 0.40, pd * 0.15
    bay_len = by1 - by0
    bay_cy = (by0 + by1) / 2
    cavity_walls = [
        (G.box(to_world(-bay_w * 0.51, bay_cy, wall_z), (0.06, bay_len + 0.08, 0.18), pitch=pitch), "#566276"),
        (G.box(to_world( bay_w * 0.51, bay_cy, wall_z), (0.06, bay_len + 0.08, 0.18), pitch=pitch), "#566276"),
        (G.box(to_world(0.0, by1 + 0.03, wall_z), (bay_w + 0.08, 0.06, 0.18), pitch=pitch), "#566276"),
        (G.box(to_world(0.0, by0 - 0.03, wall_z), (bay_w + 0.08, 0.06, 0.18), pitch=pitch), "#566276"),
    ]
    g.add(G.coloured(cavity_walls, roughness=0.32, metallic=0.82))

    # Top OLED status screen inside the phone ("80% · FAST CHARGING")
    hdr_acc = "#FF4B42" if fast_tail_red else ("#52E07A" if "LIMIT" in header_sub else "#FFC83B")
    hdr_tex = oled_face_tex("BATTERY STATE", f"{charge_pct}%", header_sub, accent=hdr_acc)
    hw, hd, hz = pw * 0.39, 0.44, ph * 0.54
    hy_c = pd * 0.31
    hdr_corners = [
        to_world(-hw, hy_c + hd, hz),
        to_world( hw, hy_c + hd, hz),
        to_world( hw, hy_c - hd, hz),
        to_world(-hw, hy_c - hd, hz),
    ]
    g.add(G.quads([G.quad_parts(hdr_corners)], hdr_tex, lit=False))

    # 10 physical 3D battery charge blocks recessed inside the cavity walls (blocks 1..10)
    n_lit = int(round(charge_pct / 10.0))
    lit_blocks, dim_blocks, rim_blocks = [], [], []
    step_y = (by1 - by0) / 10.0
    for i in range(10):
        by = by0 + (i + 0.5) * step_y
        b_center = to_world(0.0, by, ph * 0.42)
        blk = G.rounded_box(b_center, (bay_w * 0.92, step_y * 0.72, 0.14), radius=0.035, n_arc=6, pitch=pitch)
        is_last20 = i >= 8
        if i < n_lit:
            col = "#FF4B42" if (is_last20 and fast_tail_red) else "#FFC83B"
            lit_blocks.append((blk, col))
        else:
            dim_blocks.append((blk, "#1E2430"))
            if is_last20:
                rim = G.box(to_world(0.0, by, ph * 0.43), (bay_w * 0.95, step_y * 0.78, 0.05), pitch=pitch)
                rim_blocks.append((rim, "#FF5248" if fast_tail_red else "#FFD23F"))
    # 80% threshold rule trimmed cleanly inside the recessed battery cavity (never overhanging the bezel)
    div_y = by0 + 8.0 * step_y
    g.add(G.solid(G.box(to_world(0.0, div_y, ph * 0.49), (bay_w * 0.96, 0.04, 0.10), pitch=pitch), "#FFD23F", lit=False))

    if dim_blocks:
        g.add(G.coloured(dim_blocks, roughness=0.55, metallic=0.25))
    if rim_blocks:
        g.add(G.coloured(rim_blocks, lit=False))
    if lit_blocks:
        g.add(G.coloured(lit_blocks, lit=False))

    if lid_open > 0.01:
        # Cohesive metallic frame + glass screen cover hinged open upward-back (+y, +z) so it stays 100% inside x margins
        lift_c = to_world(0.0, lid_open * 1.15, ph * 0.65 + lid_open * 0.65)
        lp = pitch + 0.32 * lid_open
        cl, sl = np.cos(lp), np.sin(lp)
        R_lid = np.array([[1, 0, 0], [0, cl, -sl], [0, sl, cl]])
        bezel_parts = [
            (G.box(lift_c + R_lid @ np.array([-pw * 0.43, 0.0, 0.0]), (0.08, pd * 0.90, 0.07), pitch=lp), "#B4C0D0"),
            (G.box(lift_c + R_lid @ np.array([ pw * 0.43, 0.0, 0.0]), (0.08, pd * 0.90, 0.07), pitch=lp), "#B4C0D0"),
            (G.box(lift_c + R_lid @ np.array([0.0,  pd * 0.42, 0.0]), (pw * 0.90, 0.10, 0.07), pitch=lp), "#B4C0D0"),
            (G.box(lift_c + R_lid @ np.array([0.0, -pd * 0.42, 0.0]), (pw * 0.90, 0.10, 0.07), pitch=lp), "#B4C0D0"),
        ]
        g.add(G.coloured(bezel_parts, roughness=0.25, metallic=0.88))
        g.add(
            G.solid(
                G.rounded_box(lift_c, (pw * 0.82, pd * 0.82, 0.04), radius=0.10, n_arc=8, pitch=lp),
                "#9AD4FF",
                roughness=0.08,
                metallic=0.25,
                reflectance=0.92,
                opacity=0.14,
            )
        )
    return g


def _bezier(p0, p1, p2, p3, n: int = 44) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2, p3 = [np.asarray(p, float) for p in (p0, p1, p2, p3)]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t**2 * p2 + t**3 * p3


def charger_and_cable(
    phone_center=(-0.82, 0.05, 0.03),
    laptop_brick: bool = False,
    pulse_color: str = "#36D6E7",
    bottleneck_red: bool = False,
    pitch_deg: float = 28.0,
) -> m.Group:
    """The desk charger brick ('20W FAST' or large '100W LAPTOP') placed cleanly in the lower
    foreground on the mat, connected via a smooth cubic-Bézier USB-C cable into the bottom edge
    port of the phone chassis (never clipping the phone corner or top face)."""
    px, py, pz = phone_center
    pitch = np.radians(pitch_deg)
    cp, sp = np.cos(pitch), np.sin(pitch)
    Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])

    # Exact bottom-edge center of the tilted phone chassis (local y = -3.85/2 = -1.925, local z = 0)
    port_edge = Rp @ np.array([0.0, -1.925, 0.0], float) + np.array([px, py, pz + 1.02])
    port_dir = Rp @ np.array([0.0, -1.0, 0.0], float)  # outward along the phone's bottom edge

    g = m.Group()
    # Place the charger brick on the front-left of the mat, completely inside x >= -1.85 so it never clips at the left border
    bx, by = px - 0.52, py - 2.38
    if not laptop_brick:
        bw, bd, bh = 0.92, 0.72, 0.42
        g.add(G.solid(G.rounded_box((bx, by, pz + bh / 2), (bw, bd, bh), radius=0.08, n_arc=8), "#E8ECF2", roughness=0.32, metallic=0.15))
        tex = oled_face_tex("CHARGER", "20W FAST", "USB-C PD", accent="#36D6E7")
    else:
        bw, bd, bh = 1.12, 0.84, 0.52
        g.add(G.solid(G.rounded_box((bx, by, pz + bh / 2), (bw, bd, bh), radius=0.09, n_arc=8), "#242A34", roughness=0.35, metallic=0.65))
        tex = oled_face_tex("HIGH POWER", "100W", "LAPTOP BRICK", accent="#36D6E7")

    q = G.quad_parts([
        (bx - bw * 0.42, by + bd * 0.38, pz + bh + 0.015),
        (bx + bw * 0.42, by + bd * 0.38, pz + bh + 0.015),
        (bx + bw * 0.42, by - bd * 0.38, pz + bh + 0.015),
        (bx - bw * 0.42, by - bd * 0.38, pz + bh + 0.015),
    ])
    g.add(G.quads([q], tex, lit=False))

    # USB-C plug housing seated flush into the phone's bottom edge port
    plug_center = port_edge + port_dir * 0.14
    collar_col = "#FF4B42" if bottleneck_red else pulse_color
    g.add(G.solid(G.rounded_box(plug_center, (0.30, 0.28, 0.15), radius=0.04, n_arc=6, pitch=pitch), "#202630", roughness=0.3, metallic=0.85))
    g.add(G.solid(G.rounded_box(port_edge + port_dir * 0.05, (0.34, 0.10, 0.17), radius=0.03, n_arc=6, pitch=pitch), collar_col, lit=False))

    # Smooth cubic-Bézier cable curve from the right side of the brick into the USB-C plug tail
    p0 = np.array([bx + bw * 0.50, by + 0.05, pz + 0.20])
    p1 = np.array([bx + bw * 0.50 + 0.45, by + 0.02, pz + 0.18])
    p3 = port_edge + port_dir * 0.26
    p2 = p3 + port_dir * 0.48 + np.array([0.12, -0.05, -0.08])
    curve = _bezier(p0, p1, p2, p3, n=44)
    r_cable = 0.052 if not laptop_brick else 0.066
    g.add(G.solid(G.tube(curve, r_cable, sides=16), "#2D3542", roughness=0.50, metallic=0.35))

    # Input mains power cord running from the back-left of the charger brick off the edge of the bench
    m0 = np.array([bx - bw * 0.48, by - 0.04, pz + 0.18])
    m1 = np.array([bx - bw * 0.48 - 0.55, by - 0.18, pz + 0.14])
    m2 = np.array([bx - bw * 0.48 - 1.15, by - 0.45, pz + 0.12])
    m3 = np.array([bx - bw * 0.48 - 1.85, by - 0.85, pz + 0.10])
    mains_curve = _bezier(m0, m1, m2, m3, n=28)
    g.add(G.solid(G.tube(mains_curve, r_cable * 0.92, sides=14), "#232934", roughness=0.55, metallic=0.25))

    # Smooth glowing current bands wrapped snugly around the cable curve (no protruding sphere blobs)
    band_parts = []
    for i0 in (8, 18, 28, 36):
        band_parts.append((G.tube(curve[i0 : i0 + 4], r_cable * 1.18, sides=16), pulse_color))
    g.add(G.coloured(band_parts, lit=False))
    return g


# ── Asset 2 & 3: Cutaway Battery Cell, 6-Story Carbon Garage, Ions & Silver Spikes ──────
FLOOR_ZS = (0.85, 1.37, 1.89, 2.41, 2.93, 3.45)   # 6 carbon shelf floors L1..L6 (0.52 m vertical pitch, lifted clear of caption zone)
BAY_XS = (-0.06, 0.34, 0.74, 1.14, 1.54)           # 5 parking bays per floor (compact pitch so all 5 columns sit left of the right button rail)
SHELF_Y = 0.0
SHELF_D = 1.16


def bay_pos(floor_idx: int, bay_idx: int, y_off: float = 0.0) -> np.ndarray:
    """World (x, y, z) centre for an ion seated on floor `floor_idx` (0..5) in bay `bay_idx` (0..4)."""
    return np.array([BAY_XS[bay_idx], SHELF_Y + y_off, FLOOR_ZS[floor_idx] + 0.165], float)


def golden_ion_sphere(center, r: float = 0.115, nu: int = 24, nv: int = 16) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """A self-illuminated golden lithium ion sphere with warm 3D studio shading baked directly into
    its vertex colours (bright cream-gold specular highlight, rich `#FFC83B` body, warm amber lower
    hemisphere), so it never turns dark olive/brown under shelf shadows or pink under red light."""
    V, F = G.sphere_mesh(center, r, nu=nu, nv=nv)
    c = np.asarray(center, float)
    N = V - c
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    light_dir = np.array([-0.48, -0.62, 0.62])
    light_dir /= np.linalg.norm(light_dir)
    view_dir = np.array([-0.32, -0.88, 0.35])
    view_dir /= np.linalg.norm(view_dir)
    half_v = (light_dir + view_dir) / np.linalg.norm(light_dir + view_dir)

    ndotl = np.clip(N @ light_dir, 0.0, 1.0)
    spec = np.clip(N @ half_v, 0.0, 1.0) ** 18
    rim = (1.0 - np.clip(N @ view_dir, 0.0, 1.0)) ** 2.2

    shadow_gold = G.rgb("#C87A14")
    mid_gold = G.rgb("#FFC42E")
    bright_gold = G.rgb("#FFE47A")
    spec_white = G.rgb("#FFFDF2")

    col = (
        shadow_gold * (1.0 - ndotl)[:, None]
        + mid_gold * (ndotl * 0.85)[:, None]
        + bright_gold * (0.25 * rim)[:, None]
        + spec_white * (0.72 * spec)[:, None]
    )
    C = np.c_[np.clip(col, 0.0, 1.0), np.ones(len(V))]
    return V, F, C


def _pack_vertex_coloured(spheres: list[tuple[np.ndarray, np.ndarray, np.ndarray]]) -> m.MeshMobject:
    V_all, F_all, C_all, off = [], [], [], 0
    for v, f, c in spheres:
        V_all.append(v)
        F_all.append(f + off)
        C_all.append(c)
        off += len(v)
    return m.MeshMobject(np.concatenate(V_all), np.concatenate(F_all), vertex_colors=np.concatenate(C_all))


def carbon_garage(
    occupied: dict[tuple[int, int], str] | None = None,
    open_ring_color: str = "#36D6E7",
    telemetry_title: str = "BATTERY CELL",
    telemetry_val: str = "10% · OPEN",
    telemetry_sub: str = "FLOW: MAX",
    telemetry_acc: str = "#36D6E7",
    throttle_frac: float = 0.92,
    throttle_col: str = "#36D6E7",
    shelf_open_k: float = 1.0,
    variant: int = 1,
) -> m.Group:
    """The cutaway battery cell interior sitting on the workbench."""
    occupied = occupied or {}
    g = m.Group()

    # Outer cutaway aluminum battery casing tray & rear frame posts on the desk
    casing_parts = [
        (G.rounded_box((0.18, 0.15, 0.14), (4.75, 2.25, 0.22), radius=0.12, n_arc=8), "#8C98A8"),
        (G.box((-2.15, 0.15, 2.15), (0.22, 1.85, 4.00)), "#6E7B8C"),
        (G.box((2.12, 0.15, 2.15), (0.24, 1.85, 4.00)), "#C86D3B"),
        (G.box((0.02, 1.05, 2.15), (4.45, 0.16, 4.00)), "#1E242E"),
    ]
    g.add(G.coloured(casing_parts, roughness=0.35, metallic=0.82))
    q_back = G.quad_parts(
        [(-2.02, 0.95, 4.05), (1.98, 0.95, 4.05), (1.98, 0.95, 0.25), (-2.02, 0.95, 0.25)],
        uv=((0, 0), (1, 0), (1, 1), (0, 1)),
    )
    g.add(G.quads([q_back], cell_backplate_tex(), roughness=0.55, reflectance=0.35))

    # Left cathode block (layered lithium metal oxide slabs at x = -1.55)
    cathode_parts = []
    for fz0 in FLOOR_ZS:
        z_s = FLOOR_ZS[0] + (fz0 - FLOOR_ZS[0]) * shelf_open_k
        cathode_parts.append((G.rounded_box((-1.55, SHELF_Y, z_s), (0.82, SHELF_D * 0.92, 0.16), radius=0.04, n_arc=6), "#3F325E"))
    g.add(G.coloured(cathode_parts, roughness=0.48, metallic=0.45))

    # Hardware current throttle bar mounted on the left collector post (x = -2.08)
    g.add(G.solid(G.rounded_box((-2.08, -0.78, 2.15), (0.34, 0.16, 2.95), radius=0.05, n_arc=6), "#151920", roughness=0.5))
    th_h = 2.65 * np.clip(throttle_frac, 0.08, 1.0)
    g.add(G.solid(G.rounded_box((-2.08, -0.84, 0.80 + th_h / 2), (0.22, 0.12, th_h), radius=0.04, n_arc=6), throttle_col, lit=False))

    # Porous separator membrane at x = -0.80 (capped at z = 3.58 below the top marquee sign so it NEVER slices across the marquee text)
    sep_ribs = [
        (G.box((-0.80,  0.58, 1.95), (0.06, 0.08, 3.26)), "#7E8FA6"),
        (G.box((-0.80,  0.00, 3.58), (0.06, 1.22, 0.07)), "#7E8FA6"),
        (G.box((-0.80,  0.00, 0.32), (0.06, 1.22, 0.07)), "#7E8FA6"),
    ]
    g.add(G.coloured(sep_ribs, roughness=0.35, metallic=0.7))
    g.add(
        G.solid(
            G.box((-0.80, SHELF_Y, 1.95), (0.035, SHELF_D, 3.22)),
            "#A8D8F0",
            roughness=0.15,
            metallic=0.1,
            reflectance=0.85,
            opacity=0.22,
        )
    )

    # 6 Stacked Graphite Carbon Shelves (L1..L6) on the right (x = -0.34 .. +1.86)
    sx0, sx1 = -0.34, 1.86
    sw = sx1 - sx0
    scx = (sx0 + sx1) / 2
    sy0, sy1 = SHELF_Y - SHELF_D / 2, SHELF_Y + SHELF_D / 2
    g_tex = graphite_tex(variant)

    slab_meshes = []
    lip_meshes = []
    copper_ribs = []
    top_quads = []
    stencil_quads = []
    open_rings = []
    gold_rings = []
    ion_spheres = []

    for fi, fz0 in enumerate(FLOOR_ZS):
        fz = FLOOR_ZS[0] + (fz0 - FLOOR_ZS[0]) * shelf_open_k
        sh = 0.095
        slab_meshes.append((G.rounded_box((scx, SHELF_Y, fz), (sw, SHELF_D, sh), radius=0.04, n_arc=6), "#262C37"))
        # Low-profile mitred front and left metallic bezel rims so the top lattice and cyan bays stay visible on every floor L1..L6
        lip_meshes.append((G.box((scx - 0.01, sy0 - 0.012, fz - 0.006), (sw + 0.04, 0.04, sh * 0.78)), "#4C586E"))
        lip_meshes.append((G.box((sx0 - 0.012, SHELF_Y - 0.01, fz - 0.006), (0.04, SHELF_D + 0.04, sh * 0.78)), "#56647C"))
        # Copper collector busbar tie at the right end (+x) of each shelf
        copper_ribs.append((G.box((sx1 + 0.10, SHELF_Y, fz), (0.18, SHELF_D * 0.86, sh * 1.15)), "#D47640"))

        zt = fz + sh / 2 + 0.005
        top_quads.append(
            G.quad_parts(
                [(sx0 + 0.03, sy1 - 0.03, zt), (sx1 - 0.03, sy1 - 0.03, zt),
                 (sx1 - 0.03, sy0 + 0.03, zt), (sx0 + 0.03, sy0 + 0.03, zt)],
                uv=((0, 0), (1, 0), (1, 1), (0, 1)),
            )
        )

        st_tex = stencil_tex(f"L{fi + 1}")
        st_corners = [
            (sx1 - 0.24, sy0 - 0.042, fz + 0.048),
            (sx1 - 0.08, sy0 - 0.042, fz + 0.048),
            (sx1 - 0.08, sy0 - 0.042, fz - 0.048),
            (sx1 - 0.24, sy0 - 0.042, fz - 0.048),
        ]
        stencil_quads.append((G.quad_parts(st_corners), st_tex))

        # 5 Hexagonal Ion Parking Bays along each shelf (elevated slightly so cyan rings are clearly visible across L1..L6)
        for bi, bx in enumerate(BAY_XS):
            ring_z = fz + sh / 2 + 0.024
            ring_geom = G.ring_prism((bx, SHELF_Y, ring_z), r_outer=0.145, r_inner=0.100, h=0.036, n=6)
            occ_col = occupied.get((fi, bi))
            if occ_col:
                gold_rings.append((ring_geom, occ_col))
                iz = fz + 0.160
                ion_spheres.append(golden_ion_sphere((bx, SHELF_Y, iz), r=0.115))
            else:
                open_rings.append((ring_geom, open_ring_color))

    g.add(G.coloured(slab_meshes, roughness=0.48, metallic=0.28))
    g.add(G.coloured(lip_meshes, roughness=0.32, metallic=0.72))
    g.add(G.coloured(copper_ribs, roughness=0.28, metallic=0.90))
    g.add(G.quads(top_quads, g_tex, roughness=0.52, reflectance=0.40))
    for q_part, s_tex in stencil_quads:
        g.add(G.quads([q_part], s_tex, lit=False))

    # Bay column number plates ('1'..'5') mounted along the front lip of floor L3
    for bi, bx in enumerate(BAY_XS):
        b_col = "#FFC83B" if (2, bi) in occupied else open_ring_color
        b_tex = stencil_tex(str(bi + 1), fg=b_col, bg="#161A22", w=140, h=110)
        fz3 = FLOOR_ZS[0] + (FLOOR_ZS[2] - FLOOR_ZS[0]) * shelf_open_k
        bc = [
            (bx - 0.085, sy0 - 0.048, fz3 + 0.062),
            (bx + 0.085, sy0 - 0.048, fz3 + 0.062),
            (bx + 0.085, sy0 - 0.048, fz3 - 0.062),
            (bx - 0.085, sy0 - 0.048, fz3 - 0.062),
        ]
        g.add(G.quads([G.quad_parts(bc)], b_tex, lit=False))

    if open_rings:
        g.add(G.coloured(open_rings, lit=False))
    if gold_rings:
        g.add(G.coloured(gold_rings, lit=False))
    if ion_spheres:
        g.add(_pack_vertex_coloured(ion_spheres))

    # Hardware OLED Telemetry Header bolted across the top of the cell frame (z = 3.92, centered over the shelves inside TOP safe zone)
    g.add(
        oled_module(
            center=(0.38, 0.25, 3.92),
            size=(2.45, 0.62, 0.38),
            title=telemetry_title,
            value=telemetry_val,
            sub=telemetry_sub,
            accent=telemetry_acc,
            pitch_deg=58.0,
            yaw_deg=-15.0,
        )
    )
    return g


def free_ions(positions_colors: list[tuple[tuple[float, float, float], str]], radius: float = 0.115) -> m.Group:
    """Self-illuminated 3D-shaded golden lithium ion spheres streaming in mid-air or squeezing along a shelf."""
    if not positions_colors:
        return m.Group()
    spheres = [golden_ion_sphere(pos, r=radius) for pos, _ in positions_colors]
    return m.Group(_pack_vertex_coloured(spheres))


def _crystal_branch(p0, p1, r0: float, r1: float = 0.005, sides: int = 12, n_steps: int = 8):
    """A smooth, organic multi-ring crystalline metallic needle from p0 to p1 (no floating fragments)."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = np.linalg.norm(d) + 1e-12
    t = d / L
    ref = np.array([0, 0, 1.0]) if abs(t[2]) < 0.9 else np.array([1.0, 0, 0])
    a = np.cross(t, ref)
    a /= np.linalg.norm(a) + 1e-12
    b = np.cross(t, a)
    ang = np.linspace(0, 2 * np.pi, sides, endpoint=False)
    # Slight star-ridge profile so metallic specular highlights glint along the crystal ribs
    ridge = 1.0 + 0.12 * np.cos(6 * ang)
    rings = []
    for s in np.linspace(0.0, 1.0, n_steps):
        rad = r0 * (1.0 - s) ** 0.75 + r1 * s
        c = p0 + s * d
        ring = c + rad * ridge[:, None] * (np.cos(ang)[:, None] * a + np.sin(ang)[:, None] * b)
        rings.append(ring)
    return G.loft(rings, caps=True, hard_caps=False)


def dendrite_spikes(floors=(1, 2, 3, 4), growth: float = 1.0, variant: int = 1) -> m.Group:
    """Asset 3: Contiguous, organic branching metallic silver lithium dendrites growing outward
    from the front carbon shelf lip (`x = -0.36`) across the electrolyte channel toward the
    separator membrane (`x = -0.80`), with zero floating fragments or shelf interpenetration."""
    g = m.Group()
    silver_parts = []
    fault_rings = []
    sx_front = -0.355
    sy_front = SHELF_Y - 0.10

    for fi in floors:
        fz = FLOOR_ZS[fi] + 0.01
        # Metallic lithium root collar plated onto the front carbon shelf edge
        root_p0 = np.array([sx_front + 0.01, sy_front, fz])
        root_p1 = np.array([sx_front - 0.07 * growth, sy_front, fz + 0.02])
        silver_parts.append((_crystal_branch(root_p0, root_p1, r0=0.072, r1=0.048, sides=14, n_steps=6), "#DCE8F8"))

        # Main dendrite needle trunk growing left (-x) across the open channel toward x = -0.80
        main_len = (0.43 if fi in (2, 3) else 0.35) * growth
        p_tip = root_p0 + np.array([-main_len, -0.04, 0.05 if fi % 2 == 0 else -0.04])
        r_trunk = 0.054 if variant == 1 else 0.064
        silver_parts.append((_crystal_branch(root_p0, p_tip, r0=r_trunk, r1=0.005, sides=14, n_steps=10), "#F2F7FF"))

        # Contiguous secondary and tertiary crystal branches rooted directly on the trunk axis
        branch_specs = [
            (0.26, -0.13,  0.11, 0.21),
            (0.42,  0.11, -0.10, 0.19),
            (0.58, -0.10, -0.11, 0.16),
            (0.72,  0.08,  0.10, 0.13),
        ]
        if variant == 2:
            branch_specs += [
                (0.34,  0.09,  0.12, 0.17),
                (0.50, -0.11,  0.09, 0.15),
            ]
        for b_frac, dy, dz, b_len in branch_specs:
            p_b0 = root_p0 + b_frac * (p_tip - root_p0)
            p_b1 = p_b0 + np.array([-b_len * growth, dy * growth, dz * growth])
            silver_parts.append((_crystal_branch(p_b0, p_b1, r0=r_trunk * 0.62, r1=0.004, sides=12, n_steps=7), "#E4EEFC"))
            # Small tertiary twig off the secondary branch
            p_t0 = p_b0 + 0.52 * (p_b1 - p_b0)
            p_t1 = p_t0 + np.array([-0.08 * growth, 0.5 * dy * growth, 0.6 * dz * growth])
            silver_parts.append((_crystal_branch(p_t0, p_t1, r0=r_trunk * 0.35, r1=0.003, sides=10, n_steps=5), "#D6E4F8"))

        # 3D multi-ray crimson short-circuit spark star at the separator plane (x = -0.78) where the spike tip pierces (no flat 2D disc)
        if growth >= 0.85 and fi in (2, 3):
            sc = np.array([-0.78, p_tip[1], p_tip[2]])
            for dx_s, dy_s, dz_s in (
                ( 0.05,  0.09,  0.09),
                ( 0.05, -0.09,  0.09),
                ( 0.05,  0.09, -0.09),
                ( 0.05, -0.09, -0.09),
                (-0.04,  0.00,  0.11),
                (-0.04,  0.00, -0.11),
            ):
                fault_rings.append(
                    (_crystal_branch(sc, sc + np.array([dx_s, dy_s, dz_s]), r0=0.024, r1=0.003, sides=8, n_steps=4), "#FF4B42")
                )

    if silver_parts:
        g.add(G.coloured(silver_parts, roughness=0.14, metallic=0.95, reflectance=0.95))
    if fault_rings:
        g.add(G.coloured(fault_rings, lit=False))
    return g
