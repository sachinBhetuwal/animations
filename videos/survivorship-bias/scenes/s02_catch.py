"""S02 · The catch (B02.1-B02.2, 5.91-10.44 s): the plate bounces off the holes ("Wrong"), then
the holed bomber sinks into a cloud bank, comes out under it on approach to the airfield, lands
with a bounce and rolls into its place while the other returned planes taxi in around it, row by
row, with some places left empty.

B02.1 is common.Stage, the approved motion, untouched. B02.2 is `Catch`, a subclass that takes
the same stage on from its held frame (u = stage time - B22), in two halves joined inside the
cloud (about 0.1 s of full white at u = SWAP):

- above: from the held camera, a level nose-first sink; the sea's camera really descends and
  banks of cloud rise past the lens until they close over the aircraft;
- below: the airfield (airfield.py). The camera starts low by the landing and pulls back to
  end exactly on the approved S03 camera.

For S03: `fleet()` and `HOME`/`PLACE` rebuild this scene's last frame (camera F.PHI, F.THETA,
F.ZOOM, F.FD, looking at F.TARGET; hero at HOME, yawed F.YAW, wheels down, holed).
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import common as C  # sets the render profile (before manimgx) and blocks new Gemini requests
import kit.short as ks
import manimgx as m
import numpy as np

import airfield as F
import world as W
from kit import three

DEG = C.DEG
ramp, lerp, clip, affine, then = C.ramp, C.lerp, C.clip, C.affine, C.then

B22 = C.B4 + 2.41 + 0.1  # B02.2 starts: B02.1's voice and the beat gap
SWAP = 0.45  # u inside the cloud: the flight set is swapped for the airfield
TOUCH = 0.84  # wheels meet the apron
LAND = 1.49  # "back": camera and hero come to rest
SETTLED = 1.92  # the last row has taxied in
PLACE = (0, 0)  # the hero's parking place: front row, left, clear of the button rail
HOME = F.rows()[PLACE[0]][PLACE[1]]
NOSE = C.rz(np.degrees(F.YAW)) @ np.array([0.0, 1.0, 0.0])
ROLL_IN = 36.0  # a row taxis this far into its places, from +y
GROW = 0.047 / 0.045  # the holes' size at the end of B02.1
SEA_DROP = 1.6  # how far the sea's camera sinks toward the cloud tops (from 4.4)


def fleet() -> tuple[list, list]:
    """(static set, rows): the airfield of airfield.field() without the painted places (B03.3 marks
    them). A row is (planes, marks): the parked aircraft with their shadows, and what is left in
    its empty places (oil and chocks). The hero's own place is left out; the scene puts
    the hero there."""
    all_rows, gone = F.rows(), set(F.missing())
    rows = []
    for r, row in enumerate(all_rows):
        here = np.array([p for i, p in enumerate(row) if (r, i) not in gone and (r, i) != PLACE]).reshape(-1, 3)
        empty = [p for i, p in enumerate(row) if (r, i) in gone]
        planes = F.parked([np.empty((0, 3))] * r + [here])
        marks = None
        if empty:
            bays = F.empty_bays(empty)  # wash, oil, paint, chocks, ropes
            marks = m.Group(bays[1], bays[3], bays[4])  # as the S03 still has them, without paint
        rows.append((planes, marks))
    assert sum(len(r) for r in all_rows) - len(gone) == 359
    last = float(all_rows[-1][0][1])
    huts = [F.quonset(-96, last + 50), F.quonset(-34, last + 74, 30), F.quonset(78, last + 55), F.tower(32, last + 60)]
    veils = [F.veil(y + F.SPACING_Y / 2, a, h) for y, a, h in ((last + 30, 0.35, 20.0), (F.FIRST + 18 * F.SPACING_Y, 0.30, 14.0),
                                                               (F.FIRST + 11 * F.SPACING_Y, 0.24, 11.0),
                                                               (F.FIRST + 6 * F.SPACING_Y, 0.16, 9.0))]
    ground = [F.ground(), F.beyond(30 * 24.0 - 4)]
    return [*ground, *huts, F.veil(620.0, 1.0, 22.0), *veils], rows


class Cloud:
    """The bank we sink through, in front of everything: crisp cut-outs from sky/clouds.c that
    rise past the lens and veil the aircraft, and a solid deck that closes for a moment around
    SWAP. Then it all lifts off upward behind one ragged, grey-bellied base: we have come out
    underneath, and no puff is ever left over the apron. All on one card just ahead of the camera."""

    NEAR = 3.0
    VIEWS = (dict(pitch=30.0, heading=250.0, pos=(-14.0, 22.0, 5.5)), dict(pitch=40.0, heading=40.0, pos=(8.0, 61.0, 6.0)))
    LIFT, GONE = 0.485, 0.615  # the base passes up the frame
    #        sheet, mirrored, u from, u to, size from, to, centre height from, to (frames, 0 = middle, + = down)
    SHEETS = ((0, False, 0.14, 0.62, 1.08, 1.34, 1.12, -0.22),
              (1, True, 0.30, 0.62, 1.10, 1.45, 1.02, -0.55))

    def __init__(self, scene):
        self.size = (m.config.pixel_width, m.config.pixel_height)
        w, h = self.size
        rng_a, rng_b = (W.fbm(h, w, max(w // 6, 8), seed, 5).astype(np.float32) for seed in (631, 632))
        sheets = [self.cut_out(view, rng_a) for view in self.VIEWS]
        self.sheets = [sheets[k][:, ::-1] if mirrored else sheets[k] for k, mirrored, *_ in self.SHEETS]
        yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        self.base_line = yy + 0.34 * (rng_a - rng_a.mean()) + 0.14 * (rng_b - rng_b.mean())  # ragged, not straight
        sky = W.C.replace(W.SKIES["high"][0], cover=0.95, haze=900.0, glow=0.0)
        deck = W.C.render(sky, w, h, samples=3, half_v=26.0, pitch=48.0, heading=135.0, pos=(8.0, 61.0, 6.2)).astype(np.float32)
        lum = deck.mean(-1)
        lo, hi = np.percentile(lum, (2, 98))
        ragged = np.clip((lum - lo) / (hi - lo), 0, 1) + 0.55 * (rng_b - rng_b.mean())
        self.deck = np.dstack([deck, np.clip(ragged, 0, 1).astype(np.float32)])
        self.card = C.quad_mob(W.frozen(np.zeros((h, w, 4), np.uint8)))
        self.layer = C.Layer()
        scene.add(self.layer.group)

    def cut_out(self, view, noise) -> np.ndarray:
        """One render over a black sea and one over a white sea give each pixel's cover. The
        sheet's own edges are eaten away unevenly, so none shows as a line."""
        sky = W.C.replace(W.SKIES["high"][0], cover=0.6, haze=900.0, glow=0.0)
        black, white = (W.C.render(W.C.replace(sky, sea=sea), *self.size, samples=3, half_v=26.0, **view).astype(np.float32)
                        for sea in ("#000000", "#FFFFFF"))
        through = (white - black).mean(-1)
        a = 1 - np.clip(through / np.percentile(through, 99.5), 0, 1)
        rgb = np.clip(black / np.maximum(a, 0.15)[..., None], 0, 255)
        h, w = a.shape
        yy = np.minimum(np.arange(h)[::-1], np.arange(h))[:, None] / (0.16 * h)
        xx = np.minimum(np.arange(w)[::-1], np.arange(w))[None] / (0.08 * w)
        edge = np.clip((np.minimum(yy, xx) - 1.6 * (noise - 0.3)) * 1.6, 0, 1)
        edge[[0, -1]] = 0
        edge[:, [0, -1]] = 0
        return np.dstack([rgb, a * edge]).astype(np.float32)

    def place(self, sheet: np.ndarray, size: float, down: float) -> np.ndarray:
        """The sheet `size` times the frame, its centre `down` frames below the frame's."""
        w, h = self.size
        x = (np.arange(w) - w / 2) / size + w / 2
        y = (np.arange(h) - h / 2 - down * h) / size + h / 2
        x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
        fx, fy = (x - x0).astype(np.float32)[None, :, None], (y - y0).astype(np.float32)[:, None, None]
        out = np.zeros((h, w, 4), np.float32)
        for dy, wy in ((0, 1 - fy), (1, fy)):
            for dx, wx in ((0, 1 - fx), (1, fx)):
                yy, xx = y0 + dy, x0 + dx
                inside = ((yy >= 0) & (yy < h))[:, None, None] & ((xx >= 0) & (xx < w))[None, :, None]
                out += sheet[np.clip(yy, 0, h - 1)][:, np.clip(xx, 0, w - 1)] * inside * (wy * wx)
        return out

    def picture(self, u: float):
        # fully closed on the three frames u = 0.41-0.48
        close = clip((u - 0.32) / 0.09) ** 1.6
        col, a = np.zeros((*self.size[::-1], 3), np.float32), np.zeros(self.size[::-1], np.float32)
        if close > 0.001:  # the deck: bright billows close first, hollows tear first
            deck = self.place(self.deck, 1.12 + 0.35 * u, 0.30 * (SWAP - u))
            a = np.clip((0.9 * deck[..., 3] + 1.9 * close - 1.35) / 0.16, 0, 1)
            col = deck[..., :3]
        for sheet, (_, _, t0, t1, s0, s1, y0, y1) in zip(self.sheets, self.SHEETS):
            if not t0 < u < t1:
                continue
            x = (u - t0) / (t1 - t0)
            layer = self.place(sheet, s0 + (s1 - s0) * x, y0 + (y1 - y0) * x)
            la = layer[..., 3]
            na = la + a * (1 - la)
            col = (layer[..., :3] * la[..., None] + col * (a * (1 - la))[..., None]) / np.maximum(na, 1e-4)[..., None]
            a = na
        if u > self.LIFT:
            base = 1.30 - 2.1 * clip((u - self.LIFT) / (self.GONE - self.LIFT))  # in frames from the top
            above = base - self.base_line
            belly = 0.6 * np.clip(1 - above / 0.28, 0, 1)[..., None]  # shaded where we see it from below
            col = col * (1 - belly) + np.array([128, 146, 172], np.float32) * belly
            a = a * np.clip(above / 0.07, 0, 1)
        return col, a

    def update(self, u: float, eye, phi: float, theta: float, fpu: float):
        col, a = self.picture(u) if 0.08 < u < self.GONE else (None, None)
        if a is None or a.max() < 0.01:
            self.layer.show([])
            return
        tex = np.dstack([np.clip(col, 0, 255), a * 255]).astype(np.uint8)
        tex.flags.writeable = False
        right, up, fwd = W.cam_basis(phi, theta)
        c = eye + fwd * self.NEAR
        hw, hh = (x / 2 * self.NEAR / fpu * 1.01 for x in (m.config.frame_width, m.config.frame_height))
        self.card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh,
                                     c + right * hw - up * hh, c - right * hw - up * hh])
        self.card.paint = self.card.paint.but(texture=tex)
        self.layer.show([self.card])


class Dust:
    """The puff off the tyres at touch-down, and a smaller one at the second contact."""

    LIFE = 0.45

    def __init__(self, scene, wheels_at):
        """`wheels_at(u)`: where the two main wheels meet the ground."""
        n = 96
        yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
        round_ = np.clip(1 - np.hypot(xx, yy), 0, 1)
        self.textures = []
        for v in range(3):
            a = np.clip(round_**0.8 * (2.4 * W.fbm(n, n, 24, 741 + v, 4) - 0.55), 0, 1)
            col = np.array([196, 178, 152.0]) + 40 * (W.fbm(n, n, 32, 761 + v, 4) - 0.5)[..., None]
            self.textures.append([W.frozen(np.dstack([col, a * 220 * k / 6]).astype(np.uint8)) for k in range(1, 7)])
        rng = np.random.default_rng(19)
        self.puffs = []
        for born, strength, count in ((TOUCH, 1.0, 8), (TOUCH + 0.2, 0.65, 4)):
            for wheel in wheels_at(born):
                for _ in range(count):
                    drift = -NOSE * rng.uniform(1.0, 7.0) + np.array([*rng.normal(0, 1.6, 2), rng.uniform(0.1, 1.1)])
                    self.puffs.append((born + rng.uniform(0, 0.07), wheel + [*rng.normal(0, 0.2, 2), 0.15], drift,
                                       strength * rng.uniform(0.35, 0.75), int(rng.integers(3)), C.quad_mob(self.textures[0][5])))
        self.layer = C.Layer()
        scene.add(self.layer.group)

    def update(self, u: float, phi: float, theta: float):
        right, up, _ = W.cam_basis(phi, theta)
        shown = []
        for born, at, drift, size, v, mob in self.puffs:
            d = (u - born) / self.LIFE
            if not 0 <= d < 1:
                continue
            c = at + drift * self.LIFE * (1 - (1 - d) ** 2)
            half = size * (0.35 + 1.15 * (1 - (1 - d) ** 2.5))
            mob.points = np.array([c - right * half + up * half, c + right * half + up * half,
                                   c + right * half - up * half, c - right * half - up * half])
            mob.paint = mob.paint.but(texture=self.textures[v][max(int(round(6 * (1 - d) ** 0.8)) - 1, 0)])
            shown.append(mob)
        self.layer.show(shown)


class CastShadow:
    """The aircraft's own outline on the apron, from every triangle of it, softer the higher it is."""

    LEAN = np.array([0.20, 0.30])  # how far the shadow slides per unit of height
    RES = 22  # texels per unit

    def __init__(self, scene):
        self.layer = C.Layer()
        scene.add(self.layer.group)

    def update(self, rigs, strength: float, height: float):
        from PIL import Image, ImageDraw, ImageFilter

        if strength < 0.03:
            self.layer.show([])
            return
        flat = []
        for rig in rigs:
            for leaf, _ in rig.rest:
                P = np.asarray(leaf.points)
                flat.append((P[:, :2] - self.LEAN * (P[:, 2:3] - W.GROUND), np.asarray(leaf.triangles).reshape(-1, 3)))
        pad = 0.6
        lo = np.min([q.min(0) for q, _ in flat], axis=0) - pad
        hi = np.max([q.max(0) for q, _ in flat], axis=0) + pad
        w, h = (int(v) for v in np.ceil((hi - lo) * self.RES))
        img = Image.new("L", (w, h))
        draw = ImageDraw.Draw(img)
        for q, tri in flat:
            px = (q - lo) * self.RES
            px[:, 1] = h - px[:, 1]
            for corners in px[tri]:
                draw.polygon(corners.ravel().tolist(), fill=255)
        a = np.asarray(img.filter(ImageFilter.GaussianBlur(2.0 + 1.6 * height)), float) * strength
        tex = W.frozen(np.dstack([np.zeros((h, w, 3)), a]).astype(np.uint8))
        top = lo + np.array([w, h]) / self.RES
        z = W.GROUND + 0.016
        V = np.array([[lo[0], top[1], z], [top[0], top[1], z], [top[0], lo[1], z], [lo[0], lo[1], z]])
        uv = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
        self.layer.show([W.textured(V, np.array([[0, 1, 2], [0, 2, 3]]), uv, tex, lit=False)])


class Catch(C.Stage):
    def __init__(self, scene):
        super().__init__(scene)
        self.build_field()
        self.shadow_cast = CastShadow(scene)
        self.dust = Dust(scene, self.wheels_at)
        self.cloud = Cloud(scene)
        # where B02.1 leaves the camera and the hero
        v = C.keys(B22, C.CAM)
        phi, theta, zoom = float(v[0]), float(v[1]), float(v[2])
        right, up, fwd = W.cam_basis(phi, theta)
        r, u_ = three.camera_basis(phi * DEG, theta * DEG)
        eye = v[3:6] - (v[6] * r + v[7] * u_) / zoom - fwd * C.FOCAL
        self.h0 = C.plane_pose(B22)[3]
        depth = float((self.h0 - eye) @ fwd)
        fpu = zoom * C.FOCAL
        screen = fpu * np.array([(self.h0 - eye) @ right, (self.h0 - eye) @ up]) / depth
        self.cam0 = dict(phi=phi, theta=theta, fpu=fpu, depth=depth, screen=screen)
        # below the cloud: low beside the landing, looking up the apron
        self.spot = HOME - NOSE * 6.5  # where the wheels touch
        spot = self.spot + np.array([0.0, 0.0, 0.6])
        self.low = dict(phi=71.0, fpu=20.0)
        right, up, fwd = W.cam_basis(self.low["phi"], F.THETA)
        self.low["eye"] = spot - fwd * 19.0 - (right * -0.4 + up * -0.9) * 19.0 / self.low["fpu"]

    def build_field(self):
        static, rows = fleet()
        self.static = static
        self.rows = [(C.Rig(planes), planes, marks) for planes, marks in rows]
        self.row_y = [None] * len(rows)
        self.field_layer = C.Layer()
        self.scene.add(self.field_layer.group)
        self.gear = C.Rig(m.Group(*W.landing_gear()))
        self.gear_layer = C.Layer()
        self.scene.add(self.gear_layer.group)
        self.field_env = m.EnvironmentLight(W.sky_hdr("field"), intensity=0.55)
        shade = W.shadow_texture().astype(float)
        dither = np.random.default_rng(3).random(shade.shape[:2])  # faint shadows ring without it
        self.hero_shades = [W.frozen(np.dstack([shade[..., :3], np.floor(shade[..., 3] * k / 8 + dither)]).astype(np.uint8))
                            for k in range(1, 9)]
        self.hero_shade_layer = C.Layer()
        self.scene.add(self.hero_shade_layer.group)

    # ── B02.1 is the approved stage; B02.2 starts from its held frame ───────────────────
    def at(self, t):
        if t <= B22:
            super().at(t)
            for layer in (self.field_layer, self.gear_layer, self.hero_shade_layer, self.shadow_cast.layer,
                          self.dust.layer, self.cloud.layer):
                layer.show([])
            return
        u = t - B22
        if u < SWAP:
            self.above(t, u)
        else:
            self.below(t, u)

    def aim(self, phi, theta, fpu, eye, focal):
        cam = self.scene.camera
        _, _, fwd = W.cam_basis(phi, theta)
        cam.phi_tracker.set_value(phi * DEG)
        cam.theta_tracker.set_value(theta * DEG)
        cam.focal_distance_tracker.set_value(focal)
        cam.zoom_tracker.set_value(fpu / focal)
        cam.frame.move_to(eye + fwd * focal)

    # ── above the cloud ─────────────────────────────────────────────────────────────────
    def above(self, t, u):
        """Level and nose first, the bomber sinks away from us into the bank."""
        a = self.cam0
        go = clip(u / SWAP) ** 1.7
        phi, theta = a["phi"] + 4.0 * go, a["theta"] - 2.0 * go
        fpu, depth = a["fpu"] * (1 - 0.07 * go), a["depth"] * (1 + 0.10 * go)
        screen = a["screen"] + np.array([0.15, -1.5]) * go
        right, up, fwd = W.cam_basis(phi, theta)
        eye = self.h0 - fwd * depth - (right * screen[0] + up * screen[1]) * depth / fpu
        self.aim(phi, theta, fpu, eye, C.FOCAL)
        pitch = -6.0 * ramp(u, 0.0, 0.35)
        bob = C.plane_pose(t)[3] - self.h0
        self.place_hero(t, affine(C.rx(pitch), self.h0 + bob))
        self.dismiss(t, u, phi, theta)
        for layer in (self.field_layer, self.gear_layer, self.hero_shade_layer, self.shadow_cast.layer, self.dust.layer):
            layer.show([])
        self.update_lights(t, theta)
        self.sea(t, u, phi, theta)
        self.place_card(phi, theta, fpu / C.FOCAL, C.FOCAL, 60.0)
        self.cloud.update(u, eye, phi, theta, fpu)

    def sea(self, t, u, phi, theta):
        """Stage.update_sky's "high" sea, with the sky camera sinking toward the cloud tops."""
        sky, view = W.SKIES["high"]
        view = dict(view)
        h0, phi_ref, theta_ref = view["heading"], 50, -72
        view["heading"] = round(h0 - (theta - theta_ref), 3)
        view["pitch"] = round(view["pitch"] + 0.5 * (phi_ref - phi), 3)
        x, y, z = view["pos"]
        view["pos"] = (x, y, round(z - SEA_DROP * clip(u / SWAP) ** 1.7, 4))
        along = np.radians(h0 + theta_ref + 90)
        d = C.DRIFT * (t - C.T_REF)
        drift = (round(float(d * np.sin(along)), 4), round(float(d * np.cos(along)), 4))
        self.paint_card(self.cached_sky(sky, view, drift))

    # ── below the cloud ─────────────────────────────────────────────────────────────────
    @staticmethod
    def landing(u):
        """(position, yaw, pitch, height): down the approach, two bounces, a braking roll that
        swings into the bay."""
        if u < TOUCH:
            left = clip((TOUCH - u) / (TOUCH - SWAP))
            run, height = 6.5 + 9.0 * left, 4.4 * left**1.5
        else:
            run = 6.5 * (1 - clip((u - TOUCH) / (LAND - TOUCH))) ** 2.25
            height = (0.55 * math.sin(math.pi * clip((u - TOUCH) / 0.2))
                      + 0.14 * math.sin(math.pi * clip((u - TOUCH - 0.2) / 0.13)))
        yaw = np.degrees(F.YAW) - 22.0 * (1 - ramp(u, TOUCH, LAND))
        pitch = 7.0 * ramp(u, SWAP + 0.1, TOUCH - 0.03) * (1 - ramp(u, TOUCH + 0.1, TOUCH + 0.38))
        return HOME - NOSE * run + np.array([0.0, 0.0, height]), float(yaw), float(pitch), height

    def landing_matrix(self, u):
        pos, yaw, pitch, _ = self.landing(u)
        # nose up turns about the main wheels, so they are what touches
        wheels = np.array([0.0, 0.2, W.GROUND])
        return then(affine(C.rx(pitch), about=wheels), affine(C.rz(yaw), pos))

    def wheels_at(self, u):
        M = self.landing_matrix(u)
        return [M[:, :3] @ np.array([side * W.ENG_X, 0.2, W.GROUND]) + M[:, 3] for side in (-1, 1)]

    def below(self, t, u):
        e = 0.10 * ramp(u, SWAP, 1.0, "linear") + 0.90 * ramp(u, 0.92, LAND)
        phi = self.low["phi"] + (F.PHI - self.low["phi"]) * e
        fpu = self.low["fpu"] * (F.ZOOM * F.FD / self.low["fpu"]) ** e
        M = self.landing_matrix(u)
        pos, *_, height = self.landing(u)
        # the low camera tracks the aircraft over the ground, so the roll never leaves the frame
        track = (pos - self.spot) * [0.85, 0.5, 0.0]
        eye = lerp(self.low["eye"] + track, F.EYE, e)
        self.aim(phi, F.THETA, fpu, eye, F.FD)
        self.place_hero(t, M)
        self.gear.place(M)
        self.gear_layer.show([self.gear.mob])
        self.dismiss(t, u, phi, F.THETA)
        self.field_lights()
        self.update_field(u, pos, height)
        self.shadow_cast.update([self.body, self.gear], 0.42 * (1 - clip(height / 9.0)) * (1 - 0.75 * ramp(u, 1.1, LAND)), height)
        self.dust.update(u, phi, F.THETA)
        self.field_sky(phi, fpu, fpu / F.FD)
        self.cloud.update(u, eye, phi, F.THETA, fpu)

    # ── the hero ────────────────────────────────────────────────────────────────────────
    def place_hero(self, t, M):
        self.body.place(M)
        turn = C.PROP_RATE * (t - C.T_HERO1)
        for k, rig in enumerate(self.props):
            side = 1 if k < 3 else -1
            hub = (side * W.ENG_X, 1.40, W.ENG_Z)
            rig.place(then(affine(C.ry(-turn), about=hub), M))
        for h in self.holes:
            h["rig"].place(then(affine(np.eye(3) * GROW, about=h["p"] + h["n"] * 0.012), M))
        self.hole_layer.show([h["rig"].mob for h in self.holes])

    # ── what B02.1 left in the air: plate, sparks and WRONG whip away ───────────────────
    def dismiss(self, t, u, phi, theta):
        for layer in (self.flak_layer, self.ray_layer, self.flare_layer, self.shadow_layer):
            layer.show([])
        right, up, _ = W.cam_basis(self.cam0["phi"], self.cam0["theta"])
        gone = clip(u / 0.34) ** 1.3  # on its way from the first frame
        away = right * 6.0 + up * 5.5
        if u < 0.34:
            p = self.hero_pose(B22)
            R = C.rz(p[4] + 190 * gone) @ C.ry(p[3] + 220 * gone) @ C.rx(p[5] + 140 * gone)
            self.plate.place(np.column_stack([R, p[:3] + away * gone - R @ self.mid]))
            self.plate_layer.show([self.plate.mob])
        else:
            self.plate_layer.show([])
        if u < 0.17:
            self.update_effects(B22, phi, theta)  # the held spray, turned to this camera
            k = ramp(u, 0.0, 0.17, "in3")
            for *_, mob in self.sparks:
                pts = np.asarray(mob.points)
                mid = pts.mean(0)
                mob.points = mid + (pts - mid) * (1 - 0.85 * k) + away * 0.8 * k + (mid - self.hinge) * 1.6 * k
        else:
            self.spark_layer.show([])
        self.flak_layer.show([])
        self.flash.intensity = float(0.7 * (1 - ramp(u, 0.0, 0.2)))
        if u < 0.24:
            self.word.move_to(self.word_home + m.UP * 7.5 * ramp(u, 0.0, 0.26, "in3"))
            left = 1 - ramp(u, 0.08, 0.22)
            self.word.set_fill(opacity=left).set_stroke(opacity=0.65 * left, background=True)
            self.word_layer.show([self.word])
        else:
            self.word_layer.show([])

    # ── the airfield ────────────────────────────────────────────────────────────────────
    def update_field(self, u, hero, height):
        shown = list(self.static[:-5])  # ground and huts; the five veils go over the rows
        for r, (rig, planes, marks) in enumerate(self.rows):
            # front rows first, after the touch-down is read; starts and ends both run backwards
            # in order, so no row catches the one ahead. The near rows are still taxiing on "back".
            start, end = 0.80 + 0.03 * r, min(1.66 + 0.015 * r, SETTLED)
            if marks is not None and (r < 3 or u >= start):  # near chocks are there from the first look
                shown.append(marks)
            if u < start:
                continue
            x = clip((u - start) / (end - start))
            dy = round(float(ROLL_IN * (1 - x) ** 1.6), 4)
            if dy != self.row_y[r]:
                rig.place(affine(shift=(0.0, dy, 0.0)))
                self.row_y[r] = dy
            shown.append(planes)
        shown += self.static[-5:]
        self.field_layer.show(shown)
        k = int(round(8 * clip(1 - height / 2.5)))  # the soft patch every parked plane has
        if k:
            V, tri, uv = F._quads([(hero[0] - 0.15, hero[1] - 0.25, 7.0, 5.4)], W.GROUND + 0.013)
            self.hero_shade_layer.show([W.textured(V, tri, uv, self.hero_shades[k - 1], lit=False)])
        else:
            self.hero_shade_layer.show([])

    def field_lights(self):
        """world.flight_lights(scene, "field", F.THETA, key_i=1.9, env=0.55), on the stage's lamps."""
        self.env.show([self.field_env])
        right, _, fwd = W.cam_basis(90, F.THETA)
        ahead = fwd / np.linalg.norm(fwd)
        for lamp, az, el, power in ((self.key, 252, 30, 1.9), (self.edge, -40, 14, 2.09), (self.fill, 40, -55, 0.3)):
            a, e = np.radians(az), np.radians(el)
            lamp.move_to((right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8)
            lamp.intensity = float(power)

    def field_sky(self, phi, fpu, zoom):
        sky, view = W.SKIES["field"]
        view = dict(view, pitch=round(float(90 - phi), 3),
                    half_v=round(float(np.degrees(np.arctan(m.config.frame_height / 2 / fpu))), 3))
        self.place_card(phi, F.THETA, zoom, F.FD, 3200.0)
        self.paint_card(self.cached_sky(sky, view, (0.0, 0.0)))

    def paint_card(self, img):
        tex = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
        tex.flags.writeable = False
        self.card.paint = self.card.paint.but(texture=tex)

    def cached_sky(self, sky, view, drift):
        """Stage.clouds' disk cache (same key), for any view."""
        import hashlib

        from PIL import Image

        key = hashlib.sha1(repr((sky, sorted(view.items()), drift, self.sky_size, self.sky_samples,
                                 W.C.SOURCE.stat().st_mtime)).encode()).hexdigest()[:20]
        f = self.cache / f"{key}.png"
        if f.exists():
            return np.asarray(Image.open(f))
        img = W.C.render(sky, *self.sky_size, samples=self.sky_samples, drift=drift, **view)
        part = f.with_suffix(".part")
        Image.fromarray(img).save(part, "PNG", compress_level=1)
        part.replace(f)
        return img

    def place_card(self, phi, theta, zoom, focal, depth):
        right, up, fwd = W.cam_basis(phi, theta)
        c = self.scene.camera.frame.get_center() + fwd * depth
        k = (focal + depth) / focal / zoom * 1.004
        hw, hh = m.config.frame_width / 2 * k, m.config.frame_height / 2 * k
        self.card.points = np.array([c - right * hw + up * hh, c + right * hw + up * hh,
                                     c + right * hw - up * hh, c - right * hw - up * hh])


class S02Catch(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        st = self.load_state("S01Hook")
        C.drive(self, Catch(self), st["t_end"], st["carry"])
        self.beat("B02.1")
        assert abs(st["t_end"] + self.time - B22) < 0.02, f"B02.2 starts at stage {st['t_end'] + self.time:.3f}, not {B22}"
        self.beat("B02.2")
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1  # what the clip holds
        end = st["t_end"] + self.time
        self.save_state(t_end=end, carry=st["t_end"] + frames / fps - end)
