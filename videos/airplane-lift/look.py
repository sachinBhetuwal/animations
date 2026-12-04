"""Look "glass tunnel": a dark working wind tunnel lit from above, a brushed-aluminium wing and
glowing smoke; open skies and a lake when the idea leaves the tunnel.

Colour means one thing each:
  gold   (top)    the air over the top, and the lift it helps make
  cyan   (bottom) the air underneath
  red    (myth)   "wrong": the race story, the finish line, the cross
  violet (low)    low pressure above the wing
  orange (high)   high pressure below it
Everything else is the world: white smoke, steel, aluminium, paper, sky, water.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="glass-tunnel",
    background="#0A111B",
    primary="#FFC23D",
    secondary="#45E0F2",
    accent="#FF3D63",
    highlight="#FFF1C9",
    muted="#8C9AB0",
    text="#F5F2EA",
    quantities={"top": "#FFC23D", "bottom": "#45E0F2", "myth": "#FF3D63", "low": "#9C7BFF", "high": "#FF8A2A"},
    font="Noto Sans",
    type_scale={"title": 96, "formula": 120, "label": 60, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={
        "cam": {"exposure": 1.2, "bloom": 0.08, "ssao": 0.5},
        "smoke": "#DCEBFF",
    },
)
