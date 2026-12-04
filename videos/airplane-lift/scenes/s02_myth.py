"""S02 · Bust the race (B02.3, B02.4): smoke floods the tunnel, and two dyed puffs show the air
over the top winning by a long way."""

from common import (  # noqa: F401  (configures the profile: before manimgx)
    CRUISE, D, DIMMED, FLOW, FRONT, Q, RACE, T, Stage, Tunnel, back, bell, between, fiber, ks, mix, np, out, ramp, smooth, span,
    view,
)

RAKE_X = -3.05
START = dict(phi=82.0, theta=-66.0, zoom=0.92, focal=22.0, pin=(-0.3, 0.0, -0.1), veil=0.92)
GATE = dict(RACE, zoom=0.95, pin=(0.3, 0.0, -0.1))  # wide enough to see the puff arrive whole
WIDE = dict(RACE, zoom=0.88, pin=(2.2, 0.0, 0.7))  # both puffs and the line in one picture (S03 starts here)


def dim(t):
    """How dense the smoke is `t` seconds into this scene: it thins out of the puffs' way."""
    return mix(1.0, DIMMED, ramp(t, 2.1, 3.1))


def nozzle_heights():
    split = CRUISE.split_height(fiber.START)
    lines = CRUISE.streamlines(split + fiber.NOZZLES[1:-1], x0=fiber.START, x1=RAKE_X + 0.5)
    return [float(np.interp(RAKE_X, L.x, L.z)) for L in lines]


class S02Myth(ks.Short3D, Stage):
    def construct(self):
        self.start("S01Hook")
        tunnel = Tunnel(self)
        heights = nozzle_heights()

        ft0, t0 = self.ft, self.time

        def rake_on(s, dur):  # B02.3
            framing = between(START, dict(GATE, veil=0.72), ramp(s, 0.46, 2.15), keys=("phi", "theta", "zoom", "focal",
                                                                                       "pin", "veil"))
            marks = []
            for i, z in enumerate(sorted(heights, reverse=True)):  # the nozzles light, top to bottom
                on = 0.04 + 0.56 * i / len(heights)
                glow = span(s, on, on + 0.1) * (1 - 0.8 * ramp(s, on + 0.2, on + 0.8)) * (1 - ramp(s, 1.2, 1.8))
                if glow > 0.02:
                    marks.append(T.glow_patch((RAKE_X + 0.05, z), 0.62, 0.62, "#FFD27A", round(0.95 * glow, 2),
                                              y=FRONT - 0.2))
            front = float(np.interp(s, [0.67, 1.8, 2.4], [-3.1, 3.2, 11.0]))
            # while the front arrives, a second sheet fills the gaps between its bands and softens its edge
            fill = 0.9 * ramp(s, 0.67, 0.85) * (1 - ramp(s, 1.7, 2.35))
            dye = {"opacity": round(fill, 3), "upto": round(front + 0.5, 3)} if fill > 0.003 else None
            return tunnel.show(view(**framing, dye=dye, rake=True, since=-3.2, clear=s < 0.9, smoke=0.9 if s >= 0.67 else 0.0,
                                    upto=None if s >= 2.4 else round(front, 3), exposure=mix(0.8, 1.0, ramp(s, 0.67, 1.5)),
                                    density=dim(s),
                                    ft=ft0 + FLOW * s, marks=tuple(marks)))

        self.run("B02.3", rake_on)
        ft1, t1 = self.ft, self.time

        def race(s, dur):  # B02.4
            # flight-seconds past the nose: gold reaches the line on 3.6, cyan on 6.1
            dt = float(np.interp(s, [0.0, 0.25, 1.25, 3.6, 6.1, 8.0], [-1.65, -1.38, 0.0, 3.28, 5.54, 9.0]))
            push = ramp(s, 3.0, 3.7) * (1 - ramp(s, 3.75, 4.1))
            framing = between(GATE, dict(RACE, pin=(1.22, 0.0, -0.1)), ramp(s, 1.35, 2.7), keys=("phi", "theta", "zoom",
                                                                                               "focal", "pin"))
            framing["zoom"] += 0.07 * push
            wide = ramp(s, 3.9, 5.1)  # pull back: gold far downstream while cyan is still coming
            framing = between(framing, WIDE, wide, keys=("phi", "theta", "zoom", "focal", "pin"))
            leave = ramp(s, 6.25, dur)
            x = CRUISE.tail.real + 0.04
            marks = []
            if s >= 0.7 and leave < 1:  # the finish line drops in once the air has dimmed
                fall = 2.6 * (1 - back(span(s, 0.7, 1.15), 1.2))
                z = np.linspace(CRUISE.tail.imag - 2.0, CRUISE.tail.imag + 1.55, 60) + fall
                flare = bell(s, 3.6, 0.16)
                marks.append(T.dashed(np.full_like(z, x), z, Q("myth"), width=0.085 * (1 + 0.9 * flare), dash=0.24,
                                      gap=0.16, y=FRONT - 0.15, opacity=1 - leave))
            for at, colour, height, size, peak in ((3.6, Q("top"), 0.75, 2.4, 0.9), (6.1, Q("bottom"), -0.55, 1.2, 0.55)):
                lit = span(s, at - 0.08, at) * np.exp(-max(s - at, 0.0) / 0.3)
                if lit > 0.03:
                    marks.append(T.glow_patch((x, CRUISE.tail.imag + height), size, size, colour,
                                              round(float(peak * lit), 2), y=FRONT - 0.25))
            density = dim(t1 - t0 + s)  # S03 brings the full smoke back
            return tunnel.show(view(**framing, rake=True, since=-3.2, density=density,
                                    slug=(dt, ramp(s, 0.0, 0.2) * (1 - leave)), ft=ft1 + dt + 1.65, marks=tuple(marks)))

        self.run("B02.4", race)
        self.finish()
