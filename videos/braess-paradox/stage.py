"""Camera, light and lettering shared by the stills, the motion preview and (later) the scenes."""

from __future__ import annotations

import manimgx as m
import numpy as np

from kit import layout, three
from look import LOOK

X = LOOK.extra
DEG = m.DEGREES


def screen(px, py):
    x, y = layout.to_units(px, py)
    return np.array([x, y, 0.0])


VIEWS = {  # phi, theta, zoom, focal distance, pinned world point, the pixel it sits at
    "town_wide": (36, -90, 0.82, 34, (0, 0, 0), (480, 900)),
    "long_close": (46, -96, 1.8, 30, (-3.0, -1.85, 0.0), (500, 880)),
    "town_fork": (46, -90, 1.35, 34, (-0.95, -0.35, 0), (470, 900)),
    "bridge_close": (52, -74, 2.5, 30, (-1.2, 2.06, 0.2), (490, 880)),
    "town_mid": (40, -90, 1.22, 34, (0, 0.05, 0), (480, 860)),
    "follow": (44, -90, 1.75, 34, (0, 0, 0), (480, 860)),
    "city_hook": (52, -90, 1.25, 24, (0, 0.6, 0), (540, 960)),
}


def camera(scene, view="town_wide", exposure=None, **over):
    keys = ("phi", "theta", "zoom", "focal", "pin", "at")
    v = dict(zip(keys, VIEWS[view]))
    v.update(over)
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure if exposure is not None else X["cam"]["city_exposure" if view.startswith("city") else "exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=v["phi"] * DEG, theta=v["theta"] * DEG, zoom=v["zoom"], focal_distance=v["focal"])
    three.pin_to_screen(scene, np.asarray(v["pin"], float), screen(*v["at"]))
    return v


def lights(scene, env_path: str, place: str = "town", sun: float = 1.0, warm: bool = True, **over):
    """A low warm key that casts long shadows, cool sky in the shadows, a cool kick from behind.
    `sun` scales the key (the jam dims it), `warm` False cools it."""
    rig = {**X["light"][place], **over}
    key = np.array(rig["key"], float)
    scene.add(m.EnvironmentLight(env_path, intensity=rig["env"]),
              m.SunLight(key, color=rig["color"] if warm else "#CBD8F4", intensity=rig["i"] * sun, shadows=True),
              m.SunLight(np.array(rig["rim"], float), color=rig["rim_color"], intensity=rig["rim_i"], shadows=False))


def env_hdr(path, ground=((0.10, 0.12, 0.08), (0.30, 0.30, 0.22))) -> str:
    """The surroundings paint and glass reflect: a pale morning sky over green-grey ground."""
    from pathlib import Path

    path = Path(path)
    w, h = 256, 128
    z = np.sin(np.linspace(np.pi / 2, -np.pi / 2, h))
    stops = [(-1.0, ground[0]), (-0.1, ground[1]), (0.02, (0.95, 0.80, 0.62)),
             (0.3, (0.50, 0.66, 0.90)), (1.0, (0.18, 0.32, 0.66))]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    img[18:44, 20:70] += 0.9  # a bright bank of cloud for the paint to catch
    img[30:52, 150:180] += 0.5
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


# Lettering lives in signs.py: it is part of the model, never floated over the picture.
def project(scene, view: dict, p):
    """Where a world point is drawn, in reference pixels (for lettering beside a thing)."""
    phi, th = np.radians(view["phi"]), np.radians(view["theta"])
    right = np.array([-np.sin(th), np.cos(th), 0.0])
    up = np.array([-np.cos(phi) * np.cos(th), -np.cos(phi) * np.sin(th), np.sin(phi)])
    out = np.array([np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th), np.cos(phi)])
    d = np.asarray(p, float) - np.asarray(view["pin"], float)
    k = view["focal"] / (view["focal"] - d @ out) * view["zoom"] * layout.UNIT
    return view["at"][0] + (d @ right) * k, view["at"][1] - (d @ up) * k


def stand(view: dict, px: float, py: float, z: float) -> tuple[float, float]:
    """The ground point (x, y) whose sign, centred at height z, is drawn at pixel (px, py)."""
    q = np.array([view["pin"][0], view["pin"][1]], float)
    for _ in range(30):
        f = np.array(project(None, view, (*q, z)))
        J = np.column_stack([(np.array(project(None, view, (*(q + d), z))) - f) / 1e-4
                             for d in (np.array([1e-4, 0.0]), np.array([0.0, 1e-4]))])
        q = q - np.linalg.solve(J, f - [px, py])
    return float(q[0]), float(q[1])


def view_of(name: str, **over) -> dict:
    v = dict(zip(("phi", "theta", "zoom", "focal", "pin", "at"), VIEWS[name]))
    v.update(over)
    return v


# ── the free camera: say where it stands and what it looks at ────────────────────────────
def shot(eye, target, fov: float, at=(540, 960)) -> dict:
    """A view dict for a camera at `eye` looking at `target`, `fov` degrees across the frame's height;
    the target is drawn at pixel `at`."""
    eye, target = np.asarray(eye, float), np.asarray(target, float)
    d = eye - target
    f = float(np.linalg.norm(d))
    half = layout.FRAME_H / 2
    return dict(phi=float(np.degrees(np.arccos(d[2] / f))), theta=float(np.degrees(np.arctan2(d[1], d[0]))),
                zoom=half / (f * np.tan(np.radians(fov) / 2)), focal=f, pin=tuple(target), at=tuple(at))


def aim(scene, view: dict, place: str = "town", exposure=None):
    """Set the camera from a view dict (from `shot` or `view_of`)."""
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = exposure if exposure is not None else X["cam"]["city_exposure" if place == "city" else "exposure"]
    cam.bloom = X["cam"]["bloom"]
    cam.ambient_occlusion = X["cam"]["ssao"]
    scene.set_camera_orientation(phi=view["phi"] * DEG, theta=view["theta"] * DEG, zoom=view["zoom"],
                                 focal_distance=view["focal"])
    three.pin_to_screen(scene, np.asarray(view["pin"], float), screen(*view["at"]))
    return view


def top_angle(view: dict) -> float:
    """The angle from straight down of the ray through the frame's top edge, degrees."""
    half = np.degrees(np.arctan(layout.FRAME_H / 2 / view["zoom"] / view["focal"]))
    return view["phi"] + half * (2 - view["at"][1] / 960)


def sky_in(view: dict) -> bool:
    """Whether the frame's top looks above the horizon (a little early, for the far haze)."""
    half = np.degrees(np.arctan(layout.FRAME_H / 2 / view["zoom"] / view["focal"]))
    return view["phi"] + half * (2 - view["at"][1] / 960) > 80
