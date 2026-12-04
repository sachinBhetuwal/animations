"""Listening sketches for the sound design (sound_bible.md): three versions of the opening
"tu tu tuu tu" cue and two of the cue for the rest, each under the approved voice.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/sketches.py

Writes build/sound_sketches/*.m4a. Pitched instruments are our own synthesis (no licence);
drums are the CC0 acoustic kit already on disk. Not the final mix: no signature hits.
"""

from __future__ import annotations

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
VD = ROOT / "videos" / "braess-paradox"
OUT = VD / "build" / "sound_sketches"
KIT = VD / "assets" / "sfx" / "kit"
rng = np.random.default_rng(7)

beats, _ = mix.timeline(VD, "final")
voice = mix.decode_stereo(VD / "build" / "final" / "stitched.mp4")
N = len(voice)
mask, spans = mix.speech_mask(beats, N)


def W(beat, word, nth=0):
    b = next(x for x in beats if x["beat"] == beat)
    return [w for w in b["words"] if mix._norm(w[0]) == word][nth][1]


def BS(beat):
    return next(x for x in beats if x["beat"] == beat)["start"]


def db(x):
    return 10 ** (x / 20)


def filt(x, kind, f, order=2):
    return sosfiltfilt(butter(order, f, kind, fs=R, output="sos"), x, axis=0).astype(np.float32)


def add(bus, t, x, g=1.0):
    i = int(round(t * R))
    if i < len(bus):
        bus[i:i + len(x)] += (x[: len(bus) - i] * g).astype(np.float32)


def tt(d):
    return np.arange(int(d * R)) / R


def edge(x, a=0.004, r=0.02):
    x = x.copy()
    i, j = int(a * R), int(r * R)
    x[:i] *= np.linspace(0, 1, i)[:, None]
    x[-j:] *= np.linspace(1, 0, j)[:, None]
    return x


def room(x, seconds=1.1, wet=0.18, lp=4500):
    n = int(seconds * R)
    ir = rng.standard_normal((n, 2)) * np.exp(-6.9 * tt(seconds) / seconds)[:, None]
    ir = filt(ir, "lowpass", lp)
    ir[: int(0.012 * R)] = 0
    ir /= np.sqrt((ir ** 2).sum(0))
    y = np.stack([fftconvolve(x[:, c], ir[:, c])[: len(x)] for c in range(2)], 1)
    return (x + wet * y).astype(np.float32)


def hz(note):  # MIDI
    return 440.0 * 2 ** ((note - 69) / 12)


# ── instruments ─────────────────────────────────────────────────────────────────────────
def pluck(note, length, vel):
    """A rounded synth pluck: the high harmonics die first."""
    d = length + 0.25
    t = tt(d)
    out = np.zeros((len(t), 2))
    slow = 1.0 if length < 0.4 else 0.38
    for c, cents in enumerate((-5, 5)):
        f = hz(note) * 2 ** (cents / 1200)
        for k in range(1, 19):
            a = (1 / k) * np.exp(-t * (3.2 + 1.7 * k) * slow)
            out[:, c] += a * np.sin(2 * np.pi * f * k * t + 0.7 * k)
        out[:, c] += 0.45 * np.sin(np.pi * f * t) * np.exp(-t * 5 * slow)  # an octave below
    out *= np.clip((length + 0.2 - t) / 0.18, 0, 1)[:, None]
    return edge(out) * vel


def mallet(note, length, vel):
    """A wooden bar: three struck modes and the soft knock of the mallet."""
    d = length + 0.45
    t = tt(d)
    f = hz(note)
    slow = 1.0 if length < 0.4 else 0.55
    y = np.zeros(len(t))
    for ratio, amp, decay in ((1.0, 1.0, 6.5), (3.93, 0.28, 17.0), (9.4, 0.08, 38.0), (0.5, 0.25, 7.0)):
        y += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * decay * slow)
    knock = filt(rng.standard_normal(len(t)), "bandpass", [600, 3500]) * np.exp(-t * 220)
    y += 0.5 * knock
    return edge(np.stack([y, y], 1), 0.001, 0.08) * vel


def strings(note, length, vel):
    """A short bowed stab from a few detuned players; the long one opens up."""
    d = length * 0.95 + 0.12
    t = tt(d)
    long = length >= 0.4
    out = np.zeros((len(t), 2))
    bright = 6.0 + (9.0 * np.clip(t / d, 0, 1) if long else 5.0 * np.exp(-t * 14))
    for v in range(6):
        f = hz(note + (12 if v >= 4 else 0)) * 2 ** (rng.uniform(-11, 11) / 1200)
        vib = 1 + 0.0035 * np.sin(2 * np.pi * rng.uniform(4.8, 5.8) * t) * np.clip(t * 3, 0, 1)
        ph = 2 * np.pi * f * np.cumsum(vib) / R + rng.uniform(0, 6.3)
        pan = rng.uniform(0.25, 0.75)
        y = np.zeros(len(t))
        for k in range(1, 22):
            y += (1 / k) * np.exp(-k / bright) * np.sin(k * ph)
        out[:, 0] += y * (1 - pan)
        out[:, 1] += y * pan
    bow = filt(rng.standard_normal(len(t)), "bandpass", [900, 4000]) * np.exp(-t * 90)
    out += 0.25 * bow[:, None]
    env = np.clip(t / (0.05 if long else 0.018), 0, 1) * np.clip((d - t) / 0.1, 0, 1)
    env *= (0.75 + 0.25 * t / d) if long else np.exp(-t * 4.5)
    return edge(out * env[:, None]) * vel * 0.5


def bass(note, length, vel):
    t = tt(length + 0.06)
    f = hz(note)
    y = sum((1 / k ** 1.1) * np.exp(-t * (7 + 2.4 * k)) * np.sin(2 * np.pi * f * k * t) for k in range(1, 12))
    y = np.tanh(1.6 * y)  # grit: harmonics a phone can play
    return edge(np.stack([y, y], 1), 0.006, 0.04) * vel


def drum(name, d=0.45, hp=None):
    x = mix.decode_stereo(KIT / f"{name}.flac")[: int(d * R)].copy()
    if hp:
        x = filt(x, "highpass", hp)
    x = edge(x, 0.001, d * 0.5)
    return x / (np.abs(x).max() + 1e-9)


KICK = [drum("kick_stop_5"), drum("kick_stop_4")]
HAT = [drum(f"hat_closed_{n}", 0.16, 2500) for n in ("l_2", "r_2", "l_3", "r_3")]
RIM = [drum(f"snare_rim_{n}", 0.3) for n in ("l_2", "r_4")]


# ── cue A: tu tu TUU tu, 131 BPM, four notes a bar ──────────────────────────────────────
A_BEAT = 60 / 131
A_BAR = 4 * A_BEAT
A_END = W("B01.3", "but") - 0.12  # dead stop: "But watch this little town" is dry


def cue_a(inst, base, pulse_gain):
    bus = np.zeros((N, 2), np.float32)
    low = np.zeros((N, 2), np.float32)
    # the long note of each bar, in semitones over the root: a half step makes it uneasy
    longs = (3, 1, 3, 7, 3, 5)
    for bar, up in enumerate(longs):
        t0 = bar * A_BAR
        asking = bar == 3  # "How can that work?": the pulse leaves, the long note hangs
        notes = [(0.0, 0.42, 0, 0.8), (0.5, 0.42, 0, 0.68), (1.0, 2.9 if asking else 1.35, up, 1.0)]
        if not asking:
            notes.append((2.5, 0.42, 0, 0.72))
        for at, ln, semi, vel in notes:
            t = t0 + at * A_BEAT
            if t < A_END - 0.1:
                add(bus, t, inst(base + semi, ln * A_BEAT, vel))
        if not asking:
            for i, at in enumerate((0.0, 2.0)):
                if t0 + at * A_BEAT < A_END - 0.1:
                    add(low, t0 + at * A_BEAT, KICK[i % 2], pulse_gain)
    wet = room(bus + low)
    gate = np.clip((A_END - np.arange(N) / R) / 0.05, 0, 1)
    return (wet * gate[:, None]).astype(np.float32)


# ── cue B: the town, 96 BPM, stops before the totals ────────────────────────────────────
B_BEAT = 60 / 96
D65, SHORT = W("B02.4", "65"), W("B03.1", "shortcut")
# (from, to, density): the grid restarts on each downbeat; a gap between rows is a stop
PLAN = [(BS("B02.1"), W("B02.4", "your"), "walk"),
        (D65, BS("B03.1"), "full"),
        (BS("B03.1"), SHORT - 0.32, "thin"),
        (SHORT, N / R, "full")]


def cue_b(kind):
    bus = np.zeros((N, 2), np.float32)
    n_hat = 0
    for t0, t1, dens in PLAN:
        k = 0
        while (t := t0 + k * B_BEAT / 4) < min(t1 - 0.05, 52.0):
            s = k % 16
            if kind == "clock":
                if s % 2 == 0:
                    add(bus, t, HAT[n_hat % 4], db(-9 if s % 4 == 0 else -13))
                    n_hat += 1
                if dens != "thin" and s in (0, 10):
                    add(bus, t, KICK[s // 10], db(-3 if s == 0 else -8))
                if s in (4, 12):
                    add(bus, t, RIM[s // 12], db(-8))
                if dens == "full" and s in (7, 15):
                    add(bus, t, HAT[(n_hat + 1) % 4], db(-17))
                    add(bus, t, RIM[0], db(-17))
            else:
                if s % 2 == 0:
                    root = 38 if dens != "full" else 41  # D, lifting to F when something changes
                    note = root + (12 if s in (6, 14) else 0)
                    add(bus, t, bass(note, B_BEAT * 0.42, 1.0 if s % 4 == 0 else 0.6), db(-8))
                    add(bus, t, bass(note + 24, B_BEAT * 0.3, 1.0 if s % 4 == 0 else 0.6), db(-9))
                if dens != "thin":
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
        if t2 - t1 > 0.1:  # truly dead inside a stop
            wet[(time >= t1) & (time < t2 - 0.003)] = 0
    return wet.astype(np.float32)


# ── under the voice ─────────────────────────────────────────────────────────────────────
speech = voice[mask > 0.5]
VOICE_LUFS = mix.lufs(speech)
duck = mix.ramp(mask, 0.15, 0.4)


def lay(cue, under, a, b, name):
    """`under` = dB the cue sits below the voice while it speaks; 3 dB up in the gaps."""
    sel = (mask > 0.5) & (np.arange(N) >= a * R) & (np.arange(N) < b * R) & (np.abs(cue).max(1) > 1e-5)
    g = db(VOICE_LUFS - under - mix.lufs(cue[sel]))
    music = cue * g * (db(3) ** (1 - duck))[:, None]
    full = (voice + music)[int(a * R): int(b * R)]
    full = edge(full, 0.01, 0.35)
    raw, wav = OUT / f"{name}_raw.wav", OUT / f"{name}.wav"
    sf.write(raw, full, R, subtype="FLOAT")
    mix.loudnorm(raw, wav, tp=-2.0)
    m4a = OUT / f"{name}.m4a"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "192k", str(m4a)], check=True)
    hi = filt(music[sel], "highpass", 200)
    i, p = mix.true_peak(m4a)
    print(f"{name}: {b - a:.1f} s, {i} LUFS, peak {p} dB, music {VOICE_LUFS - mix.lufs(music[sel]):.1f} dB under voice, "
          f"above 200 Hz {VOICE_LUFS - mix.lufs(hi):.1f} dB under")
    raw.unlink()
    wav.unlink()


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    A_CUT = BS("B02.1") + 0.4
    lay(cue_a(pluck, 62, db(-7)), 12.0, 0.0, A_CUT, "A1_soft_synth")
    lay(cue_a(mallet, 62, db(-8)), 12.0, 0.0, A_CUT, "A2_wooden_mallet")
    lay(cue_a(strings, 50, db(-5)), 12.0, 0.0, A_CUT, "A3_low_strings")
    for kind, name in (("clock", "B1_ticking_drums"), ("pulse", "B2_low_pulse")):
        lay(cue_b(kind), 15.5, BS("B01.3") + 4.4, 51.2, name)
