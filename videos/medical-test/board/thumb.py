"""Cover plate: one huge phone, low and close, on a deep indigo table.
    TABLE=#1C1650 python -m kit.stills videos/medical-test/board/thumb.py Plate end videos/medical-test/build/thumb/plate.png
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("TABLE", "#1C1650")
sys.path.insert(0, str(Path(__file__).resolve().parent))

import manimgx as m
import numpy as np
from PIL import Image, ImageDraw

import world3d as w3
from kit import three


def screen(w=900, h=1850):
    """The result screen reduced to what reads at thumbnail size."""
    k = 2
    im = Image.new("RGB", (w * k, h * k), "#FFF4E2")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((320 * k, 34 * k, 580 * k, 112 * k), 39 * k, fill="#05060A")
    cx = w * k / 2
    for r, c in ((235, "#FFE2B0"), (175, "#FF9A0E")):
        d.ellipse((cx - r * k, (560 - r) * k, cx + r * k, (560 + r) * k), fill=c)
    d.rounded_rectangle((cx - 26 * k, 465 * k, cx + 26 * k, 590 * k), 26 * k, fill="white")
    d.ellipse((cx - 32 * k, 615 * k, cx + 32 * k, 679 * k), fill="white")
    d.text((cx, 985 * k), "POSITIVE", font=w3.font(158 * k, "Black"), fill="#C95E00", anchor="mm")
    for y, a, b in ((1200, 140, 760), (1300, 220, 680)):
        d.rounded_rectangle((a * k, y * k, b * k, (y + 52) * k), 26 * k, fill="#F1DDBC")
    return im.resize((w, h), Image.LANCZOS)


class Plate(m.ThreeDScene):
    def construct(self):
        cam = self.camera
        cam.exposure, cam.ambient_occlusion, cam.bloom = 0.92, 0.7, 0.04
        self.set_camera_orientation(phi=36 * m.DEGREES, theta=-90 * m.DEGREES, zoom=1.0, focal_distance=26)
        self.add(m.EnvironmentLight(intensity=0.55),
                 m.SunLight(np.array((-5.0, 3.0, 7.0)), color="#FFF1DC", intensity=1.35), w3.table())
        three.pin_to_screen(self, w3.W(540, 960), (0.0, 0.0))
        p = w3.phone(555, 1165, 1200, -11)
        img = np.ascontiguousarray(np.array(screen().convert("RGBA")))
        p[-1].paint = p[-1].paint.but(texture=img)
        self.add(p)
        self.wait(0.1)
