"""Motion preview (Gate C, step 2): the hook, B01.1 + B01.2 (0-9.1 s), in the approved look.
From the workspace root (the voice comes from the stored, cut Puck take; a blocked key makes sure
no Gemini request can be spent):

    GEMINI_API_KEY=blocked PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render \
        videos/plane-boarding/board/motion.py MotionPreview -o videos/plane-boarding/build/motion_preview.mp4

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/board/motion.py
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import numpy as np

import cabin as K
import glb
import lookdev as LD
import people as P
import race as RC
import shapes as G
import stage
import world as W

import kit.short as ks

ks.configure(__file__, "final")

import manimgx as m
from kit import layout

BEATS = ["B01.1", "B01.2"]
TAIL = 0.5
L, R = LD.L, LD.R
PINK = LD.PINK
GOLD = LD.GOLD
SPEED = 1.2  # m/s down the aisle


def smooth(a, b, t):
    k = float(np.clip((t - a) / max(b - a, 1e-6), 0, 1))
    return k * k * (3 - 2 * k)


# ── the four pink passengers of frame 0 ──────────────────────────────────────────────────
WALKERS = [  # (seed, start y, row, seat, start time); all seated, aisle clear, by ~4.5 s
    (61, -3.0, 12, "A", 0.0),
    (64, -1.2, 11, "F", 0.0),
    (63, -0.9, 12, "D", 0.0),  # 1.5 m ahead of the near one: heads apart in frame 0
    (66, 0.6, 10, "A", 0.0),   # the near one: the camera chases her
]
LIFT, STEP = 0.6, 0.4


def walker_state(seed, y0, row, seat, t0, t):
    """(Person, stow side or None) at time t."""
    side = -1 if seat in "ABC" else 1
    y_stop = K.row_y(row) + 0.12
    arrive = t0 + (y0 - y_stop) / SPEED
    model = P._traits(seed)["model"]
    cyc = glb.clips(model).get("Walk") or glb.clips(model).get(P.HUMAN.get(model, "") + "Walk")
    if t < arrive:
        y = y0 - SPEED * max(t - t0, 0.0)
        return P.Person(L, y, -np.pi / 2, "walk", ((t - t0) / cyc + seed * 0.13) % 1, PINK, seed), None
    if t < arrive + LIFT:
        f = (t - arrive) / LIFT
        return P.Person(L + side * 0.05, y_stop, np.pi if side < 0 else 0.0, "lift", min(1.0, f * 1.25), PINK, seed), side
    x, y, _ = K.seat_pos(row, seat)
    k = smooth(arrive + LIFT, arrive + LIFT + STEP, t)
    if k < 1.0:  # side-step into the row, bag already stowed
        return P.Person(L + (x + L - L) * 0 + (x) * k, y_stop + (y + 0.08 - y_stop) * k, np.pi / 2, "stand", 0, PINK, seed,
                        bag=False), side if k < 0.3 else None
    return P.Person(L + x, y + 0.08, np.pi / 2, "sit", 0, PINK, seed, bag=False), None


class MotionPreview(ks.Short3D):
    def construct(self):
        speeches = [self.speech(self.script.beats[b].text, self.script.beats[b].voice(self.base_voice)) for b in BEATS]
        t2 = speeches[0].duration  # B01.2 starts here (no hold: the take's own timing)

        def word(k, w, base):
            return base + next(x.start for x in speeches[k].words if x.text.strip(".,?!").lower() == w)

        t_but, t_random, t_which = word(1, "but", t2), word(1, "random", t2), word(1, "which", t2)
        end = t2 + speeches[1].duration + TAIL

        # ── camera keys: (time, eye, target, fov, where the target is drawn) ───────────
        mid = (540, 960)
        race_eye, race_tgt, race_fov, race_at = LD.RACE
        y66 = K.row_y(10) + 0.12
        t66 = (0.6 - y66) / SPEED + LIFT + STEP  # the chased walker is seated
        keys = [(0.0, (L, 4.6, 1.5), (L, -2.4, 0.9), 62, mid),  # chase: eases in behind her
                (t66, (L, y66 + 2.5, 1.55), (L, -5.0, 0.85), 62, mid),
                (t_but + 0.25, (L, y66 + 2.6, 1.6), (L, -5.0, 0.85), 62, mid),
                (t_but + 0.95, (L + 0.3, 1.6, 4.6), (L, -3.4, 0.6), 60, mid),
                (t_random + 0.2, race_eye, race_tgt, race_fov, race_at),
                (end, (0.35, -12.2, 9.0), race_tgt, race_fov, race_at)]

        def view(t):
            for (ta, ea, pa, fa, sa), (tb, eb, pb, fb, sb) in zip(keys[:-1], keys[1:]):
                if t <= tb or tb == keys[-1][0]:
                    u = float(np.clip((t - ta) / (tb - ta), 0, 1))
                    k = 1 - (1 - u) ** 2 if ta == 0.0 else (smooth(ta, tb, t) if tb - ta < 3 else u)
                    eye = np.array(ea) * (1 - k) + np.array(eb) * k
                    pin = np.array(pa) * (1 - k) + np.array(pb) * k
                    at = np.array(sa) * (1 - k) + np.array(sb) * k
                    return stage.shot(eye, pin, fa * (1 - k) + fb * k, tuple(at))

        cam = self.camera
        v0 = view(0.0)
        cam.tone_mapping, cam.exposure = "agx", LD.LOOK.extra["cam"]["exposure"]
        cam.bloom, cam.ambient_occlusion = LD.LOOK.extra["cam"]["bloom"], LD.LOOK.extra["cam"]["ssao"]
        self.set_camera_orientation(phi=v0["phi"] * m.DEGREES, theta=v0["theta"] * m.DEGREES, zoom=v0["zoom"],
                                    focal_distance=v0["focal"])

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

        # ── world ──────────────────────────────────────────────────────────────────────
        self.add(W.sky(90, 42), W.sky(270, 50), W.outside(), W.floor(), W.backdrop())
        stage.lights(self, "hangar")
        for y in (4.0, 1.0, -2.0, -5.0):
            self.add(m.PointLight(np.array([L, y, 2.2]), color="#FFE2BC", intensity=1.1, radius=4.0))
        self.add(K.build(L, 0, K.Look(lid=True, crown_apart=True)), W.stairs(L), W.stanchions(L), LD.stands(L))
        self.add(K.build(R, 0, K.Look(lid=False, bins="open", cut=2.1)), W.stairs(R), W.stanchions(R), LD.stands(R))

        crown = K.crown_group(L, {(-1, 12): 65, (1, 11): 65, (-1, 10): 65, (1, 10): 0})
        home = np.array(crown.get_center())

        def lift_off(mob):
            k = smooth(t_but - 0.15, t_but + 0.45, self.time)  # gone before the camera rises
            mob.move_to(home + np.array([7.5 * k ** 1.6, 1.5 * k, 3.2 * k]))
            mob.set_opacity(1.0 - smooth(t_but + 0.2, t_but + 0.5, self.time))

        crown.add_updater(lift_off)
        self.add(crown)

        # gold stow lights on the bin lips (B01.1), one per walker while it lifts
        lips = {}
        for seed, y0, row, seat, t0 in WALKERS:
            side = -1 if seat in "ABC" else 1
            lip = G.solid(G.box((L + side * 0.86, K.row_y(row) - 0.06, 1.575), (0.03, 0.62, 0.035)), GOLD, lit=False)
            lips[(seed, side)] = lip

            def glow(mob, args=(seed, y0, row, seat, t0)):
                _, s_ = walker_state(*args, self.time)
                mob.set_opacity(1.0 if s_ is not None and self.time < t_but + 0.5 else 0.0)

            glow(lip)
            lip.add_updater(glow)
            self.add(lip)

        # the passengers inside: rebuilt each frame (their poses change topology when they sit)
        inside = m.always_redraw(lambda: P.crowd([walker_state(*w, self.time)[0] for w in WALKERS]))
        self.add(inside)

        # the two lines: back-to-front sorted (left); the right one is the same people, shuffled on "random"
        btf = RC.order("btf")[:40]
        rnd = RC.order("random")[:40]
        spots_l, spots_r = W.stair_path(L, 40), W.stair_path(R, 40)
        t_go = t_which + 0.45

        FRONT = 12  # only the front of each line steps forward (all 80 rebuilt a frame overran the engine)

        def advance(spots, k, cx):
            """Where the person at queue spot k stands now: one spot forward after t_go (front only)."""
            p0 = spots[k]
            if k >= FRONT:
                return list(p0), False
            a = smooth(t_go + 0.04 * k, t_go + 0.04 * k + 0.9, self.time)
            p1 = spots[k - 1] if k else (cx, K.ENTRY_Y - 0.8, 0.0, -np.pi / 2)
            return [p0[i] + (p1[i] - p0[i]) * a for i in range(3)] + [p1[3] if a > 0.5 else p0[3]], 0 < a < 1

        shuffling = lambda: t_random + 0.25 < self.time < t_random + 0.95
        stepping = lambda: self.time > t_go

        def still(build, moving):
            """Rebuild a group of people only while it moves; otherwise reuse one mesh per state."""
            memo = {}

            def draw():
                if moving():
                    memo.clear()
                    return build()
                key = self.time >= t_random + 0.95
                if memo.get("key") != key or "mob" not in memo:
                    memo["key"], memo["mob"] = key, build()
                return memo["mob"]

            return draw

        def left_line(part):
            out = []
            for k, s_ in enumerate(btf):
                if (k < FRONT) != part:
                    continue
                (x, y, z, yaw), moving = advance(spots_l, k, L)
                out.append(P.Person(x, y, yaw, "walk" if moving else "wait", (self.time * 0.8 + k * 0.17) % 1,
                                    RC.shirt(s_), RC.seed_of(s_), z=z))
            return P.crowd(out)

        self.add(left_line(False))
        self.add(m.always_redraw(still(lambda: left_line(True), stepping)))
        where_sorted = {s_: k for k, s_ in enumerate(btf)}
        where_rand = {s_: k for k, s_ in enumerate(rnd)}
        crowd_r = rnd  # the same 40 people the random line will hold, sorted first like the other line
        sorted_r = sorted(crowd_r, key=lambda s_: where_sorted.get(s_, 99 + where_rand[s_]))

        def right_line(part):
            k = smooth(t_random + 0.25, t_random + 0.95, self.time)  # once the camera has landed
            out = []
            for s_ in crowd_r:
                if (where_rand[s_] < FRONT) != part:
                    continue
                a = spots_r[sorted_r.index(s_)]
                b, going = advance(spots_r, where_rand[s_], R)
                sway = 0.7 * np.sin(np.pi * k) * (1 if RC.seed_of(s_) % 2 else -1)
                x = a[0] + (b[0] - a[0]) * k + sway
                y = a[1] + (b[1] - a[1]) * k
                z = a[2] + (b[2] - a[2]) * k
                pose = "walk" if 0 < k < 1 or going else "wait"
                out.append(P.Person(x, y, b[3], pose, (self.time * 0.8 + RC.seed_of(s_) * 0.1) % 1, RC.shirt(s_),
                                    RC.seed_of(s_), z=z))
            return P.crowd(out)

        self.add(m.always_redraw(still(lambda: right_line(True), lambda: shuffling() or stepping())))
        self.add(m.always_redraw(still(lambda: right_line(False), shuffling)))

        # gate signs: they power on, clocks at 0:00, on "Which way fills"
        for cx, meth in ((L, "btf"), (R, "random")):
            dark = W.gate_sign(cx, LD.NAME[meth], "")  # same layout, clock panel off
            lit = W.gate_sign(cx, LD.NAME[meth], "0:00")

            def on(mob, flip=False):
                k = 1.0 if self.time >= t_which + 0.1 else 0.0  # switches on in one frame
                mob.set_opacity(k if flip else 1 - k)

            dark.add_updater(lambda mob: on(mob, False))
            lit.add_updater(lambda mob: on(mob, True))
            on(dark, False)
            on(lit, True)
            self.add(dark, lit)

        for beat in BEATS:
            self.beat(beat, hold=0.0)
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
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
