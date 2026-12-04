"""S04 · Upside down (B04.1–B04.4): the flat paper plane, the wing rolled onto its back, and the
way home to frame 0."""

from common import (  # noqa: F401  (configures the profile: before manimgx)
    A, AS, CORE, CRUISE, D, DEG, DT, FLOW, FRONT, HOOK, LOOK, Q, RACE, T, Stage, Tunnel, back, bell, between, chunks,
    clip, inout, ks, lift_arrow, mix, np, out, pose, push_arrows, ramp, smooth, span, swap, view, vmix,
)

import manimgx as m

from mesh import cam_basis, tube

DART = dict(phi=76.0, theta=-80.0, zoom=1.1, focal=30.0, pin=(1.25, 0.0, 0.1), screen=tuple(CORE + [0.35, 0, 0]),
            sheet=0.04, smoke=0.85, veil=0.0, far=0.25, span=-0.75)
FLIP = dict(phi=80.0, theta=-74.0, zoom=1.2, focal=26.0, pin=(0.75, 0.0, -0.1), screen=tuple(CORE), sheet=FRONT,
            smoke=0.9, veil=0.72, far=0.0, span=-1.2)
INVERTED = dict(FLIP, phi=81.0, theta=-76.0, zoom=1.0, focal=28.0, pin=(1.35, 0.0, 0.1), smoke=0.855)
# the jet flies this far along the line from the lens to its spot: clear of the lamp by the wing,
# which burns it out, and drawn at the same size
JET_NEAR = 0.8
PAYOFF = dict(RACE, zoom=1.0, pin=(1.4, 0.0, 0.1), screen=tuple(CORE), sheet=FRONT, smoke=0.855, veil=0.72, far=0.0,
              span=-0.75)


def stunt_plane():
    """The stunt jet from the sky shot, upside down and small, lit like the rest of the tunnel.
    Returns the model and its resting points."""
    jet = A.jet().rotate(202 * DEG, axis=m.RIGHT, about_point=m.ORIGIN).scale(0.5 * JET_NEAR, about_point=m.ORIGIN)
    return jet, [p.points.copy() for p in jet.family_members_with_points()]


class S04Inverted(ks.Short3D, Stage):
    def construct(self):
        self.start("S03Deflect")
        tunnel = Tunnel(self)
        self.dart(tunnel)
        self.flip(tunnel)
        self.inverted(tunnel)
        self.loop(tunnel)
        self.finish()

    # ── B04.1: no curved top needed ───────────────────────────────────────────────────────
    def dart(self, tunnel):
        ft0 = self.ft
        self.paper = A.paper_plane().shift(np.array([0.92, 0.0, 0.0]))
        self.paper0 = [p.points.copy() for p in self.paper.family_members_with_points()]
        self.rig = m.Group()
        self.add(self.rig)
        footing = T.footing(0.9, 0.0)

        def frame_(s, dur):
            u = ramp(s, 2.16, 3.0)
            w = pose("paper", round(u, 3))
            dx = 9.0 * (1 - out(span(s, 0.0, 1.5), 3))  # in from downstream, nose first
            settle = 0.1 * np.sin(2 * np.pi * 1.3 * s) * (1 - ramp(s, 1.1, 1.8))
            self.place_paper(w.alpha, dx, settle)
            sting = tube(np.array([[0.9, 0.0, -0.12 - 0.9 * np.tan(w.alpha * DEG)], [0.9, 0.0, T.FLOOR]]), "#8D96A6",
                         radius=0.07)
            swap(self.rig, [footing, sting, self.paper])
            ft = ft0 + FLOW * s
            here = ramp(1 - abs(dx) / 3.5, 0.0, 1.0)  # the air feels the dart only where it is
            air = (("paper", round(u, 3), ft, here), ("free", 0.0, ft, 1 - here)) if here < 0.999 else None
            return tunnel.show(view(**DART, family="paper", u=u, wing=False, mount=False, wake=0.7 * u, focus=u,
                                    exposure=1.0, air=air, ft=ft, marks=tuple(self.dart_marks(w, s, 1.0))))

        self.run("B04.1", frame_)

    def dart_marks(self, w, s, keep):
        """The curved top the dart doesn't have, struck out, and the lift it gets all the same."""
        marks = []
        nose, tail = w.nose, w.tail
        if s >= 2.73 and keep > 0.02:
            q = np.linspace(0, 1, 90)
            x = nose.real + (tail.real - nose.real) * q
            z = nose.imag + (tail.imag - nose.imag) * q + 0.5 * np.sin(np.pi * q / 2) ** 0.4 + 0.95 * np.sin(np.pi * q) ** 0.8
            k = max(int(90 * smooth(span(s, 2.73, 3.3))), 4)
            strength = mix(1.0, 0.6, ramp(s, 3.8, 4.1)) * keep
            marks.append(T.dashed(x[:k], z[:k], Q("myth"), width=0.08, y=-1.6, opacity=strength))
            if s >= 3.55:
                grow = back(span(s, 3.55, 3.8))
                size = 0.85 * (1.9 - 0.9 * grow)
                marks.append(T.cross((x[55], z[55]), size, Q("myth"), width=0.15 * size / 0.85, y=-1.75,
                                     opacity=strength))
        if s >= 3.9 and keep > 0.02:
            up = nose.real + 0.27 * (tail.real - nose.real)
            g = back(span(s, 3.9, 4.25), 1.3)
            if g > 0.06:
                marks.append(T.arrow((up, 0.1), (up, 0.1 + 2.45 * g), Q("top"), width=0.17,
                                     head=0.46 * min(1.0, 1.3 * g), y=-0.45, opacity=keep))
        return marks

    def place_paper(self, alpha, dx, dz):
        """The dart pitched `alpha` degrees nose-up about the origin, then moved."""
        c, s = np.cos(alpha * DEG), np.sin(alpha * DEG)
        R = np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])
        for part, p0 in zip(self.paper.family_members_with_points(), self.paper0):
            part.points = p0 @ R.T + np.array([dx, 0.0, dz])

    # ── B04.2: flip it, tilt it ───────────────────────────────────────────────────────────
    def flip(self, tunnel):
        ft0 = self.ft
        jet, jet0 = stunt_plane()
        paper = pose("paper", 1.0)
        sting_top = -0.12 - 0.9 * np.tan(paper.alpha * DEG)

        def frame_(s, dur):
            framing = between(DART, FLIP, ramp(s, 0.0, 0.9))
            framing["screen"] = tuple(vmix(DART["screen"], FLIP["screen"], ramp(s, 0.0, 0.9)))
            ft = ft0 + FLOW * s
            leave = span(s, 0.0, 0.55) ** 2  # the paper plane lifts away, its sting sinks
            drop = ramp(s, 0.0, 0.45)
            rig = [] if drop >= 1 else [T.footing(0.9, 0.0), tube(np.array(
                [[0.9, 0.0, mix(sting_top, T.FLOOR + 0.4, drop)], [0.9, 0.0, T.FLOOR]]), "#8D96A6", radius=0.07)]
            if leave < 1:
                self.place_paper(paper.alpha + 14.0 * leave, -5.0 * leave, 8.5 * leave)
                rig.append(self.paper)
            swap(self.rig, rig)
            roll = np.pi * smooth(ramp(s, 0.3, 1.7))  # quickest through the flat-on view
            u = min(ramp(s, 3.05, 4.4) + 0.05 * bell(s, 4.42, 0.16), 1.05)  # a pitch slow enough to watch
            wing = {}
            if s < 1.7:  # the upright wing rolling over, closed at both ends
                wing = dict(family="cruise", u=1.0, roll=roll, both=True, flip=True)
                if s < 0.65:  # in from downstream, nose first
                    wing["dx"] = 9.5 * (1 - out(span(s, 0.15, 0.65), 3))
                    wing["wing"] = s >= 0.15
            else:  # now simply the inverted wing
                wing = dict(family="inv", u=u)
            to_wing, to_inv = ramp(s, 0.3, 0.7), ramp(s, 0.75, 1.25)
            here = 1 - ramp(s, 0.05, 0.4)  # the paper plane's grip on the air goes with it
            air = None
            if s < 1.25:
                air = (("paper", 1.0, ft, (1 - to_wing) * here), ("free", 0.0, ft, (1 - to_wing) * (1 - here)),
                       ("cruise", 1.0, ft, to_wing * (1 - to_inv)), ("inv", 0.0, ft, to_inv))
            churn = ramp(s, 0.25, 0.6) * (1 - ramp(s, 1.5, 2.0))
            framing["smoke"] *= 1 - 0.35 * churn
            keep = 1 - ramp(s, 0.0, 0.3)
            marks = self.dart_marks(paper, 9.0, keep) if keep > 0.02 else []
            if 2.2 <= s < 3.9:  # the pilot: the stunt jet crosses above the wing, nose into the wind
                spot = np.array([mix(8.5, -6.0, span(s, 2.2, 3.9)), FRONT - 1.0, 3.0])
                eye = self.camera.frame.get_center() - cam_basis(framing["phi"], framing["theta"])[2] * framing["focal"]
                at = eye + (spot - eye) * JET_NEAR
                for part, p0 in zip(jet.family_members_with_points(), jet0):
                    part.points = p0 + at
                marks.append(jet)
            # the wake swings from up to down, and brightens as it turns
            wake = 0.45 * ramp(s, 3.5, 4.5) + 0.3 * bell(s, 4.45, 0.3)
            return tunnel.show(view(**framing, **wing, mount=round(ramp(s, 0.3, 0.85), 3), air=air, marks=tuple(marks),
                                    wake=wake, focus=0.5 * ramp(s, 3.9, dur), ft=ft))

        self.run("B04.2", frame_)

    # ── B04.3: still down, still up ───────────────────────────────────────────────────────
    def inverted(self, tunnel):
        ft0 = self.ft
        w = D.INV_UP

        def frame_(s, dur):
            framing = between(FLIP, INVERTED, ramp(s, 0.0, 1.5))
            heave = 0.3 * ramp(s, 4.65, 5.05)
            grows = [back(span(s, a, a + 0.34), 1.4) for a in (2.38, 2.65, 2.92)]
            marks = push_arrows(w, grows, opacity=1 - ramp(s, dur - 0.35, dur), heave=heave)
            if s >= 3.61:
                marks += lift_arrow(2.8 * back(span(s, 3.61, 4.42), 1.5), z=0.75, heave=heave)
                marks += [T.glow_patch((0.15, 0.75 + heave), 1.3, 1.3, Q("top"), round(0.8 * bell(s, 4.4, 0.1), 2),
                                       y=FRONT - 0.3)] if bell(s, 4.4, 0.1) > 0.05 else []
            slug = None
            show = ramp(s, 0.8, 1.0) * (1 - ramp(s, 3.0, 3.4))
            if show > 0.02:
                slug = (round(-2.0 + 3.0 * (s - 0.9), 4), round(show, 3))
            wake = 0.45 + 0.4 * ramp(s, 0.1, 0.8) + 0.3 * bell(s, 0.55, 0.2)
            return tunnel.show(view(**framing, family="inv", u=1.0, heave=heave, wake=wake,
                                    focus=0.5 + 0.5 * ramp(s, 0.1, 0.9), density=1 - 0.15 * show, slug=slug, exposure=1 + 0.1 * ramp(s, 4.35, 4.75),
                                    ft=ft0 + FLOW * s, marks=tuple(marks)))

        self.run("B04.3", frame_)

    # ── B04.4: the one sentence, and home to frame 0 ──────────────────────────────────────
    def loop(self, tunnel):
        ft0 = self.ft
        scatter = np.random.default_rng(7).uniform((-1.0, -1.0), (1.0, 1.0), (24, 2))

        def frame_(s, dur):
            ft = ft0 + FLOW * s
            side = between(INVERTED, dict(PAYOFF, zoom=1.08, pin=(1.15, 0.0, 0.0)), ramp(s, 0.0, 1.4))
            push = ramp(s, 2.2, 2.9)
            side = between(side, dict(PAYOFF), push) if push > 0 else side
            home = inout(span(s, 3.3, 4.75))
            framing = between(side, dict(HOOK), home) if home > 0 else side
            u_inv = 1 - ramp(s, 0.0, 0.5)
            if s < 0.15:
                wing = dict(family="inv", u=u_inv)
            elif s < 1.0:  # rolling upright: the upright wing, closed at both ends, turned back
                wing = dict(family="cruise", u=1.0, roll=np.pi * (1 - smooth(ramp(s, 0.15, 1.0))), both=True, flip=True)
            else:  # the livery's stripe returns to the near end while the wing is seen end on
                wing = dict(family="cruise", u=1.0, flip=s < 1.45, both=s < 1.45)
            over = ramp(s, 0.35, 0.85)
            churn = ramp(s, 0.15, 0.45) * (1 - ramp(s, 0.85, 1.25))
            framing["smoke"] *= 1 - 0.35 * churn
            air = None
            if s < 0.85:
                air = (("inv", round(u_inv, 3), ft, 1 - over), ("cruise", 1.0, ft, over))
            elif s > 3.3:  # the air's clock slides onto the loop's: after the last frame comes frame 0
                to_loop = ramp(s, 3.3, 4.6)
                air = (("cruise", 1.0, ft, 1 - to_loop), ("cruise", 1.0, 3.0 - FLOW * (dur - s), to_loop))
            heave = 0.3 * (1 - ramp(s, 0.0, 0.6))
            marks = []
            marks += lift_arrow(2.8 * (1 - ramp(s, 0.0, 0.35)), z=0.75, heave=heave, opacity=1 - ramp(s, 0.0, 0.35))
            # the school story's race flickers over the wing and is swept away
            if 1.0 <= s < 2.3:  # only once the wing has finished rolling
                flick = 0.35 + 0.65 * float(np.sin(2 * np.pi * 5.5 * s) > -0.4)
                gone = span(s, 1.75, 2.25)
                for k, (side_, colour) in enumerate(((1, Q("top")), (-1, Q("bottom")))):
                    xs, zs = D.story_path(CRUISE, side_)
                    for j, (a, b) in enumerate(chunks(xs, zs, 8)):
                        r = scatter[k * 8 + j]
                        dx = (4.0 + 2.0 * r[0]) * gone**1.6
                        dz = side_ * (0.5 + 0.5 * r[1]) * gone
                        marks.append(T.dashed(a + dx, b + dz, colour, width=0.055, dash=0.2, gap=0.14, y=FRONT - 0.2,
                                              opacity=clip(0.85 * flick * ramp(s, 1.0, 1.15) * (1 - gone))))
            # a tilted wing throwing air at the ground
            blow = span(s, 4.25, 4.7)
            if s >= 2.35 and blow < 1:
                grows = [back(span(s, a, a + 0.34), 1.4) for a in (2.35, 2.6, 2.85)]
                marks += push_arrows(CRUISE, grows, opacity=1 - blow, drift=3.5 * blow**2)
                marks += lift_arrow(2.4 * back(span(s, 2.8, 3.4), 1.3) if s >= 2.8 else 0.0, opacity=1 - blow,
                                    drift=3.5 * blow**2)
            on = ramp(s, 2.2, 2.8) * (1 - home)
            fading = 1 - ramp(s, 0.1, 0.9)  # what B04.3 left in the air goes gently
            wake = max(0.85 * fading, 0.7 * on) + 0.35 * bell(s, 2.9, 0.25)
            return tunnel.show(view(**framing, **wing, heave=heave, air=air, wake=wake * (1 - home),
                                    focus=max(fading, on),
                                    exposure=1 + 0.1 * (1 - ramp(s, 0.0, 0.8)), ft=ft, marks=tuple(marks)))

        self.run("B04.4", frame_, hold=0.1)
