"""Look "grid city morning, printed map" (Gate C, 2026-11-29).

Two layers that mean the same thing:
  3D  a lit model city on a straight street grid (houses left = home, towers right = work), warm
      morning sun, cool rim, haze toward the skyline.
  2D  the same city as a printed street map on warm paper (style A "Paper", board/style2d).

Colour means one thing each, in both layers (car paint stays muted):
  amber  narrow one-lane street, "gets slower when busy" (20 -> 40)
  blue   expressway, "always 45"
  green  the shortcut (0)
  red    a jammed street, the 80 and the 85
  white  your car
"""

from kit.look import CaptionStyle, Look

PAPER = {"paper": "#F4EFE4", "ink": "#2B2B2B", "muted": "#7A7468", "block": "#EBE3D3", "block_edge": "#D6CCB8",
         "narrow": "#D9822B", "express": "#3F6E9E", "shortcut": "#2E9C6A", "jam": "#C2412D"}

LOOK = Look(
    name="grid-city-morning",
    background="#1B2A3A",
    primary="#FFB13D",
    secondary="#4FA3FF",
    accent="#FF4A47",
    highlight="#3FD68A",
    muted="#A9B8C4",
    text="#FFF9EC",
    quantities={"narrow": "#FFB13D", "express": "#4FA3FF", "shortcut": "#3FD68A", "jam": "#FF4A47", "clear": "#63E06A"},
    font="Noto Sans",
    type_scale={"title": 72, "formula": 110, "label": 44, "small": 32},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "paper": PAPER,
        "cam": {"exposure": 0.84, "bloom": 0.05, "ssao": 0.6},
        "light": {
            "city": {"key": (-4.0, -3.0, 6.0), "color": "#FFE2B8", "i": 3.9, "env": 0.3,
                     "rim": (3.0, 6.0, 3.0), "rim_color": "#8FB4FF", "rim_i": 0.6},
        },
        "cars": ["#F6F3EA", "#B3202E", "#1F3F7A", "#E8EEF2", "#146A63", "#5B2A6E", "#D4571E", "#2A2F38"],
        "cab": "#F2C200",
        "you": "#FFFFFF",
    },
)
