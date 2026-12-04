"""S02 · The apple (B02.1-B02.3): Kneller's Newton framed in the dusk sky over the farmhouse, the
apple falling for real; the head-bonk myth as a cartoon, struck out in magenta and rewound (the
apple climbs back to its stem along cyan dots); then the pull becomes a gold dotted line climbing
from the apple past the treetop and the clouds to the Moon, ending on the HeroS02 picture (the
apple hanging in front of the Moon, seen from below) and a push into the Moon until it fills the
frame (S03 starts on the space Moon at the same size, crossfading from this last frame).
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from common import (APPLE_R, HA_FALL_T, HERO_APPLE, HOUSE, L0, MOON_DIR, MOON_DIST, MOON_DRIFT, MOON_R, O, P,  # noqa: E402
                    Q, STEM_END, Beats, Driver, Live, Orchard, Prop, bump, clamp, dot_arrow, dots_sized,
                    eyecam_from_state, fade, far_line_dots, in_cubic, in_quad, io_cubic, lerp, moon_center, out_back,
                    out_quad, out_quart, ramp, rgb, rot, smooth, unit)

HA0 = HERO_APPLE
MEDIA = Path(__file__).resolve().parents[1] / "assets" / "media"
_hn = np.array([np.sin(HOUSE["yaw"]), -np.cos(HOUSE["yaw"]), 0.0])  # the farmhouse front normal
HOUSE_C = np.array(HOUSE["center"], float)
E_FARM = HOUSE_C + _hn * 30 + np.array([0, 0, 2.0])
HOUSE_LOOK = HOUSE_C + np.array([0, 0, 7.5])
PORTRAIT_C = HOUSE_C + _hn * 2.0 + np.array([0, 0, 13.6])
E_TREE = np.array([0.3, -7.8, 1.75])
GAG = np.array([0.45, -3.55, 0.0])  # the gag's stand-in stands beside the apple's landing spot
SWAP_DIAM = 9.0  # the Moon fills the width (8 u) at the end


def flat(V, F, color):
    return P.mesh(np.asarray(V, float), np.asarray(F), colors=np.r_[rgb(color), 1.0], lit=False)


def portrait(normal):
    """Kneller's Newton (public domain) as a framed canvas in the dusk sky, 4.4 x 5.5 m, unlit."""
    im = Image.open(MEDIA / "portrait" / "kneller_newton_1689.jpg").convert("RGBA")
    w, h = im.size
    im = im.crop((0, 0, w, int(w * 5 / 4)))
    tex = np.array(im)
    tex[..., :3] = (tex[..., :3] * 0.92).astype(np.uint8)
    tex.flags.writeable = False
    n = unit(normal)
    right = unit(np.cross([0, 0, 1.0], n))
    up = np.cross(n, right)
    cw, ch = 4.4, 5.5
    V = np.array([PORTRAIT_C + right * cw / 2 * a + up * ch / 2 * b for a, b in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
    uv = np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float)
    g = m.Group(P.mesh(V, np.array([[0, 1, 2], [0, 2, 3]]), uvs=uv, texture=tex, lit=False))
    t = 0.25
    for (a0, b0, a1, b1) in [(-cw / 2 - t, ch / 2, cw / 2 + t, ch / 2 + t), (-cw / 2 - t, -ch / 2 - t, cw / 2 + t, -ch / 2),
                             (-cw / 2 - t, -ch / 2, -cw / 2, ch / 2), (cw / 2, -ch / 2, cw / 2 + t, ch / 2)]:
        Vq = [PORTRAIT_C + n * 0.02 + right * x + up * y for x, y in [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]]
        g.add(flat(Vq, [[0, 1, 2], [0, 2, 3]], "#4A3426"))  # dark walnut (gold means pull)
    return g


def fan(center, pts2, right, up, color, back=0.0, n=None):
    V = [center + right * x + up * y - n * back for x, y in pts2]
    cen = np.mean(V, 0)
    Vs = np.vstack([cen, V])
    k = len(V)
    F = [[0, 1 + i, 1 + (i + 1) % k] for i in range(k)]
    F += [[0, 1 + (i + 1) % k, 1 + i] for i in range(k)]  # both sides
    return flat(Vs, F, color)


def silhouette(normal):
    """Generic head-and-shoulders cut-out (no face): flat night-blue with a thin moonlit rim."""
    n = unit(normal)
    right = unit(np.cross([0, 0, 1.0], n))
    up = np.array([0, 0, 1.0])
    ang = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    head = np.c_[0.17 * np.cos(ang), 1.5 + 0.2 * np.sin(ang)]
    ys = np.linspace(0, 1.32, 12)
    half = 0.45 - 0.08 * (ys / 1.32) ** 3 - 0.27 * np.clip((ys - 1.05) / 0.27, 0, 1) ** 0.7
    body = np.r_[np.c_[-half, ys], np.c_[half[::-1], ys[::-1]]]
    sc = lambda p, s, c: (p - c) * s + c  # noqa: E731
    return m.Group(fan(GAG, sc(body, 1.04, (0, 0.66)), right, up, "#CFE0FF", 0.01, n),
                   fan(GAG, sc(head, 1.08, (0, 1.5)), right, up, "#CFE0FF", 0.01, n),
                   fan(GAG, body, right, up, "#050913", 0.0, n), fan(GAG, head, right, up, "#050913", 0.0, n))


def cartoon_apple(center, normal):
    n = unit(normal)
    right = unit(np.cross([0, 0, 1.0], n))
    up = np.cross(n, right)
    ang = np.linspace(0, 2 * np.pi, 36, endpoint=False)
    circ = lambda r: np.c_[r * np.cos(ang), r * np.sin(ang)]  # noqa: E731
    return m.Group(fan(center, circ(0.12), right, up, "#E0342F", 0.0, n),
                   fan(center + up * 0.13 + right * 0.06, circ(0.045), right, up, "#4F8A45", -0.005, n),
                   fan(center + up * 0.05 - right * 0.05, circ(0.028), right, up, "#FF8A7A", -0.006, n))


def bar(a, b, r, color):
    V, F, U = P.tube_blocks(np.array([a, b], float), lambda t: r + 0 * t, 12, 100.0)
    return P.mesh(V, F, colors=np.r_[rgb(color), 1.0], lit=False)


def cloud_plane(z=28.0, size=160.0, tint="#9FB4E6", n=24):
    tex = np.array(P.cloud_alpha(), dtype=np.uint8).copy()
    tex[..., :3] = (tex[..., :3].astype(float) * rgb(tint)).astype(np.uint8)
    tex[..., 3] = (tex[..., 3].astype(float) * 0.8).astype(np.uint8)
    tex.flags.writeable = False
    xs = np.linspace(-size / 2, size / 2, n + 1)
    Xg, Yg = np.meshgrid(xs, xs, indexing="ij")
    V = np.stack([Xg.ravel(), Yg.ravel() + 20, np.full(Xg.size, z)], 1)
    uv = np.stack([Xg.ravel() / size + 0.5, Yg.ravel() / size + 0.5], 1)
    F = P.grid_faces(n + 1, n + 1)
    return P.mesh(V, np.vstack([F, F[:, ::-1]]), uvs=uv, texture=tex, lit=False)


class S02Apple(ks.Short3D):
    def construct(self):
        st = self.load_state("S01Hook")
        tg0 = st["t_global"]
        orc = Orchard(self)
        B = Beats(self, ["B02.1", "B02.2", "B02.3"])
        w = B.w
        az = lambda t: MOON_DRIFT * (tg0 + t)  # noqa: E731

        cam = eyecam_from_state(self, st)
        fd = st["fd"]
        # ── B02.1: tilt down and over to the farmhouse (telephoto), whip back to the tree ──
        t_newton, t_farm = w("B02.1", "newton"), w("B02.1", "farm")
        t_with, t_fall = w("B02.1", "watching"), w("B02.1", "falling")  # whip back on 'watching'
        z_farm = 5.2 * np.linalg.norm(HOUSE_LOOK - E_FARM) / (11.0 * fd)  # the house ~5 u wide
        t_at = min(t_newton + 0.6, t_farm)  # at the farmhouse as the portrait fades in on 'Newton'
        cam.to(0.15, t_at - 0.15, io_cubic, eye=E_FARM, look=HOUSE_LOOK + [0, 0, 1.5], scr=np.array([0.0, 0.0]),
               zoom=z_farm)
        cam.to(t_at, t_with - t_at, lambda x: x, zoom=z_farm * 1.05)  # slow push until 'watching'
        z_tree = 3.0 * np.linalg.norm(HA0 - E_TREE) / (0.6 * fd)  # ~0.6 m around the apple = 3 u
        cam.to(t_with - 0.05, 0.7, io_cubic, eye=E_TREE, look=HA0, scr=np.array([0.0, 0.9]), zoom=z_tree)

        ha = Prop(orc.ha)
        t_snap = t_fall + 0.12
        t_land = t_snap + HA_FALL_T

        def ha_pos(t):
            if t < t_snap:
                return HA0.copy()
            if t < t_land:
                return HA0 - [0, 0, 0.5 * 9.81 * (t - t_snap) ** 2]
            return L0.copy()

        cam.to(t_snap + 0.1, t_land + 0.4 - t_snap, io_cubic,
               look=lambda t: np.array([HA0[0], HA0[1], max(ha_pos(t - 0.15)[2], 0.9)]), scr=np.array([0.0, 0.0]))

        # ── B02.2: the gag ──
        b2 = B.t0["B02.2"]
        t_no, t_hit, t_head = w("B02.2", "no"), w("B02.2", "hit"), w("B02.2", "head")
        cam.to(b2 - 0.1, t_no + 0.1 - (b2 - 0.1), out_quart, look=GAG + [0, 0, 1.1], scr=np.array([0.0, 0.6]),
               eye=E_TREE + np.array([0.3, 0.4, 0.0]), zoom=z_tree * 0.4)
        cam.shake(t_hit + 0.02, 0.05, hz=14, decay=0.08)
        t_tip = t_head + 0.33
        t_rew = t_tip + 0.12
        t_rew1 = t_rew + 0.45

        # ── B02.3: the gold dotted pull line climbs to the Moon ──
        b3 = B.t0["B02.3"]
        t_pulls, t_down = w("B02.3", "pulls"), w("B02.3", "down")
        t_how = w("B02.3", "how")
        t_tree, t_clouds, t_moon = w("B02.3", "treetop"), w("B02.3", "clouds"), w("B02.3", "moon")
        t_hold, t_end = B.t1["B02.3"], B.end
        cam.to(t_rew - 0.05, b3 + 0.6 - t_rew + 0.05, out_quart, look=HA0, scr=np.array([0.0, -0.4]), eye=E_TREE,
               zoom=z_tree * 0.8)
        mc_end = moon_center(az(t_end))
        mdir = unit(mc_end - HA0)
        E_HERO2 = HA0 - mdir * 2.6 + np.array([0, 0, 0.25])
        top = HA0 + mdir * (4.8 - HA0[2]) / mdir[2]
        cloud_pt = HA0 + mdir * (28.0 - HA0[2]) / mdir[2]
        L_moon = np.linalg.norm(mc_end - HA0) - MOON_R * 1.05
        E_up = lerp(E_TREE, E_HERO2, 0.5) + np.array([0, 0, 0.3])
        cam.to(t_how - 0.3, t_tree - (t_how - 0.3), io_cubic, eye=E_up, look=top, scr=np.array([0.0, 0.8]), zoom=1.3)
        cam.to(t_tree + 0.1, t_clouds - t_tree, io_cubic, look=cloud_pt, scr=np.array([0.0, 1.2]))
        # 'The Moon?': the camera sinks under the line and frames apple, line and Moon in one picture
        E_end = lerp(E_up, E_HERO2, 0.45)
        d_m = np.linalg.norm(mc_end - E_end)
        cam.to(t_clouds + 0.1, t_moon + 0.1 - (t_clouds + 0.1), out_quart, eye=E_end, look=lambda t: moon_center(az(t)),
               scr=np.array([-0.2, 3.0]), zoom=1.5)
        # HOLD: push into the Moon (eye fixed) until the disc overfills the width: the swap frame
        z_swap = SWAP_DIAM * d_m / (2 * MOON_R * fd)
        cam.to(t_hold, t_end - t_hold, in_cubic, scr=np.array([0.0, 0.6]), zoom=z_swap)

        # ── objects ──
        port = portrait(unit(E_FARM - PORTRAIT_C))
        sil = silhouette(unit(E_TREE - GAG))
        Psil = Prop(sil)
        capple_c = GAG + np.array([0.0, 0.0, 1.85])
        capple = cartoon_apple(capple_c, unit(E_TREE - GAG))
        Pca = Prop(capple)
        clouds = cloud_plane()
        Pcl = Prop(clouds)
        stars = P.star_card(E_end + mdir * 440, E_end, 140.0, alpha=True)  # telephoto sky for the push
        cr = unit(np.cross([0, 0, 1.0], unit(E_TREE - GAG)))  # screen-ish right at the gag
        strokes, strike, trail, garrow, gline, marks = Live(), Live(), Live(), Live(), Live(), Live()
        self.add(port, sil, capple, clouds, stars, strokes, strike, trail, garrow, gline, marks)
        for mob in (port, sil, capple, clouds, stars):
            fade(mob, 0.0)
        line_pts, line_r = far_line_dots(HA0 + mdir * 0.09, mdir, L_moon, 0.018, 0.1, 4.0)
        line_s = np.linalg.norm(line_pts - HA0, axis=1)
        L_top, L_cloud = np.linalg.norm(top - HA0), np.linalg.norm(cloud_pt - HA0)
        gag_axis_pt = GAG.copy()
        drv = Driver(self)

        @drv
        def _(t):
            cam.apply(t)
            k_dusk = ramp(t, t_newton, 0.8, smooth) * (1 - ramp(t, b2, 0.6, smooth))
            orc.key.intensity = 2.0 * 3600 * lerp(1.0, 0.85, k_dusk)
            for wl in orc.windows:
                wl.intensity = 2.0 * (1 + 0.4 * ramp(t, t_farm - 0.8, 0.8) * (1 - ramp(t, b2, 0.6)))
            self.camera.exposure = 1.4 - 0.1 * k_dusk + 0.1 * ramp(t, t_hold, t_end - t_hold, in_quad)
            self.camera.bloom = 0.05 + 0.06 * ramp(t, t_hold + 0.3, t_end - t_hold - 0.3, in_quad)
            orc.live(tg0 + t, az_off=az(t))
            # the HeroS02 light (warm fill + moonlit rim) comes up as the camera drops under the apple
            fade(stars, ramp(t, t_hold, 0.6))
            # clouds: drift; visible from 'how high'
            Pcl.pose(off=(0.4 * t, 0, 0))
            fade(clouds, 0.5 * ramp(t, t_how, 1.5) * (1 - ramp(t, t_moon, 0.6)))
            # portrait: fades in on 'Newton', settles 0.3 m; leaves with the whip
            kp = ramp(t, t_newton, 0.8, smooth) * (1 - ramp(t, t_with, 0.3))
            fade(port, kp)
            # the hero apple: real-time fall, the gag's rewind, the tug on 'pulls'/'down'
            if t < t_rew:
                pos = ha_pos(t)
                sq = 0.85 if t_land <= t < t_land + 0.066 else 1.0
                if t_land + 0.066 <= t < t_land + 0.25:
                    u = (t - t_land - 0.066) / 0.184
                    pos = pos + [0, 0, 0.12 * u * (1 - u)]
                ha.pose(off=pos - HA0, S=np.array([1.1 if sq < 1 else 1, 1.1 if sq < 1 else 1, sq]),
                        about=pos - [0, 0, APPLE_R])
                now = pos
            elif t < t_rew1:
                k = io_cubic(clamp((t - t_rew) / (t_rew1 - t_rew)))
                now = lerp(L0, HA0, k)
                ha.pose(off=now - HA0)
            else:
                tug = 0.03 * (bump(t, t_pulls, 0.08, 0.3, out_back(1.2)) + bump(t, t_down, 0.08, 0.3, out_back(1.2)))
                ha.pose(off=(0, 0, -tug))
                now = HA0
            # rewind: cyan dots stay below the climbing apple (where it came from), then fade
            if t_rew <= t < t_rew1 + 0.4:
                fd_ = 1 - clamp((t - t_rew1) / 0.4)
                trail.show((round(float(now[2]), 2), round(fd_, 2)), lambda: P.dotted(
                    np.array([L0 + [0, 0, APPLE_R * 1.2], now - [0, 0, APPLE_R * 1.6]]), 0.012, Q("path"), 0.07,
                    opacity=fd_) if now[2] - L0[2] > 0.2 else None)
            else:
                trail.show(None, None)
            # gag: silhouette pops on 'no', cartoon apple drops, BONK on 'hit', freeze on 'head', tips over
            ksil = ramp(t, t_no - 0.05, 0.3, out_back(1.2))
            dip = -0.08 * bump(t, t_hit, 0.05, 0.25, out_back(2.0))
            frozen = t >= t_head
            tip = ramp(t, t_tip, 0.35, in_quad)
            Rtip = rot(cr, -tip * 1.3) if tip > 0 else None
            Psil.pose(off=(0, 0, -1.7 * (1 - ksil) + (dip if not frozen else 0)), R=Rtip, about=gag_axis_pt)
            fade(sil, (1.0 if ksil > 0 else 0.0) * (1 - tip))
            if t < t_hit - 0.3:
                zc, sq, a_ca = 2.6, 1.0, 0.0
            elif t < t_hit:
                zc, sq, a_ca = 2.6 - 0.75 * in_quad((t - (t_hit - 0.3)) / 0.3), 1.0, 1.0
            else:
                a = min(t, t_head) - t_hit
                tb = max(t_head - t_hit, 0.3)
                zc, sq, a_ca = 1.85 + 0.45 * 4 * (a / tb) * (1 - a / tb), (0.6 if a < 0.07 else 1.0), 1.0
            if tip > 0:
                Pca.pose(off=(0, 0, zc - 1.85), R=Rtip, about=gag_axis_pt)
            else:
                Pca.pose(off=(0, 0, zc - 1.85), S=np.array([1 / sq ** 0.5, 1 / sq ** 0.5, sq]),
                         about=capple_c - [0, 0, 0.12])
            fade(capple, a_ca * (1 - tip))
            # impact strokes (cartoon)
            ks_ = bump(t, t_hit, 0.05, 0.3)
            strokes.show(None if ks_ <= 0 else round(ks_, 2), lambda: m.Group(*[
                bar(capple_c + d * 0.17, capple_c + d * (0.17 + 0.18 * ks_), 0.012, "#FFFFFF")
                for d in (unit(cr + [0, 0, 0.6]), unit(-cr + [0, 0, 0.6]), np.array([0, 0, 1.0]))]))
            # magenta strike-through
            kst = ramp(t, t_head + 0.02, 0.25, out_quart)
            c0 = GAG + [0, 0, 1.25]
            a0, a1 = c0 - cr * 1.13 + [0, 0, 1.13], c0 + cr * 1.13 - [0, 0, 1.13]
            if tip > 0:
                a0r = gag_axis_pt + rot(cr, -tip * 1.3) @ (a0 - gag_axis_pt)
                a1r = gag_axis_pt + rot(cr, -tip * 1.3) @ (a1 - gag_axis_pt)
            else:
                a0r, a1r = a0, lerp(a0, a1, kst)
            strike.show(None if kst <= 0 or tip >= 1 else (round(kst, 3), round(tip, 2)),
                        lambda: bar(a0r, a1r, 0.04, Q("whatif")))
            # B02.3: the gold pull arrow under HA on 'pulls'
            kga = ramp(t, t_pulls - 0.1, 0.4, out_quad)
            fga = 1 - ramp(t, t_how, 0.4)
            garrow.show(None if kga <= 0 or fga <= 0 else (round(kga, 3), round(fga, 2)), lambda: dot_arrow(
                HA0 - [0, 0, 0.12], HA0 - [0, 0, 0.12 + 0.45 * kga], Q("pull"), 0.011, 0.055, 0.07, 0.03,
                opacity=fga))
            # the gold dotted line: apple -> treetop (on 'how high...reach') -> clouds -> Moon
            L_now = (L_top * ramp(t, t_how + 0.1, t_tree - t_how - 0.1, io_cubic)
                     + (L_cloud - L_top) * ramp(t, t_clouds - 0.4, 0.6, io_cubic)
                     + (L_moon - L_cloud) * ramp(t, t_moon - 0.6, 0.7, in_quad))
            n_on = int(np.searchsorted(line_s, L_now))
            # the line fades while the camera pushes into the Moon
            f_line = 1 - ramp(t, t_hold + 0.2, 0.6)
            gline.show(None if n_on == 0 or f_line <= 0 else (n_on, round(f_line, 2)),
                       lambda: dots_sized(line_pts[:n_on], line_r[:n_on], Q("pull"), opacity=f_line))
            # landmark beads pop as the line reaches the treetop and the clouds
            beads = []
            for pt, t_at, s_at in ((top, t_tree, L_top), (cloud_pt, t_clouds + 0.2, L_cloud)):
                kb = bump(t, t_at, 0.12, 0.5, out_back(1.6))
                if kb > 0:
                    beads.append((pt, 0.018 * (1 + s_at / 4.0) * (1 + 1.6 * kb)))
            marks.show(tuple((round(r, 4)) for _, r in beads) or None,
                       lambda: dots_sized([p for p, _ in beads], [r for _, r in beads], Q("pull")))

        drv.tick(0.0)
        for b in ("B02.1", "B02.2", "B02.3"):
            B.play(self, b)
        self.save_state(**cam.save(self.time), t_global=tg0 + self.time, moon_screen_diam=SWAP_DIAM)


DEG_ = np.pi / 180
