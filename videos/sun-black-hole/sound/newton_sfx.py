"""Cartoon sound effects for the Newton test, synthesised (no samples). Writes newton_sfx.wav beside this file."""
from pathlib import Path
import numpy as np
import soundfile as sf

SR = 48000
HIT = 0.74  # seconds into the scene (film.HIT - film.NEWTON[0])
out = np.zeros(int(3.0 * SR))
rng = np.random.default_rng(3)


def t_(d): return np.arange(int(d * SR)) / SR
def tone(freq): return np.sin(2 * np.pi * np.cumsum(freq) / SR)
def edge(x, a=0.004, r=0.02):
    n, m = int(a * SR), int(r * SR)
    x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-m:] *= np.linspace(1, 0, m); return x
def put(at, x, db):
    i = int(at * SR); x = x[: len(out) - i]
    out[i:i + len(x)] += x / np.abs(x).max() * 10 ** (db / 20)


def creak(d=0.24, lo=95, hi=150):
    t = t_(d); f = lo + (hi - lo) * np.sin(np.pi * t / d) + 8 * rng.standard_normal(len(t)).cumsum() / 60
    saw = (np.cumsum(f) / SR) % 1
    x = np.diff(saw, prepend=0)  # stick-slip clicks
    x = np.convolve(x, np.sin(2 * np.pi * 820 * t_(0.012)) * np.exp(-t_(0.012) / 0.003), "same")
    return edge(x * np.sin(np.pi * t / d), 0.02, 0.05)


def slide_down(d):  # falling slide whistle, ends on the head
    t = t_(d); u = t / d
    f = (1900 - 1350 * u ** 1.6) * (1 + 0.018 * np.sin(2 * np.pi * 9 * t))
    x = tone(f) + 0.18 * tone(2 * f)
    return edge(x * (0.35 + 0.65 * u), 0.03, 0.012)


def bonk():  # hollow wooden coconut hit
    t = t_(0.35)
    x = (tone(300 + 260 * np.exp(-t / 0.012)) * np.exp(-t / 0.07) + 0.55 * np.sin(2 * np.pi * 905 * t) * np.exp(-t / 0.03)
         + 0.9 * np.sin(2 * np.pi * 120 * t) * np.exp(-t / 0.05) + 0.5 * rng.standard_normal(len(t)) * np.exp(-t / 0.004))
    return edge(x, 0.0005, 0.03)


def boing(d=0.55):  # spring: pitch wobbles and settles
    t = t_(d)
    f = (170 + 330 * t / d) * (1 + 0.42 * np.exp(-t / 0.22) * np.sin(2 * np.pi * 13 * t))
    x = tone(f) + 0.45 * tone(2 * f) + 0.2 * tone(3 * f)
    return edge(x * np.exp(-t / 0.24), 0.006, 0.06)


def twinkle():  # stars round the head
    x = np.zeros(int(0.5 * SR))
    for k, f in enumerate((2093, 2637, 3136, 2637, 3520)):
        t = t_(0.14); i = int(k * 0.065 * SR)
        x[i:i + len(t)] += np.sin(2 * np.pi * f * t) * np.exp(-t / 0.04) * 0.82 ** k
    return x


def pop():
    t = t_(0.09)
    return edge(tone(320 + 900 * (t / 0.09) ** 0.5) * np.exp(-t / 0.025), 0.001, 0.01)


def zip_up(d=0.24):  # the arm shoots up
    t = t_(d); f = 520 * 2 ** (1.6 * t / d)
    return edge(tone(f) + 0.15 * tone(2 * f), 0.02, 0.03)


def ding():
    t = t_(0.8)
    return edge(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in ((1568, 1, .32), (3136, .35, .16), (4710, .15, .08))), 0.002, 0.05)


put(0.00, creak(), -17)
put(HIT - 0.55, slide_down(0.55), -11)
put(HIT, bonk(), -3)
put(HIT + 0.07, boing(), -8)
put(HIT + 0.11, twinkle(), -18)
put(HIT + 0.35, pop(), -9)          # the red "pull" arrow appears
put(HIT + 0.42, zip_up(), -15)      # arm lifts
put(HIT + 0.66, ding(), -11)        # finger points
put(HIT + 0.95, creak(0.3, 80, 130), -16)
put(HIT + 1.60, creak(0.26, 75, 115), -20)
out = np.tanh(out * 1.1)
out *= 10 ** (-2 / 20) / np.abs(out).max()
sf.write(Path(__file__).resolve().parent / "newton_sfx.wav", np.stack([out, out], 1), SR, subtype="PCM_16")
print("peak dBFS", round(20 * np.log10(np.abs(out).max()), 2))
