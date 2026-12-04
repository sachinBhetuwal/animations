"""S03 · Turning the air (B03.1–B03.6): the tilt, the river of air bent down, the canoe, the
reaction that lifts the wing, the pressure that comes with it, and three tons every second."""

from common import (  # noqa: F401  (configures the profile: before manimgx)
    A, AS, CORE, CRUISE, D, DEG, DIMMED, DT, FLOW, FRONT, LOOK, Q, RACE, T, X, Stage, Tunnel, back, bell, between, clip, inout,
    ks, lens, lift_arrow, mix, np, out, pose, push_arrows, ramp, smooth, span, travel, view, vmix,
)

import manimgx as m

import fiber
import lake
import skies
from kit import three
from mesh import cam_basis

END_OF_RACE = dict(RACE, zoom=0.88, pin=(2.2, 0.0, 0.7))  # where S02 left the camera
TILT = dict(phi=85.5, theta=-83.0, zoom=1.22, focal=34.0, pin=(0.75, 0.0, -0.1))
PAYOFF = dict(TILT, zoom=1.0, pin=(1.4, 0.0, 0.1))


class S03Deflect(ks.Short3D, Stage):
    def construct(self):
        self.start("S02Myth")
        tunnel = Tunnel(self)
        self.tilt(tunnel)
        self.river(tunnel)
        self.paddle()
        tunnel = self.payoff()
        self.pressure(tunnel)
        self.tons()
        self.finish()

    # ── B03.1: the tilt ───────────────────────────────────────────────────────────────────
    def tilt(self, tunnel):
        ft0 = self.ft

        def frame_(s, dur):
            u = 1 - ramp(s, 0.3, 1.6) if s < 3.46 else back(span(s, 3.46, 4.4), 1.1)
            framing = between(END_OF_RACE, TILT, ramp(s, 0.0, 1.2))
            framing["zoom"] += 0.12 * ramp(s, 3.2, 4.1)
            # the wing bobs, and sags on "up?"
            bob = 0.07 * np.sin(2 * np.pi * 1.1 * s) * ramp(s, 0.6, 1.2) * (1 - ramp(s, 1.7, 2.0))
            sag = -0.65 * ramp(s, 1.82, 2.3) * (1 - back(span(s, 2.6, 3.05), 1.6))
            w = pose("cruise", round(u, 3))
            n, t = w.nose, w.tail
            marks = []
            fade = 1 - ramp(s, dur - 0.3, dur)
            if s >= 3.1 and fade > 0.02:
                k = max(int(60 * out(span(s, 3.1, 3.45), 2)), 3)
                ref = np.linspace(t.real, t.real - 4.9, 60)[:k]
                marks.append(T.dashed(ref, np.full_like(ref, t.imag), LOOK.highlight, width=0.05, y=FRONT - 0.2,
                                      opacity=fade))
            if s >= 3.46 and fade > 0.02:
                k = max(int(60 * out(span(s, 3.46, 4.2), 2)), 3)
                x = np.linspace(t.real, n.real, 60)[:k]
                z = np.interp(x, [n.real, t.real], [n.imag, t.imag])
                marks.append(T.dashed(x, z, Q("top"), width=0.075, y=FRONT - 0.25, opacity=fade))
            since = mix(-3.2, -5.2, ramp(s, 0.0, 0.8))
            return tunnel.show(view(**framing, u=u, heave=bob + sag, since=since, rake=s < 0.8, ft=ft0 + FLOW * s,
                                    density=mix(DIMMED, 1.0, ramp(s, 0.0, 0.9)),
                                    marks=tuple(marks)))

        self.run("B03.1", frame_)

    # ── B03.2: a river of air bent downward ───────────────────────────────────────────────
    def river(self, tunnel):
        ft0 = self.ft
        gold, cyan = (0.0, 1.15, Q("top"), 1.0), (-1.15, 0.0, Q("bottom"), 1.0)

        def frame_(s, dur):
            framing = between(dict(TILT, zoom=1.34), TILT, ramp(s, 0.0, 0.8))
            go = ramp(s, 1.8, 5.0)
            framing["zoom"] = mix(framing["zoom"], 1.1, go)
            framing["pin"] = tuple(vmix(framing["pin"], (1.1, 0.0, -0.3), go))
            ft = ft0 + travel(s, [(0, 2.2), (0.04, 2.2), (0.6, 3.0), (6.8, 3.0), (6.95, 4.4), (7.4, 2.2), (9, 2.2)])
            top = float(np.interp(s, [0.75, 1.3, 2.3, 3.1, 4.57, 6.4], [-3.6, -2.2, -0.8, 3.1, 3.1, 9.4]))
            under = float(np.interp(s, [3.19, 3.7, 4.4, 4.57, 6.4], [-5.6, -1.3, 3.1, 3.1, 9.4]))
            wash = ramp(s, dur - 0.5, dur)
            wake = 0.7 * ramp(s, 4.57, 6.4) + 0.35 * bell(s, 7.05, 0.2)
            dye = {}
            if s >= 0.75 and wash < 1:
                dye = dict(tints=tuple((lo, hi, c, round(1 - wash, 3)) for lo, hi, c, _ in (gold, cyan)),
                           tint_upto=(round(top, 3), round(under, 3)))
            wake = wake + 0.9 * bell(s, 0.8, 0.28)
            rest = 1 - 0.35 * ramp(s, 0.7, 1.5) * (1 - wash)  # the white steps back a little for the colours
            return tunnel.show(view(**{**framing, "smoke": 0.9}, rest=rest, wake=wake, ft=ft, **dye))

        self.run("B03.2", frame_)

    # ── B03.3: paddle a boat ──────────────────────────────────────────────────────────────
    def paddle(self):
        self.clear_set()
        lake.setup(self)
        boat = lake.build(0.0)
        self.add(*boat.mobjects(water_arrow=False, boat_arrow=False))
        shown = {"water": False, "boat": False}

        def frame_(s, dur):
            stroke_ = float(np.interp(s, [0.0, 0.49, 1.4, 1.75, 3.0, 3.43, 5.0], [0.0, 0.03, 0.22, 0.25, 0.72, 0.75, 1.0]))
            boat.pose(stroke_)
            # the paddle swings in and bites on "paddling a boat"
            lift = 0.4 * (1 - ramp(s, 0.35, 0.95))
            P = lake.stroke(stroke_)
            boat.paddle.points = P["tip"] + boat._pad0 @ lake._paddle_matrix(P).T + np.array([-0.5 * lift, 0.0, lift])
            water, hull = out(span(s, 2.35, 2.95), 2), out(span(s, 3.91, 4.5), 2)
            boat.arrows(0.3 + 0.7 * water, 0.3 + 0.7 * hull)
            for name, mob, on in (("water", boat.arrow_water, s >= 2.35), ("boat", boat.arrow_boat, s >= 3.91)):
                if on != shown[name]:
                    shown[name] = on
                    self.add(mob) if on else self.remove(mob)

        self.run("B03.3", frame_)

    # ── B03.4: push air down, the wing goes up ────────────────────────────────────────────
    def payoff(self):
        self.clear_set()
        tunnel = Tunnel(self)
        ft0 = self.ft

        def frame_(s, dur):
            framing = dict(PAYOFF, zoom=1.0 * (1 + 0.02 * ramp(s, 4.05, 4.45)))
            grows = [back(span(s, a, a + 0.34), 1.4) for a in (1.36, 1.68, 2.0)]
            heave = 0.3 * ramp(s, 3.95, 4.4)
            marks = push_arrows(CRUISE, grows, heave=heave)
            if s >= 3.0:
                marks += lift_arrow(2.8 * back(span(s, 3.0, 4.12), 1.3), heave=heave)
            wake = 0.8 * ramp(s, 0.0, 0.8) + 0.45 * bell(s, 0.55, 0.22) + 0.3 * bell(s, 2.1, 0.25)
            return tunnel.show(view(**framing, smoke=0.855, wake=wake, focus=ramp(s, 0.04, 0.8), heave=heave,
                                    exposure=1 + 0.1 * ramp(s, 4.0, 4.4), ft=ft0 + FLOW * s, marks=tuple(marks)))

        self.run("B03.4", frame_)
        return tunnel

    # ── B03.5: pressure ───────────────────────────────────────────────────────────────────
    def pressure(self, tunnel):
        ft0 = self.ft
        words = {}
        for word, colour in (("low", "#C9B6FF"), ("high", "#FFB45C")):
            t = m.Text(word, font=LOOK.font, font_size=LOOK.type_scale["label"], color=colour, weight="BOLD")
            t.set_stroke(color="#0A0F18", width=8, opacity=0.85, background=True)
            words[word] = t
        labels = m.VGroup()
        self.pin(labels)

        def frame_(s, dur):
            go = ramp(s, 0.0, 2.0)
            framing = between(dict(PAYOFF, zoom=1.02), dict(TILT, zoom=1.2), go)
            gone = ramp(s, dur - 0.35, dur - 0.05)
            keep = 1 - gone
            tug = 0.15 * ramp(s, 3.6, 4.2)
            heave = 0.3 * (1 - ramp(s, 0.0, 1.0)) + tug
            ft = ft0 + travel(s, [(0, 2.2), (0.6, 2.2), (1.36, 3.4), (1.7, 4.4), (3.0, 4.4), (3.6, 2.6), (9, 2.6)])
            marks = []
            low, high = ramp(s, 3.46, 4.5) * keep, ramp(s, 5.29, 6.0) * keep
            for amount, centre, sizes, colour in ((low, (0.35, 1.2), ((6.6, 3.9), (4.2, 2.3)), Q("low")),
                                                  (high, (0.4, -1.5), ((6.6, 3.7), (4.2, 2.2)), Q("high"))):
                if amount > 0.02:
                    for strength, size in zip((1.0, 0.85), sizes):
                        swell = 0.65 + 0.35 * amount + 0.025 * np.sin(5.0 * s + strength * 9)
                        marks.append(T.glow_patch((centre[0], centre[1] + heave), size[0] * swell, size[1] * swell,
                                                  colour, round(float(strength * amount), 2),
                                                  y=FRONT + 0.06 - 0.02 * strength, tilt=-8))
            for i, x in enumerate((-0.8, 0.3, 1.4)):
                g = back(span(s, 5.6 + 0.3 * i, 6.1 + 0.3 * i), 1.3) if s >= 5.6 + 0.3 * i else 0.0
                if g > 0.05 and keep > 0.02:
                    z = float(np.interp(x, [-1.3, 3.0], [-0.55, -0.95])) + heave
                    marks.append(T.arrow((x, z - 1.2), (x, z - 1.2 + 1.2 * g), Q("high"), width=0.11,
                                         head=0.3 * min(1.0, g * 1.4), y=FRONT - 0.3, opacity=keep))
            aside = ramp(s, 0.85, 1.15) * (1 - ramp(s, 2.9, 3.4))  # faint while the puffs race past it
            marks += lift_arrow(mix(2.8, 2.1, go) + 0.15 * bell(s, 6.5, 0.2), width=mix(0.17, 0.24, ramp(s, 5.9, 6.7)),
                                heave=heave, opacity=1 - 0.7 * aside)
            marks += push_arrows(CRUISE, opacity=1 - ramp(s, 0.0, 0.45), heave=0.3)
            gold = 0.85 * ramp(s, 2.7, 3.7)
            framing["smoke"] = mix(0.855, 0.72, go)
            racing = ramp(s, 1.0, 1.3) * (1 - ramp(s, 3.2, 3.7))
            puffs = {}
            if racing > 0.02:  # carried by the same clock as the smoke
                clock = travel(s, [(0, 2.2), (0.6, 2.2), (1.36, 3.4), (1.7, 4.4), (3.0, 4.4), (3.6, 2.6), (9, 2.6)])
                start = travel(1.2, [(0, 2.2), (0.6, 2.2), (1.36, 3.4), (1.7, 4.4), (3.0, 4.4), (3.6, 2.6), (9, 2.6)])
                puffs = {"slug": (round(-1.2 + clock - start, 4), round(racing, 3))}
            result = tunnel.show(view(**framing, **puffs, density=mix(1.0, 0.62, go) * (1 - 0.18 * racing),
                                      focus=1 - ramp(s, 0.0, 0.8), wake=0.8 * (1 - ramp(s, 0.0, 0.8)), heave=heave,
                                      exposure=1 + 0.1 * (1 - ramp(s, 0.0, 1.0)),
                                      tints=((0.0, 1.15, Q("top"), round(gold, 2)),) if gold > 0.01 else (),
                                      ft=ft, marks=tuple(marks)))
            shown = []
            for word, at, amount in (("low", (2.35, 1.85), ramp(s, 3.9, 4.3) * keep),
                                     ("high", (2.55, -1.85), ramp(s, 5.5, 5.9) * keep)):
                if amount > 0.02:
                    t = words[word]
                    t.set_opacity(float(amount))
                    t.set_stroke(opacity=float(0.85 * amount), background=True)
                    t.move_to(AS.screen_of(self, (at[0], FRONT - 0.4, at[1] + heave)))
                    shown.append(t)
            labels.remove(*labels.submobjects)
            if shown:
                labels.add(*shown)
            return result

        self.run("B03.5", frame_)

    # ── B03.6: three tons of air every second ─────────────────────────────────────────────
    def tons(self):
        self.clear_set()
        cam = lens(self)
        cam.bloom = 0.0  # a propeller blade catching the sun flared for one frame
        zoom0, pin0, at0 = AS.KeyB036A.zoom, AS.KeyB036A.pin, AS.KeyB036A.at
        zoom1, pin1, at1 = AS.KeyB036B.zoom, AS.KeyB036B.pin, AS.KeyB036B.at
        pin = np.array([0.0, 0.0, pin0])
        screen = np.array([at0[0], at0[1], 0.0])
        self.set_camera_orientation(phi=83 * DEG, theta=AS.VIEW * DEG, zoom=zoom0, focal_distance=60)
        three.pin_to_screen(self, lambda: pin, screen)
        skies.flight_lights(self, "warm", AS.VIEW)
        card = skies.backdrop(self, "warm", depth=24.0)
        uv0 = card.uvs.copy()
        plane = m.Group()
        air = AS.downwash(w=768, h=256)
        sheets = m.Group()
        blocks = m.Group()
        labels = m.VGroup()
        self.add(card, plane, sheets, blocks)
        self.pin(labels)

        slots = [np.asarray(c, float) for c in AS.CUBES]
        first = np.asarray(AS.FIRST[0], float)
        waves = [[AS.air_cube((0.0, 0.0, 0.0), i + 1 + 3 * k) for i in range(3)] for k in range(2)]
        words = []
        for k in range(6):
            t = m.Text("1 ton", font=LOOK.font, font_size=48, color="#FFFFFF", weight="BOLD")
            t.set_stroke(color="#10243C", width=7, opacity=0.8, background=True)
            words.append(t)
        solid = [[None] * 3 for _ in range(2)]  # each cube's colours at full strength
        for k, wave in enumerate(waves):
            for i, cube in enumerate(wave):
                solid[k][i] = [(p, p.paint) for p in cube.family_members_with_points()]
        at_ = [[np.zeros(3) for _ in range(3)] for _ in range(2)]
        face = np.array([-np.sin(AS.YAW * DEG), np.cos(AS.YAW * DEG), 0.0])
        born = [(3.13, 3.74, 4.15), (5.45, 5.85, 6.25)]

        def frame_(s, dur):
            u = inout(span(s, 3.05, 3.75))
            zoom = mix(zoom0, zoom1, u)
            pin[2] = mix(pin0, pin1, u)
            screen[:] = vmix((*at0, 0.0), (*at1, 0.0), u)
            cam.zoom_tracker.set_value(zoom)
            cam.frame.update(0)
            right, up, fwd = cam_basis(83, AS.VIEW)
            f, depth = 60.0, 24.0
            c = cam.frame.get_center() + fwd * depth
            k_ = (f + depth) / f / zoom * 1.004
            hw, hh = m.config.frame_width / 2 * k_, m.config.frame_height / 2 * k_
            card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh, c + right * hw - up * hh,
                                    c - right * hw - up * hh])
            card.uvs = uv0 * 0.94 + np.array([0.03 + 0.025 * (s / dur - 0.5), 0.03])
            # the Cessna flies in, prop spinning, wings rocking
            come = out(span(s, 0.0, 1.6), 3)
            at = np.array([9.0 * (1 - come), -2.5 * (1 - come), -1.2 * (1 - come) + 0.07 * np.sin(2 * np.pi * 0.7 * s)])
            bank = 15.0 * np.sin(2 * np.pi * span(s, 1.0, 2.2))  # a clear rock on "single-engine"
            roll = (7.0 * (1 - come) + 2.2 * np.sin(2 * np.pi * 0.55 * s) + bank) * DEG
            g = A.cessna(0.9 + 23.0 * s)
            g.rotate(roll, axis=m.RIGHT, about_point=m.ORIGIN).rotate(4 * DEG, axis=m.UP, about_point=m.ORIGIN).shift(at)
            plane.remove(*plane.submobjects)
            plane.add(g)
            # the air it throws down
            show = ramp(s, 1.6, 2.7)
            sheets.remove(*sheets.submobjects)
            if show > 0.02:
                for mob, seed, kw in air:
                    kw_ = {**kw, "opacity": round(kw["opacity"] * show, 2)}
                    mob.paint = mob.paint.but(texture=fiber.veil_texture.__wrapped__(seed=seed, phase=0.55 * s, **kw_))
                    sheets.add(mob)
            # blocks of air: three form, then all three fall away as the next three take their places
            blocks.remove(*blocks.submobjects)
            shown = []
            for k in range(2):
                for i in range(3):
                    start = born[k][i]
                    if s < start:
                        continue
                    alpha = ramp(s, start, start + 0.3)
                    where = slots[i].copy()
                    word = alpha
                    if k == 0:
                        if i == 0:  # forms under the plane, and is clear before the second forms
                            where = vmix(first, slots[0], ramp(s, 3.35, 3.78))
                        fall = max(s - 5.0, 0.0)  # gathers speed, three edges down into the cloud
                        where[2] += 0.8 * (1 - alpha) - 27.0 * fall**2
                        alpha *= 1 - ramp(s, 5.45, 5.75)
                        word = alpha * (1 - ramp(s, 5.0, 5.2))
                    else:
                        where[2] += 0.8 * (1 - alpha)
                    if alpha <= 0.02:
                        continue
                    cube = waves[k][i]
                    cube.shift(where - at_[k][i])
                    at_[k][i] = where
                    for part, paint in solid[k][i]:
                        part.paint = paint
                        if alpha < 0.999:
                            part.set_opacity(float(alpha), family=False)
                    blocks.add(cube)
                    if word <= 0.02:
                        continue
                    t = words[3 * k + i]
                    t.set_opacity(float(word))
                    t.set_stroke(opacity=float(0.8 * word), background=True)
                    t.move_to(AS.screen_of(self, where - face * AS.EDGE / 2))
                    shown.append(t)
            labels.remove(*labels.submobjects)
            if shown:
                labels.add(*shown)

        self.run("B03.6", frame_)
