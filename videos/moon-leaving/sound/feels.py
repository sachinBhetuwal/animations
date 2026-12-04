"""Three different feels for the soundtrack (user 2026-11-30: v1 sounded like a rock beat). No drum
kit. Same story blocks and the same event sounds as soundtrack.py. Audio only, to build/sound_test/.

    PYTHONPATH=<animations> python videos/moon-leaving/sound/feels.py [seconds|full] [A B C]
"""
from __future__ import annotations

import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve, lfilter

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import soundtrack as S  # noqa: E402
from soundtrack import N, R, add, db, edge, ffmpeg, filt, hz, mix, norm, tt  # noqa: E402

END = N / R
rng = np.random.default_rng(31)
LEVEL = {"thin": 0, "guess": 1, "walk": 1, "tide": 2, "hook": 2, "drive": 3}
CHORD = {35: (34, (0, 7, 11, 14, 16)), 36: (36, (0, 7, 14, 16, 19)), 38: (38, (0, 7, 14, 15, 19)),
         40: (40, (0, 7, 10, 15, 19)), 41: (41, (0, 7, 11, 16, 19)), 43: (43, (0, 7, 10, 15, 17))}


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


def keys(note, d=1.4):
    """A soft electric piano."""
    t = tt(d)
    f = hz(note)
    y = np.sin(2 * np.pi * f * t + 0.9 * np.exp(-t * 4) * np.sin(2 * np.pi * f * t))
    y += 0.18 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 18)
    return norm(y * np.exp(-t * 2.0) * (1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)) * edge(len(t), 0.006, 0.15))


def pluck(note, d=0.5, damp=0.994):
    """A plucked string (Karplus-Strong)."""
    p = int(round(R / hz(note)))
    n = len(tt(d))
    x = np.zeros(n)
    x[:p] = filt(rng.uniform(-1, 1, p * 4).astype(np.float32), "lowpass", 3500)[:p]
    a = np.zeros(p + 2)
    a[0], a[p], a[p + 1] = 1, -damp / 2, -damp / 2
    return norm(lfilter([1.0], a, x) * edge(n, 0.002, 0.08))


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


def clap():
    t = tt(0.22)
    y = filt(rng.standard_normal(len(t)).astype(np.float32), "bandpass", [900, 3200])
    env = sum(np.exp(-np.clip(t - o, 0, None) * 70) * (t >= o) for o in (0.0, 0.012, 0.026))
    return norm(y * env * edge(len(t), 0.001, 0.05))


def wood(note):
    t = tt(0.09)
    return norm((np.sin(2 * np.pi * hz(note) * t) + 0.5 * np.sin(2 * np.pi * hz(note) * 2.7 * t)) * np.exp(-t * 60)
                * edge(len(t), 0.001, 0.02))


# ── the three feels: each fills one 16-step bar of a block ─────────────────────────────────
def tide_bar(part, t, step, root, lv, bar, steps):
    """A · slow and oceanic: breathing pads, a kalimba figure, a heartbeat, the sea itself."""
    low, ch = CHORD[root]
    add(part, t, pad([low + 12 + i for i in ch[:4]], steps * step + 0.5, 1100, 0.7), db(-9))
    add(part, t, sub(low, steps * step * 0.9, 0.8), db(-7))
    if bar % 2 == 0:
        add(part, t - 0.3, S.surf(steps * step * 1.7, 0.4), db(-17))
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


def night_bar(part, t, step, root, lv, bar, steps):
    """B · late-night lo-fi: soft keys, a round bass, a lazy swung pulse."""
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
            add(part, sw(s), shaker(), db(-16 if s % 4 else -21))
    if lv >= 2:
        for s, g in ((0, -4), (10, -8)):
            if s < steps:
                add(part, sw(s), thump(55, 0.3), db(g))
        for s in (4, 12):
            if s < steps:
                add(part, sw(s), clap(), db(-17))
    if lv >= 3:
        for k, s in enumerate((2, 5, 11, 14)):
            if s < steps:
                add(part, sw(s), kalimba(low + 36 + ch[(k + bar) % 5], 0.6), db(-16), 0.4)


def wonder_bar(part, t, step, root, lv, bar, steps):
    """C · curious and cinematic: a plucked-string figure like clockwork over low strings."""
    low, ch = CHORD[root]
    add(part, t, pad([low, low + 12, low + 12 + ch[1]], steps * step + 0.35, 700, 0.35), db(-10))
    order = (0, 1, 3, 1, 2, 1, 4, 1)
    every = {0: 8, 1: 4, 2: 2, 3: 1}[lv]
    for s in range(0, steps, every):
        k = s // every
        add(part, t + s * step, pluck(low + 24 + ch[order[(k + bar) % 8]], 0.55), db(-6 if s % 4 == 0 else -11),
            0.4 if k % 2 else -0.4)
    add(part, t, pluck(low + 12, 1.2, 0.996), db(-5))
    if lv >= 1:
        for s in range(0, steps, 4):
            add(part, t + s * step, wood(86 if s % 8 == 0 else 81), db(-17))
    if lv >= 2:
        add(part, t, thump(41, 0.6), db(-5))
        add(part, t + 10 * step, pad([low + 24 + ch[2], low + 24 + ch[3]], 6 * step, 2600, 0.25), db(-16))


FEELS = {"A": ("tide", 72, tide_bar), "B": ("night", 82, night_bar), "C": ("wonder", 104, wonder_bar)}


def music(feel):
    _, bpm, bar_fn = FEELS[feel]
    step = 60 / bpm / 4
    _, blocks = S.music()  # the story blocks (word timings), shared with v1
    bus = np.zeros((N + 3 * R, 2), np.float32)
    for t0, t1, style, root, _tune in blocks:
        part = np.zeros_like(bus)
        t, bar = t0, 0
        while t < t1 - 0.3:
            steps = int(min(16, max(2, np.ceil((t1 - t) / step))))
            bar_fn(part, t, step, root, LEVEL[style], bar, steps)
            t, bar = t + 16 * step, bar + 1
        # blocks cross-fade (no hard stops: that is what read as a band playing)
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        pre, tail = min(a, int(0.3 * R)), int(0.25 * R)
        gate[a - pre:a] = np.linspace(0, 1, pre)
        gate[a:z] = 1
        gate[z:z + tail] = np.linspace(1, 0, tail)
        bus += part * gate[:, None]
    # the reveals: a soft swell into a deep bloom
    for beat, word, note in (("B01.2", "Sun", 62), ("B03.1", "sea", 62), ("B02.2", "moved", 57),
                             ("B03.2", "bulges", 65), ("B04.2", "forward", 65), ("B04.2", "wins", 67),
                             ("B05.2", "it", 67)):
        hit = S.W(beat, word)
        big = word == "sea"
        add(bus, hit - 1.1, S.swept(1.1, 300, 2600, shape="in"), db(-19))
        add(bus, hit, thump(38, 1.4), db(-2 if big else -8))
        add(bus, hit, pad([note - 12, note - 5, note + 2, note + 4], 2.2, 3000, 0.08), db(-7 if big else -13))
    wet = S.room(bus, 1.8, {"A": 0.35, "B": 0.14, "C": 0.24}[feel])
    out = wet[:N].copy()
    out[: len(wet) - N] += wet[N:]
    return out.astype(np.float32)


def render(feel, secs):
    time = np.arange(N) / R
    mask = np.zeros(N, np.float32)
    for b in S.BEATS:
        for word in b["words"]:
            mask[int(max(word[1] - 0.06, 0) * R):int((word[2] + 0.12) * R)] = 1
    k = int(0.18 * R)
    mask = np.clip(fftconvolve(mask, np.ones(k) / k, mode="same"), 0, 1)
    voice = mix.lufs(S.VOICE[mask > 0.5])
    bed = music(feel)
    bed *= db(voice - 14.0 - mix.lufs(bed[mask > 0.5]))
    bed *= np.maximum(db(4.0) ** (1 - mask), 1 + (db(3.0) - 1) * np.clip((1.2 - time) / 0.4, 0, 1))[:, None]
    fx, _ = S.events()
    fx *= db(voice - 15.0 - mix.lufs(fx[np.abs(fx).max(1) > 1e-3]))
    fx *= (db(-3.0) ** mask)[:, None]
    n = N if secs is None else int(secs * R)
    full = (S.VOICE + bed + fx)[:n].copy()
    if secs is not None:
        f = int(1.2 * R)
        full[-f:] *= np.linspace(1, 0, f)[:, None]
    out = S.OUT
    out.mkdir(parents=True, exist_ok=True)
    raw, lim, wav = out / "raw.wav", out / "limited.wav", out / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    limit = min(10 ** ((-1.8 - (-14.0 - mix.lufs(full))) / 20), 1.0)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    name = f"moon_sound_{feel}_{FEELS[feel][0]}{'' if secs is None else '_sample'}.m4a"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "224k", str(out / name)],
                   check=True)
    sel = (mask[:n] > 0.5)
    print(name, "(LUFS, peak)", mix.true_peak(out / name), "seconds", round(n / R, 2),
          "beat under speech", round(voice - mix.lufs(bed[:n][sel]), 1), "dB")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(out / name), "-lavfi",
                    "showspectrumpic=s=900x400:scale=log:fscale=log:legend=0",
                    str(out / f"{feel}_spec.png")], check=True)
    if secs is None:
        wav.replace(out / f"master_{feel}.wav")  # for the final mux
    for f_ in (raw, lim, wav):
        f_.unlink(missing_ok=True)


if __name__ == "__main__":
    secs = None if ARGS and ARGS[0] == "full" else float(ARGS[0]) if ARGS else 48.0
    for feel in (ARGS[1:] or ["A", "B", "C"]):
        render(feel, secs)
