"""Look for "The Moon is leaving us": "moonlit sea", the newton-moon series look.

Idea: three lit 3D worlds joined by the Moon and by water.
- beach: a night beach under a huge full Moon; wet sand, a dark sea with a moon-glitter path.
  The Moon is the key light (cool), so the water's glitter points at it: Moon and sea are linked
  in every beach frame before the script says so.
- space: newton-moon's space (NASA Earth + clouds, NASA Moon, Sun key from the left, stars), plus
  the water shell: the tide as a solid, lit, slightly see-through sea over the Earth.
- moon_surface: grey regolith, black sky, Earth low, a hard low Sun; the reflector and a boot print.

Colours keep newton-moon's meanings (a returning viewer reads them at once):
- pull (gold): every gravity pull. path (ice cyan): orbits, cannon loops, the spiral, distances.
- forward (mint): the forward part of a pull / the nudge along the path.
- laser (green): the ranging laser (real ones are 532 nm green). water: the sea's own blue.
Lettering system (no floating text): numbers live on instruments in the world. The round trip is
a red seven-segment LED on the laser console; "2 m" is printed on a yellow surveyor's tape lying
on the regolith. Nothing else is written; captions carry the words.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="moonlit sea",
    background="#050913",
    primary="#FFC14D",  # pull
    secondary="#5CE1FF",  # path
    accent="#2FD98B",  # forward
    highlight="#FFF3D6",
    muted="#6F7FA6",
    text="#F2F2F2",
    quantities={
        "pull": "#FFC14D",
        "path": "#5CE1FF",
        "forward": "#2FD98B",
        "laser": "#3DFF6E",
        "water": "#1D5FA8",
        "moon": "#E9E2CF",
    },
    font="Noto Sans",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "glow_r": 0.035,
        "beach": {  # 1 unit = 1 m; +y = out to sea, z up
            "moon_dir": (0.0, 1.0, 0.36),  # toward the Moon (az straight out to sea, el ~20 deg)
            "moon_dist": 300.0, "moon_r": 34.0,  # angular size exaggerated ~6x (a "supermoon" lens shot)
            "key": "#CFE0FF", "key_i": 2.0, "env": 0.12, "fill": "#2A3D78",
            "water": "#06121F", "water_rough": 0.05, "water_refl": 0.6,
            "sand": "#7C7468", "sand_wet": "#3F3B35", "foam": "#DDE6F0",
            "exposure": 1.2, "bloom": 0.025, "ssao": 0.6,
        },
        "beach_dusk": {  # draft 3 hook (2026-11-30): bright dusk, full Moon rising opposite the sunset
            "moon_dir": (0.0, 1.0, 0.21), "moon_r": 34.0, "moon_dist": 300.0,
            "sun_dir": (0.25, -1.0, 0.22),  # the Sun just above the horizon behind the camera
            "key": "#FFC08A", "key_i": 4.2, "env": 0.75, "fill": "#9A90C0", "moon_gain": 1.3, "headland": "#5E5A7E",
            "water": "#174C78", "water_far": "#8F86B4", "water_far_at": 300.0, "water_rough": 0.1, "water_refl": 0.3,
            "foam": "#FFF6EE", "sand_gain": 1.0, "sand_sat": 0.5, "sand_tint": (1.04, 0.98, 0.9),
            "exposure": 1.1, "bloom": 0.03, "ssao": 0.5,
            # the Moon in a bright sky: low contrast, pale warm, sky light screened over it, a faint halo
            "moon_contrast": 0.5, "moon_gain_dusk": 1.5, "moon_tint": (1.0, 0.92, 0.8),
            "moon_haze": "#F3B9B3", "moon_haze_k": 0.3,
            "moon_glow": "#FFE2CF", "moon_glow_a": 0.3, "moon_glow_w": 0.45,
            "sky_east": [(-5, "#4A5578"), (0, "#6C7AA0"), (4, "#8590B5"), (8, "#E5A9B0"), (13, "#F2B9B2"),
                         (22, "#C9B6CF"), (40, "#9FB1D9"), (90, "#7690C9")],
            "sky_west": [(-5, "#7A5A55"), (0, "#FFB066"), (6, "#FFC98E"), (18, "#F6D2B5"), (40, "#B9C3DE"),
                         (90, "#7690C9")],
        },
        "space": {  # newton-moon values; stylised distances, never to scale
            "R": 1.6, "moon_r": 0.44, "moon_dist": 8.8,
            "sun": (-135.0, -60.0, 45.0), "sun_color": "#FFF4E2", "sun_i": 4.6,
            "fill": (90.0, 75.0, 30.0), "fill_color": "#5C7FD6", "fill_i": 0.18,
            "shell": "#1A5BB0", "shell_opacity": 0.72, "shell_rough": 0.12, "shell_refl": 0.7,
            "bulge": 0.24,  # near-bulge height as a fraction of R (exaggerated)
            "lead_deg": 20.0,  # drawn lead angle (exaggerated, not data)
            "exposure": 1.25, "bloom": 0.14, "ssao": 0.4,
        },
        "moon_surface": {  # 1 unit = 1 m
            "sun_el": 12.0, "sun_az": -25.0, "sun_color": "#FFF6EA", "sun_i": 5.0, "earthshine": 0.04,
            "regolith_gain": 0.55, "exposure": 1.3, "bloom": 0.08, "ssao": 0.7,
        },
    },
)
