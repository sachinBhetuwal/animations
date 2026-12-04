"""S04 · Dragged ahead (B04.1–B04.2): the fast spin carries the bulges ahead of the Moon; the near
heap's own pull tugs the Moon forward and beats the far heap's.

B04.1  the high view over the orbit (key_B04.1 camera): [spins once a day] the Earth turns fast,
       a white arrow sweeping round it; [about a month] the cyan orbit draws and the Moon only
       creeps; [drags the bulges along with it] the heaps are carried round with the spin;
       [a little ahead of the Moon] a thin white line straight to the Moon: the near heap sits ahead.
B04.2  'Now': out beyond the Moon looking back (hero_s04 camera); 'huge heap' the near heap swells;
       [a pull of its own] a gold pull from the heap to the Moon; [forward] a mint arrow ahead along
       the path while the Moon creeps forward; 'The far bulge pulls it back' a thin, dim gold pull
       and a short mint arrow back; [the near one wins] the back arrow shrinks away, the forward one
       brightens and stays.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import world as W  # noqa: E402
from common import NP, Q, S, Space, Swap, Timeline, cam_from, ease_out, smooth, tide  # noqa: E402
from orbit import Atmo, Spinner, arc_arrow, arc_line  # noqa: E402

PHI0 = 35.0  # where S03 left the Moon
LEAD = S["lead_deg"]
R = S["R"]
D = S["moon_dist"]
def aim9(eye, tgt, zoom):
    """An approved still's camera (aim at tgt with zoom) as a Cam pose with its target 9 units out."""
    eye, tgt = np.asarray(eye, float), np.asarray(tgt, float)
    d = float(np.linalg.norm(tgt - eye))
    return eye, eye + (tgt - eye) / d * 9.0, zoom * d / 9.0


HIGH = aim9((0.6, -15.0, 9.0), (2.5, 0.0, 2.3), 0.76)  # approved key_B04.1 camera


def tan_of(phi):
    p = np.radians(phi)
    return np.array([np.cos(p), 0.0, -np.sin(p)])


def hero_pose(phi):
    mc = W.moon_pos(phi)
    eye = mc + W.unit(mc) * 2.0 + np.array([0.0, -2.6, 0.0]) + tan_of(phi) * 0.3
    tgt = mc * 0.5 + np.array([0.9, 0.0, -0.4])
    return aim9(eye, tgt, 1.0)  # approved hero_s04 camera


class S04Lead(ks.Short3D):
    def construct(self):
        st = self.load_state("S03Tide")
        tl = Timeline(self)
        w = Space(self, moon_phi=PHI0, water_world=True, spin=10)
        C = cam_from(self, st)
        atmo = Atmo(self, C)
        spin = Spinner(w.earth)
        env = Swap(self, tide(W.tide_dir(PHI0)))
        state = {"phi": PHI0, "lead": 0.0, "near": S["bulge"]}

        def moon_to(phi):
            state["phi"] = phi
            w.set_moon(phi)

        def redraw():
            env.set(tide(W.tide_dir(state["phi"], state["lead"]), near=state["near"]))

        # ── B04.1 ──────────────────────────────────────────────────────────────────────────
        tl.cue("B04.1", "But", 2.0, C.move(*HIGH), rate=smooth)

        # [spins once a day]: a fast turn (0.6 turn/s) with a white arrow sweeping once round
        t_spin = tl.when("B04.1", "spins")
        t_end = tl.when("B04.1", "Moon", nth=2)  # 'ahead of the Moon'
        sweep = Swap(self)

        def spin_fn(k):  # k: 0..1 over t_spin .. t_end + 1.5 s; fast, then easing to a slow turn
            T = (t_end + 1.5 - t_spin)
            t = k * T
            fast = min(t, 5.0)
            ang = 216.0 * fast + 60.0 * max(0.0, t - 5.0)
            spin.to(ang)

        tl.cue("B04.1", "spins", t_end + 1.5 - t_spin, spin_fn, rate=lambda t: t)

        def sweep_fn(k):
            a0 = -60.0
            if k < 1:
                sweep.set(arc_arrow(R * 1.42, a0, a0 + 300.0 * smooth(min(1, k * 1.25)), "#FFFFFF", r=0.025,
                                    opacity=0.9 * (1 - max(0, k - 0.8) / 0.2)))
            else:
                sweep.set(None)

        tl.cue("B04.1", "spins", 1.4, sweep_fn, rate=lambda t: t)

        # [about a month]: the orbit draws; the Moon only creeps along it
        orbit = Swap(self)
        tl.cue("B04.1", "Moon", 0.8, lambda k: orbit.set(arc_line(D, PHI0 - 180 * k, PHI0 + 180 * k, Q("path"), r=0.02,
                                                                    opacity=0.45)), rate=smooth)
        tl.cue("B04.1", "about", 1.6, lambda k: moon_to(PHI0 + 3.0 * k), rate=lambda t: t)

        # [drags the bulges along with it]: the heaps are carried round, leaning over
        def drag(k):
            state["lead"] = LEAD * k
            redraw()

        tl.cue("B04.1", "drags", 1.5, drag, rate=smooth)

        # [a little ahead of the Moon]: a thin white line straight to the Moon; the heap sits ahead
        straight = Swap(self)

        def line(k):
            mc = W.moon_pos(state["phi"])
            straight.set(W.glow_line((0, 0, 0), (mc - W.unit(mc) * 0.5) * max(k, 0.02), "#FFFFFF", r=0.012, opacity=0.4))

        tl.cue("B04.1", "ahead", 0.5, line, rate=ease_out)
        tl.beat("B04.1", hold=0.2)

        # ── B04.2 ──────────────────────────────────────────────────────────────────────────
        PH = PHI0 + 3.0
        HERO = hero_pose(PH + 1.5)  # framed for where the Moon will be after its forward creep
        tl.cue("B04.2", "Now", 2.6, C.move(*HERO), rate=smooth, dt=-0.3)

        def keep_line(_k):
            line(1.0)

        tl.cue("B04.2", "Now", 2.6, keep_line, rate=lambda t: t, dt=-0.3)

        # 'a huge heap of water': the near heap swells once
        def heap(k):
            state["near"] = S["bulge"] * (1 + 0.3 * np.sin(np.pi * k))
            redraw()

        tl.cue("B04.2", "huge", 0.8, heap, rate=lambda t: t)

        # [a pull of its own]: a gold pull from the near crest to the Moon
        near_pull, far_pull = Swap(self), Swap(self)

        def crest(far=False):
            return W.crest(W.tide_dir(state["phi"], LEAD), far=far)

        def pull_near(k, r=0.035, op=1.0):
            mc = W.moon_pos(state["phi"])
            cn = crest()
            a = mc + (cn - mc) * (1 - max(k, 0.02))
            near_pull.set(W.pull(mc, a if k < 1 else cn, Q("pull"), r=r, opacity=op, head_at=1.5 if k >= 1 else 0.6))

        tl.cue("B04.2", "pull", 0.6, pull_near, rate=ease_out)

        # [forward]: a mint arrow ahead along the path; the Moon creeps forward as the tug tightens
        fwd, back = Swap(self), Swap(self)

        def forward(k, scale=1.0, op=1.0):
            mc = W.moon_pos(state["phi"])
            t = tan_of(state["phi"])
            fwd.set(W.glow_arrow(mc + t * 0.5, mc + t * (0.5 + 1.2 * max(k, 0.05) * scale), Q("forward"), r=0.035 * scale,
                                 opacity=op))

        tl.cue("B04.2", "forward", 0.5, forward, rate=ease_out)

        def creep(k):
            moon_to(PH + 1.5 * k)
            redraw()
            pull_near(1.0)
            line(1.0)
            forward(1.0)

        tl.cue("B04.2", "forward", 1.6, creep, rate=smooth, dt=0.1)

        # 'The far bulge pulls it back': a thinner, dimmer pull and a short mint arrow back
        def pull_far(k, op=0.35):
            mc = W.moon_pos(state["phi"])
            cf = crest(far=True)
            a = mc + (cf - mc) * (1 - max(k, 0.02))
            far_pull.set(W.pull(mc, a if k < 1 else cf, Q("pull"), r=0.02, opacity=op, head_at=1.0 if k >= 1 else 0.5))

        def backward(k, op=0.55):
            mc = W.moon_pos(state["phi"])
            t = tan_of(state["phi"])
            if k <= 0.01:
                back.set(None)
                return
            back.set(W.glow_arrow(mc - t * 0.5, mc - t * (0.5 + 0.55 * k), Q("forward"), r=0.022, head=0.2, opacity=op))

        tl.cue("B04.2", "far", 0.6, pull_far, rate=ease_out)
        tl.cue("B04.2", "back", 0.4, backward, rate=ease_out)

        # [the near one wins]: the back arrow shrinks away, the far pull dims, the forward arrow brightens
        def wins(k):
            backward(1 - k)
            pull_far(1.0, op=0.35 * (1 - 0.6 * k))
            forward(1.0, scale=1 + 0.25 * k)

        tl.cue("B04.2", "near", 0.6, wins, rate=smooth)
        tl.beat("B04.2", hold=0.4)
        atmo.off()
        self.save_state(**C.state(), moon_phi=state["phi"])  # "phi" is the camera's own key
