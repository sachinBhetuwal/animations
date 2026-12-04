"""Poster thumbnail: a giant Africa standing out of the globe at an angle, 14 true-size
Greenlands (rigid moves on the sphere) packed on it.
    python board/thumb.py i [width]      -> build/thumb/plate_<variant>.png
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "scenes"), str(HERE.parents[2])]

import manifold3d
import manimgx as m
import numpy as np

import common as C
import world as W
from kit import three
from kit.stills import grab

DEG = m.DEGREES
R = W.R
# phi, theta, zoom, focal, dutch, screen x, screen y, Africa slab, tile height, tile style, tone map
V = {"i": (96, -90, 4.52, 15, -15, -0.11, -0.97, .06, .026, "tint", "neutral")}
STYLE = {"tint": ("#FFB62E", "#8A3800", "#FFFFFF", 0.0066)}  # tile top, wall, seam, seam radius


def xyz(ll, r):
    return W.sphere(ll[:, 0], ll[:, 1], r)


def densify(r, step=0.8):
    out = []
    for a, b in zip(r[:-1], r[1:]):
        n = max(int(np.linalg.norm(b - a) / step), 1)
        out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


def fill(ring, levels=4, maxlen=2.5):
    """Triangles (lon/lat) of a ring, split until short enough to hug the sphere."""
    p = densify(ring)
    area = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1])
    if area < 0:
        p = p[::-1]
    T = p[np.asarray(manifold3d.triangulate([p]))]
    done = []
    while len(T):
        e = np.linalg.norm(T - np.roll(T, -1, 1), axis=2)
        big = e.max(1) > maxlen
        done.append(T[~big])
        T, k = T[big], e[big].argmax(1)
        if len(T):
            i = np.arange(len(T))
            a, b, c = T[i, k], T[i, (k + 1) % 3], T[i, (k + 2) % 3]
            mid = (a + b) / 2
            T = np.concatenate([np.stack([a, mid, c], 1), np.stack([mid, b, c], 1)])
    return np.concatenate(done)


def mesh(V_, F, color, mat):
    o = m.MeshMobject(V_, np.asarray(F, np.int64), vertex_colors=np.tile(np.r_[W._rgb(color), 1.0], (len(V_), 1)),
                      shade_in_3d=True)
    o.set_material(mat)
    return o


def slab(rings, r0, r1, top, side, mat, move=lambda a: a):
    """Land raised from radius r0 to r1: a curved top and side walls along every coast."""
    out = []
    T = np.concatenate([fill(r) for r in rings]).reshape(-1, 2)
    P = xyz(move(T), r1)
    F = np.arange(len(P)).reshape(-1, 3)
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    flip = (n * P[F[:, 0]]).sum(1) < 0
    F[flip] = F[flip][:, ::-1]
    out.append(mesh(P, F, top, mat))
    if side:
        for r in rings:
            a_ = np.sum(r[:-1, 0] * r[1:, 1] - r[1:, 0] * r[:-1, 1])
            q = move(densify(r if a_ > 0 else r[::-1]))
            q = np.r_[q, q[:1]]
            n = len(q)
            Vs = np.r_[xyz(q, r0), xyz(q, r1)]
            i = np.arange(n - 1)
            Fs = np.concatenate([np.stack([i, i + 1, i + n + 1], 1), np.stack([i, i + n + 1, i + n], 1)])
            out.append(mesh(Vs, Fs, side, mat))
    return out


def halo(cam_dir, radius, color, width, op):
    """A soft ring of air behind the globe's limb, facing the camera."""
    d = cam_dir / np.linalg.norm(cam_dir)
    u = np.cross(d, [0, 0, 1.0]); u /= np.linalg.norm(u)
    v = np.cross(u, d)
    t = np.linspace(0, 2 * np.pi, 241)
    rr = radius + width * np.linspace(0, 1, 12) ** 1.0
    P = (rr[None, :, None] * (np.cos(t)[:, None, None] * u + np.sin(t)[:, None, None] * v) - 0.35 * d).reshape(-1, 3)
    col = np.tile(np.r_[W._rgb(color), 1.0], (len(P), 1))
    col[:, 3] = np.tile(op * (1 - np.linspace(0, 1, 12)) ** 2.2, len(t))
    a = (np.arange(240)[:, None] * 12 + np.arange(11)[None, :]).ravel()
    F = np.concatenate([np.stack([a, a + 12, a + 13], 1), np.stack([a, a + 13, a + 1], 1)])
    return m.MeshMobject(P, F, vertex_colors=col)


def scene_for(key):
    phi, theta, zoom, focal, dutch, sx, sy, h, th, style, tone = V[key]
    top_c, wall_c, seam_c, seam_r = STYLE[style]

    class Poster(m.ThreeDScene):
        def construct(self):
            cam = self.camera
            cam.tone_mapping, cam.exposure, cam.bloom, cam.ambient_occlusion = tone, 1.0, 0.0, 0.8
            self.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
            centre = W.sphere(17.0, 2.0, R + h)
            three.pin_to_screen(self, centre, np.array([sx, sy, 0.0]))
            fwd = np.array([np.sin(phi * DEG) * np.cos(theta * DEG), np.sin(phi * DEG) * np.sin(theta * DEG), np.cos(phi * DEG)])
            right, up = three.camera_basis(phi * DEG, theta * DEG)
            self.camera.background_color = "#030612"
            # low warm sun from the upper left: every coast step throws a shadow
            self.add(m.EnvironmentLight(intensity=0.22),
                     m.SunLight(0.9 * fwd - 0.6 * right + 0.5 * up, color="#FFF0DC", intensity=1.3, shadows=True),
                     m.SunLight(-0.35 * fwd + 0.9 * right + 0.2 * up, color="#5FA8FF", intensity=0.7, shadows=False))
            matte = m.Material(metallic=0.0, roughness=0.75, reflectance=0.25)
            style = dict(sea="#071C3C", shelf="#0E3B66", land="#1D3F5E", border="#2C5475", coast="#4D7FA6",
                         graticule="#3F6F9A")
            globe = W.world_mesh("sphere", W.world_texture(style), step=1.0,
                                 material=m.Material(metallic=0.0, roughness=0.5, reflectance=0.35))
            parts = [globe]
            africa = [r for r in W.rings(W.is_africa, min_pts=8) if np.ptp(r[:, 0]) * np.ptp(r[:, 1]) > 4]
            parts += slab(africa, R, R + h, "#FF6A00", "#8A2600", matte)
            gl = W.rings(W.is_greenland, min_pts=60)
            for k, dst in enumerate(C.africa_pack(14)):
                top = R + h + th + 0.0025 * (k % 4)
                move = lambda a, dst=dst: W.rotate_to(a, W.GREENLAND_C, dst)
                parts += slab(gl, R + h, top, top_c, wall_c, matte, move)
                for r in gl:  # a dark seam round each copy so all 14 read as separate pieces
                    q = move(densify(r))
                    parts.append(W.glow_tube(xyz(q, top + 0.002), seam_c, radius=seam_r, sides=5, closed=True))
            g = m.Group(*parts)
            axis = fwd
            g.rotate(dutch * DEG, axis=axis, about_point=centre)
            # the globe's centre after the roll (for the air glow)
            a = dutch * DEG
            k = fwd
            v = -centre
            rot = v * np.cos(a) + np.cross(k, v) * np.sin(a) + k * np.dot(k, v) * (1 - np.cos(a))
            gc = centre + rot
            air = halo(fwd, R * 0.985, "#4FA8FF", 0.2, 0.75)
            air.shift(gc)
            self.add(air, g)
            self.wait(0.1)

    return Poster


if __name__ == "__main__":
    key = sys.argv[1]
    w = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
    m.config.pixel_width, m.config.pixel_height = w, w * 16 // 9
    out = HERE.parent / "build" / "thumb"
    out.mkdir(parents=True, exist_ok=True)
    grab(scene_for(key), [0.0])[0.0].convert("RGB").save(out / f"plate_{key}.png")
    print(out / f"plate_{key}.png")
