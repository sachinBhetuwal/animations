"""Shared objects for the sphere-area scenes: the hero (ball + glass can), bands, cut planes,
counters, the unrolling side, and the camera set-up. Each scene file builds what it needs
from here, starting from the previous scene's saved end state, so the joins can't be seen."""

from __future__ import annotations

import manimgx as m
import numpy as np

from kit import layout, three
from look import LOOK

X = LOOK.extra
R = X["R"]
GOLD, TEAL, CORAL, CREAM, MUTED = LOOK.q("ball_area"), LOOK.q("can_area"), LOOK.q("factor"), LOOK.highlight, LOOK.muted
BAND_GOLD = X["band_gold"]["color"]
GLASS = X["glass"]
FS = LOOK.type_scale
STAGE_C = layout.STAGE_CORE.center
ORBIT = 0.06  # rad/s
HOOK = dict(phi=X["camera"]["phi"] * m.DEGREES, theta=X["camera"]["theta"] * m.DEGREES,
            zoom=0.92, focal_distance=X["camera"]["focal_distance"])
BALL_START = 1.3 * R  # ball centre height at frame 0 (and at the last frame: the loop)
CM_PER_UNIT = 10 / R  # the ball is 10 cm in radius


# ── camera ───────────────────────────────────────────────────────────────────────────────
def setup_camera(scene, state: dict) -> None:
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["exposure"]
    cam.bloom = X["bloom"]
    cam.ambient_occlusion = X["ssao"]
    scene.set_camera_orientation(phi=state["phi"], theta=state["theta"], zoom=state["zoom"],
                                 focal_distance=state["focal_distance"])
    three.rig(scene, "studio", key=X["key"], env=X["env"])
    # the world point drawn at STAGE_C: the origin, except while zoomed onto the band (S03)
    scene.pin_x = m.ValueTracker(state.get("pin_x", 0.0))
    scene.pin_z = m.ValueTracker(state.get("pin_z", 0.0))
    scene.add(scene.pin_x, scene.pin_z)
    three.pin_to_screen(scene, lambda: np.array([scene.pin_x.get_value(), 0.0, scene.pin_z.get_value()]), STAGE_C)


def _orbit(tracker, dt):
    tracker.increment_value(ORBIT * dt)


def orbit(scene, on: bool = True) -> None:
    t = scene.camera.theta_tracker
    t.remove_updater(_orbit)
    if on:
        t.add_updater(_orbit)
        scene.add(t)


def pin_only(scene, *mobs) -> None:
    """Pin to the screen without adding (an animation like Write adds it later)."""
    scene.camera.add_fixed_in_frame_mobjects(*mobs)


def nearest(angle: float, current: float) -> float:
    """`angle` plus whole turns, nearest to `current` (so the camera takes the short way)."""
    return angle + 2 * np.pi * round((current - angle) / (2 * np.pi))


def camera_to(scene, **values):
    """An animation moving camera trackers (inside a beat span, unlike move_camera)."""
    cam = scene.camera
    tr = {"phi": cam.phi_tracker, "theta": cam.theta_tracker, "zoom": cam.zoom_tracker,
          "focal_distance": cam.focal_distance_tracker}
    return m.AnimationGroup(*[tr[k].animate.set_value(v) for k, v in values.items()])


# ── the hero ─────────────────────────────────────────────────────────────────────────────
class Hero:
    def __init__(self, ball_z: float = 0.0):
        g = X["gold"]
        self.ball = m.Sphere(radius=R, resolution=(96, 48), checkerboard_colors=False)
        self.ball.set_fill(g["color"], opacity=1).set_stroke(width=0)
        self.ball.set_material(three.material("gold", roughness=g["roughness"]))
        self.glow = m.Sphere(radius=R * 1.006, resolution=(64, 32), checkerboard_colors=False)
        self.glow.set_fill(BAND_GOLD, opacity=0).set_stroke(width=0)  # unlit: an emissive skin
        self.wall = three.open_tube(R * 1.015, -R, R, GLASS["color"], GLASS["opacity"])
        self.wall.set_material(three.material("glass", roughness=GLASS["roughness"], reflectance=GLASS["reflectance"]))
        self.tint = three.open_tube(R * 1.022, -R, R, TEAL, 0.0)  # the can's side, painted
        self.rims = m.VGroup(three.ring(R * 1.015, R, GLASS["rim"], 2.5, 0.9),
                             three.ring(R * 1.015, -R, GLASS["rim"], 2.5, 0.6))
        self.ballg = m.Group(self.ball, self.glow).shift(ball_z * m.OUT)
        self.can = m.Group(self.wall, self.tint, self.rims)

    def add_to(self, scene):
        scene.add(self.ballg, self.can)
        return self

    def paint_side(self, opacity: float = 0.08, on: bool = True):
        """The can's side 'painted': a faint teal fill (a stronger one would turn the gold
        ball green behind it) and thick teal rims. on=False returns it to glass."""
        if not on:
            return m.AnimationGroup(self.tint.animate.set_fill(TEAL, opacity=0.0),
                                    self.rims[0].animate.set_stroke(GLASS["rim"], width=2.5, opacity=0.9),
                                    self.rims[1].animate.set_stroke(GLASS["rim"], width=2.5, opacity=0.6))
        return m.AnimationGroup(self.tint.animate.set_fill(TEAL, opacity=opacity),
                                *[r.animate.set_stroke(TEAL, width=6, opacity=1.0) for r in self.rims])

    def glow_ball(self, opacity: float = 0.55):
        return self.glow.animate.set_fill(BAND_GOLD, opacity=opacity)

    def pulse_ball(self, peak: float = 0.6, run_time: float = 0.9):
        return m.UpdateFromAlphaFunc(self.glow, lambda mob, a: mob.set_fill(BAND_GOLD, opacity=peak * np.sin(np.pi * a)),
                                     run_time=run_time)

    def pulse_side(self, peak: float = 0.45, base: float = 0.0, run_time: float = 0.9):
        return m.UpdateFromAlphaFunc(self.tint, lambda mob, a: mob.set_fill(TEAL, opacity=base + (peak - base) * np.sin(np.pi * a)),
                                     run_time=run_time)


# ── bands, planes, counters (driven by trackers) ─────────────────────────────────────────
class Slices:
    def __init__(self, scene, z0: float, z1: float, band_op: float = 0.0, plane_op: float = 0.0,
                 slide: float = 0.0, count: float = 1.0):
        self.scene = scene
        self.z0, self.z1 = m.ValueTracker(z0), m.ValueTracker(z1)
        self.ball_op, self.can_op = m.ValueTracker(band_op), m.ValueTracker(band_op)
        self.plane_op, self.slide = m.ValueTracker(plane_op), m.ValueTracker(slide)
        self.count = m.ValueTracker(count)  # counters show area × count (0 -> 1 counts up)
        self.sband = m.always_redraw(self._sband)
        self.cband = m.always_redraw(self._cband)
        self.planes = m.always_redraw(self._planes)
        scene.add(self.z0, self.z1, self.ball_op, self.can_op, self.plane_op, self.slide, self.count)

    def bands_to(self, op: float):
        return m.AnimationGroup(self.ball_op.animate.set_value(op), self.can_op.animate.set_value(op))

    def _sband(self):
        z0, z1 = sorted((self.z0.get_value(), self.z1.get_value()))
        return three.sphere_zone(R * 1.006, z0, z1, BAND_GOLD, self.ball_op.get_value(), res=(96, 8))

    def _cband(self):
        z0, z1 = sorted((self.z0.get_value(), self.z1.get_value()))
        op = self.can_op.get_value()
        bt = X["band_teal"]
        return m.Group(three.open_tube(R * 1.03, z0, z1, TEAL, bt["opacity"] * op, res=(96, 2)),
                       three.ring(R * 1.03, z0, TEAL, bt["edge"], op), three.ring(R * 1.03, z1, TEAL, bt["edge"], op))

    def _planes(self):
        op = self.plane_op.get_value()
        cam = self.scene.camera
        right, _ = three.camera_basis(cam.phi_tracker.get_value(), cam.theta_tracker.get_value())
        off = -self.slide.get_value() * right
        s = 1.45 * R
        g = m.Group()
        for z in (self.z0.get_value(), self.z1.get_value()):
            sq = m.Surface(lambda u, v, z=z: np.array([u, v, z]) + off, u_range=(-s, s), v_range=(-s, s),
                           resolution=1, checkerboard_colors=False)
            sq.set_fill("#E6EDF3", opacity=0.10 * op).set_stroke(width=0)
            edge = m.Polygon(*[np.array([x, y, z]) + off for x, y in ((-s, -s), (s, -s), (s, s), (-s, s))],
                             stroke_color="#E6EDF3", stroke_width=2.5, stroke_opacity=0.85 * op, fill_opacity=0)
            g.add(sq, edge)
        return g

    def add_to(self, scene):
        scene.add(self.planes, self.sband, self.cband)
        return self

    def area(self) -> float:
        """Band area in cm² for a 10 cm ball: 2π r h."""
        h = abs(self.z1.get_value() - self.z0.get_value()) * CM_PER_UNIT
        return 2 * np.pi * 10 * h * self.count.get_value()

    def move(self, z0: float, z1: float):
        return m.AnimationGroup(self.z0.animate.set_value(z0), self.z1.animate.set_value(z1))


def counters(slices: Slices, opacity: float = 1.0):
    """'188 cm² = 188 cm²' under the can (pinned), following the slices. The row re-centres
    every frame (a number's width changes as it counts). Index 1 is the '='."""
    unit = r"\,\text{cm}^2"
    a = m.DecimalNumber(slices.area(), num_decimal_places=0, unit=unit, font_size=FS["label"], color=GOLD)
    eq = m.MathTex("=", font_size=FS["label"], color=CREAM)
    b = m.DecimalNumber(slices.area(), num_decimal_places=0, unit=unit, font_size=FS["label"], color=TEAL)
    row = m.VGroup(a, eq, b)
    x0, y0, x1, y1 = layout.STAGE.units
    spot = np.array([layout.STAGE.center[0], y0 + 0.40, 0.0])

    def follow(g):
        a.set_value(slices.area())
        b.set_value(slices.area())
        g.arrange(m.RIGHT, buff=0.3).move_to(spot)

    follow(row)
    row.add_updater(follow)
    return row.set_opacity(opacity)


def formula(opacity: float = 1.0):
    f = m.MathTex(r"4\pi r^2", font_size=FS["formula"], color=CREAM)
    layout.place(f, "TOP")
    return f.set_opacity(opacity)


# ── the side-on "why" overlay (S03/S04) ──────────────────────────────────────────────────
THIN = (1.35, 1.70)  # the thin band used to show why (latitudes ~42°..58°)
SIDE_FD = 80.0  # near-orthographic side view
SIDE_ZOOM = 1.7  # pushed in on the band
SIDE_PIN = (1.0, 1.3)  # world (x, z) drawn at STAGE_C while pushed in


def P(x: float, z: float, zoom: float = SIDE_ZOOM, pin=SIDE_PIN) -> np.ndarray:
    """Screen point (pinned layer) of the world point (x, 0, z), seen side-on: the camera is
    pinned so world `pin` is at STAGE_C, and points in the y = 0 plane scale by `zoom`."""
    return STAGE_C + zoom * np.array([x - pin[0], z - pin[1], 0.0])


def why_overlay() -> dict:
    """The 2D pieces drawn over the side view (pushed in), in the order they appear."""
    z0, z1 = THIN
    k = SIDE_ZOOM
    t0, t1 = np.arcsin(z0 / R), np.arcsin(z1 / R)
    tm, zm = (t0 + t1) / 2, (z0 + z1) / 2
    o = {}
    o["outline"] = m.VGroup(
        m.Circle(radius=R * k, stroke_color=GOLD, stroke_width=3, stroke_opacity=0.9).move_to(P(0, 0)),
        m.Rectangle(width=2 * R * k, height=2 * R * k, stroke_color=GLASS["rim"], stroke_width=2.5,
                    stroke_opacity=0.8).move_to(P(0, 0)))
    arc_r = m.Arc(radius=R * k, start_angle=t0, angle=t1 - t0, color=BAND_GOLD, stroke_width=12).shift(P(0, 0))
    arc_l = m.Arc(radius=R * k, start_angle=np.pi - t1, angle=t1 - t0, color=BAND_GOLD, stroke_width=12).shift(P(0, 0))
    seg_r = m.Line(P(R, z0), P(R, z1), color=TEAL, stroke_width=11)
    seg_l = m.Line(P(-R, z0), P(-R, z1), color=TEAL, stroke_width=11)
    o["profile"] = m.VGroup(arc_l, arc_r, seg_l, seg_r)
    o["full"] = m.DashedLine(P(0, zm), P(R, zm), color=MUTED, stroke_width=3)
    o["radius"] = m.Arrow(P(0, zm), P(R * np.cos(tm), zm), color=CORAL, stroke_width=7, buff=0,
                          max_tip_length_to_length_ratio=0.18)
    d = np.array([-np.sin(tm), np.cos(tm), 0.0])
    mid = P(R * np.cos(tm), R * np.sin(tm))
    o["tangent"] = m.Line(mid - 1.0 * d, mid + 1.0 * d, color=CORAL, stroke_width=5)
    chord = np.hypot(R * (np.cos(t1) - np.cos(t0)), z1 - z0)  # the band's slant width (world)
    xa, xb = R + 0.25, R + 0.47
    o["ref"] = m.Line(P(xa, z0), P(xa, z1), color=TEAL, stroke_width=12)
    o["upright"] = m.Line(P(xb, zm - chord / 2), P(xb, zm + chord / 2), color=BAND_GOLD, stroke_width=12)
    down = np.array([0.0, -0.62, 0.0])
    o["lab_cos"] = m.MathTex(r"\times\cos\theta", font_size=FS["label"], color=CORAL).move_to(P(0.45, zm) + down)
    o["lab_sec"] = m.MathTex(r"\div\cos\theta", font_size=FS["label"], color=CORAL).move_to(P(R + 0.3, z0) + 1.1 * down)
    o["one"] = m.MathTex(r"\times 1", font_size=FS["label"] * 1.2, color=CREAM).move_to(P(0.9, 0.55))
    return o


# ── unrolling the side (S04/S05) ─────────────────────────────────────────────────────────
# The sheet keeps its true size (2πr × 2r, as tall as the ball); the *camera* pulls back so
# it fits (an earlier version shrank the sheet, which broke "2r tall" against the ball).
RS = R * 1.02  # the sheet's radius while rolled: just outside the glass wall
SHEET_Y = -RS  # flat, it lies in the plane tangent to the can's front
SHEET_FD = 60.0  # the camera's focal distance while the sheet is flat
SHEET_MAG = SHEET_FD / (SHEET_FD + SHEET_Y)  # its perspective scale vs the origin's
SHEET_W = 5.3  # wanted on-screen width (stage width minus room for the 2r brace)
SHEET_ZOOM = SHEET_W / (SHEET_MAG * 2 * np.pi * RS)  # ≈ 0.40


def sheet_point(u: float, v: float, t: float) -> np.ndarray:
    """The can's side at unroll amount t (0 = cylinder, 1 = flat), at true size, a
    front-tangent roll: arc length s along the wall from the front (u = -π/2) is kept; the
    circle it lies on grows from RS to infinity, tangent at the front (y = -RS)."""
    s = RS * (u + np.pi / 2)
    if t >= 0.999:
        return np.array([s, -RS, v])
    rho = RS / (1 - t)
    a = s / rho
    return np.array([rho * np.sin(a), -RS + rho * (1 - np.cos(a)), v])


def sheet_screen_box(zoom: float = SHEET_ZOOM) -> tuple[np.ndarray, float, float]:
    """The flat sheet's centre, width and height on screen (pinned layer), seen side-on
    (phi 90°, theta -90°) from SHEET_FD at `zoom`. The camera looks at -STAGE_C/zoom (pinned
    so the origin lands on STAGE_C); a point P at depth F + y shows at
    F/(F+y) × (zoom·P + STAGE_C)."""
    return SHEET_MAG * STAGE_C, SHEET_MAG * zoom * 2 * np.pi * RS, SHEET_MAG * zoom * 2 * R


class Sheet:
    """The can's side as a sheet that unrolls (t: 0 rolled, 1 flat), redrawn from trackers."""

    def __init__(self, scene, t: float = 0.0, opacity: float = 0.0):
        self.t, self.op = m.ValueTracker(t), m.ValueTracker(opacity)
        scene.add(self.t, self.op)
        self.mob = m.always_redraw(self._draw)
        scene.add(self.mob)

    def _draw(self):
        t = self.t.get_value()
        s = m.Surface(lambda u, v: sheet_point(u, v, t), u_range=(-np.pi / 2 - np.pi, -np.pi / 2 + np.pi),
                      v_range=(-R, R), resolution=(96, 2), checkerboard_colors=False)
        return s.set_fill(TEAL, opacity=self.op.get_value()).set_stroke(width=0)


def sheet_labels():
    """Braces and labels for the flat sheet (pinned layer): 2πr under it, 2r at its left."""
    c, w, h = sheet_screen_box()
    rect = m.Rectangle(width=w, height=h).move_to(c)
    b1 = m.Brace(rect, m.DOWN, color=CREAM, buff=0.12)
    l1 = m.MathTex(r"2\pi r", font_size=FS["label"], color=CREAM).next_to(b1, m.DOWN, buff=0.12)
    b2 = m.Brace(rect, m.LEFT, color=CREAM, buff=0.1)
    l2 = m.MathTex(r"2r", font_size=FS["label"], color=CREAM).next_to(rect.get_left(), m.RIGHT, buff=0.22)
    return b1, l1, b2, l2
