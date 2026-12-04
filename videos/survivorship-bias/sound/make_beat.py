r"""Sound for survivorship-bias, "Engine and steel" (sound_bible.md): beat, engine, effects, mix.

    ~/.local/share/uv/tools/manimgx/bin/python -I -B videos/survivorship-bias/sound/make_beat.py

v5: timed to the finished picture. The voice is the audio of build/<profile>/stitched.mp4 and every
word time comes from kit.mix.timeline (pass the profile as the first argument; default draft).
`draft` writes only to sound/preview/. `final` writes to build/sound/ and then
build/final/mixed.mp4 and build/mix/*_final.*, which `vid deliver` and `vid qa` read: run it after
`vid render survivorship-bias final`, in place of `vid mix`. Cue times are word
times or "@ seconds after a beat starts" (the picture's events, from the scene files' constants and
board/shots.yaml `built:`). make_beat_v4.py is the approved read-through version.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

HERE = Path(__file__).resolve().parent
VD = HERE.parent
ROOT = VD.parents[1]
sys.path.insert(0, str(ROOT))
from kit import audiogram as AG  # noqa: E402
from kit import ffmpeg, mix  # noqa: E402

R = mix.RATE
SFX = VD / "assets" / "sfx"
BPM = 115.0
B = 60.0 / BPM
db = lambda x: 10 ** (x / 20)  # noqa: E731

# ── words and beats ──────────────────────────────────────────────────────────────────────
PROFILE = sys.argv[1] if len(sys.argv) > 1 else "draft"
VIDEO = VD / "build" / PROFILE / "stitched.mp4"
# draft: sound/preview/ (the approved v5). final: build/sound/, plus the files `vid deliver` reads
OUT = HERE / "preview" if PROFILE == "draft" else VD / "build" / "sound"
beats, V_LEN = mix.timeline(VD, PROFILE)
BY = {b["beat"]: b for b in beats}
voice = mix.decode_stereo(VIDEO)
N = int(round(V_LEN * R))                              # the picture's length: the loop's period
voice = np.pad(voice[:N], ((0, max(N - len(voice), 0)), (0, 0)))
TOTAL = N / R


def W(beat, word, edge="start"):
    hits = [w for w in BY[beat]["words"] if mix._norm(w[0]) == word]
    if not hits:
        raise ValueError(f"{beat}: no word {word!r}")
    return hits[0][2] if edge == "end" else hits[0][1]


def at(beat, off=0.0):
    return BY[beat]["start"] + off


# ── samples ──────────────────────────────────────────────────────────────────────────────
def filt(x, lp=None, hp=None):
    if lp:
        x = sosfiltfilt(butter(4, lp, "low", fs=R, output="sos"), x, axis=0)
    if hp:
        x = sosfiltfilt(butter(4, hp, "high", fs=R, output="sos"), x, axis=0)
    return np.asarray(x, np.float32)


def speed(x, rate):
    i = np.arange(0, len(x) - 1, rate)
    return np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)


def onset(x, frac=0.35):
    """Sample index just before the first 5 ms that reach `frac` of the loudest 5 ms."""
    w = int(0.005 * R)
    e = np.convolve(np.abs(x).max(1), np.ones(w) / w, "same")
    return max(int(np.argmax(e > frac * e.max())) - w, 0)


def load(name, a=0.0, d=None, fade=0.02, fade_in=0.0, lp=None, hp=None, rate=1.0, rev=False, trim=False):
    x = mix.decode_stereo(SFX / name)
    if trim:
        x = x[onset(x):]
    if rate != 1.0:
        x = speed(x, rate)
    if rev:
        x = x[::-1]
    x = x[int(a * R): int((a + d) * R) if d else None].copy()
    if lp or hp:
        x = filt(x, lp, hp)
    if fade_in:
        k = min(int(fade_in * R), len(x))
        x[:k] *= (np.linspace(0, 1, k) ** 2)[:, None]
    k = min(int(fade * R), len(x))
    if k:
        x[-k:] *= np.linspace(1, 0, k)[:, None]
    return x / (np.abs(x).max() + 1e-9)


def add(bus, t, x, gain=1.0):
    """Adds x at time t, circularly: what rings past the last frame wraps onto frame 0."""
    i = (np.arange(len(x)) + int(round(t * R))) % N
    np.add.at(bus, i, x * gain)


def curve(keys):
    ts, vs = zip(*keys)
    return np.interp(np.arange(N) / R, ts, vs).astype(np.float32)


# ── the five stops (music and effects dead, voice stays) ─────────────────────────────────
t_wrong, t_41, t_39, t_eng = W("B02.1", "wrong"), W("B03.3", "41"), W("B04.4", "39"), W("B06.1", "engines")
STOPS = [
    (W("B02.1", "right", "end"), t_wrong),
    (t_41 - 0.55, t_41),
    (W("B04.4", "only") - 0.24, t_39),
    (W("B06.1", "the") - 0.14, t_eng),
    (W("B07.4", "nobody") - 0.04, W("B07.4", "podcast")),
]
gate = np.ones(N, np.float32)
for a, e in STOPS:
    i, j, f = int(a * R), int((e - 0.005) * R), int(0.03 * R)
    gate[i - f:i] = np.minimum(gate[i - f:i], np.linspace(1, 0, f))
    gate[i:j] = 0

# ── drums ────────────────────────────────────────────────────────────────────────────────
AK = "beat/acoustic_kit"
sub = load("cinematic/sub_drum_bass_hit.mp3", 0, 0.35, 0.15)


def kick(n):
    k = load(f"{AK}/{n}.flac", 0, 0.45, 0.2)
    k[: len(sub)] += 0.35 * sub[: len(k)]
    return k / np.abs(k).max()


KIT = {
    "K": [kick(n) for n in ("kick_stop_5", "kick_reso_5", "kick_stop_4", "kick_reso_6")],
    "S": [load(f"{AK}/snare_center_{h}_{v}.flac", 0, 0.5, 0.25) for v in (3, 4) for h in "lr"],
    "R": [load(f"{AK}/snare_rim_l_2.flac", 0, 0.3, 0.15), load(f"{AK}/snare_rim_r_4.flac", 0, 0.3, 0.15)],
    "TK": [load("beat/taiko_dry.mp3", 0, 0.5, 0.2, trim=True), load("beat/taiko_hand.mp3", 0, 0.6, 0.3, trim=True)],
}
GAIN = {"K": 0.0, "S": -5.0, "R": -13.0, "TK": -6.0}
# 16 steps a bar
P = {
    "intro": {"K": [0, 2, 8], "R": range(0, 16, 2)},
    "half": {"K": [0, 7, 10], "S": [8], "R": range(0, 16, 2)},
    "full": {"K": [0, 6, 10], "S": [4, 12], "R": range(0, 16, 2), "TK": [14]},
    "light": {"K": [0, 10], "R": range(0, 16, 2)},
    "low": {"K": [0, 8], "R": range(0, 16, 4)},
    "ticks": {"R": range(0, 16, 4)},
    "tk4": {"K": [0, 8], "TK": range(0, 16, 4), "R": range(0, 16, 2)},
    "tk8": {"K": [0, 4, 8, 12], "TK": range(0, 16, 2), "R": range(0, 16, 2)},
}
drums = np.zeros((N, 2), np.float32)
rr: dict = {}


def drum(t, v, extra=0.0, bus=None):
    x = KIT[v][rr.get(v, 0) % len(KIT[v])]
    rr[v] = rr.get(v, 0) + 1
    add(drums if bus is None else bus, t, x, db(GAIN[v] + extra))


def block(anchor, end, bars, start=None, level=0.0):
    """Patterns on the grid anchored at `anchor`; events from `start` (default anchor) to `end`."""
    bar, k = 4 * B, 0
    while anchor + k * bar < end:
        for v, steps in P[bars[min(k, len(bars) - 1)]].items():
            for s in steps:
                t = anchor + k * bar + s * B / 4
                if t < (anchor if start is None else start) - 1e-6 or t >= end - 0.01:
                    continue
                drum(t, v, level + (3.0 if v == "R" and s % 4 == 0 else 0.0))
        k += 1


t_heavy, t_right = W("B01.3", "heavy"), W("B02.1", "right", "end")
block(0.0, t_heavy, ["intro"])
block(t_heavy, at("B02.1"), ["half"])
block(t_heavy, t_right, ["low"], start=at("B02.1"))
block(t_wrong, at("B03.1"), ["full", "half"])                       # drop 1; "back" opens bar 2
block(t_wrong, W("B03.2", "400"), ["light"], start=at("B03.1"), level=-3)
block(W("B03.2", "400"), W("B03.2", "fly"), ["tk4"], level=-2)
block(W("B03.2", "fly"), W("B03.3", "359"), ["tk8"])
block(W("B03.3", "359"), t_41, ["ticks"])
block(t_41, at("B04.3"), ["half"])                                  # drop 2
t_so, t_54 = W("B04.3", "so"), W("B04.3", "54")
block(t_41, t_so, ["light"], start=at("B04.3"), level=-3)
block(t_so, t_54, ["tk4"], level=-2)
block(t_54, W("B04.4", "only"), ["tk8"], level=-3)
block(t_39, at("B05.1"), ["low"])                                   # drop 3, thin: the empty sockets
t_never = W("B05.1", "never")
block(at("B05.1"), t_never, ["ticks"])
block(t_never, at("B05.3"), ["half"])
block(t_never, at("B06.1"), ["light"], start=at("B05.3"), level=-3)
block(at("B06.1"), t_eng, ["low"])
block(t_eng, at("B07.2"), ["full"])                                 # drop 4
block(t_eng, at("B07.3"), ["half"], start=at("B07.2"), level=-3)
block(t_eng, W("B07.3", "went"), ["light"], start=at("B07.3"), level=-4)
block(t_eng, W("B07.4", "nobody"), ["ticks"], start=W("B07.3", "went"), level=-3)
# the pickup into frame 0, anchored backwards from the seam
t_pod = W("B07.4", "podcast")
for k, v in ((1.0, "R"), (0.5, "R"), (0.5, "TK"), (0.25, "TK")):
    if TOTAL - k * B > t_pod:
        drum(TOTAL - k * B, v, -4)
for t in (t_wrong, t_41, t_39, t_eng):                              # weight under every drop
    drum(t, "K", 2.0)
    drum(t, "TK", 1.0)
# B02.1: the filter opens toward the stop
hz = curve([(0, 20000), (at("B02.1") - 0.05, 20000), (at("B02.1"), 500), (t_right, 6000), (t_right + 0.05, 20000), (TOTAL, 20000)])
drums = mix._lowpass(drums, hz)

# ── the engine (signature 1) ─────────────────────────────────────────────────────────────
raw = mix.decode_stereo(SFX / "new" / "engine_prop_loop.mp3")[int(0.5 * R): int(10.3 * R)]
xf = int(0.8 * R)
ang = np.linspace(0, np.pi / 2, xf)[:, None]
loop = raw[:-xf].copy()
loop[:xf] = loop[:xf] * np.sin(ang) + raw[-xf:] * np.cos(ang)
loop = (loop / (np.sqrt(np.mean(loop ** 2)) + 1e-9)).astype(np.float32)   # unit RMS
L = len(loop)


def read(pos):
    p = np.mod(pos, L)
    return np.stack([np.interp(p, np.arange(L + 1), np.append(loop[:, c], loop[0, c])) for c in range(2)], 1).astype(np.float32)


b13, b22, b31, b32 = at("B01.3"), at("B02.2"), at("B03.1"), at("B03.2")
# S03 picture events, seconds from the scene start (= B03.1): TAKEOFF, LAND + LANDING, GONE in
# scenes/s03_example.py (reworked 2026-11-26)
t_up, t_down, t_gone = b31 + 5.66, b31 + 7.39, b31 + 8.46
t_fly, t_359, t_cant = W("B03.2", "fly"), W("B03.3", "359"), W("B01.3", "can't")
b71, t_why = at("B07.1"), W("B05.1", "why")
OFF = -60.0
level = curve([
    (0, 0), (t_right, 0), (t_right + 0.05, OFF), (b22, OFF), (b22 + 0.3, 0), (b22 + 0.9, -4), (b22 + 1.5, -6),
    (b31 + 0.6, -6), (b31 + 1.2, OFF), (b32, OFF), (b32 + 0.5, -8), (t_up - 0.1, -7), (t_up + 0.65, 3), (t_359, 0),
    (t_359 + 1.2, -7), (t_41, -9), (t_41 + 0.6, OFF), (t_why, OFF), (t_why + 0.5, -11), (t_never, -11),
    (at("B05.2") - 0.2, -14), (at("B05.2") + 0.4, -5), (at("B06.1"), -6), (at("B06.1") + 0.6, -9), (t_eng - 0.01, -9),
    (t_eng, 1), (b71 + 1.2, -3), (b71 + 2.4, OFF), (t_pod, OFF), (t_pod + 0.15, -12), (TOTAL, 0)])
pitch = curve([
    (0, 1), (t_heavy, 1), (t_heavy + 0.7, 0.944), (t_cant, 0.944), (t_cant + 0.45, 1), (t_up - 0.05, 1),
    (t_up + 0.9, 1.14), (t_359, 1.1), (t_359 + 1.3, 0.93), (t_41 + 0.5, 0.93), (t_why, 1), (TOTAL, 1)])
tone_keys = curve([
    (0, 1400), (b22 + 0.4, 1400), (b22 + 0.9, 600), (t_up - 0.1, 600), (t_up + 0.55, 1500), (t_359, 1300),
    (t_359 + 1.2, 600), (t_never, 600), (at("B05.2") + 0.4, 1000), (t_eng - 0.01, 1000), (t_eng, 1700), (b71 + 1.2, 1200),
    (b71 + 2.4, 400), (t_pod, 700), (TOTAL, 1400)])
tone = np.minimum(tone_keys * 2.2, 3800).astype(np.float32)
pos = np.concatenate([[0.0], np.cumsum(pitch[:-1], dtype=np.float64)])
eng = read(pos)
k = int(0.4 * R)                                       # seam: arrive at the loop's own frame-0 phase
fade = np.linspace(0, 1, k)[:, None].astype(np.float32)
eng[-k:] = eng[-k:] * (1 - fade) + read(np.arange(-k, 0, dtype=np.float64)) * fade
eng = mix._lowpass(eng, tone)
eng = filt(eng, hp=140)
eng = (eng / (np.sqrt(np.mean(eng[: 5 * R] ** 2)) + 1e-9)).astype(np.float32)   # unit RMS in the hook
eng *= (db(level) * (level > OFF + 0.5))[:, None]

# room and storm floors from the low rumble
hum = load("cinematic/sub_rumble_hum.mp3", 0.8, 5.2, 0.0)
hum = hum / (np.sqrt(np.mean(hum ** 2)) + 1e-9)
j = int(0.5 * R)
hl = hum[:-j].copy()
hl[:j] = hl[:j] * np.linspace(0, 1, j)[:, None] + hum[-j:] * np.linspace(1, 0, j)[:, None]
room = np.tile(hl, (N // len(hl) + 1, 1))[:N].astype(np.float32)
rlv = curve([
    (0, OFF), (b31 + 0.7, OFF), (b31 + 1.4, -2), (b32, -2), (b32 + 0.9, OFF), (t_41, OFF), (t_41 + 0.6, 0),
    (t_why, 0), (t_why + 0.8, -4), (at("B06.1"), -2), (t_eng, OFF), (b71 + 1.7, OFF), (b71 + 2.6, -2),
    (W("B07.4", "nobody"), -4), (t_pod, OFF), (TOTAL, OFF)])
room *= (db(rlv) * (rlv > OFF + 0.5))[:, None] * db(-27.0)

music = drums + room
# carve the voice band, then make the low end read on phones (as in honest-map)
pad = R
xp = np.concatenate([music[-pad:], music, music[:pad]])
band = sosfiltfilt(butter(2, [1500, 4500], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
music = music - (1 - db(-4)) * band
xp = np.concatenate([music[-pad:], music, music[:pad]])
low = sosfiltfilt(butter(2, 70, "low", fs=R, output="sos"), xp, axis=0)[pad:-pad]
body = sosfiltfilt(butter(2, [90, 220], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
music = (music - 0.5 * low + (db(3) - 1) * body).astype(np.float32)
xp = np.concatenate([eng[-pad:], eng, eng[:pad]])
band = sosfiltfilt(butter(2, [1500, 4500], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
eng = (eng - (1 - db(-4)) * band).astype(np.float32)

# ── effects ──────────────────────────────────────────────────────────────────────────────
mask, _ = mix.speech_mask(beats, N)
v_rms = float(np.sqrt(np.mean(voice[mask > 0] ** 2)) + 1e-9)
sfx = np.zeros((N, 2), np.float32)
swells = np.zeros((N, 2), np.float32)       # end where a stop begins
CUES: list = []


def fx(t, x, gain, name, align="start", bus=None):
    """`gain` is dB against the voice: the sample's loud part has the voice's RMS at 0 dB."""
    env = np.abs(x).max(1)
    loud = x[env > 0.1 * env.max()]
    x = x / (np.sqrt(np.mean(loud ** 2)) + 1e-9) * v_rms * db(gain)
    if align == "peak":
        w = int(0.01 * R)
        t -= int(np.argmax(np.convolve(np.abs(x).max(1), np.ones(w) / w, "same"))) / R
    elif align == "end":
        t -= len(x) / R
    add(sfx if bus is None else bus, max(t, 0.0), x)
    CUES.append((max(t, 0.0), name, gain))


# the CLANG (signature 2): one composite, used identically on the four reveal words
fac = load("new/clang_factory.mp3", 0, 1.4, 0.6, trim=True)
deep = load("cinematic/impact_drum_deep.mp3", 0, 1.3, 0.8, trim=True)
subm = load("new/clang_submarine.mp3", 0, 1.6, 1.0, trim=True, lp=900)
clang = np.zeros((int(1.6 * R), 2), np.float32)
for part, g in ((fac, 0.0), (deep, -2.0), (subm, -7.0)):
    clang[: len(part)] += part * db(g)
mid = filt(clang, lp=4500, hp=1500)                      # its tail leaves the word clear
duckmid = np.interp(np.arange(len(clang)) / R, [0, 0.07, 0.3, 1.6], [0.0, 0.0, 0.7, 0.8])[:, None]
clang = (clang - mid * duckmid).astype(np.float32)
# front-loaded: the strike leads and the ring falls away under the next words
clang *= np.interp(np.arange(len(clang)) / R, [0, 0.14, 0.45, 0.9, 1.6], [1.0, 1.0, 0.42, 0.16, 0.0])[:, None].astype(np.float32)
for t, g in ((t_wrong, 2.0), (t_41, 1.0), (t_39, 1.0), (t_eng, 3.0)):
    fx(t - 0.005, clang, g, "CLANG")

air = lambda d=0.8, rate=1.0, **k: load("cinematic/whoosh_deep_air.mp3", 0, d, d * 0.45, fade_in=0.08, rate=rate, trim=True, **k)  # noqa: E731
pings = [load(f"new/ping_{i}.wav", trim=True, fade=0.05) for i in (1, 2, 3)]
rim = KIT["R"]


def engine_stop(dur, lp=900):
    """A copy of the engine that winds down: one lost plane."""
    m = int(dur * R)
    rate = np.interp(np.linspace(0, 1, m), [0, 0.2, 0.7, 1.0], [1.15, 1.35, 0.55, 0.08])   # whine up, then fall
    x = read(np.cumsum(rate) * 1.05)
    x = filt(x, lp=lp * 2.6, hp=110)
    env = np.interp(np.linspace(0, 1, m), [0, 0.1, 0.35, 0.8, 1.0], [0, 0.8, 1.0, 0.5, 0])
    return (x * env[:, None]).astype(np.float32)


# plane passes: real recordings (assets/sfx/flyby), cut around their loudest moment
def peak_time(x, win=0.25):
    w = int(win * R)
    e = np.convolve((x ** 2).mean(1), np.ones(w) / w, "same")
    return int(np.argmax(e)) / R


def flyby(name, before, after, lp=None, rate=1.0, bend=None, fade_in=0.2, fade_out=0.5, src=None):
    """`before` s up to the recording's loudest point (or `src` s into it) and `after` s past it.
    `bend` = (r0, r1) glides the speed over the cut. The clip's peak sits at about `before`."""
    x = load(f"flyby/{name}.mp3", rate=rate, lp=lp, hp=90, fade=0.0)
    c = peak_time(x) if src is None else src / rate
    a = int((c - before) * R)
    n = int((before + after) * R)
    pos = a + (np.cumsum(np.linspace(bend[0], bend[1], n)) if bend else np.arange(n, dtype=np.float64))
    pos = np.clip(pos, 0, len(x) - 1)
    y = np.stack([np.interp(pos, np.arange(len(x)), x[:, k]) for k in range(2)], 1).astype(np.float32)
    i, o = int(fade_in * R), int(fade_out * R)
    y[:i] *= np.linspace(0, 1, i)[:, None]
    y[-o:] *= np.linspace(1, 0, o)[:, None]
    return y / (np.abs(y).max() + 1e-9)


planes = np.zeros((N, 2), np.float32)
PASS_LIFT = 3.0                              # every pass stands clear of the running engine


def plane(t, x, gain, name):
    fx(t, x, gain + PASS_LIFT, name, bus=planes)


def circ_plane(t, x, gain, name):
    """A pass that starts before frame 0: its head sits at the end of the video (the loop)."""
    env = np.abs(x).max(1)
    loud = x[env > 0.1 * env.max()]
    add(planes, t % TOTAL, x / (np.sqrt(np.mean(loud ** 2)) + 1e-9) * v_rms * db(gain + PASS_LIFT))
    CUES.append((0.0, name, gain))


def pass_at(t_peak, gain, name, rec, before, after, **k):
    plane(t_peak - before, flyby(rec, before, after, **k), gain, name)


# the loop: the bomber comes back over the lens (S07 @10.0, the set swap) and flies on into frame 0;
# one pass, its head at the end of the video
b71 = at("B07.1")
t_back = b71 + 10.0
circ_plane(t_back - 1.0, flyby("flyby_pass", 1.0, 2.6, bend=(1.08, 0.94), fade_in=0.4, fade_out=1.1), -6, "return / fly-in")
pass_at(b22 + 0.45, -7, "descent", "flyby_pass", 0.5, 1.2, bend=(1.1, 0.78), fade_in=0.1)
pass_at(t_up + 0.6, -6, "take-off", "flyby_pass", 0.8, 1.5, bend=(0.9, 1.18))
pass_at(t_up + 0.8, -11, "", "landing_vintage", 0.9, 1.2, bend=(0.85, 1.2), src=15.0)
pass_at(t_down, -10, "landing", "landing_vintage", 0.65, 0.8, bend=(1.1, 0.78), src=10.0)
gone = flyby("flyby_pass", 0.3, 0.8, lp=2400, bend=(1.02, 0.76), src=4.0, fade_in=0.08, fade_out=0.35)
gone[:, 1] *= np.linspace(1.0, 0.35, len(gone)).astype(np.float32)     # the big one sweeps out to the left
plane(t_gone, gone, -8, "leaving")
pass_at(t_never + 0.4, -12, "ghosts", "flyby_pass", 0.9, 1.1, lp=1300, src=4.6)
pass_at(at("B05.2") + 0.7, -10, "formation", "landing_vintage", 0.7, 1.1, src=18.0)
pass_at(at("B05.1", 8.55), -13, "newcomers", "flyby_pass", 0.6, 0.8, lp=1800, src=4.6, fade_out=0.4)
pass_at(at("B06.1") + 0.35, -11, "survivor", "flyby_pass", 0.35, 0.27, src=3.2, fade_out=0.1)
pass_at(t_eng + 1.15, -11, "armoured", "flyby_pass", 0.8, 1.6, fade_in=0.3, fade_out=0.8)
pass_at(b71 + 2.22, -5, "bomber wipe", "flyby_pass", 1.0, 1.0, bend=(1.18, 0.72), fade_in=0.35)

# S01
flak = load("new/flak_distant.mp3", 0, 1.3, 0.8, trim=True)
fx(at("B01.1", 0.04), flak, -9, "flak")
fx(at("B01.1", 0.40), speed(flak, 0.88), -12, "flak")
for i, t in enumerate((1.29, 1.45, 1.90)):
    fx(at("B01.1", t), pings[i], -13, "ping")
fx(W("B01.2", "add") - 0.1, air(0.7), -16, "air", "peak")
fx(W("B01.2", "armour"), speed(pings[0], 0.6), -15, "ring")
fx(t_heavy + 0.19, load("new/slam_metal.mp3", 0, 0.9, 0.5, trim=True), -11, "slam")
fx(t_heavy + 0.67, load("new/slam_metal.mp3", 0, 0.9, 0.5, trim=True, rate=0.88), -12, "slam")
fx(t_cant + 0.1, air(1.0, 0.8), -14, "air", "peak")
# S02
fx(t_wrong + 0.05, load("cinematic/cymbal_crash_pd.ogg", 0, 0.5, 0.4, hp=3500, trim=True), -19, "sparks")
fx(b22 + 0.45, air(0.9), -12, "cloud", "peak")
fx(b22 + 0.84, KIT["K"][0], -9, "tyre")
fx(b22 + 1.04, KIT["K"][2], -14, "tyre")
# S03 (beat-relative picture times count from the start of the scene = B03.1)
fx(b31 + 0.9, air(0.9, 0.75), -17, "desk", "peak")
fx(b31 + 1.35, load("cinematic/paper_slide.mp3", trim=False), -15, "paper")
fx(b31 + 2.89, load("new/pencil.mp3", 0.05, 0.75, 0.15, fade_in=0.03), -17, "pencil")
fx(b31 + 4.2, air(0.8, 0.75), -18, "desk", "peak")
n16 = int((5.43 - 4.55) / (B / 4)) + 1
for i in range(n16):
    fx(b31 + 4.55 + i * B / 4, rim[i % 2], -22 + 7 * i / n16, "count")
fx(b31 + 9.05, load("cinematic/gavel_sub_wood_hit.mp3", trim=True, lp=2500), -15, "chocks")
for i, t in enumerate((t_down, t_down + 0.42)):                     # front rows touch first
    fx(t, KIT["K"][2 * i], -12 - 3 * i, "touchdown")
# S04
fx(at("B04.1", 0.15), air(0.8), -19, "air", "peak")
for i in range(4):
    fx(at("B04.1", 0.94 + 0.18 * i), rim[i % 2], -19 + 2 * i, "holes")
rng = np.random.default_rng(7)
swell = load("cinematic/sub_rumble_hum.mp3", 1.0, 0.9, 0.2, fade_in=0.7, lp=600)
fx(at("B04.1", 1.66), swell, -16, "wall rises", "end")
fx(at("B04.1", 1.66), load("cinematic/gavel_sub_wood_hit.mp3", trim=True, lp=1800), -14, "wall lands")
for i in range(16):                                      # the slugs land @0.62-2.55
    fx(at("B04.2", 0.62 + i * (2.55 - 0.62) / 15) + rng.uniform(-0.008, 0.008), filt(rim[i % 2], hp=2500),
       -20 + rng.uniform(-3, 2), "shower" if i == 0 else "")
fx(W("B04.3", "over"), swell, -14, "swell")
for i, t in enumerate((3.16, 3.5, 3.85, 4.2)):
    fx(at("B04.3", t), rim[i % 2], -17 + 2 * i, "sockets")
for i, t in enumerate((0.16, 0.30, 0.47)):
    fx(t_39 + t, speed(pings[i], 1.12), -15 - i, "rounds")
# S05 (times from the scene start = B05.1)
s5 = at("B05.1")
fx(s5 + 1.25, air(1.8, 0.45, lp=900), -18, "out the door", "peak")
fx(s5 + 2.0, speed(flak, 0.8), -20, "engines light")
fx(s5 + 3.62, air(1.4, 0.65, lp=2500), -15, "cloud", "peak")
for i, t in enumerate((4.98, 5.14, 5.30, 5.46, 5.62)):          # one engine hit each
    fx(s5 + t, pings[(1, 2, 0, 1, 2)[i]], -15 - 0.5 * i, "hits" if i == 0 else "")
plane(s5 + 6.43, engine_stop(1.45), -6, "two burn")
plane(s5 + 6.43, flyby("flyby_low", 0.35, 1.10, rate=1.25, bend=(1.15, 0.6), fade_in=0.1), -9, "")
plane(s5 + 7.55, engine_stop(1.2, lp=800), -8, "they sink")
plane(s5 + 7.55, flyby("flyby_low", 0.35, 0.85, rate=1.25, bend=(1.15, 0.6), fade_in=0.1), -11, "")
for i, t in enumerate((8.90, 9.04, 9.18, 9.32)):                # one fuselage hit each, in four waves
    fx(s5 + t, speed(pings[(0, 2)[i % 2]], 1.25), -19 - 0.5 * i, "hits" if i == 0 else "")
plane(s5 + 9.45, engine_stop(1.0, lp=800), -10, "one drops")
plane(s5 + 9.45, flyby("flyby_low", 0.35, 0.65, rate=1.25, bend=(1.15, 0.6), fade_in=0.1), -13, "")
# S06
fx(W("B06.1", "armour") + 0.15, air(0.7), -17, "air", "peak")
rev = load("cinematic/cymbal_crash_pd.ogg", rev=True, lp=6000, fade=0.0)[-int(0.9 * R):].copy()
rev *= (np.linspace(0, 1, len(rev)) ** 1.5)[:, None]
fx(STOPS[3][0], rev, -15, "reverse", "end", bus=swells)
fx(t_eng + 0.15, load("new/slam_metal.mp3", 0, 0.9, 0.5, trim=True), -11, "slam")
s6 = at("B06.1")
fx(s6 + 1.08, load("new/slam_metal.mp3", 0, 0.7, 0.4, trim=True, rate=0.82), -15, "")      # the cowl rings
fx(s6 + 1.92, swell, -17, "rims glow")
fx(s6 + 2.76, speed(pings[0], 0.5), -16, "hinges")
fx(s6 + 3.44, load("new/slam_metal.mp3", 0, 0.9, 0.5, trim=True, rate=0.95), -11, "snap shut")
# S07
fx(W("B07.1", "survivorship"), swell, -17, "swell")
fx(b71 + 2.62, air(0.8), -15, "clock", "peak")
switch = load("new/switch.mp3", 0, 0.25, 0.1, trim=True)
fx(b71 + 2.95, switch, -15, "ON AIR")
for i, t in enumerate((6.36, 6.62, 6.88)):                       # the rows of clocks rise
    fx(b71 + t, speed(switch, 1.25), -22 + i, "rows" if i == 0 else "")
fx(W("B07.2", "millionaire") + 0.5, air(1.2, 0.6, lp=1200), -23, "rise", "peak")
t_4, t_am, b73 = W("B07.2", "4"), W("B07.2", "am", "end"), at("B07.3")
bell = load("new/alarm_bell.mp3", 0, b73 - t_4, 0.08, fade_in=0.01, trim=True, hp=500)
bell *= np.interp(np.arange(len(bell)) / R, [0, t_am - t_4 - 0.1, t_am - t_4 + 0.02, 10], [0.35, 0.35, 1.0, 1.0])[:, None]
fx(t_4, bell, -14, "alarm")
for i, t in enumerate((7.82, 8.07, 8.32)):                       # their light goes out, back row first
    fx(b71 + t, speed(switch, 1.0 - 0.12 * i), -15 - 0.5 * i, "lights off" if i == 0 else "")
fx(W("B07.4", "nobody") - 0.2, load("new/mic_thump.mp3", fade=0.2), -9, "mic", "peak")

fx(b71 + 10.28, speed(flak, 0.9), -13, "flak (frame 0)")

# ── mix and master (the same steps as kit.mix) ───────────────────────────────────────────
OUT.mkdir(parents=True, exist_ok=True)
BED_DB, DUCK_DB, ATTACK, RELEASE = 10.5, 4.0, 0.15, 0.4
ENG_UNDER, PLANE_DUCK = -11.0, 3.0     # engine RMS against speech; planes dip this far under words
k = 2 * R
duck = mix.ramp(np.concatenate([mask[-k:], mask, mask[:k]]), ATTACK, RELEASE)[k: k + N]
v_l = mix.lufs(voice[mask > 0])
nz = np.abs(music * gate[:, None]).max(1) > 1e-4
music = music * db(v_l - BED_DB - mix.lufs(music[nz]))
# level rides in the builds
ride = np.zeros(N, np.float32)
for a, e, d0, d1 in ((t_so, STOPS[2][0], -1.0, 2.0), (W("B03.2", "400"), t_359, -1.0, 2.0)):
    i, j = int(a * R), int(e * R)
    ride[i:j] = np.linspace(d0, d1, j - i)
music = (music * (db(-DUCK_DB * duck + ride) * gate)[:, None]).astype(np.float32)
sfx = (sfx * gate[:, None] + swells).astype(np.float32)
eng = (eng * (v_rms * db(ENG_UNDER)) * (db(-PLANE_DUCK * duck) * gate)[:, None]).astype(np.float32)
planes = (planes * (db(-PLANE_DUCK * duck) * gate)[:, None]).astype(np.float32)
air_bus = eng + planes
pre = voice + music + sfx + air_bus
pk = np.abs(pre).max()
if pk > 0.98:
    pre *= 0.98 / pk
tmp = OUT / "work"
tmp.mkdir(exist_ok=True)
sf.write(tmp / "premaster.wav", pre, R, subtype="FLOAT")
lim = db(-1.6 - (-14.0 - mix.lufs(pre)))
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(tmp / "premaster.wav"), "-af",
                f"aresample=192000,alimiter=limit={min(lim, 1.0):.4f}:attack=3:release=60:level=disabled,aresample={R}",
                "-c:a", "pcm_f32le", str(tmp / "limited.wav")], check=True)
ln = mix.loudnorm(tmp / "limited.wav", tmp / "master.wav")
lufs_i, tp = mix.true_peak(tmp / "master.wav")
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(tmp / "master.wav"), "-c:a", "aac", "-b:a", "256k",
                str(OUT / "audio_preview.m4a")], check=True)
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(VIDEO), "-i", str(tmp / "master.wav"), "-map", "0:v",
                "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", str(R), "-ac", "2",
                str(OUT / "video_preview.mp4")], check=True)
sf.write(tmp / "voice.wav", voice, R, subtype="FLOAT")
sf.write(tmp / "music.wav", music, R, subtype="FLOAT")
sf.write(tmp / "sfx.wav", sfx, R, subtype="FLOAT")
sf.write(tmp / "planes.wav", air_bus, R, subtype="FLOAT")


def rms_db(x):
    return round(float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)), 1)


report = {
    "integrated_lufs": lufs_i, "true_peak_dbtp": tp, "loudnorm": ln["pass2"].get("normalization_type"),
    "music_under_speech_db": round(mix.lufs(music[mask > 0]) - v_l, 1),
    "planes_under_speech_db": round(mix.lufs(air_bus[mask > 0]) - v_l, 1),
    "voice_over_all_1_to_4k_db": round(rms_db(filt(voice[mask > 0], lp=4000, hp=1000))
                                       - rms_db(filt((music + sfx + air_bus)[mask > 0], lp=4000, hp=1000)), 1),
    "duration": round(TOTAL, 2),
    "stops": [{"from": round(a, 2), "to": round(e, 2),
               "music_plus_sfx_dbfs": rms_db((music + sfx + air_bus - swells)[int((a + 0.002) * R): int((e - 0.012) * R)])} for a, e in STOPS],
}
(OUT / "report.json").write_text(json.dumps(report, indent=1))
if PROFILE == "final":                                  # what kit.mix would leave behind
    mixdir = VD / "build" / "mix"
    mixdir.mkdir(parents=True, exist_ok=True)
    shutil.copy(OUT / "video_preview.mp4", VD / "build" / PROFILE / "mixed.mp4")
    shutil.copy(tmp / "master.wav", mixdir / f"master_{PROFILE}.wav")
    shutil.copy(OUT / "audio_preview.m4a", mixdir / f"audio_{PROFILE}.m4a")
    (mixdir / f"report_{PROFILE}.json").write_text(json.dumps({**report, "out": str(VD / "build" / PROFILE / "mixed.mp4")}, indent=1))
    (mixdir / f"timeline_{PROFILE}.json").write_text(json.dumps(beats, indent=1))
print(json.dumps(report, indent=1))

# audiograms with frames, three spans of the video
stems = {"master": AG.load(tmp / "master.wav"), "voice": AG.load(tmp / "voice.wav"),
         "music": AG.load(tmp / "planes.wav"), "sfx": AG.load(tmp / "sfx.wav")}   # orange lane = planes
cues = [c for c in CUES if c[1]]
sils = [(a, e) for a, e in STOPS]
for i, (a, e) in enumerate(((0.0, at("B03.3")), (at("B03.3"), at("B05.2")), (at("B05.2"), TOTAL)), 1):
    bs = [b for b in beats if a - 0.01 <= b["start"] < e - 0.01]
    AG.render_section(OUT / f"audiogram_{i}.png", f"preview {i}  {a:.2f}-{e:.2f} s", a, e, bs, stems, VIDEO, cues, [], [], sils, [])
