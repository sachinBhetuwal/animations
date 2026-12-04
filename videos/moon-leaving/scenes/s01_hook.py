"""S01 · Hook (B01.1–B01.2): the Moon stuck over a night sea, then it drifts; the guess over a
wide look at the inner solar system (Sun, planets, or something right here on Earth?).

Built from the approved motion preview (board/motion.py, Gate C closed 2026-11-29).
B01.1: frame 0 on the beach, a wave breaking from 0.2 s, swash on 'always', slow push-in; the
       Moon holds still; a dotted cyan line from the water's edge to the Moon draws on 'distance'.
B01.2: [drifting away] the Moon only gets smaller, in place; its glitter dims; the line follows,
       then fades; cut to the solar system,
       [The Sun] it lands on the solar system, the Sun swells;
       [the other planets] the Sun settles, Jupiter, Mars, Venus, Mercury pulse in turn;
       [or something right here on Earth] push partway in to Earth and the Moon; hold for the guess.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import world as W  # noqa: E402
from common import (MOON_S, NEAR, ORB, OVER, Beach, BEACH_EYE0, BEACH_TGT0, Cam, DEG, EARTH, NP, Q,  # noqa: E402
                    Swap, Timeline, at, ease_in, ease_out, glow_texture, orb_pos, pulse, smooth, solar, lean, settle)
from dotted import seen_line  # noqa: E402


class S01Hook(ks.Short3D):
    def construct(self):
        bw = Beach(self)
        bw.breakers.append(0.2)  # a wave breaks along the shore, left to right, from 0.2 s
        bw.surges.append((2.6, 0.05, 0.6))  # the swash runs up on 'always', then draws back
        moon, mc = bw.moon, bw.mc
        C = Cam(self, BEACH_EYE0, BEACH_TGT0, 1.0)

        # a dotted line from here (the water's edge) to the Moon: drawn on 'distance'; it follows
        # the Moon as it draws away (user note: not the orbit)
        d = bw.d
        eye1 = np.array([0.0, -2.7, 0.5])  # where B01.1's push-in ends
        start = np.array([0.0, 1.4, 0.06])
        line = Swap(self)
        moon_k = {"s": 1.0}

        def draw_line(upto=1.0, op=1.0):
            edge = mc - np.array([0, 0, 1.0]) * W.B["moon_r"] * 1.25 * moon_k["s"]
            line.set(seen_line(eye1, start, edge, 30, 0.0027, Q("path"), upto=upto, opacity=0.9 * op))

        self.beat("B01.1", m.AnimationGroup(
            C.to(eye1, (0.0, 6.0, 1.0), 1.22, rate=lambda t: t, run_time=2.8),
            m.Succession(m.Wait(1.9), at(lambda a: draw_line(upto=smooth(a)) if a > 0 else None, 0.8))))

        P = {}
        tl = Timeline(self)

        # 'But' -> 'us' and on through the question: the Moon only gets smaller, in place (drawing
        # away, hugely exaggerated); its glitter dims; the camera holds so the shrink reads
        def shrink(v):
            moon.scale(v / moon_k["s"], about_point=mc)
            moon_k["s"] = v

        def drift(k):
            shrink(1 - 0.45 * k)
            bw.key.intensity = bw.key_i * (1 - 0.7 * k)
            bw.key.angle = (35 - 21 * k) * DEG
            draw_line()

        tl.cue("B01.2", "But", 2.7, drift, rate=ease_out)

        def drift_on(k):
            shrink(0.55 - 0.07 * k)
            draw_line(op=1 - k)

        tl.cue("B01.2", "So", 1.0, drift_on, rate=lambda t: t)

        # 'pushing it?' -> a slight push, cut to the solar system, which settles on 'The Sun'
        def swap(_k):
            line.set(None)
            bw.remove()
            P.update(solar(self))
            C.apply(OVER[0], OVER[1], OVER[2] * 1.12)

        tl.cue("B01.2", "pushing", 0.8, lean(C), rate=ease_in, dt=-0.5)
        tl.cue("B01.2", "pushing", 0.0, swap, dt=0.31)
        tl.cue("B01.2", "pushing", 1.5, settle(C, OVER, 1.12), rate=ease_out, dt=0.33)

        # 'The Sun': it swells, then settles as the planets flare in turn ('the other planets')
        def sun_scale(k0, k1):
            st = {"s": 1.0}

            def f(k):
                v = k0 + (k1 - k0) * k
                P["sun"].scale(v / st["s"], about_point=np.zeros(3))
                st["s"] = v

            return f

        grow = {"s": 1.0}

        def sun_to(v):
            P["sun"].scale(v / grow["s"], about_point=np.zeros(3))
            grow["s"] = v

        tl.cue("B01.2", "Sun", 0.6, lambda k: sun_to(1 + 0.38 * k))
        tl.cue("B01.2", "other", 0.6, lambda k: sun_to(1.38 - 0.38 * k))

        halos = {}

        def flare(name, i):
            r = ORB[name][2]
            peak = 1.5 if name == "jup" else 2.1
            col = {"jup": (1.0, 0.85, 0.65), "mars": (1.0, 0.55, 0.35), "venus": (1.0, 0.92, 0.7),
                   "mercury": (0.9, 0.9, 0.95)}[name]
            st = {"s": 1.0}

            def f(k):
                body = P["bodies"][name]
                v = pulse(peak)(k)
                body.scale(v / st["s"], about_point=orb_pos(name))
                st["s"] = v
                old = halos.pop(name, None)
                if old is not None:
                    self.remove(old)
                a = np.sin(np.pi * k) ** 1.5
                if a > 0.01:
                    view = W.unit(C.cur[0] - orb_pos(name))
                    h = NP.sprite(orb_pos(name) + view * r * 1.2, r * (6.0 if name == "jup" else 11.0),
                                  glow_texture(col), view, opacity=0.85 * a)
                    halos[name] = h
                    self.add(h)

            tl.cue("B01.2", "other", 0.7, f, rate=lambda t: t, dt=0.15 * i)

        for i, k in enumerate(("jup", "mars", "venus", "mercury")):
            flare(k, i)

        # 'or something right here on Earth?': partway in to Earth and the Moon; Earth pulses
        tl.cue("B01.2", "or", 2.2, C.move(*NEAR))
        st_e = {"s": 1.0}

        def earth_pulse(k):
            v = pulse(1.18)(k)
            P["earth"].scale(v / st_e["s"], about_point=EARTH)
            st_e["s"] = v

        tl.cue("B01.2", "Earth", 0.9, earth_pulse, rate=lambda t: t, dt=-0.1)
        tl.beat("B01.2", hold=0.9)
        self.save_state(**C.state())

