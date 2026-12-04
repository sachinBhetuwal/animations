"""Look "blue patrol": a painted WWII-era bomber over a sunlit cloud sea in a deep blue sky.

Colour means one thing each:
  gold  (hits)     a hit we can SEE on a plane that came back
  cyan  (expected) what we would expect to see; also the empty places left by lost planes
  coral (danger)   the engines that matter, "Wrong", a plane going down
  steel (armour)   the armour plate
Everything else is the world: olive paint, blue sky, white cloud, concrete.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="blue-patrol",
    background="#0B1020",
    primary="#FFC23D",
    secondary="#4FE3F5",
    accent="#FF5D4D",
    highlight="#FFF1C9",
    muted="#8C98AE",
    text="#F6F1E6",
    quantities={"hits": "#FFC23D", "expected": "#4FE3F5", "danger": "#FF5D4D", "armour": "#7C879E"},
    font="Noto Sans",
    type_scale={"title": 96, "formula": 120, "label": 60, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={
        "cam": {"exposure": 1.2, "bloom": 0.06, "ssao": 0.5},
        "light": {"env": 0.75, "key": (5.0, 1.0, 6.0), "key_color": "#FFF0DA", "key_i": 2.0,
                  "rim": (-6.0, -3.0, 2.5), "rim_color": "#9CC4FF", "rim_i": 0.9},
        "paint": {"olive": "#59612F", "belly": "#8A93A0", "panel": "#3F4529", "cowl": "#2B2E33"},
    },
)
