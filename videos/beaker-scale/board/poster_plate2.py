"""Cover plate 2: the finger in the glass, the scale huge."""
from lookdev import *


class poster_plate2(Still):
    light = "flare"
    cam = dict(phi=76, theta=-90, zoom=1.42, look=(0, -1.1, 1.75))

    def build(self):
        _, hm, _, _, level = dipped()
        kitchen(self, hm, level=level, value="---")
