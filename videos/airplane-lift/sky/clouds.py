"""The cloud-sea backdrop (clouds.c): build it with gcc, describe a sky, get an sRGB array.

A `Sky` is the weather and light of one section. `render(sky, ...)` returns H×W×3 uint8 seen by
a camera looking `pitch` degrees below the horizon, `heading` degrees round, from `pos`.
"""

from __future__ import annotations

import ctypes
import subprocess
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "clouds.c"
LIBRARY = HERE.parent / "build" / "clouds.so"


def _hex(c: str, k: float = 1.0) -> tuple:
    return tuple(int(c[i : i + 2], 16) / 255 * k for i in (1, 3, 5))


@dataclass(frozen=True)
class Sky:
    cover: float = 0.55  # how much of the sea is cloud
    top: float = 1.5  # tallest heaps
    thick: float = 14.0  # optical density
    shape: float = 5.2  # size of the billows
    detail: float = 0.34  # cauliflower erosion
    weather: float = 46.0  # size of the weather pattern
    haze: float = 62.0  # distance at which clouds fade into the horizon
    sun_az: float = 55.0  # degrees right of the view centre
    sun_el: float = 28.0
    zenith: str = "#0B3D86"
    middle: str = "#3F8AD8"
    horizon: str = "#C4DDF1"
    sun: tuple = ("#FFE6BD", 0.92)  # colour, strength on the clouds
    ambient: tuple = ("#A9C9EE", 0.50)  # sky light on the tops
    shadow: tuple = ("#3F67A0", 0.52)  # light left in the valleys
    sea: str = "#2B5D94"
    glow: float = 0.55
    disc: float = 0.0
    exposure: float = 1.0
    seed: int = 1943


@lru_cache(maxsize=None)
def _lib(seed: int):
    LIBRARY.parent.mkdir(parents=True, exist_ok=True)
    if not LIBRARY.exists() or LIBRARY.stat().st_mtime < SOURCE.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", str(SOURCE),
                        "-o", str(LIBRARY), "-lm"], check=True)
    lib = ctypes.CDLL(str(LIBRARY))
    lib.init_noise.argtypes = [ctypes.c_uint32]
    lib.render.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p]
    lib.init_noise(seed)
    return lib


def view_basis(pitch: float, heading: float = 0.0):
    """Forward, right, up of the sky camera (+y is heading 0, z up)."""
    p, h = np.radians(pitch), np.radians(heading)
    f = np.array([np.sin(h) * np.cos(p), np.cos(h) * np.cos(p), -np.sin(p)])
    r = np.array([np.cos(h), -np.sin(h), 0.0])
    return f, r, np.cross(r, f)


def sun_direction(sky: Sky) -> np.ndarray:
    a, e = np.radians(sky.sun_az), np.radians(sky.sun_el)
    return np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)])


def render(sky: Sky, w: int = 1080, h: int = 1920, pitch: float = 11.0, heading: float = 0.0,
           pos=(0.0, 0.0, 3.2), half_v: float = 25.0, samples: int = 2, drift=(0.0, 0.0)) -> np.ndarray:
    f, r, u = view_basis(pitch, heading)
    P = [*pos, *f, *r, *u, np.tan(np.radians(half_v)), *sun_direction(sky),
         sky.cover, sky.top, sky.thick, sky.shape, sky.detail, sky.weather, sky.haze,
         *_hex(sky.zenith), *_hex(sky.middle), *_hex(sky.horizon),
         *_hex(*sky.sun), *_hex(*sky.ambient), *_hex(*sky.shadow), *_hex(sky.sea),
         sky.glow, sky.disc, sky.exposure, *drift]
    P = np.asarray(P, np.float32)
    out = np.empty((h, w, 3), np.uint8)
    _lib(sky.seed).render(P.ctypes.data, w, h, samples, out.ctypes.data)
    return out


__all__ = ["Sky", "render", "replace", "sun_direction", "view_basis"]
