import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]
import manimgx as m, numpy as np
import cabin as K, people as P, shapes as G, stage
from kit import stills
from look import LOOK
m.config.pixel_width, m.config.pixel_height = 1080, 1920
Q = LOOK.q
VIEW = sys.argv[1] if len(sys.argv) > 1 else "aisle"

class T(m.ThreeDScene):
    def construct(self):
        if VIEW == "aisle":
            stage.aim(self, stage.shot((0.05, 5.6, 1.15), (0.0, -2.0, 0.85), 62))
            lid = True
        else:
            stage.aim(self, stage.shot((5.5, -9.5, 8.5), (0.0, 0.0, 0.6), 40))
            lid = False
        self.add(G.solid(G.box((0, 0, -1.6), (40, 40, 0.1)), "#8C8A86", roughness=0.6))
        self.add(K.build(0, 0, K.Look(lid=lid, open_bins={(-1, 11): 70, (1, 11): 70, (-1, 12): 70}, stow={(-1, 11): 1.0},
                                     path={10: "wait", 9: "wait", 8: "wait"})))
        ppl = [P.Person(0.0, K.row_y(12) + 0.1, -np.pi/2, "lift", 0.8, Q("z4"), 3),
               P.Person(0.0, K.row_y(10) + 0.4, -np.pi/2, "walk", 0.2, Q("z4"), 5),
               P.Person(0.0, K.row_y(9) + 0.3, -np.pi/2, "wait", 0.0, Q("z4"), 1),
               P.Person(0.0, K.row_y(7) + 0.5, -np.pi/2, "walk", 0.6, Q("z4"), 2)]
        for r, s, sd in ((12, "A", 7), (11, "F", 8), (12, "E", 9)):
            x, y, _ = K.seat_pos(r, s)
            ppl.append(P.Person(x, y + 0.08, np.pi/2, "sit", 0, Q("z4"), sd, bag=False))
        self.add(P.crowd(ppl))
        stage.lights(self, "cabin")
        if lid:
            for y in (4, 1, -2, -5):
                self.add(m.PointLight(np.array([0, y, 2.0]), color="#FFE2BC", intensity=1.2, radius=4.0))
        self.wait(0.1)

stills.grab(T, ["end"])["end"].convert("RGB").save(HERE / f"cabin_{VIEW}.png")
