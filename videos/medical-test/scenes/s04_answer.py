"""S04, your chance (B04.1-B04.3). Starts on the false alarms' last frame (s03_alarms.py).
    PY=~/.local/share/uv/tools/manimgx/bin/python
    $PY -m manimgx render videos/medical-test/scenes/s04_answer.py S04Answer -r 720x1280 --fps 30 -o videos/medical-test/build/s04_answer.mp4
    PYTHONPATH=. $PY videos/medical-test/scenes/s04_answer.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(HERE), str(VD / "board"), str(VD), str(VD.parents[1])]

import world3d as w3
import motion as S01
import s02_town as S02
import s03_alarms as S03
import kit.short as ks

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

from kit import three
from lookdev3d import COLS, FALSE, ROWS, SICK, cell

ease, out_back, keys = S01.ease, S01.out_back, S01.keys
Mover, AWAY = S02.Mover, S02.AWAY
T1, T2, T3 = 0.0, 6.3, 10.3  # beat starts
START = S01.keys(11.27, S03.CAM)
SPOTS = [(115 + 142 * k, 620) for k in range(6)] + [(186 + 142 * k, 840) for k in range(5)]
RED_AT = SPOTS[7]
BASE = (1.0, 0.0, 1.17, 30)
CAM = [(0.0, START), (1.7, BASE), (4.45, (1.03, 0.0, 1.17, 31)), (5.25, (1.20, -0.45, 1.18, 34)),
       (6.15, (1.22, -0.45, 1.18, 34)), (6.95, BASE), (9.35, (1.0, 0.0, 1.14, 29)), (9.75, (1.10, -0.35, 0.40, 24)),
       (10.35, (1.10, -0.35, 0.45, 24)), (11.0, BASE), (12.3, (0.95, 0.0, 1.12, 30)), (16.5, (0.98, 0.02, 1.05, 34))]


class Piece:
    """A mobject built at a home foot point; placed by offset and size each frame."""

    def __init__(self, mob, foot, offset=AWAY, size=1.0):
        self.mob, self.foot, self.mv, self.k = mob, np.asarray(foot, float), Mover(mob), 1.0
        self.put(offset, size)

    def put(self, offset, size=1.0):
        self.mv.to(offset)
        size = max(size, 0.02)
        if abs(size - self.k) > 1e-4:
            self.mob.scale(size / self.k, about_point=self.foot + self.mv.off)
            self.k = size

    def hide(self):
        self.mv.to(AWAY)


def mark_image(good):
    im = Image.new("RGBA", (192, 192), "#16A58C" if good else w3.RED)
    d = ImageDraw.Draw(im)
    if good:
        d.line((48, 100, 80, 132, 146, 62), fill="white", width=26, joint="curve")
    else:
        d.line((56, 56, 136, 136), fill="white", width=26)
        d.line((136, 56, 56, 136), fill="white", width=26)
    return im


def strike_image(p, w, h):
    def draw(d, W, H):
        if p > 0:
            x0, y0, x1, y1 = W * 0.14, H * 0.74, W * 0.86, H * 0.26
            d.line((x0, y0, x0 + (x1 - x0) * p, y0 + (y1 - y0) * p), fill=w3.RED, width=22)
    return S02.card_image([("99%", 92, 0, "#9298A3")], w, h, draw)


def choice_image(label, size, right, wrong):
    mix = lambda a, b, t: "#%02X%02X%02X" % tuple(int(x + (y - x) * t) for x, y in zip(a, b))
    ink = mix((22, 27, 38), (178, 182, 192), wrong)
    im = Image.new("RGB", (490, 300), mix((255, 255, 255), (22, 165, 140), right))
    d = ImageDraw.Draw(im)
    d.text((245, 150), label, font=w3.font(size * 2, "ExtraBold" if size >= 60 else "Bold"), anchor="mm",
           fill="#FFFFFF" if right > 0.5 else ink)
    return np.ascontiguousarray(np.array(im.convert("RGBA")))


class S04Answer(ks.Short3D):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion = 0.82, 0.6
        z, x, y, phi = START
        self.set_camera_orientation(phi=phi * m.DEGREES, theta=-90 * m.DEGREES, zoom=z, focal_distance=48)
        self.add(m.EnvironmentLight(intensity=0.72),
                 m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05), w3.table())

        special = [SICK, *FALSE]
        pale = "#%02X%02X%02X" % tuple(int(v) for v in S03.PALE)
        rows = [Mover(w3.people([cell(r, c) for c in range(COLS) if (r, c) not in special], 27, pale, 8))
                for r in range(ROWS)]

        # the eleven: built at their line-up places, worn small in the crowd at first
        crowd = sorted(FALSE)
        others = [i for i in range(11) if i != 7]
        eleven, rings = [], []
        for spot, rc in [*zip((SPOTS[i] for i in others), crowd), (RED_AT, SICK)]:
            sick = rc == SICK
            size = (56 if sick else 52) / 135
            home, here = w3.W(*spot), w3.W(*cell(*rc))
            fig = w3.people([spot], 135, w3.RED if sick else w3.AMBER, 40)
            eleven.append({"p": Piece(fig, home, here - home, size), "from": here - home, "size": size,
                           "spot": spot, "sick": sick})
            if not sick:
                ring = w3.halo(*cell(*rc), 24, w3.AMBER, 4)
                rings.append(Mover(ring))
        foot = w3.W(*RED_AT)
        red = eleven[-1]
        ring = Piece(w3.halo(*RED_AT, 66, w3.INK, 9), foot, red["from"], 34 / 66)
        glow = Mover(S03.disc(*cell(*SICK), 30, w3.AMBER, 0.006))

        title = w3.slip([("10 healthy", 70, 0, w3.INK)], 460, 360, 540, 180, -2)
        title[1].paint = title[1].paint.but(texture=S02.card_image(
            [("10 healthy", 70, -26, "#D26A00"), ("test positive too", 40, 44, w3.INK)], 540, 180))
        title_mv = Mover(title)
        count = w3.slip([("", 10, 0, w3.INK)], 470, 1140, 640, 340, 1.5)
        count_mv = Mover(count, AWAY)
        old = w3.slip([("99%", 92, 0, "#9298A3")], 760, 360, 270, 165, 6)
        old_mv = Mover(old, AWAY)
        choices = []
        for label, px, angle, size in (("99%", 200, -5, 66), ("half", 470, 2, 66), ("under 10%", 740, -3, 40)):
            c = w3.slip([(label, size, 0, w3.INK)], px, 370, 245, 150, angle)
            choices.append({"mob": c, "mv": Mover(c, AWAY), "label": label, "size": size, "state": None, "px": px})

        # the survey: 61 white coats, 47 of whom answered a similar question wrongly
        seats = [(112 + 91 * c, 575 + 106 * r) for r in range(7) for c in range(9)][:61]
        coat_rows = [Mover(w3.people([s for s in seats if s[1] == 575 + 106 * r], 78, "#F7F9FC", 24), AWAY)
                     for r in range(7)]
        wrong = np.zeros(61, bool)
        wrong[np.random.default_rng(14).choice(61, 47, replace=False)] = True
        order = np.random.default_rng(3).permutation(61)
        marks = []
        for i, (px, py) in enumerate(seats):
            at = (px + 30, py + 14)
            mk = w3.face(40 / 135, 40 / 135, 19.9 / 135, mark_image(not wrong[i]), 0.0)
            mk.shift(w3.W(*at, 0.45))
            marks.append(Piece(mk, w3.W(*at, 0.45)))
        # crosses come in a wave, then the few ticks
        when = np.zeros(61)
        crosses = [i for i in order if wrong[i]]
        ticks = [i for i in order if not wrong[i]]
        for k, i in enumerate(crosses):
            when[i] = T3 + 4.10 + 1.25 * k / 46
        for k, i in enumerate(ticks):
            when[i] = T3 + 5.45 + 0.35 * k / 13
        survey = w3.slip([("", 10, 0, w3.INK)], 470, 375, 640, 190, -1.5)
        survey_mv = Mover(survey, AWAY)
        shown = {}

        def card(key, mob, value, image):
            if shown.get(key) != value:
                mob[1].paint = mob[1].paint.but(texture=image())
                shown[key] = value

        def tick(_):
            t = self.time
            # the town drains away and the eleven fly into a line-up
            for r, mv in enumerate(rows):
                u = (t - 0.35 - (ROWS - 1 - r) * 0.022) / 0.95
                if u >= 1:
                    mv.to(AWAY)
                else:
                    mv.to((0, -17.0 * max(u, 0) ** 2.2, 0))
            for mv in rings:
                mv.to((0, 0, 0) if t < 0.35 else AWAY)
            glow.to((0, 0, 0) if t < 0.5 else AWAY)
            leave = ease((t - (T3 + 1.38)) / 0.6)  # everyone makes room for the survey
            counting = t - (T1 + 2.75)
            for k, who in enumerate(eleven):
                start = 0.55 + 0.085 * k
                u = ease((t - start) / 0.95)
                off = who["from"] * (1 - u)
                lift = 0.7 * np.sin(np.pi * u) if 0 < u < 1 else 0.0
                order_ = who["spot"][1] * 10 + who["spot"][0]
                n = sorted(e["spot"][1] * 10 + e["spot"][0] for e in eleven).index(order_)
                c = counting - 0.085 * n  # counted one by one, left to right
                if 0 < c < 0.28:
                    lift += 0.45 * np.sin(np.pi * c / 0.28)
                if who["sick"]:
                    for at, high in ((T1 + 4.61, 0.7), (T1 + 5.25, 0.5), (T1 + 5.72, 0.5)):  # "actually sick"
                        j = t - at
                        if 0 < j < 0.45:
                            lift += high * np.sin(np.pi * j / 0.45)
                else:  # then the other ten answer with one wave, and again on "your chance"
                    for at in (T1 + 5.95, T2 + 0.35):
                        j = t - at - 0.05 * n
                        if 0 < j < 0.35:
                            lift += 0.35 * np.sin(np.pi * j / 0.35)
                away = np.array((-14.0 if who["spot"][1] < 700 else 14.0, 0.0, 0.0)) * leave * leave
                who["lift"] = lift
                who["p"].put(AWAY if leave >= 1 else off + np.array((0, 0, lift)) + away,
                             who["size"] + (1 - who["size"]) * u)
            # the ring stays small and on the red person until "one", then snaps wide
            u = ease((t - 0.55 - 0.085 * 10) / 0.95)
            snap = (t - (T1 + 4.55)) / 0.4
            size = 34 / 66 + (1 - 34 / 66) * u
            if snap > 0:
                size *= 1 + 1.3 * (1 - ease(snap))
            for at in (T1 + 5.25, T1 + 5.72):
                if 0 < t - at < 0.4:
                    size *= 1 + 0.35 * np.sin(np.pi * (t - at) / 0.4)
            away = np.array((14.0, 0.0, 0.0)) * leave * leave
            ring.put(AWAY if leave >= 1 else red["from"] * (1 - u) + away, size)
            title_mv.to(AWAY if t > 1.0 else (0, 9.0 * ease((t - 0.2) / 0.7) ** 2, 0))
            # the count
            inn = T1 + 2.70
            n = int(np.clip((t - (T1 + 2.75)) / 0.085 + 1, 0, 11))
            one, nine = t >= T1 + 4.61, t >= T2 + 3.13
            if t < inn or t >= T3 + 2.0:
                count_mv.to(AWAY)
            else:
                u = out_back((t - inn) / 0.45, 1.4)
                stamp = max(0.0, 1 - abs(t - (T2 + 3.20)) / 0.16)
                count_mv.to((14.0 * leave * leave, -7.0 * (1 - u), 0.7 * stamp))

                def lines():
                    out = [(f"{n} tested positive", 50, -96, w3.INK)]
                    if one:
                        out.append(("1 really has it", 50, -28, w3.RED))
                    if nine:
                        out.append(("about 9%", 106, 78, w3.INK))
                    return S02.card_image(out, 640, 340)

                card("count", count, (n, one, nine), lines)
            # "your chance isn't 99%"
            drop = T2 + 0.62
            if t < drop - 0.3 or t > T3 + 0.55:
                old_mv.to(AWAY)
            else:
                u = min(max((t - drop + 0.3) / 0.3, 0), 1)
                gone = ease((t - T3 - 0.15) / 0.4)
                old_mv.to((6.0 * gone * gone, 0, 0.8 * (1 - u * u)))
                p = round(ease((t - (T2 + 1.12)) / 0.5) * 12) / 12
                card("old", old, p, lambda: strike_image(p, 270, 165))
            # "if you guessed wrong, relax": the three choices come back and one turns out right
            for i, c in enumerate(choices):
                land = T3 + 0.30 + 0.12 * i
                if t < land - 0.3 or leave >= 1:
                    c["mv"].to(AWAY)
                    continue
                u = min(max((t - land + 0.3) / 0.3, 0), 1)
                right = round(ease((t - (T3 + 0.78)) / 0.3) * 8) / 8 if i == 2 else 0.0
                fade = round(ease((t - (T3 + 0.85)) / 0.3) * 8) / 8 if i < 2 else 0.0
                j = t - (T3 + 0.78)
                hop = 0.5 * np.sin(np.pi * j / 0.4) if i == 2 and 0 < j < 0.4 else 0.0
                c["mv"].to((0, 9.0 * leave * leave, 0.8 * (1 - u * u) + hop))
                card(f"choice{i}", c["mob"], (right, fade),
                     lambda c=c, r=right, f=fade: choice_image(c["label"], c["size"], r, f))
            # the survey
            start = T3 + 1.62
            if t < start:
                survey_mv.to(AWAY)
            else:
                u = out_back((t - start) / 0.4, 1.4)
                survey_mv.to((0, 6.0 * (1 - u), 0))
                done = t >= T3 + 5.30
                card("survey", survey, done, lambda: S02.card_image(
                    [("a similar question", 50, -34, w3.INK),
                     ("47 of 61 got it wrong", 46, 40, w3.RED) if done else ("hospital survey, 2014", 40, 40, "#6B7280")],
                    640, 190))
            for r, mv in enumerate(coat_rows):
                land = T3 + 2.15 + 0.17 * r
                u = (t - land + 0.35) / 0.35
                if u < 0:
                    mv.to(AWAY)
                    continue
                hop = 0.6 * max(0.0, 1 - min(u, 1) ** 2)
                after = t - land
                if after > 0:
                    hop += 0.12 * np.exp(-after * 9) * abs(np.sin(after * 18))
                mv.to((0, 0, hop))
            for i, mk in enumerate(marks):
                since = t - when[i]
                if since < 0:
                    mk.hide()
                else:
                    mk.put((0, 0, 0), out_back(since / 0.25, 2.6))
            z, x, y, phi = keys(t, CAM)
            cam.zoom_tracker.set_value(z)
            cam.phi_tracker.set_value(phi * m.DEGREES)

        three.pin_to_screen(self, lambda: np.array((*keys(self.time, CAM)[1:3], 0.0)), S01.SCREEN_AT)
        driver = m.Mobject()
        driver.add_updater(tick)
        self.add(*[r.mob for r in rows], *[r.mob for r in rings], glow.mob, *[e["p"].mob for e in eleven], ring.mob,
                 title, count, old, *[c["mob"] for c in choices], *[r.mob for r in coat_rows],
                 *[mk.mob for mk in marks], survey, driver)
        tick(driver)
        self.add_sound(str(VD / "sound" / "s04_track.wav"))
        for beat in ("B04.1", "B04.2", "B04.3"):
            self.beat(beat, hold=0)


def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    build = VD / "build"
    cfg = settings(VD)
    beats = json.loads((build / "beats" / "S04Answer.json").read_text())
    video = overlay(build / "s04_answer.mp4", build / "s04_captioned.mp4", beats, LOOK, cfg.get("keywords", []),
                    int(m.config.frame_rate))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x5",
                    "-frames:v", "1", str(build / "s04_strip.png")], check=True)
    print(video)


if __name__ == "__main__":
    finish()
