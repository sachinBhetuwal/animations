"""Soundtrack for moon-leaving (method: short-sound, reference/event_timed.md): a beat from frame 0
that changes with the story, and one short sound on each thing that moves on screen, timed from the
scene code's own cue keys. The sea has its own voice (surf), the Moon its own motif. Synthesis +
the CC0 drum kit in assets/sfx/kit. Writes only to build/sound_test/.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/moon-leaving/sound/soundtrack.py [profile]
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfiltfilt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from kit import ffmpeg, mix  # noqa: E402

R = mix.RATE
VD = ROOT / "videos" / "moon-leaving"
OUT = VD / "build" / "sound_test"
KIT = VD / "assets" / "sfx" / "kit"
PROFILE = os.environ.get("MOON_PROFILE") or (sys.argv[1] if len(sys.argv) > 1 else "draft")
# the voice (and, for the test mux, the picture): the captioned draft, or the clean final stitch
SRC = VD / "build" / PROFILE / ("captioned.mp4" if PROFILE == "draft" else "stitched.mp4")
BEATS, END = mix.timeline(VD, PROFILE)
VOICE = mix.decode_stereo(SRC).astype(np.float32)
N = len(VOICE)
END = N / R
rng = np.random.default_rng(23)
BED_DB, FX_DB = 14.0, 14.0  # beat / effects under the speech (LUFS)


def W(beat, word, nth=1):
    b = next(x for x in BEATS if x["beat"] == beat)
    hits = [w for w in b["words"] if w[0].lower().strip(".,?!") == word.lower()]
    return float(hits[nth - 1][1])


def BS(beat):
    return float(next(x for x in BEATS if x["beat"] == beat)["start"])


def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(max(int(d * R), 8)) / R
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def filt(x, kind, f, order=2): return sosfiltfilt(butter(order, f, kind, fs=R, output="sos"), x, axis=0).astype(np.float32)
def norm(y): return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
def st(y): return np.stack([y, y], 1).astype(np.float32) if y.ndim == 1 else y.astype(np.float32)
def edge(n, a=0.005, r=0.02):
    t = np.arange(n) / R
    return np.clip(t / a, 0, 1) * np.clip((n / R - t) / r, 0, 1)


def add(bus, t, x, g=1.0, pan=0.0):
    x = st(x) * g
    x = x * np.array([1 - max(pan, 0), 1 + min(pan, 0)], np.float32)
    i = int(round(t * R))
    if i < 0:
        x, i = x[-i:], 0
    if i < len(bus):
        bus[i:i + len(x)] += x[: len(bus) - i]


# ── instruments ────────────────────────────────────────────────────────────────────────────
def drum(name, d=0.45, hp=None):
    x = mix.decode_stereo(KIT / f"{name}.flac")[: int(d * R)].copy()
    if hp:
        x = filt(x, "highpass", hp)
    f = len(x) // 2
    x[-f:] *= np.linspace(1, 0, f)[:, None]
    return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)


KICK = drum("kick_stop_5")
HAT = [drum(f"hat_closed_{n}", 0.16, 2500) for n in ("l_2", "r_2", "l_3", "r_3")]
RIM = [drum(f"snare_rim_{n}", 0.3) for n in ("l_2", "r_4")]


def boom(d=1.6, f0=42):
    t = tt(d)
    f = f0 + 80 * np.exp(-t * 18)
    ph = 2 * np.pi * np.cumsum(f) / R
    y = np.sin(ph) + 0.35 * np.sin(2 * ph) * np.exp(-t * 5)
    y = np.tanh(1.7 * y * np.exp(-t * 2.6))
    y += 0.4 * filt(rng.standard_normal(len(t)), "lowpass", 900) * np.exp(-t * 22)
    return norm(y * edge(len(t), 0.002, 0.2))


def low(note, d):
    t = tt(d)
    f = hz(note)
    y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1.0), (2, 0.55), (3, 0.28), (4, 0.14)))
    return norm(np.tanh(1.4 * y) * np.exp(-t * 1.6) * edge(len(t), 0.004, 0.05))


def line(note, d, frm=None):
    """The Moon's voice: a thin pure line that slides into its note."""
    t = tt(d)
    f = hz(note) * (1 if frm is None else (hz(frm) / hz(note)) ** np.exp(-t * 22))
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / R
    return norm((np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-t * 3.0) * edge(len(t), 0.006, 0.08))


def bell(note, d=0.9):
    t = tt(d)
    y = sum(a * np.sin(2 * np.pi * hz(note) * k * t) * np.exp(-t * dk)
            for k, a, dk in ((1, 1.0, 4), (2.76, 0.45, 7), (5.4, 0.22, 11)))
    return norm(y * edge(len(t), 0.002, 0.1))


def pop(note):
    t = tt(0.22)
    f = hz(note) * (1 + 0.6 * np.exp(-t * 45))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 22) * edge(len(t), 0.002, 0.03))


def tick(note=96):
    t = tt(0.07)
    y = np.sin(2 * np.pi * hz(note) * t) * np.exp(-t * 90) + 0.4 * filt(rng.standard_normal(len(t)), "highpass", 4000) * np.exp(-t * 200)
    return norm(y * edge(len(t), 0.001, 0.01))


def swept(d, f0, f1, width=0.5, shape="hump"):
    """Filtered noise whose band slides from f0 to f1: whooshes, wind, water."""
    n = len(tt(d))
    x = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32)
    hop = int(0.02 * R)
    win = np.hanning(2 * hop)
    for i in range(0, n, hop):
        k = i / n
        fc = f0 * (f1 / f0) ** k
        seg = x[max(i - 3 * hop, 0): i + 2 * hop]
        y = sosfiltfilt(butter(2, [fc * (1 - width / 2), fc * (1 + width)], "bandpass", fs=R, output="sos"), seg)
        y = y[-(len(x[i: i + 2 * hop]) + 0):] if len(y) else y
        m = min(len(y), len(win), n - i)
        out[i:i + m] += y[:m] * win[:m]
    u = np.arange(n) / n
    env = {"hump": np.sin(np.pi * u) ** 1.6, "in": u ** 2.2, "out": (1 - u) ** 1.6 * np.clip(u * 12, 0, 1)}[shape]
    return norm(out * env)


def whoosh(d=0.55, up=True):
    return swept(d, 250, 3200, shape="hump") if up else swept(d, 3200, 220, shape="hump")


def surf(d=2.8, crash=0.35):
    """One wave: a swell of low water that breaks and hisses back."""
    t = tt(d)
    n = rng.standard_normal((len(t), 2)).astype(np.float32)
    body = filt(n, "lowpass", 600)
    hiss = filt(n, "bandpass", [1200, 6500])
    c = crash * d
    a = np.where(t < c, (t / c) ** 2.5, np.exp(-(t - c) * 2.2))
    h = np.where(t < c, (t / c) ** 5, np.exp(-(t - c) * 1.3))
    y = body * a[:, None] + 0.55 * hiss * h[:, None]
    return norm(y * edge(len(t), 0.05, 0.4)[:, None])


def rise(d, note):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(hz(note) * 2 ** (t / d)) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2
    return norm(filt(y, "lowpass", 2500) * edge(len(t), 0.01, 0.03))


def glide_tone(d, n0, n1):
    t = tt(d)
    f = hz(n0) * (hz(n1) / hz(n0)) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / R
    return norm((np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7)


def servo(d, note):
    t = tt(d)
    f = hz(note) * (1 + 0.12 * np.sin(np.pi * t / d))
    ph = 2 * np.pi * np.cumsum(f) / R
    y = np.sign(np.sin(ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t))
    return norm(filt(y, "lowpass", 1800) * edge(len(t), 0.03, 0.08))


def crunch():
    """A boot pressing into dust."""
    t = tt(0.16)
    y = filt(rng.standard_normal(len(t)), "bandpass", [300, 2600]) * np.exp(-t * 28)
    y += 0.8 * np.sin(2 * np.pi * 85 * t) * np.exp(-t * 35)
    return norm(y * edge(len(t), 0.003, 0.03))


def zap(d, n0, n1):
    t = tt(d)
    f = hz(n0) * (hz(n1) / hz(n0)) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / R
    return norm((np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * edge(len(t), 0.004, 0.06) * (0.7 + 0.3 * np.sin(2 * np.pi * 60 * t)))


def room(x, d=0.8, wet=0.14):
    t = tt(d)
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 6.5)[:, None]
    ir = filt(filt(ir.astype(np.float32), "lowpass", 5000), "highpass", 250)
    ir /= np.sqrt((ir ** 2).sum(0))
    tail = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    return (x + wet * tail).astype(np.float32)


# ── the beat ───────────────────────────────────────────────────────────────────────────────
BPM = 100
STEP = 60 / BPM / 4
STYLES = {  # kick steps, rim steps, hat every n, bass (step, semitones, length)
    "hook": ((0, 6, 8), (4, 12), 2, ((0, 0, 5), (6, 0, 2), (8, 3, 4), (14, -2, 2))),
    "guess": ((0, 8), (), 2, ((0, 0, 6), (8, 1, 6))),
    "walk": ((0, 10), (12,), 2, ((0, 0, 7), (10, 7, 5))),
    "drive": ((0, 4, 8, 12), (4, 12), 1, ((0, 0, 3), (3, 0, 3), (6, 12, 2), (8, 0, 3), (11, 3, 3), (14, 5, 2))),
    "tide": ((0, 3, 8), (12,), 2, ((0, 0, 8), (8, 5, 4), (12, 3, 4))),
    "thin": ((0,), (), 4, ((0, 0, 14),)),
}


def music():
    guess = BS("B01.2") + (W("B01.2", "Earth") - BS("B01.2")) + 0.45
    sea = W("B03.1", "sea")
    its = W("B03.1", "It's")
    ret = END - 2 * 16 * STEP  # two whole bars of the opening groove up to the seam
    moon = ((6, 0), (10, 3), (22, 2), (26, 7))
    blocks = [
        (0.0, W("B01.2", "So") - 0.05, "hook", 38, moon),
        (W("B01.2", "So"), W("B01.2", "Sun"), "walk", 38, ()),
        (W("B01.2", "Sun"), guess, "drive", 38, ((14, 7),)),
        (guess, BS("B02.1"), "guess", 38, ()),
        (BS("B02.1"), W("B02.1", "Fire"), "walk", 41, ((6, 4), (22, 7))),
        (W("B02.1", "Fire"), W("B02.1", "almost"), "thin", 41, ()),  # the pulse and the clock carry it
        (W("B02.1", "almost"), BS("B02.2"), "walk", 41, ((6, 7), (14, 12))),
        (BS("B02.2"), W("B02.2", "moved") - 0.1, "walk", 38, ((14, 3), (30, 7))),
        (W("B02.2", "moved"), BS("B03.1"), "tide", 38, ((6, 7),)),
        (BS("B03.1"), its - 0.15, "thin", 38, ()),          # the question hangs
        (sea, BS("B03.2"), "hook", 41, moon),              # the answer: the sea
        (BS("B03.2"), W("B03.2", "bulges"), "walk", 38, ((6, 0), (22, 3))),
        (W("B03.2", "bulges"), W("B03.2", "Those") - 0.1, "tide", 41, ((6, 4), (22, 7))),
        (W("B03.2", "Those"), BS("B04.1"), "hook", 41, ((6, 7), (14, 12))),
        (BS("B04.1"), W("B04.1", "drags"), "walk", 38, ()),
        (W("B04.1", "drags"), BS("B04.2"), "drive", 38, ((6, 4), (22, 7))),
        (BS("B04.2"), W("B04.2", "forward"), "tide", 36, ((12, 6),)),
        (W("B04.2", "forward"), W("B04.2", "wins"), "drive", 41, ((6, 4), (14, 7))),
        (W("B04.2", "wins"), BS("B05.1"), "hook", 43, ((0, 7), (6, 12))),
        (BS("B05.1"), W("B05.1", "Fire"), "walk", 38, ((14, 3),)),
        (W("B05.1", "Fire"), BS("B05.2"), "drive", 40, ((6, 4), (22, 7))),
        (BS("B05.2"), W("B05.2", "it"), "tide", 38, ()),
        (W("B05.2", "it"), BS("B06.1"), "drive", 43, ((6, 4), (14, 7), (22, 12), (30, 16))),
        (BS("B06.1"), W("B06.1", "No"), "thin", 36, ((6, 1),)),
        (W("B06.1", "No"), W("B06.1", "and"), "walk", 41, ((6, 4),)),
        (W("B06.1", "and"), BS("B06.2"), "tide", 35, ()),
        (BS("B06.2"), ret, "walk", 38, ((6, 7), (22, 3))),
        (ret, END, "hook", 38, moon),
    ]
    bus = np.zeros((N + 2 * R, 2), np.float32)
    K = norm(0.8 * boom(0.42, 46)[:, None] * [1, 1] + 0.7 * KICK[: len(tt(0.42))])
    for t0, t1, style, root, tune in blocks:
        kicks, rims, every, bassline = STYLES[style]
        part = np.zeros_like(bus)
        k = 0
        while (t := t0 + k * STEP) < t1 - 0.04:
            s = k % 16
            if s in kicks:
                add(part, t, K, db(-3 if s == 0 else -7))
            if s in rims:
                add(part, t, RIM[s // 12], db(-6))
            if every and k % every == 0:
                add(part, t, HAT[k % 4], db(-8 if s % 4 == 2 else -13))
            for at, semi, ln in bassline:
                if s == at:
                    add(part, t, low(root + semi, ln * STEP), db(-6))
            if style not in ("thin", "guess") and s in (2, 10):
                for iv in (0, 7, 15):
                    add(part, t, line(root + 24 + iv, 1.6 * STEP), db(-21))
            if style not in ("thin", "guess") and t1 < END and t1 - 3 * STEP - 0.04 <= t:
                add(part, t, RIM[k % 2], db(-13 + 3 * (3 - (t1 - t) / STEP)))
            for at, semi in tune:
                if k % 32 == at:
                    add(part, t, line(root + 36 + semi, 3.5 * STEP, root + 34 + semi), db(-10))
            k += 1
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        tail = len(bus) - z if t1 >= END - 0.01 else 0
        gate[a:z + tail] = 1
        if not tail:
            f = int(0.03 * R)
            gate[z - f:z] = np.linspace(1, 0, f)
        bus += part * gate[:, None]
    for hit, note, g in ((W("B01.2", "Sun"), 50, -10), (sea, 50, -6), (W("B02.2", "moved"), 50, -11),
                         (W("B03.2", "bulges"), 53, -11), (W("B04.2", "forward"), 53, -10),
                         (W("B04.2", "wins"), 55, -9), (W("B05.2", "it"), 55, -11)):
        add(bus, hit - 1.05, rise(1.0, note), db(g))
        add(bus, hit, boom(1.3), db(-4 if hit == sea else -9))
    add(bus, ret - 1.25, rise(1.22, 50), db(-12))
    wet = room(bus, 0.7, 0.1)
    out = wet[:N].copy()
    out[: len(wet) - N] += wet[N:]  # the tail wraps into frame 0
    return out.astype(np.float32), blocks


# ── one sound per thing that moves (times = the scenes' own cue keys) ──────────────────────
def events():
    fx = np.zeros((N + 2 * R, 2), np.float32)
    log = []

    def put(t, x, level, name, pan=0.0):
        add(fx, t, x, db(level), pan)
        log.append((round(t, 2), name))

    air = lambda d, up: whoosh(d, up) * db(-7)  # camera changes are calm cuts now  # noqa: E731
    w = W
    # S01: the beach, the line to the Moon, the Moon drawing away, the solar system
    put(0.0, surf(3.0, 0.2), -5, "wave breaks")
    put(2.2, surf(2.4, 0.4), -9, "swash")
    for i in range(8):
        put(1.9 + 0.1 * i, tick(84 + 2 * i), -13, "dotted line")
    put(w("B01.2", "But"), glide_tone(2.7, 81, 62), -7, "the Moon draws away")
    put(w("B01.2", "So"), glide_tone(1.0, 62, 57), -13, "still going")
    put(w("B01.2", "pushing") - 0.15, air(0.5, True), -4, "into the Moon")
    put(w("B01.2", "pushing") + 0.32, air(0.7, False), -5, "out to the Sun")
    put(w("B01.2", "Sun"), boom(1.2, 48), -6, "the Sun swells")
    for i, n in enumerate((67, 70, 74, 77)):
        put(w("B01.2", "other") + 0.15 * i + 0.15, pop(n), -5, "planet", (-0.4, -0.15, 0.15, 0.4)[i])
    put(w("B01.2", "or"), air(1.2, True), -11, "toward Earth")
    put(w("B01.2", "Earth") + 0.2, bell(74, 1.3), -6, "Earth pulses")
    for i in range(3):
        put(w("B01.2", "Earth") + 0.75 + 0.3 * i, tick(86 if i % 2 else 81), -8, "guess clock")
    # S02: the mirrors and the laser
    f = w("B02.1", "First")
    put(f, air(1.2, True), -6, "push into the Moon")
    put(f + 1.22, boom(0.9, 55), -11, "on the ground")
    put(w("B02.1", "left"), servo(0.7, 52), -11, "reflector tilts")
    for i, n in enumerate((91, 95, 98, 103)):
        put(w("B02.1", "mirrors") + 0.12 * i, bell(n, 0.5), -9, "glint", -0.3 + 0.2 * i)
    put(w("B02.1", "Moon"), servo(0.85, 50), -10, "swivel to Earth")
    fire = w("B02.1", "Fire") + 0.24
    back = fire + 2.51
    put(fire, zap(0.3, 96, 72), -4, "laser fires")
    put(fire, glide_tone(2.51 / 2, 76, 64), -12, "pulse travels")
    put(fire + 1.255, bell(88, 0.7), -4, "pulse hits")
    put(fire + 1.255, glide_tone(2.51 / 2, 64, 76), -12, "pulse returns")
    for i in range(12):
        put(fire + 0.2 * i, tick(100), -10, "clock")
    put(fire + 1.37, air(0.45, True), -9, "into Earth")
    put(back, bell(81, 1.0), -2, "clock stops 2.51")
    put(back, tick(88), -3, "stop click")
    put(w("B02.1", "and"), air(0.7, True), -8, "up to space")
    for i in range(7):
        put(w("B02.1", "almost") + 0.08 * i, tick(86 + i), -11, "distance line")
    put(w("B02.1", "millimetre") + 0.05, bell(86, 0.8), -5, "locks")
    a = w("B02.2", "And")
    for i in range(8):
        put(a + 0.1 + 0.11 * i, tick(82 + i), -13, "line draws")
    put(w("B02.2", "creeps"), glide_tone(0.8, 69, 67), -8, "creeps")
    for i in range(3):
        put(w("B02.2", "about") + 0.34 * i, pop(66 - 2 * i), -7, "step away")
    put(w("B02.2", "So"), air(0.5, True), -8, "into the Moon")
    for i in range(5):
        put(w("B02.2", "walked") - 0.25 + 0.12 * i, crunch(), -4, "boot print", -0.3 + 0.15 * i)
    put(w("B02.2", "it's") - 0.3, air(0.5, False), -8, "back out")
    put(w("B02.2", "moved") + 0.2, glide_tone(1.5, 76, 62), -6, "2 m away")
    put(w("B02.2", "moved") + 1.7, bell(69, 1.1), -8, "2 m")
    # S03: the sea
    put(w("B03.1", "So"), air(1.2, False), -13, "look to Earth")
    put(w("B03.1", "It's") - 0.1, air(0.45, True), -3, "plunge")
    put(w("B03.1", "It's") + 0.31, surf(3.4, 0.14), 0, "THE SEA")
    put(w("B03.1", "same") + 0.4, surf(2.6, 0.45), -7, "in and out")
    put(w("B03.2", "Here's"), air(0.9, True), -7, "off the sea")
    put(w("B03.2", "no"), swept(1.1, 1400, 200, shape="hump"), -9, "land sinks")
    for i in range(3):
        put(w("B03.2", "pulls") + 0.12 * i, line(74 + 3 * i, 0.6, 69), -9, "pull line")
    put(w("B03.2", "bulges"), swept(1.4, 180, 900, shape="hump"), -4, "near bulge swells")
    put(w("B03.2", "bulge"), swept(1.0, 160, 700, shape="hump"), -7, "far bulge swells")
    for i, n in enumerate((79, 72, 65)):
        put(w("B03.2", "hardest") + 0.25 * i, pop(n), -4, "gold arrow")
    put(w("B03.2", "away") - 0.1, glide_tone(1.0, 55, 62), -8, "Earth slides")
    put(w("B03.2", "Those"), glide_tone(0.9, 62, 55), -12, "Earth settles")
    put(w("B03.2", "tide"), boom(0.9, 55), -8, "tide throb")
    # S04: dragged ahead
    put(w("B04.1", "But"), air(1.0, False), -12, "high view")
    s = w("B04.1", "spins")
    for i in range(14):
        put(s + 0.16 * i + 0.004 * i * i, swept(0.14, 900, 1800), -12, "spin")
    put(w("B04.1", "Moon"), line(69, 1.4, 64), -11, "orbit draws")
    put(w("B04.1", "drags"), swept(1.5, 250, 1100), -6, "bulges dragged")
    put(w("B04.1", "ahead"), bell(81, 0.8), -5, "ahead line")
    put(w("B04.2", "Now") - 0.2, air(1.4, True), -10, "round the Moon")
    put(w("B04.2", "huge"), swept(0.8, 150, 600), -6, "heap swells")
    put(w("B04.2", "pull"), line(62, 0.9, 55), -5, "gold pull")
    put(w("B04.2", "forward"), glide_tone(0.5, 64, 81), -3, "forward arrow")
    put(w("B04.2", "far"), line(57, 0.7, 53), -11, "far pull")
    put(w("B04.2", "back"), glide_tone(0.4, 70, 60), -10, "back arrow")
    put(w("B04.2", "near"), glide_tone(0.6, 67, 84), -6, "near wins")
    # S05: the cannon, then the widening orbit
    put(w("B05.1", "send"), glide_tone(1.8, 67, 79), -10, "path ahead")
    put(w("B05.1", "Picture") - 0.1, air(1.2, False), -9, "back to Earth")
    put(w("B05.1", "on"), swept(1.1, 120, 420), -7, "mountain rises")
    put(w("B05.1", "Fire"), boom(1.0, 60), -1, "cannon")
    put(w("B05.1", "goes"), glide_tone(1.3, 74, 74), -10, "ball goes round")
    put(w("B05.1", "Fire", 2), boom(1.1, 52), 0, "bigger shot")
    put(w("B05.1", "swings") - 0.2, glide_tone(1.6, 67, 86), -7, "swings higher")
    put(w("B05.2", "So"), swept(0.8, 500, 130), -10, "mountain sinks")
    for i in range(3):
        put(w("B05.2", "tiny") + 0.4 * i + 0.02, zap(0.3, 64 + 3 * i, 76 + 3 * i), -6, "nudge")
    lap = w("B05.2", "it") - 0.1
    for i, (u, n) in enumerate(((0.05, 62), (0.75, 66), (1.45, 69), (2.15, 74))):
        put(lap + u, line(n + 12, 0.7, n + 10), -6, "wider lap")
    # S06: it won't get away, the red giant, home
    put(w("B06.1", "stop"), glide_tone(1.4, 69, 57), -8, "slows to a stop")
    put(w("B06.1", "and"), swept(2.8, 70, 520, shape="in"), -2, "the Sun swells")
    put(w("B06.1", "and"), rise(1.9, 33), -8, "swell tone")
    put(w("B06.1", "and") + 1.9, boom(2.0, 34), -1, "red giant")
    but = w("B06.2", "But")
    put(but - 0.25, air(0.5, True), -4, "into Earth")
    put(but + 0.26, surf(3.2, 0.12), -4, "back on the beach")
    put(w("B06.2", "come"), surf(2.8, 0.45), -6, "a wave runs up")
    put(w("B06.2", "remember") - 0.2, air(2.4, True), -17, "crane up")
    put(w("B06.2", "slowly"), glide_tone(1.3, 74, 69), -9, "pushing it away")
    put(END - 1.9, surf(2.6, 0.7), -9, "wave into the loop")
    wet = room(fx, 0.9, 0.12)
    out = wet[:N].copy()
    out[: len(wet) - N] += wet[N:]
    return filt(out, "lowpass", 7500), log


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    time = np.arange(N) / R
    # where the voice is speaking (word times), smoothed
    mask = np.zeros(N, np.float32)
    for b in BEATS:
        for word in b["words"]:
            mask[int(max(word[1] - 0.06, 0) * R):int((word[2] + 0.12) * R)] = 1
    k = int(0.18 * R)
    mask = np.clip(fftconvolve(mask, np.ones(k) / k, mode="same"), 0, 1)
    voice_lufs = mix.lufs(VOICE[mask > 0.5])
    bed, blocks = music()
    bed *= db(voice_lufs - BED_DB - mix.lufs(bed[mask > 0.5]))
    lift = db(4.0) ** (1 - mask)  # forward in the pauses
    lift = np.maximum(lift, 1 + (db(3.0) - 1) * np.clip((1.2 - time) / 0.4, 0, 1))
    bed *= lift[:, None]
    fx, log = events()
    loud = np.abs(fx).max(1) > 1e-3
    fx *= db(voice_lufs - FX_DB - mix.lufs(fx[loud]))
    fx *= (db(-3.0) ** mask)[:, None]  # 3 dB aside while words are spoken
    full = VOICE + bed + fx
    raw, lim, wav = OUT / "raw.wav", OUT / "limited.wav", OUT / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    limit = min(10 ** ((-1.8 - (-14.0 - mix.lufs(full))) / 20), 1.0)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    mp4 = OUT / "moon_sound_v1.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(SRC), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(mp4)], check=True)
    print("(LUFS, peak)", mix.true_peak(mp4), "seconds", round(N / R, 2))
    for label, x in (("beat", bed), ("effects", fx)):
        sel = (mask > 0.5) & (np.abs(x).max(1) > 1e-4)
        print(f"{label} under speech {voice_lufs - mix.lufs(x[sel]):.1f} dB, above 200 Hz "
              f"{voice_lufs - mix.lufs(filt(x, 'highpass', 200)[sel]):.1f} dB")
    print("first 50 ms beat peak", round(float(np.abs(bed[: R // 20]).max()), 3), "beat peak", round(float(np.abs(bed).max()), 3))
    (OUT / "events.txt").write_text("\n".join(f"{t:7.2f}  {n}" for t, n in sorted(log)) + "\n", encoding="utf-8")
    print(len(log), "event sounds;", len(blocks), "beat blocks")
    for f in (raw, lim, wav):
        f.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(mp4), "-lavfi",
                    "showspectrumpic=s=1600x700:scale=log:fscale=log:legend=1", str(OUT / "moon_sound_v1.png")], check=True)
