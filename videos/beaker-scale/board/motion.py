"""Motion preview (Gate C, step 2): the hook, B01.1 and B01.2, in the approved look.
From the workspace root (the voice comes from the approved take's stored cuts; a blocked key makes
sure no Gemini request can be spent):

    GEMINI_API_KEY=blocked PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render \
        videos/beaker-scale/board/motion.py MotionPreview -o videos/beaker-scale/build/motion_preview.mp4

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/beaker-scale/board/motion.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import numpy as np

import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m

import world as W
import retime as R

BEATS = {"B01.1": 0.195, "B01.2": 0.68}  # silence after each, so the beats last as in the take
GLASS = np.array([0.0, 0.0, W.SCALE_TOP])
FINGER = dict(finger_to=(0.3, 0.1, -0.95), palm_to=(0.55, 0.45, -0.7))
SURFACE = W.SCALE_TOP + W.WATER_H


def smooth(a, b, t):
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return k * k * (3 - 2 * k)


def settle(a, b, t):
    """Fast away, slow to arrive: already moving on frame 0."""
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return 1 - (1 - k) ** 2.4


def bump(a, rise, fall, t):
    return smooth(a, a + rise, t) * (1 - smooth(a + rise, a + rise + fall, t))


# camera keys (the approved stills): time, phi, theta, zoom, look
CAMERA = [(0.0, 77, -90, 0.835, (0.0, 0.0, 2.4)),
          (0.95, 77, -89.6, 0.86, (0.0, -0.02, 2.36)),
          (3.4, 75, -82, 1.12, (0.0, -0.6, 2.15)),
          (3.55, 75, -82, 1.125, (0.0, -0.6, 2.15)),
          (5.45, 70, -90, 1.5, (0.0, -1.6, 1.8)),
          (6.63, 69.6, -90, 1.545, (0.0, -1.62, 1.79))]


def view(t):
    for (ta, pa, ha, za, la), (tb, pb, hb, zb, lb) in zip(CAMERA[:-1], CAMERA[1:]):
        if t <= tb or tb == CAMERA[-1][0]:
            k = smooth(ta, tb, t)
            return (pa + (pb - pa) * k, ha + (hb - ha) * k, za + (zb - za) * k,
                    np.array(la) * (1 - k) + np.array(lb) * k)


class MotionPreview(ks.Short3D):
    def construct(self):
        speeches = [self.speech(self.script.beats[b].text, self.script.beats[b].voice(self.base_voice)) for b in BEATS]
        starts = [b["start"] for b in R.NEW[:3]]
        for k, b in enumerate(list(BEATS)):  # hold each beat until the next one starts in the take
            BEATS[b] = max(0.0, starts[k + 1] - starts[k] - speeches[k].duration)
        second = speeches[0].duration + BEATS["B01.1"]

        def word(k, w, base):
            return base + next(x.start for x in speeches[k].words if x.text.strip(".,?!:").lower() == w)

        t_glass, t_scale = word(0, "glass", 0.0), word(0, "kitchen", 0.0)
        t_water, t_number = word(1, "water", second), word(1, "number", second)
        t_still = t_number + 0.32                       # the finger has stopped
        t_hold = second + speeches[1].duration - 0.1    # the question hangs

        t_dip = next(x.end for x in speeches[0].words if x.text.strip(".,?!:").lower() == "finger")

        def height(t):
            """The fingertip above the water, in units (1 = 3 cm): dipped by the end of "finger"."""
            return 1.5 - 2.5 * smooth(-0.2, t_dip, t) + 0.02 * np.sin(t * 3.0) * smooth(t_dip, t_dip + 0.4, t)

        t_in = next(t for t in np.arange(0, 3, 1 / 120) if height(t) <= 0)
        tip1 = GLASS + [0.3, 0.0, W.WATER_H - 1.0]
        V1 = W.hand(tip1, **FINGER)[1]
        full = W.level_with(W.submerged_cm3(V1[np.linalg.norm(V1 - tip1, axis=1) < 4.0], W.SCALE_TOP + W.WATER_H))

        W.use_light("golden")
        lamps = W.setup(self, phi=77, theta=-90, zoom=0.835, look=None)
        room, key = lamps[0], lamps[1]
        room_power, key_power, key_angle = room.intensity, key.intensity, key.angle
        cam = self.camera

        def follow(frame):
            phi, theta, zoom, look = view(R.unwarp(self.time))
            cam.phi_tracker.set_value(phi * m.DEGREES)
            cam.theta_tracker.set_value(theta * m.DEGREES)
            cam.zoom_tracker.set_value(zoom)
            frame.move_to(look)

        follow(cam.frame)
        cam.frame.add_updater(follow)
        self.add(cam.frame)

        dome = W.backdrop()
        table = W.table()
        panes = table[-1]
        scale = W.kitchen_scale("580")
        screen = scale[-1]
        tip0 = GLASS + [0.3, 0.0, W.WATER_H + height(0.0)]
        hand = m.Group(*W.hand(tip0, **FINGER)[0])
        water, glass = W.glass(GLASS, view=-86, tint=0.30)
        self.add(dome, *table, *scale, hand, *water, *glass)
        body = m.Group(*water)

        # the screen's backlight: the same digits, brighter
        start = W.lcd_texture("580")
        lit = W.lcd_texture("---")
        bright = [W.frozen(np.dstack([np.clip(lit[..., :3] * g + 14 * (g - 1) * 4, 0, 255), lit[..., 3]])) for g in (1.0, 1.14, 1.28)]
        shown = [-1]

        # two glints that run round the rim on "glass"
        a = np.linspace(0, np.radians(38), 24)
        rim_z = W.SCALE_TOP + W.G_H + 0.015
        glints = []
        for start in (np.pi * 1.05, np.pi * 0.05):
            path = np.stack([(W.G_R - 0.045) * np.cos(a + start), (W.G_R - 0.045) * np.sin(a + start), np.full_like(a, rim_z)], 1)
            g = m.Group(*W.tube(path, 0.05 * np.sin(np.linspace(0.05, np.pi - 0.05, 24)), "#FFFFFF", n=10, lit=False))
            g.set_opacity(0.0)
            glints.append(g)
        # one ripple ring on the surface under the fingertip, on "water"
        under = np.array([GLASS[0] + 0.3, GLASS[1], SURFACE + 0.012])
        c = np.linspace(0, 2 * np.pi, 120)
        ripple = m.Group(*W.curve(under + np.stack([np.cos(c), np.sin(c), 0 * c], 1), "#FFFFFF", 0.022))
        ripple.set_opacity(0.0)
        self.add(*glints, ripple)

        state = dict(tip=tip0.copy(), panes=0.0, spin=0.0, ripple=1.0, dim=1.0, rise=1.0)

        def tick(_):
            t = self.time
            tip = GLASS + [0.3, 0.0, W.WATER_H + height(t)]
            hand.shift(tip - state["tip"])
            state["tip"] = tip
            rise = 1 + (full - W.WATER_H) / W.WATER_H * float(np.clip(-height(t), 0, 1))
            body.stretch(rise / state["rise"], dim=2, about_point=GLASS)
            state["rise"] = rise
            drift = 0.35 * t
            panes.shift([drift - state["panes"], 0, 0])
            state["panes"] = drift
            # glints
            glow = bump(t_glass - 0.05, 0.25, 0.85, t)
            turn = 3.6 * max(t - t_glass, 0.0)
            for g in glints:
                g.rotate(turn - state["spin"], axis=m.OUT, about_point=GLASS)
                g.set_opacity(0.95 * glow)
            state["spin"] = turn
            # ripple
            age = t - (t_water if t >= t_water else t_in)
            size = 0.12 + 0.95 * settle(0.0, 0.9, age)
            ripple.scale(size / state["ripple"], about_point=under)
            state["ripple"] = size
            ripple.set_opacity(0.8 * smooth(0.0, 0.07, age) * (1 - smooth(0.25, 0.9, age)))
            # the screen: wakes on "kitchen scale", blinks once or twice on "number"
            level = -1                      # before the dip: 580; after it the screen shows dashes
            if t >= t_in:
                level = 0
                if t_scale + 0.28 <= t < t_scale + 0.7:
                    level = 2
                if t_number <= t < t_number + 0.16 or t_number + 0.28 <= t < t_number + 0.44:
                    level = 2
                elif t >= t_hold + 0.2:
                    level = 1
            if level != shown[0]:
                screen.paint = screen.paint.but(texture=start if level < 0 else bright[level])
                shown[0] = level
            # light: breathes, then the room draws in while the question hangs
            hold = smooth(t_hold, t_hold + 0.55, t)
            breathe = 1 + 0.06 * np.sin(2 * np.pi * t / 6.0)
            key.intensity = key_power * breathe * (1 - 0.26 * hold)
            key.angle = key_angle * (1 - 0.2 * hold)
            room.intensity = room_power * (1 - 0.32 * hold)
            dim = 1 - 0.3 * hold
            if abs(dim - state["dim"]) > 1e-3:
                dome.set_opacity(dim)
                state["dim"] = dim

        clock = m.VGroup()
        clock.add_updater(tick)
        tick(clock)
        self.add(clock)
        for beat, hold in BEATS.items():
            self.beat(beat, hold=hold)


def finish():
    """After the render: the caption layer, then the filmstrip."""
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    if cfg:  # the scene rendered without captions: draw them, as `vid captions` does
        from look import LOOK

        beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
        video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK,
                        cfg.get("keywords", []), int(m.config.frame_rate))
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x2",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
