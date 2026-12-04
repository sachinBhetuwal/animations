"""Look for "Why a sphere's area is 4πr²": warm gold against cool glass, on near-black ink.

Idea: the ball is a precious object (polished gold); the can is a cool, clear vessel (glass with
a teal tint). Every area that belongs to the ball is gold, every area that belongs to the can
is teal, and when they are shown equal they share a white "=" accent. Dark background so the
metal and the bloom read on a phone, and captions in white with a heavy stroke.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="gold-and-glass",
    background="#0D1014",
    primary="#E9B44C",  # the ball: gold
    secondary="#2EC4B6",  # the can: teal
    accent="#FF6B6B",  # cos θ / tilt annotations (the "why")
    highlight="#FFF3D6",  # equal, payoff
    muted="#5B6573",
    text="#F2F2F2",
    quantities={
        "ball_area": "#F2C14E",  # sphere band / skin
        "can_area": "#2EC4B6",  # can band / label
        "radius": "#9AD1FF",  # r
        "factor": "#FF6B6B",  # cos θ
    },
    font="Noto Sans",
    # streaming / YouTube-CC style (your Gate E note: the pop style read too big)
    # (font_size 32 ≈ 40 px tall lines at 1080 wide; ≤ 28 characters fit the caption band)
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "R": 2.0,  # ball radius, scene units
        "camera": dict(phi=74, theta=-62, focal_distance=26),
        "exposure": 1.45,
        "bloom": 0.05,
        "ssao": 0.5,
        "gold": dict(color="#E0A947", metallic=1.0, roughness=0.3),
        "glass": dict(color="#BDEFF5", opacity=0.14, roughness=0.04, reflectance=0.9, rim="#D7FBFF"),
        # bands are "emissive": unlit display paint (no material) so they read as light
        "band_gold": dict(color="#FFD45C", opacity=1.0),
        "band_teal": dict(color="#35E0CF", opacity=0.16, edge=4.0),  # faint fill + bright edge rings
        "key": (4.0, -5.0, 7.0),
        "env": 1.1,
    },
)
