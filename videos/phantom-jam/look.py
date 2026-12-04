"""Look "stadium night ring": an empty indoor baseball dome after a game, turf lifted, floodlights
on, one painted lane on polished concrete. The cars are the actors; the brake lights are the story.

Colour means one thing each:
  red    (brake)  brake lamps, their pools on the floor, the slowdown line, the jam knot. Nothing else.
  orange (you)    your car, the only coloured car on the ring
  gold   (space)  the room between two cars (the lost-space strip, the gap glow)
  cyan   (flow)   the way the cars drive (one thin arrow, B04.2)
  amber  (board)  the dot-matrix lettering of the stadium LED board and the highway gantry
  green           only the ramp meter's green
Every other car is pearl white, identical, as in the experiment.

Lettering system (no floating type): stadium LED board (CARS 25 / 30, RUN 1 / 2, DRIVE SAFELY · 30,
the B06.1 replay), the dash card and speedometer in your car, the gantry clock 7:40 / 7:50 and the
ramp-meter plate on the highway. "About two metres" and "half a car" are counted with painted
metre ticks and a glass ghost car, never written.

World scale: 1 unit = 4 m (ring radius 12.5 = 50 m, car 0.97 = 3.885 m).
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="stadium-night-ring",
    background="#10141B",
    primary="#FF7A1A",
    secondary="#FFC14D",
    accent="#FF2A2A",
    highlight="#5CE1FF",
    muted="#9AA6B2",
    text="#F4F6F8",
    quantities={"brake": "#FF2A2A", "you": "#2D62E8", "space": "#FFC14D", "flow": "#5CE1FF", "go": "#3DFF7A"},
    font="Noto Sans",
    type_scale={"title": 96, "formula": 150, "label": 60, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={
        "M": 4.0,  # metres per unit
        "cam": {"exposure": 1.0, "bloom": 0.14, "ssao": 0.6},
        "light": {
            # one floodlight bank low over the near stands as a warm raking key (long shadows),
            # a weak cool fill (review C-motion 2026-11-30, user: "fix both")
            "stadium": {"key": (4.3, 8.2, 3.5), "key_color": "#FFD6A0", "key_i": 3.8,
                        "key2": (-6.0, -5.0, 8.0), "key2_color": "#DCE6FF", "key2_i": 0.55,
                        "env": 0.18},
            "highway": {"key": (-9.0, 3.0, 2.6), "key_color": "#FFD39A", "key_i": 3.0,
                        "rim": (5.0, -6.0, 4.0), "rim_color": "#9FC0FF", "rim_i": 0.5, "env": 0.35},
        },
        "pearl": "#F6F3EA",
        "you": "#2D62E8",
        "seat": "#1E6A7A",
        "floor": "#7C8086",
        "highway_cars": ["#F6F3EA", "#B3202E", "#1F3F7A", "#E8EEF2", "#146A63", "#5B2A6E", "#2A2F38", "#8C939B"],
    },
)
