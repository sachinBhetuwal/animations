"""Radiance .hdr reading, tone mapping and perspective views of an equirectangular photo."""

from __future__ import annotations

from pathlib import Path

import numpy as np


def read_hdr(path) -> np.ndarray:
    """Linear RGB float32 (h, w, 3) from a new-style run-length Radiance file."""
    b = Path(path).read_bytes()
    i = b.index(b"\n\n") + 2
    j = b.index(b"\n", i)
    dim = b[i:j].split()
    h, w = int(dim[1]), int(dim[3])
    p = j + 1
    data = np.frombuffer(b, np.uint8)
    out = np.zeros((h, w, 4), np.uint8)
    for y in range(h):
        if not (b[p] == 2 and b[p + 1] == 2 and (b[p + 2] << 8 | b[p + 3]) == w):
            raise ValueError("unsupported .hdr encoding")
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = b[p]
                p += 1
                if n > 128:
                    n -= 128
                    out[y, x:x + n, c] = b[p]
                    p += 1
                else:
                    out[y, x:x + n, c] = data[p:p + n]
                    p += n
                x += n
    e = out[..., 3].astype(int)
    f = np.where(e > 0, np.ldexp(1.0, e - 136), 0.0)
    return (out[..., :3] * f[..., None]).astype(np.float32)


def tonemap(lin, exposure=1.0, white=6.0):
    x = lin * exposure
    x = x * (1 + x / white ** 2) / (1 + x)
    return np.clip(x, 0, 1) ** (1 / 2.2)


def view(pano, yaw, pitch=0.0, fov=55.0, size=(270, 480)):
    """A pinhole view (w, h) of the panorama; yaw/pitch in degrees; fov is horizontal."""
    w, h = size
    f = 0.5 * w / np.tan(np.radians(fov) / 2)
    x, y = np.meshgrid(np.arange(w) - w / 2, h / 2 - np.arange(h))
    d = np.stack([np.full_like(x, f, float), -x, y], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    cp, sp, cy, sy = np.cos(np.radians(pitch)), np.sin(np.radians(pitch)), np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
    d = d @ np.array([[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]]).T
    d = d @ np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]).T
    lon = np.arctan2(d[..., 1], d[..., 0])
    lat = np.arcsin(np.clip(d[..., 2], -1, 1))
    ph, pw = pano.shape[:2]
    u = ((0.5 - lon / (2 * np.pi)) % 1) * pw
    v = (0.5 - lat / np.pi) * ph
    return pano[np.clip(v.astype(int), 0, ph - 1), u.astype(int) % pw]
