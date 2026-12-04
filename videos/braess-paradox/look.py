"""Look "model town morning": two lit miniature places, a Manhattan crosstown block and a little
town of fields and water, in warm early sun. The cars are the actors.

Colour means one thing each, and only roads, counts and marks carry it (car paint stays muted):
  gold  (bridge)    the two narrow bridges and the counts of cars on them
  blue  (long)      the two long, wide roads
  mint  (shortcut)  the new link
  red   (jam)       a deck that is jammed, and the 80
  green (clear)     a deck that has cleared, and the return to 65
  white (you)       your car and its ring
New York's cabs are yellow because they are; the town has no yellow cars.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="model-town-morning",
    background="#1B2A3A",
    primary="#FFC23D",
    secondary="#4FB2FF",
    accent="#FF4A47",
    highlight="#3FE6C2",
    muted="#A9B8C4",
    text="#FFF9EC",
    quantities={"bridge": "#FFC23D", "long": "#4FB2FF", "shortcut": "#3FE6C2", "jam": "#FF4A47", "clear": "#63E06A"},
    font="Noto Sans",
    type_scale={"title": 96, "formula": 150, "label": 60, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={
        "cam": {"exposure": 0.86, "city_exposure": 0.8, "bloom": 0.05, "ssao": 0.6},
        "light": {
            "town": {"key": (-6.0, -2.2, 3.4), "color": "#FFC878", "i": 3.1, "env": 0.26,
                     "rim": (3.0, 6.0, 2.5), "rim_color": "#9FC0FF", "rim_i": 0.55},
            "city": {"key": (4.2, -3.2, 5.2), "color": "#FFDCAE", "i": 3.2, "env": 0.30,
                     "rim": (3.0, 6.0, 3.0), "rim_color": "#8FB4FF", "rim_i": 0.6},
        },
        "cars": ["#F6F3EA", "#B3202E", "#1F3F7A", "#E8EEF2", "#146A63", "#5B2A6E", "#D4571E", "#2A2F38"],
        "cab": "#F2C200",
        "you": "#FFFFFF",
        "town_cars": ["#F0362B", "#FF8A12", "#B04BE0", "#F2418A", "#2D62E8", "#8C5A34", "#12A79A", "#FF6A4D"],
    },
)
