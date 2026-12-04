"""S03 · Falling and missing (B03.1-B03.12): space. The pull-back from the Moon to the Earth; a
very tall mountain rises, a cannon rolls onto it and fires three times (seen in silence): short,
farther, and so fast the ball falls all the way round. The circle widens into the Moon's orbit;
the Moon races sideways; the what-if (it stops, falls straight down along magenta dots, crashes,
rewinds); forward-and-down steps make the circle; the whole orbit. Paths are dotted (Gate C r5).
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

from common import (CANNON_S, DEG, MOUNT_H, SUMMIT, Beats, Cam, Driver, Live, P, Prop, Q, S, Space, bump,  # noqa: E402
                    clamp, dot_arrow, fade, full_image, in_quad, io_cubic, last_frame, lerp, letter, letter_alpha,
                    lin, moon_pos, out_back, out_quad, out_quart, pin2d, ramp, rgb, smooth, unit)

R_E, R_MO, R_ORB = S["R"], S["moon_r"], S["moon_dist"]
LAP = 7.5  # video seconds for one circular lap (shared time scale of the shots)
N_LAP = 1400  # throw_path steps per lap


def dsize(zoom):
    """(r, gap) for ~7 px dots ~20 px apart at 1080 wide, at a pin-plane zoom."""
    u = 8.0 / 1080
    return 3.5 * u / zoom, 20 * u / zoom


def at_index(path, t, tf, lap=LAP):
    """Ball on a throw_path at video time t (fired at tf): (point, index float, landed)."""
    k = (t - tf) * N_LAP / lap
    if k <= 0:
        return path[0], 0.0, False
    if k >= len(path) - 1:
        return path[-1], float(len(path) - 1), True
    i = int(k)
    return path[i] + (path[i + 1] - path[i]) * (k - i), k, False


def tangent_cw(a):
    """Clockwise (decreasing angle) unit tangent at orbit angle a (deg) in the x-z plane."""
    r = a * DEG
    return np.array([np.sin(r), 0.0, -np.cos(r)])


def circ(a, r):
    return np.array([np.cos(a * DEG) * r, 0.0, np.sin(a * DEG) * r])


def flash_disc_texture(color="#FF4FD8", size=256):
    yy, xx = (np.mgrid[0:size, 0:size] + 0.5) / size * 2 - 1
    r = np.hypot(xx, yy)
    a = np.clip(np.exp(-(r / 0.35) ** 2) + 0.3 * np.exp(-(r / 0.7) ** 2), 0, 1) * np.clip((1 - r) / 0.1, 0, 1)
    c = rgb(color)
    col = c * (1 - np.exp(-(r / 0.15) ** 2))[..., None] + np.array([1, 1, 1.0]) * np.exp(-(r / 0.15) ** 2)[..., None]
    out = np.ascontiguousarray((np.clip(np.dstack([col, a]), 0, 1) * 255).astype(np.uint8))
    out.flags.writeable = False
    return out


class S03Throw(ks.Short3D):
    def construct(self):
        st = self.load_state("S02Apple")
        tg0 = st["t_global"]
        sp = Space(self, light_angle=22.0)
        ids = [f"B03.{i}" for i in range(1, 13)]
        B = Beats(self, ids)

        def w(b, *words, n=0, end=False):
            for x in words:
                try:
                    return B.w(b, x, n, end)
                except KeyError:
                    pass
            raise KeyError((b, words))

        muzzle0, gdir = sp.muzzle.copy(), sp.gun_dir
        a_muz = np.degrees(np.arctan2(muzzle0[2], muzzle0[0]))
        r3 = float(np.linalg.norm(muzzle0))
        path1 = P.throw_path(0.45, muzzle0)
        path2 = P.throw_path(0.72, muzzle0)

        # ── times ──
        t_falling, t_hit = w("B03.1", "falling"), w("B03.1", "hit")
        t_hold1, b2 = B.t1["B03.1"], B.t0["B03.2"]
        t_cannon, t_mount = w("B03.2", "cannon"), w("B03.2", "mountain")
        t_top = w("B03.2", "top")
        t_f1 = w("B03.3", "fire") + 0.05
        t_ground = w("B03.4", "ground")
        t_f2 = w("B03.5", "faster")
        t_farther = w("B03.6", "farther")
        b7 = B.t0["B03.7"]
        t_f3 = w("B03.7", "fast")
        t_curves = w("B03.8", "curves")
        t_around = w("B03.8", "around")
        b9 = B.t0["B03.9"]
        t_moon = w("B03.9", "moon")
        t_fall9 = w("B03.9", "falling")
        t_racing = w("B03.9", "racing")
        t_km = w("B03.9", "kilometre", "kilometer", "kilometres")
        t_every = w("B03.9", "every")
        t_stop = w("B03.10", "stopped")
        t_straight = w("B03.10", "straight")
        t_crash = w("B03.10", "crash")
        t_h10, b11 = B.t1["B03.10"], B.t0["B03.11"]
        t_never = w("B03.11", "never")
        t_fw = [w("B03.11", "forward", n=i) for i in range(3)]
        t_dn = [w("B03.11", "little"), w("B03.11", "down", n=0), w("B03.11", "down", n=1)]
        t_circle = w("B03.11", "circle")
        t_h11, b12 = B.t1["B03.11"], B.t0["B03.12"]
        t_missing = w("B03.12", "missing")
        t_end = B.end

        # ── the third ball: an exact circle, one lap closing on 'around' ──
        lap3 = t_around - t_f3

        def ball3_angle(t):
            """Orbit angle of ball 3, then its widening onto the Moon (r, a)."""
            w0 = t_moon - 0.8
            om = 360.0 / lap3
            if t < w0:
                return r3, a_muz - om * (t - t_f3)
            u = clamp((t - w0) / 0.8)
            a0 = a_muz - om * (w0 - t_f3)
            return lerp(r3, R_ORB, io_cubic(u)), a0 - om * 0.8 * (u - u * u / 2)

        _, a_meet = ball3_angle(t_moon)
        a_meet = float(a_meet)

        # ── the Moon's angle and radius over the scene ──
        spd = 6.0  # deg/s once racing
        steps = []  # (t_forward, t_down, a_start, a_end)
        a_now = None

        def moon_ar(t):
            """(angle, radius, radial offset toward the Earth) of the Moon at video time t."""
            if t < t_mount + 0.4:  # the swap position; lurch on 'hit', back up in the hold
                back = 0.45 * ramp(t, t_hit, 0.25, in_quad) * (1 - io_cubic(clamp((t - t_hold1 - 0.2) / 0.8)))
                return 68.0, R_ORB - back, 0.0  # (then, off-frame at the summit close-up, it waits at a_meet)
            if t < t_racing:
                return a_meet, R_ORB, 0.0
            a = a_meet - spd * ramp_int(t, t_racing, 0.6, t_stop, 0.3)
            if t < t_stop + 0.3:
                return a, R_ORB, 0.0
            if t < t_h10 + 0.9:  # the what-if: straight down, crash, rewind
                fall = in_quad(clamp((t - (t_straight - 0.1)) / (t_crash + 0.05 - (t_straight - 0.1))))
                rew = io_cubic(clamp((t - (t_h10 + 0.0)) / 0.9))
                depth = (R_ORB - (R_E + R_MO * 0.6)) * fall * (1 - rew)
                return a, R_ORB - depth, depth
            a_go = a
            # moving again, then the steps
            t_go = t_h10 + 0.9
            a = a_go - spd * ramp_int(t, t_go, 0.3, b11 + 2.0, 0.4)
            return a, R_ORB, 0.0

        def ramp_int(t, t0, up, t1, down):
            """Integral of a speed profile that ramps 0->1 over `up` from t0 and 1->0 over `down` from t1."""
            def f(x):
                if x <= t0:
                    return 0.0
                if x < t0 + up:
                    return (x - t0) ** 2 / (2 * up)
                return up / 2 + (x - t0 - up)
            def g(x):
                if x <= t1:
                    return 0.0
                if x < t1 + down:
                    return (x - t1) ** 2 / (2 * down)
                return down / 2 + (x - t1 - down)
            return f(t) - g(t)

        # forward-and-down steps (B03.11): 3 on the words, then smaller and faster in the hold
        a_steps0 = moon_ar(b11 + 2.0 + 0.5)[0]
        seq = [(t_fw[i], t_dn[i], 3.0) for i in range(3)]
        tt = t_h11 - 0.05
        for L in (2.0, 1.4, 1.0, 0.7, 0.5, 0.35, 0.25, 0.18, 0.12):
            dt = max(0.08, 0.5 * L / 2.0)
            seq.append((tt, tt + dt * 0.55, L))
            tt += dt
        a = a_steps0
        for tf_, td_, L in seq:
            p0 = circ(a, R_ORB)
            q = p0 + tangent_cw(a) * L
            a1 = np.degrees(np.arctan2(q[2], q[0]))
            while a1 > a:
                a1 -= 360
            steps.append((tf_, td_, a, a1, L))
            a = a1
        t_steps_end = tt
        a_after = a

        def moon_pos_t(t):
            if t < b11 + 2.0:
                a, r, _ = moon_ar(t)
                return circ(a, r)
            if t < seq[0][0]:
                return circ(a_steps0, R_ORB)
            for (tf_, td_, a0, a1, L) in steps[::-1]:
                if t >= tf_:
                    p0 = circ(a0, R_ORB)
                    q = p0 + tangent_cw(a0) * L
                    kf = io_cubic(clamp((t - tf_) / min(0.45, max(td_ - tf_, 0.06))))
                    if t < td_:
                        return lerp(p0, q, kf)
                    kd = in_quad(clamp((t - td_) / min(0.3, max(0.05, (td_ - tf_)))))
                    return lerp(q, circ(a1, R_ORB), kd)
            return circ(a_steps0, R_ORB)

        # B03.12: glide from a_after round the bottom and the left side to the top (90 + 360 k)
        a_goal = 90.0
        while a_goal > a_after - 150:
            a_goal -= 360

        def moon_final(t):
            if t < t_steps_end + 0.2:
                return moon_pos_t(t)
            t0 = t_steps_end + 0.2
            a_glide0 = a_after - spd * (min(t, t_missing - 0.1) - t0)  # glides on at its speed
            if t < t_missing - 0.1:
                return circ(a_glide0, R_ORB)
            a_g = a_after - spd * (t_missing - 0.1 - t0)
            k = io_cubic(clamp((t - (t_missing - 0.1)) / max(t_end - 0.3 - (t_missing - 0.1), 0.5)))
            return circ(lerp(a_g, a_goal, k), R_ORB)

        # ── camera (pin mode; space is compact) ──
        SWAP = dict(phi=75.0, theta=-150.0, fd=30.0, zoom=9.0 / (2 * R_MO))
        cam = Cam(self, SWAP["phi"], SWAP["theta"], SWAP["zoom"], SWAP["fd"], moon_pos(68.0), np.array([0.0, 0.6]))
        # B03.1 pull back + orbit to the wide, landing on 'falling'
        cam.to(0.1, t_falling - 0.1, io_cubic, phi=80.0, theta=-90.0, zoom=0.68, pin=np.zeros(3),
               scr=np.array([-0.4, -2.6]))
        cam.to(t_falling, t_hold1 + 1.0 - t_falling, lin, zoom=0.72)
        # B03.2 push to the summit (HeroS03Fire), landing on 'mountain'
        fire_pin = SUMMIT + np.array([0.14, 0, 0.08])
        cam.to(b2 + 0.3, t_mount + 0.3 - (b2 + 0.3), io_cubic, phi=87.8, theta=-106.7, zoom=8.0, fd=6.0,
               pin=fire_pin, scr=np.array([0.35, 1.3]))
        # B03.3 hold: pull back with the ball so its landing (and later shot 2's) is in frame
        land2 = path2[-1]
        cam.to(t_f1 + 0.25, 1.3, io_cubic, zoom=3.2, fd=12.0, theta=-98.0,
               pin=lerp(fire_pin, land2, 0.55), scr=np.array([0.0, 0.6]))
        cam.to(t_f1 + 1.6, B.t1["B03.6"] - t_f1, lin, zoom=3.35)
        # B03.7 back to the summit, then on the shot pull back to the whole Earth (HeroS03)
        cam.to(b7, t_f3 - b7, io_cubic, zoom=6.0, fd=6.0, theta=-104.0, pin=fire_pin, scr=np.array([0.0, 1.0]))
        cam.to(t_f3 + 0.3, B.t1["B03.7"] + 0.2 - t_f3, io_cubic, phi=78.7, theta=-90.0, zoom=1.3, fd=30.0,
               pin=np.array([0, 0, 0.25]), scr=np.array([-0.3, 1.0]))
        cam.to(t_curves, t_around - t_curves + 0.2, out_quart, zoom=1.36)
        # B03.9 pull back to the orbit, landing on 'Moon'; slow track
        # frame the Earth and the Moon together (pin = their midpoint), following the Moon
        cam.to(b9, t_moon + 0.2 - b9, io_cubic, phi=80.0, zoom=0.62, pin=lambda t: 0.5 * moon_final(t),
               scr=np.array([-0.2, 0.3]))
        # B03.10 follow the fall, shake on the crash, ease back
        cam.to(t_straight - 0.2, t_crash - t_straight + 0.2, io_cubic, zoom=0.8)
        cam.shake(t_crash + 0.05, 0.06, hz=6, decay=0.35)
        cam.to(t_h10 + 0.2, 1.0, io_cubic, zoom=0.66)
        # B03.11 the step framing: track the Moon
        cam.to(b11, 1.5, io_cubic, zoom=1.2, pin=lambda t: moon_final(t - 0.3), scr=np.array([-1.4, 1.2]))
        cam.to(t_circle - 0.7, 0.8, io_cubic, zoom=0.62, pin=np.zeros(3), scr=np.array([-0.4, -2.3]))
        # B03.12 the whole orbit
        cam.to(b12, 1.5, io_cubic, phi=74.0, zoom=0.36, scr=np.array([-0.3, 0.4]))

        # ── objects ──
        Pm, Pg = sp.P["mountain"], sp.P["gun"]
        ball = P.iron_ball(np.zeros(3), 1.0, n=(32, 64))
        Pb = Prop(ball)
        self.add(ball)
        smoke, flash, dots_now, marks, arrows, whatif, steps_l, orbit, crash = (Live() for _ in range(9))
        self.add(smoke, flash, dots_now, marks, arrows, whatif, steps_l, orbit, crash)
        burst = P.burst_texture()
        crash_tex = flash_disc_texture()
        km = letter("1 km every second", Q("sideways"), 56).move_to(np.array([0.0, 4.5, 0]))
        pin2d(self, km)
        letter_alpha(km, 0.0)
        ov = last_frame("s02_apple")
        swap_img = None
        if ov is not None:
            swap_img = full_image(ov)
            pin2d(self, swap_img)
        fires = [(t_f1, 0.05, 0.16, 14), (t_f2, 0.08, 0.2, 16), (t_f3, 0.12, 0.26, 18)]
        t_sink = t_moon - 0.6
        drv = Driver(self)

        @drv
        def _(t):
            s = cam.apply(t)
            zoom = float(s["zoom"])
            dr, dg = dsize(zoom)
            eye = cam.eye_pos(s)
            sp.live(tg0 + t, cam)
            if swap_img is not None:
                fade(swap_img, 1 - ramp(t, 0.0, 0.5, smooth))
            # Moon
            mp = moon_final(t)
            sp.moon_at(mp)
            # mountain rises (B03.2), sinks at the widening (B03.9)
            rise = out_back(1.3)(clamp((t - (t_top - 0.3)) / 1.2)) if t < t_sink else 1 - smooth(clamp((t - t_sink) / 0.6))
            Pm.pose(off=(0, 0, -0.75 * (1 - rise)))
            # cannon rolls in from -x on 'mountain', recoils on each shot
            roll = out_quart(clamp((t - (t_mount - 0.4)) / 0.8))
            rec = 0.0
            for tf_, amt, _, _ in fires:
                if t >= tf_:
                    x = t - tf_
                    rec += amt * CANNON_S * (min(x / 0.06, 1.0) if x < 0.06 else max(0.0, 1 - out_quad(clamp((x - 0.06) / 0.5))))
            gun_off = -gdir * (0.6 * (1 - roll) + rec) - np.array([0, 0, 0.75 * (1 - rise)])
            Pg.pose(off=gun_off)
            # flash + smoke
            toward = unit(eye - muzzle0)
            fl = []
            sm = []
            for tf_, amt, size, n in fires:
                x = t - tf_
                if 0 <= x < 0.25:
                    fl.append((size * (1 + 0.3 * x / 0.25), 1 - x / 0.25))
                if 0 <= x < 2.2:
                    sm.append((tf_, x, n, size))
            flash.show(tuple((round(a, 3), round(b, 2)) for a, b in fl) or None, lambda: m.Group(*[
                P.sprite(muzzle0 + gdir * 0.03, a, burst, toward, opacity=b) for a, b in fl]))
            smoke.show(tuple((round(x, 2), n) for _, x, n, _ in sm) or None, lambda: m.Group(*[
                P.smoke(muzzle0 + gun_off, gdir, toward, n=n, scale=CANNON_S * (1.6 + size), age=0.15 + 0.85 * clamp(x / 1.8),
                        seed=int(tf_ * 10) % 50).set_opacity(0.85 * (1 - clamp((x - 1.2) / 1.0))) for tf_, x, n, size in sm]))
            # the ball: shot 1, shot 2, shot 3 (circle), widening onto the Moon
            dl = []
            mk = []
            br = 0.0
            bpos = muzzle0
            p1, k1, land1 = at_index(path1, t, t_f1)
            p2, k2, land2_ = at_index(path2, t, t_f2)
            if t >= t_f1:
                dl.append((path1, k1, Q("path"), 1.0 if t < t_f3 else 0.6 * (1 - ramp(t, t_sink, 0.4))))
                if land1:
                    mk.append((path1[-1], 1.0 + 0.8 * bump(t, t_ground, 0.12, 0.3) + 0.6 * bump(t, t_farther, 0.12, 0.3)))
            if t >= t_f2:
                dl.append((path2, k2, Q("path"), 1.0 if t < t_f3 else 0.6 * (1 - ramp(t, t_sink, 0.4))))
                if land2_:
                    mk.append((path2[-1], 1.0 + 1.2 * bump(t, t_farther + 0.4, 0.12, 0.3)))
            if t_f1 <= t < t_f2:
                bpos, br = p1, 0.035
            elif t_f2 <= t < t_f3:
                bpos, br = p2, 0.035
            elif t_f3 <= t < t_moon:
                r_, a_ = ball3_angle(t)
                bpos, br = circ(a_, r_) + np.array([0, -0.1 * (1 - ramp(t, t_around + 0.3, 0.5)), 0]), 0.06
            Pb.pose(off=bpos, S=max(br, 1e-4))
            if br == 0.0:
                Pb.pose(off=(0, 0, -50), S=1e-4)
            keyd = (round(zoom, 2),) + tuple((round(k, 0), round(o, 2)) for _, k, _, o in dl)
            dots_now.show(keyd if dl else None, lambda: m.Group(*[
                P.dotted(pth[: int(k) + 1][:: 1], dr * 0.8, c, dg * 0.8, start=0.06, opacity=o) for pth, k, c, o in dl
                if int(k) >= 2 and o > 0.01]))
            marks.show(tuple(round(f, 2) for _, f in mk) + (round(zoom, 2),) if mk else None, lambda: m.Group(*[
                P.dots([p], dr * 2.0 * f, Q("path")) for p, f in mk]))
            # the circle: ball 3's dots (behind it), closing on 'around', widening to the orbit; the orbit
            # stays as a dim dotted circle once the Moon races (relights on 'circle')
            orb = None
            if t_f3 <= t < t_moon:
                r_, a_ = ball3_angle(t)
                a_s = a_muz
                n = 220
                if t < t_around:
                    aa = np.linspace(a_s, a_, n)
                else:
                    aa = np.linspace(a_ + 360 if t < t_moon - 0.8 else a_ + 360, a_, n)
                orb = (np.stack([np.cos(aa * DEG) * r_, np.full(n, -0.1 * (1 - ramp(t, t_around + 0.3, 0.5))),
                                 np.sin(aa * DEG) * r_], 1), 1.0)
            elif t >= t_moon:
                aa = np.linspace(0, 360, 400)
                o = 1.0 - 0.65 * ramp(t, t_stop, 0.3) + 0.65 * ramp(t, t_h10 + 0.9, 0.3) - 0.65 * ramp(t, t_never, 0.4) \
                    + 0.65 * ramp(t, t_circle - 0.1, 0.6)
                orb = (np.stack([np.cos(aa * DEG) * R_ORB, np.zeros(400), np.sin(aa * DEG) * R_ORB], 1), clamp(o, 0.2, 1))
            if orb is None:
                orbit.show(None, None)
            else:
                pts_o, op = orb
                key = (round(zoom, 2), round(op, 2), tuple(np.round(pts_o[-1], 2)), tuple(np.round(pts_o[0], 2)))
                orbit.show(key, lambda: P.dotted(pts_o, dr, Q("path"), dg, opacity=op))
            # riding arrows: on ball 3 (B03.8) and on the Moon (B03.9 on)
            arr = []
            if t_f3 + 0.8 <= t < t_moon - 0.8:
                r_, a_ = ball3_angle(t)
                k = ramp(t, t_curves - 0.8, 0.3)
                if k > 0:
                    p = circ(a_, r_)
                    arr.append((p, p + tangent_cw(a_) * 0.75 * k, Q("sideways")))
                    arr.append((p, p - unit(p) * 0.4 * k, Q("pull")))
            elif t >= t_moon:
                k_pull = ramp(t, t_fall9 - 0.2, 0.3) * (1 - ramp(t, t_never, 0.3)) + ramp(t, t_steps_end - 0.3, 0.3) * (1 - ramp(t, t_missing + 0.3, 0.5))
                k_side = ramp(t, t_racing, 0.4, out_quart) * (1 - ramp(t, t_stop, 0.3)) * 1.0 + \
                    ramp(t, t_h10 + 0.9, 0.3) * (1 - ramp(t, t_never, 0.3)) + ramp(t, t_steps_end - 0.3, 0.3) * (1 - ramp(t, t_missing + 0.3, 0.5))
                a_m = np.degrees(np.arctan2(mp[2], mp[0]))
                edge = R_MO * 1.15
                if k_pull > 0.01:
                    arr.append((mp - unit(mp) * edge, mp - unit(mp) * (edge + 1.6 * k_pull), Q("pull")))
                if k_side > 0.01 and np.linalg.norm(mp) > R_ORB - 0.05:
                    tg = tangent_cw(a_m)
                    arr.append((mp + tg * edge, mp + tg * (edge + 2.4 * k_side), Q("sideways")))
            arrows.show(tuple(tuple(np.round(b, 2)) for _, b, _ in arr) + (round(zoom, 2),) if arr else None,
                        lambda: m.Group(*[dot_arrow(a, b, c, dr, dg, dr * 6, dr * 2.6) for a, b, c in arr]))
            # '1 km every second'
            letter_alpha(km, ramp(t, t_km, 0.3) * (1 - ramp(t, t_stop, 0.3)))
            # the what-if: magenta dots straight down behind the falling Moon, crash flash
            _, rr, depth = moon_ar(t) if b2 < t < b11 + 2.0 else (0, R_ORB, 0.0)
            if depth > 0.05:
                dirm = unit(mp)
                top = dirm * (R_ORB - R_MO)
                whatif.show((round(depth, 2), round(zoom, 2)), lambda: P.dotted(
                    np.array([top, mp + dirm * R_MO * 1.1]), dr, Q("whatif"), dg) if depth > R_MO * 2.2 else None)
            else:
                whatif.show(None, None)
            kc = clamp((t - t_crash - 0.05) / 0.5)
            if 0 < kc < 1:
                cp = unit(mp) * R_E * 1.01
                crash.show(round(kc, 2), lambda: P.sprite(cp + unit(eye - cp) * 0.3, 0.4 + 2.2 * out_quad(kc), crash_tex,
                                                           unit(eye - cp), opacity=1 - kc))
            else:
                crash.show(None, None)
            self.camera.bloom = 0.04 + 0.08 * bump(t, t_crash + 0.05, 0.05, 0.4) + 0.05 * sum(
                bump(t, tf_, 0.03, 0.2) for tf_, _, _, _ in fires)
            # the steps: mint dotted forward lines, gold dotted drops (stay at 0.6, fade as they shrink)
            sl = []
            for (tf_, td_, a0, a1, L) in steps:
                if t < tf_:
                    break
                p0 = circ(a0, R_ORB)
                q = p0 + tangent_cw(a0) * L
                kf = clamp((t - tf_) / 0.35)
                o = (0.9 if t < td_ + 0.4 else 0.6) * clamp(L / 1.4) * (1 - ramp(t, t_missing - 0.4, 0.5))
                if o <= 0.02:
                    continue
                sl.append((p0, lerp(p0, q, kf), Q("sideways"), o))
                if t >= td_:
                    kd = clamp((t - td_) / 0.2)
                    sl.append((q, lerp(q, circ(a1, R_ORB), kd), Q("pull"), o))
            steps_l.show(tuple((tuple(np.round(b, 2)), round(o, 2)) for _, b, _, o in sl) + (round(zoom, 2),) if sl else None,
                         lambda: m.Group(*[P.dotted(np.array([a, b]), dr, c, dg * 0.8, opacity=o) for a, b, c, o in sl
                                           if np.linalg.norm(b - a) > dg * 0.5]))

        drv.tick(0.0)
        for b in ids:
            B.play(self, b)
        self.save_state(**cam.save(self.time), t_global=tg0 + self.time, moon=[float(v) for v in moon_final(self.time)])
