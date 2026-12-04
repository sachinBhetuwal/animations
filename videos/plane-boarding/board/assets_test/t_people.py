import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]
import manimgx as m, numpy as np
import people as P, shapes as G
from kit import stills, three
from look import LOOK
m.config.pixel_width, m.config.pixel_height = 1080, 1920
Q = LOOK.q

class T(m.ThreeDScene):
    def construct(self):
        import stage
        stage.aim(self, stage.shot((4.6, -3.6, 1.8), (0, 0.0, 0.9), 52))
        self.add(G.solid(G.box((0, 0, -0.05), (12, 12, 0.1)), "#8C8A86", roughness=0.6))
        stage.lights(self, "hangar")
        ps = [P.Person(0, -2.4, 0, "walk", 0.25, Q("z4"), 0), P.Person(0, -1.6, 0, "stand", 0, Q("z3"), 1),
              P.Person(0, -0.8, np.pi/2, "lift", 0.3, Q("z2"), 2), P.Person(0, 0.0, -np.pi/2, "lift", 1.0, Q("z1"), 3),
              P.Person(0, 0.8, 0.3, "sit", 0, Q("z4"), 4, bag=False), P.Person(0, 1.6, 0, "walk", 0.6, Q("z3"), 5),
              P.Person(0, 2.4, 0.3, "sit", 0, Q("z1"), 6, bag=False)]
        self.add(P.crowd(ps))
        self.wait(0.1)

stills.grab(T, ["end"])["end"].convert("RGB").save(HERE / "people_v1.png")
