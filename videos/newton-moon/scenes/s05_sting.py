"""S05 · Sting (B05.1): back in the orchard (crossfade from S04's last frame). 'That's gravity':
the tree and the Moon; 'The apple falls': an apple drops from the limb tip into the grass with
gold dots behind it; 'The Moon falls too': up to the Moon, a cyan dotted arc of its path across
the sky; 'It just never lands': the HeroS05 picture (the landed apple, the Moon above). The hold
settles on S01's frame 0 (the loop): the hero camera, the hero apple just letting go.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

from common import (APPLE_R, HERO_APPLE, HERO_EYE, HERO_LOOK, HERO_SCR, HERO_ZOOM, LIMB, MOON_DIR, MOON_DIST,  # noqa: E402
                    SLOWMO, SNAP_LEAD, W5, Beats, Driver, EyeCam, Live, Orchard, P, Prop, Q, clamp, fade, full_image,
                    in_quad, io_cubic, last_frame, lerp, moon_center, out_quad, pin2d, ramp, rot, smooth, unit, DEG)

FD = float(np.linalg.norm(HERO_EYE - HERO_LOOK))
E5 = np.array([1.3, -5.9, 0.5])  # HeroS05 eye
L5 = np.array([0.3, 0.0, 1.6])


class S05Sting(ks.Short3D):
    def construct(self):
        st = self.load_state("S04Check")
        orc = Orchard(self, near_cut=0.6, grass_h=(0.05, 0.18))
        B = Beats(self, ["B05.1"], holds={"B05.1": 1.6})  # silent hold: settle on the loop frame
        w = B.w
        t_grav = w("B05.1", "gravity")
        t_apple, t_falls = w("B05.1", "apple"), w("B05.1", "falls", n=0)
        t_moon, t_too = w("B05.1", "moon"), w("B05.1", "too")
        t_never, t_lands = w("B05.1", "never"), w("B05.1", "lands", end=True)
        t_end = B.end

        E0 = HERO_EYE + np.array([0.6, -2.4, 0.6])
        cam = EyeCam(self, E0, HERO_LOOK + [0, 0, 0.6], np.array([0.0, 0.3]), HERO_ZOOM * 0.9, FD)
        cam.to(0.0, t_grav + 0.4, lambda x: x, eye=E0 + np.array([0, 0.5, 0]))
        cam.to(t_apple - 0.4, t_falls + 0.2 - (t_apple - 0.4), io_cubic, eye=E5, look=L5, scr=np.array([0.0, 0.3]),
               zoom=1.4, fd=float(np.linalg.norm(E5 - L5)))
        mc = moon_center(0.0)
        cam.to(t_moon - 0.3, t_too + 0.2 - (t_moon - 0.3), io_cubic, look=mc, scr=np.array([0.0, 1.2]), zoom=2.6)
        cam.to(t_never - 0.2, t_lands - t_never + 0.2, io_cubic, look=L5, scr=np.array([0.0, 0.3]), zoom=1.4)
        # the hold: settle on S01's frame 0 exactly
        t_l0 = t_lands + 0.15
        cam.to(t_l0, t_end - t_l0, io_cubic, eye=HERO_EYE.copy(), look=HERO_LOOK.copy(), scr=HERO_SCR.copy(),
               zoom=HERO_ZOOM, fd=FD)

        # objects
        w5 = orc.windfalls[-1]
        Pw = Prop(w5)
        top = LIMB[28] - np.array([0, 0.05, 0.08])
        drop = top[2] - W5[2]
        T = np.sqrt(2 * drop / 9.81)
        t_snap = t_falls - T + 0.05  # lands on 'falls'
        ha = Prop(orc.ha)
        fall, arc = Live(), Live()
        self.add(fall, arc)
        ov = last_frame("s04_check")
        swap_img = None
        if ov is not None:
            swap_img = full_image(ov)
            pin2d(self, swap_img)
        # the Moon's path across the sky: a great circle through the Moon, tilted (cyan dots)
        md = MOON_DIR
        side = unit(np.cross(md, [0, 0, 1.0]))
        axis = unit(np.cross(md, side * 0.85 + np.array([0, 0, 0.5])))
        arc_pts = np.array([rot(axis, a * DEG) @ (md * (MOON_DIST - 20)) for a in np.linspace(-14, 14, 400)])
        drv = Driver(self)

        @drv
        def _(t):
            s = cam.apply(t)
            orc.live(t, az_off=0.0)
            if swap_img is not None:
                fade(swap_img, 1 - ramp(t, 0.0, 0.6, smooth))
            # S05's apple: hangs at the limb tip, falls on 'The apple falls', lies at W5
            if t < t_snap:
                z = top[2]
            else:
                z = max(top[2] - 0.5 * 9.81 * (t - t_snap) ** 2, W5[2])
            Pw.pose(off=np.array([top[0] - W5[0], top[1] - W5[1], 0]) * (1 if z > W5[2] + 1e-4 else 0) + [0, 0, z - W5[2]])
            k = ramp(t, t_snap, 0.2)
            fo = 1 - ramp(t, t_never, 0.5)
            fall.show(None if k <= 0 or fo <= 0 or top[2] - z < 0.12 else (round(float(z), 2), round(fo, 2)),
                      lambda: P.dotted(np.array([top - [0, 0, 0.06], np.array([top[0], top[1], z + APPLE_R * 1.7])]),
                                       0.006, Q("pull"), 0.035, opacity=fo))
            # the Moon's path (cyan dots) on 'The Moon falls too'
            ka = ramp(t, t_moon - 0.1, 0.7, io_cubic)
            fa = 1 - ramp(t, t_lands + 0.1, 0.6)
            arc.show(None if ka <= 0 or fa <= 0 else (round(ka, 2), round(fa, 2)), lambda: P.dotted(
                arc_pts[: max(2, int(len(arc_pts) * ka))], 0.7, Q("path"), 4.2, opacity=0.8 * fa))
            # the loop: the hero apple has just let go at the end (S01 frame 0 state)
            if t > t_end - 0.4:
                ts = t - t_end  # video time relative to S01's frame 0 (snap at -SNAP_LEAD)
                tau = max(ts + SNAP_LEAD, 0.0) * SLOWMO
                ha.pose(off=np.array([0, 0, -0.5 * 9.81 * tau ** 2]))
            else:
                ha.pose()

        drv.tick(0.0)
        B.play(self, "B05.1")
        self.save_state(**cam.save(self.time), t_global=st["t_global"] + self.time)
