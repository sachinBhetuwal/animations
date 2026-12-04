"""Procedural, licence-free SFX. Deterministic (seeded).
Each returns an m.Sound at a level that sits ~-20..-28 dB under the -16 LUFS voice stem.
Use inside a play: `AnimationGroup(anim, sfx.tick())`."""

from __future__ import annotations

import numpy as np

RATE = 48_000


def _env(t, a, d):
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / d)


def _noise(n, seed):
    return np.random.default_rng(seed).standard_normal(n).astype(np.float32)


def _sound(fn, dur, gain_db):
    import os

    import manimgx as m

    if os.environ.get("VID_PROCEDURAL_SFX") == "0":  # the video mixes sampled SFX in post (kit.mix cues)
        gain_db = -150.0
    return m.Sound.of(fn, dur).gain(gain_db)


def tick(pitch: float = 2400, gain_db: float = -26):
    """A soft woody tick (counters, stacking bands)."""
    return _sound(lambda t: 0.6 * np.sin(2 * np.pi * pitch * t) * _env(t, 0.001, 0.012)
                  + 0.3 * np.sin(2 * np.pi * pitch * 1.5 * t) * _env(t, 0.001, 0.006), 0.08, gain_db)


def pop(gain_db: float = -24):
    """A rounded pop (things appearing)."""
    return _sound(lambda t: np.sin(2 * np.pi * (300 + 900 * np.exp(-t / 0.02)) * t) * _env(t, 0.002, 0.05), 0.2, gain_db)


def thud(gain_db: float = -18):
    """A soft low landing."""
    return _sound(lambda t: (np.sin(2 * np.pi * (55 + 60 * np.exp(-t / 0.03)) * t)
                             + 0.15 * _noise(len(t), 1) * _env(t, 0.001, 0.01)) * _env(t, 0.003, 0.12), 0.5, gain_db)


def whoosh(dur: float = 0.7, gain_db: float = -26):
    """Filtered noise swelling through a band-pass sweep."""
    from scipy import signal

    def f(t):
        n = _noise(len(t), 2)
        sos = signal.butter(2, [500, 3000], "bandpass", fs=RATE, output="sos")
        x = signal.sosfilt(sos, n)
        e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
        return (x / (np.abs(x).max() + 1e-9) * e).astype(np.float32)

    return _sound(f, dur, gain_db)


def chime(base: float = 660, gain_db: float = -24):
    """Two soft bell partials (an 'equal' / 'cancel' moment)."""
    return _sound(lambda t: sum(a * np.sin(2 * np.pi * base * r * t) for a, r in ((0.6, 1), (0.3, 2.01), (0.15, 3.03)))
                  * _env(t, 0.004, 0.5), 1.6, gain_db)


def swell(dur: float = 2.0, gain_db: float = -22):
    """A low sine swell under the payoff."""
    return _sound(lambda t: (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 165 * t))
                  * np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2, dur, gain_db)
