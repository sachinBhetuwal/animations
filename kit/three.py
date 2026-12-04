"""3D building blocks: rigs, materials, camera framing.
Recipes, not a house look: each video's look.py picks and tunes them."""

from __future__ import annotations

import numpy as np


# ── materials (metallic, roughness, reflectance) ─────────────────────────────────────────
MATERIALS = {
    "matte": dict(metallic=0.0, roughness=0.85, reflectance=0.4),
    "satin": dict(metallic=0.0, roughness=0.45, reflectance=0.5),
    "gold": dict(metallic=1.0, roughness=0.25, reflectance=0.5),
    "brushed": dict(metallic=1.0, roughness=0.45, reflectance=0.5),
    "glass": dict(metallic=0.0, roughness=0.05, reflectance=0.9),  # + low opacity + a rim
    "chalk": dict(metallic=0.0, roughness=1.0, reflectance=0.2),
}


def material(name: str, **over):
    import manimgx as m

    return m.Material(**{**MATERIALS[name], **over})


def rig(scene, kind: str = "studio", key=(4, -3, 6), intensity: float = 1.0, env: float = 0.8):
    """Add a lighting rig. studio: built-in studio environment + one key sun (shadows)."""
    import manimgx as m

    lights = []
    if kind in ("studio", "key_rim"):
        lights.append(m.EnvironmentLight(intensity=env))
        lights.append(m.SunLight(np.array(key, float), intensity=1.4 * intensity))
    if kind == "key_rim":
        lights.append(m.SunLight(np.array([-key[0], -key[1], key[2] * 0.5]), intensity=0.8 * intensity, shadows=False))
    scene.add(*lights)
    return lights


def camera_basis(phi: float, theta: float) -> tuple[np.ndarray, np.ndarray]:
    """The screen's right and up directions in the world, for a ThreeDScene camera."""
    right = np.array([-np.sin(theta), np.cos(theta), 0.0])
    up = np.array([-np.cos(phi) * np.cos(theta), -np.cos(phi) * np.sin(theta), np.sin(phi)])
    return right, up


def pin_to_screen(scene, point, screen_xy) -> None:
    """Keep world `point` drawn at screen position `screen_xy` (scene units from the frame
    centre) however the camera orbits: the camera's look-at point follows each tick.
    Use it to sit a 3D subject inside a 9:16 layout region (e.g. layout.STAGE.center)."""
    cam = scene.camera
    where = point if callable(point) else (lambda p=np.asarray(point, float): p)  # a moving pin too
    dx, dy = float(screen_xy[0]), float(screen_xy[1])

    def follow(frame):
        z = cam.zoom_tracker.get_value()
        right, up = camera_basis(cam.phi_tracker.get_value(), cam.theta_tracker.get_value())
        frame.move_to(np.asarray(where(), float) - (dx * right + dy * up) / z)

    follow(cam.frame)
    cam.frame.add_updater(follow)
    scene.add(cam.frame)  # updaters only run on mobjects in the scene (the frame draws nothing)


def open_tube(radius: float, z0: float, z1: float, color, opacity: float, res=(96, 2)):
    """A cylinder side without caps (a can's wall or a band on it), z-up."""
    import manimgx as m

    s = m.Surface(lambda u, v: np.array([radius * np.cos(u), radius * np.sin(u), v]),
                  u_range=(0, 2 * np.pi), v_range=(z0, z1), resolution=res, checkerboard_colors=False)
    s.set_fill(color, opacity=opacity).set_stroke(width=0)
    return s


def sphere_zone(radius: float, z0: float, z1: float, color, opacity: float = 1.0, res=(96, 12)):
    """The part of a sphere between heights z0 < z1 (a band, or a cap if z1 = radius)."""
    import manimgx as m

    a0, a1 = np.arcsin(np.clip(z0 / radius, -1, 1)), np.arcsin(np.clip(z1 / radius, -1, 1))
    s = m.Surface(lambda u, v: radius * np.array([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v)]),
                  u_range=(0, 2 * np.pi), v_range=(a0, a1), resolution=res, checkerboard_colors=False)
    s.set_fill(color, opacity=opacity).set_stroke(width=0)
    return s


def ring(radius: float, z: float, color, width: float = 3.0, opacity: float = 1.0):
    """A thin circle (2D stroke) in the plane z: rims for glass, cut lines."""
    import manimgx as m

    c = m.Circle(radius=radius, color=color, stroke_width=width, stroke_opacity=opacity)
    return c.shift(z * m.OUT)
