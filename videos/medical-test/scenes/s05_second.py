"""S05, the second test and the loop (B05.1-B05.4). Starts on the answer's last frame and ends on the
opening's first frame.
    PY=~/.local/share/uv/tools/manimgx/bin/python
    $PY -m manimgx render videos/medical-test/scenes/s05_second.py S05Second -r 720x1280 --fps 30 -o videos/medical-test/build/s05_second.mp4
    PYTHONPATH=. $PY videos/medical-test/scenes/s05_second.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(HERE), str(VD / "board"), str(VD), str(VD.parents[1])]

import world3d as w3
import motion as S01
import s02_town as S02
import s04_answer as S04
import kit.short as ks

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

from kit import three
from lookdev3d import COLS, ROWS, SICK, cell

ease, out_back, keys = S01.ease, S01.out_back, S01.keys
Mover, AWAY, Piece = S02.Mover, S02.AWAY, S04.Piece
T1, T2, T3, T4 = 0.0, 5.4, 15.735, 22.67  # beat starts
END = 27.23 + 0.9
START = S01.keys(16.46, S04.CAM)
BASE = (0.95, 0.0, 1.17, 30)
LOOP = tuple(S01.keys(0.0, S01.CAM))
CAM = [(0.0, START), (1.3, BASE), (T2 - 0.1, (1.05, -0.15, 1.12, 33)), (T2 + 0.6, BASE),
       (T2 + 5.3, (0.97, 0.0, 1.14, 33)), (T2 + 8.2, (0.95, 0.0, 1.12, 28)), (T2 + 9.6, (1.0, -0.02, 0.70, 25)),
       (T3 - 0.1, (1.02, -0.02, 0.70, 25)), (T3 + 0.7, BASE), (T4 - 0.1, (1.05, -0.15, 1.12, 33)),
       (T4 + 0.8, (0.99, -0.12, 1.12, 22)), (T4 + 4.35, (1.03, -0.14, 1.12, 26)), (END - 0.08, LOOP), (END + 1, LOOP)]


def rows_of_cards(lines, w, h):
    return S02.card_image(lines, w, h)


def meter_image(level, label):
    """A 0-100 gauge: where the chance sits after one positive, with the 9% mark left behind."""
    def draw(d, W, H):
        x0, x1, y0, y1 = 90, W - 90, 170, 255
        d.rounded_rectangle((x0, y0, x1, y1), 45, fill="#E4E7EF")
        d.rounded_rectangle((x0, y0, x0 + max(90, (x1 - x0) * level), y1), 45, fill=w3.RED)
        x9 = x0 + (x1 - x0) * 0.09
        d.line((x9, y0 - 24, x9, y1 + 24), fill=w3.INK, width=8)
        d.text((x9, y1 + 100), "9%", font=w3.font(84, "ExtraBold"), fill=w3.INK, anchor="mm")
        if label:
            d.text((W / 2 + 110, y1 + 100), label, font=w3.font(80, "Bold"), fill=w3.RED, anchor="mm")
    return S02.card_image([("your chance", 50, -70, w3.INK)], 700, 230, draw)


class S05Second(ks.Short3D):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion = 0.82, 0.6
        z, x, y, phi = START
        self.set_camera_orientation(phi=phi * m.DEGREES, theta=-90 * m.DEGREES, zoom=z, focal_distance=48)
        self.add(m.EnvironmentLight(intensity=0.72),
                 m.SunLight(np.array((-5.0, 4.0, 9.0)), color="#FFFAF2", intensity=1.05), w3.table())
        everything = []

        def keep(*mobs):
            everything.extend(mobs)

        # ── the survey the answer left on the table ──────────────────────────────────
        seats = [(112 + 91 * c, 575 + 106 * r) for r in range(7) for c in range(9)][:61]
        wrong = np.zeros(61, bool)
        wrong[np.random.default_rng(14).choice(61, 47, replace=False)] = True
        survey_rows = []
        for r in range(7):
            group = [w3.people([s for s in seats if s[1] == 575 + 106 * r], 78, "#F7F9FC", 24)]
            for i, (px, py) in enumerate(seats):
                if py == 575 + 106 * r:
                    mk = w3.face(40 / 135, 40 / 135, 19.9 / 135, S04.mark_image(not wrong[i]), 0.0)
                    mk.shift(w3.W(px + 30, py + 14, 0.45))
                    group.append(mk)
            survey_rows.append(Mover(m.Group(*group)))
            keep(survey_rows[-1].mob)
        survey = w3.slip([("", 10, 0, w3.INK)], 470, 375, 640, 190, -1.5)
        survey[1].paint = survey[1].paint.but(texture=S02.card_image(
            [("a similar question", 50, -34, w3.INK), ("47 of 61 got it wrong", 46, 40, w3.RED)], 640, 190))
        survey_mv = Mover(survey)
        keep(survey)

        # ── before and after ────────────────────────────────────────────────────────
        def paper(px, py, w, h, angle, lines):
            c = w3.slip([("", 10, 0, w3.INK)], px, py, w, h, angle)
            c[1].paint = c[1].paint.but(texture=S02.card_image(lines, w, h))
            keep(c)
            return c, Mover(c, AWAY)

        useless, useless_mv = paper(470, 1100, 600, 230, -2, [("useless?", 96, 0, w3.INK)])
        before, before_mv = paper(470, 345, 560, 130, -1.5, [("before: 1 in 1,000", 52, 0, w3.INK)])
        after, after_mv = paper(470, 935, 560, 130, 1.5, [("now: about 1 in 11", 52, 0, w3.RED)])
        mini = lambda r, c: (240 + 11.6 * c, 455 + 15.4 * r)
        mini_sick = mini(*SICK)
        mini_rows = [Mover(w3.people([mini(r, c) for c in range(COLS) if (r, c) != SICK], 15, w3.BLUE, 6), AWAY)
                     for r in range(ROWS)]
        mini_red = Mover(m.Group(w3.people([mini_sick], 30, w3.RED, 16), w3.halo(*mini_sick, 20, w3.INK, 4)), AWAY)
        keep(*[r.mob for r in mini_rows], mini_red.mob)
        small = [(145 + 130 * k, 1075) for k in range(6)] + [(210 + 130 * k, 1215) for k in range(5)]
        smalls = []
        for k, p in enumerate(small):
            parts = [w3.people([p], 96, w3.RED if k == 7 else w3.AMBER, 32)]
            if k == 7:
                parts.append(w3.halo(*p, 52, w3.INK, 7))
            smalls.append(Mover(m.Group(*parts), AWAY))
            keep(smalls[-1].mob)

        big = [(115 + 142 * k, 620) for k in range(6)] + [(186 + 142 * k, 840) for k in range(5)]
        heroes = []
        for k, p in enumerate(big):
            parts = [w3.people([p], 135, w3.RED if k == 7 else w3.AMBER, 40)]
            if k == 7:
                parts.append(w3.halo(*p, 66, w3.INK, 9))
            heroes.append(Mover(m.Group(*parts), AWAY))
            keep(heroes[-1].mob)

        # ── ten such groups, tested again ───────────────────────────────────────────
        spot = lambda row, k: (100 + 76 * k, 500 + 66 * row)
        STAYS = (6, 7)
        groups = []
        for row in range(10):
            sick = m.Group(w3.people([spot(row, 0)], 58, w3.RED, 20), w3.halo(*spot(row, 0), 31, w3.INK, 5))
            healthy = w3.people([spot(row, k) for k in range(1, 11) if (row, k) != STAYS], 54, w3.AMBER, 16)
            parts = [sick, healthy]
            if row == STAYS[0]:
                parts.append(m.Group(w3.people([spot(*STAYS)], 58, w3.AMBER, 20), w3.halo(*spot(*STAYS), 31, w3.AMBER, 5)))
            mv = Mover(m.Group(*parts), AWAY)
            groups.append({"mv": mv, "healthy": healthy, "tone": 0.0})
            keep(mv.mob)
        head, head_mv = paper(470, 345, 600, 140, -1.5, [("10 groups like this", 52, 0, w3.INK)])
        result, result_mv = paper(470, 1240, 640, 195, -1, [("second test", 56, 0, w3.INK)])
        bar = w3.slab(6.2, 0.22, 0.1, [(0.0, 0.0), (0.0, 0.07)], "#6B4FD8", three.material("satin"))
        bar.shift(w3.W(480, 0, 0.55))
        bar_home = np.array((0.0, -w3.W(0, 0)[1], 0.0))
        bar_mv = Mover(bar, AWAY)
        keep(bar)

        # ── tested for a reason ─────────────────────────────────────────────────────
        reason, reason_mv = paper(470, 360, 700, 180, -1.5,
                                  [("tested for a reason:", 52, -34, w3.INK), ("symptoms or risk factors", 46, 38, w3.RED)])
        seat = lambda r, c: (130 + 76 * c, 540 + 78 * r)
        ill = [(0, 2), (0, 7), (1, 4), (1, 9), (2, 1), (2, 6), (3, 3), (3, 8), (4, 0), (4, 5)]
        reason_rows = [Mover(w3.people([seat(r, c) for c in range(10) if (r, c) not in ill], 62, w3.BLUE, 14), AWAY)
                       for r in range(5)]
        keep(*[r.mob for r in reason_rows])
        ill_calm, ill_red = [], []
        for r, c in ill:
            ill_calm.append(Mover(w3.people([seat(r, c)], 62, w3.BLUE, 14), AWAY))
            p = seat(r, c)
            fig = w3.people([p], 70, w3.RED, 20)
            ill_red.append(Piece(fig, w3.W(*p), AWAY))
            keep(ill_calm[-1].mob, fig)
        meter = w3.slip([("", 10, 0, w3.INK)], 470, 1085, 700, 230, 1.0)
        meter_mv = Mover(meter, AWAY)
        keep(meter)

        # ── back to the phone ───────────────────────────────────────────────────────
        phone = w3.phone(*S01.PHONE, 900, -4)
        face = phone[-1]
        phone.shift(AWAY)
        centre = w3.W(*S01.PHONE)
        pose = {"off": AWAY.copy(), "rot": 0.0, "screen": None}
        ask = w3.slip([("", 10, 0, w3.INK)], 470, 1245, 720, 200, -1.2, z=0.15)
        ask_mv = Mover(ask, AWAY)
        keep(phone, ask)
        shown = {}

        def card(key, mob, value, image):
            if shown.get(key) != value:
                mob[1].paint = mob[1].paint.but(texture=image())
                shown[key] = value

        def drop(mv, t, at, leave=None, to=(0.0, 9.0, 0.0), height=0.8, long=0.3):
            """A thing falls onto the table at `at` and slides off towards `to` at `leave`."""
            if t < at - long or (leave is not None and t >= leave + 0.55):
                mv.to(AWAY)
                return False
            u = min(max((t - at + long) / long, 0), 1)
            gone = ease((t - leave) / 0.55) if leave is not None else 0.0
            after = t - at
            hop = 0.12 * np.exp(-after * 9) * abs(np.sin(after * 18)) if after > 0 else 0.0
            mv.to(np.array(to) * gone * gone + np.array((0, 0, height * (1 - u * u) + hop)))
            return True

        def tick(_):
            t = self.time
            # the survey slides off
            for r, mv in enumerate(survey_rows):
                u = ease((t - 0.35 - 0.04 * r) / 0.55)
                mv.to(AWAY if u >= 1 else (-12.0 * u * u * (1 if r % 2 else -1), 0, 0))
            u = ease((t - 0.35) / 0.55)
            survey_mv.to(AWAY if u >= 1 else (0, 8.0 * u * u, 0))
            # "useless?  Not at all."
            if drop(useless_mv, t, T1 + 0.81, T1 + 1.90, (14.0, 0, 0)):
                p = round(ease((t - (T1 + 1.47)) / 0.3) * 8) / 8

                def struck():
                    def line(d, W, H):
                        if p > 0:
                            d.line((W * .12, H * .55, W * (.12 + .76 * p), H * .45), fill=w3.RED, width=24)
                    return S02.card_image([("useless?", 96, 0, w3.INK)], 600, 230, line)

                card("useless", useless, p, struck)
            for k, mv in enumerate(heroes):
                if drop(mv, t, T1 + 0.50 + 0.04 * k, T1 + 1.95 + 0.015 * k, (14.0, 0, 0), 0.4, 0.25):
                    j = t - (T1 + 1.50) - 0.035 * k
                    if 0 < j < 0.35:
                        mv.to(mv.off * (1, 1, 0) + (0, 0, 0.45 * np.sin(np.pi * j / 0.35)))
            leave = T2 + 0.15
            # "before ... 1 in 1,000"
            drop(before_mv, t, T1 + 2.45, leave, (0, 9.0, 0))
            for r, mv in enumerate(mini_rows):
                drop(mv, t, T1 + 2.55 + 0.022 * r, leave + 0.01 * r, (-12.0, 0, 0))
            drop(mini_red, t, T1 + 3.24, leave + 0.01 * SICK[0], (-12.0, 0, 0))
            # "now it's about 1 in 11"
            drop(after_mv, t, T1 + 3.95, leave, (14.0, 0, 0))
            for k, mv in enumerate(smalls):
                drop(mv, t, T1 + 4.20 + 0.055 * k, leave + 0.02 * k, (12.0, 0, 0), 0.25, 0.22)
            # ten groups: "more testing", then a second test with mistakes of its own
            gone = T3 - 0.05
            drop(head_mv, t, T2 + 1.00, gone, (0, 9.0, 0))
            for row, g in enumerate(groups):
                visible = drop(g["mv"], t, T2 + 1.25 + 0.17 * row, gone + 0.015 * row, (-13.0, 0, 0), 0.4, 0.28)
                if visible:
                    j = t - (T2 + 5.20) - 0.05 * row  # "one that makes its own mistakes": a shiver
                    if 0 < j < 0.4:
                        g["mv"].to(g["mv"].off * (1, 1, 0) + (0, 0, 0.3 * np.sin(np.pi * j / 0.4)))
                    j = t - (T2 + 2.93) - 0.05 * row  # "more testing"
                    if 0 < j < 0.4:
                        g["mv"].to(g["mv"].off * (1, 1, 0) + (0, 0, 0.3 * np.sin(np.pi * j / 0.4)))
                scan = (t - (T2 + 6.55)) / 1.55
                hit = ease((470 + 660 * scan - spot(row, 0)[1]) / 70)
                tone = round(hit * 8) / 8
                if tone != g["tone"]:
                    mix = np.array((255, 154, 14)) + (np.array((195, 199, 207)) - (255, 154, 14)) * tone
                    g["healthy"].set_fill("#%02X%02X%02X" % tuple(int(v) for v in mix))
                    g["tone"] = tone
            scan = (t - (T2 + 6.55)) / 1.55  # "is positive too"
            ready = t - (T2 + 4.82)
            if 0 < scan < 1:
                bar_mv.to(bar_home + (0, w3.W(0, 470 + 660 * scan)[1], -0.33))
            elif ready > 0 and scan <= 0:
                bar_mv.to(bar_home + (0, w3.W(0, 470)[1], -0.33 + 0.4 * max(0.0, 1 - ready / 0.3) + 0.08 * abs(np.sin(ready * 6))))
            else:
                bar_mv.to(AWAY)
            if drop(result_mv, t, T2 + 3.85, gone, (0, -9.0, 0)):
                still, nine = t >= T2 + 7.75, t >= T2 + 9.59
                stamp = max(0.0, 1 - abs(t - (T2 + 9.66)) / 0.16)
                if t >= T2 + 9.45:
                    result_mv.to((0, 0, 0.8 * stamp))

                def lines():
                    if not still:
                        return S02.card_image([("a second test,", 52, -32, w3.INK), ("with its own mistakes", 46, 36, w3.INK)]
                                              if t >= T2 + 5.7 else [("second test", 56, 0, w3.INK)], 640, 195)
                    out = [("still lit:", 40, -56, w3.INK), ("10 sick, 1 healthy", 44, -2, w3.INK)]
                    if nine:
                        out.append(("about 90%", 66, 60, w3.RED))
                    return S02.card_image(out, 640, 195)

                card("result", result, (still, nine, t >= T2 + 5.7), lines)
            # "one catch": people tested for a reason
            gone = T4 + 0.05
            drop(reason_mv, t, T3 + 1.15, gone, (0, 9.0, 0))
            for r, mv in enumerate(reason_rows):
                drop(mv, t, T3 + 0.60 + 0.11 * r, gone + 0.02 * r, (-13.0, 0, 0), 0.5, 0.3)
            for i, (r, c) in enumerate(ill):
                turn = T3 + 2.08 + 0.11 * i  # "symptoms or risk factors": more of them have it
                if t < turn:
                    ill_red[i].hide()
                    drop(ill_calm[i], t, T3 + 0.60 + 0.11 * r, None, (0, 0, 0), 0.5, 0.3)
                else:
                    ill_calm[i].to(AWAY)
                    u = ease((t - gone - 0.02 * r) / 0.55)
                    j = t - turn
                    ill_red[i].put(AWAY if u >= 1 else (-13.0 * u * u, 0, 0.5 * np.sin(np.pi * j / 0.35) if j < 0.35 else 0),
                                   out_back(j / 0.3, 3.0) if j < 0.3 else 1.0)
            if drop(meter_mv, t, T3 + 3.35, gone, (0, -9.0, 0)):
                a = ease((t - (T3 + 4.45)) / 0.7)
                b = ease((t - (T3 + 5.95)) / 0.6)
                level = round((0.09 + 0.46 * a + 0.30 * b) * 60) / 60
                label = "much higher" if t >= T3 + 6.1 else "higher" if t >= T3 + 4.75 else ""
                card("meter", meter, (level, label), lambda: meter_image(level, label))
            # back to the phone, which ends exactly where the opening begins
            back = out_back((t - (T4 + 0.15)) / 0.7, 1.2)
            arrive0 = 1 - S01.out_back(0.35, 1.3)
            start_off, start_rot = np.array((1.3 * arrive0, -2.0 * arrive0, 0.0)), -0.16 * arrive0
            settle = ease((t - (END - 0.75)) / 0.65)
            if t < T4 + 0.15:
                off, rot = AWAY, 0.0
            else:
                off = np.array((3.0, -9.0, 0.0)) * (1 - back)
                off = off * (1 - settle) + start_off * settle
                rot = start_rot * settle
            if np.abs(off - pose["off"]).max() > 1e-5 or abs(rot - pose["rot"]) > 1e-6:
                phone.rotate(-pose["rot"], axis=m.OUT, about_point=centre + pose["off"])
                phone.shift(off - pose["off"])
                phone.rotate(rot, axis=m.OUT, about_point=centre + off)
                pose["off"], pose["rot"] = np.array(off, float), rot
            s = S01.state(0.0) if t >= END - 0.40 else S01.state(14.5)
            if s != pose["screen"]:
                face.paint = face.paint.but(texture=S01.screen(*s))
                pose["screen"] = s
            if drop(ask_mv, t, T4 + 2.70, END - 0.75, (0, -10.0, 0)):
                full = t >= T4 + 3.75
                card("ask", ask, full, lambda: S02.card_image(
                    [("How rare is this,", 66, -38, w3.INK)] + ([("in people like me?", 66, 42, w3.RED)] if full else []),
                    720, 200))
            z, x, y, phi = keys(t, CAM)
            cam.zoom_tracker.set_value(z)
            cam.phi_tracker.set_value(phi * m.DEGREES)

        three.pin_to_screen(self, lambda: np.array((*keys(self.time, CAM)[1:3], 0.0)), S01.SCREEN_AT)
        driver = m.Mobject()
        driver.add_updater(tick)
        self.add(*everything, driver)
        tick(driver)
        self.add_sound(str(VD / "sound" / "s05_track.wav"))
        for beat in ("B05.1", "B05.2", "B05.3", "B05.4"):
            self.beat(beat, hold=0)
        self.wait(END - self.time)


def finish():
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    build = VD / "build"
    cfg = settings(VD)
    beats = json.loads((build / "beats" / "S05Second.json").read_text())
    video = overlay(build / "s05_second.mp4", build / "s05_captioned.mp4", beats, LOOK, cfg.get("keywords", []),
                    int(m.config.frame_rate))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x8",
                    "-frames:v", "1", str(build / "s05_strip.png")], check=True)
    print(video)


if __name__ == "__main__":
    finish()
