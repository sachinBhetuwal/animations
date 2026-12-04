"""Cover plate: the two glasses huge, low camera."""
from lookdev import *


class poster_plate(Still):
    light = "flare"
    cam = dict(phi=87, theta=-90, zoom=0.88, look=(0.1, 0, 4.2))

    def build(self):
        bench(self, labels=False)
