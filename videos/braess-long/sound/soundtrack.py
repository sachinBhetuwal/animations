"""Soundtrack for braess-long (method: short-sound, reference/event_timed.md; feel: the calm,
event-driven 'tide' bed the user picked for moon-leaving, here 'town'). Soft pads, a kalimba figure
and a heartbeat thump that grow and thin with the story; one short sound per thing that moves:
LED ticks on the trip boards, barrier servos, cars passing, the pen on paper, springs and scissors
in the workshop, photo prints sliding in. Synthesis only, nothing downloaded. Writes only to
build/sound_test/.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/soundtrack.py [final|draft] [seconds]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, lfilter, sosfiltfilt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from kit import ffmpeg, mix  # noqa: E402
from kit.build import scene_files  # noqa: E402

R = mix.RATE
VD = ROOT / "videos" / "braess-long"
OUT = VD / "build" / "sound_test"
PROFILE = sys.argv[1] if len(sys.argv) > 1 else "final"
SECS = float(sys.argv[2]) if len(sys.argv) > 2 else None
BEATS, END = mix.timeline(VD, PROFILE)
rng = np.random.default_rng(7)


def stitched():
    """The voice-only picture: all scene clips joined (no re-encode)."""
    out = VD / "build" / PROFILE / "stitched.mp4"
    clips = [VD / "build" / PROFILE / f"{f.stem}.mp4" for f in scene_files(VD)]
    if out.exists() and out.stat().st_mtime > max(c.stat().st_mtime for c in clips):
        return out
    lst = OUT / "concat.txt"
    lst.write_text("".join(f"file '{c}'\n" for c in clips))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)],
                   check=True)
    return out


OUT.mkdir(parents=True, exist_ok=True)
SRC = stitched()
VOICE = mix.decode_stereo(SRC).astype(np.float32)
N = len(VOICE)


def W(beat, word, nth=1):
    b = next(x for x in BEATS if x["beat"] == beat)
    key = word.lower()
    hits = [w for w in b["words"] if w[0].lower().strip(".,?!:;") == key]
    if len(hits) < nth:
        raise KeyError(f"{beat}: '{word}' #{nth} not found in {[w[0] for w in b['words']]}")
    return float(hits[nth - 1][1])


def BS(beat):
    return float(next(x for x in BEATS if x["beat"] == beat)["start"])


# ── helpers and instruments ────────────────────────────────────────────────────────────────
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


def pad(notes, d, bright=1400, attack=0.5):
    t = tt(d)
    y = np.zeros((len(t), 2))
    for n in notes:
        for c, det in enumerate((-0.0035, 0.0035)):
            f = hz(n) * (1 + det)
            y[:, c] += sum(np.sin(2 * np.pi * f * k * t + k * n) / k ** 1.6 for k in range(1, 6))
    y = filt(y.astype(np.float32), "lowpass", bright)
    return norm(y * edge(len(t), attack, min(0.6, d / 2))[:, None])


def kalimba(note, d=0.9):
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t + 1.6 * np.exp(-t * 30) * np.sin(2 * np.pi * f * 3.01 * t)) * np.exp(-t * 6)
    y += 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 12)
    return norm(y * edge(len(t), 0.003, 0.1))


def pluck(note, d=0.5, damp=0.994):
    p = int(round(R / hz(note)))
    n = len(tt(d))
    x = np.zeros(n)
    x[:p] = filt(rng.uniform(-1, 1, p * 4).astype(np.float32), "lowpass", 3500)[:p]
    a = np.zeros(p + 2)
    a[0], a[p], a[p + 1] = 1, -damp / 2, -damp / 2
    return norm(lfilter([1.0], a, x) * edge(n, 0.002, 0.08))


def felt(note, d=0.7):
    """A soft felt mallet: round and warm, no bright string attack (the pluck read as a koto)."""
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t) + 0.18 * np.sin(4 * np.pi * f * t) * np.exp(-t * 9) + 0.06 * np.sin(6 * np.pi * f * t) * np.exp(-t * 14)
    y = filt((y * np.exp(-t * 4.5)).astype(np.float32), "lowpass", 1800)
    return norm(y * edge(len(t), 0.012, 0.12))


def sub(note, d, decay=1.2):
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t)
    return norm(y * np.exp(-t * decay) * edge(len(t), 0.02, 0.12))


def thump(f0=52, d=0.35):
    t = tt(d)
    f = f0 + 40 * np.exp(-t * 30)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 11) * edge(len(t), 0.006, 0.05))


def shaker(d=0.09):
    t = tt(d)
    y = filt(rng.standard_normal(len(t)).astype(np.float32), "bandpass", [4500, 9000])
    return norm(y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2)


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
    """One LED lamp switching (the trip board's click)."""
    t = tt(0.07)
    y = np.sin(2 * np.pi * hz(note) * t) * np.exp(-t * 90) + 0.4 * filt(rng.standard_normal(len(t)), "highpass", 4000) * np.exp(-t * 200)
    return norm(y * edge(len(t), 0.001, 0.01))


def swept(d, f0, f1, width=0.5, shape="hump"):
    n = len(tt(d))
    x = rng.standard_normal(n).astype(np.float32)
    out = np.zeros(n, np.float32)
    hop = int(0.02 * R)
    win = np.hanning(2 * hop)
    for i in range(0, n, hop):
        fc = f0 * (f1 / f0) ** (i / n)
        seg = x[max(i - 3 * hop, 0): i + 2 * hop]
        y = sosfiltfilt(butter(2, [fc * (1 - width / 2), min(fc * (1 + width), R / 2 - 100)], "bandpass", fs=R, output="sos"), seg)
        y = y[-len(x[i: i + 2 * hop]):] if len(y) else y
        m = min(len(y), len(win), n - i)
        out[i:i + m] += y[:m] * win[:m]
    u = np.arange(n) / n
    env = {"hump": np.sin(np.pi * u) ** 1.6, "in": u ** 2.2, "out": (1 - u) ** 1.6 * np.clip(u * 12, 0, 1)}[shape]
    return norm(out * env)


def whoosh(d=0.55, up=True):
    return swept(d, 250, 3200) if up else swept(d, 3200, 220)


def car_pass(d=0.9):
    """A car going by: a low engine note that bends down as it passes, under a tyre hiss."""
    t = tt(d)
    f = 70 * (1.12 - 0.24 / (1 + np.exp(-(t - d / 2) * 9)))
    eng = np.sign(np.sin(2 * np.pi * np.cumsum(f) / R)) * 0.5
    eng = filt(eng.astype(np.float32), "lowpass", 400)
    hiss = filt(rng.standard_normal(len(t)).astype(np.float32), "bandpass", [700, 3500])
    env = np.exp(-((t - d / 2) / (d / 4)) ** 2)
    return norm((eng + 0.6 * hiss) * env)


def servo(d, note=52):
    """The barrier arm's motor."""
    t = tt(d)
    f = hz(note) * (1 + 0.12 * np.sin(np.pi * t / d))
    y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / R)) * (0.6 + 0.4 * np.sin(2 * np.pi * 38 * t))
    return norm(filt(y.astype(np.float32), "lowpass", 1800) * edge(len(t), 0.03, 0.08))


def clunk():
    """The arm landing in its rest."""
    t = tt(0.25)
    y = np.sin(2 * np.pi * 110 * t) * np.exp(-t * 30) + 0.5 * filt(rng.standard_normal(len(t)), "bandpass", [600, 2400]) * np.exp(-t * 60)
    return norm(y * edge(len(t), 0.002, 0.04))


def pen(d=0.7):
    """A felt pen drawing a line on paper."""
    t = tt(d)
    y = filt(rng.standard_normal(len(t)).astype(np.float32), "bandpass", [1800, 6500])
    wob = 0.65 + 0.35 * np.sin(2 * np.pi * 7 * t + rng.uniform(0, 6))
    return norm(y * wob * edge(len(t), 0.03, 0.08))


def paper(d=0.5):
    """A sheet or a print sliding over paper."""
    t = tt(d)
    y = filt(rng.standard_normal(len(t)).astype(np.float32), "bandpass", [500, 4200])
    return norm(y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.3)


def stamp_():
    t = tt(0.18)
    y = np.sin(2 * np.pi * 150 * t) * np.exp(-t * 40) + 0.6 * filt(rng.standard_normal(len(t)), "bandpass", [300, 1800]) * np.exp(-t * 45)
    return norm(y * edge(len(t), 0.002, 0.03))


def snip():
    """Scissors: two metal clicks a hair apart."""
    out = np.zeros(len(tt(0.14)), np.float32)
    for o, n in ((0.0, 101), (0.035, 106)):
        x = tick(n)
        i = int(o * R)
        out[i:i + len(x)] += x[: len(out) - i]
    return norm(out)


def boing(d=1.2, n0=55, n1=62):
    """A spring: a wobbling tone that settles."""
    t = tt(d)
    f = hz(n0) * (hz(n1) / hz(n0)) ** np.clip(t / 0.25, 0, 1) * (1 + 0.04 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3))
    ph = 2 * np.pi * np.cumsum(f) / R
    return norm((np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t * 2.4) * edge(len(t), 0.004, 0.1))


def creak(d=0.6):
    t = tt(d)
    f = 34 + 6 * np.sin(2 * np.pi * 1.5 * t)
    y = filt(np.sign(np.sin(2 * np.pi * np.cumsum(f) / R)).astype(np.float32), "bandpass", [500, 2500])
    return norm(y * np.sin(np.pi * np.clip(t / d, 0, 1)))


def glide_tone(d, n0, n1):
    t = tt(d)
    f = hz(n0) * (hz(n1) / hz(n0)) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / R
    return norm((np.sin(ph) + 0.25 * np.sin(2 * ph)) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.7)


def zap(d, n0, n1):
    t = tt(d)
    f = hz(n0) * (hz(n1) / hz(n0)) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / R
    return norm((np.sin(ph) + 0.4 * np.sin(2.01 * ph)) * edge(len(t), 0.004, 0.06) * (0.7 + 0.3 * np.sin(2 * np.pi * 60 * t)))


def water(d=2.4):
    t = tt(d)
    n = rng.standard_normal((len(t), 2)).astype(np.float32)
    y = filt(n, "bandpass", [300, 2500]) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * t)))[:, None]
    return norm(y * edge(len(t), 0.5, 0.8)[:, None])


def air(d):
    """The town's own air: a soft low wash of distant traffic."""
    n = rng.standard_normal((len(tt(d)), 2)).astype(np.float32)
    y = filt(n, "lowpass", 380) + 0.25 * filt(n, "bandpass", [900, 2400])
    return norm(y * edge(len(y), 1.0, 1.0)[:, None])


def rise(d, note):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(hz(note) * 2 ** (t / d)) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2
    return norm(filt(y, "lowpass", 2500) * edge(len(t), 0.01, 0.03))


def room(x, d=0.8, wet=0.14):
    t = tt(d)
    ir = rng.standard_normal((len(t), 2)) * np.exp(-t * 6.5)[:, None]
    ir = filt(filt(ir.astype(np.float32), "lowpass", 5000), "highpass", 250)
    ir /= np.sqrt((ir ** 2).sum(0))
    tail = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in (0, 1)], 1)
    return (x + wet * tail).astype(np.float32)


# ── the bed: a different feel for each part of the story, blocks on the words ──────────────
CHORD = {36: (36, (0, 7, 14, 16, 19)), 38: (38, (0, 7, 14, 15, 19)), 40: (40, (0, 7, 10, 15, 19)),
         41: (41, (0, 7, 11, 16, 19)), 43: (43, (0, 7, 10, 15, 17))}


def major(ch):
    return tuple(i + 1 if i % 12 in (3, 10) else i for i in ch)


def keys(note, d=1.4):
    """A soft electric piano."""
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t + 0.9 * np.exp(-t * 4) * np.sin(2 * np.pi * f * t))
    y += 0.18 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
    return norm(y * np.exp(-t * 2.0) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)) * edge(len(t), 0.006, 0.15))


def wood(note):
    t = tt(0.09)
    return norm((np.sin(2 * np.pi * hz(note) * t) + 0.5 * np.sin(2 * np.pi * hz(note) * 2.7 * t)) * np.exp(-t * 60)
                * edge(len(t), 0.001, 0.02))


def hum(d):
    """The workshop's room: a mains hum and a little air."""
    t = tt(d)
    n = rng.standard_normal(len(t)).astype(np.float32)
    y = 0.5 * np.sin(2 * np.pi * 100 * t) + 0.2 * np.sin(2 * np.pi * 200 * t) + filt(n, "lowpass", 300)
    return norm(y * edge(len(t), 0.8, 0.8))


def mystery_bar(part, t, step, root, lv, bar, steps, city):
    """S01, S09 · the riddle: breathing pads, a kalimba figure, a heartbeat."""
    low, ch = CHORD[root]
    add(part, t, pad([low + 12 + i for i in ch[:4]], steps * step + 0.5, 1100, 0.7), db(-9))
    add(part, t, sub(low, steps * step * 0.9, 0.8), db(-7))
    if city and bar % 2 == 0:
        add(part, t - 0.3, air(steps * step * 1.7), db(-20))
    if lv >= 1:
        order = (0, 2, 3, 1, 4, 2, 3, 1)
        every = 4 if lv == 1 else 2
        for k, s in enumerate(range(0, steps, every)):
            add(part, t + s * step, kalimba(low + 24 + ch[order[(k + bar) % 8]]), db(-8 if s % 8 == 0 else -12),
                0.35 * np.sin(k * 1.7))
    if lv >= 2:
        for s, g in ((0, -3), (3, -9), (8, -5), (11, -11)):
            if s < steps:
                add(part, t + s * step, thump(46), db(g))
    if lv >= 3:
        for s in range(2, steps, 4):
            add(part, t + s * step, shaker(0.14), db(-19))


def walk_bar(part, t, step, root, lv, bar, steps, city):
    """S02 · meeting the town: a light, unhurried walk of soft mallet notes on plain major-chord
    tones (no added ninths: the pentatonic colour read as 'asian'), wood ticks like footsteps."""
    low, ch = CHORD[root]
    ch = major(ch)
    third = ch[3] - 12
    tones = (0, third, 7, 12, 7, third)
    add(part, t, pad([low + 12, low + 12 + third, low + 19], steps * step + 0.35, 800, 0.5), db(-14))
    add(part, t, felt(low + 12, 1.4), db(-9))
    every = {0: 8, 1: 8, 2: 4, 3: 4}[lv]
    for s in range(0, steps, every):
        k = s // every
        add(part, t + s * step, felt(low + 24 + tones[(k + bar) % len(tones)], 0.8), db(-10 if s % 8 == 0 else -14),
            0.25 if k % 2 else -0.25)
    if lv >= 1:
        for s in range(0, steps, 8):
            add(part, t + s * step, wood(81), db(-21))
    if city and bar % 2 == 0:
        add(part, t - 0.3, air(steps * step * 1.7), db(-22))


def build_bar(part, t, step, root, lv, bar, steps, city):
    """S03 · one driver at a time: the walk turns into clockwork that keeps adding parts."""
    walk_bar(part, t, step, root, max(lv, 1), bar, steps, city)
    low, ch = CHORD[root]
    if lv >= 2:
        for s in range(0, steps, 2):
            add(part, t + s * step, sub(low + (12 if s % 4 else 0), 1.6 * step, 4.0), db(-16))
        for s in (4, 12):
            if s < steps:
                add(part, t + s * step, wood(74), db(-18))
    if lv >= 3:
        for s in range(2, steps, 4):
            add(part, t + s * step, shaker(0.1), db(-22))
        add(part, t, thump(44), db(-7))


def trap_bar(part, t, step, root, lv, bar, steps, city):
    """S04 · the trap: a dark drone on an uneasy chord, a clock that won't stop."""
    low = CHORD[root][0]
    add(part, t, pad([low, low + 6, low + 13, low + 15], steps * step + 0.6, 520, 1.0), db(-8))
    add(part, t, sub(low - 12 + 12, steps * step * 0.95, 0.4), db(-8))
    for s in range(0, steps, 4):
        add(part, t + s * step, tick(84 if (s // 4) % 2 == 0 else 79), db(-13))
    if lv >= 1:
        for s, g in ((0, -4), (2, -10)):
            if s < steps:
                add(part, t + s * step, thump(40, 0.4), db(g))
    if lv >= 2:
        for s in range(0, steps, 2):
            add(part, t + s * step, felt(low + 24 + (1 if s % 4 else 0), 0.5), db(-17))


def relief_bar(part, t, step, root, lv, bar, steps, city):
    """S05 · close it: warm keys, resolved major chords, the air lets out."""
    low, ch = CHORD[root]
    ch = major(ch)
    for s, g in ((0, -6), (10, -11)):
        if s < steps and (s == 0 or lv >= 1):
            for j, i in enumerate(ch[1:]):
                add(part, t + s * step + 0.016 * j, keys(low + 12 + i, 2.0), db(g - 4), -0.3 + 0.2 * j)
    add(part, t, sub(low, steps * step * 0.9, 0.7), db(-7))
    add(part, t, pad([low + 24 + ch[2], low + 24 + ch[3]], steps * step + 0.5, 2200, 0.6), db(-17))
    if lv >= 2:
        for s in range(0, steps, 2):
            add(part, t + s * step, shaker(), db(-20 if s % 4 else -24))
        add(part, t, thump(50, 0.4), db(-6))
    if city and bar % 2 == 0:
        add(part, t - 0.3, air(steps * step * 1.7), db(-22))


def workshop_bar(part, t, step, root, lv, bar, steps, city):
    """S06 · the spring puzzle: a quiet room, wood knocks and plucks like a tinkerer at the bench."""
    low, ch = CHORD[root]
    add(part, t, hum(steps * step + 0.4), db(-25))
    add(part, t, pad([low + 12, low + 19], steps * step + 0.5, 700, 0.6), db(-12))
    add(part, t, sub(low, steps * step * 0.9, 1.0), db(-8))
    for s in range(0, steps, 8):
        add(part, t + s * step, tick(79), db(-18))
    if lv >= 1:
        for k, s in enumerate((0, 3, 6, 10, 12)):
            if s < steps:
                add(part, t + s * step, wood((74, 79, 77, 81, 74)[(k + bar) % 5]), db(-11), 0.3 * (-1) ** k)
    if lv >= 2:
        for k, s in enumerate(range(2, steps, 4)):
            add(part, t + s * step, felt(low + 24 + (0, 7, 12, 4, 7)[(k + bar) % 5], 0.7), db(-13), -0.3)
        add(part, t, thump(48, 0.3), db(-7))


def docu_bar(part, t, step, root, lv, bar, steps, city):
    """S07 · real cities: soft keys and a lazy brushed swing, like a documentary."""
    low, ch = CHORD[root]
    sw = lambda s: t + s * step + (0.32 * step if s % 4 == 2 else 0)  # noqa: E731
    for s, g in ((0, -7), (7, -11), (10, -13)):
        if s < steps and (s == 0 or lv >= 1):
            for j, i in enumerate(ch[1:]):
                add(part, sw(s) + 0.014 * j, keys(low + 12 + i), db(g - 4), -0.3 + 0.2 * j)
    for s, semi, ln in ((0, 0, 6), (7, 0, 2), (10, 7, 5)):
        if s < steps and (s == 0 or lv >= 1):
            add(part, sw(s), sub(low + semi, ln * step, 1.6), db(-6))
    if lv >= 1:
        for s in range(0, steps, 2):
            add(part, sw(s), shaker(), db(-17 if s % 4 else -22))
    if lv >= 2:
        for s, g in ((0, -5), (10, -9)):
            if s < steps:
                add(part, sw(s), thump(55, 0.3), db(g))
    if city and bar % 2 == 0:
        add(part, t - 0.3, air(steps * step * 1.7), db(-21))


def measure_bar(part, t, step, root, lv, bar, steps, city):
    """S08 · the limit: clean and exact, small bells counting over a low pulse."""
    low, ch = CHORD[root]
    add(part, t, pad([low + 24, low + 31, low + 38], steps * step + 0.4, 2600, 0.5), db(-17))
    add(part, t, sub(low, steps * step * 0.9, 0.9), db(-7))
    every = {0: 8, 1: 4, 2: 2, 3: 2}[lv]
    for k, s in enumerate(range(0, steps, every)):
        add(part, t + s * step, bell(low + 36 + (0, 7, 12, 7)[(k + bar) % 4], 0.5), db(-13 if s % 8 else -9),
            0.3 * (-1) ** k)
    if lv >= 2:
        for s in (0, 8):
            if s < steps:
                add(part, t + s * step, thump(46, 0.35), db(-6))
    if city and bar % 2 == 0:
        add(part, t - 0.3, air(steps * step * 1.7), db(-22))


FEEL = {"S01": (72, mystery_bar), "S02": (92, walk_bar), "S03": (100, build_bar), "S04": (60, trap_bar),
        "S05": (76, relief_bar), "S06": (84, workshop_bar), "S07": (82, docu_bar), "S08": (80, measure_bar),
        "S09": (72, mystery_bar)}


def blocks():
    """(start, end, level, root, city air?) on the story: the guesses go thin, the payoffs fill."""
    B = [b["beat"] for b in BEATS]
    lv = {"B01.1": (2, 38), "B01.2": (2, 36), "B01.3": (1, 41), "B02.1": (1, 38), "B02.2": (1, 38), "B02.3": (1, 41),
          "B02.4": (2, 40), "B02.5": (1, 41), "B02.6": (2, 38), "B03.1": (1, 41), "B03.2": (1, 41), "B03.3": (2, 38),
          "B03.4": (2, 40), "B03.5": (2, 43), "B03.6": (2, 40), "B03.7": (3, 36), "B04.1": (0, 38), "B04.2": (1, 38),
          "B04.3": (2, 40), "B04.4": (1, 41), "B05.1": (1, 38), "B05.2": (2, 43), "B05.3": (1, 41), "B06.1": (1, 36),
          "B06.2": (1, 41), "B06.3": (1, 38), "B06.4": (1, 40), "B06.5": (2, 43), "B06.6": (1, 41), "B06.7": (2, 38),
          "B06.8": (2, 40), "B07.1": (2, 38), "B07.2": (1, 41), "B07.3": (1, 43), "B07.4": (1, 40), "B07.5": (2, 38),
          "B08.1": (1, 41), "B08.2": (1, 38), "B08.3": (2, 36), "B09.1": (2, 38), "B09.2": (3, 38)}
    city = {"B01.1", "B01.2", "B02.1", "B02.2", "B02.3", "B02.4", "B03.2", "B03.4", "B03.6", "B04.1", "B04.3", "B05.1",
            "B05.2", "B07.1", "B08.2", "B09.1", "B09.2"}
    out = []
    for i, b in enumerate(B):
        t0 = BS(b) if i else 0.0
        t1 = BS(B[i + 1]) if i + 1 < len(B) else END
        lvl, root = lv[b]
        out.append([t0, t1, lvl, root, b in city, "S" + b[1:3]])
    # the guesses: thin from the question to the answer
    splits = [("B01.1", W("B01.1", "right"), 0),
              ("B06.4", W("B06.4", "pause"), 0), ("B03.3", W("B03.3", "well"), 0), ("B04.1", W("B04.1", "well"), 0)]
    for beat, at, lvl in splits:
        j = next(k for k, x in enumerate(out) if B[k] == beat)
        t0, t1, l0, root, c, sec = out[j]
        out[j:j + 1] = [[t0, at, l0, root, c, sec], [at, t1, lvl, root, c, sec]]
        B = B[:j + 1] + [beat] + B[j + 1:]
    return out


HITS = (("B01.2", "slower", 62, True), ("B03.3", "long", 57, False), ("B03.7", "80", 60, True),
        ("B04.2", "85", 57, False), ("B05.1", "close", 62, True), ("B05.2", "65", 67, False),
        ("B06.5", "rises", 67, True), ("B08.3", "can't", 57, False), ("B09.2", "less", 62, True))


def music():
    bus = np.zeros((N + 3 * R, 2), np.float32)
    bl = blocks()
    for t0, t1, lvl, root, city, sec in bl:
        bpm, bar_fn = FEEL[sec]
        step = 60 / bpm / 4
        part = np.zeros_like(bus)
        t, bar = t0, 0
        while t < t1 - 0.3:
            steps = int(min(16, max(2, np.ceil((t1 - t) / step))))
            bar_fn(part, t, step, root, lvl, bar, steps, city)
            t, bar = t + 16 * step, bar + 1
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        pre, tail = min(a, int(0.3 * R)), int(0.25 * R) if t1 < END - 0.01 else len(bus) - z
        gate[a - pre:a] = np.linspace(0, 1, pre)
        gate[a:z] = 1
        gate[z:z + tail] = np.linspace(1, 0, tail) if t1 < END - 0.01 else np.linspace(1, 0, tail) ** 2
        bus += part * gate[:, None]
    for beat, word, note, big in HITS:
        hit = W(beat, word)
        add(bus, hit - 1.1, swept(1.1, 300, 2600, shape="in"), db(-19))
        add(bus, hit, thump(38, 1.4), db(-2 if big else -8))
        add(bus, hit, pad([note - 12, note - 5, note + 2, note + 4], 2.2, 3000, 0.08), db(-7 if big else -13))
    wet = room(bus, 1.8, 0.33)
    return wet[:N].astype(np.float32), bl


# ── one sound per thing that moves ───────────────────────────────────────────────────────
def events():
    fx = np.zeros((N + 2 * R, 2), np.float32)
    log = []

    def put(t, x, level, name, pan=0.0):
        add(fx, t, x, db(level), pan)
        log.append((round(t, 2), name))

    w = W
    # S01 · cold open
    put(0.0, car_pass(1.6), -10, "queue creeps")
    put(1.2, car_pass(1.4), -13, "car ahead", 0.3)
    for i in range(3):
        put(w("B01.1", "65") + 0.4 + 0.08 * i, tick(90 + 3 * i), -6, "board 65")
    put(w("B01.1", "brand-new"), swept(0.9, 1800, 500), -8, "asphalt wipe")
    put(w("B01.1", "brand-new") + 0.6, servo(0.45), -9, "booms up")
    put(w("B01.1", "brand-new") + 1.05, clunk(), -10, "boom rests")
    put(w("B01.1", "spreads"), swept(1.6, 300, 1400), -10, "traffic eases")
    put(w("B01.1", "sooner"), car_pass(1.0), -9, "your car through")
    put(w("B01.1", "right"), glide_tone(0.45, 72, 55), -6, "everything stops")
    for k, word in enumerate(("faster", "same", "slower")):
        put(w("B01.1", word) + 0.05, tick(84 + 4 * k), -5, f"board {word}?")
    for i in range(6):
        put(w("B01.2", "slower") + 0.12 * i, tick(88), -10, "SLOWER flashes")
    put(w("B01.2", "slower") + 0.4, swept(2.6, 400, 2200), -12, "fast motion")
    r80 = w("B01.2", "80") - 0.12
    for i in range(15):
        put(r80 + 0.06 * i, tick(80 + i), -9, "65 rolls to 80")
    put(w("B01.2", "fifteen"), tick(78), -5, "+15")
    for i in range(20):
        put(w("B01.2", "every") + 0.05 * i, tick(92 + (i % 3)), -15, "brake lights")
    put(w("B01.2", "extra") + 0.2, tick(86), -5, "CARS +0")
    put(w("B01.3", "weight") - 0.15, whoosh(0.6), -10, "into the workshop")
    put(w("B01.3", "weight") + 0.3, creak(0.8), -13, "rig sways")
    # no snip any more (the result is the S06 guess): blades open, tension rises, cut away unresolved
    put(w("B01.3", "from") + 0.4, tick(101), -8, "scissors open")
    put(w("B01.3", "two") - 0.3, rise(1.0, 62), -11, "tension, cut off")
    put(w("B01.3", "springs") + 0.5, whoosh(0.5, False), -9, "back to the town")
    # S02 · the town
    put(w("B02.1", "before"), swept(1.0, 2400, 300), -9, "shortcut fades")
    put(w("B02.1", "rewind"), glide_tone(1.2, 79, 60), -10, "rewind")
    put(w("B02.1", "rewind") + 0.2, swept(1.2, 3000, 400), -12, "cars rewind")
    for i in range(3):
        put(w("B02.1", "everyone") + 0.5 * i, car_pass(1.0), -12, "cars drive", -0.4 + 0.4 * i)
    put(w("B02.1", "here"), pop(67), -7, "home")
    put(w("B02.1", "there"), pop(72), -7, "work")
    put(w("B02.2", "two"), pop(64), -7, "top way")
    put(w("B02.2", "two") + 0.25, pop(67), -7, "bottom way")
    put(w("B02.2", "narrow"), pop(76), -8, "narrow road")
    put(w("B02.2", "highway"), pop(69), -8, "highway")
    put(w("B02.3", "huge"), swept(1.1, 120, 600), -8, "highway widens")
    for i in range(3):
        put(w("B02.3", "45") + 0.08 * i, tick(90 + 2 * i), -7, "45")
    put(w("B02.4", "one"), pop(74), -8, "one lane")
    put(w("B02.4", "front"), tick(78), -8, "brake")
    put(w("B02.4", "time"), car_pass(0.7), -9, "empty road")
    for i in range(6):
        put(w("B02.4", "line") + 0.1 * i, tick(70 + 2 * i), -12, "queue grows")
    put(w("B02.4", "everyone"), glide_tone(0.8, 69, 62), -10, "everyone slower")
    for k, word in enumerate(("bridge", "tunnel", "junction")):
        put(w("B02.5", word), pen(0.5), -12, f"draw {word}")
    put(w("B02.5", "slower"), glide_tone(1.2, 62, 74), -10, "slower line rises")
    put(w("B02.5", "same", 1), glide_tone(1.0, 67, 67), -11, "flat line")
    put(w("B02.6", "split"), pop(64), -6, "half up")
    put(w("B02.6", "split") + 0.2, pop(67), -6, "half down")
    put(w("B02.6", "20"), bell(79, 0.8), -7, "20")
    put(w("B02.6", "65"), bell(74, 1.1), -5, "65")
    put(w("B02.6", "beat"), stamp_(), -6, "nobody beats it")
    # S03 · one driver at a time
    put(w("B03.1", "shortcut"), pen(1.0), -9, "shortcut drawn")
    put(w("B03.1", "end"), pop(72), -8, "end of top road")
    put(w("B03.1", "start"), pop(76), -8, "start of bottom road")
    put(w("B03.1", "almost"), tick(96), -7, "almost no time")
    put(w("B03.1", "jams"), glide_tone(0.9, 74, 74), -12, "never jams")
    put(w("B03.2", "third"), pop(79), -6, "third way")
    put(w("B03.2", "hop"), whoosh(0.5), -8, "hop across")
    put(w("B03.2", "skip"), glide_tone(0.6, 72, 84), -9, "skip highways")
    put(w("B03.3", "first"), pop(76), -6, "first driver")
    put(w("B03.3", "40"), bell(81, 0.9), -6, "40")
    put(w("B03.3", "saved"), glide_tone(0.6, 72, 84), -7, "saved 25")
    put(w("B03.3", "saved") + 0.5, bell(84, 0.9), -7, "25")
    put(w("B03.4", "early"), car_pass(0.8), -9, "you home early")
    for i in range(4):
        put(w("B03.4", "both") + 0.12 * i, tick(80 + i), -10, "a car each road")
    put(w("B03.4", "slower"), glide_tone(0.8, 69, 64), -9, "a little slower")
    put(w("B03.5", "packed"), swept(1.2, 200, 800), -9, "road packed")
    put(w("B03.5", "40"), bell(81, 0.9), -6, "40")
    put(w("B03.5", "beats"), pop(76), -6, "40 beats 45")
    put(w("B03.5", "smart"), bell(79, 1.0), -7, "smart choice")
    put(w("B03.6", "everyone"), swept(1.6, 250, 1500), -9, "everyone switches")
    put(w("B03.6", "look"), whoosh(0.7, False), -10, "to the narrow roads")
    put(w("B03.6", "just"), pop(72), -8, "one road each")
    put(w("B03.6", "both"), pop(72), -6, "both")
    put(w("B03.6", "both") + 0.2, pop(76), -6, "both")
    put(w("B03.7", "twice"), tick(86), -7, "twice the cars")
    put(w("B03.7", "40"), bell(81, 0.9), -6, "40")
    put(w("B03.7", "anything"), stamp_(), -9, "before anything")
    # S04 · who goes first?
    put(w("B04.1", "back"), whoosh(0.6, False), -10, "go back?")
    put(w("B04.1", "first"), tick(84), -6, "who first")
    put(w("B04.2", "old"), car_pass(0.9), -9, "your old way")
    put(w("B04.2", "everyone"), swept(1.0, 200, 700), -11, "everyone else")
    put(w("B04.2", "highway"), car_pass(1.2), -10, "the highway")
    put(w("B04.2", "worse"), glide_tone(0.9, 67, 60), -8, "five worse")
    put(w("B04.3", "back"), whoosh(0.6), -9, "back on the shortcut")
    for i in range(4):
        put(w("B04.3", "picking") + 0.15 * i, pop(72 + 2 * i), -11, "each picks")
    put(w("B04.3", "losing"), glide_tone(1.2, 67, 58), -8, "all losing")
    put(w("B04.4", "nash"), bell(76, 1.4), -6, "Nash equilibrium")
    put(w("B04.4", "own"), tick(84), -7, "on their own")
    put(w("B04.4", "stable"), stamp_(), -6, "stable")
    put(w("B04.4", "worse"), sub(40, 1.0), -8, "worse for everyone")
    # S05 · close it
    put(w("B05.1", "sacrifice"), glide_tone(0.9, 64, 60), -11, "sacrifice")
    put(w("B05.1", "close") + 0.1, servo(0.5, 50), -6, "booms down")
    put(w("B05.1", "close") + 0.58, clunk(), -4, "booms land")
    put(w("B05.2", "split"), pop(64), -6, "split")
    put(w("B05.2", "split") + 0.2, pop(67), -6, "split")
    for i in range(3):
        put(w("B05.2", "20") + 0.08 * i, tick(90 - 2 * i), -7, "drop to 20")
    put(w("B05.2", "fifteen"), glide_tone(0.7, 72, 84), -6, "fifteen back")
    put(w("B05.3", "surprised"), paper(0.7), -6, "print slides in")
    put(w("B05.3", "dietrich"), paper(0.6), -8, "face card")
    put(w("B05.3", "slower"), glide_tone(0.9, 67, 60), -9, "every trip slower")
    put(w("B05.3", "paradox"), bell(74, 1.4), -5, "Braess's Paradox")
    # S06 · springs
    put(w("B06.1", "commute"), whoosh(0.8), -9, "into the workshop")
    put(w("B06.1", "springs") + 0.2, creak(0.9), -12, "rig sways")
    put(w("B06.2", "draw"), paper(0.6), -8, "to paper")
    for word in ("first", "short", "second"):
        put(w("B06.2", word), pen(0.7), -9, f"draw {word}")
    put(w("B06.2", "through"), glide_tone(1.0, 62, 67), -11, "pull runs through")
    put(w("B06.3", "loose"), pen(0.9), -9, "safety strings drawn")
    put(w("B06.3", "slack"), pop(64), -8, "slack")
    put(w("B06.4", "holding"), creak(0.7), -10, "string holds")
    put(w("B06.4", "drops"), glide_tone(0.7, 67, 55), -9, "drops?")
    for k, word in enumerate(("drop", "stay", "rise")):
        put(w("B06.4", word) + 0.05, tick(84 + 4 * k), -6, f"option {word}")
    put(w("B06.5", "rises") - 0.35, snip(), -2, "snip")
    put(w("B06.5", "rises"), boing(1.6, 52, 64), -3, "weight rises")
    put(w("B06.5", "up"), boing(1.0, 60, 64), -9, "settles")
    put(w("B06.6", "drawing"), paper(0.6), -8, "back to paper")
    put(w("B06.6", "side"), pen(0.9), -9, "two paths")
    put(w("B06.6", "half"), pop(72), -7, "half")
    put(w("B06.6", "half") + 0.2, pop(76), -7, "half")
    put(w("B06.6", "even"), glide_tone(0.9, 62, 72), -8, "weight comes up")
    put(w("B06.7", "town"), paper(0.6), -8, "map beside")
    put(w("B06.7", "shortcut"), pop(76), -7, "string = shortcut")
    put(w("B06.7", "splits"), pop(64), -6, "two paths")
    put(w("B06.7", "splits") + 0.2, pop(67), -6, "two paths")
    put(w("B06.8", "springs"), pen(1.0), -10, "circuit drawn")
    put(w("B06.8", "grids"), zap(0.6, 50, 50), -11, "grid hums")
    put(w("B06.8", "step"), zap(0.5, 55, 49), -8, "out of step")
    put(w("B06.8", "water"), water(1.8), -11, "channels")
    put(w("B06.8", "more"), glide_tone(0.8, 67, 76), -8, "more water")
    # S07 · real cities
    put(w("B07.1", "real"), whoosh(1.6, False), -9, "pull out over the city")
    put(w("B07.1", "coming"), paper(0.6), -9, "prints")
    put(w("B07.2", "stuttgart"), paper(0.7), -6, "Stuttgart print")
    put(w("B07.2", "closed"), stamp_(), -6, "barrier mark")
    put(w("B07.3", "closed"), paper(0.7), -6, "NYC print")
    put(w("B07.3", "closed") + 0.6, stamp_(), -7, "barriers")
    put(w("B07.3", "flowed"), car_pass(1.0), -9, "flows")
    put(w("B07.4", "tore"), paper(0.7), -6, "Seoul print")
    put(w("B07.4", "tore") + 0.5, swept(1.2, 900, 120), -7, "deck falls")
    put(w("B07.4", "stream"), water(2.6), -8, "the stream")
    put(w("B07.4", "never"), bell(79, 1.0), -7, "never came")
    put(w("B07.4", "upgraded"), pop(67), -8, "bus")
    put(w("B07.5", "rebuilt"), pen(1.2), -9, "networks drawn")
    for i in range(3):
        put(w("B07.5", "handful") + 0.3 * i, stamp_(), -9, "closed street")
    put(w("B07.5", "faster"), glide_tone(0.7, 72, 84), -7, "faster")
    # S08 · how far
    put(w("B08.1", "closing"), stamp_(), -9, "closures")
    put(w("B08.1", "help"), pen(0.9), -9, "third way spreads")
    put(w("B08.1", "same"), glide_tone(0.8, 69, 62), -9, "funnel")
    put(w("B08.2", "filling"), pen(1.0), -10, "lanes sketched")
    put(w("B08.2", "jams"), swept(1.0, 200, 700), -10, "jam")
    put(w("B08.2", "same"), paper(0.8), -9, "back to town")
    put(w("B08.2", "slower"), glide_tone(1.0, 67, 60), -8, "65 -> 80")
    put(w("B08.3", "twice") - 0.2, rise(1.4, 50), -10, "ghost bar grows")
    put(w("B08.3", "third"), bell(76, 1.0), -6, "a third")
    put(w("B08.3", "most"), bell(81, 1.4), -6, "most of the way")
    # S09 · one road less
    for i in range(6):
        put(w("B09.1", "closes") + 0.5 * i, tick(84), -12, "boom lamps")
    put(w("B09.1", "remember"), whoosh(3.5, False), -14, "crane back")
    put(w("B09.1", "smart"), whoosh(0.9), -9, "white streak")
    put(w("B09.1", "later"), tick(80), -6, "80")
    put(w("B09.1", "later") + 0.55, tick(90), -6, "65")
    put(w("B09.2", "fastest"), swept(3.0, 200, 900, shape="in"), -14, "descent")
    put(END - 1.4, car_pass(1.6), -12, "the queue rolls")
    # each new part opens with its own small signature, in its own colour
    sig = {"S02": lambda: felt(62, 1.2), "S03": lambda: wood(81), "S04": lambda: sub(34, 2.0, 0.6),
           "S05": lambda: keys(66, 2.2), "S06": lambda: tick(79), "S07": lambda: keys(62, 1.8),
           "S08": lambda: bell(74, 1.2), "S09": lambda: kalimba(74, 1.6)}
    for sec, f in sig.items():
        t0 = BS(f"B{sec[1:]}.1")
        put(t0 - 0.6, swept(0.9, 300, 2400), -14, f"{sec} turn")
        put(t0, f(), -6, f"{sec} signature")
    wet = room(fx, 0.9, 0.12)
    return filt(wet[:N], "lowpass", 7500), log


def level_curve(time, mask):
    """dB added to the bed over time (user 2026-11-30: low under talk, but not always a small thing in
    the background): reveals, each part's opening, real pauses and the ending come up."""
    lift = np.zeros(N, np.float32)

    def window(t0, t1, gain, ramp_in=0.4, ramp_out=0.8):
        k = np.clip((time - (t0 - ramp_in)) / ramp_in, 0, 1) * np.clip(((t1 + ramp_out) - time) / ramp_out, 0, 1)
        np.maximum(lift, gain * k, out=lift)

    window(0.0, 2.2, 6.0, 0.01, 0.8)  # the opening groove
    for beat, word, _note, big in HITS:  # the reveals and their tails
        hit = W(beat, word)
        window(hit - 0.6, hit + (3.2 if big else 2.2), 6.5 if big else 5.0)
    for sec in range(2, 10):  # each part arrives at full voice
        t0 = BS(f"B0{sec}.1")
        window(t0 - 0.5, t0 + 2.0, 5.0)
    # real pauses (not breaths between words): the music steps forward
    quiet = mask < 0.5
    edges = np.flatnonzero(np.diff(np.r_[0, quiet.astype(np.int8), 0]))
    for a, b in zip(edges[::2], edges[1::2]):
        if (b - a) / R > 0.55:
            window(a / R + 0.05, b / R - 0.1, 5.0, 0.15, 0.25)
    window(END - 7.0, END, 7.0, 2.5, 0.01)  # the ending swells
    lift = fftconvolve(lift, np.ones(int(0.12 * R)) / int(0.12 * R), mode="same")
    return lift


if __name__ == "__main__":
    time = np.arange(N) / R
    mask = np.zeros(N, np.float32)
    for b in BEATS:
        for word in b["words"]:
            mask[int(max(word[1] - 0.06, 0) * R):int((word[2] + 0.12) * R)] = 1
    k = int(0.18 * R)
    mask = np.clip(fftconvolve(mask, np.ones(k) / k, mode="same"), 0, 1)
    voice = mix.lufs(VOICE[mask > 0.5])
    bed, bl = music()
    bed *= db(voice - 18.0 - mix.lufs(bed[mask > 0.5]))  # long form: further under the voice (user 2026-11-30)
    bed *= db(level_curve(time, mask))[:, None]
    fx, log = events()
    fx *= db(voice - 15.0 - mix.lufs(fx[np.abs(fx).max(1) > 1e-3]))
    fx *= (db(-3.0) ** mask)[:, None]
    n = N if SECS is None else int(SECS * R)
    full = (VOICE + bed + fx)[:n].copy()
    if SECS is not None:
        f = int(1.2 * R)
        full[-f:] *= np.linspace(1, 0, f)[:, None]
    raw, lim, wav = OUT / "raw.wav", OUT / "limited.wav", OUT / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    limit = min(10 ** ((-1.8 - (-14.0 - mix.lufs(full))) / 20), 1.0)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    name = "braess_sound_v4" + ("" if SECS is None else "_sample")
    mp4 = OUT / f"{name}.mp4"
    cut = [] if SECS is None else ["-t", f"{SECS}"]
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(SRC), "-i", str(wav), *cut, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", str(mp4)], check=True)
    if SECS is None:
        wav.replace(OUT / "master.wav.keep")
    sel = mask[:n] > 0.5
    print(name, "(LUFS, peak)", mix.true_peak(mp4), "seconds", round(n / R, 2))
    for label, x in (("bed", bed), ("effects", fx)):
        s_ = sel & (np.abs(x[:n]).max(1) > 1e-4)
        print(f"{label} under speech {voice - mix.lufs(x[:n][s_]):.1f} dB")
    (OUT / "events.txt").write_text("\n".join(f"{t:7.2f}  {nm}" for t, nm in sorted(log)) + "\n", encoding="utf-8")
    print(len(log), "event sounds;", len(bl), "bed blocks")
    for f_ in (raw, lim, wav):
        f_.unlink(missing_ok=True)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(mp4), "-lavfi",
                    "showspectrumpic=s=1600x600:scale=log:fscale=log:legend=1", str(OUT / f"{name}.png")], check=True)
