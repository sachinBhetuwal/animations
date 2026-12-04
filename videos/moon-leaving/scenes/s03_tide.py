"""S03 · The sea (B03.1–B03.2): the break, then the two bulges and why the far one exists.

B03.1  from the 2 m trail the camera looks up to Earth hanging low and holds through the pause;
       [It's the sea]: it plunges into Earth and lands at the water line as a wave breaks, the
       glitter flaring; [come in and out on a beach]: the swash runs up the sand and draws back.
B03.2  cut from the sea to the globe; [with no land in the way]: the continents sink under a
       clear sea; 'pulls on all that water': thin gold pulls from the Moon; [bulges up on the side
       facing the Moon]: the near heap swells; [a bulge on the far side]: the far one rises;
       'pulls hardest': three gold arrows, long near, medium at the centre, short far; [away from
       that far water]: the solid Earth slides Moonward inside the sea, the far heap stays; 'Those
       two bulges are the tide': the Earth settles back, the arrows fade, both heaps pulse.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import world as W  # noqa: E402
from common import (NP, Q, S, Beach, Space, Swap, Timeline, cam_from, ease_in, ease_out, smooth, tide,
                    lean, settle)  # noqa: E402
import recede as RC  # noqa: E402

PHI = 35.0  # the Moon at the upper right
A = W.tide_dir(PHI)
TIDE_EYE = np.array([-1.2, -8.5, -2.6])  # approved key_B03.2 camera
TIDE_POSE = (TIDE_EYE, TIDE_EYE + W.unit(np.array([0.85, 0.0, -0.1]) - TIDE_EYE) * 9.0, 1.3)
BEACH_LAND = (np.array([0.3, -1.1, 0.3]), np.array([0.3, 8.9, 0.9]), 0.9)  # approved hero_s03 camera



def glide(C, a, b):
    def f(k):
        C.apply(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] * (b[2] / a[2]) ** k)

    return f


class S03Tide(ks.Short3D):
    def construct(self):
        st = self.load_state("S02Proof")
        tl = Timeline(self)
        g = Space(self, moon_phi=RC.PHI, spin=-30)
        rv = RC.Recede(self, g)
        rv.set(RC.S_END, ring=1.0, label=1.0)
        C = cam_from(self, st)
        world = {"cur": g}

        # ── B03.1 ──────────────────────────────────────────────────────────────────────────
        # 'So what's doing it?': the ring, '2 m' and line fade as the camera turns to Earth
        e0 = np.asarray(st["eye"])
        tl.cue("B03.1", "So", 0.6, lambda k: rv.set(RC.S_END, line=1 - k, ring=1 - k, label=1 - k))
        TO_EARTH = (e0 * 0.85, np.zeros(3), 1.5)
        tl.cue("B03.1", "So", 1.5, C.move(*TO_EARTH), rate=smooth)

        # [It's the sea]: into Earth -> the night sea, landing at the water line as a wave breaks
        tl.cue("B03.1", "It's", 0.4, lean(C), rate=ease_in, dt=-0.1)
        bw = {}

        def to_beach(_k):
            rv.remove()
            world["cur"].remove()
            b = Beach(self, eye=BEACH_LAND[0])
            b.breakers.append(0.15)  # the wave breaks as we land
            b.surges.append((2.15, 0.07, 0.55))  # 'come in' ... 'out'
            bw["b"] = b
            world["cur"] = b
            C.apply(BEACH_LAND[0], BEACH_LAND[1], BEACH_LAND[2] * 0.92)

        tl.cue("B03.1", "It's", 0.0, to_beach, dt=0.31)
        tl.cue("B03.1", "It's", 0.9, settle(C, BEACH_LAND, 0.92), rate=ease_out, dt=0.32)

        def glitter(k):  # the moon-glitter path flares on 'sea', then settles
            b = bw["b"]
            b.key.intensity = b.key_i * (1 + 0.9 * np.sin(np.pi * k))

        tl.cue("B03.1", "sea", 1.2, glitter, rate=lambda t: t, nth=1, dt=0.08)
        LOW_IN = (BEACH_LAND[0] + np.array([0.0, 0.25, -0.04]), BEACH_LAND[1], 0.95)
        tl.cue("B03.1", "same", 2.3, glide(C, BEACH_LAND, LOW_IN), rate=lambda t: t)  # a slow drift in toward the swash
        tl.beat("B03.1", hold=0.1)

        # ── B03.2 ──────────────────────────────────────────────────────────────────────────
        # 'Here's how.': straight up off the sea until Earth is a globe
        tl.cue("B03.2", "Here's", 0.55, lean(C), rate=ease_in)
        sp = {}

        def to_space(_k):
            world["cur"].remove()
            w = Space(self, moon_phi=PHI, spin=10)
            sp["w"] = w
            sp["water"] = W.earth_body(spin=10, water_world=True)
            self.add(sp["water"])
            self.remove(w.earth)
            self.add(w.earth)  # the real Earth drawn over the drowned one, then faded
            sp["atm"] = W.atmosphere(TIDE_EYE)
            self.add(sp["atm"])
            world["cur"] = w
            C.apply(TIDE_POSE[0], TIDE_POSE[1], TIDE_POSE[2] * 1.12)

        tl.cue("B03.2", "Here's", 0.0, to_space, dt=0.56)
        tl.cue("B03.2", "Here's", 1.6, settle(C, TIDE_POSE, 1.12), rate=ease_out, dt=0.57)

        # [with no land in the way]: the continents sink away under a clear sea
        tl.cue("B03.2", "no", 0.9, lambda k: sp["w"].earth.set_opacity(1 - k))
        envelope = Swap(self)
        tl.cue("B03.2", "no", 0.9, lambda k: envelope.set(tide(A, near=0.0, far=0.0)) if k >= 1 else None)

        # 'The Moon's gravity pulls on all that water': thin gold pulls reach from the Moon
        mc = sp_mc = W.moon_pos(PHI)
        R = S["R"]
        u, v = W.unit(np.cross(A, [0, 1.0, 0])), np.array([0, 1.0, 0])
        targets = [A * R * 1.05 + u * 0.55 * R, A * R * 1.05, A * R * 1.05 - u * 0.55 * R]
        pulls = [Swap(self) for _ in targets]

        def reach(k):
            for p, tgt in zip(pulls, targets):
                a = sp_mc - W.unit(sp_mc - tgt) * S["moon_r"] * 1.1
                p.set(W.glow_line(a, a + (tgt - a) * max(k, 0.01), Q("pull"), r=0.012, opacity=0.75))

        tl.cue("B03.2", "pulls", 0.7, reach, rate=smooth, nth=1)

        # [bulges up on the side facing the Moon] / [a bulge on the far side]
        hb = {"n": 0.0, "f": 0.0, "shift": np.zeros(3)}

        def redraw():
            envelope.set(tide(A, near=hb["n"], far=hb["f"]))

        def grow(key, top):
            def f(k):
                hb[key] = top * k
                redraw()

            return f

        tl.cue("B03.2", "bulges", 1.4, grow("n", S["bulge"]), rate=smooth, nth=1)
        tl.cue("B03.2", "bulge", 1.0, grow("f", S["bulge"]), rate=smooth, nth=1)
        tl.cue("B03.2", "bulges", 0.6, lambda k: [p.m.set_opacity(0.75 * (1 - k)) for p in pulls if p.m is not None],
               nth=1, dt=1.6)

        # 'the Moon pulls hardest on what's closest': three arrows, long near, medium centre, short far
        Rb = R * (1.02 + S["bulge"])
        front = np.array([0, -(Rb + 0.1), 0])
        arrows = []
        for i, (kk, L) in enumerate(((1, 1.5), (0, 1.0), (-1, 0.55))):
            sw = Swap(self)
            arrows.append(sw)
            p0 = A * kk * Rb * 1.05 + front

            def f(k, p0=p0, L=L, sw=sw):
                sw.set(W.glow_arrow(p0, p0 + A * L * max(k, 0.05), Q("pull"), r=0.035, head=0.3 * min(1, k * 2 + 0.1)))

            tl.cue("B03.2", "hardest", 0.45, f, rate=ease_out, dt=0.25 * i)

        # [away from that far water]: the solid Earth slides Moonward inside the sea; the far heap stays
        earth_off = {"d": 0.0}
        SLIDE = 0.16 * R  # exaggerated

        def slide(k):
            d = SLIDE * k
            sp["water"].shift(A * (d - earth_off["d"]))
            sp["atm"].shift(A * (d - earth_off["d"]))
            sp["w"].earth.shift(A * (d - earth_off["d"]))
            earth_off["d"] = d

        tl.cue("B03.2", "away", 1.0, slide, rate=smooth, dt=-0.1)

        # 'Those two bulges are the tide.': the Earth settles back, arrows fade, both heaps pulse
        tl.cue("B03.2", "Those", 0.9, lambda k: slide(1 - k), rate=smooth)
        tl.cue("B03.2", "Those", 0.6, lambda k: [a.m.set_opacity(1 - k) for a in arrows if a.m is not None])

        def throb(k):
            s = 1 + 0.35 * np.sin(np.pi * k)
            hb["n"], hb["f"] = S["bulge"] * s, S["bulge"] * s
            redraw()

        tl.cue("B03.2", "tide", 0.7, throb, rate=lambda t: t)
        tl.beat("B03.2", hold=0.3)
        self.save_state(**C.state())
