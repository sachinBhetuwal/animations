"""Motion preview (Gate C, step 2): B01.1 and B01.2, the hook's opening, in the approved look.
From the workspace root (the voice comes from the stored final take; a blocked key makes sure no
Gemini request can be spent):

    GEMINI_API_KEY=blocked PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render \
        videos/braess-paradox/board/motion.py MotionPreview -o videos/braess-paradox/build/motion_preview.mp4

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/board/motion.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import numpy as np

import cars as C
import city
import horizon as H
import lookdev as L
import marks as K
import shapes as G
import signs
import town

import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m

BEATS = ["B01.1", "B01.2"]
TAIL = 0.7  # the question stays readable
BY = city.BARRIER_Y


def smooth(a, b, t):
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return k * k * (3 - 2 * k)


# ── the traffic as a function of time ────────────────────────────────────────────────────
def motion_plan(t_slam: float, t_better: float):
    """Every car's pose at time t. Cars of one lane on one side of the barriers share one motion, so
    they can never run into each other."""
    start = city.traffic(near="jam", far="jam", side="slow", gap_at_barrier=1.45)
    rng = np.random.default_rng(11)
    # two rows crossing the line in frame 0, gone before the barriers land
    for i, lx in enumerate(city.LANES):
        for j, y in enumerate((BY - 0.55, BY + 0.5)):
            kind, color = ("cab", L.X["cab"]) if (i + j) % 3 else ("sedan", L.X["cars"][i + 3 * j])
            start.append(C.Car(lx, y + 0.12 * (i % 2), 0.0, np.pi / 2, city.CAR_L, color, kind))
    # the avenue just past the closure stays empty of crossing traffic
    start = [c for c in start if abs(c.y - city.AVENUES[1]) > 0.5 or abs(np.sin(c.yaw)) > 0.9]
    # the parallel streets start bumper to bumper, braking
    def on_side(c):
        return abs(abs(c.x) - city.SIDE_X) < city.SIDE_HALF and abs(np.sin(c.yaw)) > 0.9

    start = [c for c in start if not on_side(c)] + [
        c for c in city.traffic(near="empty", far="empty", side="queue", cross=False) if on_side(c)]

    def away(t):  # how far the cars beyond the barriers have gone: rolling, then flooring it
        begin, ramp, top = t_slam + 0.1, 0.9, 9.0
        d = max(t - begin, 0.0)
        quick = 0.5 * (top - 1.7) / ramp * min(d, ramp) ** 2 + (top - 1.7) * max(d - ramp, 0.0)
        return 1.7 * t + quick

    def flow(t):  # (distance gone, how far the gaps have opened) from "got better"
        after = max(t - t_better, 0.0)
        ramp = 0.22
        return 0.1 * t + 6.0 * (after - ramp * (1 - np.exp(-after / ramp))), smooth(t_better, t_better + 0.55, t)

    def at(t: float):
        out = []
        for i, c in enumerate(start):
            if abs(c.x) < city.MAIN and abs(np.sin(c.yaw)) > 0.9:
                if c.y < BY - 1.2:  # this side of the barriers: creeps up, brakes as they land
                    brake = 0.35
                    u = min(t, t_slam)
                    creep = 0.7 * (u - max(0.0, u - (t_slam - brake)) ** 2 / (2 * brake))
                    out.append(C.Car(c.x, c.y + creep, c.z, c.yaw, c.length, c.color, c.kind, brake=t > t_slam - brake))
                else:  # beyond them: away up the street
                    y = c.y + away(t)
                    if y < 25.0:
                        out.append(C.Car(c.x, y, c.z, c.yaw, c.length, c.color, c.kind))
                    else:
                        out.append(C.Car(c.x, 60.0 + i, -5.0, c.yaw, c.length, c.color, c.kind))  # gone
            elif on_side(c):
                gone, gap = flow(t + 0.04 * (c.x > 0))
                # spacing grows from nose to tail to about 2.4 car lengths; the street stays fed from below
                y = -9.0 + ((c.y + 9.0) * (1 + 1.5 * gap) + gone) % (33.5 * (1 + 1.5 * gap))
                if y < 25.0:
                    out.append(C.Car(c.x, y, c.z, c.yaw, c.length, c.color, c.kind, brake=t < t_better))
                else:
                    out.append(C.Car(c.x, 60.0 + i, -5.0, c.yaw, c.length, c.color, c.kind))
            else:  # the cross avenues, one speed each way
                d = np.cos(c.yaw)
                x = -7.6 + (c.x + 7.6 + d * 0.8 * t) % 15.2
                out.append(C.Car(x, c.y, c.z, c.yaw, c.length, c.color, c.kind))
        return out

    return at


def barrier_height(t: float, i: int, t_slam: float) -> float:
    """Out of sight overhead, then the slam on the word and one bounce."""
    t = t - 0.06 * i
    fall, high = 0.38, 5.2
    if t < t_slam - fall:
        return high
    if t < t_slam:
        k = (t - (t_slam - fall)) / fall
        return high * (1 - k * k)
    a = t - t_slam
    return 0.13 * abs(np.sin(a * np.pi / 0.24)) * np.exp(-a * 8) if a < 0.55 else 0.0


def dust_texture(size: int = 96):
    yy, xx = np.mgrid[-1:1:size * 1j, -1:1:size * 1j]
    soft = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.4 * (0.55 + 0.9 * G.fbm(size, size, 14, 171, 3))
    tex = np.dstack([np.tile(np.array([226.0, 208.0, 180.0]), (size, size, 1)), np.clip(soft, 0, 1) * 255])
    return G.frozen(tex.astype(np.uint8))


class MotionPreview(ks.Short3D):
    def construct(self):
        speeches = [self.speech(self.script.beats[b].text, self.script.beats[b].voice(self.base_voice)) for b in BEATS]

        def word(k, w, base):
            return base + next(x.start for x in speeches[k].words if x.text.strip(".,?!").lower() == w)

        t2 = speeches[0].duration + self.hold  # B01.2 starts here
        end = t2 + speeches[1].duration + self.hold + TAIL
        t_slam, t_better, t_ask = word(0, "closed", 0.0), word(0, "got", 0.0), word(1, "how", t2)
        traffic = motion_plan(t_slam, t_better)

        # camera keys: (time, eye, target, field of view, where the target is drawn)
        mid = (540, 960)
        keys = [(0.0, (0.45, -6.9, 2.7), (0.0, 0.1, 0.95), 52, mid),
                (t_slam + 0.4, (0.42, -6.5, 2.65), (0.0, 0.05, 0.85), 51, mid),
                (t_better - 0.75, (0.38, -6.6, 3.1), (0.0, 0.4, 0.7), 52, mid),
                (t_better - 0.05, (2.35, -6.2, 11.6), (1.45, 2.8, 0.0), 55, (540, 815)),
                (t2 - 0.3, (2.3, -5.9, 11.4), (1.4, 2.9, 0.0), 55, (540, 815)),
                (t2 + 0.8, (0.0, 0.05, 5.66), (0.0, 2.55, 0.0), 46, (540, 820)),
                (end, (0.0, 0.2, 5.45), (0.0, 2.58, 0.0), 46, (540, 820))]

        def view(t):
            for (ta, ea, pa, fa, sa), (tb, eb, pb, fb, sb) in zip(keys[:-1], keys[1:]):
                if t <= tb or tb == keys[-1][0]:
                    k = smooth(ta, tb, t)
                    shake = np.array([0, 0, 0.045 * np.sin((t - t_slam) * 55) * np.exp(-(t - t_slam) * 10)]) \
                        if t_slam < t < t_slam + 0.45 else 0
                    eye = np.array(ea) * (1 - k) + np.array(eb) * k
                    pin = np.array(pa) * (1 - k) + np.array(pb) * k
                    at = np.array(sa) * (1 - k) + np.array(sb) * k
                    return L.S(eye + shake, pin + shake, fa * (1 - k) + fb * k, tuple(at))

        cam = self.camera
        v0 = view(0.0)
        cam.tone_mapping, cam.exposure = "agx", L.X["cam"]["city_exposure"]
        cam.bloom, cam.ambient_occlusion = L.X["cam"]["bloom"], L.X["cam"]["ssao"]
        self.set_camera_orientation(phi=v0["phi"] * m.DEGREES, theta=v0["theta"] * m.DEGREES, zoom=v0["zoom"],
                                    focal_distance=v0["focal"])

        from kit import layout

        def follow(frame):
            v = view(self.time)
            cam.phi_tracker.set_value(v["phi"] * m.DEGREES)
            cam.theta_tracker.set_value(v["theta"] * m.DEGREES)
            cam.zoom_tracker.set_value(v["zoom"])
            cam.focal_distance_tracker.set_value(v["focal"])
            phi, th = np.radians(v["phi"]), np.radians(v["theta"])
            right = np.array([-np.sin(th), np.cos(th), 0.0])
            up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
            ax, ay = layout.to_units(*v["at"])
            frame.move_to(np.array(v["pin"]) - (ax * right + ay * up) / v["zoom"])

        follow(cam.frame)
        cam.frame.add_updater(follow)
        self.add(cam.frame)

        L.stage.lights(self, L.ENV_CITY, "city")
        self.add(city.ground(), city.towers(), H.skyline(), H.sky(90.0, centre=(0, 6)))
        for side in (-1, 1):
            for y in (-3.4, 1.6, 8.0):
                self.add(town.prop("roads", "light_curved", side * (city.MAIN + 0.12), y,
                                   0.0 if side < 0 else np.pi, 1.9))
        base, height, width, turn, reach = L.STREET
        sign = city.street_sign(base, height, width, 90, yaw=np.radians(turn), reach=reach)

        def leave(mob):  # gone in the swoop, so it is never cut by the frame's edge
            mob.set_opacity(1 - smooth(t2 - 0.2, t2 + 0.1, self.time))

        sign.add_updater(leave)
        self.add(sign)

        # cars: one mesh, its points rewritten each frame
        fleet = C.fleet(traffic(0.0))

        def drive(mob):
            for old, new in zip(mob, C.fleet(traffic(self.time))):  # one mesh per material
                old.points = new.points

        fleet.add_updater(drive)
        self.add(fleet)

        # barriers, each falling a beat after its neighbour, with its shadow and dust
        each = 2 * city.MAIN / 3
        for i in range(3):
            x = -city.MAIN + each * (i + 0.5)
            row = city.barrier_row(BY, half=each / 2, n=1, center=(x, BY))
            state = {"h": 0.0}

            def fall(mob, i=i, state=state):
                h = barrier_height(self.time, i, t_slam)
                mob.shift((h - state["h"]) * m.OUT)
                state["h"] = h

            fall(row)
            row.add_updater(fall)
            self.add(row)

            shade = K.band([[x - each * 0.45, BY, 0.012], [x + each * 0.45, BY, 0.012]], 0.2, "#07090C", 0.34)

            def fade(mob, i=i):
                h = barrier_height(self.time, i, t_slam)
                mob.set_opacity(0.42 * float(np.clip(1 - h / 2.2, 0, 1)) * float(np.clip(h / 0.25, 0, 1)))

            fade(shade)
            shade.add_updater(fade)
            self.add(shade)

            puffs = np.random.default_rng(31 + i)
            for n in range(9):
                px = x + puffs.uniform(-0.45, 0.45)
                land, size = t_slam + 0.06 * i + puffs.uniform(0, 0.05), puffs.uniform(0.16, 0.3)
                drift = puffs.uniform(-0.5, 0.5)

                def corners(a, px=px, size=size, drift=drift):
                    w = size * (0.6 + 1.6 * a)
                    cx, cz = px + drift * a, 0.08 + 0.5 * a
                    y = BY - 0.2
                    return np.array([(cx - w, y, cz + w * 0.7), (cx + w, y, cz + w * 0.7), (cx + w, y, cz - w * 0.7),
                                     (cx - w, y, cz - w * 0.7)])

                v, tri, uv = G.quad_parts(corners(0.0))
                puff = G.textured(v, tri, uv, dust_texture(), lit=False)

                def bloom(mob, land=land, corners=corners):
                    a = self.time - land
                    if 0 <= a < 0.4:
                        mob.points = corners(a)[: len(mob.points)]
                        mob.set_opacity(0.75 * (1 - a / 0.4) ** 1.3)
                    else:
                        mob.set_opacity(0.0)

                puff.set_opacity(0.0)
                puff.add_updater(bloom)
                self.add(puff)

        # the side streets turn green as they free up
        lines = [(sx + dx) for sx in (-city.SIDE_X, city.SIDE_X) for dx in
                 (-city.SIDE_HALF + 0.05, city.SIDE_HALF - 0.05)]
        for x in lines:
            def strip(t, x=x):
                y1 = -8.0 + 30.0 * smooth(t_better + 0.25, t_better + 0.85, t) + 0.01
                y = np.linspace(-8.0, y1, 60)
                return K.band(np.c_[np.full_like(y, x), y, np.full_like(y, 0.03)], 0.045, L.Q("clear"), 0.95)

            green = strip(0.0)

            def grow(mob, strip=strip):
                mob.points = strip(self.time).points
                mob.set_opacity(0.7 * smooth(t_better + 0.2, t_better + 0.4, self.time)
                                * (1 - smooth(t2 + 0.3, t2 + 0.8, self.time)))

            grow(green)
            green.add_updater(grow)
            self.add(green)

        # the question, painted on from the top down
        paint = signs.paint((0.0, 2.55, 0.013), 2.15, "?")
        full, uv = np.array(paint.points), np.array(paint.uvs)

        def brush(mob):
            k = max(smooth(t_ask - 0.05, t_ask + 0.65, self.time), 0.001)
            top = full[:, 1].max()
            pts, tex = full.copy(), uv.copy()
            low = pts[:, 1] < top - 1e-6
            pts[low, 1] = top - (top - pts[low, 1]) * k
            tex[low, 1] = tex[low, 1] * k
            mob.points = pts
            mob.uvs = tex

        brush(paint)
        paint.add_updater(brush)
        self.add(paint)

        for beat in BEATS:
            self.beat(beat)
        self.wait(TAIL)


def finish():
    """After the render: the caption layer, then the filmstrip."""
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
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x2",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
