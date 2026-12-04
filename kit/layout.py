"""9:16 layout: frame, platform safe zones, named regions.

Everything is defined in pixels of a 1080×1920 frame (y down from the top, as screenshots and
platform guides measure) and converted to scene units (8 × 14.22, y up, origin at the centre),
so the same layout holds at 540×960 or 1440×2560.

Safe zones. There is no official spec; published guides disagree (see NOTES.md). Two tiers:
- HARD: the organic Shorts/Reels UI (status bar, search, title/channel/caption block, the
  button rail). Nothing we care about may sit there; captions live just inside it.
- STRICT: the larger ad-style margins (Meta: 14 % top, 35 % bottom). The main subject and the
  formula stay inside this when possible, so the video survives any overlay variant.
"""

from __future__ import annotations

from dataclasses import dataclass

W, H = 1080, 1920  # reference pixels
UNIT = W / 8.0  # px per scene unit (frame is 8 units wide)
FRAME_W, FRAME_H = 8.0, H / UNIT  # 8 × 14.222


def to_units(px_x: float, px_y: float) -> tuple[float, float]:
    """A reference-pixel point (y down from the top) -> scene (x, y)."""
    return px_x / UNIT - FRAME_W / 2, FRAME_H / 2 - px_y / UNIT


@dataclass(frozen=True)
class Box:
    """A rectangle in reference pixels: left, top, right, bottom (y down)."""

    l: float
    t: float
    r: float
    b: float

    @property
    def units(self) -> tuple[float, float, float, float]:
        """(x_min, y_min, x_max, y_max) in scene units."""
        x0, y1 = to_units(self.l, self.t)
        x1, y0 = to_units(self.r, self.b)
        return x0, y0, x1, y1

    @property
    def center(self):
        import numpy as np

        x0, y0, x1, y1 = self.units
        return np.array([(x0 + x1) / 2, (y0 + y1) / 2, 0.0])

    @property
    def width(self) -> float:
        return (self.r - self.l) / UNIT

    @property
    def height(self) -> float:
        return (self.b - self.t) / UNIT

    def contains(self, other: "Box") -> bool:
        return self.l <= other.l and self.t <= other.t and self.r >= other.r and self.b >= other.b

    def intersects(self, other: "Box") -> bool:
        return not (other.l >= self.r or other.r <= self.l or other.t >= self.b or other.b <= self.t)


# platform UI (reference pixels). Each list is the boxes the UI covers.
UI = {
    "shorts": [Box(0, 0, W, 160), Box(0, 1500, W, H), Box(900, 860, W, 1500)],
    "reels": [Box(0, 0, W, 220), Box(0, 1580, W, H), Box(940, 900, W, 1580)],
}
STRICT_UI = [Box(0, 0, W, 270), Box(0, 1250, W, H), Box(888, 840, W, 1250)]

MARGIN = 60  # side margin, px

# named regions
TOP = Box(MARGIN, 250, W - MARGIN, 460)  # formulas, titles: inside both tiers
STAGE = Box(MARGIN, 470, W - 200, 1330)  # the main subject (clear of the button rail)
STAGE_CORE = Box(MARGIN, 470, W - 200, 1240)  # STAGE inside the strict tier
CAPTION = Box(MARGIN, 1340, W - 200, 1490)  # burned-in captions: inside the hard tier
REGIONS = {"TOP": TOP, "STAGE": STAGE, "STAGE_CORE": STAGE_CORE, "CAPTION": CAPTION}


def place(mob, region: Box | str, align: str = "center", fit: bool = True, pad: float = 0.0):
    """Move (and if `fit`, shrink) `mob` into a region. align: center|top|bottom."""
    import numpy as np

    box = REGIONS[region] if isinstance(region, str) else region
    x0, y0, x1, y1 = box.units
    x0, y0, x1, y1 = x0 + pad, y0 + pad, x1 - pad, y1 - pad
    if fit:
        k = min((x1 - x0) / max(mob.width, 1e-6), (y1 - y0) / max(mob.height, 1e-6), 1.0)
        if k < 1:
            mob.scale(k)
    cx = (x0 + x1) / 2
    cy = {"center": (y0 + y1) / 2, "top": y1 - mob.height / 2, "bottom": y0 + mob.height / 2}[align]
    mob.move_to(np.array([cx, cy, 0.0]))
    return mob


def mob_box(mob) -> Box:
    """A mobject's bounding box in reference pixels."""
    x0, y0 = mob.get_left()[0], mob.get_bottom()[1]
    x1, y1 = mob.get_right()[0], mob.get_top()[1]
    l, t = (x0 + FRAME_W / 2) * UNIT, (FRAME_H / 2 - y1) * UNIT
    r, b = (x1 + FRAME_W / 2) * UNIT, (FRAME_H / 2 - y0) * UNIT
    return Box(l, t, r, b)


def violations(box: Box, tier: str = "hard") -> list[str]:
    """Which platform overlays a box (reference px) runs under."""
    out = []
    zones = {"strict": STRICT_UI}.get(tier) or [z for v in UI.values() for z in v]
    for z in zones:
        if z.intersects(box):
            out.append(f"{tier}:{z}")
    return out


def overlay(scene_or_group=None, tiers=("hard", "strict"), regions=True):
    """A VGroup that draws the UI zones (red = hard, orange = strict) and region outlines,
    for hero stills and QA frames."""
    import manimgx as m

    g = m.VGroup()

    def rect(box: Box, color, opacity, width=0.0):
        x0, y0, x1, y1 = box.units
        return m.Rectangle(width=x1 - x0, height=y1 - y0, fill_color=color, fill_opacity=opacity,
                           stroke_color=color, stroke_width=width).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])

    if "strict" in tiers:
        for z in STRICT_UI:
            g.add(rect(z, "#FF9F1C", 0.10))
    if "hard" in tiers:
        for z in UI["shorts"] + UI["reels"]:
            g.add(rect(z, "#FF3B3B", 0.12))
    if regions:
        for name, box in REGIONS.items():
            if name == "STAGE_CORE":
                continue
            r = rect(box, "#7FDBFF", 0.0, 1.5)
            g.add(r)
            g.add(m.Text(name, font_size=22, color="#7FDBFF").next_to(r.get_corner(m.UL), m.DR, buff=0.06))
    return g
