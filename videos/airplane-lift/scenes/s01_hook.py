"""S01 · Hook (B01.1, B02.1, B02.2, B01.2): the school story drawn, broken, and contradicted by a
paper plane and an upside-down jet. The first two beats are the approved motion preview
(board\\motion.py)."""

from common import (  # noqa: F401  (configures the profile: before manimgx)
    A, AS, CRUISE, D, DEG, FLOW, FRONT, HOOK, Q, RACE, T, X, LOOK, Stage, Tunnel, back, bell, between, chunks, clip,
    ks, lens, mix, np, out, ramp, smooth, span, view, vmix,
)

import manimgx as m

import fiber
import skies
from kit import three
from mesh import cam_basis

PATH_Y = -2.05  # the hook's dashed claim, in front of the wing
SKY_W = 1500  # the sky is rendered wider than the frame, so it has room to stream past


class Pose:
    """An aircraft with its vapour, moved as one: roll about the flight axis, pitch, then place."""

    def __init__(self, *parts):
        self.group = m.Group(*parts)
        self.now = (0.0, 0.0, np.zeros(3))

    def set(self, roll, pitch, at):
        r0, p0, a0 = self.now
        g = self.group
        g.shift(-a0)
        g.rotate(-p0, axis=m.UP, about_point=m.ORIGIN)
        g.rotate(-r0, axis=m.RIGHT, about_point=m.ORIGIN)
        g.rotate(roll, axis=m.RIGHT, about_point=m.ORIGIN)
        g.rotate(pitch, axis=m.UP, about_point=m.ORIGIN)
        at = np.asarray(at, float)
        g.shift(at)
        self.now = (roll, pitch, at)


class S01Hook(ks.Short3D, Stage):
    def construct(self):
        self.start()
        tunnel = Tunnel(self)
        self.claim = D.over_top(CRUISE)
        self.scatter = np.random.default_rng(11).uniform((0.0, 0.0), (1.0, 1.0), (40, 2))

        # B01.1 and B02.1 run on the video's clock, as in the approved preview
        self.run("B01.1", lambda s, dur: tunnel.show(self.opening(s)))
        t1 = self.time
        self.run("B02.1", lambda s, dur: tunnel.show(self.opening(t1 + s)))
        t2, ft = self.time, self.ft
        self.run("B02.2", lambda s, dur: tunnel.show(self.broken(s, t2, ft)))
        self.sky()
        self.finish()

    # ── B01.1 + B02.1 (t = seconds from the start of the video) ───────────────────────────
    def opening(self, t):
        u = out(span(t, 0.0, 4.0), 3)
        hook = {**HOOK, "phi": 80 - 2 * u, "theta": -74 + 4 * u, "zoom": 1.02 + 0.08 * u,
                "pin": tuple(vmix((0.45, 0.0, -0.3), (0.6, 0.0, -0.3), u))}
        s = t - 3.42  # the cross lands
        if 0 <= s < 0.18:
            hook["pin"] = (hook["pin"][0], 0.0, hook["pin"][2] + 0.09 * np.sin(2 * np.pi * 14 * s) * (1 - s / 0.18))
        w = ramp(t, 4.4, 5.85)  # one swing from the 3/4 hook view to the side-on race view
        race = dict(RACE, theta=-83 + 2 * span(t, 5.85, 11.9), smoke=0.9, veil=0.72, far=0.0, span=-0.75, sheet=FRONT)
        framing = between(hook, race, w)
        flash = bell(t, 3.04, 0.07)
        marks = []
        if t < 4.7:
            marks += self.path_marks(t)
        marks += self.race(t - 4.25)
        return view(**framing, exposure=1 + 0.22 * flash, ft=3.0 + FLOW * t,
                    density=mix(1.0, 0.65, ramp(t, 6.23, 6.8)), marks=tuple(marks))

    def path_marks(self, t):
        """The "longer path" draws itself, a dot travels it, it turns red, snaps and is struck out."""
        xs, zs = self.claim
        n, y, mid = len(xs), PATH_Y, len(xs) // 2
        made = []
        if t < 2.64:
            k = int(smooth(span(t, 0.09, 1.1)) * n)
            if k > 6:
                made.append(T.dashed(xs[:k], zs[:k], LOOK.highlight, width=0.085, y=y))
            d = span(t, 1.14, 2.2)
            if 0 < d < 1:
                i = int(smooth(d) * (n - 1))
                made.append(T.marker((xs[i], zs[i]), Q("top"), r=0.13, y=y - 0.05,
                                     opacity=float(min(1, d * 8, (1 - d) * 8))))
        elif t < 3.0:
            s = t - 2.64
            jolt = 0.16 * np.sin(2 * np.pi * 9 * s) * np.exp(-s * 7) * np.sin(np.linspace(0, np.pi, n))
            made.append(T.dashed(xs, zs + jolt, Q("myth"), width=0.1, y=y))
        else:  # snapped: the halves fly apart into open air, then are blown up and away
            d = out(span(t, 3.0, 3.5), 3)
            gone = span(t, 4.0, 4.7)
            halves = [(xs[: mid - 9], zs[: mid - 9] + d * np.linspace(0.0, 0.5, mid - 9)),
                      (xs[mid + 9:] + d * np.linspace(0.15, 0.35, n - mid - 9),
                       zs[mid + 9:] + d * np.linspace(0.05, 0.55, n - mid - 9))]
            if gone <= 0:
                made += [T.dashed(a, b, Q("myth"), width=0.1, y=y) for a, b in halves]
            else:  # every piece rises as it goes: none passes over the wing (review_c6)
                rise = out(gone, 2)
                for h, (a, b) in enumerate(halves):
                    for j, ids in enumerate(np.array_split(np.arange(len(a)), 9)):
                        rx, rz = self.scatter[(h * 9 + j) % len(self.scatter)]
                        dx = (0.8 + 2.4 * rx if h == 0 else 2.5 + 3.5 * rx) * gone
                        dz = (2.2 + 1.6 * rz if h == 0 else 0.9 + 1.6 * rz) * rise
                        made.append(T.dashed(a[ids] + dx, b[ids] + dz, Q("myth"), width=0.09, y=y, dash=1.0,
                                             opacity=clip(1.35 * (1 - gone))))
        if t >= 3.42:
            grow = back(span(t, 3.42, 3.66))
            gone = span(t, 4.0, 4.7)
            size = 0.85 * (1.9 - 0.9 * grow)
            made.append(T.cross((xs[mid] - 0.1 + 3.5 * gone, zs[mid] + 0.55 + 1.2 * gone), size, Q("myth"),
                                width=0.15 * size / 0.85, y=y - 0.1, opacity=clip(1.5 * (1 - gone))))
        return made

    def race(self, s):
        """The marks at `s` seconds into B02.1: two packets meet the nose, part, draw their routes
        and reach the finish line together."""
        if s < 2.84:
            return []
        marks, f = [], span(s, 3.48, 6.96)
        come = out(span(s, 2.84, 3.48), 2)
        for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
            xs, zs = D.story_path(CRUISE, side)
            k = int(f * (len(xs) - 1))
            if k > 4:
                marks.append(T.dashed(xs[: k + 1], zs[: k + 1], colour, width=0.055, dash=0.2, gap=0.14,
                                      y=FRONT - 0.2, opacity=0.8))
            at = (xs[k] - 1.6 * (1 - come), zs[k] + side * 0.16 * (1 - come))
            ping = bell(s, 7.02, 0.1)
            marks.append(T.marker(at, colour, r=float(0.17 * (1 + 0.6 * ping)), y=FRONT - 0.3 - 0.01 * side,
                                  opacity=float(min(1.0, 4 * come + 0.01))))
        if s >= 5.49:
            fall = 2.6 * (1 - back(span(s, 5.49, 5.95), 1.2))
            z = np.linspace(CRUISE.tail.imag - 2.0, CRUISE.tail.imag + 1.55, 60) + fall
            marks.append(T.dashed(np.full_like(z, CRUISE.tail.real + 0.04), z, Q("myth"), width=0.085, dash=0.24,
                                  gap=0.16, y=FRONT - 0.15))
        return marks

    # ── B02.2: it doesn't happen ──────────────────────────────────────────────────────────
    def broken(self, s, t0, ft0):
        punch = out(span(s, 1.85, 2.05), 3)
        theta = -81.0 + 0.0 * s
        framing = dict(RACE, theta=theta, zoom=1.14 + 0.09 * punch)
        ft = ft0 + FLOW * min(s, 1.01)  # everything freezes on "Except", the smoke too
        x_end = CRUISE.tail.real + 0.04
        marks = []
        rng = np.random.default_rng(3)
        crack = span(s, 1.67, 1.85)
        fly = max(s - 1.85, 0.0)
        rush = max(s - 2.35, 0.0)
        pieces = []  # (x, z, colour, width)
        for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
            xs, zs = D.story_path(CRUISE, side)
            pieces += [(a, b, colour, 0.055, 0.8 + 0.2 * ramp(s, 0.04, 0.3), side) for a, b in chunks(xs, zs, 12)]
        z = np.linspace(CRUISE.tail.imag - 2.0, CRUISE.tail.imag + 1.55, 60)
        pieces += [(a, b, Q("myth"), 0.085, 1.0, 1 if b.mean() > CRUISE.tail.imag else -1)
                   for a, b in chunks(np.full_like(z, x_end), z, 10)]
        for a, b, colour, width, opacity, side in pieces:
            jit = rng.normal(0, 1, 2)
            nose_end = a.mean() < CRUISE.nose.real + 1.6  # there the wing bulges downstream: go straight out
            vel = np.array([rng.uniform(-0.6, 0.1) if nose_end else rng.uniform(0.2, 1.2),
                            side * rng.uniform(1.6, 2.7) if side > 0 else side * rng.uniform(1.1, 2.0)])
            turn = rng.uniform(-7.0, 7.0)
            cx, cz = a.mean(), b.mean()
            cracked = clip((crack * 6.5 - (cx - CRUISE.nose.real)) / 0.8)  # the crack runs from the nose
            ang = turn * fly * 0.6 + 0.22 * jit[0] * cracked
            ca, sa = np.cos(ang), np.sin(ang)
            px = cx + ca * (a - cx) - sa * (b - cz)
            pz = cz + sa * (a - cx) + ca * (b - cz)
            go = 1 - np.exp(-5.5 * fly)  # every piece leaves on its own side: none crosses the wing
            dx = 0.07 * jit[0] * cracked + vel[0] * go * 0.8 + 14.0 * rush**2
            dz = 0.07 * side * abs(jit[1]) * cracked + vel[1] * go * 0.75
            if rush <= 0:  # the debris stays clear of the button rail until it is blown away
                dx = min(dx, x_end + 0.1 - px.max()) if px.max() + dx > x_end + 0.1 else dx
            if fly > 0:
                marks.append(T.dashed(px + dx, pz + dz, colour, width=width, dash=1.0, y=FRONT - 0.2, opacity=opacity))
            else:
                marks.append(T.dashed(px + dx, pz + dz, colour, width=width, dash=0.2, gap=0.14 * (1 - 0.5 * cracked),
                                      y=FRONT - 0.2, opacity=opacity))
        pulse = bell(s, 0.16, 0.09) + bell(s, 0.52, 0.09)
        for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
            xs, zs = D.story_path(CRUISE, side)
            go = 1 - np.exp(-3.2 * fly)
            at = (xs[-1] - 0.35 * go + 14.0 * rush**2, zs[-1] + side * 0.9 * go)
            marks.append(T.marker(at, colour, r=float(0.17 * (1 + 0.75 * pulse)), y=FRONT - 0.3 - 0.01 * side))
        if s >= 2.21:
            grow = back(span(s, 2.21, 2.45))
            size = 1.7 * (1.9 - 0.9 * grow)
            marks.append(T.cross((x_end - 0.15 + 14.0 * max(s - 2.55, 0.0) ** 2, CRUISE.tail.imag - 0.05), size,
                                 Q("myth"), width=0.18 * size / 1.7, y=FRONT - 0.35))
        return view(**framing, exposure=1 + 0.22 * bell(s, 2.27, 0.06), ft=ft, density=0.65, marks=tuple(marks))

    # ── B01.2: two things everyone has seen ───────────────────────────────────────────────
    def sky(self):
        self.clear_set()
        cam = lens(self)
        pin = np.array([0.15, 0.0, -0.2])
        screen = np.array([-0.35, 0.65, 0.0])
        self.set_camera_orientation(phi=64 * DEG, theta=-112 * DEG, zoom=1.28, focal_distance=30)
        three.pin_to_screen(self, lambda: pin, screen)
        skies.flight_lights(self, "open", -110)
        card = skies.backdrop(self, "open", depth=15.0, size=(SKY_W, 1920))
        uv0 = card.uvs.copy()

        dart_air, jet_air = AS.dart_vapour(), AS.jet_vapour()
        dart = Pose(A.paper_plane(), *[v[0] for v in dart_air])
        jet = Pose(A.jet(), *[v[0] for v in jet_air])
        dart.set(0.0, 8 * DEG, (14.0, 0, 0))
        jet.set(0.0, 0.0, (16.0, 0, 0))
        self.add(card, dart.group, jet.group)

        def flow_(sheets, t):
            for mob, seed, kw in sheets:
                tex = fiber.veil_texture.__wrapped__(seed=seed, w=512, h=192, phase=1.7 * t, **kw)
                mob.paint = mob.paint.but(texture=tex)

        def frame_(s, dur):
            swing = ramp(s, 3.2, 3.75)
            phi = mix(64, 76, swing)
            theta = mix(-112 + min(s, 3.2) * 1.2, -108, swing)
            zoom = mix(1.28, 1.05, swing)
            pin[:] = vmix((0.15, 0.0, -0.2), (0.0, 0.0, 0.0), swing)
            screen[:] = vmix((-0.35, 0.65, 0.0), (-0.18, 0.6, 0.0), swing)
            cam.phi_tracker.set_value(phi * DEG)
            cam.theta_tracker.set_value(theta * DEG)
            cam.zoom_tracker.set_value(zoom)
            cam.frame.update(0)  # follow the pin before the sky card is placed
            right, up, fwd = cam_basis(phi, theta)
            f, depth = 30.0, 15.0
            c = cam.frame.get_center() + fwd * depth
            k = (f + depth) / f / zoom * 1.004
            hw, hh = m.config.frame_width / 2 * k, m.config.frame_height / 2 * k
            card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh, c + right * hw - up * hh,
                                    c - right * hw - up * hh])
            # the clouds stream past: a wide, slightly magnified sky, its window moving (in 1080ths)
            left = 60 + 370 * (1 - clip(s / 5.9)) + 45 * (1 - out(span(s, 0.0, 0.45), 3))
            card.uvs = uv0 * np.array([972 / SKY_W, 0.96]) + np.array([left / SKY_W, 0.02])

            # the dart: sweeps in with the new sky, bobs and banks, tips up, and flies on
            come = out(span(s, 0.0, 1.35), 3)
            go = span(s, 3.0, 3.55) ** 2.2
            climb = ramp(s, 2.05, 2.75)
            at = np.array([11.0 * (1 - come) - 13.0 * go, 0.0, 0.12 * np.sin(2 * np.pi * 0.8 * s) + 0.55 * climb])
            roll = 12 * DEG * np.sin(2 * np.pi * 0.45 * s + 0.6) * (1 - 0.5 * climb)
            dart.set(roll, (3 + 5 * come + 7 * climb) * DEG, at)
            # the jet: shoots in, rolls onto its back on the words, holds it
            come = out(span(s, 3.3, 4.0), 3)
            drift = -0.35 * span(s, 4.0, 5.9)
            over = ramp(s, 3.91, 4.77)
            jet.set(np.pi * over, 0.0, np.array([15.0 * (1 - come) + drift, 0.0, 0.05 * np.sin(2 * np.pi * 0.9 * s)]))
            if s < 3.6:
                flow_(dart_air, s)
            if s > 3.2:
                flow_(jet_air, s)

        self.run("B01.2", frame_)
