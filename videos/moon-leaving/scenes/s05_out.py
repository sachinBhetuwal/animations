"""S05 · Why forward means away (B05.1–B05.2): Newton's cannon, then the widening orbit.

B05.1  close behind the Moon with its forward arrow; [send it farther away] a dotted cyan 'path
       ahead' draws from the Moon and bends outward, then fades; 'Picture a cannon': back to
       Earth; [on a really tall mountain] newton-moon's mountain and cannon rise out of the sea;
       'Fire': flash; [goes all the way round the Earth] the ball circles once (dotted trail);
       'Fire it': a bigger flash; [swings out higher] the faster ball's loop bulges out beyond the circle.
B05.2  the mountain sinks; the high view over the orbit; [a tiny nudge forward] mint pulses run
       from the near heap to the Moon, its path kinks outward; [it swings out a little farther]
       laps in fast-forward, each a touch wider (exaggerated), slower as it widens; a fading ghost
       Moon per lap.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import world as W  # noqa: E402
from common import NP, Q, S, Space, Swap, Timeline, cam_from, ease_in, ease_out, smooth, tide, lean, settle  # noqa: E402
from orbit import Atmo, arc_line  # noqa: E402

R, D, LEAD = S["R"], S["moon_dist"], S["lead_deg"]


def aim9(eye, tgt, zoom):
    eye, tgt = np.asarray(eye, float), np.asarray(tgt, float)
    d = float(np.linalg.norm(tgt - eye))
    return eye, eye + (tgt - eye) / d * 9.0, zoom * d / 9.0


def tan_of(phi):
    p = np.radians(phi)
    return np.array([np.cos(p), 0.0, -np.sin(p)])


def dots(pts, r, color, gap, start=0.0, upto=None, opacity=1.0):
    P = NP.dot_points(pts, gap, start, upto)
    if len(P) == 0:
        return m.Group()
    Dd, UV, F = NP.sphere_grid(8, 14)
    V = (P[:, None, :] + Dd[None] * r).reshape(-1, 3)
    FF = (F[None] + (np.arange(len(P)) * len(Dd))[:, None, None]).reshape(-1, 3)
    return NP.mesh(V, FF, colors=np.r_[W.rgb(color), opacity], lit=False)


def arclen(pts):
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


def point_at(pts, s):
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    c = np.r_[0, np.cumsum(seg)]
    return np.array([np.interp(s, c, pts[:, i]) for i in range(3)])


CANNON_TGT = np.array([0.9, 0.0, -1.9])
CANNON_POSE = aim9(CANNON_TGT + W.unit(np.array([0.25, -1.0, 0.35])) * 30, CANNON_TGT, 1.05)  # approved hero_s05
MOUNT_POSE = aim9(np.array([1.6, -2.4, 2.05]), np.array([0.0, 0.0, 2.05]), 3.0)  # low, at summit height
TOP_POSE = aim9(np.array([0.0, -34.0, 2.5]), np.array([0.0, 0.0, 2.5]), 0.62)  # over the orbit (its normal is y)


class S05Out(ks.Short3D):
    def construct(self):
        st = self.load_state("S04Lead")
        tl = Timeline(self)
        phi = {"v": float(st["moon_phi"]), "r": D}
        w = Space(self, moon_phi=phi["v"], water_world=True, spin=10)
        C = cam_from(self, st)
        atmo = Atmo(self, C)
        ax = lambda: W.tide_dir(phi["v"], LEAD)  # noqa: E731
        env = Swap(self, tide(ax()))
        mc0 = W.moon_pos(phi["v"])
        cn, cf = W.crest(ax()), W.crest(ax(), far=True)
        extras = [W.pull(mc0, cn, Q("pull"), r=0.035), W.pull(mc0, cf, Q("pull"), r=0.02, opacity=0.14, head_at=1.0),
                  W.glow_line((0, 0, 0), mc0 - W.unit(mc0) * 0.5, "#FFFFFF", r=0.012, opacity=0.4)]
        t0 = tan_of(phi["v"])
        fwd = W.glow_arrow(mc0 + t0 * 0.5, mc0 + t0 * (0.5 + 1.2 * 1.25), Q("forward"), r=0.035 * 1.25)
        self.add(*extras, fwd)

        # ── B05.1 ──────────────────────────────────────────────────────────────────────────
        # 'But why': close in behind the Moon (chase view), the dark path ahead
        CHASE = aim9(mc0 - t0 * 2.2 + np.array([0, -1.4, 0]) + W.unit(mc0) * 0.5, mc0 + t0 * 1.4, 2.2)
        tl.cue("B05.1", "But", 2.2, C.move(*CHASE), rate=smooth)

        # [send it farther away]: a dotted path ahead draws from the Moon and bends outward
        ahead = Swap(self)
        a_pts = np.array([W.moon_pos(phi["v"] + a, D * (1 + 0.0009 * a ** 1.6)) for a in np.linspace(0, 28, 120)])

        def draw_ahead(k):
            if k >= 1:
                return
            ahead.set(dots(a_pts, 0.05, Q("path"), 0.32, start=0.75, upto=0.75 + (arclen(a_pts) - 0.75) * min(1, k * 1.6),
                           opacity=1 - max(0, (k - 0.7) / 0.3)))

        tl.cue("B05.1", "send", 1.8, draw_ahead, rate=lambda t: t)
        tl.cue("B05.1", "send", 0.0, lambda _k: ahead.set(None), dt=1.82)

        # 'Picture a cannon': back to Earth; the Moon's lines fade
        def fade_extras(k):
            for e in [*extras, fwd]:
                e.set_opacity(max(0.0, 1 - k) * (0.14 if e is extras[1] else 0.4 if e is extras[2] else 1))

        tl.cue("B05.1", "Picture", 0.45, fade_extras, dt=-0.4)
        # a cut, not a swing (swinging from the Moon to Earth passed through empty sky)
        tl.cue("B05.1", "Picture", 0.5, lean(C), rate=ease_in, dt=-0.4)
        tl.cue("B05.1", "Picture", 0.0, lambda _k: C.apply(MOUNT_POSE[0], MOUNT_POSE[1], MOUNT_POSE[2] * 0.9), dt=0.11)
        tl.cue("B05.1", "Picture", 1.6, settle(C, MOUNT_POSE, 0.9), rate=ease_out, dt=0.12)

        # [on a really tall mountain]: the mountain and the cannon rise out of the sea
        H = 0.6
        mountain = NP.mountain(h=H, snow_r=-0.4)
        top = NP.summit(h=H)
        gun, muzzle, bd = NP.cannon(origin=top - [0, 0, 0.004], scale=0.12)
        rig = m.Group(mountain, gun)
        rig.shift(np.array([0, 0, -0.75]))
        self.add(rig)
        rise = {"z": -0.75}

        def rise_fn(k):
            z = -0.75 * (1 - k)
            rig.shift(np.array([0, 0, z - rise["z"]]))
            rise["z"] = z

        tl.cue("B05.1", "on", 1.1, rise_fn, rate=ease_out, nth=1)

        # 'Fire': a muzzle flash; [goes all the way round the Earth]: the ball circles once
        flash = Swap(self)

        def fire(size):
            def f(k):
                if k >= 1:
                    flash.set(None)
                    return
                view = W.unit(C.cur[0] - muzzle)
                flash.set(NP.sprite(muzzle + bd * 0.06 * size + view * 0.02, 0.35 * size, NP.flash_texture(), view,
                                    opacity=float(np.sin(np.pi * k))))

            return f

        tl.cue("B05.1", "Fire", 0.25, fire(1.0), rate=lambda t: t, nth=1)
        tl.cue("B05.1", "Fire", 2.2, C.move(*CANNON_POSE), rate=smooth, nth=1, dt=0.1)
        circle = NP.throw_path(1.0, muzzle, turns=1.0)
        ball, trail = Swap(self), Swap(self)
        Dd, UVb, Fb = NP.sphere_grid(32, 64)

        def fly(path, rr, gap, op):
            L = arclen(path)

            def f(k):
                s = L * k
                p = point_at(path, s)
                ball.set(NP.mesh(p + Dd * 0.07, Fb, colors=[0.2, 0.2, 0.21], material="satin", roughness=0.32,
                                 reflectance=0.7))
                trail.set(dots(path, rr, Q("path"), gap, start=0.15, upto=max(0.16, s - 0.1), opacity=op))

            return f

        tl.cue("B05.1", "goes", 1.3, fly(circle, 0.028, 0.16, 0.8), rate=lambda t: t)
        circle_dots = Swap(self)
        tl.cue("B05.1", "Fire", 0.0, lambda _k: (circle_dots.set(dots(circle, 0.028, Q("path"), 0.16, start=0.15, opacity=0.6)),
                                                 ball.set(None), trail.set(None)), nth=2, dt=-0.05)
        tl.cue("B05.1", "Fire", 0.3, fire(1.5), rate=lambda t: t, nth=2)
        high = NP.throw_path(1.13, muzzle, turns=1.0)
        tl.cue("B05.1", "swings", 1.6, fly(high, 0.034, 0.13, 1.0), rate=lambda t: t, dt=-0.2)
        # widen to keep the higher loop in frame (camera out, never shrink)
        WIDE = (CANNON_POSE[0] + (CANNON_POSE[0] - CANNON_POSE[1]) * 0.0, CANNON_POSE[1], CANNON_POSE[2] * 0.82)
        tl.cue("B05.1", "swings", 1.7, C.move(*WIDE), rate=smooth, dt=-0.2)
        tl.beat("B05.1", hold=0.2)

        # ── B05.2 ──────────────────────────────────────────────────────────────────────────
        # 'So every day': the cannon world goes (mountain sinks, loops fade); the high view of the orbit
        def sink(k):
            z = -0.75 * k
            rig.shift(np.array([0, 0, z - rise["z"]]))
            rise["z"] = z
            for sw in (circle_dots, trail):
                if sw.m is not None:
                    sw.m.set_opacity(0.8 * (1 - k))
            if ball.m is not None:
                ball.m.set_opacity(1 - k)

        tl.cue("B05.2", "So", 0.8, sink, rate=ease_in)
        tl.cue("B05.2", "So", 2.4, C.move(*TOP_POSE), rate=smooth)
        orbit = Swap(self)
        tl.cue("B05.2", "every", 0.6, lambda k: orbit.set(arc_line(D, phi["v"] - 300 * k, phi["v"], Q("path"), r=0.02,
                                                                     opacity=0.4)), nth=1)

        # [a tiny nudge forward]: mint pulses run from the near heap to the Moon; the path kinks out
        pulse = Swap(self)

        def nudge(k):
            j = min(2, int(k * 3))
            u = k * 3 - j
            cnn = W.crest(ax())
            mc = W.moon_pos(phi["v"], phi["r"])
            p = cnn + (mc - cnn) * min(1, u * 1.15)
            pulse.set(NP.mesh(p + Dd * 0.12, Fb, colors=np.r_[W.rgb(Q("forward")), 1.0], lit=False) if u < 0.87 else None)
            phi["r"] = D * (1 + 0.006 * (j + smooth(min(1, max(0, (u - 0.8) / 0.2)))))
            w.set_moon(phi["v"], phi["r"])

        tl.cue("B05.2", "tiny", 1.2, nudge, rate=lambda t: t)

        # [it swings out a little farther]: laps in fast-forward, each wider and slower; ghost Moons
        spiral = Swap(self)
        ghosts = []
        r0 = D * 1.018
        GROW = 0.055  # radius gained per lap (exaggerated)
        laps = 2.6
        # angle as a function of time with Kepler's slowing (omega ~ r^-1.5)
        th = np.linspace(0, 360 * laps, 600)
        rr = r0 * (1 + GROW * th / 360)
        dt_ = (rr / r0) ** 1.5
        tt = np.r_[0, np.cumsum((dt_[1:] + dt_[:-1]) / 2 * np.diff(th))]
        tt /= tt[-1]
        pts_all = np.array([W.moon_pos(phi["v"] + a, r) for a, r in zip(th, rr)])
        start_phi = {"v": None}

        def lap(k):
            if start_phi["v"] is None:
                start_phi["v"] = phi["v"]
            a = float(np.interp(k, tt, th))
            r = r0 * (1 + GROW * a / 360)
            w.set_moon(start_phi["v"] + a, r)
            phi["v"], phi["r"] = start_phi["v"] + a, r
            env.set(tide(ax()))
            n = int(np.searchsorted(th, a))
            if n > 2:
                pts = np.array([W.moon_pos(start_phi["v"] + aa, r0 * (1 + GROW * aa / 360)) for aa in th[:n]])
                V, F, U = NP.tube_blocks(pts, lambda t: 0.022 + 0 * t, 8, 3.0)
                spiral.set(NP.mesh(V, F, colors=np.r_[W.rgb(Q("path")), 0.7], lit=False))
            while len(ghosts) < int(a // 360):
                g = W.space_moon(start_phi["v"] + 360 * (len(ghosts) + 1), r0 * (1 + GROW * (len(ghosts) + 1)))[0]
                ghosts.append(g)
                self.add(g)
            for i, g in enumerate(ghosts):
                g.set_opacity(max(0.0, 0.45 - 0.15 * (len(ghosts) - 1 - i)))

        laps_t = tl.when("B05.2", "it", nth=1)
        tl.cue("B05.2", "it", 2.4, lap, rate=lambda t: t, nth=1, dt=-0.1)
        OUT = (TOP_POSE[0] + np.array([0, -6.0, 0.4]), TOP_POSE[1] + np.array([0, 0, 0.4]), TOP_POSE[2] * 0.95)
        tl.cue("B05.2", "it", 2.4, C.move(*OUT), rate=smooth, nth=1, dt=-0.1)
        tl.beat("B05.2", hold=0.5)
        atmo.off()
        self.save_state(**C.state(), moon_phi=phi["v"], r=phi["r"], ghosts=len(ghosts))
