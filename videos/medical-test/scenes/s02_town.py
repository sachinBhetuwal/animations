"""S02, the town (B02.1-B02.3). Starts on the opening's last frame (board/motion.py).
    PY=~/.local/share/uv/tools/manimgx/bin/python
    $PY -m manimgx render videos/medical-test/scenes/s02_town.py S02Town -r 720x1280 --fps 30 -o videos/medical-test/build/s02_town.mp4
    PYTHONPATH=. $PY videos/medical-test/scenes/s02_town.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD / "board"), str(VD), str(VD.parents[1])]

import world3d as w3
import motion as S01  # configures the render profile; its end state is our first frame
import kit.short as ks

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

from kit import three
from lookdev3d import COLS, ROWS, SICK, cell

ease, out_back, keys = S01.ease, S01.out_back, S01.keys
S01_END = 14.52
END_CAM = S01.keys(S01_END, S01.CAM)  # zoom, aim x, aim y, tilt
BASE = (0.93, 0.0, 1.185, 30)  # page coordinates map 1:1 onto the frame
sx, sy = cell(*SICK)
CLOSE = (1.75, (sx - 540) / 135 * 0.8, (960 - sy) / 135 * 0.8 + 0.2, 36)
# camera keys, scene time
CAM = [(0.0, END_CAM), (1.0, BASE), (4.6, (0.96, 0.0, 1.17, 30)), (4.75, (0.96, 0.0, 1.17, 30)),
       (5.45, CLOSE), (6.05, (1.84, CLOSE[1], CLOSE[2], 38)), (6.75, BASE), (12.0, (0.97, 0.0, 1.10, 27))]
T1, T2, T3 = 0.0, 3.195, 6.175  # beat starts


def card_image(lines, w, h, extra=None):
    k = 2
    im = Image.new("RGB", (w * k, h * k), "#FFFFFF")
    d = ImageDraw.Draw(im)
    for text, size, dy, color in lines:
        d.text((w * k / 2, h * k / 2 + dy * k), text, font=w3.font(size * k, "ExtraBold" if size >= 60 else "Bold"),
               fill=color, anchor="mm")
    if extra:
        extra(d, w * k, h * k)
    a = np.ascontiguousarray(np.array(im.convert("RGBA")))
    a.setflags(write=False)
    return a


def sample_extra(done, cross):
    """100 people as dots: `done` turn green one after another, the last one gets a cross."""
    def draw(d, W, H):
        for i in range(100):
            x, y = W / 2 + (i % 10 - 4.5) * 122, 262 + (i // 10) * 122
            if i == 99 and cross > 0:
                r = 50 * cross
                d.ellipse((x - r, y - r, x + r, y + r), fill=w3.AMBER)
                for s in (-1, 1):
                    d.line((x - r * .45, y - s * r * .45, x + r * .45, y + s * r * .45), fill="white", width=15)
            else:
                on = i < done
                d.ellipse((x - 42, y - 42, x + 42, y + 42), fill="#16A58C" if on else "#D5D9E2")
                if on:
                    d.line((x - 19, y + 1, x - 4, y + 17, x + 22, y - 16), fill="white", width=11, joint="curve")
    return draw


class Mover:
    """A mobject placed by absolute offset (and optional scale about a point) each frame."""

    def __init__(self, mob, offset=(0, 0, 0)):
        self.mob, self.off = mob, np.zeros(3)
        self.to(offset)

    def to(self, offset):
        offset = np.asarray(offset, float)
        if np.abs(offset - self.off).max() > 1e-5:
            self.mob.shift(offset - self.off)
            self.off = offset


AWAY = np.array((60.0, 0.0, 0.0))


class S02Town(ks.Short3D):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion = 0.82, 0.6
        z, x, y, phi = CAM[0][1]
        self.set_camera_orientation(phi=phi * m.DEGREES, theta=-90 * m.DEGREES, zoom=z, focal_distance=48)
        self.add(m.EnvironmentLight(intensity=0.72),
                 m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05), w3.table())

        # what the opening left on the table
        phone = w3.phone(*S01.PHONE, 900, -4)
        phone[-1].paint = phone[-1].paint.but(texture=S01.screen(*S01.state(S01_END)))
        old = [Mover(phone)] + [Mover(w3.slip([(t, s, 0, w3.INK)], px, 1245, 245, 150, a))
                                for t, px, a, s in (("99%", 200, -6, 66), ("half", 470, 2, 66), ("under 10%", 740, -3, 40))]
        leave = [(0.05, (3.0, -9.0, 0)), (0.00, (-8.0, -3.0, 0)), (0.07, (0.0, -8.0, 0)), (0.14, (8.0, -3.0, 0))]

        # the town: one mesh per row, so rows can drop in and ripple
        rows = []
        for r in range(ROWS):
            spots = [cell(r, c) for c in range(COLS) if (r, c) != SICK]
            rows.append(Mover(w3.people(spots, 27, w3.BLUE, 8), AWAY))
        base = w3.W(sx, sy)
        plain = Mover(w3.people([(sx, sy)], 27, w3.BLUE, 8), AWAY)
        red_mob = w3.people([(sx, sy)], 56, w3.RED, 24)
        red_mob.scale(27 / 56, about_point=base)
        red = Mover(red_mob, AWAY)
        ring = w3.halo(sx, sy, 34, w3.INK, 6)
        ring_mv = Mover(ring, AWAY)
        grow = {"red": 27 / 56, "ring": 1.0}

        title = w3.slip([("0 people", 60, 0, w3.INK)], 460, 360, 540, 180, -2)
        title_mv = Mover(title, AWAY)
        sample = w3.slip([("", 10, 0, w3.INK)], 466, 935, 760, 840, 1.2, z=0.45)
        sample_mv = Mover(sample, AWAY)
        shown = {"title": None, "sample": None, "size": 1.0}
        home = w3.W(460, 360)

        bar = w3.slab(6.5, 0.22, 0.1, [(0.0, 0.0), (0.0, 0.07)], "#16C5AA", three.material("satin"))
        bar.shift(w3.W(474, 0, 0.55))
        bar_home = np.array((0.0, -w3.W(0, 0)[1], 0.0))
        bar_mv = Mover(bar, AWAY)

        tint = [0.0] * ROWS

        def tick(_):
            t = self.time
            for mv, (delay, to) in zip(old, leave):
                u = ease((t - delay) / 0.75)
                mv.to(AWAY if u >= 1 else np.array(to) * u * u)
            scan = (t - (T3 + 0.40)) / 1.15  # "everybody takes the test"
            scan_y = 505 + 850 * min(max(scan, 0), 1)
            for r, mv in enumerate(rows):
                land = 0.62 + r * 0.050
                u = (t - land + 0.35) / 0.35
                if u < 0:
                    mv.to(AWAY)
                    continue
                hop = 0.7 * max(0.0, 1 - min(u, 1) ** 2)
                after = t - land
                if after > 0:
                    hop += 0.10 * np.exp(-after * 9) * abs(np.sin(after * 18))
                wave = t - (T1 + 2.16) - r * 0.022  # "all feeling fine": a calm ripple
                if 0 < wave < 0.4:
                    hop += 0.34 * np.sin(np.pi * wave / 0.4)
                again = t - (T2 + 0.20) - r * 0.030  # "at 1 in 1,000": they are looked over once more
                if 0 < again < 0.4:
                    hop += 0.30 * np.sin(np.pi * again / 0.4)
                # a teal band of colour travels with both ripples
                lit_ = max(np.sin(np.pi * w_ / 0.5) if 0 < w_ < 0.5 else 0.0 for w_ in (wave, again))
                lit_ = round(float(lit_) * 6) / 6
                if lit_ != tint[r]:
                    mix = np.array((77, 127, 181)) + (np.array((46, 214, 188)) - (77, 127, 181)) * lit_
                    mv.mob.set_fill("#%02X%02X%02X" % tuple(int(v) for v in mix))
                    tint[r] = lit_
                if 0 < scan < 1:
                    hop += 0.22 * np.exp(-((cell(r, 0)[1] - scan_y) / 30) ** 2)
                mv.to((0, 0, hop))
                if r == SICK[0]:
                    sick_hop = hop
            # the one who has it
            one = T2 + 1.56
            land = 0.62 + SICK[0] * 0.050
            if t < one:
                u = (t - land + 0.35) / 0.35
                z_ = 0.7 * max(0.0, 1 - min(max(u, 0), 1) ** 2)
                wave = t - (T1 + 2.16) - SICK[0] * 0.022
                z_ += 0.24 * np.sin(np.pi * wave / 0.4) if 0 < wave < 0.4 else 0.0
                plain.to(AWAY if u < 0 else (0, 0, z_))
            else:
                plain.to(AWAY)
                a = (t - one) / 0.45
                k = 27 / 56 + (1 - 27 / 56) * out_back(a, 2.6)
                red.to((0, 0, 0))
                red.mob.scale(k / grow["red"], about_point=base)
                grow["red"] = k
                ra = (t - one - 0.12) / 0.4
                if ra > 0:
                    ring_mv.to((0, 0, 0))
                    rk = 1 + 1.4 * (1 - ease(ra))
                    ring.scale(rk / grow["ring"], about_point=base)
                    grow["ring"] = rk
            # the card that counts them
            u = ease((t - 0.55) / 0.4)
            tap = max(0.0, 1 - abs(t - (T2 + 0.55)) / 0.18)
            # it keeps its size and place on screen while the camera pushes in
            zoom, ax, ay, _tilt = keys(t, CAM)
            k = 1 / max(zoom, 1.0)
            near = ease((zoom - 1.05) / 0.4)
            aim = np.array((ax - BASE[1], ay - BASE[2], 0.0)) * near
            follow = aim + (home - np.array((BASE[1], BASE[2], 0.0))) * (k - 1) * near
            size = 1 + (k - 1) * near
            if t >= 0.55:
                title_mv.to(follow + np.array((0, 2.2 * (1 - u), 0.22 * tap + 0.45 * near)))  # clear of the heads
                title.scale(size / shown["size"], about_point=home + title_mv.off)
                shown["size"] = size
            count = int(round(1000 * ease((t - 0.75) / 1.15) / 10) * 10)
            named = t >= one + 0.15
            wrong = t >= T3 + 5.35
            key = (count, named, wrong)
            if key != shown["title"]:
                if named:
                    second = ("test wrong: 1 in 100", 42, 38, w3.INK) if wrong else ("about 1 has it", 46, 38, w3.RED)
                    lines = [("1,000 people", 60, -34, w3.INK), second]
                else:
                    lines = [(f"{count:,} people", 60, 0, w3.INK)]
                title[1].paint = title[1].paint.but(texture=card_image(lines, 540, 180))
                shown["title"] = key
            # the scanner
            bar_mv.to(AWAY if not 0 < scan < 1 else bar_home + (0, w3.W(0, scan_y)[1], 0))
            # 100 people: 99 right, 1 wrong
            inn, out = T3 + 2.25, T3 + 5.62
            if t < inn:
                sample_mv.to(AWAY)
            else:
                u = out_back((t - inn) / 0.38, 1.3)
                gone = ease((t - out) / 0.13)
                sample_mv.to((12 * gone, -9 * (1 - u), 0))
            done = int(round(99 * ease((t - (T3 + 2.63)) / 1.35)))
            cross = round(out_back((t - (T3 + 4.77)) / 0.35) * 12) / 12 if t > T3 + 4.77 else 0.0
            key = (done, cross)
            if t >= inn - 0.1 and key != shown["sample"]:
                lines = [("the test, on 100 people", 52, -362, w3.INK), (f"{done} right", 66, 350, "#0E8A74")]
                if cross > 0:
                    lines = [lines[0], ("99 right    1 wrong", 62, 350, w3.INK)]
                sample[1].paint = sample[1].paint.but(texture=card_image(lines, 760, 840, sample_extra(done, cross)))
                shown["sample"] = key
            z, x, y, phi = keys(t, CAM)
            cam.zoom_tracker.set_value(z)
            cam.phi_tracker.set_value(phi * m.DEGREES)

        three.pin_to_screen(self, lambda: np.array((*keys(self.time, CAM)[1:3], 0.0)), S01.SCREEN_AT)
        driver = m.Mobject()
        driver.add_updater(tick)
        self.add(*[o.mob for o in old], *[r.mob for r in rows], plain.mob, red.mob, ring, title, sample, bar, driver)
        tick(driver)
        self.add_sound(str(VD / "sound" / "s02_track.wav"))
        for beat in ("B02.1", "B02.2", "B02.3"):
            self.beat(beat, hold=0)


def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    build = VD / "build"
    cfg = settings(VD)
    beats = json.loads((build / "beats" / "S02Town.json").read_text())
    video = overlay(build / "s02_town.mp4", build / "s02_town_captioned.mp4", beats, LOOK, cfg.get("keywords", []),
                    int(m.config.frame_rate))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    "-frames:v", "1", str(build / "s02_strip.png")], check=True)
    print(video)


if __name__ == "__main__":
    finish()
