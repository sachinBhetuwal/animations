"""S01 · Hook (B01.1-B01.2): the moonlit orchard (HeroS01 framing), the hero apple already
falling in slow motion from frame 0 under its limb; gold dots mark its fall, a small gold pull
arrow (dotted shaft + cone) lands on it, and the camera cranes up to the Moon on 'does...too'.
Frame 0 = the loop frame S05 ends on.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

from common import (APPLE_R, CAM_TOWARD_HA, HA_FALL_T, HERO_APPLE, HERO_EYE, HERO_LOOK, HERO_SCR, HERO_ZOOM,  # noqa: E402
                    L0, MOON_DRIFT, SLOWMO, SNAP_LEAD, STEM_END, Beats, Driver, EyeCam, Live, Orchard, Prop, P,
                    Q, dot_arrow, io_cubic, moon_center, out_back, out_quad, ramp)

HA0 = HERO_APPLE
FD = float(np.linalg.norm(HERO_EYE - HERO_LOOK))
DOT_R, DOT_GAP = 0.009, 0.055  # orchard dots at the apple's distance (HeroS01)


def ha_motion(t, t_snap, rate=SLOWMO):
    """HA after its stem snaps at video time t_snap: slow-motion fall, landing (squash, one 4 cm
    bounce, a 6 cm roll toward the camera). Returns (offset from HERO_APPLE, squash)."""
    ts = t - t_snap
    if ts <= 0:
        return np.zeros(3), 1.0
    t_land = HA_FALL_T / rate
    if ts < t_land:
        tau = ts * rate
        return np.array([0, 0, -0.5 * 9.81 * tau ** 2]), 1.0
    a = ts - t_land  # real time after landing
    base = L0 - HA0
    roll = CAM_TOWARD_HA * 0.06 * out_quad(min(a / 0.45, 1.0))
    tb = 2 * np.sqrt(2 * 0.04 / 9.81)
    z = 0.0
    if 0.066 < a < 0.066 + tb:
        u = a - 0.066
        z = 4 * 0.04 * (u / tb) * (1 - u / tb)
    sq = 0.85 if a < 0.066 else 1.0
    return base + roll + [0, 0, z], sq


class S01Hook(ks.Short3D):
    def construct(self):
        orc = Orchard(self)
        B = Beats(self, ["B01.1", "B01.2"])
        w = B.w
        t_snap = -SNAP_LEAD  # the stem snapped just before frame 0 (loop)

        cam = EyeCam(self, HERO_EYE.copy(), HERO_LOOK.copy(), HERO_SCR.copy(), HERO_ZOOM, FD)
        cam.init["zoom"] = lambda t: HERO_ZOOM * (1.0 + 0.03 * t)  # the loop push (S05 ends on it)
        # crane + tilt from the apple up to the Moon, arriving on 'too?'
        tc0 = w("B01.2", "does") - 0.35
        tc1 = w("B01.2", "too", end=True) + 0.35
        mc = moon_center(MOON_DRIFT * tc1)
        cam.to(tc0, tc1 - tc0, io_cubic, eye=HERO_EYE + np.array([0.3, 0.5, 1.2]), look=mc,
               scr=np.array([0.0, 1.0]), zoom=HERO_ZOOM * 5.5)  # the Moon is the hero: ~4.5 u across
        cam.to(tc1, B.end - tc1 + 0.4, out_quad, eye=HERO_EYE + np.array([0.3, 0.5, 1.4]), zoom=HERO_ZOOM * 5.9)

        ha = Prop(orc.ha)
        fall = Live()
        arrow = Live()
        self.add(fall, arrow)
        t_line = w("B01.2", "apple")
        t_arrow = w("B01.2", "falls", end=True) - 0.05
        t_rehang = B.end - 0.6  # off-frame by then (the camera is on the Moon)
        rest = L0 + CAM_TOWARD_HA * 0.06
        top = STEM_END - np.array([0, 0, 0.02])
        drv = Driver(self)

        @drv
        def _(t):
            cam.apply(t)
            orc.live(t, az_off=MOON_DRIFT * t)
            if t < t_rehang:
                off, sq = ha_motion(t, t_snap)
                ha.pose(off=off, S=np.array([1 + (1 - sq) * 0.6, 1 + (1 - sq) * 0.6, sq]),
                        about=HA0 + [0, 0, -APPLE_R])
                now = HA0 + off
            else:
                ha.pose()
                now = HA0
            fade = 1 - ramp(t, t_rehang - 0.35, 0.3)
            # [apple falls]: gold dots appear down the apple's path (from its stem to where it is)
            k = ramp(t, t_line, 0.35)
            bot = now + [0, 0, APPLE_R * 1.9]
            fall.show(None if k <= 0 or fade <= 0 or bot[2] >= top[2] - DOT_GAP else
                      (round(k, 2), round(float(bot[2]), 2), round(fade, 2)),
                      lambda: P.dotted(np.array([top, top + (bot - top) * k]), DOT_R, Q("pull"), DOT_GAP,
                                       opacity=fade))
            # then the small gold pull arrow grows beside the falling apple, pointing down (rides with it)
            ka = ramp(t, t_arrow, 0.3, out_back(1.3))
            side = np.cross(CAM_TOWARD_HA, [0, 0, 1]) * 0.11
            a0 = now + side + [0, 0, 0.12]
            arrow.show(None if ka <= 0 or fade <= 0 else (round(ka, 3), round(float(a0[2]), 3), round(fade, 2)),
                       lambda: dot_arrow(a0, a0 - np.array([0, 0, 0.32 * ka]), Q("pull"), DOT_R, DOT_GAP * 0.8,
                                         0.06, 0.025, opacity=fade))

        drv.tick(0.0)
        B.play(self, "B01.1")
        B.play(self, "B01.2")
        self.save_state(**cam.save(self.time), t_global=self.time)
