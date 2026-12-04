"""Look for "Every map lies" (honest-map): "chart room".

The set is a cartographer's desk at night: dark walnut planks, a warm desk-lamp key from the
front left, a cool window rim from behind, soft out-of-focus lamps on the far wall. The Earth
is an old hand-coloured globe (parchment land, deep teal sea with a lighter coastal shelf,
faint graticule), and every map is that same globe's skin lying on the desk as paper.
Things that are maths glow (unlit lines + bloom); things that are objects are lit.

Colour = meaning, for the whole video:
- greenland (ice cyan): Greenland and every Greenland copy, patch and silhouette.
- africa (warm orange): Africa.
- stretch (rose): what a map stretches: Mercator's growing circles, "3× wider", its arrow.
- squash (violet): what a map squashes: "3× flatter", the height bar and its arrow.
- area (gold): true area / honesty: the paper tube, the push arrows, "same area", the
  Archimedes can, the equal counters. The honest map is the gold one.
- accent red is only "the lie" (the 4× tag, "this wrong").
- the headline strip is our own design (ink-navy bar, gold rule, white type): no outlet or UN
  branding (decisions.md).
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="chart room",
    background="#0A0F1A",  # only what the dome's zenith fades to; never seen flat
    primary="#F7D560",  # area gold: the honest map
    secondary="#7FDBFF",  # greenland ice
    accent="#FF4D5E",  # "the lie"
    highlight="#FFF1D6",  # payoff text, titles
    muted="#7E8A9A",  # graticule labels, dimmed text
    text="#F4F1EA",
    quantities={
        "greenland": "#7FDBFF",
        "africa": "#FF9A3C",
        "stretch": "#FF6FA8",
        "squash": "#A68CFF",
        "area": "#F7D560",  # (not #F2C14E: too close to africa for deuteranopes)
        "lie": "#FF4D5E",
    },
    font="Noto Sans",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44, "strip": 40, "vote": 150},
    # boxed streaming / YouTube-CC style (the user's standing preference since the pilot)
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        # geometry lives in world.py (R = 1.2, LON0 = 15°E, Mercator cut at ±84°, desk z -1.9)
        "globe_tex": {  # world.world_texture(style): the hand-coloured globe
            "sea": "#0E3A50", "shelf": "#2C7C88", "land": "#D8BE8A", "border": "#8E6E45",
            "coast": "#4B3A22", "graticule": "#BFD8DE",
        },
        "tube_tex": {  # world.land_texture: land carried onto translucent gold paper
            "sea": "#0E3A50", "shelf": "#2C7C88", "land": "#D8BE8A", "border": "#8E6E45",
            "coast": "#4B3A22", "graticule": "#BFD8DE", "paper": "#F2D58A", "paper_alpha": 0.16,
        },
        "room": {  # world.room_dome + world.desk
            "zenith": "#04060B", "upper": "#080D18", "wall": "#0F121B", "haze": "#1A130D", "floor": "#060504",
            "lamp": "#FFB86B", "bokeh_cool": "#8FB8FF", "key": (-4.0, -5.0, 6.0),
            "wood_dark": "#140B06", "wood_light": "#4E301B", "planks": 14, "wood_rough": 0.72,
        },
        "materials": {
            "globe": dict(metallic=0.0, roughness=0.38, reflectance=0.5),  # varnished globe: a soft lamp highlight
            "paper": dict(metallic=0.0, roughness=0.85, reflectance=0.35),  # maps on the desk: matte paper
            "brass": dict(metallic=1.0, roughness=0.3, reflectance=0.5),  # Archimedes' can, globe pins
            "peel": dict(metallic=0.0, roughness=0.55, reflectance=0.45),  # orange skin
        },
        # camera / light (PBR, final renderer)
        "exposure": 1.15,
        "bloom": 0.12,  # glowing lines bloom; matte paper barely does
        "ssao": 0.7,
        "key": (-4.0, -5.0, 6.0),  # soft sun from the lamp's side: models the globe
        "key_color": "#FFD9A8",
        "key_i": 0.8,
        # the desk lamp (SpotLight): a warm pool on the desk that falls off into the dark room
        "lamp_pos": (-5.0, -6.0, 7.5),
        "lamp_to": (0.0, 1.5, -1.9),
        "lamp_i": 4.0,
        "lamp_angle": 30.0,
        "lamp_soft": 0.85,
        "lamp_range": 40.0,
        "rim": (3.5, 6.0, 2.5),  # window: cool, from behind right, no shadows
        "rim_color": "#9CC0FF",
        "rim_i": 0.9,
        "env": 0.22,
        # on-scene labels: lettered like an old map (italic serif + halo + hairline leader),
        # never in boxes/pills (user, Gate C 2026-11-21: "the em-dash of video")
        "lettering": {"font": "Georgia", "bold": True, "scale": 1.0, "halo": "#0A0705", "halo_px": 4,
                      "halo_opacity": 0.4, "leader_px": 1.6},
        "line_r": 0.012,  # glowing coastline tube radius
        "arrow_r": 0.016,
    },
)
