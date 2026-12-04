"""S03, the false alarms (B03.1-B03.3). Starts on the town's last frame (s02_town.py).
    PY=~/.local/share/uv/tools/manimgx/bin/python
    $PY -m manimgx render videos/medical-test/scenes/s03_alarms.py S03Alarms -r 720x1280 --fps 30 -o videos/medical-test/build/s03_alarms.mp4
    PYTHONPATH=. $PY videos/medical-test/scenes/s03_alarms.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(HERE), str(VD / "board"), str(VD), str(VD.parents[1])]

import world3d as w3
import motion as S01
import s02_town as S02
import kit.short as ks

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

from kit import three
from lookdev3d import COLS, FALSE, ROWS, SICK, cell

ease, out_back, keys = S01.ease, S01.out_back, S01.keys
Mover, AWAY, BASE = S02.Mover, S02.AWAY, S02.BASE
sx, sy = cell(*SICK)
T1, T2, T3 = 0.0, 2.46, 8.28  # beat starts
START = S01.keys(11.94, S02.CAM)
CLOSE = (1.7, (sx - 540) / 135 * 0.8, (960 - sy) / 135 * 0.8 + 0.2, 36)
# a block of exactly 100 healthy people (rows 2-11, columns 12-21) with one false alarm in it
bx, by = 62 + 20.6 * 17, 520 + 33 * 7
BLOCK = (1.6, (bx - 540) / 135 * 0.8, (960 - by) / 135 * 0.8 + 0.2, 34)
CAM = [(0.0, START), (0.25, START), (1.0, CLOSE), (T2 + 0.05, (1.76, CLOSE[1], CLOSE[2], 38)),
       (T2 + 0.9, BASE), (T2 + 3.6, (1.0, 0.0, 1.16, 34)),
       (T2 + 4.45, BLOCK), (T3 + 0.05, (1.68, BLOCK[1], BLOCK[2], 36)), (T3 + 0.75, (0.93, 0.0, 1.17, 28)),
       (11.3, (0.98, 0.0, 1.10, 33))]
# the first shows inside the block of 100; the other nine follow
POPS = [T2 + 4.85] + [T3 + 0.58 + 0.20 * k for k in range(9)]
ORDER = [2, 8, 1, 6, 9, 0, 5, 3, 7, 4]  # which false alarm lights k-th: scattered, not in reading order
HEALTHY, PALE = np.array((0x4D, 0x7F, 0xB5), float), np.array((0xA9, 0xBD, 0xD6), float)


def disc(px, py, r, color, z=0.02, opacity=1.0):
    a = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    V = np.vstack([np.c_[r / 135 * np.cos(a), r / 135 * np.sin(a), np.full(48, z)], [0, 0, z]])
    F = np.array([(48, i, (i + 1) % 48) for i in range(48)])
    return m.MeshMobject(V + w3.W(px, py), F, fill_color=color, fill_opacity=opacity)


class Sized:
    """A Mover that can also be scaled about its own foot."""

    def __init__(self, mob, foot):
        self.mv, self.foot, self.k = Mover(mob, AWAY), foot, 1.0

    def show(self, k, z=0.0):
        self.mv.to((0, 0, z))
        k = max(k, 0.02)
        if abs(k - self.k) > 1e-4:
            self.mv.mob.scale(k / self.k, about_point=self.foot + self.mv.off)
            self.k = k

    def hide(self):
        self.mv.to(AWAY)


class S03Alarms(ks.Short3D):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion = 0.82, 0.6
        z, x, y, phi = START
        self.set_camera_orientation(phi=phi * m.DEGREES, theta=-90 * m.DEGREES, zoom=z, focal_distance=48)
        self.add(m.EnvironmentLight(intensity=0.72),
                 m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05), w3.table())

        special = [SICK, *FALSE]
        rows = [Mover(w3.people([cell(r, c) for c in range(COLS) if (r, c) not in special], 27, w3.BLUE, 8))
                for r in range(ROWS)]
        # the ten who will light: plain until their turn
        plain, lit, rings = [], [], []
        for r, c in FALSE:
            p = cell(r, c)
            plain.append(Mover(w3.people([p], 27, w3.BLUE, 8)))
            foot = w3.W(*p)
            lit.append(Sized(w3.people([p], 52, w3.AMBER, 20), foot))
            rings.append(Sized(w3.halo(*p, 24, w3.AMBER, 4), foot))
        foot = w3.W(sx, sy)
        sick = w3.people([(sx, sy)], 56, w3.RED, 24)
        ring = w3.halo(sx, sy, 34, w3.INK, 6)
        glow = Sized(disc(sx, sy, 30, w3.AMBER, 0.006), foot)
        waves = [Sized(w3.halo(sx, sy, 34, w3.AMBER, 7), foot) for _ in range(2)]
        sick_mv = Mover(sick)

        title = w3.slip([("1,000 people", 60, 0, w3.INK)], 460, 360, 540, 180, -2)
        title_mv = Mover(title)
        home = w3.W(460, 360)
        shown = {"title": None, "size": 1.0, "pale": None}

        fw, fh = 214 / 135, 338 / 135
        frame = m.Group(*[w3.slab(w_, h_, 0.035, [(0.0, 0.0), (0.0, 0.06)], w3.INK, three.material("satin"))
                          .shift(np.array((dx, dy, 0.0)))
                          for w_, h_, dx, dy in ((fw, 0.08, 0, fh / 2), (fw, 0.08, 0, -fh / 2),
                                                 (0.08, fh, fw / 2, 0), (0.08, fh, -fw / 2, 0))])
        frame.shift(w3.W(bx, by, 0.3))
        frame_mv = Mover(frame, AWAY)

        def tick(_):
            t = self.time
            # "lights up": the sick person flashes positive
            on = t - (T1 + 0.82)
            if on > 0:
                glow.show(out_back(on / 0.35, 2.4) * (1 + 0.06 * np.sin(on * 7) * np.exp(-on)), 0.0)
            else:
                glow.hide()
            for i, wave in enumerate(waves):
                u = (on - 0.22 * i) / 0.75
                if 0 < u < 1:
                    wave.show(1 + 3.2 * ease(u), 0.45 * (1 - u))
                else:
                    wave.hide()
            jump = t - (T1 + 0.82)
            sick_mv.to((0, 0, 0.55 * np.sin(np.pi * jump / 0.45) if 0 < jump < 0.45 else 0))
            # "look at everyone else": a ripple spreads out from the sick person over the healthy
            ripple = t - (T2 + 0.50)
            for r, mv in enumerate(rows):
                u = ripple - abs(r - SICK[0]) * 0.045
                mv.to((0, 0, 0.30 * np.sin(np.pi * u / 0.45) if 0 < u < 0.45 else 0))
            # "nearly 1,000 healthy people": a second ripple counts them, top to bottom
            counting = t - (T2 + 1.70)
            for r, mv in enumerate(rows):
                u = counting - r * 0.040
                if 0 < u < 0.4:
                    mv.to((0, 0, 0.30 * np.sin(np.pi * u / 0.4)))
            # "1 in 100": a frame drops round a hundred of them
            drop = (t - (T2 + 3.75)) / 0.4
            gone = ease((t - (T3 + 0.30)) / 0.35)
            if drop < 0 or gone >= 1:
                frame_mv.to(AWAY)
            else:
                frame_mv.to((0, 0, 0.8 * max(0.0, 1 - out_back(min(drop, 1), 1.4)) + 3.0 * gone * gone))
            # on "the same scary result" the rest of the town fades back
            pale = round(ease((t - (T3 + 1.45)) / 1.0) * 12) / 12
            if pale != shown["pale"]:
                col = HEALTHY + (PALE - HEALTHY) * pale
                hexa = "#%02X%02X%02X" % tuple(int(v) for v in col)
                for mv in rows:
                    mv.mob.set_fill(hexa)
                shown["pale"] = pale
            # ten of them get the same result, one at a time
            for k, i in enumerate(ORDER):
                since = t - POPS[k]
                r = FALSE[i][0]
                u = ripple - abs(r - SICK[0]) * 0.045
                hop = 0.30 * np.sin(np.pi * u / 0.45) if 0 < u < 0.45 else 0
                if since < 0:
                    plain[i].to((0, 0, hop))
                    lit[i].hide()
                    rings[i].hide()
                else:
                    plain[i].to(AWAY)
                    lit[i].show(27 / 52 + (1 - 27 / 52) * out_back(since / 0.3, 3.0),
                                0.6 * np.sin(np.pi * since / 0.35) if since < 0.35 else 0)
                    rings[i].show(1 + 2.2 * (1 - ease(since / 0.35)))
            count = sum(t >= p for p in POPS) if t >= T3 + 0.55 else 0
            wrong = t >= T2 + 4.85
            others = t >= T2 + 1.91
            if count:
                lines = [(f"{count} healthy", 70, -26, "#D26A00"), ("test positive too", 40, 44, w3.INK)]
            elif wrong:
                lines = [("999 healthy people", 52, -34, w3.INK), ("test wrong: 1 in 100", 42, 38, "#D26A00")]
            elif others:
                n = int(round(999 * ease((t - (T2 + 1.85)) / 1.0)))
                lines = [(f"{n:,} healthy people", 52, 0, w3.INK)]
            else:
                lines = [("1,000 people", 60, -34, w3.INK), ("test wrong: 1 in 100", 42, 38, w3.INK)]
            if lines != shown["title"]:
                title[1].paint = title[1].paint.but(texture=S02.card_image(lines, 540, 180))
                shown["title"] = lines
            # the card keeps its place on screen through the push-in, and taps when it changes
            zoom, ax, ay, _tilt = keys(t, CAM)
            near = ease((zoom - 1.10) / 0.4)
            k_ = 1 / max(zoom, 1.0)
            aim = np.array((ax - BASE[1], ay - BASE[2], 0.0)) * near
            follow = aim + (home - np.array((BASE[1], BASE[2], 0.0))) * (k_ - 1) * near
            size = 1 + (k_ - 1) * near
            tap = sum(max(0.0, 1 - abs(t - at) / 0.16) for at in (T2 + 1.91, T2 + 4.85, *POPS))
            title_mv.to(follow + np.array((0, 0, 0.45 * near + 0.18 * min(tap, 1))))
            title.scale(size / shown["size"], about_point=home + title_mv.off)
            shown["size"] = size
            z, x, y, phi = keys(t, CAM)
            cam.zoom_tracker.set_value(z)
            cam.phi_tracker.set_value(phi * m.DEGREES)

        three.pin_to_screen(self, lambda: np.array((*keys(self.time, CAM)[1:3], 0.0)), S01.SCREEN_AT)
        driver = m.Mobject()
        driver.add_updater(tick)
        self.add(*[r.mob for r in rows], *[p.mob for p in plain], *[s.mv.mob for s in lit],
                 *[s.mv.mob for s in rings], glow.mv.mob, sick, ring, *[s.mv.mob for s in waves], frame, title, driver)
        tick(driver)
        self.add_sound(str(VD / "sound" / "s03_track.wav"))
        for beat in ("B03.1", "B03.2", "B03.3"):
            self.beat(beat, hold=0)


def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    build = VD / "build"
    cfg = settings(VD)
    beats = json.loads((build / "beats" / "S03Alarms.json").read_text())
    video = overlay(build / "s03_alarms.mp4", build / "s03_captioned.mp4", beats, LOOK, cfg.get("keywords", []),
                    int(m.config.frame_rate))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    "-frames:v", "1", str(build / "s03_strip.png")], check=True)
    print(video)


if __name__ == "__main__":
    finish()
