"""S06 · Back to the beach (B06.1–B06.2): it won't get away; then your own beach, ending on frame 0.

B06.1  the spiral keeps opening on 'lose it'; 'No.' it stops opening; [slow to a stop] it closes
       into a steady circle, the Moon still going round; tilt down to a low side view; [swell up]
       from 'and the Sun' it swells from yellow to a red giant that holds; its light warms the scene.
B06.2  'But': cut to the night beach, landing low at the water line; [come in on a beach]
       a wave runs up the sand toward the lens; 'remember': the camera cranes slowly up to frame 0's
       camera; [slowly pushing the Moon away] the Moon eases back to frame 0's distance (loop).
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402
from manimgx.rendering import feed as _feed  # noqa: E402

# the long beach shot redraws its sea every frame; 120 kept frames of it passed the feeder's 768 MB
# budget, and its pressure sweep then dropped a texture still in use ("unknown texture"). Sweep
# often instead so the pressure path never runs.
_feed.KEEP, _feed.SWEEP = 30, 30

import world as W  # noqa: E402
from common import (BEACH_EYE0, BEACH_TGT0, NP, Q, S, Beach, Space, Swap, Timeline, cam_from, ease_in,  # noqa: E402
                    ease_out, smooth, tide,
                    lean, settle)
from orbit import Atmo  # noqa: E402
from sunlook import EXTENT, sun_texture  # noqa: E402

R, D, LEAD = S["R"], S["moon_dist"], S["lead_deg"]
GROW = 0.055


def aim9(eye, tgt, zoom):
    eye, tgt = np.asarray(eye, float), np.asarray(tgt, float)
    d = float(np.linalg.norm(tgt - eye))
    return eye, eye + (tgt - eye) / d * 9.0, zoom * d / 9.0



class S06End(ks.Short3D):
    def construct(self):
        st = self.load_state("S05Out")
        tl = Timeline(self)
        phi = {"v": float(st["moon_phi"]), "r": float(st["r"])}
        w = Space(self, moon_phi=phi["v"], water_world=True, spin=10)
        w.set_moon(phi["v"], phi["r"])
        C = cam_from(self, st)
        atmo = Atmo(self, C)
        ax = lambda: W.tide_dir(phi["v"], LEAD)  # noqa: E731
        env = Swap(self, tide(ax()))
        # the spiral so far (rebuilt as in S05) and the ghost Moons it left
        r0 = D * 1.018
        a_end = (phi["r"] / r0 - 1) / GROW * 360
        phi0 = phi["v"] - a_end
        spiral = Swap(self)

        def draw_spiral(a_to, r_of):
            th = np.linspace(0, a_to, max(3, int(a_to / 1.5)))
            pts = np.array([W.moon_pos(phi0 + aa, r_of(aa)) for aa in th])
            V, F, U = NP.tube_blocks(pts, lambda t: 0.022 + 0 * t, 8, 3.0)
            spiral.set(NP.mesh(V, F, colors=np.r_[W.rgb(Q("path")), 0.7], lit=False))

        lin = lambda aa: r0 * (1 + GROW * aa / 360)  # noqa: E731
        draw_spiral(a_end, lin)
        ghosts = []
        for i in range(int(st.get("ghosts", 0))):
            g = W.space_moon(phi0 + 360 * (i + 1), r0 * (1 + GROW * (i + 1)))[0]
            g.set_opacity(max(0.0, 0.45 - 0.15 * (int(st["ghosts"]) - 1 - i)))
            ghosts.append(g)
            self.add(g)

        # ── B06.1 ──────────────────────────────────────────────────────────────────────────
        # 'lose it' the spiral keeps opening; 'No.' it stops; [slow to a stop] a steady circle
        r_stop = {"v": None}

        def r_of(aa):  # opening that slows to a stop: the radius levels off at r_stop
            if r_stop["v"] is None:
                return lin(aa)
            return r_stop["v"] - (r_stop["v"] - lin(a_end)) * np.exp(-max(0.0, aa - a_end) / 120.0)

        r_stop["v"] = lin(a_end) + r0 * GROW * 0.35
        total = {"a": a_end}

        bw = {}  # the beach, once the shot has cut to it

        def go(k, span, a_from):
            if bw:  # this cue outlasts the cut: don't put the space objects back over the beach
                return
            a = a_from + span * k
            total["a"] = a
            r = r_of(a)
            phi["v"], phi["r"] = phi0 + a, r
            w.set_moon(phi["v"], r)
            env.set(tide(ax()))
            draw_spiral(a, r_of)

        T = tl.when("B06.1", "anyway", end=True) + 0.6
        tl.cue("B06.1", 0.0, T, lambda k: go(k, 380.0, a_end), rate=lambda t: t)
        for g in ghosts:
            tl.cue("B06.1", "stop", 1.0, (lambda g: (lambda k: g.set_opacity(0.3 * (1 - k))))(g))

        # the whole orbit in the tall frame (the Moon never leaves it), the Sun's room above
        SIDE = aim9(np.array([3.0, -31.0, -3.0]), np.array([0.0, 0.0, 2.5]), 0.34)
        tl.cue("B06.1", 0.0, 2.8, C.move(*SIDE), rate=smooth)
        # the wider view puts the low part of the orbit outside the key spot's cone (a black Moon): open it
        tl.cue("B06.1", 0.0, 2.2, lambda k: setattr(w.key, "angle", (14 + 26 * k) * np.pi / 180), rate=smooth)

        # 'and the Sun': the Sun, far behind at the upper left, swells into a red giant (no blast) and holds
        eye_s, tgt_s, zoom_s = SIDE
        fwd = W.unit(tgt_s - eye_s)
        right = W.unit(np.cross(fwd, [0.0, 0.0, 1.0]))
        up = np.cross(right, fwd)
        depth = 90.0
        wid = 8.0 / zoom_s * depth / 9.0  # frame width at the Sun's depth
        sun_c = eye_s + fwd * depth + right * (-0.27 * wid) + up * (0.25 * wid * 16 / 9)
        view = W.unit(eye_s - sun_c)
        sun = Swap(self)
        tex = {}

        def sun_fn(k):
            if bw:
                return
            r = wid * (0.055 + 0.39 * k)
            q = round(k * 48) / 48
            if q not in tex:  # kept alive: the feeder drops textures that are rebuilt every frame
                tex[q] = sun_texture(q, 1024)
            sun.set(NP.sprite(sun_c, 2 * r * EXTENT, tex[q], view))
            w.key.color = m.ManimColor.from_rgb((1.0, 0.957 - 0.30 * k, 0.886 - 0.50 * k))
            w.key.intensity = S["sun_i"] * 40 ** 2 * (1 + 0.4 * k)

        tl.cue("B06.1", "drifting", 0.0, lambda _k: sun_fn(0.0))
        tl.cue("B06.1", "and", 1.9, sun_fn, rate=smooth)  # early, so the giant holds before the cut (user)
        tl.beat("B06.1", hold=0.2)

        # ── B06.2 ──────────────────────────────────────────────────────────────────────────
        # 'But until then': cut to the night beach, low at the water line
        tl.cue("B06.2", "But", 0.5, lean(C), rate=ease_in, dt=-0.25)
        LOW = (np.array([0.2, -2.0, 0.32]), np.array([0.2, 7.9, 0.85]), 0.95)
        def to_beach(_k):
            atmo.tick = lambda: None  # its updater still runs once this frame and would re-add the sprite
            atmo.off()
            self.remove(*w.parts, *ghosts)
            for sw in (env, spiral, sun):
                sw.set(None)
            b = Beach(self, moon_dist=W.B["moon_dist"] * 0.9)  # the Moon a touch nearer; it eases back at the end
            b.breakers.append(0.3)
            b.surges.append((2.55, 0.07, 0.6))  # 'come in on a beach'
            bw["b"] = b
            C.apply(LOW[0], LOW[1], LOW[2] * 0.92)

        tl.cue("B06.2", "But", 0.0, to_beach, dt=0.26)
        tl.cue("B06.2", "But", 1.4, settle(C, LOW, 0.92), rate=ease_out, dt=0.27)

        # 'remember': crane slowly up to frame 0's camera
        F0 = (BEACH_EYE0, BEACH_TGT0, 1.0)
        tl.cue("B06.2", "remember", 2.9, C.move(*F0), rate=smooth, dt=-0.2)

        # [slowly pushing the Moon away]: the Moon eases back to frame 0's distance
        def ease_back(k):
            b = bw["b"]
            d0, d1 = W.B["moon_dist"] * 0.9, W.B["moon_dist"]
            b.moon.move_to(b.d * (d0 + (d1 - d0) * k))

        tl.cue("B06.2", "slowly", 1.3, ease_back, rate=smooth)
        tl.beat("B06.2", hold=0.6)
        self.save_state(**C.state())
