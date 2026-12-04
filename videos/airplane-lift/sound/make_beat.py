"""Sound for airplane-lift, "Air on the wing" (sound_bible.md).

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/airplane-lift/sound/make_beat.py [final]
    ./vid mix airplane-lift final

Writes build/beat/beat_stem_<profile>.wav (the 140 BPM half-time beat, re-anchored on the reveals),
subject_stem_<profile>.wav (wind, aircraft, paper, water, whooshes), whump.wav (the signature hit),
sound/music_automation_beat.toml and sound/sfx_air.toml. Stops and tape-stops are rendered here.
Every bus is circular: what rings past the last frame wraps onto frame 0.
Word times come from the render's beat logs; picture offsets are the scene files' (seconds into a beat).
"""

from __future__ import annotations

import json
import sys
import tomllib
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, filtfilt, iirnotch, sosfiltfilt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from kit import mix  # noqa: E402

R = mix.RATE
VD = ROOT / "videos" / "airplane-lift"
SFX = VD / "assets" / "sfx"
PROFILE = sys.argv[1] if len(sys.argv) > 1 else "final"
OUT = VD / "build" / "beat"

# ── time ────────────────────────────────────────────────────────────────────────────────────────
beats, _ = mix.timeline(VD, PROFILE)
BS = {b["beat"]: b["start"] for b in beats}
voice = mix.decode_stereo(VD / "build" / PROFILE / "stitched.mp4")
N = len(voice)
TOTAL = N / R
mask, _spans = mix.speech_mask(beats, N)


def W(beat, word, edge="start"):
    b = next(x for x in beats if x["beat"] == beat)
    w = next(x for x in b["words"] if mix._norm(x[0]) == word)
    return w[2] if edge == "end" else w[1]


def at(beat, off=0.0):
    return BS[beat] + off


# the reveals, on the picture event or the word it was drawn on
D1 = at("B01.1", 3.433)     # the cross lands ("wrong"), frame 103
D2 = at("B02.2", 2.21)      # the cross slams ("happen")
D_AIR = at("B02.3", 0.67)   # smoke bursts out ("actually")
D_PAST = at("B02.4", 3.6)   # gold crosses the line ("past")
D3 = at("B03.1", 3.46)      # the wing pitches ("tilt")
D_BEND = at("B03.2", 4.57)  # both dyes bend down ("bend")
D4 = W("B03.4", "up") + 0.01
D_CUBE = at("B03.6", 3.13)  # the first ton ("three")
D5 = W("B04.3", "up") - 0.01
D_LAST = at("B04.4", 2.35)  # the arrows punch in ("tilted")
FREEZE = at("B02.2", 1.01)  # "Except": everything freezes

S1 = (W("B01.1", "fly", "end") + 0.06, D1)
S2 = (FREEZE + 0.40, D2)
S3 = (W("B03.1", "up", "end") + 0.02, D3)
S4 = (W("B03.4", "down", "end"), D4 - 0.59)   # then a reverse swell up to the drop
S5 = (W("B04.3", "downward", "end") + 0.02, D5 - 0.66)
STOPS = [S1, S2, S3, S4, S5]


# ── helpers ─────────────────────────────────────────────────────────────────────────────────────
def db(x):
    return 10 ** (x / 20)


def sos(kind, f, order=4):
    return butter(order, f, kind, fs=R, output="sos")


def filt(x, lp=None, hp=None):
    if hp:
        x = sosfiltfilt(sos("high", hp), x, axis=0)
    if lp:
        x = sosfiltfilt(sos("low", lp), x, axis=0)
    return x.astype(np.float32)


def circ(fn, x, pad=2.0):
    """Apply a filter to a circular bus: padded with its own other end."""
    k = int(pad * R)
    return fn(np.concatenate([x[-k:], x, x[:k]]))[k:k + len(x)].astype(np.float32)


def speed(x, rate):
    i = np.arange(0, len(x) - 1, rate)
    return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)


def bend(x, rates):
    """Varispeed along [(seconds of output, rate), ...]."""
    n = int(len(x) / min(r for _, r in rates))
    r = np.interp(np.arange(n) / R, [t for t, _ in rates], [v for _, v in rates])
    pos = np.cumsum(r) - r[0]
    pos = pos[pos < len(x) - 1]
    return np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)


def fades(x, fi=0.01, fo=0.03):
    x = x.copy()
    a, b = min(int(fi * R), len(x)), min(int(fo * R), len(x))
    if a:
        x[:a] *= (np.linspace(0, 1, a) ** 1.5)[:, None]
    if b:
        x[-b:] *= (np.linspace(1, 0, b) ** 1.5)[:, None]
    return x


def load(path, a=0.0, d=None, fi=0.0, fo=0.03, lp=None, hp=None, rate=1.0, rev=False, norm=True):
    x = mix.decode_stereo(SFX / path)
    x = x[int(a * R): int((a + d) * R) if d else None].copy()
    if rate != 1.0:
        x = speed(x, rate)
    if rev:
        x = x[::-1].copy()
    if lp or hp:
        x = filt(x, lp, hp)
    x = fades(x, fi, fo)
    return x / (np.abs(x).max() + 1e-9) if norm else x


def add(bus, t, x, gain=1.0):
    i = (np.arange(len(x)) + int(round(t * R))) % N
    np.add.at(bus, i, (x * gain).astype(np.float32))


def curve(keys):
    return np.interp(np.arange(N) / R, [k[0] for k in keys], [k[1] for k in keys])


def gate():
    """0 inside the stops. The fade out ends where a stop begins; sound returns on the drop."""
    g = np.ones(N, np.float32)
    f = int(0.03 * R)
    for t0, t1 in STOPS:
        a, b = int(t0 * R), int((t1 - 0.002) * R)
        g[a - f:a] *= np.linspace(1, 0, f)
        g[a:b] = 0
    return g[:, None]


def tape_stop(x):
    """The bus winds down from FREEZE to the start of stop 2 (rate 1 -> 0.05)."""
    a, b = int(FREEZE * R), int(S2[0] * R)
    r = np.linspace(1.0, 0.05, b - a)
    pos = a + np.cumsum(r) - r[0]
    x = x.copy()
    src = x[a:b + 2].copy()
    for c in range(2):
        x[a:b, c] = np.interp(pos - a, np.arange(len(src)), src[:, c])
    x[a:b] *= (np.linspace(1, 0.35, b - a))[:, None]
    return x


def band_gain(x, lo, hi, g):
    """Gain `g` (scalar or per-sample linear) on one band, zero phase, circular."""
    band = circ(lambda y: sosfiltfilt(sos("bandpass", [lo, hi], 2), y, axis=0), x)
    g = np.asarray(g, np.float32)
    return x + band * (g[:, None] - 1 if g.ndim else g - 1)


# ── the beat ────────────────────────────────────────────────────────────────────────────────────
BPM = 140.0
B = 60.0 / BPM

sub = load("cinematic/sub_drum_bass_hit.mp3", 0, 0.34, fo=0.15)
KICK = []
for name in ("kick_stop_5", "kick_reso_5", "kick_stop_4"):
    k = load(f"beat/acoustic_kit/{name}.flac", 0, 0.42, fo=0.18)
    k[: len(sub)] += 0.35 * sub[: len(k)]
    KICK.append(k / np.abs(k).max())
SNARE = [load(f"beat/acoustic_kit/snare_center_{h}_3.flac", 0, 0.45, fo=0.22) for h in "lr"]
RIM = [load(f"beat/acoustic_kit/snare_rim_{n}.flac", 0, 0.3, fo=0.15) for n in ("l_2", "r_4")]
TKD = load("beat/taiko_dry.mp3", 0, 0.5, fo=0.2)
TKH = load("beat/taiko_hand.mp3", 0.045, 0.6, fo=0.3)
HAT = [load(f"beat/acoustic_kit/hat_closed_{n}.flac", 0, 0.16, fo=0.1, hp=2500) for n in ("l_2", "r_2", "l_3", "r_3")]
OPEN = [load(f"beat/acoustic_kit/hat_open_{n}.flac", 0, 0.55, fo=0.35, hp=2500) for n in ("l_2", "r_2")]
CYM = mix.decode_stereo(SFX / "cinematic" / "cymbal_crash_pd.ogg")

drums = np.zeros((N, 2), np.float32)
rr = {}


def hit(t, v, g=0.0, rate=1.0):
    gains = {"K": -2.5, "S": 1.5, "R": -2.5, "TD": -2.0, "TH": 1.0, "H": -4.5, "O": -8.0}
    pool = {"K": KICK, "S": SNARE, "R": RIM, "TD": [TKD], "TH": [TKH], "H": HAT, "O": OPEN}[v]
    i = rr.get(v, 0)
    rr[v] = i + 1
    x = pool[i % len(pool)]
    if rate != 1.0:
        x = speed(x, rate)
    add(drums, t, x, db(gains[v] + g))


# 16 steps a bar: {voice: {step: dB}}
Q = {0: 0.0, 4: -3.0, 8: -1.0, 12: -3.0}                       # quarter-note rim
E = {s: (Q[s] if s % 4 == 0 else -8.0) for s in range(0, 16, 2)}  # 8ths, off-beats ghosted
H8 = {s: (0.0 if s % 4 == 0 else -4.0) for s in range(0, 16, 2)}   # 8th hats: the pulse a phone plays
H4 = {s: -1.0 for s in range(0, 16, 4)}
P = {
    "intro": {"K": {0: 0, 2: -5, 8: -2, 10: -7}, "S": {8: -3}, "R": E, "H": H8},
    "half": {"K": {0: 0, 7: -7, 10: -4}, "S": {8: 0}, "R": Q, "H": H8, "TH": {4: -7, 14: -6}},
    "full": {"K": {0: 0, 6: -4, 10: -2}, "S": {4: 0, 12: -1}, "R": E, "H": H8, "O": {14: 0}, "TH": {10: -6, 14: -3}},
    "light": {"K": {0: -2, 10: -7}, "S": {8: -4}, "R": {4: -1, 12: -2}, "H": H8},
    "heart": {"K": {0: 0, 2: -5, 8: -2, 10: -7}, "H": H4},
    "rim": {"R": Q, "H": H4},
    "tk4": {"TD": {0: -3, 8: -3}, "TH": {4: -4, 12: -4}},
    "tk8": {"TD": {0: -2, 4: -2, 8: -1, 12: -1}, "TH": {2: -5, 6: -4, 10: -3, 14: -2}, "H": H4},
}


def block(anchor, end, names, level=0.0, b=B, start=None):
    k = 0
    while anchor + k * 4 * b < end - 1e-3:
        for name in names:
            for v, steps in P[name].items():
                for s, g in steps.items():
                    t = anchor + k * 4 * b + s * b / 4
                    if t >= end - 0.02 or (start is not None and t < start - 1e-3):
                        continue
                    hit(t, v, g + level)
        k += 1


def accent(t, g=0.0, rate=1.0):
    """A soft drop: kick and low hand drum together."""
    hit(t, "K", g)
    hit(t, "TD", g - 1, 0.8 * rate)


BAR = 4 * B
# S01
block(0.0, S1[0], ["intro"])
for i, t in enumerate(np.arange(at("B01.1", 1.14), at("B01.1", 2.2), B / 4)):   # the dot runs
    hit(t, "R", -9 + 1.0 * i)
block(D1, D1 + BAR, ["full"], 0.5)
block(D1, at("B02.2"), ["half"], -1.0, start=D1 + BAR)
hit(at("B02.1", 3.48), "R", -6)
hit(at("B02.1", 3.58), "R", -8)                      # the dots part
hit(at("B02.1", 5.70), "TH", -3, 0.8)                # the finish line lands
hit(at("B02.1", 6.96), "R", -6)                      # the dots reach it
block(at("B02.2"), S2[0], ["rim"], -4.0)
hit(at("B02.2", 0.16), "TD", -4)
hit(at("B02.2", 0.52), "TH", -5)
accent(D2, 0.0)
block(D2, BS["B01.2"], ["heart"], -3.0, start=D2 + 0.3)
fly_end = at("B01.2", 3.25)
block(BS["B01.2"], fly_end, ["light"], -3.0)
block(BS["B01.2"], at("B01.2", 3.95), ["rim"], -4.0, start=fly_end)             # the gap before "jets"
block(at("B01.2", 3.91), BS["B02.3"] - 0.1, ["light"], -3.0)
# S02
accent(D_AIR, 0.0)
block(D_AIR, at("B02.4", 1.57), ["half"], -2.0, start=D_AIR + 0.1)
block(at("B02.4", 1.57), at("B02.4", 2.62), ["rim", "tk8"], -3.0)
block(D_PAST, D_PAST + BAR, ["full"], 0.5)
block(D_PAST, S3[0], ["half"], -2.0, start=D_PAST + BAR)
hit(at("B02.4", 6.1), "TD", -2, 0.62)                # cyan arrives, late and dull
# S03
accent(D3, 1.0)
block(D3, at("B03.2", 0.75), ["half"], -1.0, start=D3 + 0.1)
block(at("B03.2", 0.75), at("B03.2", 3.19), ["light", "tk4"], -2.0)
block(at("B03.2", 3.19), D_BEND, ["light", "tk8"], -1.0)
block(D_BEND, BS["B03.3"], ["full"], -0.5)
block(BS["B03.3"], BS["B03.4"], ["light"], -3.0)
block(BS["B03.4"], at("B03.4", 1.3), ["half"], -1.0)
block(at("B03.4", 1.3), S4[0], ["rim"], -3.0)
for off, v, g, rate in ((1.36, "TD", 1, 1.15), (1.68, "TH", 1, 0.9), (2.0, "K", 0, 1.0)):   # three arrows down
    hit(at("B03.4", off), v, g, rate)
accent(D4, 1.5)
block(D4, D4 + BAR, ["full"], 1.5)
block(D4, D_CUBE - 0.35, ["half"], -1.0, start=D4 + BAR)
for off, v, g, rate in ((5.6, "TH", -3, 0.75), (5.9, "TD", -3, 0.9), (6.2, "TH", -3, 1.1)):  # pressure pushes up
    hit(at("B03.5", off), v, g, rate)
for i, off in enumerate((3.13, 3.74, 4.15, 5.45, 5.85, 6.25)):                  # tons of air: one drum
    v = ("TD", "TH")[i % 2]
    hit(at("B03.6", off), v, (1.0, 0.0, 0.0, -2.0, -4.0, -6.0)[i], 0.75)
    if i < 3:
        hit(at("B03.6", off), "K", -1 if i else 1)
block(D_CUBE, BS["B04.1"], ["half"], -3.0, start=D_CUBE + 0.3)
# S04
block(BS["B04.1"], at("B04.1", 2.73), ["half"], -3.0)
block(at("B04.1", 2.73), at("B04.1", 3.5), ["rim"], -2.0)
hit(at("B04.1", 3.55), "R", 2)                       # the small cross
block(at("B04.1", 3.55), at("B04.2", 3.05), ["half"], -2.5, start=at("B04.1", 3.9))
block(at("B04.2", 3.05), at("B04.2", 4.4), ["tk4", "rim"], -3.0)
block(at("B04.2", 4.4), BS["B04.3"], ["tk8"], -3.0)
block(BS["B04.3"], at("B04.3", 2.3), ["half"], -1.5)
block(at("B04.3", 2.3), S5[0], ["rim"], -3.0)
for off, v, g, rate in ((2.38, "TD", 1, 1.15), (2.65, "TH", 1, 0.9), (2.92, "K", 0, 1.0)):   # the same three
    hit(at("B04.3", off), v, g, rate)
accent(D5, 1.0)
heart_at = at("B04.4", 1.15)
block(D5, heart_at, ["full"], 1.0)
block(heart_at, D_LAST, ["heart"], -1.0)
# the last block is anchored back from the seam: six beats, then frame 0
b_end = (TOTAL - D_LAST) / 6
block(TOTAL - 2 * 4 * b_end, TOTAL, ["intro"], -0.5, b=b_end, start=D_LAST)
hit(D_LAST, "TD", -1, 0.8)
for off, v, g, rate in ((2.35, "TD", -4, 1.15), (2.60, "TH", -4, 0.9), (2.85, "K", -4, 1.0)):
    if off > 2.35:
        hit(at("B04.4", off), v, g, rate)


def rev_cym(t_end, dur, g):
    y = CYM[: int(dur * R)][::-1].copy()
    y = filt(y, lp=3000, hp=150)
    y *= (np.linspace(0, 1, len(y)) ** 1.6)[:, None]
    y = fades(y, 0.02, 0.004)
    add(drums, t_end - len(y) / R, y / np.abs(y).max(), db(g))


rev_cym(D4, D4 - S4[1], -9)
rev_cym(D5, D5 - S5[1], -9)
rev_cym(D_CUBE, 0.35, -12)

# low-pass: the question, the pressure turn, the roll
lp = curve([(0, 20000), (at("B03.1", 0.3), 20000), (at("B03.1", 1.85), 1100), (S3[0] + 0.05, 1100), (S3[0] + 0.1, 20000),
            (at("B03.5", 3.4), 20000), (at("B03.5", 3.9), 1500), (at("B03.5", 4.6), 1500), (at("B03.5", 6.0), 20000),
            (at("B04.2", 0.25), 20000), (at("B04.2", 0.7), 2400), (at("B04.2", 1.7), 2400), (at("B04.2", 2.3), 20000),
            (TOTAL, 20000)])
k = int(2 * R)
drums = mix._lowpass(np.concatenate([drums[-k:], drums]), np.concatenate([lp[-k:], lp]))[k:]
# phone EQ: less sub, more body, the voice band carved
drums = drums + circ(lambda y: sosfiltfilt(sos("low", 70, 2), y, axis=0), drums) * (db(-6) - 1)
drums = band_gain(drums, 90, 220, db(1))
drums = band_gain(drums, 250, 1200, db(2))
drums = circ(lambda y: sosfiltfilt(sos("high", 35, 2), y, axis=0), drums)
drums = tape_stop(drums) * gate()
drums *= 0.5 / np.abs(drums).max()

# ── the subject stem ────────────────────────────────────────────────────────────────────────────
sp = mask > 0
v_rms200 = float(np.sqrt(np.mean(circ(lambda y: sosfiltfilt(sos("high", 200), y, axis=0), voice)[sp] ** 2)))


def loud(x):
    """RMS of the loudest 400 ms above 200 Hz."""
    y = filt(np.concatenate([x, np.zeros((R // 2, 2), np.float32)]), hp=200)
    e = np.convolve((y ** 2).mean(1), np.ones(int(0.4 * R)) / int(0.4 * R), "valid")
    return float(np.sqrt(e.max()) + 1e-9)


subj = np.zeros((N, 2), np.float32)
CUES = []


def fx(t, x, level, name, align="start"):
    """`level`: the sample's loudest 400 ms above 200 Hz, in dB against the voice's speech RMS."""
    if align == "peak":
        e = np.convolve((x ** 2).mean(1), np.ones(int(0.1 * R)) / int(0.1 * R), "same")
        t -= np.argmax(e) / R
    add(subj, t, x, v_rms200 * db(level) / loud(x))
    CUES.append((round(float(t), 3), name, level))


def texture(length, order, flip):
    """A seamless circular wind bed of `length` samples from the calm parts of the recording."""
    raw = mix.decode_stereo(SFX / "air" / "wind_ambience.mp3")
    parts = []
    for a, b in ((2.0, 6.8), (34.6, 41.2), (43.0, 49.0)):
        y = filt(raw[int(a * R): int(b * R)], hp=190)
        for hz, q in ((253, 7.0), (557, 8.0), (1107, 10.0)):                # the recording's whistle lines
            num, den = iirnotch(hz, q, fs=R)
            y = (0.45 * y + 0.55 * filtfilt(num, den, y, axis=0)).astype(np.float32)
        y /= np.sqrt(np.mean(y ** 2))
        parts.append(y[::-1].copy() if flip else y)
    xf = int(1.2 * R)
    up = np.sin(np.linspace(0, np.pi / 2, xf))[:, None].astype(np.float32)
    out = parts[order[0]].copy()
    i = 1
    while len(out) < length + xf:
        y = parts[order[i % 3]]
        out[-xf:] = out[-xf:] * up[::-1] + y[:xf] * up
        out = np.concatenate([out, y[xf:]])
        i += 1
    tail = out[length: length + xf].copy()
    out = out[:length].copy()
    out[:xf] = out[:xf] * up + tail * up[::-1]
    return out


def read_circ(tex, rate):
    """Read a circular texture along a per-sample rate; ends where it began."""
    pos = (np.cumsum(rate) - rate[0]) % len(tex)
    idx = np.arange(len(tex) + 1)
    return np.stack([np.interp(pos, idx, np.append(tex[:, c], tex[0, c])) for c in range(2)], 1).astype(np.float32)


rate = curve([(0, 1), (FREEZE, 1), (S2[0], 0.05), (D2 - 0.003, 0.05), (D2, 1),
              (at("B03.1", 1.82), 1), (at("B03.1", 2.3), 0.85), (S3[0], 0.85), (D3 - 0.003, 0.85), (D3, 1.12),
              (D3 + 1.0, 1.04), (D3 + 1.7, 1),
              (at("B03.5", 0.6), 1), (at("B03.5", 1.7), 1.25), (at("B03.5", 3.2), 1.25), (at("B03.5", 3.8), 1),
              (at("B04.2", 0.3), 1), (at("B04.2", 1.0), 0.88), (at("B04.2", 1.7), 1),
              (at("B04.2", 3.05), 1), (at("B04.2", 4.45), 1.15), (at("B04.3"), 1), (TOTAL, 1)])
length = int(round(float(rate.sum())))
bed = (read_circ(texture(length, (0, 1, 2), False), rate) + read_circ(texture(length, (2, 0, 1), True), rate)) / np.sqrt(2)
bright = circ(lambda y: sosfiltfilt(sos("high", 520, 2), y, axis=0), bed)

OFF = -80.0
b0 = BS
tunnel_keys = [
    (0, 0), (1.0, 0), (S1[0], 0.5), (D1, 2), (D1 + 0.45, 1), (at("B02.1", 0.05), 3.5), (at("B02.1", 0.7), 0),
    (at("B02.1", 1.98), 0), (at("B02.1", 2.55), -2), (FREEZE, -2), (D2 - 0.003, -2), (D2, 1.5), (D2 + 0.3, 3), (b0["B01.2"] - 0.11, 1),
    (b0["B01.2"] + 0.06, OFF), (D_AIR - 0.01, OFF), (D_AIR, -5), (at("B02.3", 1.8), 1.5), (at("B02.4"), 0),
    (at("B02.4", 1.25), -1), (at("B02.4", 1.9), -2), (D_PAST, 3), (D_PAST + 0.7, 0), (b0["B03.1"], -1),
    (at("B03.1", 1.2), -3), (D3 - 0.003, -3), (D3, 1), (D3 + 1.0, 0.5), (at("B03.2", 0.75), -0.5), (at("B03.2", 1.2), 1.5),
    (at("B03.2", 1.8), -0.5), (at("B03.2", 3.19), -0.5), (at("B03.2", 3.7), 1.5), (at("B03.2", 4.3), 0), (D_BEND, 1.5),
    (at("B03.2", 6.7), 0.5), (at("B03.2", 7.03), 3.5), (b0["B03.3"] - 0.11, 0), (b0["B03.3"] + 0.09, OFF),
    (b0["B03.4"] - 0.11, OFF), (b0["B03.4"] + 0.09, -1), (at("B03.4", 0.55), 2), (at("B03.4", 1.0), 0),
    (D4 - 0.6, 0), (D4, 3.5), (D4 + 0.6, 2), (at("B03.5", 0.6), 0), (at("B03.5", 1.7), 2), (at("B03.5", 3.2), 1),
    (at("B03.5", 3.7), -2.5), (b0["B03.6"] - 0.11, -2), (b0["B03.6"] + 0.09, OFF), (b0["B04.1"] - 0.11, OFF),
    (b0["B04.1"] + 0.09, -1), (at("B04.1", 2.16), -1), (at("B04.1", 3.0), 2), (at("B04.1", 3.9), 0),
    (at("B04.2", 0.3), -2.5), (at("B04.2", 0.9), -2), (at("B04.2", 1.8), 0), (at("B04.2", 3.05), -1),
    (at("B04.2", 4.45), 3), (at("B04.3"), 0), (D5 - 0.67, 0), (D5, 2.5), (D5 + 0.9, 0), (D_LAST, -1),
    (at("B04.4", 4.25), 0.5), (at("B04.4", 4.45), 2.5), (TOTAL, 0)]
hi_keys = [(0, -5), (D1 - 0.003, -5), (D1, -2), (at("B02.1", 0.7), -5), (D_AIR - 0.01, -5), (D_AIR, 2),
           (at("B02.3", 2.4), -5), (at("B02.4", 1.9), -6), (D_PAST, 3), (D_PAST + 0.8, -5), (D3 - 0.003, -5),
           (D3, 2), (D3 + 1.4, -5), (at("B03.2", 6.5), -4), (at("B03.2", 7.0), 1), (b0["B03.3"], -5),
           (D4 - 0.003, -5), (D4, 2), (D4 + 0.9, -4), (at("B03.5", 0.6), -5), (at("B03.5", 1.7), 3),
           (at("B03.5", 3.1), 2), (at("B03.5", 3.9), -8), (b0["B04.1"], -5), (at("B04.1", 3.0), 0),
           (at("B04.1", 3.9), -5), (at("B04.2", 3.05), -5), (at("B04.2", 4.45), 2), (at("B04.3", 0.3), -5),
           (D5 - 0.003, -5), (D5, 1), (D5 + 1.0, -5), (at("B04.4", 4.4), -2), (TOTAL, -5)]
tunnel_keys = [(t, v if v == OFF else 1.25 * v) for t, v in tunnel_keys]
tun_env = db(curve(tunnel_keys))
tun_env[curve(tunnel_keys) < -60] = 0
rush_raw = load("subject/fan_starting.mp3", 3.0, 4.0, hp=900, fo=0.0, norm=False)
xf = int(0.5 * R)
ramp_ = np.linspace(0, 1, xf)[:, None].astype(np.float32)
rush_raw[:xf] = rush_raw[:xf] * ramp_ + rush_raw[-xf:] * (1 - ramp_)
rush_raw = rush_raw[:-xf]
rush = np.concatenate([rush_raw] * (N // len(rush_raw) + 1))[:N]
rush /= np.sqrt(np.mean(rush ** 2))
rush *= np.sqrt(np.mean(bed ** 2)) * db(-10)
air = bed + bright * (db(8) - 1)
tunnel = (air + rush * db(curve(hi_keys))[:, None]) * tun_env[:, None]

sky_keys = [(0, OFF), (b0["B01.2"] - 0.11, OFF), (b0["B01.2"] + 0.07, 0), (b0["B02.3"] - 0.11, 0), (b0["B02.3"] + 0.07, OFF),
            (b0["B03.6"] - 0.11, OFF), (b0["B03.6"] + 0.09, 0), (at("B03.6", 1.6), 0), (at("B03.6", 2.2), 2.5),
            (at("B03.6", 3.1), 0), (b0["B04.1"] - 0.11, 0), (b0["B04.1"] + 0.09, OFF), (TOTAL, OFF)]
sky_env = db(curve(sky_keys))
sky_env[curve(sky_keys) < -60] = 0
sky = circ(lambda y: sosfiltfilt(sos("high", 400, 2), y, axis=0), air + 0.6 * rush) * sky_env[:, None]


def level_to(x, env, target):
    """Scale a bed so its RMS above 200 Hz, where it plays at 0 dB, is `target` dB against the voice."""
    y = circ(lambda z: sosfiltfilt(sos("high", 200), z, axis=0), x)
    m = env > 0.5
    return x * (v_rms200 * db(target) / np.sqrt(np.mean((y[m] / env[m][:, None]) ** 2)))


AIR_LEVEL, SKY_LEVEL = -19.5, -23.0   # v4: down with the beat, so the beat stays in front
subj += level_to(tunnel, tun_env, AIR_LEVEL)
subj += level_to(sky, sky_env, SKY_LEVEL)

# whips: the same sound on all six cuts
whip = load("cinematic/whoosh_deep_air.mp3", 0.12, 0.85, fi=0.05, fo=0.35)
for beat in ("B01.2", "B02.3", "B03.3", "B03.4", "B03.6", "B04.1"):
    fx(BS[beat], whip, -9, f"whip {beat}", "peak")
fx(at("B02.1", 0.1), load("cinematic/swoosh_cine_wind.mp3"), -13, "pieces blow away", "peak")
# paper plane: the same flutter both times
flutter = load("subject/paper_wind.mp3", 0.1, 3.4, fi=0.3, fo=0.7, hp=600)
rustle = load("cinematic/paper_quick_move.mp3", hp=700)
fx(at("B01.2", 0.30), bend(flutter, [(0, 1.0), (1.7, 1.0), (2.2, 1.18), (3.4, 1.05)]), -10, "paper flutter (sky)")
fx(at("B01.2", 0.55), rustle, -13, "paper arrives", "peak")
fx(at("B01.2", 2.25), speed(rustle, 1.15), -14, "paper climbs", "peak")
fx(at("B01.2", 3.2), rustle, -12, "paper leaves", "peak")
fx(at("B04.1", 0.12), fades(flutter[: int(1.9 * R)], 0.3, 0.6), -10, "paper flutter (tunnel)")
fx(at("B04.1", 0.8), rustle, -13, "paper settles", "peak")
fx(at("B04.2", 0.22), speed(rustle, 1.15), -12, "paper lifts away", "peak")
# the jet shoots in on "jets" and bends down through its roll
jet = load("subject/jet_flyover.mp3", 6.77 - 0.75, 3.4, fi=0.55, fo=0.9)
jet = bend(jet, [(0, 1.08), (0.7, 1.08), (1.6, 0.88), (3.8, 0.86)])
jet = jet[: int((BS["B02.3"] + 0.1 - at("B01.2", 3.19)) * R)]
jet = fades(jet, 0.0, 0.45)
fx(at("B01.2", 3.19), jet, -8.5, "jet pass")
# tunnel: the fan spools up before the smoke
fan = load("subject/fan_starting.mp3", 0.55, 2.5, fi=0.15, fo=0.9, hp=150)
fx(BS["B02.3"] + 0.07, fan, -12, "fan spool-up")
fx(at("B02.4", 1.25), load("cinematic/swoosh_cine_wind.mp3"), -14, "puff splits", "peak")
riser = load("cinematic/whoosh_cine_fast.mp3", fo=0.15)
fx(D_PAST, riser, -9, "gold sweeps past", "peak")
fx(at("B03.2", 0.82), load("cinematic/swoosh_cine_wind.mp3"), -14, "gold dye", "peak")
fx(at("B03.2", 3.30), load("cinematic/swoosh_cine_wind.mp3", rate=0.8), -14, "cyan dye", "peak")
fx(at("B03.2", 7.03), load("cinematic/whoosh_deep_air.mp3", rate=0.85, fo=0.5)[: int(1.4 * R)], -10, "surge down", "peak")
# the lake: only wet, close sounds
lake_t0, lake_t1 = BS["B03.3"] - 0.05, BS["B03.4"] + 0.05
lake = load("subject/swim_loop.mp3", 0.45, 3.4, lp=2600, hp=200, fo=0.0)
n_l = int((lake_t1 - lake_t0) * R)
x_ = int(0.5 * R)
r_ = np.linspace(0, 1, x_)[:, None].astype(np.float32)
bedw = lake.copy()
while len(bedw) < n_l:
    bedw[-x_:] = bedw[-x_:] * (1 - r_) + lake[:x_] * r_
    bedw = np.concatenate([bedw, lake[x_:]])
fx(lake_t0, fades(bedw[:n_l], 0.2, 0.2), -14.5, "lake bed")
fx(at("B03.3", 0.80), load("subject/water_splash.mp3", hp=150), -6, "blade bites", "peak")
fx(at("B03.3", 2.38), load("subject/swim_loop.mp3", 7.05, 1.5, fi=0.15, fo=0.4, hp=150), -6, "stroke back", "peak")
fx(at("B03.3", 3.92), load("subject/swim_loop.mp3", 8.65, 1.65, fi=0.25, fo=0.45, hp=150), -5.5, "canoe surges", "peak")
fx(at("B03.3", 4.78), load("subject/water_splash.mp3", rate=1.2, hp=1500), -16, "blade leaves, drips", "peak")
# the payoff and the pressure
fx(at("B03.4", 1.80), load("cinematic/whoosh_deep_air.mp3", rate=0.9, fi=0.05, fo=0.2)[: int(0.9 * R)], -12, "arrows push down", "peak")


def swell(t_end, dur, level, name):
    y = riser[int(1.09 * R) - int(dur * R): int(1.09 * R)].copy()
    fx(t_end - dur, fades(y, 0.08, 0.004), level, name)


swell(D4, D4 - S4[1], -9, "swell into up (1)")
suck = load("cinematic/whoosh_deep_air.mp3", 0.35, 1.1, fi=0.01, fo=0.25, lp=1500, rev=True)
suck = fades(suck, 0.1, 0.05)
fx(at("B03.5", 4.45) - len(suck) / R, suck, -11, "pressure drops")
# the Cessna
fx(at("B03.6", 0.98), load("engine/flyby_pass.mp3", 1.35, 3.0, fi=0.5, fo=1.0, hp=180), -9, "Cessna flies in", "peak")
eng = load("engine/engine_prop_loop.mp3", 1.0, 7.4, hp=180, fo=0.0)
eng = bend(eng, [(0, 1.0), (0.95, 1.0), (1.3, 1.035), (1.75, 0.965), (2.15, 1.0), (7.4, 1.0)])
eng = fades(eng[: int((BS["B04.1"] + 0.08 - at("B03.6", 0.4)) * R)], 0.9, 0.18)
fx(at("B03.6", 0.4), eng, -11, "Cessna engine")
fx(at("B03.6", 2.3), load("cinematic/whoosh_deep_air.mp3", rate=0.75, fi=0.2, fo=0.5)[: int(1.5 * R)], -13, "downwash", "peak")
fx(at("B03.6", 5.3), load("cinematic/whoosh_deep_air.mp3", rate=0.65, fo=0.5)[: int(1.4 * R)], -11, "cubes fall", "peak")
# S04
fx(at("B04.1", 4.05), load("cinematic/swoosh_cine_wind.mp3", rate=1.4), -14, "lift arrow (dart)", "peak")
roll = load("cinematic/swoosh_long_sweep.mp3", 0.0, 2.1, fi=0.12, fo=0.8)
fx(at("B04.2", 1.0), roll, -6, "wing rolls", "peak")
fx(at("B04.2", 2.9), load("subject/jet_flyover.mp3", 6.77 - 0.8, 1.9, fi=0.55, fo=0.7, lp=1500), -15, "jet crosses, far", "peak")
fx(at("B04.3", 0.85), load("cinematic/swoosh_cine_wind.mp3"), -15, "puff", "peak")
swell(D5, D5 - S5[1], -9, "swell into up (2)")
fx(at("B04.4", 0.55), fades(speed(roll, 1.25)[: int(1.3 * R)], 0.1, 0.5), -7.5, "wing rolls back", "peak")
fx(at("B04.4", 1.82), load("cinematic/swoosh_cine_wind.mp3"), -12, "race swept away", "peak")
fx(at("B04.4", 4.43), load("cinematic/swoosh_cine_wind.mp3", rate=0.85), -13, "arrows blow off", "peak")

# under words: dip 2.5 dB, and carve the band the words live in
k = int(2 * R)
duck = mix.ramp(np.concatenate([mask[-k:], mask, mask[:k]]), 0.12, 0.35)[k:k + N]
subj *= db(-2.5 * duck)[:, None]
subj = circ(lambda y: sosfiltfilt(sos("high", 110, 2), y, axis=0), subj)
subj = band_gain(subj, 1200, 4500, db(-3 - 6 * duck))
subj = subj * gate()

# calibrate (the stem under speech, above 200 Hz, against the voice, LUFS) with a guard: while a
# word is spoken, the stem's 1-4 kHz is held at least GUARD dB under the voice's
# v2: the events keep v1's level (its calibration, fixed), only the wind beds dropped
SUBJECT_CORR, GUARD, MAX_CUT = 2.52, 14.0, 14.0
BEAT_GUARD, BEAT_MAX_CUT = 8.0, 10.0
words = np.zeros(N, bool)
for bt in beats:
    for _, a, z in bt["words"]:
        words[max(int((a - 0.03) * R), 0): int((z + 0.03) * R)] = True
band4 = lambda x: circ(lambda y: sosfiltfilt(sos("bandpass", [1000, 4000], 2), y, axis=0), x)
power = lambda x, s: np.sqrt(np.maximum(uniform_filter1d((x.astype(np.float64) ** 2).mean(1), int(s * R), mode="wrap"), 0))
v_env = power(band4(voice), 0.12)
v_l = mix.lufs(voice[sp])


def guard(x, scale=1.0, under=GUARD, max_cut=MAX_CUT):
    """Hold the bus's 1-4 kHz GUARD dB under the voice's while a word is spoken (`scale`: the bus's
    level in the mix, if it is not already there)."""
    xb = band4(x)
    want = np.minimum(1.0, v_env * db(-under) / (power(xb, 0.06) * scale + 1e-12))
    g = np.where(words, np.maximum(want, db(-max_cut)), 1.0)
    g = uniform_filter1d(minimum_filter1d(g, int(0.04 * R), mode="wrap"), int(0.05 * R), mode="wrap")
    return (x + xb * (g[:, None] - 1)).astype(np.float32)


# the beat is levelled by the mixer: bed_db under the voice, then duck_db under words
cfg = tomllib.loads((VD / "project.toml").read_text(encoding="utf-8"))["mix"]
nz = np.abs(drums).max(1) > 1e-4
drums = guard(drums, db(v_l - cfg["bed_db"] - mix.lufs(drums[nz]) - cfg["duck_db"]), BEAT_GUARD, BEAT_MAX_CUT)

corr = SUBJECT_CORR
subj = guard(subj * db(corr))

# the filters must not leak into a stop; and the mixer's limiter delays the master by 3 ms and drops
# the last 3 ms, so both buses dip to zero for a few ms around the seam (voice is silent there)
shut = gate()
seam = np.ones((N, 1), np.float32)
a, b, c = int(0.012 * R), int(0.003 * R), int(0.003 * R)
seam[N - a:N - b, 0] = np.linspace(1, 0, a - b)
seam[N - b:, 0] = 0
seam[:c, 0] = np.linspace(0, 1, c)
drums = drums * (shut > 0) * seam
subj = (subj * (shut > 0) * seam).astype(np.float32)
drums = drums.astype(np.float32)

# ── WHUMP, the signature: low drum and kick at the front, then the wing stroke and its air ────────
L = int(1.1 * R)
whump = np.zeros((L, 2), np.float32)


def layer(x, g, t=0.0):
    i = int(t * R)
    n = min(len(x), L - i)
    whump[i:i + n] += x[:n] * db(g)


layer(KICK[1], -1)
layer(load("beat/taiko_hand.mp3", 0.058, 0.6, fi=0.002, fo=0.35, rate=0.65), -1)
layer(load("subject/wings_movement.mp3", 0.2, 0.62, fi=0.006, fo=0.3, rate=0.7, hp=90), -2)
layer(load("cinematic/whoosh_deep_air.mp3", 0.36, 0.95, fi=0.035, fo=0.6, hp=180), -3)
env = np.sqrt(np.convolve((whump ** 2).mean(1), np.ones(480) / 480, "same"))
head = env[: int(0.025 * R)].max()
cap = np.minimum(1.0, 0.85 * head / (env + 1e-9))          # the loudest 10 ms stay at the front
cap[: int(0.025 * R)] = 1
cap = np.convolve(cap, np.ones(480) / 480, "same")
cap[: int(0.025 * R)] = 1
whump *= cap[:, None].astype(np.float32)
whump = filt(whump, hp=40)
whump = whump - filt(whump, lp=4500, hp=1500) * (1 - db(-4)) * np.clip((np.arange(L) / R - 0.05) / 0.1, 0, 1)[:, None].astype(np.float32)
whump = fades(whump, 0.001, 0.25)
whump *= 0.7 / np.abs(whump).max()

# ── write ───────────────────────────────────────────────────────────────────────────────────────
OUT.mkdir(parents=True, exist_ok=True)
sf.write(OUT / f"beat_stem_{PROFILE}.wav", drums, R, subtype="FLOAT")
sf.write(OUT / f"subject_stem_{PROFILE}.wav", subj, R, subtype="FLOAT")
sf.write(OUT / "whump.wav", whump, R, subtype="FLOAT")

(VD / "sound" / "music_automation_beat.toml").write_text(f"""# GENERATED by sound/make_beat.py: edit the script, not this file.
# The beat stem renders its own stops, filters and tape-stop (sound_bible.md).

[[seg]]
at = 0.0
src = "../build/beat/beat_stem_{PROFILE}.wav"
fade_in = 0.0
fade_out = 0.0
gain = 0.0
""", encoding="utf-8")

# cue_track scales a cue's loud part to the voice's RMS; this gain undoes that, so the stem
# arrives in the mix at the level it was rendered at
v_rms = float(np.sqrt(np.mean(voice[sp] ** 2)))
amp = np.abs(subj).max(1)
loud_rms = float(np.sqrt(np.mean(subj[amp > 0.1 * amp.max()] ** 2)))
cues = [("B01.1", None, 0.0, f"../../build/beat/subject_stem_{PROFILE}.wav", 20 * np.log10(loud_rms / v_rms), None)]
for t, beat, word, g in ((D1, "B01.1", "wrong", -6.0), (D2, "B02.2", "happen", -6.0), (D4, "B03.4", "up", -4.0),
                         (D5, "B04.3", "up", -6.0)):
    # align = "peak": the cue time is where the loudest 10 ms land, a few ms after the onset
    e = np.convolve(np.abs(whump).max(1), np.ones(480) / 480, "same")
    cues.append((beat, word, t + np.argmax(e) / R - W(beat, word), "../../build/beat/whump.wav", g, "peak"))
text = "# GENERATED by sound/make_beat.py: edit the script, not this file.\n"
for beat, word, off, file, g, align in cues:
    text += f'\n[[cue]]\nbeat = "{beat}"\n' + (f'word = "^{word}$"\n' if word else "") + \
        f'offset = {off:.4f}\nfile = "{file}"\ngain = {g:.2f}\n' + (f'align = "{align}"\n' if align else "")
(VD / "sound" / "sfx_air.toml").write_text(text, encoding="utf-8")

info = {"profile": PROFILE, "length_s": TOTAL, "bpm": BPM, "last_block_bpm": round(60 / b_end, 2),
        "stops": [[round(a, 3), round(b, 3)] for a, b in STOPS],
        "drops": {n: round(float(v), 3) for n, v in (("wrong", D1), ("happen", D2), ("actually", D_AIR), ("past", D_PAST),
                                                      ("tilt", D3), ("bend", D_BEND), ("up1", D4), ("three", D_CUBE),
                                                      ("up2", D5), ("tilted", D_LAST))},
        "subject_calibration_db": round(float(corr), 2), "guard_db": GUARD, "cues": sorted(CUES)}
(OUT / f"beat_info_{PROFILE}.json").write_text(json.dumps(info, indent=1))
print(json.dumps({k: v for k, v in info.items() if k != "cues"}))
