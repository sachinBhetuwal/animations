"""Second round of cover plates (user 2026-11-30: thumbnails must grab people at a glance; keep the
red accent). Three visual questions:
    split_a / split_b : the same aerial of the town, no shortcut and flowing vs. the shortcut and
                        everyone jammed (composited half/half by thumb2_letter.py)
    snip              : giant scissors cutting the brand-new road full of cars
    spring            : the weight hanging on its springs, the cut string, the weight risen
    cd videos/braess-long && PYTHONPATH=../.. <python> board/thumb2.py <name> [1920x1080]
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import toydev as T  # sets config (size from argv), paths
import manimgx as m
import numpy as np

import shapes as G
import toy
import workshop as WS
from heroes import city, view
from kit import stills

AERIAL = ((-1.2, -8.2, 8.4), (0.0, 0.1, 0.0), 46)


def scissors(piv, yaw, open_deg, size):
    """Big steel scissors, pivot at `piv`, blades pointing along `yaw`, opened `open_deg`."""
    parts = []
    piv = np.asarray(piv, float)
    for sg in (-1, 1):
        a = yaw + sg * np.radians(open_deg / 2)
        d = np.array([np.cos(a), np.sin(a), 0.0])
        n = np.array([-d[1], d[0], 0.0])
        lift = np.array([0, 0, 0.02 * sg * size])
        tip = piv + d * 1.0 * size
        # a blade: a long sharp wedge, bevelled, wide at the pivot and coming to a point
        L, w0, t = size, 0.13 * size, 0.03 * size
        V = np.array([piv + lift + n * w0 * 0.5 + [0, 0, t], piv + lift - n * w0 * 0.5 + [0, 0, t],
                      piv + lift + d * L + [0, 0, t * 0.3],
                      piv + lift + n * w0 * 0.5 - [0, 0, t], piv + lift - n * w0 * 0.5 - [0, 0, t],
                      piv + lift + d * L - [0, 0, t * 0.3]])
        F = np.array([[0, 1, 2], [3, 5, 4], [0, 2, 5], [0, 5, 3], [1, 4, 5], [1, 5, 2], [0, 3, 4], [0, 4, 1]])
        parts.append(((V, F), "#E6EBF0"))
        h = piv - d * 0.28 * size
        ring = [h - d * 0.16 * size + 0.16 * size * (np.cos(q) * d + np.sin(q) * n) for q in np.linspace(0, 2 * np.pi, 21)]
        parts.append((G.tube(np.array(ring) + lift, 0.045 * size, 8), "#E0473A"))
        parts.append((G.beam(piv + lift, h + lift, 0.08 * size, 0.05 * size), "#E0473A"))
        _ = tip
    parts.append((G.cyl(piv + np.array([0, 0, -0.04 * size]), 0.05 * size, 0.1 * size, n=14), "#7E868F"))
    return G.coloured(parts, roughness=0.25, metallic=0.7)


def plate(name):
    class Plate(m.ThreeDScene):
        def construct(self):
            if name == "split_a":
                exp = city(self, shortcut=False, kind="golden", state="split")
                view(self, *AERIAL, kind="golden", at=(T.W / 2, T.H * 0.55), exposure=exp)
            elif name == "split_b":
                exp = city(self, shortcut=True, barrier=1.0, kind="golden", state="all")
                view(self, *AERIAL, kind="golden", at=(T.W / 2, T.H * 0.55), exposure=exp)
            elif name == "snip":
                exp = city(self, shortcut=True, barrier=1.0, kind="golden", state="all")
                r = toy.ROADS["shortcut"]
                x, y, yaw = r.at(r.length * 0.5)
                d = np.array([np.cos(yaw), np.sin(yaw), 0.0])
                side = np.array([-np.sin(yaw), np.cos(yaw), 0.0])
                mid = np.array([x, y, 0.0])
                # blades open across the road, about to close on it
                self.add(scissors(mid + side * 2.4 + [0, 0, 1.6], yaw - np.pi / 2, 40, 4.2))
                eye = mid - d * 6.0 + [2.2, 2.2, 4.2]
                view(self, eye, mid + side * 0.8 + [0, 0, 0.6], 48, kind="golden", at=(T.W * 0.56, T.H * 0.58), exposure=exp)
            elif name == "spring":
                self.add(m.EnvironmentLight(T.ENV, intensity=0.42),
                         m.SunLight(np.array([4.0, -5.0, 3.0]), color="#FFEBD2", intensity=1.1, shadows=True),
                         m.SunLight(np.array([-3.0, -2.0, 4.0]), color="#9FC0FF", intensity=0.2, shadows=False))
                self.add(WS.room(chalk_z=WS.weight_bottom(0.0)), WS.rig(1.0))
                T.shot(self, (0.9, -5.6, 3.1), (0.0, 0.0, 3.1), 42, at=(T.W * 0.68, T.H * 0.5), exposure=1.0)
            self.wait(0.1)
    return Plate


if __name__ == "__main__":
    name = [a for a in sys.argv[1:] if "x" not in a][0]
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    stills.grab(plate(name), ["end"])["end"].convert("RGB").save(out / f"plate_{name}.png")
    print(out / f"plate_{name}.png")
