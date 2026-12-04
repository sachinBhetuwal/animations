"""Small, deterministic audio DSP used by narration, SFX and the mix (48 kHz float32 mono)."""

from __future__ import annotations

import subprocess

import numpy as np
from scipy import signal

RATE = 48_000


def decode(data: bytes, rate: int = RATE) -> np.ndarray:
    """Any audio file's bytes -> mono float32 at `rate`, via the bundled ffmpeg."""
    from kit import ffmpeg

    out = subprocess.run(
        [ffmpeg(), "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", str(rate),
         "-f", "f32le", "pipe:1"],
        input=data, capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, np.float32).copy()


def db(x: float) -> float:
    return 10 ** (x / 20)


def biquad_peak(f0: float, gain_db: float, q: float, rate: int = RATE) -> tuple[np.ndarray, np.ndarray]:
    """RBJ peaking EQ."""
    a = 10 ** (gain_db / 40)
    w = 2 * np.pi * f0 / rate
    alpha = np.sin(w) / (2 * q)
    b = np.array([1 + alpha * a, -2 * np.cos(w), 1 - alpha * a])
    den = np.array([1 + alpha / a, -2 * np.cos(w), 1 - alpha / a])
    return b / den[0], den / den[0]


def highpass(x: np.ndarray, f: float, order: int = 2, rate: int = RATE) -> np.ndarray:
    sos = signal.butter(order, f, "highpass", fs=rate, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def envelope(x: np.ndarray, attack: float, release: float, rate: int = RATE) -> np.ndarray:
    """Peak follower (seconds); simple one-pole per sample, vectorised via lfilter on |x|
    with the slower (release) constant, then sharpened by a max with the fast one."""
    ax = np.abs(x)
    ra = np.exp(-1 / (attack * rate))
    rr = np.exp(-1 / (release * rate))
    fast = signal.lfilter([1 - ra], [1, -ra], ax)
    slow = signal.lfilter([1 - rr], [1, -rr], ax)
    return np.maximum(fast, slow).astype(np.float32)


def compress(x: np.ndarray, threshold_db: float, ratio: float, attack=0.005, release=0.08,
             makeup_db: float = 0.0) -> np.ndarray:
    env = envelope(x, attack, release) + 1e-9
    lvl = 20 * np.log10(env)
    over = np.maximum(lvl - threshold_db, 0)
    gain_db = -over * (1 - 1 / ratio) + makeup_db
    return (x * 10 ** (gain_db / 20)).astype(np.float32)


def deess(x: np.ndarray, f_lo=5000.0, f_hi=10000.0, threshold_db=-30.0, max_cut_db=6.0) -> np.ndarray:
    """Split-band de-esser: attenuate only the sibilant band when it is loud."""
    sos = signal.butter(4, [f_lo, f_hi], "bandpass", fs=RATE, output="sos")
    band = signal.sosfiltfilt(sos, x).astype(np.float32)
    env = envelope(band, 0.002, 0.04) + 1e-9
    over = np.clip(20 * np.log10(env) - threshold_db, 0, max_cut_db)
    return (x - band + band * 10 ** (-over / 20)).astype(np.float32)


def fade_edges(x: np.ndarray, seconds: float = 0.006) -> np.ndarray:
    n = min(len(x) // 2, int(seconds * RATE))
    if n:
        ramp = np.linspace(0, 1, n, dtype=np.float32)
        x = x.copy()
        x[:n] *= ramp
        x[-n:] *= ramp[::-1]
    return x


def voiced_mask(x: np.ndarray, floor_db: float = -45.0, hop: float = 0.01) -> tuple[np.ndarray, int]:
    """Per-10 ms frame: True where the RMS is within `floor_db` of the clip's peak RMS."""
    h = int(hop * RATE)
    n = len(x) // h
    if n == 0:
        return np.zeros(0, bool), h
    frames = x[: n * h].reshape(n, h)
    rms = np.sqrt((frames**2).mean(axis=1)) + 1e-9
    lvl = 20 * np.log10(rms / rms.max())
    return lvl > floor_db, h
