"""Motion preview (Gate C, step 2): the hook, B01.1 + B01.2 (~13 s; the guess needs both beats).

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render videos/moon-leaving/board/motion.py MotionPreview -o videos/moon-leaving/build/motion_preview.mp4
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/moon-leaving/board/motion.py

B01.1: frame 0 on the beach, waves running, slow push-in; the Moon holds still ('stuck').
B01.2: [drifting away] the Moon moves back (not scaled) and its glitter dims, a mint push nudges it;
       [The Sun] tilt up off the beach, down onto a wide view of the inner solar system; the Sun swells;
       [the other planets] the Sun settles, Jupiter, Mars, Venus, Mercury pulse in turn;
       [or something right here on Earth] push partway in to Earth and the Moon; hold for the guess.
       (User 2026-11-29: no orbit rings, no gold pull lines here; they looked ugly.)
"""

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import numpy as np

import world as W  # noqa: E402  (before configure: it imports look)
import kit.short as ks
from kit import three

ks.configure(__file__, os.environ.get("VID_PROFILE", "final"))

import manimgx as m  # noqa: E402

BEATS = ["B01.1", "B01.2"]
DEG = np.pi / 180
NP = W.NP


def smooth(t):
    return t * t * (3 - 2 * t)


class Cam:
    """Camera as eye/target/zoom, moved by interpolation (the look-at point is pinned)."""

    def __init__(self, scene, eye, target, zoom):
        self.s = scene
        self.tgt = np.asarray(target, float).copy()
        self.pose = (np.asarray(eye, float), np.asarray(target, float), float(zoom))
        self.apply(*self.pose)
        three.pin_to_screen(scene, lambda: self.tgt, (0.0, 0.0))

    def apply(self, eye, target, zoom):
        d = eye - target
        fd = float(np.linalg.norm(d)); d = d / fd
        cam = self.s.camera
        cam.phi_tracker.set_value(float(np.arccos(np.clip(d[2], -1, 1))))
        th = float(np.arctan2(d[1], d[0]))
        cur = cam.theta_tracker.get_value()
        cam.theta_tracker.set_value(th + 2 * np.pi * round((cur - th) / (2 * np.pi)))
        cam.zoom_tracker.set_value(zoom)
        cam.focal_distance_tracker.set_value(fd)
        self.tgt[:] = target
        self.cur = (np.asarray(eye, float).copy(), np.asarray(target, float).copy(), float(zoom))

    def to(self, eye, target, zoom, rate=smooth, run_time=None, at_half=None):
        start = {}
        dummy = m.Dot().set_opacity(0)
        end = (np.asarray(eye, float), np.asarray(target, float), float(zoom))
        fired = {}

        def f(_, a):
            if not start:
                start["p"] = self.cur  # wherever the camera really is (moves may overlap)
            e0, t0, z0 = start["p"]
            k = rate(a)
            # look-direction interpolated on the sphere so a whip-pan turns, not slides
            self.apply(e0 + (end[0] - e0) * k, t0 + (end[1] - t0) * k, z0 + (end[2] - z0) * k)
            if at_half and a >= 0.5 and not fired:
                fired["x"] = True
                at_half()
            if a >= 1:
                self.pose = end

        kw = {"run_time": run_time} if run_time else {}
        return m.UpdateFromAlphaFunc(dummy, f, **kw)


def sun_glow_texture(n=512):
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r = np.hypot(x, y)
    a = np.clip(1 - r, 0, 1) ** 2.2 + 0.9 * np.exp(-(r / 0.16) ** 2)
    c = np.stack([np.ones_like(r), 0.93 + 0 * r, 0.80 + 0 * r, np.clip(a, 0, 1)], -1)
    o = (c * 255).astype(np.uint8)
    o.setflags(write=False)
    return o


def planet(center, r, kind, sun=(0.0, 0.0, 0.0)):
    """A self-lit planet (lambert toward the Sun baked in: one predictable look at any distance)."""
    D, UV, F = NP.sphere_grid(48, 96)
    n = W._noise3(D[:, 0], D[:, 1], D[:, 2], 0.4, 5)
    if kind == "mars":
        c = np.array([0.78, 0.38, 0.20]) * (0.82 + 0.18 * n[:, None])
    elif kind == "mercury":
        c = np.array([0.62, 0.58, 0.55]) * (0.75 + 0.25 * n[:, None])
    elif kind == "venus":
        c = np.array([0.95, 0.84, 0.60]) * (0.9 + 0.1 * n[:, None])
    else:
        z = D[:, 2]
        band = 0.5 + 0.5 * np.sin(z * 13 + 0.25 * W._noise3(D[:, 0], D[:, 1], z, 0.2, 9))
        c = np.array([0.90, 0.82, 0.68]) * (1 - 0.6 * band[:, None]) + np.array([0.62, 0.36, 0.20]) * 0.6 * band[:, None]
        spot = np.exp(-(((D[:, 2] + 0.35) / 0.08) ** 2 + ((D[:, 0] + 0.2) / 0.16) ** 2 + ((D[:, 1] + 0.9) / 0.4) ** 2))
        c = c * (1 - spot[:, None]) + np.array([0.75, 0.30, 0.18]) * spot[:, None]
    lam = np.clip(D @ W.unit(np.asarray(sun) - np.asarray(center)), 0, 1) ** 0.8 * 0.95 + 0.06
    c = c * lam[:, None] * 1.35
    return NP.mesh(np.asarray(center) + D * r, F, colors=np.concatenate([np.clip(c, 0, 1), np.ones((len(D), 1))], 1),
                   lit=False)


def sun_core(r):
    D, UV, F = NP.sphere_grid(48, 96)
    n = W._noise3(D[:, 0], D[:, 1], D[:, 2], 0.25, 7)
    mu = np.clip(D @ W.unit(OVER[0]), 0, 1)
    c = np.array([1.0, 0.95, 0.80]) * ((0.97 + 0.03 * n) * (0.80 + 0.20 * mu ** 0.5))[:, None]
    return NP.mesh(D * r, F, colors=np.concatenate([np.clip(c, 0, 1), np.ones((len(D), 1))], 1), lit=False)


def ring(radius, center=(0.0, 0.0, 0.0), r=0.014, opacity=0.35):
    a = np.linspace(0, 2 * np.pi, 361)
    pts = np.asarray(center) + np.stack([radius * np.cos(a), radius * np.sin(a), 0 * a], 1)
    V, F, U = NP.tube_blocks(pts, lambda t: r + 0 * t, 8, radius * 0.02)
    return NP.mesh(V, F, colors=np.r_[W.rgb(W.LOOK.q("path")), opacity], lit=False)


# ── the solar system (stylised: sizes ~30x, distances squashed; ecliptic = z 0, Sun at the origin) ──
ORB = {"mercury": (3.0, 160.0, 0.15), "venus": (4.6, 30.0, 0.28), "earth": (7.0, 0.0, 0.42),
       "mars": (9.6, 72.0, 0.24), "jup": (14.0, 52.0, 1.05)}  # placed so each shows its lit side  # radius, angle (deg), body radius


def orb_pos(name):
    rr, a, _ = ORB[name]
    return rr * np.array([np.cos(np.radians(a)), np.sin(np.radians(a)), 0.0])


EARTH = orb_pos("earth")
MOON_S = EARTH + 1.2 * W.unit(np.array([0.95, 0.12, 0.0])) + np.array([0, 0, 0.15])  # screen up-right of Earth
OVER = (np.array([-6.2, -15.3, 23.0]), np.array([3.5, 1.5, 0.0]), 0.6)  # the overview (from the Sun's side of Earth)
NEAR = (EARTH + np.array([-2.3, -3.0, 2.0]), EARTH + np.array([0.65, 0.2, 0.1]), 2.2)  # toward Earth, not all the way


def solar(scene):
    """Builds the system; returns the movable parts."""
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure, cam.bloom, cam.ambient_occlusion = W.S["exposure"], W.S["bloom"], W.S["ssao"]
    sun_l = m.PointLight(np.array([0.0, 0.0, 0.0]), color=W.S["sun_color"], intensity=W.S["sun_i"] * 49, radius=400,
                         shadows=False)
    scene.add(m.EnvironmentLight(intensity=0.05), sun_l, NP.star_dome(220))
    core = sun_core(1.15)
    view = W.unit(OVER[0])
    glow = NP.sprite(view * 1.3, 11.0, sun_glow_texture(), view)
    corona = NP.sprite(view * 1.25, 3.4, sun_glow_texture(), view, opacity=0.9)
    sun = m.Group(glow, core, corona)
    rings = m.Group(*[ring(ORB[k][0]) for k in ORB])
    bodies = {k: planet(orb_pos(k), ORB[k][2], k) for k in ("mercury", "venus", "mars", "jup")}
    earth = W.earth_body(R=ORB["earth"][2], spin=-60).shift(EARTH)
    moon = NP.moon(radius=0.12, center=MOON_S, relief=3.0, n=(64, 128), face=W.unit(-MOON_S))
    mring = ring(1.2, EARTH, r=0.006, opacity=0.4)
    scene.add(sun, *bodies.values(), earth, moon)  # no orbit rings, no pull lines (user: both looked ugly)

    def gold(src, frac):
        dist = np.linalg.norm(src - OVER[0])
        return W.glow_line(src, src + (MOON_S - src) * frac, W.LOOK.q("pull"), r=0.0015 * dist)

    lines = {"sun": gold(core.get_center() + W.unit(MOON_S) * 1.2, 0.8),
             **{k: gold(orb_pos(k) + W.unit(MOON_S - orb_pos(k)) * ORB[k][2] * 1.3, 0.7) for k in ("mars", "jup", "venus")},
             "earth": gold(EARTH + W.unit(MOON_S - EARTH) * 0.46, 0.75)}
    return {"sun": sun, "bodies": bodies, "lines": lines, "earth": earth, "moon": moon}


class SolarStill(ks.Short3D):
    """Framing check: OVER (or NEAR with SOLAR_POSE=near)."""

    def construct(self):
        P = solar(self)
        pose = NEAR if os.environ.get("SOLAR_POSE") == "near" else OVER
        C = Cam(self, *pose)
        if os.environ.get("SOLAR_POSE") == "grow":
            P["sun"].scale(1.4, about_point=np.zeros(3))
        self.wait(0.1)


class MotionPreview(ks.Short3D):
    def construct(self):
        B = W.B
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = B["exposure"], B["bloom"], B["ssao"]
        eye0 = np.array([0.0, -3.4, 0.6])
        d = W.unit(B["moon_dir"])
        # ── beach world ──
        key = m.SpotLight(eye0 + d * 120, toward=eye0 + np.array([0, 4, 0]), color=B["key"],
                          intensity=B["key_i"] * 120 ** 2, radius=2000, angle=35 * DEG, softness=0.4)
        amb = m.AmbientLight(color=B["fill"], intensity=B["env"])
        moon, mc = W.beach_moon()
        dummy = m.Dot().set_opacity(0)
        beach = [NP.sky_dome(450, gain=0.5), W.headland(), W.sand(), W.wet_sheen(), W.pebbles(eye0), moon]
        t0 = self.time
        def sea_now():
            tt = self.time - t0
            brk = -14.0 + 11.0 * max(0.0, tt - 0.2)  # the white front runs left to right from 0.2 s
            surge = 0.05 * np.exp(-((tt - 2.6) / 0.6) ** 2)  # the swash runs up on 'always', then draws back
            return W.sea(tt, n=(560, 480), surge=surge, breaker=brk if tt < 4.0 else None)

        sea = m.always_redraw(sea_now)
        self.add(key, amb, *beach, sea)
        C = Cam(self, eye0, (0.0, 6.0, 0.95), 1.0)

        # the Moon's path: a faint cyan arc through it (drawn on 'distance', gone once it drifts)
        side = W.unit(np.cross(d, [0, 0, 1.0]))
        ang = np.linspace(-1.1, 1.1, 200)
        arc = np.array([mc * np.cos(a) + side * np.linalg.norm(mc) * np.sin(a) - np.array([0, 0, 1.0]) * np.linalg.norm(mc) * (1 - np.cos(a)) * 0.9 for a in ang])
        V, F, U = NP.tube_blocks(arc, lambda u: 0.9 + 0 * u, 8, 60.0)
        path = NP.mesh(V, F, colors=np.r_[W.rgb(W.LOOK.q("path")), 0.35], lit=False)
        path.set_opacity(0)
        self.add(path)
        dummy0 = m.Dot().set_opacity(0)

        def show_path(_, a):
            path.set_opacity(0.4 * smooth(a))

        # B01.1: a wave breaks along the shore from 0.2 s (time-driven, in the sea), the water runs up
        # the sand on 'always'; the camera pushes in; the path draws on 'distance'
        self.beat("B01.1", m.AnimationGroup(
            C.to((0.0, -2.7, 0.5), (0.0, 6.0, 1.0), 1.22, rate=lambda t: t, run_time=2.8),
            m.Succession(m.Wait(1.9), m.UpdateFromAlphaFunc(dummy0, show_path, run_time=0.6))))

        # ── the guess layout: a wide look at part of the solar system (no orbit rings, no pull lines) ──
        fd = float(np.linalg.norm(OVER[1] - OVER[0]))
        P = {}

        def to_space():
            self.remove(key, amb, *beach, sea, path, push)
            P.update(solar(self))

        # B01.2
        recede = W.unit(mc) * (W.B["moon_dist"] * 0.45)
        push = W.glow_arrow(mc - side * 120 - np.array([0, 0, 14.0]), mc - side * 46 - np.array([0, 0, 4.0]),
                            W.LOOK.q("forward"), r=2.4, head=18.0)

        def drift(_, a):
            k = smooth(a)
            moon.move_to(mc + recede * k)
            key.intensity = B["key_i"] * 120 ** 2 * (1 - 0.75 * k)  # the glitter dims as it draws back
            path.set_opacity(0.4 * (1 - k))

        def nudge(_, a):
            moon.move_to(mc + recede + side * 22 * smooth(a))

        up_b_dir = W.unit(np.array([0.0, 0.25, 1.0]))
        land = OVER

        def tilt_up():
            st = {}

            def f_(_, a):
                k = smooth(a)
                e, t0, z0 = st.setdefault("from", C.cur)
                v0 = W.unit(t0 - e)
                C.apply(e, e + W.unit(v0 * (1 - k) + up_b_dir * k) * 9.0, z0)
                key.intensity = B["key_i"] * 120 ** 2 * 0.25 * (1 - k)

            return m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), f_, run_time=0.6)

        def tilt_down():
            st = {}

            def f_(_, a):
                if not st:
                    st["x"] = True
                    to_space()
                k = smooth(a)
                v1 = W.unit(land[1] - land[0])
                C.apply(land[0], land[0] + W.unit(up_b_dir * (1 - k) + v1 * k) * fd, land[2])
                if a >= 1:
                    C.pose = C.cur

            return m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), f_, run_time=0.35)

        def scaler(get, center, curve, run_time):
            """Scales a body (looked up when the animation runs) along curve(alpha) -> factor."""
            st = {"s": 1.0}

            def f_(_, a):
                mob = get()
                k = curve(a)
                mob.scale(k / st["s"], about_point=np.asarray(center, float))
                st["s"] = k

            return m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), f_, run_time=run_time)

        def pulse(peak, settle=1.0):
            return lambda a: 1 + (peak - 1) * smooth(a / 0.35) if a < 0.35 else \
                settle + (peak - settle) * (1 - smooth((a - 0.35) / 0.65))

        sun_grow = scaler(lambda: P["sun"], np.zeros(3), lambda a: 1 + 0.38 * smooth(a), 0.6)
        sun_back = scaler(lambda: P["sun"], np.zeros(3), lambda a: 1 - (1 - 1 / 1.38) * smooth(a), 0.6)
        pops = [m.Succession(m.Wait(0.18 * i), scaler((lambda k=k: P["bodies"][k]), orb_pos(k), pulse(1.5 if k == "jup" else 2.1), 0.7))
                for i, k in enumerate(("jup", "mars", "venus", "mercury"))]
        anims = [
            m.AnimationGroup(
                m.UpdateFromAlphaFunc(dummy, drift, run_time=2.6),
                C.to((0.0, -3.4, 1.4), np.array([0.0, -3.4, 1.4]) + W.unit(np.array([0.0, 8.7, 0.62])) * 8.7, 1.22, run_time=3.4),  # crane up (same lens), Moon held
                m.Succession(m.Wait(2.75), m.AnimationGroup(m.FadeIn(push, shift=side * 70, run_time=0.45),
                                                             m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), nudge, run_time=0.45)),
                             tilt_up())),
            m.Succession(tilt_down(), sun_grow),  # lands wide, the Sun swells on 'Sun'
            m.AnimationGroup(sun_back, *pops),  # the Sun settles, each planet pulses in turn
            m.AnimationGroup(C.to(*NEAR, run_time=1.5),  # toward Earth and the Moon, not all the way
                             scaler(lambda: P["earth"], EARTH, pulse(1.18), 0.9)),
        ]
        self.beat("B01.2", *anims, hold=0.9)

def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    if cfg:
        from look import LOOK

        beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
        video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK,
                        cfg.get("keywords", []), int(m.config.frame_rate))
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
