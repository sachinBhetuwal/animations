"""Four more basses for cue B, next to the B2 the user liked. Same excerpt, drums, stops and
level as B2, so only the bass differs.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/sketches_bass.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketches as S  # noqa: E402
from sketches import B_BEAT, BS, HAT, KICK, N, PLAN, R, RIM, add, db, edge, filt, hz, room, tt  # noqa: E402

STEP = B_BEAT / 4


def stereo(y):
    return np.stack([y, y], 1)


def round_bass(note, length, vel):
    """Deep and soft: a full tone with just enough upper harmonics for a phone."""
    t = tt(length)
    f = hz(note) * (1 + 0.04 * np.exp(-t * 45))  # a little scoop into the note
    ph = 2 * np.pi * np.cumsum(f) / R
    y = np.sin(ph) + 0.45 * np.sin(2 * ph) * np.exp(-t * 3) + 0.2 * np.sin(3 * ph) * np.exp(-t * 5)
    y = np.tanh(1.9 * y * np.exp(-t * 2.2))
    y += 0.35 * filt(y, "highpass", 220)
    return edge(stereo(y), 0.008, 0.05) * vel


def upright(note, length, vel):
    """A plucked string (a delay line that loses its brightness), like a double bass."""
    f = hz(note)
    n = int((length + 0.15) * R)
    period = int(round(R / f - 0.5))
    exc = np.zeros(n)
    burst = S.rng.uniform(-1, 1, period)
    exc[:period] = lfilter([0.3], [1, -0.7], burst)
    a = np.zeros(period + 2)
    a[0] = 1
    a[period] = a[period + 1] = -0.5 * 0.994
    y = lfilter([1.0], a, exc)
    y -= y.mean()
    y /= np.abs(y).max() + 1e-9
    t = np.arange(n) / R
    y += 0.5 * np.sin(2 * np.pi * f * t) * np.exp(-t * 5)  # the body of the instrument
    y *= np.clip((length + 0.12 - t) / 0.1, 0, 1)
    return edge(stereo(y), 0.002, 0.02) * vel


def resonant(note, length, vel, top, q, speed):
    """A sawtooth through a resonant low-pass whose cutoff snaps shut."""
    t = tt(length)
    f = hz(note)
    cut = f * 1.5 + top * np.exp(-t * speed)
    y = np.zeros(len(t))
    for k in range(1, 40):
        x = k * f / cut
        gain = 1 / np.sqrt((1 - x ** 2) ** 2 + (x / q) ** 2)
        y += (1 / k) * gain * np.sin(2 * np.pi * k * f * t)
    y = np.tanh(0.9 * y)
    return edge(stereo(y * np.exp(-t * 4)), 0.003, 0.025) * vel


def swell(note, length, vel, bright):
    """One beat of a held, detuned bass that ducks away on the beat and swells back."""
    t = tt(length)
    out = np.zeros((len(t), 2))
    cut = 180 + 1100 * bright
    for c, cents in enumerate((-9, 9)):
        for f in (hz(note) * 2 ** (cents / 1200), hz(note + 12) * 2 ** (-cents / 1200)):
            for k in range(1, 24):
                out[:, c] += (1 / k) * np.exp(-k * f / cut) * np.sin(2 * np.pi * k * f * t + k)
    pump = 0.12 + 0.88 * np.clip(t / (length * 0.65), 0, 1) ** 1.4
    return edge(out * pump[:, None], 0.004, 0.015) * vel


# ── the bass lines: what to play on 16th-note step s (0-15) of bar `bar` ────────────────
def line_round(bar, s, root, dens):
    """Long-long-short: 3 + 3 + 2 sixteenths."""
    for at, ln, semi, vel in ((0, 3, 0, 1.0), (3, 3, 0, 0.75), (6, 2, 7, 0.6),
                              (8, 3, 0, 0.95), (11, 3, 0, 0.75), (14, 2, 12, 0.55)):
        if s == at:
            yield round_bass(root + semi, ln * STEP * 0.92, vel), db(-9)
            yield round_bass(root + semi + 24, ln * STEP * 0.7, vel), db(-11)


def line_upright(bar, s, root, dens):
    notes = {0: (0, 1.0), 4: (7, 0.75), 7: (7, 0.45), 8: (0, 0.9), 12: (10, 0.75), 14: (12, 0.55)}
    if s in notes:
        semi, vel = notes[s]
        ln = STEP * (1.6 if s in (7, 14) else 3.4)
        yield upright(root + semi, ln, vel), db(-6)


def line_driving(bar, s, root, dens):
    if dens == "thin" and s % 2:
        return
    accent = s in (0, 3, 6, 10, 12)
    semi = 12 if s in (2, 11, 14) else 0
    top = 1700 if accent else 600
    yield resonant(root + semi, STEP * 0.9, 1.0 if accent else 0.55, top, 3.2, 22), db(-11)


def line_swell(bar, s, root, dens):
    if s % 4 == 0:
        opening = ((bar % 4) * 16 + s) / 63  # brighter over four bars, then closed again
        yield swell(root, B_BEAT * 0.99, 1.0, 0.25 + 0.75 * opening), db(-15)
        yield swell(root + 24, B_BEAT * 0.99, 1.0, 0.5 + opening), db(-17)


def cue(line):
    bus = np.zeros((N, 2), np.float32)
    n_hat = 0
    for t0, t1, dens in PLAN:
        k = 0
        while (t := t0 + k * STEP) < min(t1 - 0.05, 52.0):
            s = k % 16
            root = 38 if dens != "full" else 41
            for x, g in line(k // 16, s, root, dens):
                add(bus, t, x[: int((t1 - t) * R)], g)
            # B2's own drums
            if s % 2 == 0 and dens != "thin":
                add(bus, t, HAT[n_hat % 4], db(-8 if s % 4 == 2 else -15))
                n_hat += 1
                if s == 0:
                    add(bus, t, KICK[0], db(-5))
            if dens == "full" and s in (4, 12):
                add(bus, t, RIM[s // 12], db(-11))
            k += 1
    wet = room(bus, 0.7, 0.1)
    time = np.arange(N) / R
    for (_, t1, _), (t2, _, _) in zip(PLAN, PLAN[1:]):
        if t2 - t1 > 0.1:
            wet[(time >= t1) & (time < t2 - 0.003)] = 0
    return wet.astype(np.float32)


if __name__ == "__main__":
    S.OUT.mkdir(parents=True, exist_ok=True)
    for line, name in ((line_round, "B3_deep_round_bass"), (line_upright, "B4_plucked_double_bass"),
                       (line_driving, "B5_driving_synth_bass"), (line_swell, "B6_pumping_bass")):
        S.lay(cue(line), 15.5, BS("B01.3") + 4.4, 51.2, name)
