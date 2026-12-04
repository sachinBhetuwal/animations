"""beaker-scale look: a country kitchen under dramatic light.

A soft-focus kitchen photo (Poly Haven) behind an oak table; a hard directional key with long
shadows, coloured rim light and a dark falloff (presets in extra["lights"]). Real objects carry everything: the glass, the kitchen
scale, the balance, the bathroom scale.

What each colour means (kept all video):
- amber  = the water's weight: the readout's gain, the little water blob's weight, the push the
           water passes down to the scale;
- cyan   = the water pushing up on whatever sits in it;
- red    = the thread (the only thing holding the ping-pong ball);
- white  = the ping-pong ball; dark polished metal = the steel ball.

Media: lit 3D for what happens; hand-drawn notebook pages (sketch.py) for why; one real photo
(floating in a pool). Light changes with the story: golden (finger), night (puzzle), flare (answer).

On-screen lettering (no floating text): every number is on an instrument (the kitchen scale's
LCD, the bathroom scale's dial window); the three choices are engraved on the balance's pointer
plate; arrows are thin glowing lines.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="kitchen-drama",
    background="#15110D",
    primary="#35D6E8",
    secondary="#F6F2E9",
    accent="#FF9A08",
    highlight="#FF5B4D",
    muted="#9A9084",
    text="#F6F2E9",
    quantities={"water_push": "#35D6E8", "water_weight": "#FF9A08", "thread": "#FF5B4D"},
    font="Noto Sans",
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=7, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "unit_cm": 3.0,                       # 1 scene unit = 3 cm; everything is true size
        "ssao": 0.6, "pano": "studio_country_hall", "pano_yaw": -8.0, "pano_blur": 3.2,
        "light": "golden",
        "lights": {
            # a low evening sun through a window: long shadows, soft window panes across the table
            "golden": dict(exposure=1.0, bloom=0.015, vignette=0.55, bars=False, panes=0.42, fill=0.30, fill_color="#A9BEE6",
                           pano_gain=0.42, contrast=1.35, shadow=(0.80, 0.80, 0.95), high=(1.12, 0.92, 0.70),
                           wood=(0.80, 0.66, 0.52),
                           spots=[dict(at=(-24, -3, 13), color="#FFBC74", power=4.0, angle=0.55, soft=0.35, shadows=True),
                                  dict(at=(15, 14, 11), color="#FFD9A8", power=2.6, angle=0.5, soft=0.6),
                                  dict(at=(9, -17, 12), color="#FFEBD4", power=0.9, angle=0.8, soft=0.8)]),
            # night kitchen: one pool of lamp light, blue moonlit edges, the room falls away
            "night": dict(exposure=1.05, bloom=0.14, vignette=0.7, fill=0.10, fill_color="#7C96D8",
                          pano_gain=0.14, contrast=1.45, shadow=(0.55, 0.68, 1.10), high=(1.20, 0.90, 0.60),
                          wood=(0.70, 0.54, 0.40),
                          spots=[dict(at=(-7, -5, 17), color="#FFCB85", power=3.8, angle=0.34, soft=0.75, shadows=True),
                                 dict(at=(-16, 13, 8), color="#8FAEF0", power=1.15, angle=0.55, soft=0.6),
                                 dict(at=(17, 7, 7), color="#FF8A3C", power=2.0, angle=0.5, soft=0.6),
                                 dict(at=(3, -18, 11), color="#E8EEFF", power=0.45, angle=0.7, soft=0.8)]),
            # the answer: the same night, and a warm burst on the side that drops
            "flare": dict(exposure=1.08, bloom=0.22, vignette=0.65, fill=0.14, fill_color="#8C9EE0",
                          pano_gain=0.18, contrast=1.45, shadow=(0.60, 0.68, 1.06), high=(1.25, 0.92, 0.58),
                          wood=(0.74, 0.56, 0.40),
                          spots=[dict(at=(11, -7, 15), aim=(2.8, 0, 2.0), color="#FFB04A", power=6.0, angle=0.32, soft=0.7, shadows=True),
                                 dict(at=(-16, 13, 8), color="#8FAEF0", power=1.15, angle=0.55, soft=0.6),
                                 dict(at=(15, 12, 9), color="#FFC070", power=3.4, angle=0.45, soft=0.6),
                                 dict(at=(-5, -18, 11), color="#E8EEFF", power=0.5, angle=0.7, soft=0.8)]),
            # warm sun from the right, teal room: strong colour contrast
            "teal": dict(exposure=1.0, bloom=0.12, vignette=0.55, bars=False, fill=0.34, fill_color="#5FC6D6",
                         pano_gain=0.30, contrast=1.35, shadow=(0.50, 0.86, 0.98), high=(1.22, 0.94, 0.64),
                         wood=(0.76, 0.58, 0.44),
                         spots=[dict(at=(19, 4, 10), color="#FF9238", power=4.6, angle=0.5, soft=0.45, shadows=True),
                                dict(at=(-15, 12, 10), color="#38E0F0", power=2.4, angle=0.55, soft=0.6),
                                dict(at=(-6, -18, 14), color="#FFF1DC", power=0.55, angle=0.7, soft=0.8)]),
        },
        "skin": "#C58B6F", "sleeve": "#2F4C66",
        "oak_tile": 16.0,
    },
)
