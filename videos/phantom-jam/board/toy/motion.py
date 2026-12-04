"""Motion preview (Gate C step 2, new look): the hook, B01.1, with the approved trajectories
(scenes/hook.py) in the open-air stadium (stadium_set.py). From the workspace root:

    PYTHONPATH=. systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
        ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render videos/phantom-jam/board/toy/motion.py \
        MotionToy -o videos/phantom-jam/build/motion_toy.mp4
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/toy/motion.py   # captions + strip
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
VDIR = HERE.parents[1]
sys.path[:0] = [str(HERE), str(VDIR / "scenes")]

import stadium_set as ST  # noqa: E402  (configures kit and ManimGX)

import numpy as np  # noqa: E402
import manimgx as m  # noqa: E402

import hook as H  # noqa: E402
import kit.short as ks  # noqa: E402
import world as W  # noqa: E402
from kit import three  # noqa: E402

m.config.pixel_width, m.config.pixel_height = 720, 1280
BEATS = ["B01.1"]
ST.C.LAMP_OFF = "#3E1513"  # dark while cruising, so the brake flick reads
R, HALF = ST.R, ST.HALF


def live(make):
    holder = m.Group(make())

    def upd(h):
        h.remove(*h.submobjects)
        h.add(make())

    holder.add_updater(upd)
    return holder


@lru_cache(maxsize=None)
def count_sign(n):
    """The count board on posts beside GATE 3, facing the opening camera, in frame to the end."""
    p = W.gate_spot(-1.5, SIGN_U)
    to_cam = EYE0 - p
    yaw = float(np.arctan2(to_cam[1], to_cam[0])) + np.pi / 2
    face = ST.SG.dots((("CARS", ST.SG.AMBER, 1), (str(n), ST.SG.AMBER, 2)))
    return ST.SG.board((p[0], p[1], SIGN_Z), SIGN_W, face, phi=82, posts=2, ground=0.0, yaw=yaw)


SIGN_Z, SIGN_W, SIGN_U = 2.5, 2.5, 3.5
# frame 0 stands further back than the first preview's, so the ring ahead and GATE 3 are both in view
EYE0, TGT0, FOV0 = np.array([-12.2, 0.0, 3.0]), np.array([-7.9, -10.7, 0.5]), 68.0
EYE1, TGT1, FOV1 = H.EYE1 + [0.0, 0.0, 0.5], np.array([-5.45, -13.1, -0.15]), 56.0


def nod(t, t0):
    """The nose dips as a car halts at t0 and rebounds (radians, nose up positive)."""
    u = t - t0
    return 0.0 if u < -0.15 or u > 0.7 else float(
        -0.06 * H.smooth((u + 0.15) / 0.15) if u < 0 else -0.06 * np.exp(-u / 0.18) * np.cos(2 * np.pi * u / 0.45))


def cars_at(t):
    old, br, merged, line = H.world_at(t)
    pitch = [0.0] * len(old)
    pitch[0] = nod(t, H.ring[0]["t_stop"])  # the nearest car, on "stopped"
    cs = [ST.C.Car(c.x, c.y, 0.02, c.yaw, ST.L, ST.WHITE, kind="sedan", brake=b > 0.5, girth=1.1, pitch=p)
          for c, b, p in zip(old, br, pitch)]
    back = [(ST.C.Car(c.x - 0.045 * np.cos(c.yaw), c.y - 0.045 * np.sin(c.yaw), 0.0, c.yaw, ST.L, ST.WHITE), b)
            for c, b in zip(cs, br)]
    parts = [m.Group(ST.C.fleet(cs)), W.contact(cs), W.halos(back, 0.7),
             W.gate(merged < 5, 1.0), count_sign(25 + int(merged))]
    if line is not None:  # the red strip grows back from the first car that braked
        a_front, a_back = line
        parts.append(ST.G.solid([ST.ann(R - HALF + 0.05, R + HALF - 0.05, 0.016, min(a_front, a_back) - 0.03,
                                        max(a_front, a_back), 90)], "#FF4A47", lit=False, opacity=0.72))
    return m.Group(*parts)


def build(self, clock):
    env = ST.stage.env_hdr(HERE / "env_braess.hdr")
    # the stills' light turned with the camera: the sun sits behind the lens, as in the approved
    # stills, so the stands in view are lit warm and the lane is out of their shadow
    self.add(m.EnvironmentLight(env, intensity=0.34),
             m.SunLight(np.array((-3.9, 5.7, 5.5)), color="#FFC878", intensity=3.2, shadows=True),
             m.SunLight(np.array((6.2, -2.7, 2.5)), color="#9FC0FF", intensity=0.6, shadows=False))
    d = TGT0 - EYE0 + TGT1 - EYE1
    az = float(np.degrees(np.arctan2(d[1], d[0])))
    self.add(ST.ground(), ST.road(), W.stands(), W.wall(), ST.H.sky(az, spread=130, radius=60.0))

    def view(t):
        k = H.smooth((t - 0.2) / 3.9)
        return (EYE0 + (EYE1 - EYE0) * k, TGT0 + (TGT1 - TGT0) * k,
                FOV0 + (FOV1 - FOV0) * k)

    pin = {"tgt": TGT0.copy()}

    def cam_at(t):
        eye, tgt, fov = view(t)
        v = W.shot(eye, tgt, fov, H.AT)
        cam = self.camera
        cam.phi_tracker.set_value(v["phi"] * W.DEG)
        th = v["theta"] * W.DEG
        cur = cam.theta_tracker.get_value()
        cam.theta_tracker.set_value(th + 2 * np.pi * round((cur - th) / (2 * np.pi)))
        cam.zoom_tracker.set_value(v["zoom"])
        cam.focal_distance_tracker.set_value(v["focal"])
        pin["tgt"][:] = tgt

    self.camera.tone_mapping = "agx"
    self.camera.exposure = 0.9
    self.camera.bloom, self.camera.ambient_occlusion = 0.05, 0.6
    cam_at(clock())
    three.pin_to_screen(self, lambda: pin["tgt"], W.screen(*H.AT))
    rig = m.Dot().set_opacity(0)
    rig.add_updater(lambda _: cam_at(clock()))
    self.add(rig, live(lambda: cars_at(clock())))


class MotionToy(ks.Short3D):
    def construct(self):
        t0 = self.time
        build(self, lambda: min(self.time - t0, H.T_END))
        idle = [m.UpdateFromAlphaFunc(m.Dot().set_opacity(0), lambda *_: None) for _ in range(2)]
        self.beat("B01.1", *idle, hold=0.0)
        self.wait(max(0.0, H.T_END + 0.4 - (self.time - t0)))


class Frame(ks.Short3D):
    """One frame at MT seconds (framing checks)."""

    def construct(self):
        t = float(os.environ.get("MT", "0"))
        build(self, lambda: t)
        self.wait(1 / 30)


def frames(times):
    """Stills at the given times -> build/mtoy/f_<t>.png and a sheet."""
    from PIL import Image

    from kit import stills

    out = VDIR / "build" / "mtoy"
    out.mkdir(parents=True, exist_ok=True)
    ims = []
    for t in times:
        os.environ["MT"] = str(t)
        im = stills.grab(Frame, ["end"])["end"].convert("RGB")
        im.save(out / f"f_{t}.png")
        ims.append(im.resize((360, 640), Image.LANCZOS))
    sheet = Image.new("RGB", (370 * len(ims), 640), "#808080")
    for i, im in enumerate(ims):
        sheet.paste(im, (370 * i, 0))
    sheet.save(out / "sheet.png")


def finish():
    """After the render: the caption layer, then the filmstrip."""
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings
    from look import LOOK

    build_ = VDIR / "build"
    video = build_ / "motion_toy.mp4"
    cfg = settings(VDIR)
    if cfg:
        beats = json.loads((build_ / "beats" / "MotionToy.json").read_text())
        video = overlay(video, build_ / "motion_toy_captioned.mp4", beats, LOOK, cfg.get("keywords", []), 30)
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=4,scale=270:-1,tile=6x4",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    if sys.argv[1:2] == ["frames"]:
        frames([float(x) for x in sys.argv[2:]])
    else:
        finish()
