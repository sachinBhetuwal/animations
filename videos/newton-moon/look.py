"""Look for "If the apple falls, does the Moon fall too?": "moonlit orchard".

Idea: two lit 3D worlds joined by one object, the Moon. The orchard at night (human scale:
tree, apple, grass, far hills under a deep-blue starry sky, cool moonlight key, a warm farmhouse
glow as rim) and space (a lit Earth with clouds and a crisp day/night edge, a grey cratered Moon,
the Sun as a hard white key from the left, a dense star field). The camera climbs from one to
the other: the orchard's Moon disc becomes the space Moon.

The physics is light: every idea is ONE glowing colour for the whole video.
- pull (warm gold): Earth's pull. Every pull arrow, every "falls" arrow, and the 5 m drop marks
  in S04 (a fall IS the pull acting). Gold always points at Earth's centre.
- path (ice cyan): where things actually go: the apple's fall line, the stone's arcs, the
  stone's circle, the Moon's orbit.
- sideways (mint): forward / sideways motion: the throw, the Moon's sideways arrow, the dashed
  "forward" steps and the straight line the Moon would follow without the pull.
- whatif (magenta): only the ghost "if it stopped" Moon and its crash flash.
- apple (apple red) and moon (bone white) are objects, not lines; the apple is the one warm
  saturated colour in the orchard.
Lettering: Bahnschrift bold set straight on the scene in the quantity colour with a soft dark
halo (no boxes, no pills: user's standing preference).
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="moonlit orchard",
    background="#0A1226",  # deep night blue; the sky dome covers it in 3D shots
    primary="#FFC14D",  # pull (gold)
    secondary="#5CE1FF",  # path (cyan)
    accent="#FF4FD8",  # what-if ghost / crash (magenta; rose failed deuteranopia vs mint)
    highlight="#FFF3D6",  # payoff line, titles
    muted="#6F7FA6",  # rulers, tick marks, dimmed labels
    text="#F2F2F2",
    quantities={
        "pull": "#FFC14D",
        "path": "#5CE1FF",
        "sideways": "#2FD98B",  # saturated: #8EF0A8 sat too close to the Moon's bone white under deuteranopia
        "whatif": "#FF4FD8",
        "apple": "#E0342F",
        "moon": "#E9E2CF",
    },
    font="Bahnschrift",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44},
    # boxed streaming / YouTube-CC style (the user's standing preference since the pilot)
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "lettering": {"font": "Bahnschrift", "bold": True, "halo": "#050913", "halo_px": 6, "halo_opacity": 0.7},
        "glow_r": 0.035,  # glowing line radius in the orchard (scene units)
        # ── orchard world (human scale; 1 unit = 1 m) ──
        "orchard": {
            "sky": {"zenith": "#050A1C", "mid": "#0F1E45", "glow": "#2A3D78", "horizon": "#5B6FA8",
                    "below": "#070B16", "ground": "#0F1A14", "moonglow": "#9FB4E6"},
            "grass": "#1F4A2C", "grass_far": "#162A22",
            "hills": "#101C26",
            "bark": "#4A3426", "leaf": "#2D5A2E", "leaf_lit": "#4F8A45",
            "house_glow": "#FFB874",
            "moon_az": 78.0, "moon_el": 34.0,  # the Moon in the orchard sky; key light comes from it
            "key": "#CFE0FF", "key_i": 2.4,  # moonlight (cool, strong: a readable night)
            "rim": "#FFB874", "rim_i": 0.18,  # farmhouse window glow from behind-left
            "env": 0.35,
            "exposure": 1.15, "bloom": 0.12, "ssao": 0.7,
            "materials": {
                "apple": dict(metallic=0.0, roughness=0.32, reflectance=0.55),  # waxy skin
                "leaf": dict(metallic=0.0, roughness=0.7, reflectance=0.4),
                "bark": dict(metallic=0.0, roughness=0.95, reflectance=0.3),
                "grass": dict(metallic=0.0, roughness=0.95, reflectance=0.3),
            },
        },
        # ── space world (stylised distances: Earth R = 1.6, Moon at ~5.5 R, never "to scale") ──
        "space": {
            "R": 1.6, "moon_r": 0.44, "moon_dist": 8.8,
            "sea": "#0E3B73", "shelf": "#1F6FA8", "land": "#5E8C4A", "desert": "#B89A63", "ice": "#E8EEF2",
            "cloud": "#FFFFFF", "cloud_alpha": 0.55, "atmo": "#6FB7FF",
            "moon_base": "#D2CDC0", "moon_dark": "#7E7A72",
            "sun": (-135.0, -60.0, 45.0), "sun_color": "#FFF4E2", "sun_i": 4.6,
            "fill": (90.0, 75.0, 30.0), "fill_color": "#5C7FD6", "fill_i": 0.18,  # faint earthshine
            "env": 0.12,
            "exposure": 1.25, "bloom": 0.14, "ssao": 0.4,
            "materials": {
                "earth": dict(metallic=0.0, roughness=0.6, reflectance=0.45),
                "moon": dict(metallic=0.0, roughness=0.97, reflectance=0.25),
                "mountain": dict(metallic=0.0, roughness=0.9, reflectance=0.3),
                "stone": dict(metallic=0.0, roughness=0.8, reflectance=0.35),
            },
        },
    },
)
