"""Light soundtrack for plane-boarding: a beat from frame 0 that changes with the story, plus four
accents on what moves (random's clock stops, the bag goes up into the bin, the red wait lights come
on, "twice as fast"). Synthesis + the CC0 drum kit in assets/sfx/kit. No other sound effects.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/sound/light_mix.py [bed_db]
Writes build/remotion/music.wav, mix.wav (voice + music, -14 LUFS) and final.mp4 (captioned picture + mix).
"""
from __future__ import annotations

import json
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
VD = ROOT / "videos" / "plane-boarding"
OUT = VD / "build" / "remotion"
KIT = VD / "assets" / "sfx" / "kit"
BEATS = json.load(open(VD / "board" / "beat_timings.json"))
END = 70.0
N = int(END * R)
BED_DB = float(sys.argv[1]) if len(sys.argv) > 1 else 15.0   # music this far under the speech (LUFS)
rng = np.random.default_rng(7)


def W(beat, word, nth=0):
    b = next(x for x in BEATS if x["beat"] == beat)
    hits = [w for w in b["words"] if w[0].lower().strip(".,?!") == word]
    return hits[min(nth, len(hits) - 1)][1]


def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(int(d * R)) / R
def hz(n): return 440 * 2 ** ((n - 69) / 12)
def filt(x, kind, f, order=2): return sosfiltfilt(butter(order, f, kind, fs=R, output="sos"), x, axis=0).astype(np.float32)
def norm(y): return (y / (np.abs(y).max() + 1e-9)).astype(np.float32)
def st(y): return np.stack([y, y], 1).astype(np.float32) if y.ndim == 1 else y


def add(bus, t, x, g=1.0, pan=0.0):
    x = st(x) * g
    x = x * np.array([1 - max(pan, 0), 1 + min(pan, 0)], np.float32)
    i = int(round(t * R))
    if 0 <= i < len(bus):
        bus[i:i + len(x)] += x[: len(bus) - i]


def drum(name, d=0.45, hp=None):
    x = mix.decode_stereo(KIT / f"{name}.flac")[: int(d * R)].copy()
    if hp:
        x = filt(x, "highpass", hp)
    f = int(d * 0.5 * R)
    x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x / (np.abs(x).max() + 1e-9)


KICK = drum("kick_stop_5")
HAT = [drum(f"hat_closed_{n}", 0.16, 2500) for n in ("l_2", "r_2", "l_3", "r_3")]
RIM = [drum(f"snare_rim_{n}", 0.3) for n in ("l_2", "r_4")]


def low(note, d):
    t = tt(d)
    f = hz(note)
    y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1.0), (2, 0.55), (3, 0.28), (4, 0.14)))
    return norm(np.tanh(1.4 * y) * np.exp(-t * 1.6) * np.clip((d - t) / 0.05, 0, 1))


def line(note, d, frm=None):
    t = tt(d)
    f = hz(note) * (1 if frm is None else (hz(frm) / hz(note)) ** np.exp(-t * 22))
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / R
    return norm((np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-t * 3.2) * np.clip((d - t) / 0.08, 0, 1))


def rise(d, note):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(hz(note) * 2 ** (t / d)) / R
    return norm(filt(sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2, "lowpass", 2500))


# ── accents ────────────────────────────────────────────────────────────────────────────
def clock_stop():
    """A mechanical clunk and a bright bell: the race clock stops."""
    t = tt(1.6)
    clunk = filt(rng.standard_normal(len(t)), "bandpass", [300, 1800]) * np.exp(-t * 60)
    bell = sum(a * np.sin(2 * np.pi * hz(84) * k * t) * np.exp(-t * (2.5 + k)) for k, a in ((1, 1), (2.76, 0.4), (5.4, 0.15)))
    return norm(0.9 * clunk + 0.7 * bell)


def bag_up(d):
    """Air rising with the bag, ending in a soft padded thud as it lands in the bin."""
    t = tt(d + 0.5)
    sweep = filt(rng.standard_normal(len(t)), "bandpass", [500, 3000]) * np.clip(t / d, 0, 1) ** 2 * (t < d)
    th = tt(0.5)
    thud = np.sin(2 * np.pi * (70 + 90 * np.exp(-th * 30)) * th) * np.exp(-th * 14)
    y = 0.35 * sweep
    y[int(d * R):] += thud[: len(y) - int(d * R)]
    return norm(y)


def wait_tone():
    """Two low muted pulses: the red wait lights come on."""
    y = np.zeros(int(1.0 * R), np.float32)
    for i, n in enumerate((43, 41)):
        t = tt(0.45)
        p = sum(a * np.sin(2 * np.pi * hz(n) * k * t) for k, a in ((1, 1), (2, 0.5), (3, 0.2))) * np.exp(-t * 7) * np.clip(t / 0.01, 0, 1)
        y[int(i * 0.28 * R):int(i * 0.28 * R) + len(t)] += p
    return norm(filt(y, "lowpass", 900))


def big_hit():
    """The payoff: kick, a low note and a bright chord at once."""
    t = tt(2.2)
    chord = sum(np.sin(2 * np.pi * hz(n) * t) * np.exp(-t * 1.8) for n in (74, 78, 81, 86))
    y = 0.5 * chord + 1.2 * low(38, 2.2) + np.pad(KICK[:, 0], (0, len(t)))[: len(t)] * 1.4
    return norm(y)


# ── the beat ───────────────────────────────────────────────────────────────────────────
BPM = 104
STEP = 60 / BPM / 4
STYLES = {  # kick steps, rim steps, hat every n steps (0 none), bass (step, semis, length in steps)
    "full": ((0, 6, 8), (4, 12), 2, ((0, 0, 5), (6, 0, 2), (8, 3, 4), (14, -2, 2))),
    "drive": ((0, 4, 8, 12), (4, 12), 1, ((0, 0, 3), (3, 0, 3), (6, 12, 2), (8, 0, 3), (11, 3, 3), (14, 5, 2))),
    "heavy": ((0, 3, 8), (12,), 2, ((0, 0, 8), (8, 1, 4), (12, 0, 4))),
    "walk": ((0, 10), (12,), 2, ((0, 0, 7), (10, 7, 5))),
    "thin": ((0,), (), 4, ((0, 0, 14),)),
}
B = lambda b: next(x for x in BEATS if x["beat"] == b)["start"]
BLOCKS = [  # (from, to, style, root MIDI, line notes (step in 2 bars, semitones))
    (0.0, W("B01.2", "but") - 0.05, "full", 40, ((6, 0), (10, 3), (22, 1), (26, 7))),          # frame 0: the sensible plan
    (W("B01.2", "but") + 0.25, 9.3, "thin", 40, ((14, 7),)),                                      # "But…" the question hangs
    (9.3, 17.3, "drive", 43, ((6, 0), (14, 4), (22, 7), (30, 12))),                               # the race runs
    (17.6, B("B04.1"), "heavy", 38, ((12, 6), (28, 8))),                                          # why: one aisle, the jam
    (B("B04.1"), B("B05.1"), "walk", 43, ((6, 0), (14, 3), (22, 7), (30, 10))),                   # random keeps moving
    (B("B05.1"), B("B05.3") - 1.3, "drive", 45, ((6, 4), (14, 7), (22, 12), (30, 16))),           # windows first
    (B("B05.3") - 1.3 + 1.3, W("B05.3", "twice") - 0.05, "thin", 45, ()),                          # hold for the result
    (W("B05.3", "twice") + 1.0, B("B06.1"), "walk", 45, ((14, 7),)),
    (B("B06.1"), W("B06.2", "it's", 1) - 0.05, "walk", 40, ((6, 0), (22, 3))),                    # why airlines don't
    (W("B06.2", "it's", 1) + 0.55, END, "full", 40, ((6, 0), (10, 3), (22, 1), (26, 7))),          # back to frame 0 (loop)
]


def music():
    bus = np.zeros((N + 2 * R, 2), np.float32)
    for t0, t1, style, root, tune in BLOCKS:
        kicks, rims, every, bassline = STYLES[style]
        part = np.zeros_like(bus)
        k = 0
        while (t := t0 + k * STEP) < t1 - 0.04:
            s = k % 16
            if s in kicks:
                add(part, t, KICK, db(-3 if s == 0 else -7))
            if s in rims:
                add(part, t, RIM[s // 12], db(-6))
            if every and k % every == 0:
                add(part, t, HAT[k % 4], db(-8 if s % 4 == 2 else -13), pan=0.25 if k % 8 < 4 else -0.25)
            for at, semi, ln in bassline:
                if s == at:
                    add(part, t, low(root + semi, ln * STEP), db(-6))
            if style != "thin" and s in (2, 10):
                for iv in (0, 7, 15):
                    add(part, t, line(root + 24 + iv, 1.6 * STEP), db(-21))
            for at, semi in tune:
                if k % 32 == at:
                    add(part, t, line(root + 36 + semi, 3.5 * STEP, root + 34 + semi), db(-10), pan=0.2)
            if style != "thin" and t1 < END and t1 - 3 * STEP - 0.04 <= t:   # a three-hit pickup into the change
                add(part, t, RIM[k % 2], db(-13 + 3 * (3 - (t1 - t) / STEP)))
            k += 1
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        tail = len(bus) - z if t1 >= END else 0
        gate[a:z + tail] = 1
        if not tail:
            f = int(0.03 * R)
            gate[z - f:z] = np.linspace(1, 0, f)
        bus += part * gate[:, None]
    # rises into the big changes
    for hit, note in ((9.3, 52), (B("B05.1"), 55)):
        add(bus, hit - 1.2, rise(1.0, note), db(-10))
    # wet room, last bar wraps onto frame 0 (the loop)
    ir = rng.standard_normal((int(0.7 * R), 2)) * np.exp(-6.9 * tt(0.7) / 0.7)[:, None]
    ir = filt(ir, "lowpass", 4500); ir[: int(0.012 * R)] = 0; ir /= np.sqrt((ir ** 2).sum(0))
    wet = bus + 0.12 * np.stack([fftconvolve(bus[:, c], ir[:, c])[: len(bus)] for c in range(2)], 1)
    out = wet[:N].copy()
    out[: len(wet) - N] += wet[N:]
    return out.astype(np.float32)


def accents():
    bus = np.zeros((N, 2), np.float32)
    add(bus, W("B02.1", "finished") - 0.02, clock_stop(), db(-4), pan=0.3)                    # RANDOM 4:44
    add(bus, 17.18, clock_stop(), db(-12), pan=-0.3)                                          # BACK TO FRONT 6:54, softer
    add(bus, 20.3, bag_up(1.1), db(-6))                                                        # the bag goes up
    add(bus, 21.45, wait_tone(), db(-5))                                                       # red wait lights
    add(bus, W("B05.3", "twice") - 0.02, big_hit(), db(-2))                                    # twice as fast
    return bus


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    voice = mix.decode_stereo(VD / "remotion-test" / "public" / "voice.wav")[:N]
    voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))
    m = music()
    mask = mix.ramp(mix.speech_mask(BEATS, N)[0], 0.15, 0.5)            # dip the beat a little more under words
    m *= (1 - 0.35 * mask)[:, None]
    lv, lm = mix.lufs(voice), mix.lufs(m)
    m *= db(lv - BED_DB - lm)
    m += accents() * db(lv - BED_DB - lm + 6)       # accents ride 6 dB above the bed
    sf.write(OUT / "music.wav", m, R)
    raw = OUT / "mix_raw.wav"
    sf.write(raw, voice + m, R)
    mix.loudnorm(raw, OUT / "mix.wav")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(OUT / "captioned.mp4"), "-i", str(OUT / "mix.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-shortest",
                    str(OUT / "final.mp4")], check=True)
    print("voice", round(lv, 1), "LUFS; music bed", BED_DB, "dB under;", OUT / "final.mp4", mix.true_peak(OUT / "mix.wav"))
