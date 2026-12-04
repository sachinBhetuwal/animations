"""Open sky: the rendered cloud sea behind a flying subject, and the light it casts.

    import skies
    skies.flight_lights(scene, "day", theta_deg)           # after the camera is set
    scene.add(skies.backdrop(scene, "day", depth=14.0))    # fills the view behind the pinned point
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "sky"))
import clouds as C  # noqa: E402

import manimgx as m

from mesh import cam_basis, rgb, textured

_BLUE = C.Sky(exposure=0.93, cover=0.64, sun=("#FFE2B0", 1.45), ambient=("#B4D2F2", 0.62), shadow=("#4A74B0", 0.62), sun_az=48, sun_el=24,
              glow=0.8)
SKIES = {  # name: (weather and light, where the sky camera is)
    "day": (_BLUE, dict(pitch=11.0, heading=0.0, pos=(0.0, 0.0, 3.2))),
    "high": (C.replace(_BLUE, cover=0.60, zenith="#062A66", middle="#2268B8", sun_az=-55, sun_el=38, weather=60.0, haze=75.0),
             dict(pitch=13.0, heading=20.0, pos=(14.0, 30.0, 4.4))),
    "open": (C.replace(_BLUE, cover=0.62, zenith="#08357C", middle="#2E7CCB", sun_az=-48, sun_el=30),
             dict(pitch=-6.0, heading=10.0, pos=(-6.0, 12.0, 3.6))),  # more blue sky behind the subject
    "warm": (C.replace(_BLUE, cover=0.70, top=1.9, sun_az=34, sun_el=19, sun=("#FFD99A", 1.65), horizon="#E4E9E8", glow=1.0),
             dict(pitch=7.0, heading=55.0, pos=(-25.0, 60.0, 3.3))),
}


def _linear(c) -> np.ndarray:
    return rgb(c) ** 2.2


def sky_hdr(name: str) -> str:
    """The surroundings the aircraft reflects: that sky above, its bright cloud sea below, as a
    Radiance panorama (the sun itself is a separate SunLight, so it can cast shadows)."""
    sky = SKIES[name][0]
    path = HERE / "build" / f"env_{name}.hdr"
    w, h = 256, 128
    el = np.linspace(np.pi / 2, -np.pi / 2, h)
    z = np.sin(el)
    sun = rgb(sky.sun[0])
    stops = [(-1.0, _linear(sky.shadow[0]) * 0.8), (-0.35, (_linear(sky.shadow[0]) + _linear(sky.ambient[0])) * 0.55),
             (-0.04, _linear(sky.horizon) * 0.95), (0.04, _linear(sky.horizon) * 0.9), (0.3, _linear(sky.middle) * 0.9),
             (1.0, _linear(sky.zenith) * 0.9)]
    col = np.stack([np.interp(z, [a for a, _ in stops], [b[c] for _, b in stops]) for c in range(3)], -1)
    img = np.repeat(col[:, None, :], w, 1)
    img = img * (1 + 0.15 * (sun - 1))[None, None]
    e = np.floor(np.log2(np.maximum(img.max(-1), 1e-6))) + 1
    m8 = np.clip(img / (2.0**e)[..., None] * 256, 0, 255)
    rgbe = np.dstack([m8, e + 128]).astype(np.uint8)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {h} +X {w}\n".encode() + rgbe.tobytes())
    return str(path)


def flight_lights(scene, name: str, theta: float, key_i: float = 1.7, env: float = 0.38):
    """The aircraft lit by the sky behind it: the sun on the same side (swung to the side of the
    view so it models the form), a warm edge from nearer the sun, cool bounce off the clouds."""
    sky, view = SKIES[name]
    right, _, fwd = cam_basis(90, theta)
    ahead = fwd / np.linalg.norm(fwd)
    side = np.sign((sky.sun_az - view["heading"] + 180) % 360 - 180)

    def toward(az, el):
        a, e = np.radians(az), np.radians(el)
        return (right * np.sin(a) * np.cos(e) + ahead * np.cos(a) * np.cos(e) + np.array([0, 0, np.sin(e)])) * 8

    warm = sky.sun[0]
    scene.add(m.EnvironmentLight(sky_hdr(name), intensity=env),
              m.SunLight(toward(side * 108, 30), color=warm, intensity=key_i, shadows=True),
              m.SunLight(toward(side * 40, 14), color=warm, intensity=key_i * 1.1, shadows=False),
              m.SunLight(toward(-side * 40, -55), color="#8FB8F0", intensity=0.3, shadows=False))


def backdrop(scene, name: str, depth: float = 12.0, size=(1080, 1920), drift=(0.0, 0.0), samples: int = 3) -> m.MeshMobject:
    """The rendered cloud sea on a card `depth` behind the pinned point, filling the view exactly."""
    sky, view = SKIES[name]
    img = C.render(sky, size[0], size[1], samples=samples, drift=drift, **view)
    cam = scene.camera
    phi, theta = np.degrees(cam.phi_tracker.get_value()), np.degrees(cam.theta_tracker.get_value())
    zoom, f = cam.zoom_tracker.get_value(), cam.focal_distance_tracker.get_value()
    right, up, fwd = cam_basis(phi, theta)
    c = cam.frame.get_center() + fwd * depth
    k = (f + depth) / f / zoom * 1.004
    hw, hh = m.config.frame_width / 2 * k, m.config.frame_height / 2 * k
    V = np.array([c - right * hw + up * hh, c + right * hw + up * hh, c + right * hw - up * hh, c - right * hw - up * hh])
    tex = np.dstack([img, np.full(img.shape[:2], 255, np.uint8)])
    return textured(V, np.array([[0, 1, 2], [0, 2, 3]]), np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float), tex, lit=False)


