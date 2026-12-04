import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]
import manimgx as m, numpy as np
import cabin as K, people as P, stage
from kit import stills
from look import LOOK
m.config.pixel_width, m.config.pixel_height = 1080, 1920
VARIANTS = [((-10, ), (-40,)), ((0,), (-70,)), ((15,), (-90,)), ((-30,), (40,))]

class T(m.ThreeDScene):
    def construct(self):
        stage.aim(self, stage.shot((0.3, 0.9, 6.5), (0.0, 2.2, 0.6), 50))
        self.add(K.build(0, 0, K.Look(lid=False, bins="rail", cut=1.68)))
        stage.lights(self, "hangar")
        ppl = []
        for k, (ua, la) in enumerate(VARIANTS):

            for j, sl in enumerate("ABCDEF"):
                x, y, _ = K.seat_pos(1 + k, sl)
                ppl.append(P.Person(x, y + 0.08, np.pi / 2, "sit", k, LOOK.q("z1"), j + 7 * k, bag=False))
        self.add(P.crowd(ppl))

stills.grab(T, ["end"])["end"].convert("RGB").save(HERE / "sit.png")
