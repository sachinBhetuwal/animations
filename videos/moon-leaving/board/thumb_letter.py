"""Compose and grade the poster: the carved-sand plate (words are in the scene, nothing lettered
on top) + a blue night sky + the small far Moon (rendered alone, plate_moon.png).
-> build/thumb/thumb_test.png + grid.png"""
import glob
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

V = Path(__file__).resolve().parents[1]
T = V / "build" / "thumb"
W, H = 1080, 1920
HORIZON = 632
CX, CY, D = 752, 360, 214  # the Moon

im = np.asarray(Image.open(T / "plate_sand.png").convert("RGB"), float) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(float)


def screen(layer):
    global im
    im = 1 - (1 - im) * (1 - np.clip(layer, 0, 1))


y = yy[..., None] / HORIZON
sky = np.array([0.012, 0.032, 0.095]) + (np.array([0.06, 0.19, 0.40]) - np.array([0.012, 0.032, 0.095])) * np.clip(y, 0, 1) ** 2.0
screen(sky * np.clip((HORIZON + 4 - yy[..., None]) / 14, 0, 1))
r = np.hypot(xx - CX, yy - CY) / (D / 2)
glow = np.exp(-np.clip(r - 1, 0, None) / 0.16) * 0.42 + np.exp(-np.clip(r - 1, 0, None) / 1.1) * 0.20
screen(glow[..., None] * np.array([0.72, 0.86, 1.0]) * np.clip((HORIZON - yy[..., None]) / 60, 0, 1))
out = Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8))

raw = Image.open(T / "plate_moon.png").convert("RGB")
moon = raw.crop(raw.convert("L").point(lambda v: 255 if v > 14 else 0).getbbox()).resize((D, D), Image.LANCZOS)
disc = Image.new("L", (D * 4, D * 4))
ImageDraw.Draw(disc).ellipse([3, 3, D * 4 - 4, D * 4 - 4], fill=255)
face = ImageEnhance.Brightness(ImageEnhance.Contrast(moon).enhance(1.1)).enhance(1.14)
out.paste(face, (CX - D // 2, CY - D // 2), disc.resize((D, D), Image.LANCZOS))
out = ImageEnhance.Color(ImageEnhance.Contrast(out).enhance(1.06)).enhance(1.12)
out.save(T / "thumb_test.png")

# phone-card size, among the current covers
files = [str(T / "thumb_test.png")] + [f for f in sorted(glob.glob(str(V.parent / "*" / "deliver" / "cover.png")))
                                       if "moon-leaving" not in f][:7]
grid = Image.new("RGB", (4 * 190 + 10, 2 * 330 + 10), "white")
for i, p in enumerate(files):
    grid.paste(Image.open(p).convert("RGB").resize((180, 320), Image.LANCZOS), (10 + i % 4 * 190, 10 + i // 4 * 330))
grid.save(T / "grid.png")
