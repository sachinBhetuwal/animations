"""S04 · Same pull (B04.1-B04.7). Space: an apple marker on top of the Earth, a gold dotted line
to the Moon ('the same pull?'), the pull at the Moon thousands of times weaker. Then the split:
the orchard panel wipes across (frames pre-rendered by board/heroes.py S04LeftAnim: the apple's
real 5 m second), narrows to the left half; on the right a near-orthographic diagram (camera cut
hidden behind the panel): the Moon's minute, its straight 'would-go' line in mint dots, its fall
in cyan dots, a gold 5 m dimension line on each side. 'Same pull': the panel covers again and
wipes away to the Earth and Moon, and the gold dots run from the apple all the way to the Moon.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from common import (VDIR, Beats, Cam, Driver, Live, LOOK, P, Prop, Q, S, Space, bump, cam_from_state, clamp,  # noqa: E402
                    dot_arrow, dots_sized, fade, in_quad, io_cubic, lerp, letter, letter_alpha, lin, out_back,
                    out_quad, out_quart, pin2d, ramp, smooth, unit)

R_E, R_MO, R_ORB = S["R"], S["moon_r"], S["moon_dist"]
DOFF = np.array([0.0, 0.0, 120.0])  # the S04 diagram, far from the space set (inside the star dome)
ZTOP, ZBOT, XM, XA = 5.25, -2.51, -1.6, 0.15  # as board S04Right (world x/z = screen x/y in the panel)
FW, FH = 8.0, 14.222
APPLE_TOP = np.array([0.0, 0.0, R_E + 0.22])  # the apple marker on top of the Earth (stylised size)


def dsize(zoom):
    u = 8.0 / 1080
    return 3.5 * u / zoom, 20 * u / zoom


class S04Check(ks.Short3D):
    def construct(self):
        st = self.load_state("S03Throw")
        tg0 = st["t_global"]
        sp = Space(self, mountain=False, light_angle=22.0)
        sp.moon_at(np.array(st["moon"]))
        ids = [f"B04.{i}" for i in range(1, 8)]
        B = Beats(self, ids)

        def w(b, *words, n=0, end=False):
            for x in words:
                try:
                    return B.w(b, x, n, end)
                except KeyError:
                    pass
            raise KeyError((b, words))

        t_same, t_apples, t_checked = w("B04.1", "same"), w("B04.1", "apple's", "apples", "apple"), w("B04.1", "checked")
        t_far, t_thousands, t_weaker = w("B04.2", "farther", "far"), w("B04.2", "3600", "thousands"), w("B04.2", "weaker")
        b3, t_second = B.t0["B04.3"], w("B04.3", "second")
        t_falls, t_metres4 = w("B04.4", "falls"), w("B04.4", "metres", "meters", "five")
        t_whole, t_minute = w("B04.5", "whole"), w("B04.5", "minute")
        t_metres6, t_too = w("B04.6", "metres", "meters", "five"), w("B04.6", "metres", "meters", end=True)
        t_numbers, t_match = w("B04.7", "sum"), w("B04.7", "predicted")  # draft 4: "That's what Newton's sum predicted"
        t_samep, t_pull = w("B04.7", "same"), w("B04.7", "law")
        t_from, t_moon7 = w("B04.7", "from"), w("B04.7", "moon")
        t_end = B.end

        moon_p = np.array(st["moon"])  # at the top of its orbit (S03 end)
        # ── cameras: space (from S03) ... cut to the diagram behind the full panel ... cut back ──
        cam = cam_from_state(self, st)
        cam.to(0.2, t_checked + 0.3, io_cubic, zoom=0.5, pin=np.array([0, 0, R_ORB * 0.5]), scr=np.array([0.0, 0.2]),
               phi=80.0)
        t_cover1 = b3 + 0.05  # panel covers the full frame
        t_cut1 = t_cover1 + 0.55
        t_split = t_cut1 + 0.05
        t_cover2 = t_samep - 0.1
        t_cut2 = t_cover2 + 0.5
        t_wipe2 = t_cut2 + 0.05
        diag = dict(phi=90.0, theta=-90.0, zoom=1.0, fd=60.0)
        space_end = dict(phi=80.0, theta=-90.0, zoom=0.62, fd=30.0)

        # ── diagram world (right panel) ──
        dmoon = P.moon(0.5, np.zeros(3), relief=6.0, face=(0, -1, 0), n=(128, 256))
        Pdm = Prop(dmoon)
        Re = 10.0
        # (3D draws over the pinned panel: keep the diagram Earth's limb in the right half only)
        dearth = P.earth(center=DOFF + np.array([8.6, 6.0, ZBOT - Re + 0.6]), lon0=-60, R=Re)
        dlight = m.SpotLight(DOFF + np.array([0, 3, -4]) + unit(np.array(S["sun"], float)) * 60, toward=DOFF + [0, 3, -4],
                             color=S["sun_color"], intensity=S["sun_i"] * 3600, radius=600, angle=26 * np.pi / 180,
                             softness=0.3)
        self.add(dlight, dearth, dmoon)
        xs = np.linspace(XM, XA, 400)
        curve = DOFF + np.c_[xs, 0 * xs, ZTOP - (ZTOP - ZBOT) * ((xs - XM) / (XA - XM)) ** 2]

        def dmoon_at(u):
            return DOFF + np.array([XM + (XA - XM) * u, 0.0, ZTOP - (ZTOP - ZBOT) * u * u])

        # ── apple marker on top of the Earth ──
        amark = P.apple(0.2, APPLE_TOP, n=(48, 80), roughness=0.4, reflectance=0.4)
        Pam = Prop(amark)
        self.add(amark)

        # ── the panel (2D, pinned) ──
        pw, ph = m.config.pixel_width, m.config.pixel_height
        fdir = VDIR / "build" / "s04_panel"
        files = sorted(fdir.glob("S04LeftAnim_*.png"), key=lambda p: float(p.stem.split("_")[1]))
        frames = [np.asarray(Image.open(f).convert("RGBA").resize((pw, ph), Image.LANCZOS)) for f in files]
        state = dict(img=None, key=None)

        def panel(fi, crop_w, x_left):
            """Frame fi, centre crop crop_w (0.5..1 of the width), left edge at x_left (frame units)."""
            key = (fi, round(crop_w, 3), round(x_left, 3))
            if key == state["key"]:
                return
            state["key"] = key
            if state["img"] is not None:
                self.remove(state["img"])
                state["img"] = None
            if x_left >= FW / 2 - 0.01 or crop_w <= 0.01:
                return
            img = frames[fi]
            cw = max(2, int(round(pw * crop_w)))
            c0 = (pw - cw) // 2
            crop = np.ascontiguousarray(img[:, c0:c0 + cw])
            crop.flags.writeable = False
            im = m.ImageMobject(crop)
            im.height = FH
            im.move_to(np.array([x_left + im.width / 2, 0, 0]))
            pin2d(self, im)
            state["img"] = im

        rule = m.Line(m.UP * 8, m.DOWN * 8, color=LOOK.highlight, stroke_width=3, stroke_opacity=0.5)
        t1 = letter("1 second", LOOK.text, 46).move_to(np.array([-FW / 4, 6.25, 0]))
        t2 = letter("1 minute", LOOK.text, 46).move_to(np.array([FW / 4, 6.25, 0]))
        g1 = letter("5 m", Q("pull"), 44).move_to(np.array([-0.85, 4.3, 0]))
        g2 = letter("5 m", Q("pull"), 44).move_to(np.array([3.4, 1.4, 0]))
        labels = [t1, t2, g1, g2]
        for lb in labels:
            pin2d(self, lb)
            letter_alpha(lb, 0.0)
        pin2d(self, rule)
        rule.set_stroke(opacity=0.0)

        lines, arrows, dl = Live(), Live(), Live()
        self.add(lines, arrows, dl)
        apple_drop_t0 = t_falls - 0.25  # panel time 0.2 = the apple lets go
        drv = Driver(self)

        @drv
        def _(t):
            # camera: space -> diagram (cut behind the panel) -> space
            if t < t_cut1:
                s = cam.apply(t)
            elif t < t_cut2:
                cam2.apply(t)
                s = cam2.last
            else:
                cam3.apply(t)
                s = cam3.last
            zoom = float(s["zoom"])
            dr, dg = dsize(zoom)
            # 3D draws over the pinned panel: hide the space set while the panel covers it
            hidden = t_cover1 - 0.47 <= t < t_wipe2  # from the first frame the panel moves in
            for mob in (sp.globe, sp.clouds, sp.moon, amark):
                fade(mob, 0.0 if hidden else 1.0)
            sp.live(tg0 + t, cam3 if t >= t_cut2 else cam, atmo_k=0.0 if hidden else 1.0)
            # apple marker pops on 'apple's'
            ka = ramp(t, t_apples - 0.1, 0.35, out_back(1.6))
            Pam.pose(S=max(ka, 1e-3), about=APPLE_TOP - [0, 0, 0.18])
            # the gold dotted line apple -> Moon: 'same pull?' (B04.1), again 'all the way' (B04.7)
            a0 = APPLE_TOP + unit(moon_p - APPLE_TOP) * 0.25
            a1 = moon_p - unit(moon_p - APPLE_TOP) * (R_MO * 1.3)
            k1 = ramp(t, t_same, 0.8, io_cubic) * (1 - ramp(t, t_far, 0.4))
            k7 = ramp(t, t_from, t_moon7 - t_from + 0.2, io_cubic)
            kk = k1 if t < t_cut1 else k7
            pulse = 1 + 0.8 * bump(t, t_checked, 0.1, 0.4) + 0.5 * bump(t, t_moon7 + 0.2, 0.1, 0.5)
            if kk > 0 and t < t_cover1 or (t >= t_cut2 and kk > 0):
                L = np.linalg.norm(a1 - a0) * kk
                lines.show((round(kk, 3), round(zoom, 2), round(pulse, 2)), lambda: P.dotted(
                    np.array([a0, a0 + unit(a1 - a0) * L]), dr * pulse, Q("pull"), dg))
            else:
                lines.show(None, None)
            # B04.2: the pull at the apple (long) and at the Moon (shrinks on 'thousands of times weaker')
            ar = []
            kp = ramp(t, t_far, 0.4) * (1 - ramp(t, t_cover1 - 0.3, 0.3))
            if kp > 0 and t < t_cover1:
                ar.append((APPLE_TOP + [0, 0, 0.15], APPLE_TOP + [0, 0, 0.15 + 1.4 * kp], Q("pull")))  # (drawn up: see below)
                Lm = lerp(1.4, 0.12, ramp(t, t_thousands, t_weaker - t_thousands + 0.4, io_cubic)) * kp
                d = -unit(moon_p)
                ar[-1] = (APPLE_TOP + [0, 0, 1.6], APPLE_TOP + [0, 0, 1.6 - 1.2 * kp], Q("pull"))
                ar.append((moon_p + d * R_MO * 1.2, moon_p + d * (R_MO * 1.2 + Lm), Q("pull")))
            arrows.show(tuple(tuple(np.round(b, 2)) for _, b, _ in ar) + (round(zoom, 2),) if ar else None,
                        lambda: m.Group(*[dot_arrow(a, b, c, dr * 1.2, dg, dr * 7, dr * 3) for a, b, c in ar]))
            # the panel: wipe in full, narrow to the left half, ... cover again, wipe out to the left
            fi = int(np.clip(round((t - apple_drop_t0) * 30), 0, len(frames) - 1))
            if t < t_cover1 - 0.45:
                panel(0, 1.0, FW / 2)  # hidden
            elif t < t_cut1:
                k = out_quart(clamp((t - (t_cover1 - 0.45)) / 0.5))
                panel(0, 1.0, lerp(-FW * 1.5, -FW / 2, k) if k < 1 else -FW / 2)
            elif t < t_cover2:
                k = io_cubic(clamp((t - t_split) / 0.45))
                panel(fi, lerp(1.0, 0.5, k), -FW / 2)
            elif t < t_cut2:
                k = io_cubic(clamp((t - t_cover2) / 0.4))
                panel(fi, lerp(0.5, 1.0, k), -FW / 2)
            else:
                k = in_quad(clamp((t - t_wipe2) / 0.45))
                panel(fi, 1.0, lerp(-FW / 2, -FW * 1.6, k))
            split = ramp(t, t_split + 0.3, 0.3) * (1 - ramp(t, t_cover2, 0.2))
            rule.set_stroke(opacity=0.5 * split)
            letter_alpha(t1, split)
            letter_alpha(t2, split)
            pl = 1 + 0.25 * bump(t, t_numbers, 0.1, 0.4) + 0.25 * bump(t, t_match, 0.1, 0.4)
            letter_alpha(g1, ramp(t, apple_drop_t0 + 1.75, 0.3) * split)
            letter_alpha(g2, ramp(t, t_too - 0.2, 0.3) * split)
            for gg, base in ((g1, np.array([-0.85, 4.3, 0])), (g2, np.array([3.4, 1.4, 0]))):
                cur = gg.height / max(gg._h0, 1e-6) if hasattr(gg, "_h0") else 1.0
                if not hasattr(gg, "_h0"):
                    gg._h0 = gg.height
                gg.scale(pl / cur)
                gg.move_to(base)
            # the diagram: Moon's minute (from 'minute'), would-go mint dots, cyan fall dots, gold drop
            u = io_cubic(clamp((t - (t_minute - 0.1)) / max(t_metres6 - t_minute + 0.3, 0.8)))
            u = clamp((t - (t_minute - 0.1)) / max(t_metres6 - t_minute + 0.3, 0.8)) ** 1.0
            Pdm.pose(off=dmoon_at(u))
            dd = []
            if t_cut1 <= t < t_cut2 + 0.1:
                ks = ramp(t, t_whole - 0.1, 0.5, out_quad)
                if ks > 0:
                    dd.append(("line", DOFF + [XM, 0, ZTOP], DOFF + [XM + (XA + 0.9 - XM) * ks, 0, ZTOP], Q("sideways")))
                if u > 0.02:
                    nn = max(2, int(400 * u))
                    pts = curve[:nn]
                    pts = pts[np.linalg.norm(pts - dmoon_at(u), axis=1) > 0.5 + 0.1]
                    if len(pts) > 1:
                        dd.append(("curve", pts, None, Q("path")))
                kd = ramp(t, t_metres6 - 0.1, 0.5, out_quad)
                if kd > 0.03:
                    dd.append(("dim", DOFF + [XA + 0.6, 0, ZTOP], DOFF + [XA + 0.6, 0, ZTOP - (ZTOP - ZBOT) * kd], None))
            dl.show(tuple((d[0], round(float(np.asarray(d[2] if d[0] != "curve" else d[1][-1]).sum()), 3)) for d in dd) or None,
                    lambda: m.Group(*[
                        P.dotted(np.array([a, b]), 0.03, c, 0.16) if kind == "line" else
                        P.dotted(a, 0.03, c, 0.16) if kind == "curve" else
                        P.dim_line(a, b, [0.13, 0, 0], 0.014)
                        for kind, a, b, c in dd]))

        cam2 = Cam(self, diag["phi"], diag["theta"], diag["zoom"], diag["fd"], DOFF.copy(), np.array([2.0, 0.0]))
        cam3 = Cam(self, space_end["phi"], space_end["theta"], space_end["zoom"], space_end["fd"],
                   np.array([0, 0, R_ORB * 0.5]), np.array([0.0, 0.0]))
        cam3.to(t_wipe2, t_end - t_wipe2, lin, zoom=0.66)
        drv.tick(0.0)
        for b in ids:
            B.play(self, b)
        self.save_state(**cam3.save(self.time), t_global=tg0 + self.time)
