"""Look "hangar test, golden hour": two identical cabin mock-ups side by side in an aircraft hangar,
the big doors open on a sunset apron. A miniature-model world (like braess-paradox's town): solid
lit people, seats and bags with long warm shadows. People are the actors; colour is information.

Colour means one thing each:
  zone colours  where a passenger is going: the shirt they wear all video long (same person, same
                seat, same shirt in both cabins). Back-to-front zones board pink, then violet, then
                cyan, then green, so the back-to-front line is sorted and the random line is confetti.
  gold (stow)   a bag going up into a bin: the bin's stow light glows gold while it happens
  red (wait)    the floor path lights under people standing still in the aisle
  sign yellow   everything the video writes: airport wayfinding signs (Bahnschrift, yellow on
                charcoal), the race clocks on the gate boards, the row numbers on the bins
The cabin itself stays neutral (navy seats, white headrest covers, warm white walls) so the
shirts and lights carry the story.

Lettering system (no floating text, user rule 2026-11-28): airport wayfinding.
  - which cabin is which: a hanging gate sign over each cabin's door, "BACK TO FRONT" / "RANDOM"
    (later a third, "WINDOWS FIRST")
  - the race times: dot-matrix timer panels in those gate signs, counting while the cabin boards,
    stopping when it is full
  - row numbers: printed on the overhead bins' edges (as on a real plane)
  - priority: a "PRIORITY" stanchion sign at the jet bridge (S06)
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="hangar-test-golden-hour",
    background="#1A1612",
    primary="#FFC93C",      # stow gold
    secondary="#35C2E0",    # cyan zone (also the cool fill colour family)
    accent="#FF4A3D",       # wait red
    highlight="#FFD23F",    # sign yellow
    muted="#A7A196",
    text="#FFF8EC",
    quantities={
        "z4": "#F2639E",    # rows 10-12 (boards first in back-to-front)
        "z3": "#9C7CFF",    # rows 7-9
        "z2": "#35C2E0",    # rows 4-6
        "z1": "#5ED36A",    # rows 1-3
        "stow": "#FFC93C",
        "wait": "#FF4A3D",
    },
    font="Bahnschrift",
    type_scale={"title": 96, "formula": 150, "label": 60, "small": 44},
    captions=CaptionStyle(font="Noto Sans", weight="MEDIUM", size=32, color="#FFFFFF", active=None,
                          stroke_px=0, max_words=8, max_chars=28, box=True, box_opacity=0.62,
                          pad_x=16, pad_y=8),
    extra={
        "cam": {"exposure": 0.9, "bloom": 0.06, "ssao": 0.6},
        "light": {  # sun from the hangar doors (in front of the cabins, low, warm), cool skylight fill
            "hangar": {"key": (-6.0, -3.0, 4.0), "color": "#FFC27A", "i": 3.2, "env": 0.32,
                       "rim": (6.0, -6.0, 5.0), "rim_color": "#9DB8FF", "rim_i": 0.5},
            "cabin": {"key": (-7.0, 3.0, 2.6), "color": "#FFC88A", "i": 3.4, "env": 0.34,
                      "rim": (6.0, -4.0, 6.0), "rim_color": "#A8C0FF", "rim_i": 0.45},
            "bridge": {"key": (-6.0, 2.0, 2.2), "color": "#FFC07A", "i": 2.6, "env": 0.36,
                       "rim": (5.0, -5.0, 6.0), "rim_color": "#A8C0FF", "rim_i": 0.4},
        },
        "sign": {"face": "#23262B", "ink": "#FFD23F", "white": "#F4F1EA", "font": "bahnschrift.ttf"},
        "seat": "#2B3854", "seat_dark": "#1F283C", "cover": "#ECE7DC", "wall": "#ECE8E1",
        "carpet": "#3A4152", "bin": "#E9E6E0", "skin": ["#F1C7A5", "#D9A27C", "#B97E58", "#8A5A3C", "#5E3D2A", "#E8B896"],
        "hair": ["#2A1E17", "#141212", "#5A3A22", "#C9A46A", "#8B8682", "#3B2418"],
        "legs": ["#2E3A55", "#3A3A40", "#6D6252", "#1F2430", "#4B5A6E", "#57483C"],
        "bags": ["#2A2D33", "#23355E", "#6B2430", "#4D5A3A", "#B8BCC2", "#8A5A2E", "#3B3F4A"],
    },
)
