"""The town's views that both the camera and the placed signs need (a board is stood up to be read
from one of them)."""

import stage

# the two map views of the approved sign stills (board/signs_v4.py)
WIDE = stage.view_of("town_wide", phi=36, zoom=0.80, pin=(0.0, 0.65, 0.0), at=(485, 862))
W84 = stage.view_of("town_wide", phi=36, theta=-84, zoom=0.80, pin=(0.0, 0.65, 0.0), at=(485, 868))
HOME = stage.shot((0.75, 1.0, 3.0), (-1.4, 4.55, 0.25), 42, (540, 940))
W95 = stage.view_of("town_wide", theta=-95, phi=34, zoom=0.84, pin=(0.0, 0.65, 0.0), at=(480, 782))
# BEFORE / NOW: a lower look than the map, so they are places and not a diagram
BEFORE = stage.view_of("town_mid", phi=47, zoom=0.98, pin=(-1.15, -0.35, 0.0), at=(505, 930))
NOW = stage.view_of("town_mid", phi=47, zoom=1.12, pin=(0.1, 0.05, 0.0), at=(500, 920))
PAIR = stage.view_of("town_mid", phi=46, theta=-78, zoom=1.12, pin=(0.0, 0.05, 0.0), at=(490, 900))
NAME = stage.shot((-0.15, -2.4, 2.7), (0.15, 3.2, 1.2), 58)
