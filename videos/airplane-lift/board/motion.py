"""Gate C motion preview: the opening (B01.1 into B02.1, about 12 s) in the approved look.

    board/motion.sh                      # render, then captions and filmstrips

One clock drives everything: each frame the camera, smoke, marks and aircraft are set from
self.time, with the cues of board/shots.yaml (seconds from the video's start).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[2])]

import lookdev as D  # noqa: E402  (sets its own pixel size, so it comes before ks.configure)
import kit.short as ks  # noqa: E402

ks.configure(__file__, "final")

import manimgx as m  # noqa: E402
import numpy as np  # noqa: E402

import aircraft as A  # noqa: E402
import airstills as AS  # noqa: E402
import fiber  # noqa: E402
import skies  # noqa: E402
import tunnel as T  # noqa: E402
from kit import three  # noqa: E402
from mesh import cam_basis  # noqa: E402

BEATS = ["B01.1", "B02.1"]
X, Q, LOOK, DEG = D.X, D.Q, D.LOOK, m.DEGREES
CRUISE = D.CRUISE
PPU = 120  # smoke texture pixels per unit (the frame shows about 110 at 720 wide)
FLOW = 2.2  # flight-seconds per video second


def clip(x):
    return float(np.clip(x, 0.0, 1.0))


def span(t, a, b):
    return clip((t - a) / (b - a))


def smooth(u):
    return u * u * (3 - 2 * u)


def out(u, p=4):
    return 1 - (1 - u) ** p


def back(u, k=2.2):
    u -= 1
    return u * u * ((k + 1) * u + k) + 1


def mix(a, b, u):
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * u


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


class MotionPreview(ks.Short3D):
    def construct(self):
        self.driver = None
        self.hook()
        self.beat("B01.1", hold=0.25)
        self.beat("B02.1", hold=0.25)

    def drive(self, fn):
        """Call fn(t) at every frame (and once now)."""
        if self.driver is not None:
            self.driver.clear_updaters()
            self.remove(self.driver)
        self.driver = m.Group()
        fn(self.time)
        self.driver.add_updater(lambda mob, dt: fn(self.time))
        self.add(self.driver)

    def lens(self):
        cam = self.camera
        cam.tone_mapping = "agx"
        cam.exposure, cam.bloom, cam.ambient_occlusion = X["cam"]["exposure"], X["cam"]["bloom"], X["cam"]["ssao"]
        return cam

    # ── B01.1: the school story, broken ──────────────────────────────────────────────────
    def hook(self):
        cam = self.lens()
        wing_span, sheet = (-1.9, T.BACK), 0.1
        air = fiber.Air(CRUISE, PPU)
        pin = np.array([0.45, 0.0, -0.3])
        self.set_camera_orientation(phi=80 * DEG, theta=-74 * DEG, zoom=1.02, focal_distance=20)

        def paint(y, ft, strength, seed, near_end=wing_span[0], hide=0.94, density=1.0):
            hidden = (*D.veil(*self.angles, (near_end, T.BACK), y), hide)
            return air.texture(t=ft, seed=seed, opacity=strength, veil=hidden, density=density)

        self.angles = (80.0, -74.0)
        size = ((fiber.X1 - fiber.X0, 0, 0), (0, 0, fiber.Z0 - fiber.Z1))
        near = T._plane((fiber.X0, sheet, fiber.Z1), *size, paint(sheet, 3.0, 0.765, 0))
        far = T._plane((fiber.X0, 2.5, fiber.Z1), *size, paint(2.5, 3.0, 0.25, 40))
        T.lights(self)
        path, struck = m.Group(), m.Group()
        wing = T.wing(CRUISE, span=wing_span)
        mount = T.spar(CRUISE, span=wing_span)
        holder, race = m.Group(wing), m.Group()
        self.add(T.room(), holder, mount)
        xs, zs = D.over_top(CRUISE)
        n, y = len(xs), -2.05
        mid = n // 2
        rng = np.random.default_rng(11)
        scatter = rng.uniform((2.5, -1.4), (6.0, 1.4), (40, 2))

        def swap(holder, *new):
            holder.remove(*holder.submobjects)
            if new:
                holder.add(*new)

        def frame(t):
            u = out(span(t, 0.0, 4.0), 3)
            phi, theta = 80 - 2 * u, -74 + 4 * u
            zoom = 1.02 + 0.08 * u
            p = mix((0.45, 0.0, -0.3), (0.6, 0.0, -0.3), u)
            s = t - 3.42  # the cross lands
            if 0 <= s < 0.18:
                p = p + np.array([0.0, 0.0, 0.09 * np.sin(2 * np.pi * 14 * s) * (1 - s / 0.18)])
            # B02.1: one swing from the 3/4 hook view to the side-on race view
            w = smooth(span(t, 4.4, 5.85))
            phi, theta = float(mix(phi, 85.5, w)), float(mix(theta, -83 + 2 * span(t, 5.85, 11.9), w))
            zoom = float(mix(zoom, 1.14, w))
            p = mix(p, (0.95, 0.0, -0.1), w)
            cam.focal_distance_tracker.set_value(float(mix(20, 34, w)))
            near_end, y_near = float(mix(wing_span[0], T.SPAN[0], w)), float(mix(sheet, T.SHEET, w))
            if 0 < w and abs(near_end - self.near_end) > 1e-4:
                swap(holder, T.wing(CRUISE, span=(near_end, T.BACK)))
                self.near_end = near_end
            pin[:] = p
            self.angles = (phi, theta)
            cam.phi_tracker.set_value(phi * DEG)
            cam.theta_tracker.set_value(theta * DEG)
            cam.zoom_tracker.set_value(zoom)
            flash = np.exp(-((t - 3.04) / 0.07) ** 2)
            cam.exposure = X["cam"]["exposure"] * (1 + 0.22 * flash)
            ft = 3.0 + FLOW * t
            dim = float(mix(1.0, 0.65, smooth(span(t, 6.23, 6.8))))
            pts = near.points.copy()
            pts[:, 1] = y_near
            near.points = pts
            near.paint = near.paint.but(texture=paint(y_near, ft, float(mix(0.765, 0.9, w)), 0, near_end,
                                                      float(mix(0.94, 0.72, w)), dim))
            far.paint = far.paint.but(texture=paint(2.5, ft, 0.25 * (1 - w), 40, near_end))

            story = self.race(t - 4.25)
            swap(race, *story)
            marks, cross = [], []
            if t >= 4.7:
                pass
            elif t < 2.64:  # the claim draws itself, and a dot travels it
                k = int(smooth(span(t, 0.09, 1.1)) * n)
                if k > 6:
                    marks.append(T.dashed(xs[:k], zs[:k], LOOK.highlight, width=0.085, y=y))
                d = span(t, 1.14, 2.2)
                if 0 < d < 1:
                    i = int(smooth(d) * (n - 1))
                    marks.append(T.marker((xs[i], zs[i]), Q("top"), r=0.13, y=y - 0.05,
                                          opacity=float(min(1, d * 8, (1 - d) * 8))))
            elif t < 3.0:  # it turns red and jolts
                s = t - 2.64
                jolt = 0.16 * np.sin(2 * np.pi * 9 * s) * np.exp(-s * 7) * np.sin(np.linspace(0, np.pi, n))
                marks.append(T.dashed(xs, zs + jolt, Q("myth"), width=0.1, y=y))
            else:  # snapped: the halves fly apart into open air, then blow away
                d = out(span(t, 3.0, 3.5), 3)
                gone = span(t, 4.0, 4.7)
                halves = [(xs[:mid - 9], zs[:mid - 9] + d * np.linspace(0.0, 0.5, mid - 9)),
                          (xs[mid + 9:] + d * np.linspace(0.15, 0.35, n - mid - 9),
                           zs[mid + 9:] + d * np.linspace(0.05, 0.55, n - mid - 9))]
                if gone <= 0:
                    marks += [T.dashed(a, b, Q("myth"), width=0.1, y=y) for a, b in halves]
                else:
                    for h, (a, b) in enumerate(halves):
                        for j, ids in enumerate(np.array_split(np.arange(len(a)), 9)):
                            dx, dz = scatter[(h * 9 + j) % len(scatter)] * gone
                            marks.append(T.dashed(a[ids] + dx, b[ids] + dz, Q("myth"), width=0.09, y=y, dash=1.0))
            if 3.42 <= t < 4.7:
                grow = back(span(t, 3.42, 3.66))
                gone = span(t, 4.0, 4.7)
                size_ = 0.85 * (1.9 - 0.9 * grow)
                cross.append(T.cross((xs[mid] - 0.1 + 3.5 * gone, zs[mid] + 0.55 + 0.4 * gone), size_, Q("myth"),
                                     width=0.15 * size_ / 0.85, y=y - 0.1))
            swap(path, *marks)
            swap(struck, *cross)

        three.pin_to_screen(self, lambda: pin, np.asarray(D.CORE, float))
        self.add(near)
        self.add(far, path, struck, race)
        self.near_end = wing_span[0]
        self.drive(frame)

    # ── B02.1: the race story, told as a diagram ─────────────────────────────────────────
    def race(self, s):
        """The marks at `s` seconds into the beat: two packets meet the nose, part, draw their
        routes and reach the finish line together."""
        if s < 2.84:
            return []
        marks, f = [], span(s, 3.48, 6.96)
        come = out(span(s, 2.84, 3.48), 2)
        for side, colour in ((1, Q("top")), (-1, Q("bottom"))):
            xs, zs = D.story_path(CRUISE, side)
            k = int(f * (len(xs) - 1))
            if k > 4:
                marks.append(T.dashed(xs[: k + 1], zs[: k + 1], colour, width=0.055, dash=0.2, gap=0.14,
                                      y=D.FRONT - 0.2, opacity=0.8))
            at = (xs[k] - 1.6 * (1 - come), zs[k] + side * 0.16 * (1 - come))
            ping = np.exp(-((s - 7.02) / 0.1) ** 2)
            marks.append(T.marker(at, colour, r=float(0.17 * (1 + 0.6 * ping)), y=D.FRONT - 0.3 - 0.01 * side,
                                  opacity=float(min(1.0, 4 * come + 0.01))))
        if s >= 5.49:
            fall = 2.6 * (1 - back(span(s, 5.49, 5.95), 1.2))
            z = np.linspace(CRUISE.tail.imag - 2.0, CRUISE.tail.imag + 1.55, 60) + fall
            marks.append(T.dashed(np.full_like(z, CRUISE.tail.real + 0.04), z, Q("myth"), width=0.085, dash=0.24,
                                  gap=0.16, y=D.FRONT - 0.15))
        return marks

    # ── B01.2: two things everyone has seen ──────────────────────────────────────────────
    def sky(self):
        cam = self.lens()
        self.driver.clear_updaters()
        cam.frame.clear_updaters()
        self.remove(*[mob for mob in list(self.mobjects) if mob not in (cam.frame, self._caption)])
        self.driver = None
        t0 = self.time
        pin = np.array([0.15, 0.0, -0.2])
        screen = np.array([-0.35, 0.65, 0.0])
        self.set_camera_orientation(phi=64 * DEG, theta=-112 * DEG, zoom=1.28, focal_distance=30)
        three.pin_to_screen(self, lambda: pin, screen)
        skies.flight_lights(self, "open", -110)
        card = skies.backdrop(self, "open", depth=15.0)
        uv0 = card.uvs.copy()

        dart_air, jet_air = AS.dart_vapour(), AS.jet_vapour()
        dart = Pose(A.paper_plane(), *[v[0] for v in dart_air])
        jet = Pose(A.jet(), *[v[0] for v in jet_air])
        dart.set(0.0, 8 * DEG, (14.0, 0, 0))
        jet.set(0.0, 0.0, (16.0, 0, 0))
        self.add(card, dart.group, jet.group)

        def flow(sheets, t):
            for mob, seed, kw in sheets:
                tex = fiber.veil_texture.__wrapped__(seed=seed, w=512, h=192, phase=1.7 * t, **kw)
                mob.paint = mob.paint.but(texture=tex)

        def frame(t):
            s = t - t0  # seconds into the beat
            swing = smooth(span(s, 3.2, 3.75))
            phi = float(mix(64, 76, swing))
            theta = float(mix(-112 + min(s, 3.2) * 1.2, -108, swing))
            zoom = float(mix(1.28, 1.05, swing))
            pin[:] = mix((0.15, 0.0, -0.2), (0.0, 0.0, 0.0), swing)
            screen[:] = mix((-0.35, 0.65, 0.0), (-0.18, 0.6, 0.0), swing)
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
            # the clouds slide past: a slightly magnified sky, its window moving
            slide = 0.085 * (1 - clip(s / 5.9)) + 0.0 * s
            rush = 1 - out(span(s, 0.0, 0.45), 3)
            uv = uv0 * np.array([0.9, 0.96]) + np.array([min(slide + 0.015 * rush, 0.1), 0.02])
            card.uvs = uv

            # the dart: sweeps in with the new sky, bobs and banks, tips up, and flies on
            come = out(span(s, 0.0, 1.35), 3)
            go = span(s, 3.0, 3.55) ** 2.2
            climb = smooth(span(s, 2.05, 2.75))
            at = np.array([11.0 * (1 - come) - 13.0 * go, 0.0, 0.12 * np.sin(2 * np.pi * 0.8 * s) + 0.55 * climb])
            roll = 12 * DEG * np.sin(2 * np.pi * 0.45 * s + 0.6) * (1 - 0.5 * climb)
            dart.set(roll, (3 + 5 * come + 7 * climb) * DEG, at)
            # the jet: shoots in, rolls onto its back on the words, holds it
            come = out(span(s, 3.3, 4.0), 3)
            drift = -0.35 * span(s, 4.0, 5.9)  # it holds, inverted, to the end
            over = smooth(span(s, 3.91, 4.77))
            jet.set(np.pi * over, 0.0, np.array([15.0 * (1 - come) + drift, 0.0, 0.05 * np.sin(2 * np.pi * 0.9 * s)]))
            if s < 3.6:
                flow(dart_air, s)
            if s > 3.2:
                flow(jet_air, s)

        self.drive(frame)


def whip(video: Path, out_path: Path, cut: float, half: float = 0.11, fps: int = 30) -> Path:
    """A whip pan across the cut, with motion blur: the old set is flung out to the left, the new
    one flies in from the right and settles."""
    import subprocess

    from PIL import Image  # noqa: F401

    from kit import ffmpeg

    w, h = 720, 1280
    read = subprocess.Popen([ffmpeg(), "-v", "error", "-i", str(video), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                            stdout=subprocess.PIPE)
    write = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
                              "-r", str(fps), "-i", "-", "-i", str(video), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                              "-crf", "14", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out_path)], stdin=subprocess.PIPE)
    n = 0
    while len(raw := read.stdout.read(w * h * 3)) == w * h * 3:
        t = n / fps
        n += 1
        u = (t - cut + 1e-4) / half
        if -1 < u < 1:
            frame = np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(np.float32)
            near = 1 - abs(u)  # 0 at the ends of the whip, 1 at the cut
            shift = int((-1 if u < 0 else 1) * 0.5 * w * near**2)
            length = max(int(0.55 * w * near**1.3), 1)
            pad = w
            wide = np.pad(frame, ((0, 0), (pad, pad), (0, 0)), mode="reflect")
            run = np.cumsum(np.pad(wide, ((0, 0), (1, 0), (0, 0))), axis=1, dtype=np.float64)
            start = pad - shift - length // 2
            blurred = (run[:, start + length:start + length + w] - run[:, start:start + w]) / length
            raw = np.clip(blurred + 0.5, 0, 255).astype(np.uint8).tobytes()
        write.stdin.write(raw)
    write.stdin.close()
    if read.wait() or write.wait():
        raise RuntimeError("whip: ffmpeg failed")
    return out_path


def finish():
    """After the render: the whip, the caption layer, then the filmstrips."""
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
    for b in beats:
        if b["beat"] == "B01.2":  # the only change of set so far
            video = whip(video, build / "motion_preview_whip.mp4", b["start"])
    if cfg:
        video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK,
                        cfg.get("keywords", []), 30)
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
