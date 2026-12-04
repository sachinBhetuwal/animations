"""S09 · One road less (B09.1-B09.2): the shortcut shut for good, the town flowing in late light;
every driver made the smart choice and every one got home later; the fastest fix was one road less.
Starts on S08's last frame (the three trip bars), dissolves to the 3D town and ends on frame 0's
chase pose behind your car (late light instead of morning). Calm camera: three slow moves.
"""

import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np
from manimgx.rendering import feed as _FEED

import common as K
import paper as PP
import props as PR
import s06_springs as S6
import s08_limits as S8
import signs
import toy
from common import AMB, BLU, RED, WHT, ease, lerp
from layer import HERO, Item, Keys, fade
from props import memo

_FEED.BUDGET = int(os.environ.get("VID_GPU_BUDGET_MB", "1536")) << 20  # see s03_shortcut.py / decisions.md

INK, MUTED, JAM = PP.PA["ink"], PP.PA["muted"], PP.PA["jam"]
pl = S6.pl
X, WALL, ROW_Y = S8.X, S8.WALL, S8.ROW_Y
blocks_bar, car_icon = S8.blocks_bar, S8.car_icon

END_LS = 3.4  # your car's place on narrow_top at the last frame (frame 0's place)


def bars_kids(a):
    """S08's last frame: the three trip bars, the limit line, our town most of the way there."""
    kids = []
    for mins in range(0, 131, 10):
        kids.append(pl([[X(mins), -2.35], [X(mins), -2.2]], MUTED, 2, a * 0.7))
    kids.append(pl([[X(0), -2.35], [X(130), -2.35]], MUTED, 2, a * 0.7))
    kids += blocks_bar(ROW_Y["best"], 0, 65, INK, a * 0.8)
    kids += car_icon(X(65) - 0.3, ROW_Y["best"] + 0.5, a)
    kids += blocks_bar(ROW_Y["twice"], 0, 65, INK, a * 0.25)
    kids += blocks_bar(ROW_Y["twice"], 65, WALL, MUTED, a, dashed=True)
    kids += blocks_bar(ROW_Y["twice"], 65, WALL, JAM, a * 0.75)
    xw = X(WALL)
    kids.append(pl([[xw, 2.45], [xw, -2.45]], JAM, 6, a))
    kids += blocks_bar(ROW_Y["town"], 0, 65, INK, a * 0.8)
    kids += blocks_bar(ROW_Y["town"], 65, 80, AMB, a)
    kids += car_icon(X(80) - 0.3, ROW_Y["town"] + 0.5, a)
    kids += blocks_bar(ROW_Y["town"], 80, WALL, JAM, a, dashed=True)
    y = ROW_Y["town"] - 0.48
    kids.append(pl([[X(65), y + 0.1], [X(65), y], [X(80), y], [X(80), y + 0.1]], AMB, 4, a))
    kids.append(pl([[X(65), y - 0.12], [X(65), y - 0.22], [X(WALL), y - 0.22], [X(WALL), y - 0.12]], JAM, 3, a))
    return kids


def chase(x0, y0):
    """Frame 0's view behind your car on narrow_top (s01_hook.py, before the first cut)."""
    return (np.array([x0 - 3.1, y0 - 0.3, 1.05]), np.array([x0 + 3.2, y0 + 0.05, 0.45]), 38.0)


class S09End(ks.Short3D):
    def construct(self):
        self.load_state("S08Limits")
        K.setup_camera(self)
        L = K.Lights(self, "late")
        K.city_set(self, shortcut=True, kind="late")
        r_sc = toy.ROADS["shortcut"]
        zx, zy, _ = r_sc.at(r_sc.length / 2)
        zero = signs.paint((zx, zy, 0.006), 0.7, "0", "#3FD68A", 520)  # unlit: drawn over the paper, so only once it is gone

        # late traffic, the shortcut shut: half each way, flowing
        warm = K.Traffic(rate=0.95)
        warm.closed = {"shortcut"}
        warm.run(100)
        snap = warm.dump()

        def fresh():
            t_ = K.Traffic.load(snap, rate=0.95)
            t_.closed = {"shortcut"}
            t_.barrier = {"shortcut"}
            return t_

        # pick your car so it sits at frame 0's place on narrow_top at the very end
        b1, b2 = self.script.beats["B09.1"], self.script.beats["B09.2"]
        dur = sum(self.speech(b.text, b.voice(self.base_voice)).duration for b in (b1, b2)) + 0.25 + 1.2
        probe = fresh()
        ids0 = {c.id for c in probe.cars}
        for _ in range(int(round(dur * 30))):
            probe.run(1 / 30)
        cand = [c for c in probe.cars if c.id in ids0 and probe.link(c) == "narrow_top"]
        best = min(cand, key=lambda c: abs(probe.local(c)[1] - END_LS))
        tr = fresh()
        mine = next(c for c in tr.cars if c.id == best.id)
        tr.make_you(mine)

        fleet = K.Fleet()
        live = m.Group()
        self.add(fleet.group, live)

        # S08's last frame on paper, dissolving away
        pv = PP.View()
        sheet = PP.sheet(w=52.0, h=17.0, cx=4.0)
        self.pin(sheet)
        pv.watch(sheet)
        pv.set(HERO[0], (HERO[1], HERO[2]))
        labs = []
        for s, c, fs, b, p in (
                ("the best possible plan", MUTED, 28, False, (None, ROW_Y["best"] + 0.52)),
                ("could a new road make it twice as slow?", MUTED, 28, False, (None, ROW_Y["twice"] + 0.52)),
                ("our town, with the shortcut", MUTED, 28, False, (None, ROW_Y["town"] + 0.52)),
                ("65", INK, 40, True, (X(65) + 0.45, ROW_Y["best"] + 0.52)),
                ("87", JAM, 40, True, (X(WALL) + 0.6, ROW_Y["twice"])),
                ("80", JAM, 40, True, (X(80) - 1.05, ROW_Y["town"] + 0.52)),
                ("never more than", JAM, 32, True, ("w", 1.75)), ("a third slower", JAM, 32, True, ("w", 1.33)),
                ("for roads that slow down", MUTED, 22, False, ("w", 0.93)),
                ("steadily as they fill", MUTED, 22, False, ("w", 0.65))):
            it = Item(PP.T(s, c, fs, bold=b))
            x, y = p
            if x is None:
                x = S8.X0 + it.mob.width / 2
            elif x == "w":
                x = X(WALL) + 0.25 + it.mob.width / 2
            it.show([x, y, 0.0])
            labs.append(it)
        self.pin(*[it.mob for it in labs])
        draw = m.VGroup()
        self.pin(draw)
        paper_a = Keys(1.0)

        ev = {}
        E = lambda k: ev.get(k, 1e9)
        st = {"last": 0.0, "a": None, "cam_s": None, "wide": None}

        def you_xy():
            x, y, _ = tr.pose(mine)
            return x, y

        def camera(t):
            # 1. at the shut barrier by A, a slow push down the closed road
            k1 = (t - E("start")) / max(E("remember") - E("start"), 1.0)
            e1 = lerp((-4.3, 4.4, 1.5), (-3.8, 3.9, 1.35), min(k1, 1.0))
            p1 = (e1, np.array([0.7, -0.7, 0.15]), 44.0)
            # 2. 'remember this little town': a slow crane up and back over the whole town
            drift = 0.12 * max(t - E("remember") - 4.0, 0.0)  # a slow glide on while the town flows
            p2 = (np.array([-13.0 + drift, 12.0 - drift, 11.5 - 0.5 * drift]), np.array([-1.0, -0.5, 0.0]), 44.0)
            k2 = ease((t - E("remember")) / 4.0)
            pose = tuple(lerp(a_, b_, k2) for a_, b_ in zip(p1, p2))
            # 3. 'got home later': down to frame 0's chase pose behind your car
            x, y = you_xy()
            if st["cam_s"] is None:
                st["cam_s"] = x
            st["cam_s"] += (x - st["cam_s"]) * 0.12
            p3 = chase(st["cam_s"], toy.H[1])
            k3 = ease((t - E("down")) / max(E("land") - E("down"), 0.5))
            if k3 > 0:
                pose = tuple(lerp(a_, b_, k3) for a_, b_ in zip(pose, p3))
                # rise a little mid-way so the lens clears the gantry and the roofs
                pose[0][2] += 2.0 * np.sin(np.pi * k3) * (1 - k3)
            if float(paper_a(t)[0]) > 0.999:  # under the opaque paper: look at the sky (nothing pokes through)
                pose = (np.array([0.0, 0.0, 2.0]), np.array([0.0, 0.001, 100.0]), 27.0)
            K.place(self, *pose)

        def board(t):
            if E("later") <= t < E("later") + 0.55:
                return K.trip_board("TRIP MINUTES", ((("80", RED),),))
            pulse = E("later") + 0.55 <= t < E("later") + 1.1
            return K.trip_board("TRIP MINUTES", (K.sum_row(cc="#FFD27A" if pulse else WHT),))

        def tick(mob, dt):
            t = self.time
            step = max(t - st["last"], 0.0)
            if step > 0:
                tr.run(step)
            fleet.update(tr.poses())
            if float(paper_a(t)[0]) > 0.02:  # car shadows draw over the paper: keep them out until it is gone
                fleet.shadow.points = fleet.shadow.points - np.array([0.0, 0.0, 80.0])
            lamp = t >= E("closes") and int((t - E("closes")) * 2) % 2 == 0
            kids = [memo(PR.booms, 0.0, 0.0, bool(lamp)), board(t),
                    memo(K.street_sign, "narrow_top", 20), memo(K.street_sign, "narrow_bot", 20)]
            if float(paper_a(t)[0]) <= 0.02:
                kids.append(zero)
            # 'the smart choice': a white streak runs down the old shortcut and dies at the barrier
            k = (t - E("smart")) / 0.9
            if 0 <= k < 1.3:
                head = 1.0 + 3.0 * min(k, 1.0)
                tail = head - 2.0 * (1.0 - max(k - 1.0, 0.0) / 0.3)
                kids.append(PR.ribbon(r_sc.p, tail, head, 0.3, "#FFFFFF", 0.035))
            mob.remove(*mob.submobjects)
            mob.add(*kids)
            camera(t)
            # the paper dissolves
            a = float(paper_a(t)[0])
            if st["a"] != round(a, 3):
                st["a"] = round(a, 3)
                fade([sheet] + [it.mob for it in labs], a)
                draw.remove(*draw.submobjects)
                if a > 0.005:
                    draw.add(*bars_kids(a))
                if a <= 0.005:
                    for it in labs:
                        it.show(None)
            st["last"] = t

        # ── B09.1 ────────────────────────────────────────────────────────────────────
        w = self._words("B09.1")
        ev.update(start=self.time, closes=w[6] - 0.1, remember=w[15], smart=w[24], down=w[31], later=w[33])
        paper_a.to(self.time + 0.3, 1.2, 0.0)
        live.add_updater(tick)
        tick(live, 0.0)
        self.beat("B09.1")

        # ── B09.2 ────────────────────────────────────────────────────────────────────
        w = self._words("B09.2")
        ev["land"] = w[-1] + 0.3
        self.beat("B09.2", hold=1.2)
        live.clear_updaters()
        self.save_state(traffic=tr.dump(), light="late")

    def _words(self, beat):
        w, end = K.cues(self, beat)
        n = len(self.script.beats[beat].text.split())
        if len(w) != n:
            print(f"warning: {beat} has {len(w)} voiced words, {n} in the script")
        return w + [end] * max(0, n - len(w))
