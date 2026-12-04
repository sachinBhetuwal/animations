"""Optimized 150 BPM four-on-the-floor event-timed soundtrack for beaker-scale.

Synthesizes a driving 150 BPM beat from frame 0 that shifts feel with each section and
returns to the intro rush at the end for a seamless loop, plus event-timed SFX synced to
word timestamps in board/beat_timings.json.

    PYTHONPATH=/home/sachin/Projects/animations ~/.local/share/uv/tools/manimgx/bin/python \
        videos/beaker-scale/sound/soundtrack_optimized.py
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
VD = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kit import ffmpeg, mix  # noqa: E402

R = mix.RATE


def _load_beats() -> list[dict]:
    raw = json.loads((VD / "board" / "beat_timings_optimized.json").read_text())
    out = []
    for b in raw:
        ws, last = [], b["start"]
        for w, a, e in b["words"]:
            a = last if a is None else float(a)
            e = a + 0.2 if e is None else float(e)
            ws.append([w, a, e])
            last = e
        out.append({**b, "words": ws})
    return out


BEATS = _load_beats()
BY = {b["beat"]: b for b in BEATS}
rng = np.random.default_rng(7)


def W(bid: str, word: str | None = None, nth: int = 1, end: bool = False, dt: float = 0.0) -> float:
    """Global time of a beat, or of a word in it (with safe fallback to beat start)."""
    if word is None:
        return float(BY[bid]["start"]) + dt
    target = mix._norm(word)
    hits = [w for w in BY[bid]["words"] if mix._norm(w[0]) == target]
    if len(hits) >= nth:
        return float(hits[nth - 1][2 if end else 1]) + dt
    return float(BY[bid]["start"]) + dt


def db(x: float) -> float:
    return 10 ** (x / 20)


def tt(d: float) -> np.ndarray:
    return np.arange(max(int(d * R), 1)) / R


def filt(x: np.ndarray, kind: str, hz_val, order: int = 2) -> np.ndarray:
    return sosfiltfilt(butter(order, hz_val, kind, fs=R, output="sos"), x, axis=0)


def _fade(y: np.ndarray, fi: float, fo: float) -> np.ndarray:
    y = y.copy()
    n = len(y)
    if fi > 0:
        k = min(int(fi * R), n)
        if k > 0:
            y[:k] *= np.linspace(0, 1, k)[:, None]
    if fo > 0:
        k = min(int(fo * R), n)
        if k > 0:
            y[-k:] *= np.linspace(1, 0, k)[:, None]
    return y


def norm(y: np.ndarray, fi: float = 0.002, fo: float = 0.012) -> np.ndarray:
    y = np.stack([y, y], 1) if y.ndim == 1 else y
    y = y / (np.abs(y).max() + 1e-9)
    return _fade(y.astype(np.float32), fi, fo)


def noise(n: int) -> np.ndarray:
    return rng.standard_normal(n)


def hz(m: float) -> float:
    return 440.0 * 2 ** ((m - 69) / 12)


def add(bus: np.ndarray, t: float, y: np.ndarray, g: float) -> None:
    i = int(round(t * R))
    if i >= len(bus) or i + len(y) <= 0:
        return
    if i < 0:
        y, i = y[-i:], 0
    k = min(len(y), len(bus) - i)
    bus[i:i + k] += y[:k] * g


# ── instruments ──
def kick() -> np.ndarray:
    t = tt(0.4)
    f = 47 + 120 * np.exp(-t * 34)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 9)
    y += 0.2 * filt(noise(len(t)), "highpass", 1500) * np.exp(-t * 260)
    return norm(np.tanh(1.7 * y))


def hat(d: float = 0.05) -> np.ndarray:
    t = tt(d)
    return norm(filt(noise(len(t)), "highpass", 6500) * np.exp(-t * 3.5 / d))


def clap_snare() -> np.ndarray:
    t = tt(0.22)
    n = filt(noise(len(t)), "bandpass", [1100, 6500])
    env = sum(np.where(t >= d, np.exp(-(t - d) * 90), 0) for d in (0.0, 0.011, 0.022)) + 0.7 * np.exp(-t * 22)
    y = n * env * 0.7 + 0.8 * np.sin(2 * np.pi * np.cumsum(185 + 90 * np.exp(-t * 60)) / R) * np.exp(-t * 28)
    return norm(np.tanh(1.4 * y))


def saw(f: float, t: np.ndarray, harmonics: int = 14) -> np.ndarray:
    return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, harmonics + 1) if f * k < 9000)


def low(note: float, d: float) -> np.ndarray:
    t = tt(d)
    f = hz(note)
    bright = filt(saw(f, t), "lowpass", 1500)
    y = np.sin(2 * np.pi * f * t) + 0.9 * bright * np.exp(-t * 14) + 0.35 * filt(bright, "lowpass", 600)
    return norm(np.tanh(1.6 * y) * np.exp(-t * 3.5) * np.clip((d - t) / 0.02, 0, 1), 0.003, 0.012)


def stab(note: float, d: float = 0.14) -> np.ndarray:
    t = tt(d)
    y = sum(saw(hz(note) * (1 + c), t) for c in (-0.006, 0.0, 0.006))
    return norm(filt(y, "lowpass", 3800) * np.exp(-t * 16) * np.clip((d - t) / 0.02, 0, 1), 0.003, 0.015)


def pad(notes: list[float], d: float) -> np.ndarray:
    t = tt(d)
    y = sum(np.sin(2 * np.pi * hz(n) * (1 + c) * t + n) for n in notes for c in (-0.002, 0.002))
    env = np.clip(t / 0.5, 0, 1) * np.clip((d - t) / 0.5, 0, 1)
    return norm(y * env, 0.05, 0.1)


# ── event sounds ──
def tick(f: float = 1700) -> np.ndarray:
    t = tt(0.06)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 120) + 0.4 * noise(len(t)) * np.exp(-t * 420))


def pop(step: int = 0) -> np.ndarray:
    t = tt(0.15)
    f = 340 * 2 ** (step / 12) * (1 + 0.8 * np.clip(t / 0.045, 0, 1))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 30))


def tone(note: float, d: float = 0.6) -> np.ndarray:
    t = tt(d)
    return norm(sum(a * np.sin(2 * np.pi * hz(note) * k * t) * np.exp(-t * q)
                    for k, a, q in ((1, 1.0, 5.5), (2, 0.3, 9), (3.01, 0.15, 14))))


def chord(notes: tuple[float, ...], d: float = 1.0) -> np.ndarray:
    return norm(sum(tone(n, d) for n in notes))


def sweep(d: float, lo: float, hi: float) -> np.ndarray:
    n = max(int(d * R), 1024)
    x = noise(n)
    out = np.zeros(n)
    step = 960
    for i in range(0, n - step, step // 2):
        f = lo * (hi / lo) ** (i / n)
        a = max(i - 960, 0)
        seg = filt(x[a:i + step + 960], "bandpass", [max(f * 0.75, 40.0), min(f * 1.35, 18000.0)])
        out[i:i + step] += seg[i - a:i - a + step] * np.hanning(step)
    return norm(out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5)


def thud(d: float = 0.5) -> np.ndarray:
    t = tt(d)
    f = 55 + 120 * np.exp(-t * 30)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 9)
    y += 0.6 * filt(noise(len(t)), "bandpass", [150, 1500]) * np.exp(-t * 35)
    return norm(np.tanh(1.5 * y))


def strike() -> np.ndarray:
    t = tt(0.2)
    return norm(filt(noise(len(t)), "bandpass", [1400, 5200]) * np.sin(np.pi * t / 0.2) ** 0.8 * (1 - 0.4 * t / 0.2))


def rise(d: float, note: float) -> np.ndarray:
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(hz(note) * 2 ** (t / d)) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2
    return norm(filt(y, "lowpass", 2500))


def drop() -> np.ndarray:
    """Water droplet plop."""
    t = tt(0.22)
    return norm(np.sin(2 * np.pi * (380 * t + 1500 * t * t)) * np.exp(-t * 18))


def knock() -> np.ndarray:
    """Heavy balance-beam stop knock."""
    t = tt(0.5)
    return norm((np.sin(2 * np.pi * 95 * t) + 0.4 * np.sin(2 * np.pi * 231 * t)) * np.exp(-t * 11))


# ── 150 BPM music engine ──
BPM = 150
BEAT = 60 / BPM
STEP = BEAT / 4
FOUR, BACK = (0, 4, 8, 12), (4, 12)
PUMP = ((0, 0, 2), (2, 0, 2), (4, 12, 2), (6, 0, 2), (8, 0, 2), (10, 0, 2), (12, 12, 2), (14, 7, 2))
OFF = ((2, 0, 2), (6, 0, 2), (10, 0, 2), (14, 12, 2))
STYLES = {
    "rush": (FOUR, BACK, 1, (2, 6, 10, 14), PUMP, (0, 3, 6, 10)),
    "drive": (FOUR, BACK, 1, (2, 10), PUMP, (3, 11)),
    "walk": (FOUR, BACK, 2, (14,), OFF, (3, 10)),
    "build": (FOUR, BACK, 2, (6, 14), PUMP, (3, 6, 11)),
    "tense": ((0, 3, 8, 11), (12,), 2, (), ((0, 0, 3), (3, 0, 3), (8, 1, 3), (11, 0, 4)), ()),
    "clock": ((0, 8), (12,), 1, (), ((0, 0, 2), (3, 0, 2), (8, -5, 2), (11, -5, 2)), ()),
    "warm": (FOUR, (12,), 2, (2, 10), OFF, (0,)),
}
MINOR, MAJOR = (0, 3, 7), (0, 4, 7)


def _music(n: int, dur: float) -> np.ndarray:
    blocks = [
        (0.0, W("B02.1"), "rush", 38, MINOR),
        (W("B02.1"), W("B03.1") - 0.15, "clock", 36, MINOR),
        (W("B03.1"), W("B03.2"), "drive", 41, MAJOR),
        (W("B03.2"), W("B03.3"), "walk", 43, MAJOR),
        (W("B03.3"), W("B03.4"), "build", 41, MAJOR),
        (W("B03.4"), W("B04.1"), "warm", 43, MAJOR),
        (W("B04.1"), W("B04.2"), "drive", 38, MINOR),
        (W("B04.2"), W("B05.1") - 0.2, "clock", 36, MINOR),
        (W("B05.1"), W("B05.2"), "tense", 38, MINOR),
        (W("B05.2"), W("B05.2", "only"), "walk", 41, MAJOR),
        (W("B05.2", "only"), W("B06.1"), "warm", 43, MAJOR),
        (W("B06.1"), dur, "rush", 38, MINOR),
    ]
    bus = np.zeros((n + 2 * R, 2), np.float32)
    k_hit, cl_hit = kick(), clap_snare()
    hats = [hat(0.035), hat(0.022), hat(0.045), hat(0.022)]
    opened = hat(0.16)
    lines = sorted(b["start"] for b in BEATS)
    moves = (0, -2, 3, -4)
    for t0, t1, style, root, triad in blocks:
        if t1 <= t0 + 0.05:
            continue
        kicks, claps, every, opens, bass, stabs = STYLES[style]
        intro = style == "rush"
        part = np.zeros_like(bus)
        move, k = 0, 0
        while (t := t0 + k * STEP) < t1 - 0.04:
            s = k % 16
            if s == 0:
                if intro:
                    move = (0, 0, -2, 3)[(k // 16) % 4]
                else:
                    move = moves[sum(t0 + 2 * STEP < x <= t + 2 * STEP for x in lines) % 4]
            if s in kicks:
                add(part, t, k_hit, db(-2 if s == 0 else -4))
            if s in claps:
                add(part, t, cl_hit, db(-6 if intro else -9))
            if every and k % every == 0:
                accent = -13 if s % 4 == 2 else -16 if s % 2 == 0 else -20
                add(part, t, hats[k % 4], db(accent + (2 if intro else 0)))
            if s in opens:
                add(part, t, opened, db(-14 if intro else -18))
            for at, semi, ln in bass:
                if s == at:
                    add(part, t, low(root + move + semi, ln * STEP * 0.9), db(-10 if s in kicks else -6))
            if s in stabs:
                for iv in triad:
                    add(part, t, stab(root + move + 24 + iv), db(-15 if intro else -19))
            if s == 0 and style in ("warm", "tense"):
                d = min(16 * STEP, t1 - t)
                if d > 0.6:
                    add(part, t, pad([root + move + 12 + iv for iv in triad], d), db(-19))
            if style == "build":
                p = (t - t0) / max(t1 - t0, 1e-6)
                if p > 0.55 and k % 2 == 1:
                    add(part, t, hats[1], db(-22 + 8 * p))
            if style != "clock" and t1 < dur and t1 - 4 * STEP - 0.04 <= t:
                near_ = 4 - (t1 - t) / STEP
                add(part, t, cl_hit, db(-17 + 3 * near_))
                add(part, t + STEP / 2, cl_hit, db(-16 + 3 * near_))
            k += 1
        a, z = int(t0 * R), min(int(t1 * R), n)
        gate = np.zeros(len(bus), np.float32)
        tail = len(bus) - z if t1 >= dur else 0
        gate[a:z + tail] = 1
        if not tail and z - a > int(0.04 * R):
            f = int(0.04 * R)
            gate[z - f:z] = np.linspace(1, 0, f)
        bus += part * gate[:, None]
    ir = noise(int(0.6 * R)) * np.exp(-tt(0.6) * 8)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = bus + 0.1 * np.stack([fftconvolve(bus[:, c], ir)[:len(bus)] for c in range(2)], 1).astype(np.float32)
    out = wet[:n].copy()
    wrap = min(len(wet) - n, n)
    out[:wrap] += wet[n:n + wrap]
    return out.astype(np.float32)


def _events(n: int, dur: float, mask: np.ndarray, speech_rms: float) -> tuple[np.ndarray, list[tuple[float, str]]]:
    bus = np.zeros((n, 2), np.float32)
    log = []

    def put(t: float, x: np.ndarray, level: float, name: str, big: bool = False) -> None:
        if not 0 <= t < dur - 0.05:
            return
        spoken = mask[int(t * R):min(int((t + 0.25) * R), n)].mean() > 0.4
        if spoken and not big:
            level -= 3.5
        add(bus, t, x, speech_rms * db(level))
        log.append((t, name))

    put(0.0, thud(), 2.0, "open", True)
    put(0.27, drop(), -1.0, "finger dip hook", True)
    put(W("B01.2", "number") - 0.1, rise(0.55, 65), -7.0, "hook suspense riser")

    put(W("B02.1", "never") - 0.05, sweep(0.24, 900, 2600), -5.0, "paper cutout snap")
    put(W("B03.1", "finger"), drop(), -1.0, "finger dip", True)

    t_up = W("B03.1", "up")
    for k in range(4):
        put(t_up + 0.14 * k, tick(1200 + 180 * k), -5.0, "LCD climb")

    # S03.2: Marker Notebook (empty plastic bottle)
    put(W("B03.2", "Here's") - 0.05, sweep(0.30, 350, 2200), -5.0, "to notebook bottle")
    put(W("B03.2", "bottle"), drop(), -3.0, "bottle plop")
    put(W("B03.2", "push", 2) - 0.04, thud(0.26), -2.5, "bottle push down", True)
    put(W("B03.2", "scale"), chord((72, 76, 79), 0.5), -5.0, "scale ping")

    # S03.3: Dark-Slate Blueprint (lifting water against gravity)
    put(W("B03.3", "Why?") - 0.05, tick(2100), -4.0, "blueprint cut click")
    put(W("B03.3", "lift") - 0.05, rise(0.65, 58), -6.5, "lifting water swell")
    put(W("B03.3", "Gravity"), thud(0.28), -2.5, "gravity thud", True)
    put(W("B03.3", "weight") - 0.08, chord((74, 78, 81), 0.6), -4.5, "equal weight lock")

    # S03.4: Split-Screen Bridge + 3D finger push
    put(W("B03.4") - 0.05, sweep(0.26, 500, 2400), -5.0, "split-screen snap")
    put(W("B03.4", "pushes"), thud(0.28), -2.0, "finger pushes down")
    put(W("B03.4", "scale"), chord((74, 78, 81), 0.7), -5.0, "readout climbs")

    # S04: Two glasses
    put(W("B04.1") - 0.08, sweep(0.35, 350, 2400), -5.0, "to two glasses")
    put(W("B04.1", "ping-pong"), pop(3), -4.5, "ping-pong pop")
    put(W("B04.1", "steel"), tone(84, 0.45), -5.0, "steel ring")

    for i, word in enumerate(("left", "right", "level")):
        t = W("B04.2", word)
        put(t, tone((74, 78, 81)[i], 0.45), -4.0, f"option {word}")
        put(t, pop(4 * i), -5.0, f"option {word} pop")

    q0 = W("B04.2", "level", end=True) + 0.06
    q1 = W("B05.1") - 0.05
    for k in range(max(int((q1 - q0) / 0.22), 0)):
        put(q0 + 0.22 * k, tick(1500 if k % 3 else 1900), -5.0, "guess clock")

    # S05: Let go + blueprint + cancel + editorial card
    t_steel = W("B05.1", "steel")
    put(t_steel, knock(), 3.0, "balance knock", True)
    put(t_steel, thud(0.45), 4.0, "steel drops", True)
    put(W("B05.1", "trick") - 0.05, tick(2000), -4.5, "steel blueprint cut")
    put(W("B05.1", "wire"), tone(86, 0.35), -5.0, "wire ping")

    put(W("B05.2") - 0.08, sweep(0.3, 400, 2200), -5.5, "to system notebook")
    put(W("B05.2", "standing") - 0.1, sweep(0.30, 500, 2400), -5.0, "shoelace tug")
    t_cancel = W("B05.2", "cancels")
    put(t_cancel - 0.15, pop(5), -4.5, "red arrows appear")
    put(t_cancel, strike(), -1.0, "cancel X 1", True)
    put(t_cancel + 0.18, strike(), -1.0, "cancel X 2", True)
    put(W("B05.2", "only") - 0.06, sweep(0.28, 600, 2400), -5.0, "editorial compare card")

    # S06: Your turn + loop
    put(W("B06.1") - 0.08, sweep(0.32, 2200, 450), -5.0, "back to kitchen scale")
    put(dur - 0.9, rise(0.85, 50), -9.0, "into the loop")
    return bus, log


def build_master(dur: float, out_wav: Path) -> dict:
    """Build and master the optimized stereo soundtrack to -14 LUFS / <= -1.5 dBTP."""
    n = int(round(dur * R))
    voice = mix.decode_stereo(VD / "sound" / "audition" / "Puck_optimized" / "take.wav")
    if len(voice) < n:
        voice = np.pad(voice, ((0, n - len(voice)), (0, 0)))
    else:
        voice = voice[:n]

    mask, _ = mix.speech_mask(BEATS, n)
    duck = mix.ramp(mask, 0.2, 0.45)
    voice_l = mix.lufs(voice[mask > 0])
    speech_rms = float(np.sqrt(np.mean(voice[mask > 0] ** 2)))

    time = np.arange(n) / R
    bed = _music(n, dur)
    sel = (mask > 0) & (np.abs(bed).max(1) > 1e-4)
    bed *= db(voice_l - 14.0 - mix.lufs(bed[sel]))
    lift = db(4.5) ** (1 - duck)
    lift = np.maximum(lift, 1 + (db(2.5) - 1) * np.clip((1.5 - time) / 0.4, 0, 1))
    bed *= lift[:, None]

    fx, log = _events(n, dur, mask, speech_rms)
    fx = filt(fx, "lowpass", 7500).astype(np.float32)

    full = voice + bed + fx
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    raw = out_wav.with_name(out_wav.stem + "_raw.wav")
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")

    gain = -14.0 - mix.lufs(full)
    for _ in range(3):
        subprocess.run(
            [ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
             f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={db(-1.8):.4f}:attack=3:release=60"
             f":level=disabled,aresample={R}", "-c:a", "pcm_f32le", str(out_wav)],
            check=True,
        )
        gain += -14.0 - mix.lufs(mix.decode_stereo(out_wav))
    raw.unlink(missing_ok=True)

    lufs_val, tp_val = mix.true_peak(out_wav)
    spoken = mask > 0.5
    music_under = voice_l - mix.lufs(bed[spoken & (np.abs(bed).max(1) > 1e-4)])
    fx_under = voice_l - mix.lufs(fx[spoken & (np.abs(fx).max(1) > 1e-4)])
    first_50ms = round(float(np.abs(bed[:R // 20]).max()), 3)
    print(f"[soundtrack_optimized] (LUFS={lufs_val:.2f}, TP={tp_val:.2f} dBTP)")
    print(f"  music under speech: {music_under:.1f} dB | fx under speech: {fx_under:.1f} dB")
    print(f"  music first 50 ms peak: {first_50ms} | {len(log)} event sounds")
    return {
        "lufs": lufs_val,
        "true_peak": tp_val,
        "music_under_db": music_under,
        "fx_under_db": fx_under,
        "first_50ms_peak": first_50ms,
        "event_count": len(log),
    }


if __name__ == "__main__":
    info = sf.info(VD / "sound" / "audition" / "Puck_optimized" / "take.wav")
    last_w = [w for w in BEATS[-1]["words"] if w[2] is not None][-1][2]
    dur_default = round(min(info.duration + 0.3, last_w + 0.25) * 30) / 30
    build_master(dur_default, VD / "build" / "master_optimized.wav")
