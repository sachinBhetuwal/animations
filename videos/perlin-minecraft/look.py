"""Look for "Perlin noise: how Minecraft makes mountains": "strata". Flat-shaded blocks under a
night-blue sky, with the maths drawn as glowing lines on top.

Idea: the world is solid and quiet (matte blocks, three flat tones per block: top, lit side, shade
side, no textures); the maths is light. Every line of noise glows in one colour that means one
thing for the whole video:
- slope (orange): the random gradient arrows and their ramps (S03).
- noise (warm yellow): THE noise line: the Perlin curve, then the running sum of octaves, then the
  skyline of the terrain. The same line throughout: it is the mountain's outline.
- oct1–oct4 (cyan, violet, pink, mint): the four octave layers, big to small, in S04 and again
  when a noise map peels apart in B06.10.
- density: stone vs air in the 3D slice (S06); positive = warm stone, zero/negative = clear sky.
- the three maps of modern Minecraft each get their own hue (continent teal, erosion sand,
  ridges rust) and are drawn as soft heat maps, never as lines, so they don't read as octaves.
- accent red is only "this fails" (random columns, the height map's one-top limit).
Blocks are coloured by height (meadow green low, stone grey mid, snow at the peaks), a palette of
our own: no game textures, no grass-on-dirt block.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="strata",
    background="#0E1424",  # night blue, not black: the blocks' shade sides must read against it
    primary="#FFD84D",  # the noise line (also LOOK.q("noise"))
    secondary="#4CC9F0",  # octave 1 / first layer
    accent="#FF5A5A",  # "this fails"
    highlight="#FFF4D6",  # payoff, titles
    muted="#6B7891",  # grid, axes, dimmed labels
    text="#F2F2F2",
    quantities={
        "noise": "#FFD84D",  # Perlin curve = octave sum = skyline
        "slope": "#FF8C42",  # gradient arrows + ramps
        "oct1": "#4CC9F0",
        "oct2": "#A78BFA",
        "oct3": "#FF5FA2",
        "oct4": "#7EE081",
        "stone": "#8E7C6A",  # density > 0 in the slice (warm stone so it isn't the grid grey)
        "cont": "#3B7DD8",  # continentalness: ocean-to-inland blue (heat map hue)
        "erosion": "#F0F0F0",  # erosion: pale, "flattening" (heat map hue)
        "pv": "#E2704D",  # peaks and valleys: rust ridges (heat map hue)
        # (all pairs ΔE ≥ 0.08 in OKLab, also under simulated deuteranopia)
    },
    font="Noto Sans",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44},
    # boxed streaming / YouTube-CC style (the user's standing preference since the pilot)
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        # world model (world.py): one seed for the whole video, so the sting regrows the hook's mountain
        "seed": 1983,
        "block": 0.18,  # block edge, scene units: 32 columns = 5.76 units, the STAGE width (fixed; framing is the camera's job)
        "grid": 32,  # terrain is grid × grid columns
        "octaves": 4,
        "fade": "cubic",  # 3t²-2t³, Perlin's 1983 S-curve (B03.4 shows it)
        # block palette by height (fraction of the max height): tops, then side tones
        "bands": [(0.00, "#3E9B4A"), (0.45, "#5DB352"), (0.62, "#8C95A3"), (0.82, "#EEF3F8")],
        "soil": 3,  # blocks under the top this many are stone (cut faces show strata; matches S06)
        "side_lit": 0.78,  # lit side = top colour × this
        "side_shade": 0.56,  # shade side
        "edge": "#0B1020",  # thin block outline (2D boards and side views)
        "water": "#3A86FF",
        "air": "#0E1424",
        "grid_line": "#2A3550",
        "glow": 0.08,  # bloom for the noise line (emissive: unlit, no material)
        # 3D (hook, height map, sting)
        "camera": dict(phi=64, theta=-62, focal_distance=30, zoom=0.72),
        "exposure": 1.05,
        "bloom": 0.06,
        "ssao": 0.6,
        "key": (5.0, -4.0, 8.0),
        "env": 0.9,
        "material": dict(name="matte", roughness=0.9),
        # ── PBR pass (3D rework, pending approval): bevelled blocks, per-group materials ──
        "pbr": {
            "bevel": 0.0,  # sharp cubes (user 2026-11-21: bevels didn't read as the blocky world)
            "sky": {  # gradient dome (user: the flat blue background looked cheap)
                "zenith": "#060A18", "mid": "#16224A", "glow": "#4A4F86", "horizon": "#C98A6A",
                "sun": "#FFB27A", "below": "#0A0E1A", "ground": "#121A2C",
            },
            "chamfer_lift": 1.12,  # chamfers a touch brighter: edges catch the key
            "value_jitter": 0.07,  # per-block brightness variation
            "hue_jitter": 0.012,  # per-block RGB drift
            "colors": {  # same meanings as `bands`/`stone`; tops vs the soil blocks under them
                "meadow": "#3F9E3E", "meadow_side": "#2F7C36",
                "rock": "#8C95A3", "rock_side": "#737B88",
                "snow": "#EEF3F8", "stone": "#8E7C6A", "water": "#3A86FF",
            },
            "materials": {
                "meadow": dict(metallic=0.0, roughness=0.82, reflectance=0.4),
                "rock": dict(metallic=0.0, roughness=0.62, reflectance=0.45),
                "snow": dict(metallic=0.0, roughness=0.32, reflectance=0.5),
                "stone": dict(metallic=0.0, roughness=0.88, reflectance=0.35),
                "water": dict(metallic=0.0, roughness=0.06, reflectance=0.35),
            },
            "water_alpha": 0.72,
            "sea": 5,  # sea level in blocks (hook field): the lowest ~15 % of columns sit under water
            "exposure": 1.0,
            "bloom": 0.14,  # the glowing lines bloom; matte blocks barely do
            "ssao": 0.9,
            "key": (6.0, -3.0, 7.0),  # warm-ish low key from the front right: long readable shadows
            "key_i": 2.1,
            "rim": (-4.0, 6.0, 3.0),  # cool back light: separates the silhouette from the night sky
            "rim_i": 0.7,
            "env": 0.5,
            "plinth": "#141B2E",
            "line_r": 0.035,  # noise-line tube radius (scene units)
        },
    },
)
