"""Soundtrack for phantom-jam (method: short-sound, reference/event_timed.md).

A beat from frame 0 whose feel changes with each part (mystery, light walk, building, tense,
clockwork, back to the hook at the end), and one short sound per thing that changes on screen,
timed from the same keys the scene code uses. Synthesis only, nothing downloaded. Voice is the
stitched draft's own track. Writes build/sound_test/ and build/draft/mixed.mp4.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/sound/soundtrack.py [draft|final]
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfiltfilt

ROOT = Path(__file__).resolve().parents[3]
VD = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(VD / "scenes")]
from kit import ffmpeg, mix  # noqa: E402
import kit.short as ks  # noqa: E402

ks.configure(str(VD / "scenes" / "s01_hook.py"))

import hook as H  # noqa: E402
import ring_sim as RS  # noqa: E402
from common import Ring, Warp  # noqa: E402

R = mix.RATE
OUT = VD / "build" / "sound_test"
PROFILE = sys.argv[1] if len(sys.argv) > 1 else "draft"
BEATS, END = mix.timeline(VD, PROFILE)
voice = mix.decode_stereo(VD / "build" / PROFILE / "stitched.mp4")
N = len(voice)
mask, _ = mix.speech_mask(BEATS, N)
DUCK = mix.ramp(mask, 0.2, 0.45)
VOICE_L = mix.lufs(voice[mask > 0])
SPEECH_RMS = float(np.sqrt(np.mean(voice[mask > 0] ** 2)))
rng = np.random.default_rng(5)
BY = {b["beat"]: b for b in BEATS}
SCENE0 = {}
for b in BEATS:
    SCENE0.setdefault(b["scene"][:3], b["start"])


def norm_word(w):
    return mix._norm(w)


def W(bid, word=None, nth=1, end=False, dt=0.0):
    """Global time of a beat, or of a word in it."""
    if word is None:
        return BY[bid]["start"] + dt
    hits = [w for w in BY[bid]["words"] if norm_word(w[0]) == norm_word(word)]
    return hits[nth - 1][2 if end else 1] + dt


def db(x):
    return 10 ** (x / 20)


def tt(d):
    return np.arange(int(d * R)) / R


def filt(x, kind, hz, order=2):
    return sosfiltfilt(butter(order, hz, kind, fs=R, output="sos"), x, axis=0)


def norm(y, fi=0.002, fo=0.012):
    y = np.stack([y, y], 1) if y.ndim == 1 else y
    y = y / (np.abs(y).max() + 1e-9)
    return mix._fade(y.astype(np.float32), fi, fo)


def noise(n):
    return rng.standard_normal(n)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(bus, t, y, g):
    i = int(round(t * R))
    if i >= len(bus) or i + len(y) <= 0:
        return
    if i < 0:
        y, i = y[-i:], 0
    k = min(len(y), len(bus) - i)
    bus[i:i + k] += y[:k] * g


# ── instruments ──
def kick():
    t = tt(0.4)
    f = 47 + 120 * np.exp(-t * 34)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 9)
    y += 0.2 * filt(noise(len(t)), "highpass", 1500) * np.exp(-t * 260)
    return norm(np.tanh(1.7 * y))


def rim():
    t = tt(0.12)
    y = np.sin(2 * np.pi * 820 * t) * np.exp(-t * 70) + 0.8 * filt(noise(len(t)), "bandpass", [900, 5200]) * np.exp(-t * 55)
    return norm(y)


def hat(d=0.05):
    t = tt(d)
    return norm(filt(noise(len(t)), "highpass", 6500) * np.exp(-t * 3.5 / d))


def woodblock(note):
    t = tt(0.09)
    return norm(np.sin(2 * np.pi * hz(note) * t) * np.exp(-t * 60) + 0.2 * np.sin(2 * np.pi * hz(note) * 2.4 * t) * np.exp(-t * 110))


def low(note, d):
    """A held bass note with enough harmonics to be heard on a phone."""
    t = tt(d)
    y = sum(a * np.sin(2 * np.pi * hz(note) * k * t) for k, a in ((1, 1.0), (2, 0.55), (3, 0.28), (4, 0.12)))
    return norm(np.tanh(1.3 * y) * np.exp(-t * 1.7) * np.clip((d - t) / 0.05, 0, 1))


def key(note, d=0.5):
    """Soft electric-piano note."""
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t + 0.9 * np.exp(-t * 9) * np.sin(2 * np.pi * f * t))
    y += 0.15 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 12)
    return norm(y * np.exp(-t * 4.5) * np.clip((d - t) / 0.06, 0, 1), 0.006, 0.03)


def pad(notes, d):
    t = tt(d)
    y = sum(np.sin(2 * np.pi * hz(n) * (1 + c) * t + n) for n in notes for c in (-0.002, 0.002))
    env = np.clip(t / 0.5, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    return norm(y * env, 0.05, 0.1)


# ── event sounds ──
def tick(f=1700):
    t = tt(0.06)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + 0.4 * noise(len(t)) * np.exp(-t * 420))


def pop(step=0):
    t = tt(0.15)
    f = 340 * 2 ** (step / 12) * (1 + 0.8 * np.clip(t / 0.045, 0, 1))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 30))


def tone(note, d=0.6):
    t = tt(d)
    return norm(sum(a * np.sin(2 * np.pi * hz(note) * k * t) * np.exp(-t * q)
                    for k, a, q in ((1, 1.0, 5.5), (2, 0.3, 9), (3.01, 0.15, 14))))


def chord(notes, d=1.0):
    return norm(sum(tone(n, d) for n in notes))


def sweep(d, lo, hi):
    """Air moving: noise through a band that glides from lo to hi."""
    n = int(d * R)
    x = noise(n)
    out = np.zeros(n)
    step = 960
    for i in range(0, n - step, step // 2):
        f = lo * (hi / lo) ** (i / n)
        a = max(i - 960, 0)
        seg = filt(x[a:i + step + 960], "bandpass", [f * 0.75, f * 1.35])
        out[i:i + step] += seg[i - a:i - a + step] * np.hanning(step)
    return norm(out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5)


def thud(d=0.5):
    t = tt(d)
    f = 55 + 120 * np.exp(-t * 30)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 9)
    y += 0.6 * filt(noise(len(t)), "bandpass", [150, 1500]) * np.exp(-t * 35)
    return norm(np.tanh(1.5 * y))


def screech(d=0.45):
    """A short tyre chirp: two close tones sliding down through grit."""
    t = tt(d)
    y = np.zeros(len(t))
    for f0 in (1180.0, 1390.0):
        f = f0 * (1 - 0.18 * t / d) * (1 + 0.012 * np.sin(2 * np.pi * 31 * t))
        y += np.sin(2 * np.pi * np.cumsum(f) / R)
    y = y * (0.7 + 0.3 * filt(noise(len(t)), "lowpass", 90) * 6)
    y += 0.7 * filt(noise(len(t)), "bandpass", [900, 3200])
    return norm(y * np.clip(t / 0.03, 0, 1) * np.clip((d - t) / (0.6 * d), 0, 1), 0.01, 0.05)


def brake(d=0.3):
    """A soft brake: a lower, shorter squeal for one car tapping."""
    t = tt(d)
    f = 760 * (1 - 0.25 * t / d)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) + 0.8 * filt(noise(len(t)), "bandpass", [500, 2200])
    return norm(y * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 0.6 * np.exp(-t * 4))


def buzz(d=0.45):
    t = tt(d)
    y = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (110.0, 116.5))
    return norm(filt(y, "lowpass", 900) * np.exp(-t * 4))


def strike():
    """A marker slashing through."""
    t = tt(0.2)
    return norm(filt(noise(len(t)), "bandpass", [1400, 5200]) * np.sin(np.pi * t / 0.2) ** 0.8 * (1 - 0.4 * t / 0.2))


def clap():
    t = tt(0.25)
    y = filt(noise(len(t)), "bandpass", [500, 4200]) * np.exp(-t * 40)
    y += 0.7 * np.sin(2 * np.pi * 210 * t) * np.exp(-t * 28)
    return norm(y)


def rise(d, note):
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(hz(note) * 2 ** (t / d)) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2
    return norm(filt(y, "lowpass", 2500))


def hum(d, f0, f1):
    """Many engines: a low buzzing swell."""
    t = tt(d)
    f = f0 * (f1 / f0) ** (t / d)
    ph = 2 * np.pi * np.cumsum(f) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 9)) + 0.5 * filt(noise(len(t)), "bandpass", [120, 600])
    return norm(filt(y, "lowpass", 900) * np.sin(np.pi * t / d) ** 0.7, 0.05, 0.1)


# ── the picture's own times ──
def onset(run, i, thr=0.15):
    """Sim seconds at which car i first brakes after the tap at 30 s."""
    for ts in np.arange(29.9, 45.0, 0.05):
        if run.run.at(float(ts))[2][i % run.n] > thr:
            return float(ts)
    return None


def inv(knots, ts):
    """Scene time at which a Warp((t, sim) ...) reaches sim time ts."""
    t, s = zip(*knots)
    return float(np.interp(ts, s, t))


ME4 = 24  # S04's followed car


def events():
    bus = np.zeros((N, 2), np.float32)
    log = []

    def put(t, x, level, name, big=False):
        """level: the sound's peak in dB against the voice's speech RMS."""
        if not 0 <= t < END - 0.05:
            return
        spoken = mask[int(t * R):int((t + 0.25) * R)].mean() > 0.4
        if spoken and not big:
            level -= 3.5
        add(bus, t, x, SPEECH_RMS * db(level))
        log.append((t, name))

    def card(t, level=-5, name="card in"):
        put(t, sweep(0.34, 350, 2400), level, name)

    def away(t, level=-7, name="card out"):
        put(t, sweep(0.3, 2200, 400), level, name)

    # S01
    cut = W("B01.1", "and") + 0.02
    put(0.0, thud(), 3, "open", True)
    put(W("B01.1", "added") - 0.05, hum(1.9, 62, 96), -4, "five roll in")
    for j, t in enumerate(H.T_MERGE):
        put(float(t), pop(2 * j), -3, "car joins")
    put(cut, sweep(0.25, 3000, 600), -3, "cut behind")
    for k, t in enumerate((3.15, 3.35, 3.55)):
        put(t, brake(0.28), -4 + k, "brake ripple")
    halt = float(H.ring[0]["t_stop"])
    put(halt - 0.45, screech(0.55), -1, "halt", True)
    put(halt, thud(), 5, "halt thud", True)
    tw = W("B01.2", "wrong") - 0.15
    card(tw)
    five = W("B01.2", "Five")
    for j in range(5):
        put(five + 0.18 * j, pop(2 * j), -4, "+5")
    put(W("B01.2", "little") - 0.1, sweep(0.6, 600, 1500), -6, "needle")
    stop = W("B01.2", "stop")
    put(stop - 0.1, sweep(0.2, 2600, 300), -3, "needle falls")
    put(stop + 0.06, thud(), 5, "STOPPED", True)
    put(stop + 0.47, strike(), -2, "guess struck")
    rw = W("B01.2", "So") + 0.05
    away(rw - 0.05)
    put(rw + 0.1, sweep(W("B02.1") - rw - 0.2, 260, 3200), -3, "rewind")
    for k in range(9):
        put(rw + 0.25 + 0.11 * k, tick(2300 - 130 * k), -7, "count down")
    # S02
    marked, circle = W("B02.1", "marked"), W("B02.1", "circle", end=True)
    put(marked - 0.15, sweep(max(0.8, circle - marked), 1800, 4200), -9, "paint line")
    field_in = circle + 0.3
    card(field_in)
    three = W("B02.1", "three")
    for k in range(3):
        put(three + 0.42 * k, pop(3 * k), -3, "football field")
    away(W("B02.1", "with"))
    for word in ("lights", "corners", "nothing"):
        t = W("B02.1", word)
        put(t - 0.2, pop(4), -5, "sign up")
        put(t + 0.18, strike(), -2, "sign struck")
    t25 = W("B02.2", "25") - 0.2
    put(t25, hum(2.4, 58, 105), -5, "25 stream out")
    for k in range(13):
        put(t25 + 0.28 + 0.15 * k, tick(1100 + 90 * k), -8, "count up")
    rules_in = W("B02.2", "the") - 0.05
    card(rules_in)
    for i, (a, b_) in enumerate(((W("B02.2", "slow") - 0.6, W("B02.2", "steady") + 0.1),
                                 (W("B02.2", "drive", 2) - 0.1, W("B02.2", "safely") + 0.3))):
        put(a, sweep(0.3, 2500, 4500), -11, "rule written")
        put(b_ + 0.08, tick(2100), -3, "check")
        put(b_ + 0.16, tone(81 + 3 * i), -4, "check ding")
    tb3 = W("B02.3")
    away(tb3 - 0.15)
    put(W("B02.3", "worked"), chord((74, 78, 81), 0.9), -7, "it worked")
    now_, ease_, after = W("B02.3", "Now"), W("B02.3", "eased"), W("B02.3", "after")
    card(now_ + 0.1, -8, "meter in")
    r25_ = Ring(RS.Spec(n=25))
    for k, i in enumerate((0, 24, 23, 22, 21)):
        ts = onset(r25_, i, 0.1)
        if ts is None:
            continue
        t = inv(((ease_, 30.0), (ease_ + 1.0, 31.0), (after, 36.4)), ts)
        put(t, brake(0.26), -4 - 2.5 * k, "tap travels")
        put(t + 0.05, tone(76 - 3 * k, 0.4), -6 - 1.5 * k, "meter bar")
    put(after + 0.2, sweep(0.9, 1800, 250), -6, "fades out")
    # S03
    again = W("B03.1", "again")
    card(SCENE0["s03"], -6)
    put(again, clap(), 5, "clapper", True)
    t5 = W("B03.1", "with")
    away(t5 - 0.05)
    for j in range(5):
        put(max(t5 + 0.15, SCENE0["s03"] + 1.4) + 0.17 * j, pop(3 * j), -2, "newcomer")
    put(t5, hum(1.9, 60, 100), -6, "five drive in")
    put(t5 + 1.55, chord((81, 88), 0.6), -5, "YOU")
    put(W("B03.1", "still"), hum(1.8, 55, 110), -6, "all set off")
    less = W("B03.1", "less")
    card(less - 0.55, -8, "room panel")
    put(less + 0.1, sweep(0.7, 2400, 600), -5, "room squeezes")
    card(W("B03.2", "what") - 0.15)
    opts = (W("B03.2", "a", dt=-0.15), W("B03.2", "stay", dt=-0.1), W("B03.2", "or", dt=0.05))
    for i, t in enumerate(opts):
        put(t, tone((74, 78, 81)[i]), -3, "option")
        put(t, pop(4 * i), -6, "option pop")
    q0, q1 = W("B03.2", "stop", end=True) + 0.1, W("B04.1")
    for k in range(int((q1 - q0) / 0.22)):
        put(q0 + 0.22 * k, tick(1500 if k % 3 else 1900), -5, "guess clock")
    # S04
    j0 = W("B04.1")
    put(j0 + 0.45, thud(0.7), 7, "IT JAMS", True)
    put(j0 + 0.45, buzz(), -2, "IT JAMS buzz", True)
    cars_ = W("B04.1", "cars") if any(norm_word(w[0]) == "cars" for w in BY["B04.1"]["words"]) else j0 + 1.4
    away(cars_ - 0.15)
    # your car's halts, as the scene computes them (the picture jolts on each)
    s4 = SCENE0["s04"]
    jb = lambda *a, **k: W("B04.1", *a, **k) - s4  # noqa: E731
    r4 = Ring(RS.Spec(n=30))
    street = Warp((0.0, 132.2), (jb("Cars"), 134.6), (jb("stop"), 136.6), (jb("roll"), 137.8), (jb("stop", 2), 142.9),
                  (jb("nothing"), 143.8), (W("B04.2") - s4 + 0.15, 146.0))
    grid = np.arange(0.0, jb("nothing"), 1 / 30)
    speed = np.array([float(r4.run.at(street(t))[1][ME4]) for t in grid])
    halts = [float(grid[i]) + s4 for i in range(1, len(grid)) if speed[i] < 0.4 <= speed[i - 1]]
    print("S04 halts", [round(x, 2) for x in halts])
    for t in halts:
        put(t - 0.35, screech(0.45), -2, "stop")
        put(t, thud(), 2, "stop thud")
    put(W("B04.1", "roll"), hum(1.4, 55, 100), -6, "roll on")
    noth = W("B04.1", "nothing")
    for k in range(3):
        put(noth - 0.15 + 0.22 * k, pop(4), -6, "sign up")
        put(noth + 0.12 + 0.22 * k, strike(), -3, "sign struck")
    tb2 = W("B04.2")
    card(tb2 - 0.2)
    knot = W("B04.2", "knot")
    put(knot - 0.2, buzz(), -4, "knot marked")
    put(W("B04.2", "backward"), sweep(1.2, 1600, 200), -3, "crawls back")
    rnd = W("B04.2", "round")
    away(rnd - 0.2)
    for k in range(6):
        put(rnd + 0.5 + 0.55 * k, brake(0.22), -9, "knot rolls")
    # S05
    card(W("B05.1", "Each") - 0.35)
    about = W("B05.1", "about")
    put(W("B05.1", "Each") + 0.1, sweep(about - W("B05.1", "Each"), 2600, 700), -8, "gap closes")
    put(about + 0.35, tone(79), -2, "2 m")
    for k in range(2):
        put(about + 0.8 + 0.55 * k, thud(0.3), -4, "stretch beats")
    put(W("B05.1", "That's") + 0.55, thud(), -1, "half a car drops in")
    b2 = W("B05.2")
    away(b2 - 0.2)
    slows, late = W("B05.2", "slows"), W("B05.2", "late")
    card(b2 + 1.9, -9, "pedals in")
    put(slows, brake(0.4), -1, "car ahead brakes")
    put(late - 0.05, brake(0.4), -2, "you brake late")
    put(late, tone(72), -5, "late bracket")
    put(W("B05.2", "room") + 0.5, tone(81), -5, "plenty left")
    fades = W("B05.2", "fades")
    for k in range(5):
        put(fades - 1.1 + 0.22 * k, tone(79 - 3 * k, 0.4), -5 - 1.8 * k, "braking fades")
    put(fades - 0.1, sweep(0.8, 1800, 250), -6, "fades out")
    b3 = W("B05.3")
    put(b3, thud(), 0, "less room", True)
    put(W("B05.3", "same"), brake(0.35), -2, "same tap")
    put(W("B05.3", "closes") + 0.2, sweep(0.6, 700, 2600), -4, "less room left")
    put(W("B05.3", "harder"), screech(0.35), -3, "harder")
    r30_ = Ring(RS.Spec(n=30))
    knots = [(W("B05.3") - 0.05, 28.4), (W("B05.3", "same"), 30.0), (W("B05.3", "late"), 30.95),
             (W("B05.3", "closes") + 0.6, 31.6), (W("B05.3", "harder"), 32.1), (W("B05.3", "driver"), 32.8),
             (W("B05.3", "still"), 33.9), (W("B05.3", "few"), 35.8), (W("B05.3", "stop"), 37.8),
             (W("B05.4") + 0.5, 38.6)]
    for k in range(1, 7):
        ts = onset(r30_, -k, 0.2)
        if ts is None:
            continue
        t = inv(knots, ts)
        put(t, brake(0.3), -8 + k, "brake down the line")
        put(t + 0.05, tone(65 + 2 * k, 0.45), -7 + 0.7 * k, "harder still")
    stop5 = W("B05.3", "stop")
    put(stop5 - 1.1, rise(1.0, 52), -6, "build")
    put(stop5 - 0.4, screech(0.45), -1, "has to stop")
    put(stop5 - 0.3, thud(), 6, "STOP", True)
    b4 = W("B05.4")
    card(b4 + 0.15)
    bit = W("B05.4", "bit")
    for k in range(5):
        put(b4 + 0.45 + k * (bit - b4 - 0.3) / 5, tick(1900 - 180 * k), -5, "step down")
    put(bit + 0.5, strike(), -1, "crossed")
    put(bit + 0.72, strike(), -1, "crossed")
    below, tap, dies = W("B05.4", "Below"), W("B05.4", "tap"), W("B05.4", "dies")
    card(below - 0.1, -8, "rings in")
    put(tap, brake(0.35), -1, "tap ring 25")
    put(dies + 0.2, chord((74, 78, 81), 0.9), -5, "dies out")
    same, jam = W("B05.4", "same"), W("B05.4", "jam", end=True)
    put(same + 0.25, brake(0.35), -1, "tap ring 30")
    put(jam - 1.2, rise(0.75, 50), -6, "grows")
    put(jam - 0.45, thud(0.7), 6, "jam", True)
    put(jam - 0.45, buzz(), -3, "jam buzz", True)
    away(jam + 0.25)
    # S06
    s6 = SCENE0["s06"]
    card(s6 + 0.05)
    for k in range(3):
        put(s6 + 0.5 + 0.35 * k, pop(3 * k), -4, "excuse")
    no = W("B06.1", "No")
    put(no + 0.02, strike(), -1, "struck")
    put(no + 0.22, thud(), 5, "NO", True)
    told = W("B06.1", "They") - 0.2
    away(told)
    for i, word in enumerate(("safely", "speed")):
        put(W("B06.1", word), tick(2100), -3, "check")
        put(W("B06.1", word) + 0.08, tone(81 + 3 * i), -5, "check ding")
    put(W("B06.1", "did") - 0.1, chord((74, 78, 81), 0.9), -6, "they did")
    taps = W("B06.1", "taps")
    put(taps, pop(9), -4, "tap tag")
    put(taps + 0.05, brake(0.45), 0, "the tap", True)
    w25, w30 = W("B06.1", "With") - 0.1, W("B06.1", "With", 2) - 0.1
    put(w25, sweep(0.35, 400, 2200), -5, "25 from above")
    put(W("B06.1", "noticed") - 0.1, chord((76, 83), 0.8), -6, "nobody noticed")
    put(w30, thud(), 1, "30")
    put(w30 + 0.6, sweep(1.4, 2800, 300), -4, "drop onto knot")
    whole = W("B06.1", "whole")
    put(whole + 0.1, screech(0.5), -4, "knot")
    put(whole + 0.15, thud(0.7), 5, "the whole circle", True)
    # S07
    s7 = SCENE0["s07"]
    card(s7 + 0.02)
    for i in range(4):
        put(s7 + 0.45 + 0.24 * i, thud(0.2), -8 + i, "car on plank")
    tipw = W("B07.1", "tipping")
    put(tipw + 0.15, thud(0.3), -3, "fifth car")
    put(W("B07.1", "point"), sweep(0.45, 1600, 200), -2, "plank tips")
    put(W("B07.1", "point") + 0.4, thud(), 4, "tips", True)
    card_out = W("B07.1", "That's") - 0.2
    away(card_out)
    put(W("B07.1", "flow") - 0.1, chord((76, 79, 83), 0.8), -7, "flowing")
    and_, t750 = W("B07.1", "and", 2), W("B07.1", "by", end=True)
    for k in range(10):
        put(and_ + k * (t750 - 0.35 - and_) / 10, tick(2000), -6, "clock")
    put(W("B07.1", "stop") - 0.05, buzz(), -2, "stop and go")
    just, edge = W("B07.1", "Just"), W("B07.1", "over")
    put(just - 0.05, rise(max(0.6, edge - just), 50), -7, "more cars")
    for k in range(4):
        put(just + 0.3 * k, pop(2 * k), -6, "car joins")
    put(edge, thud(0.7), 5, "over the edge", True)
    r = W("B07.2")
    put(r, sweep(0.35, 500, 2400), -5, "to the ramp")
    few = W("B07.2", "few")
    greens = [r + 0.05, r + 0.75, few - 0.05, few + 1.1]
    for g in greens:
        put(g, tone(86, 0.35), -4, "green")
        put(g + 0.15, hum(0.7, 70, 130), -9, "car goes")
    for g in (r + 0.5, r + 1.2, few + 0.45, few + 1.6):
        put(g, tick(900), -7, "red")
    put(W("B07.2", "traffic") + 0.45, pop(9), -4, "YOU")
    put(W("B07.2", "under") - 0.05, chord((74, 78, 81, 86), 1.0), -4, "just under")
    # S08
    away_ = W("B08.1", "five")
    put(SCENE0["s08"] + 0.35, pop(0), -6, "30 cars")
    for k in range(5):
        put(away_ + 0.1 + 0.13 * k, sweep(0.5, 400 + 150 * k, 2600 + 250 * k), -6, "lifted")
        put(away_ + 0.45 + 0.13 * k, pop(2 * k), -4, "count falls")
    flows = W("B08.1", "flows")
    put(flows, chord((74, 78, 81, 86), 1.2), -2, "flows again", True)
    road, slowly, tips = W("B08.1", "A"), W("B08.1", "slowly"), W("B08.1", "It")
    card(road - 0.15)
    for k in range(6):
        put(road + 0.2 + k * (slowly - road) / 6, tick(1200 + 140 * k), -7, "filling")
    put(slowly + 0.22, strike(), -1, "crossed")
    put(slowly + 0.44, strike(), -1, "crossed")
    put(tips - 0.1, sweep(0.35, 1800, 250), -3, "plank tips")
    put(tips + 0.2, thud(0.7), 6, "it tips", True)
    b8 = W("B08.2")
    away(b8 + 0.05)
    put(W("B08.2", "who") - 0.15, pop(0), -4, "question")
    braked, five8 = W("B08.2", "braked"), W("B08.2", "five")
    put(braked - 0.1, brake(0.5), 0, "braked?", True)
    put(braked - 0.1, pop(7), -5, "tag")
    put(five8 - 0.1, pop(12), -5, "tag")
    put(five8, hum(min(1.6, END - five8 - 0.1), 60, 100), -5, "five join")
    put(END - 1.0, rise(0.97, 50), -9, "into the loop")
    return bus, log


# ── music ──
BPM = 104
BEAT = 60 / BPM
STEP = BEAT / 4
# style: kick steps, rim steps, hat every n steps (0 = none), bass (step, semitones, length), keys steps
STYLES = {
    "hook": ((0, 6, 8), (4, 12), 2, ((0, 0, 5), (6, 0, 2), (8, 3, 4), (14, -2, 2)), (2, 10)),
    "walk": ((0, 10), (12,), 2, ((0, 0, 7), (10, 7, 5)), (4, 7, 14)),
    "build": ((0, 8, 11), (4, 12), 2, ((0, 0, 6), (8, 0, 3), (11, 5, 4)), (2, 6, 10, 14)),
    "tense": ((0, 3, 8), (12,), 4, ((0, 0, 8), (8, 1, 4), (12, 0, 4)), ()),
    "clock": ((0, 8), (), 0, ((0, 0, 7), (8, -5, 7)), (6, 14)),
    "drive": ((0, 4, 8, 12), (4, 12), 1, ((0, 0, 3), (3, 0, 3), (6, 12, 2), (8, 0, 3), (11, 3, 3), (14, 5, 2)), (2, 10)),
    "warm": ((0,), (12,), 4, ((0, 0, 12),), (0, 6, 10)),
}
MINOR, MAJOR = (0, 3, 7), (0, 4, 7)


def music():
    ret = END - 2 * 4 * BEAT  # two whole bars ending on the seam
    # (from, to, style, root MIDI, chord)
    blocks = [
        (0.0, W("B01.2", "wrong") - 0.15, "hook", 38, MINOR),
        (W("B01.2", "wrong") - 0.15, W("B01.2", "stop") - 0.5, "walk", 41, MAJOR),
        (W("B01.2", "stop") + 0.06, W("B02.1"), "tense", 38, MINOR),
        (W("B02.1"), W("B02.2", "25") - 0.2, "walk", 43, MAJOR),
        (W("B02.2", "25") - 0.2, W("B02.3", "Now"), "build", 41, MAJOR),
        (W("B02.3", "Now"), W("B03.1"), "warm", 43, MAJOR),
        (W("B03.1", "again"), W("B03.2"), "build", 38, MINOR),
        (W("B03.2"), W("B04.1") - 0.35, "clock", 36, MINOR),
        (W("B04.1") + 0.45, W("B04.2"), "tense", 36, MINOR),
        (W("B04.2"), W("B05.1"), "tense", 39, MINOR),
        (W("B05.1"), W("B05.3"), "clock", 41, MAJOR),
        (W("B05.3"), W("B05.3", "stop") - 0.7, "build", 38, MINOR),
        (W("B05.4"), W("B05.4", "Past") - 0.1, "walk", 41, MAJOR),
        (W("B05.4", "Past"), W("B06.1"), "tense", 38, MINOR),
        (W("B06.1"), W("B06.1", "No"), "clock", 40, MINOR),
        (W("B06.1", "No") + 0.22, W("B06.1", "With", 2) - 0.1, "walk", 43, MAJOR),
        (W("B06.1", "With", 2) - 0.1, W("B07.1"), "drive", 36, MINOR),
        (W("B07.1"), W("B07.1", "over") - 0.1, "build", 41, MAJOR),
        (W("B07.1", "over"), W("B07.2"), "tense", 38, MINOR),
        (W("B07.2"), W("B08.1", "flows") - 0.4, "walk", 43, MAJOR),
        (W("B08.1", "flows"), W("B08.1", "It") - 0.3, "warm", 41, MAJOR),
        (W("B08.1", "It") + 0.2, ret, "tense", 38, MINOR),
        (ret, END, "hook", 38, MINOR),
    ]
    bus = np.zeros((N + 2 * R, 2), np.float32)
    K, Rm = kick(), rim()
    hats = [hat(0.05), hat(0.035), hat(0.08), hat(0.04)]
    lines = sorted(b["start"] for b in BEATS)
    moves = (0, -2, 3, -4)
    for t0, t1, style, root, triad in blocks:
        kicks, rims, every, bass, keys = STYLES[style]
        part = np.zeros_like(bus)
        move, k = 0, 0
        while (t := t0 + k * STEP) < t1 - 0.04:
            s = k % 16
            if s == 0 and style != "hook":  # a new spoken line moves the harmony at the next bar
                move = moves[sum(t0 + 2 * STEP < x <= t + 2 * STEP for x in lines) % 4]
            if s in kicks:
                add(part, t, K, db(-3 if s == 0 else -7))
            if s in rims:
                add(part, t, Rm, db(-9))
            if every and k % every == 0:
                add(part, t, hats[k % 4], db(-14 if s % 4 == 2 else -19))
            if style == "clock" and s % 4 == 2:
                add(part, t, woodblock(84 if s % 8 == 2 else 79), db(-13))
            for at, semi, ln in bass:
                if s == at:
                    add(part, t, low(root + move + semi, ln * STEP), db(-6))
            if s in keys:
                for j, iv in enumerate(triad):
                    add(part, t + 0.008 * j, key(root + move + 24 + iv, 3.2 * STEP), db(-17))
            if s == 0 and style in ("warm", "tense", "clock"):
                d = min(16 * STEP, t1 - t)
                if d > 0.6:
                    add(part, t, pad([root + move + 12 + iv for iv in triad], d), db(-19))
            if style == "build":  # the hats double as the part goes on
                p = (t - t0) / max(t1 - t0, 1e-6)
                if p > 0.55 and k % 2 == 1:
                    add(part, t, hats[1], db(-22 + 8 * p))
            if style not in ("warm", "clock") and t1 < END and t1 - 3 * STEP - 0.04 <= t:
                add(part, t, Rm, db(-15 + 3 * (3 - (t1 - t) / STEP)))
            k += 1
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        tail = len(bus) - z if t1 >= END else 0
        gate[a:z + tail] = 1
        if not tail:
            f = int(0.04 * R)
            gate[z - f:z] = np.linspace(1, 0, f)
        bus += part * gate[:, None]
    for hit, note in ((W("B01.2", "stop") + 0.06, 50), (W("B04.1") + 0.45, 48), (W("B05.3", "stop") - 0.3, 50),
                      (W("B08.1", "It") + 0.2, 50)):
        add(bus, hit - 1.0, rise(0.82, note), db(-9))
    # a little room, the last bar's tail wrapping into frame 0
    ir = noise(int(0.6 * R)) * np.exp(-tt(0.6) * 8)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = bus + 0.1 * np.stack([fftconvolve(bus[:, c], ir)[:len(bus)] for c in range(2)], 1).astype(np.float32)
    out = wet[:N].copy()
    out[:len(wet) - N] += wet[N:]
    return out.astype(np.float32), blocks


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    time = np.arange(N) / R
    bed, blocks = music()
    sel = (mask > 0) & (np.abs(bed).max(1) > 1e-4)
    bed *= db(VOICE_L - 15.0 - mix.lufs(bed[sel]))
    # forward in the pauses and for the first beat
    lift = db(5.0) ** (1 - DUCK)
    lift = np.maximum(lift, 1 + (db(3.0) - 1) * np.clip((1.2 - time) / 0.4, 0, 1))
    bed *= lift[:, None]
    fx, log = events()
    fx = filt(fx, "lowpass", 7500).astype(np.float32)
    full = voice + bed + fx
    raw, wav = OUT / "raw.wav", OUT / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    # plain gain into a true-peak limiter (no dynamic loudness riding), corrected once
    gain = -14.0 - mix.lufs(full)
    for _ in range(3):
        subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                        f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=3:release=60"
                        f":level=disabled,aresample={R}", "-c:a", "pcm_f32le", str(wav)], check=True)
        gain += -14.0 - mix.lufs(mix.decode_stereo(wav))
    mixed = VD / "build" / PROFILE / "mixed.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(VD / "build" / PROFILE / "stitched.mp4"), "-i", str(wav),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                    "-ac", "2", str(mixed)], check=True)
    spoken = mask > 0.5
    print("(LUFS, peak)", mix.true_peak(mixed))
    for label, x in (("music", bed), ("effects", fx)):
        s = spoken & (np.abs(x).max(1) > 1e-4)
        print(f"{label} under speech {VOICE_L - mix.lufs(x[s]):.1f} dB, above 200 Hz "
              f"{VOICE_L - mix.lufs(filt(x, 'highpass', 200)[s]):.1f} dB")
    print("music first 50 ms peak", round(float(np.abs(bed[:R // 20]).max()), 3), "overall", round(float(np.abs(bed).max()), 3))
    print(len(log), "event sounds")
    (OUT / "events.txt").write_text("".join(f"{t:7.2f}  {n}\n" for t, n in sorted(log)))
    raw.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-lavfi",
                    "showspectrumpic=s=2000x700:scale=log:fscale=log:legend=1", str(OUT / "spectrum.png")], check=True)
