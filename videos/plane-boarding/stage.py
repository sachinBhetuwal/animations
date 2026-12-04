"""Camera and light shared by the stills, the motion preview and (later) the scenes.
`shot(eye, target, fov)` is the free camera (copied from braess-paradox/stage.py)."""

from __future__ import annotations

from pathlib import Path

import manimgx as m
import numpy as np

from kit import layout, three
from look import LOOK

X = LOOK.extra
DEG = m.DEGREES


def screen(px, py):
    x, y = layout.to_units(px, py)
    return np.array([x, y, 0.0])


def shot(eye, target, fov: float, at=(540, 960)) -> dict:
    """A view for a camera at `eye` looking at `target`, `fov` degrees across the frame's height;
    the target is drawn at pixel `at`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    half = layout.FRAME_H / 2
    return dict(phi=float(np.degrees(np.arccos(d[2] / f))), theta=float(np.degrees(np.arctan2(d[1], d[0]))),
                zoom=half / (f * np.tan(np.radians(fov) / 2)), focal=f, pin=tuple(target), at=tuple(at),
                eye=tuple(eye))


def aim(scene, view: dict, exposure=None):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure if exposure is not None else X["cam"]["exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=view["phi"] * DEG, theta=view["theta"] * DEG, zoom=view["zoom"],
                                 focal_distance=view["focal"])
    three.pin_to_screen(scene, np.asarray(view["pin"], float), screen(*view["at"]))
    return view


def project(view: dict, p):
    """Where a world point is drawn, in reference pixels."""
    phi, th = np.radians(view["phi"]), np.radians(view["theta"])
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
    out = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
    d = np.asarray(p, float) - np.asarray(view["pin"], float)
    k = view["focal"] / (view["focal"] - d @ out) * view["zoom"] * layout.UNIT
    return view["at"][0] + (d @ right) * k, view["at"][1] - (d @ up) * k


def lights(scene, place: str = "hangar", sun: float = 1.0, **over):
    """A low warm key with long crisp shadows, weak cool sky fill, a cool kick from behind."""
    rig = {**X["light"][place], **over}
    scene.add(m.EnvironmentLight(env_hdr(), intensity=rig["env"]),
              m.SunLight(np.array(rig["key"], float), color=rig["color"], intensity=rig["i"] * sun, shadows=True),
              m.SunLight(np.array(rig["rim"], float), color=rig["rim_color"], intensity=rig["rim_i"], shadows=False))


def env_hdr() -> str:
    """What paint and glass reflect: a sunset sky over a dark concrete floor."""
    path = Path(__file__).resolve().parent / "build" / "env_sunset.hdr"
    if path.exists():
        return str(path)
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    stops = [(-1.0, (0.10, 0.09, 0.08)), (-0.1, (0.28, 0.24, 0.20)), (0.02, (1.0, 0.70, 0.42)),
             (0.25, (0.62, 0.62, 0.78)), (1.0, (0.20, 0.28, 0.52))]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    img[56:66, 40:90] += 1.6  # the low sun's glow
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)
