"""A video's visual scenario. Each video defines a `Look` in its
own look.py; nothing here is a house style. Validators keep it legible on a phone."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class CaptionStyle:
    """Two families: "pop" (big heavy words, 1–3 at a time, the spoken word highlighted,
    black stroke) and "boxed" (streaming/YouTube-CC style: medium text on a translucent box,
    a phrase per line, no highlight)."""

    font: str = "Noto Sans"
    weight: str = "HEAVY"
    size: float = 54  # px at 1080 wide
    color: str = "#FFFFFF"
    active: str | None = "#FFD166"  # the word being said; None: no highlight
    stroke: str = "#000000"
    stroke_px: float = 10  # 0: none
    max_words: int = 3
    max_chars: int = 20
    box: bool = False  # a translucent box behind the line
    box_color: str = "#000000"
    box_opacity: float = 0.62
    pad_x: float = 18  # px
    pad_y: float = 10  # px
    corner: float = 10  # px
    break_at_comma: bool = True


@dataclass(frozen=True)
class Look:
    name: str
    background: str
    # semantic roles
    primary: str
    secondary: str
    accent: str
    highlight: str
    muted: str
    text: str = "#F2F2F2"
    # a quantity keeps its colour for the whole video
    quantities: dict[str, str] = field(default_factory=dict)
    font: str = "Noto Sans"
    type_scale: dict[str, float] = field(default_factory=lambda: {"title": 84, "formula": 96, "label": 56, "small": 44})
    captions: CaptionStyle = field(default_factory=CaptionStyle)
    dim: float = 0.35  # what "dimmed" means
    extra: dict = field(default_factory=dict)  # 3D rig, materials, camera: per video

    def q(self, name: str) -> str:
        return self.quantities[name]


# ── validators ───────────────────────────────────────────────────────────────────────────


def _lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _rgb(h: str) -> tuple[float, float, float]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))  # type: ignore[return-value]


def luminance(h: str) -> float:
    r, g, b = (_lin(c) for c in _rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def oklab(h: str) -> tuple[float, float, float]:
    r, g, b = (_lin(c) for c in _rgb(h))
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l, m, s = (x ** (1 / 3) for x in (l, m, s))
    return (0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
            1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
            0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s)


def _deutan(h: str) -> str:
    """Rough deuteranopia simulation (Viénot 1999) for distinguishability checks."""
    r, g, b = (_lin(c) for c in _rgb(h))
    r2 = 0.29275 * r + 0.70725 * g
    g2 = 0.29275 * r + 0.70725 * g
    b2 = -0.02234 * r + 0.02234 * g + b

    def enc(c):
        c = min(max(c, 0), 1)
        return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))

    return "#%02x%02x%02x" % (enc(r2), enc(g2), enc(b2))


def validate(look: Look) -> list[str]:
    """Problems: text contrast < 4.5, quantity colours too close (OKLab ΔE < 0.08), also for
    deuteranopia, caption size under 48 px."""
    out = []
    for role in ("text", "primary", "secondary", "accent", "highlight"):
        c = contrast(getattr(look, role), look.background)
        if c < 4.5 and role == "text":
            out.append(f"text contrast {c:.1f} < 4.5")
        elif c < 3.0:
            out.append(f"{role} contrast {c:.1f} < 3 on background")
    qs = list(look.quantities.items())
    for i, (na, a) in enumerate(qs):
        for nb, b in qs[i + 1 :]:
            for tag, fa, fb in (("", a, b), ("deutan ", _deutan(a), _deutan(b))):
                d = sum((x - y) ** 2 for x, y in zip(oklab(fa), oklab(fb))) ** 0.5
                if d < 0.08:
                    out.append(f"{tag}quantities {na}/{nb} too close (ΔE {d:.3f})")
    if look.captions.size < (36 if look.captions.box else 48):
        out.append("caption size too small for a phone")
    return out
