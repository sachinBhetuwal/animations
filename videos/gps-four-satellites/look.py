"""Look for "How GPS finds you with four satellites": "night orbit".

Idea: the world is real and quiet (the textured Earth at true size, lit by a low evening Sun,
city lights glowing on the night side, a starfield); the maths is light. Every signal, range
sphere and point glows in a colour that means one thing for the whole video:
- s1, s2, s3 (cyan, violet, mint): the three "where" satellites, their wavefronts and range spheres.
- s4 / time (gold): the fourth satellite AND everything about time (clocks, timestamps, "t",
  "WHEN?"). The gold satellite is literally the clock fixer: one colour, one idea.
- you (bright blue): the phone's dot, the famous "blue dot".
- error (red): the clock error only (the gap, the wrong fix, the drift).
- highlight (warm white): intersections (circle, the two points, the final fix).
Glass rules from the pilot: spheres are ≤ 0.08 opacity fills, identity carried by a camera-facing
glowing rim (the sphere's silhouette circle), so overlapping shells don't mix into mud.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="night orbit",
    background="#03050B",  # space; never seen bare: the starfield and Earth fill the frame
    primary="#4DA3FF",     # you
    secondary="#3FD8E8",   # s1
    accent="#FF5A4F",      # error
    highlight="#FFF3DC",   # intersections, titles
    muted="#7D8AA6",
    text="#F2F2F2",
    quantities={
        "you": "#4DA3FF",
        "s1": "#3FD8E8",
        "s2": "#B48CFF",
        "s3": "#7CF29A",
        "s4": "#FFC94D",   # = time
        "time": "#FFC94D",
        "error": "#FF5A4F",
    },
    font="Noto Sans",
    type_scale={"title": 84, "formula": 96, "label": 56, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62, pad_x=16, pad_y=8),
    extra={
        "exposure": 1.0,
        "bloom": 0.12,
        "ssao": 0.4,
        "env": 0.12,          # space: almost no fill, the night side stays dark
        "sun_i": 3.2,
        "sun_color": "#FFE7C9",
        "day_gain": 1.05,
    },
)
