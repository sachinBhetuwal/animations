import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE.parents[3])]
import manimgx as m, numpy as np
import glb, shapes as G, stage
from kit import stills
m.config.pixel_width, m.config.pixel_height = 1080, 1920
NAMES = ['casual','business_man','hoodie','woman_b','woman_c','man','woman_dress']
SETS = [("Idle", 0.0), ("Walk", 0.3), ("Interact", 0.6), ("Walk", 0.7), ("Idle", 0.5), (None, 0.0), (None, 0.0)]

def mob(name, clip, t, x, y, yaw, extra=()):
    k, c = glb.frame(name)
    out = m.Group()
    cy, sy = np.cos(yaw), np.sin(yaw)
    R = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    for mat, (V, F, rgb) in glb.pose(name, clip, t, extra).items():
        V = ((V - c) * k) @ R.T + [x, y, 0]
        C = np.asarray(rgb, float)
        C = np.tile(C, (len(V), 1)) if C.ndim == 1 else C
        C = np.clip(C, 0, 1) ** (1 / 2.2)
        mo = m.MeshMobject(V, F, vertex_colors=np.c_[C, np.ones(len(V))])
        mo.set_material(m.Material(roughness=0.6, reflectance=0.4))
        out.add(mo)
    return out

class T(m.ThreeDScene):
    def construct(self):
        stage.aim(self, stage.shot((4.6, -3.2, 1.6), (0, 0.0, 0.9), 50))
        self.add(G.solid(G.box((0, 0, -0.05), (14, 14, 0.1)), "#8C8A86", roughness=0.6))
        stage.lights(self, "hangar")
        for i, n in enumerate(NAMES):
            clip = "Idle" if n not in ("man", "woman_dress") else ("Man_Walk" if n == "man" else "Female_Walk")
            clip, t = (SETS[i][0] or clip, SETS[i][1]) if i < 5 else (clip, 0.3)
            self.add(mob(n, clip, t, 0.0, -2.4 + 0.8 * i, -0.6))
        self.wait(0.1)

stills.grab(T, ["end"])["end"].convert("RGB").save(HERE / "glb_lineup.png")
