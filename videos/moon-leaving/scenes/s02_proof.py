"""S02 · The proof (B02.1–B02.2): mirrors on the Moon, a laser pulse timed there and back
(the console's LED counts the real 2.51 s, from 'Fire' to 'back'), the distance locked to the
millimetre; then the Moon moving away, and the 2 m since 1969.

B02.1  push into the hook's Moon -> its ground: the reflector tilts up to face Earth on
       [left mirrors on the Moon] and its cubes glint; 'Fire': looking up past it to Earth, a green
       pulse comes down, hits (a cube flashes) and goes back; [time how long the light takes to come
       back]: into Earth -> the observatory console, the LED stops at 2.51 as the pulse returns;
       up the beam to space: Earth and the Moon, a cyan distance line locks on [almost to the millimetre].
B02.2  seen from behind Earth the Moon draws away along the line of sight (it only gets smaller),
       a dotted line stretching to it [about as fast as your fingernails grow]; into the Moon ->
       five more prints press in on 'walked'; back to the Moon: it shrinks inside a ring of its old
       size, '2 m' beside it [about two metres away]. (No tape on the ground: user 2026-11-29.)
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import world as W  # noqa: E402
from common import (MOON_S, NP, Q, S, Space, Swap, Timeline, cam_from,  # noqa: E402
                    ease_in, ease_out, glow_texture, smooth, solar,
                    lean, settle)
import ground as G  # noqa: E402
import recede as RC  # noqa: E402

SPACE_PHI = 15.0  # the Moon above Earth in the tall frame
SPACE_TGT = np.array([1.0, 0.0, 1.7])
SPACE_POSE = (SPACE_TGT + np.array([0.0, -30.0, 0.0]), SPACE_TGT, 0.70)
GROUND_POSE = (np.array([-0.95, -1.2, 0.18]), np.array([-0.05, 0.1, 0.42]), 6.0)  # hero_s02 camera, longer lens
TRAIL_MID = (G.PRINTS[0][0] + G.PRINTS[5][0]) / 2 + np.array([0.0, 0.0])
TRAIL_POSE = (np.r_[TRAIL_MID + np.array([-0.1, -2.1]), 1.75], np.r_[TRAIL_MID + np.array([0.0, 0.1]), 0.0], 3.0)



def glide(C, pose_from, pose_to):
    """Cue fn: from a fixed pose to another (eye, target linear; zoom geometric)."""

    def f(k):
        e = pose_from[0] + (pose_to[0] - pose_from[0]) * k
        t = pose_from[1] + (pose_to[1] - pose_from[1]) * k
        C.apply(e, t, pose_from[2] * (pose_to[2] / pose_from[2]) ** k)

    return f


class S02Proof(ks.Short3D):
    def construct(self):
        st = self.load_state("S01Hook")
        tl = Timeline(self)
        P = solar(self)
        C = cam_from(self, st)
        world = {"cur": None}
        eye = lambda: C.cur[0]  # noqa: E731

        # ── B02.1 ──────────────────────────────────────────────────────────────────────────
        # 'First,': into the Moon until its face fills the frame -> its ground, seen from above,
        # then down to the low ground shot of the reflector (flat, not yet facing Earth)
        tl.cue("B02.1", "First", 0.9, lean(C), rate=ease_in, dt=0.31)
        def to_ground(_k):
            for p in P["parts"]:
                self.remove(p)
            world["cur"] = G.MoonGround(self, tilt=8.0)
            C.apply(GROUND_POSE[0], GROUND_POSE[1], GROUND_POSE[2] * 0.92)

        tl.cue("B02.1", "First", 0.0, to_ground, dt=1.21)
        tl.cue("B02.1", "First", 1.0, settle(C, GROUND_POSE, 0.92), rate=ease_out, dt=1.24)
        # a slow creep while 'Because astronauts' is said
        CREEP = (GROUND_POSE[0] + np.array([0.06, 0.05, 0.02]), GROUND_POSE[1], 6.4)
        tl.cue("B02.1", "Because", 2.4, glide(C, GROUND_POSE, CREEP), rate=lambda t: t)

        # [left mirrors on the Moon]: the tray tilts up to face Earth; the cubes glint in a ripple
        tl.cue("B02.1", "left", 0.7, lambda k: world["cur"].set_tilt(8.0 + 17.0 * k))

        def ripple(k):
            g = world["cur"]
            if k >= 1:
                g.set_glint(None)
                return
            front = -0.2 + 1.4 * k

            def a(i, j):
                x = (i + (9 - j)) / 18.0
                return np.exp(-((x - front) / 0.22) ** 2)

            g.set_glint(a)

        tl.cue("B02.1", "mirrors", 0.55, ripple, rate=lambda t: t)

        # shown to us, the tray swivels round to face Earth before the shot (user note)
        tl.cue("B02.1", "Moon", 0.85, lambda k: world["cur"].set_tilt(25.0 + (G.EARTH_TILT - 25.0) * k, G.FACE_EARTH * k),
               rate=smooth, dt=0.05)

        # 'Fire a laser at one,': look up past the reflector to Earth; the pulse comes down from it
        az = np.arctan2(G.EARTH_DIR[1], G.EARTH_DIR[0])
        UP_EYE = np.array([-0.32, -1.3, 0.46])  # high enough to see Earth over the turned tray
        el = 6 * np.pi / 180
        UP_POSE = (UP_EYE, UP_EYE + np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)]) * 1.6, 8.6)
        tl.cue("B02.1", "Fire", 1.5, C.move(*UP_POSE), dt=-0.4)

        src = G.EARTH_C - G.EARTH_DIR * G.EARTH_R
        hit = G.REFL_C + np.array([0, 0, 0.19])  # the top of the face turned to Earth
        trip = 2.51  # the real round trip
        t_fire = tl.when("B02.1", "Fire") + 0.24
        t_back = t_fire + trip
        pulse_m = {"m": None}

        def set_pulse(mob):
            if pulse_m["m"] is not None:
                self.remove(pulse_m["m"])
            pulse_m["m"] = mob
            if mob is not None:
                self.add(mob)

        path_line = {"m": None}

        def beam_path(k):
            if path_line["m"] is None:
                path_line["m"] = W.glow_line(src, hit, Q("laser"), r=0.004, opacity=0.0)
                world["cur"].add(path_line["m"])
            path_line["m"].set_opacity(0.12 * k)

        tl.cue("B02.1", t_fire, 0.3, beam_path)
        tl.cue("B02.1", t_fire, trip / 2, lambda u: set_pulse(G.dash(src, hit, u, 4.0, eye(), k=0.006)), rate=lambda t: t)

        hit_flash = Swap(self)

        def flash(k):
            g = world["cur"]
            a_ = float(np.sin(np.pi * k))
            if 0 < k < 1:
                view = W.unit(eye() - hit)
                hit_flash.set(NP.sprite(hit + view * 0.06 + np.array([0, 0, 0.1]), 0.6,
                                        glow_texture((0.45, 1.0, 0.55)), view, opacity=0.9 * a_))
            else:
                hit_flash.set(None)
            if k >= 1:
                g.set_glint(None)
                return
            v = np.sin(np.pi * k)
            g.set_glint(lambda i, j: v if (i, j) == (4, 4) else 0.25 * v if abs(i - 4) + abs(j - 4) == 1 else 0)

        tl.cue("B02.1", t_fire + trip / 2, 0.35, flash, rate=lambda t: t)
        tl.cue("B02.1", t_fire + trip / 2, 0.45, lambda u: set_pulse(G.dash(hit, src, u, 4.0, eye(), k=0.006) if u < 1 else None),
               rate=lambda t: t)

        # [time how long the light takes to come back]: follow it home: into Earth -> the console;
        # the LED counts from the shot and stops at 2.51 as the pulse comes back down the beam
        t_into = t_fire + trip / 2 + 0.12
        tl.cue("B02.1", t_into - 0.1, 0.55, lean(C), rate=ease_in)
        obs_eye = np.array([-0.15, -1.05, 0.95])  # low, looking past the LED up the beam to the Moon
        OBS_POSE = (obs_eye, obs_eye + W.unit(np.array([0.12, 1.0, 0.0])), 7.5)  # the LED mid-frame

        def to_obs(_k):
            set_pulse(None)
            world["cur"].remove()
            world["cur"] = G.Observatory(self)
            C.apply(OBS_POSE[0], OBS_POSE[1], OBS_POSE[2] * 1.08)

        tl.cue("B02.1", t_into + 0.46, 0.0, to_obs)
        tl.cue("B02.1", t_into + 0.47, t_back - t_into - 0.2, settle(C, OBS_POSE, 1.08), rate=ease_out)

        def count(k):
            obs = world["cur"]
            if isinstance(obs, G.Observatory):
                obs.set_led(trip * k)

        tl.cue("B02.1", t_into + 0.46, t_back - t_into - 0.46, lambda k: count((t_into + 0.46 - t_fire + k * (t_back - t_into - 0.46)) / trip),
               rate=lambda t: t)
        down_a, down_b = G.OBS_MOON - G.OBS_MOON_DIR * 26, G.TELE_MOUTH
        tl.cue("B02.1", t_back - 0.5, 0.5, lambda u: set_pulse(G.dash(down_a, down_b, 0.97 + 0.03 * u, 4.0, eye(), k=0.004)),
               rate=lambda t: t)

        def stop(k):
            set_pulse(None)
            obs = world["cur"]
            if isinstance(obs, G.Observatory):
                obs.set_led(trip)  # (stays at 2.51)

        tl.cue("B02.1", t_back, 0.0, stop)
        fl = {"m": None}

        def mouth_flash(k):  # the pulse is home: a green flash at the telescope's mouth
            if fl["m"] is not None:
                self.remove(fl["m"])
                fl["m"] = None
            a = np.sin(np.pi * k)
            if 0 < k < 1 and isinstance(world["cur"], G.Observatory):
                view = W.unit(eye() - G.TELE_MOUTH)
                fl["m"] = NP.sprite(G.TELE_MOUTH + view * 0.1, 1.4, glow_texture((0.45, 1.0, 0.55)), view, opacity=a)
                self.add(fl["m"])

        tl.cue("B02.1", t_back, 0.25, mouth_flash, rate=lambda t: t)

        # 'and you get the distance': up the beam to space: Earth and the Moon, the beam between
        sp = {}
        tl.cue("B02.1", "and", 0.35, lean(C, 1.08), rate=ease_in)
        mc = W.moon_pos(SPACE_PHI)
        Es = W.unit(mc) * (S["R"] * 1.01)
        Ms = mc - W.unit(mc) * S["moon_r"]

        def to_space(_k):
            world["cur"].remove()
            sp["w"] = Space(self, moon_phi=SPACE_PHI, spin=-30)
            sp["beam"] = W.glow_line(Es, Ms, Q("laser"), r=0.02, opacity=0.5)
            self.add(sp["beam"])
            world["cur"] = sp["w"]
            C.apply(SPACE_POSE[0], SPACE_POSE[1], SPACE_POSE[2] * 1.12)

        tl.cue("B02.1", "and", 0.0, to_space, dt=0.36)
        tl.cue("B02.1", "and", 1.1, settle(C, SPACE_POSE, 1.12), rate=ease_out, dt=0.37)

        # [almost to the millimetre]: a cyan distance line draws beside the beam and locks with ticks
        side = W.unit(np.cross(W.unit(mc), [0, 1.0, 0])) * 0.32  # screen-left of the beam
        dl = {"line": None, "ticks": []}
        u_hat = W.unit(mc)

        def tick(p, L=0.28, r=0.016, op=1.0):
            q = W.unit(np.cross(u_hat, [0, 1.0, 0]))
            return W.glow_line(p - q * L / 2, p + q * L / 2, Q("path"), r=r, opacity=op)

        def dist_line(end_pt, k=1.0):
            if dl["line"] is not None:
                self.remove(dl["line"])
            a = Es + side
            b = a + (end_pt + side - a) * k
            dl["line"] = W.glow_line(a, b, Q("path"), r=0.018)
            self.add(dl["line"])

        tl.cue("B02.1", "almost", 0.55, lambda k: dist_line(Ms, k), rate=smooth)
        def start_tick(_k):
            dl["start"] = tick(Es + side)
            self.add(dl["start"])

        tl.cue("B02.1", "almost", 0.0, start_tick)

        def lock(k):
            if k >= 1 and not dl.get("locked"):
                dl["locked"] = True
                dl["end"] = tick(Ms + side, L=0.36, r=0.02)
                self.add(dl["end"])
            sp["beam"].set_opacity(0.5 * (1 - k))  # the cyan line takes over from the beam

        tl.cue("B02.1", "millimetre", 0.3, lock, dt=0.05)
        # then in along the line to the Moon (low three-quarter), where the steps will be seen
        near_t = mc + u_hat * 0.7
        NEAR_LINE = (near_t + W.unit(np.array([-0.45, -1.0, -0.25])) * 12.0, near_t, 3.1)
        tl.cue("B02.1", "millimetre", 1.8, C.move(*NEAR_LINE), rate=smooth, dt=0.3)
        tl.beat("B02.1", hold=0.15)

        # ── B02.2 ──────────────────────────────────────────────────────────────────────────
        # 'And every year': round behind Earth, so the Moon moving away only gets smaller
        rc = {}
        far = {"s": 1.0}

        def clear_line():
            self.remove(*[x for x in (dl["line"], dl.get("end"), dl.get("start"), sp.get("beam"), *dl["ticks"])
                          if x is not None])

        def start_view(_k):
            clear_line()
            rc["v"] = RC.Recede(self, sp["w"])

        tl.cue("B02.2", "And", 0.0, start_view)
        tl.cue("B02.2", "And", 1.4, C.move(*RC.POSE), rate=smooth)
        tl.cue("B02.2", "And", 0.9, lambda k: rc["v"].set(1.0, upto=k), rate=smooth, dt=0.1)

        def away(to):
            st_ = {}

            def f(k):
                st_.setdefault("a", far["s"])
                far["s"] = st_["a"] + (to - st_["a"]) * k
                rc["v"].set(far["s"])

            return f

        tl.cue("B02.2", "creeps", 0.8, away(1.09), rate=smooth)
        for i in range(5):  # [about as fast as your fingernails grow]: an even, slow rhythm
            tl.cue("B02.2", "about", 0.22, away(1.09 + 0.045 * (i + 1)), rate=ease_out, dt=0.34 * i)

        # 'So since people first walked up there': into the Moon -> the prints pressing in
        tl.cue("B02.2", "So", 0.4, lean(C), rate=ease_in)

        def to_trail(_k):
            rc["v"].remove()
            sp["w"].remove()
            g = G.MoonGround(self, tilt=G.EARTH_TILT)
            g.set_tilt(G.EARTH_TILT, G.FACE_EARTH)
            world["cur"] = g
            C.apply(TRAIL_POSE[0], TRAIL_POSE[1], TRAIL_POSE[2] * 0.92)

        tl.cue("B02.2", "So", 0.0, to_trail, dt=0.41)
        tl.cue("B02.2", "So", 1.2, settle(C, TRAIL_POSE, 0.92), rate=ease_out, dt=0.42)

        # 'walked': five more prints press in, one by one, walking away from the first
        def press(k, i):
            g = world["cur"]
            if isinstance(g, G.MoonGround):
                d = list(g.depths)
                d[i] = k
                g.set_prints(d)

        for i in range(5):
            tl.cue("B02.2", "walked", 0.1, (lambda i: (lambda k: press(k, i)))(i), rate=ease_out, dt=-0.25 + 0.12 * i)

        # [it's moved about two metres away]: down into a print -> back to the Moon where it was
        # then; it draws away along the line of sight, a ring keeping its old size, '2 m' beside it
        tl.cue("B02.2", "it's", 0.3, lean(C), rate=ease_in, dt=-0.3)

        def to_back(_k):
            world["cur"].remove()
            sp["w"] = Space(self, moon_phi=SPACE_PHI, spin=-30)
            world["cur"] = sp["w"]
            rc["v"] = RC.Recede(self, sp["w"])
            far["s"] = 1.0
            rc["v"].set(1.0)
            C.apply(RC.POSE[0], RC.POSE[1], RC.POSE[2] * 1.12)

        tl.cue("B02.2", "it's", 0.0, to_back, dt=0.01)
        tl.cue("B02.2", "it's", 0.9, settle(C, RC.POSE, 1.12), rate=ease_out, dt=0.02)

        def two_m(k):
            far["s"] = 1.0 + (RC.S_END - 1.0) * k
            rc["v"].set(far["s"], ring=min(1.0, k * 5), label=min(1.0, max(0.0, k - 0.3) * 3))

        tl.cue("B02.2", "moved", 1.5, two_m, rate=smooth, dt=0.2)
        tl.beat("B02.2", hold=0.8)
        self.save_state(**C.state())
