"""Look "workshop bench & carbon garage": a warm-lit oak desk and electronics test bench where a
sleek smartphone charges on an angled aluminum dock beside a hardware USB-C power-and-time analyzer
module, and inside the phone's cutaway battery cell, a towering 3D graphite parking-garage of
hexagonal carbon shelves across a golden electrolyte channel from the cathode wall.

Colour means one thing each, kept across all 5 sections:
  gold     (#FFC83B)  lithium ions and stored charge (glowing spheres, filled battery segments,
                      and occupied parking bays in the carbon shelves)
  cyan     (#36D6E7)  fast-charging current & open flow (active power cable pulse, fast-flow gauge,
                      and open front-row entry guides)
  crimson  (#FF4B42)  congestion & danger (the slow 80-100% timer comparison alert, jammed bay
                      indicators, and the over-current danger zone)
  silver   (#E6EEF8)  raw metallic lithium plating / dendrite spikes (sharp crystalline needles on
                      the outer carbon edge in S04)
  amber    (#FFD23F)  everything written in the world: hardware OLED display modules on the desk
                      and stencil bay/level signage on the battery casing frame

The environment stays grounded and tactile:
  - Desk scenes (S01, S02.1, S05.2): warm-grained oak tabletop with subtle wood planks, dark slate
    silicone soldering/test mat with measurement grid markings, a brushed-aluminum phone dock,
    braided USB-C cable with glowing current collar, and a soft warm-dusk workshop backdrop wall
    with gentle studio bokeh lamps (partial curved backdrop wall behind the view, never a closed box
    or dome so directional sun shadows stay crisp).
  - Inside-battery scenes (S02.2..S05.1): we dive straight into the open cutaway battery cell sitting
    on the desk; the brushed aluminum cell walls, copper anode collector pillar, and warm desk bokeh
    beyond frame the tall 9:16 stack of graphite carbon shelves (dark textured carbon slabs with
    recessed hexagonal pockets, brass support ribs, and translucent porous separator wall).

Lettering system (no floating generic text or pill boxes, user rule 2026-11-28):
  - State of charge (`0%` .. `80%` .. `100%`): the phone's own recessed OLED charging lock-screen
    face and the hardware charge-bay header bar bolted to the top of the cutaway battery frame.
  - Elapsed time comparison (`0-80%` timer vs `80-100%` timer): two physical desktop OLED timer
    modules sitting on the silicone test mat beside the dock, wired inline with the charger cable
    (left module: cyan/gold `0-80%` timer `36 MIN`; right module: crimson `80-100%` timer `34 MIN`).
  - Charger wattage (`20W FAST` vs `100W LAPTOP`): embossed aluminum faceplate on the charger brick
    sitting on the desk mat.
  - Shelf occupancy & flow rate (`1 / 5 FULL`, `4 / 5 FULL`, `FLOW MAX` vs `TRICKLE`): hardware
    dot-matrix / OLED telemetry panel mounted on the copper collector frame beside the carbon shelves,
    plus stencil floor numbers (`L1`..`L6`) printed on the carbon shelf lips.
"""

from kit.look import CaptionStyle, Look

LOOK = Look(
    name="workshop-bench-carbon-garage",
    background="#12151C",
    primary="#FFC83B",      # lithium ion & stored-charge gold
    secondary="#36D6E7",    # fast-charging current & open-bay cyan
    accent="#FF4B42",       # congestion / slow-tail / danger crimson
    highlight="#FFD23F",    # hardware OLED & chassis stencil amber-yellow
    muted="#8E99A8",        # brushed aluminum / steel frame
    text="#FFF9EE",
    quantities={
        "ion_gold": "#FFC83B",
        "fast_cyan": "#36D6E7",
        "jam_red": "#FF4B42",
        "metal_silver": "#DCE6F2",
        "safe_green": "#52E07A",
    },
    font="Noto Sans",
    type_scale={"title": 88, "formula": 120, "label": 56, "small": 44},
    captions=CaptionStyle(
        font="Noto Sans",
        weight="MEDIUM",
        size=32,
        color="#FFFFFF",
        active=None,
        stroke_px=0,
        max_words=8,
        max_chars=28,
        box=True,
        box_opacity=0.62,
        pad_x=16,
        pad_y=8,
    ),
    extra={
        "cam": {"exposure": 0.96, "bloom": 0.06, "ssao": 0.55},
        "light": {
            "desk": {
                "key": (-5.5, -4.2, 5.2),
                "color": "#FFD19A",
                "i": 3.1,
                "env": 0.34,
                "rim": (5.0, 4.5, 4.0),
                "rim_color": "#8AB8FF",
                "rim_i": 0.55,
            },
            "cell": {
                "key": (-5.0, -4.5, 4.8),
                "color": "#FFE0B5",
                "i": 3.2,
                "env": 0.36,
                "rim": (5.5, 3.8, 5.0),
                "rim_color": "#7CC4FF",
                "rim_i": 0.65,
            },
        },
        "oled": {
            "face": "#101318",
            "case": "#262B34",
            "amber": "#FFD23F",
            "cyan": "#36D6E7",
            "red": "#FF5248",
            "green": "#52E07A",
            "white": "#F4F6FA",
        },
        "wood": "#6E472B",
        "mat": "#1D222B",
        "graphite": "#252A34",
        "graphite_lip": "#3A4252",
        "copper": "#C86D3B",
        "aluminum": "#C2C9D4",
        "cathode": "#3B2E58",
    },
)
