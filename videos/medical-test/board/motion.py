"""Gate C motion preview: the opening (B01.1-B01.3), driven by the approved voice's word times.
    PY=~/.local/share/uv/tools/manimgx/bin/python
    $PY -m manimgx render videos/medical-test/board/motion.py MotionPreview -o videos/medical-test/build/motion_preview.mp4
    PYTHONPATH=. $PY videos/medical-test/board/motion.py
"""

import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import world3d as w3  # sets its own pixel size: import it above configure
import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m
import numpy as np

from kit import three

BEATS = ["B01.1", "B01.2", "B01.3"]
PHONE = (475, 690)
SCREEN_AT = np.array((0.0, (960 - 800) / 135, 0.0))  # the aim point sits at page y 800


def ease(a):
    a = min(max(a, 0.0), 1.0)
    return a * a * (3 - 2 * a)


def out_back(a, s=1.9):
    a = min(max(a, 0.0), 1.0) - 1
    return 1 + (s + 1) * a**3 + s * a**2


def keys(t, table):
    """Eased interpolation through [(time, value), ...]."""
    if t <= table[0][0]:
        return np.array(table[0][1], float)
    for (t0, v0), (t1, v1) in zip(table, table[1:]):
        if t <= t1:
            return np.array(v0, float) + (np.array(v1, float) - np.array(v0, float)) * ease((t - t0) / (t1 - t0))
    return np.array(table[-1][1], float)


# camera: (zoom, aim x, aim y, tilt)
CAM = [(0.0, (1.30, -0.50, 2.35, 34)), (2.7, (1.52, -0.50, 2.70, 27)), (3.15, (1.70, -0.48, 2.75, 25)),
       (3.7, (1.62, -0.48, 1.85, 24)), (5.7, (1.68, -0.48, 1.40, 23)), (6.3, (1.80, -0.48, 0.55, 22)),
       (8.9, (1.98, -0.48, 0.55, 18)), (10.1, (1.04, -0.20, 1.12, 22)), (14.6, (1.09, -0.20, 1.10, 25))]


@lru_cache(maxsize=48)
def screen(stamp, common, accuracy, glow, spin):
    img = w3.screen_image(stamp=stamp, common=common, accuracy=accuracy, glow=glow, spin=spin)
    a = np.ascontiguousarray(np.array(img.convert("RGBA")))
    a.setflags(write=False)
    return a


def state(t):
    q = lambda v, n=24: round(float(v) * n) / n
    stamp = 0.0 if t < 2.95 else q(1 + 0.45 * (1 - ease((t - 2.95) / 0.22)), 48)
    common = q((t - 3.95) / 0.8, 10) if t > 3.95 else 0.0
    accuracy = 0.0 if t < 6.05 else q(out_back((t - 6.05) / 0.4))
    return (stamp, min(common, 1.0), accuracy, q(ease((t - 7.6) / 1.1), 12),
            0.0 if t >= 2.95 else round((t * 0.9 % 1) * 30) / 30)


class MotionPreview(ks.Short3D):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion = 0.82, 0.6
        self.set_camera_orientation(phi=34 * m.DEGREES, theta=-90 * m.DEGREES, zoom=1.3, focal_distance=48)
        self.add(m.EnvironmentLight(intensity=0.72),
                 m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05), w3.table())

        phone = w3.phone(*PHONE, 900, -4)
        face = phone[-1]
        centre = w3.W(*PHONE)
        pose = {"off": np.zeros(3), "rot": 0.0, "screen": None}

        cards = []
        for (label, x, angle, size), land in zip((("99%", 200, -6, 66), ("half", 470, 2, 66),
                                                  ("under 10%", 740, -3, 40)), (11.70, 12.66, 13.16)):
            c = w3.slip([(label, size, 0, w3.INK)], x, 1245, 245, 150, angle)
            c.shift(np.array((40.0, 0.0, 0.0)))  # parked off the table until it is dealt
            cards.append({"mob": c, "land": land, "off": np.array((40.0, 0.0, 0.0))})

        def tick(_):
            t = self.time
            # the phone slides in buzzing, jolts when the result stamps
            arrive = 1 - out_back(t / 0.75 + 0.35, 1.3)
            off = np.array((1.3 * arrive, -2.0 * arrive, 0.0))
            shake = 0.0
            for start, length, amp in ((0.0, 0.34, 1.0), (0.48, 0.34, 0.8), (2.95, 0.30, 1.1), (6.07, 0.2, 0.5)):
                u = (t - start) / length
                if 0 <= u < 1:
                    shake = amp * (1 - u) * np.sin(t * 150)
            off = off + np.array((0.045 * shake, 0.02 * shake, 0.0))
            rot = 0.030 * shake - 0.16 * arrive
            phone.rotate(-pose["rot"], axis=m.OUT, about_point=centre + pose["off"])
            phone.shift(off - pose["off"])
            phone.rotate(rot, axis=m.OUT, about_point=centre + off)
            pose["off"], pose["rot"] = off, rot
            s = state(t)
            if s != pose["screen"]:
                face.paint = face.paint.but(texture=screen(*s))
                pose["screen"] = s
            # the three choices drop onto the table on their words
            for i, c in enumerate(cards):
                u = (t - (c["land"] - 0.30)) / 0.30
                if u < 0:
                    want = np.array((40.0, 0.0, 0.0))
                else:
                    fall = 2.6 * max(0.0, 1 - min(u, 1) ** 2)
                    after = t - c["land"]
                    hop = 0.22 * np.exp(-after * 9) * abs(np.sin(after * 17)) if after > 0 else 0.0
                    # a last wave across all three while the viewer guesses
                    wave = t - 13.75 - 0.14 * i
                    hop += 0.20 * np.sin(np.pi * wave / 0.35) if 0 < wave < 0.35 else 0.0
                    want = np.array((0.0, -0.5 * max(0.0, 1 - u), fall + hop))
                c["mob"].shift(want - c["off"])
                c["off"] = want
            z, x, y, phi = keys(t, CAM)
            cam.zoom_tracker.set_value(z)
            cam.phi_tracker.set_value(phi * m.DEGREES)

        three.pin_to_screen(self, lambda: np.array((*keys(self.time, CAM)[1:3], 0.0)), SCREEN_AT)
        driver = m.Mobject()
        driver.add_updater(tick)
        self.add(phone, *[c["mob"] for c in cards], driver)
        tick(driver)
        self.add_sound(str(HERE.parent / "sound" / "hook_track.wav"))
        for beat in BEATS:
            self.beat(beat, hold=0)
        self.wait(0.5)


def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
    video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK, cfg.get("keywords", []),
                    int(m.config.frame_rate))
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x4",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
