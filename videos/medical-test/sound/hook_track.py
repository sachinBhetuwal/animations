"""Hook preview bed: a soft beat from frame 0 plus sounds on what moves. python sound/hook_track.py"""
from pathlib import Path

import numpy as np
import soundfile as sf

SR, DUR = 48000, 14.5
out = np.zeros(int(SR * DUR))
rng = np.random.default_rng(2)


def put(t, x, g):
    i = int(t * SR)
    x = x[: len(out) - i]
    out[i:i + len(x)] += g * x


def tt(d):
    return np.arange(int(d * SR)) / SR


def kick():
    t = tt(0.35)
    return np.sin(2 * np.pi * (48 * t + 70 * (1 - np.exp(-t * 28)) / 28)) * np.exp(-t * 11)


def hat():
    t = tt(0.06)
    n = rng.normal(0, 1, len(t))
    return np.diff(n, prepend=0) * np.exp(-t * 90) * 0.5


def buzz(d=0.28):
    t = tt(d)
    return np.sign(np.sin(2 * np.pi * 155 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * 31 * t)) * np.sin(np.pi * t / d) ** 0.3


def thud():
    t = tt(0.6)
    return (np.sin(2 * np.pi * 62 * t) * np.exp(-t * 7) + rng.normal(0, 0.5, len(t)) * np.exp(-t * 45))


def tick(f=2100):
    t = tt(0.05)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 110)


def whoosh(d=0.3):
    t = tt(d)
    n = np.convolve(rng.normal(0, 1, len(t)), np.ones(14) / 14, mode="same")
    return n * np.sin(np.pi * t / d) ** 2


def pluck(f, d=0.5):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 8)


beat = 60 / 100
for k in range(int(DUR / beat)):
    t = k * beat
    put(t, kick(), 0.20 if t < 9.0 else 0.26)
    put(t + beat / 2, hat(), 0.05)
    put(t, pluck([110, 110, 130.8, 98][(k // 2) % 4]), 0.07)
for t in (0.02, 0.5):
    put(t, buzz(), 0.10)
put(2.80, whoosh(0.2), 0.20)
put(2.97, thud(), 0.55)
for k in range(10):
    put(3.98 + k * 0.075, tick(1800 + 40 * k), 0.12)
put(6.09, thud(), 0.38)
put(9.0, whoosh(0.7), 0.16)
for t, f in ((11.70, 523), (12.66, 659), (13.16, 784)):
    put(t - 0.22, whoosh(0.22), 0.22)
    put(t, thud(), 0.30)
    put(t, pluck(f), 0.14)
out[-int(SR * 0.4):] *= np.linspace(1, 0, int(SR * 0.4))
sf.write(Path(__file__).with_name("hook_track.wav"), (out * 0.55).astype(np.float32), SR)
