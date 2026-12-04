"""Camera and lighting setup shared by the asset tests, Gate C stills, motion preview, and scenes."""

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


def shot(eye, target, fov: float, at=(510, 900)) -> dict:
    """A view for a camera at `eye` looking at `target`, `fov` degrees across the frame's height;
    the target is drawn at pixel `at`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    half = layout.FRAME_H / 2
    return dict(
        phi=float(np.degrees(np.arccos(d[2] / f))),
        theta=float(np.degrees(np.arctan2(d[1], d[0]))),
        zoom=half / (f * np.tan(np.radians(fov) / 2)),
        focal=f,
        pin=tuple(target),
        at=tuple(at),
        eye=tuple(eye),
    )


def aim(scene, view: dict, exposure=None):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure if exposure is not None else X["cam"]["exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(
        phi=view["phi"] * DEG,
        theta=view["theta"] * DEG,
        zoom=view["zoom"],
        focal_distance=view["focal"],
    )
    three.pin_to_screen(scene, np.asarray(view["pin"], float), screen(*view["at"]))
    return view


def lights(scene, place: str = "desk", sun: float = 1.0, warn_red: float = 0.0, **over):
    """Directional warm studio key light with crisp shadows, studio HDR reflection map, and cool rim."""
    rig = {**X["light"][place], **over}
    scene.add(
        m.EnvironmentLight(env_hdr(), intensity=rig["env"]),
        m.SunLight(
            np.array(rig["key"], float),
            color=rig["color"],
            intensity=rig["i"] * sun,
            shadows=True,
        ),
        m.SunLight(
            np.array(rig["rim"], float),
            color=rig["rim_color"],
            intensity=rig["rim_i"],
            shadows=False,
        ),
    )
    if warn_red > 0:
        scene.add(
            m.PointLight(
                np.array([-0.55, -0.35, 2.0]),
                color="#FF3B30",
                intensity=1.05 * warn_red,
                radius=2.8,
            )
        )
    # Warm golden interior fill light for the carbon garage shelves so golden ions stay rich gold between shelves
    if place == "cell":
        scene.add(
            m.PointLight(
                np.array([0.55, -1.85, 2.10]),
                color="#FFD97D",
                intensity=1.65,
                radius=6.0,
            )
        )


def env_hdr() -> str:
    """Warm workshop studio HDR reflection map for brushed aluminum, copper, graphite, and silver spikes."""
    path = Path(__file__).resolve().parent / "build" / "env_workshop.hdr"
    if path.exists():
        return str(path)
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    stops = [
        (-1.0, (0.10, 0.08, 0.07)),
        (-0.15, (0.26, 0.20, 0.16)),
        (0.05, (0.95, 0.72, 0.48)),
        (0.35, (0.48, 0.56, 0.74)),
        (1.0, (0.22, 0.30, 0.50)),
    ]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    # Two bright studio softbox reflection highlights so metallic surfaces (aluminum, copper, silver spikes) shine
    img[42:58, 35:95] += np.array([1.8, 1.45, 1.05])
    img[36:54, 155:210] += np.array([1.1, 1.35, 1.75])
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)
