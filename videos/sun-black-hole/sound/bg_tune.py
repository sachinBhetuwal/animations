"""An original cheerful background tune for the whole video, following the story, with the Newton effects.

    ~/.local/share/uv/tools/manimgx/bin/python videos/sun-black-hole/sound/bg_tune.py
Reads build/voice_only/youtube.mp4 (the voice-only master) and writes build/sound_test/with_music.mp4 and music_only.wav.
"""
import json
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
import pyloudnorm
import soundfile as sf

V = Path(__file__).resolve().parents[1]
OUT = V / "build" / "sound_test"
SR, BEAT = 48000, 0.5  # 120 bpm
TM = json.loads((V / "board" / "timings.json").read_text())
B = TM["beats"]
w = lambda beat, i: B[beat]["words"][i][1]
NOPE, NEWTON, SUN = w("B02.1", 0), w("B02.2", 10) - 0.12, B["B03.1"]["start"]
LAP, DIE, DARK = B["B03.3"]["start"], B["B04.1"]["start"], w("B04.1", 8)
NAH = w("B04.2", 3)
SFX = V / "sound" / "newton_sfx.wav"

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(V / "build/voice_only/youtube.mp4"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
voice = np.frombuffer(raw, np.float32).astype(float)
N = len(voice)
music = np.zeros(N)
rng = np.random.default_rng(5)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
t_ = lambda d: np.arange(int(d * SR)) / SR


def put(at, x, g):
    i = int(round(at * SR))
    if 0 <= i < N:
        x = x[: N - i]
        music[i:i + len(x)] += x * g


@lru_cache(None)
def pluck(m, d=0.45):  # nylon string
    p = int(SR / hz(m)); buf = np.random.default_rng(m).uniform(-1, 1, p)
    buf = (buf + np.roll(buf, 1) + np.roll(buf, 2)) / 3; buf -= buf.mean(); y = np.empty(int(d * SR))
    for i in range(len(y)):
        y[i] = buf[i % p]; buf[i % p] = 0.497 * (buf[i % p] + buf[(i + 1) % p])
    y[-600:] *= np.linspace(1, 0, 600); return y


def strum(at, notes, g, up=False):
    for k, m in enumerate(notes[::-1] if up else notes):
        put(at + k * 0.012, pluck(m), g)


def bass(at, m, g=0.3):
    t = t_(0.38); x = np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(4 * np.pi * hz(m) * t)
    put(at, x * np.minimum(t / 0.008, 1) * np.exp(-t / 0.2) * np.minimum((0.38 - t) / 0.03, 1), g)


def kick(at, g=0.45):
    t = t_(0.18); put(at, np.sin(2 * np.pi * np.cumsum(55 + 100 * np.exp(-t / 0.025)) / SR) * np.exp(-t / 0.06), g)


def clap(at, g=0.1):
    t = t_(0.12); n = np.diff(rng.standard_normal(len(t) + 1))
    e = sum(np.where(t >= s, np.exp(-(t - s) / 0.012), 0) for s in (0, 0.011, 0.022)) + 0.5 * np.exp(-t / 0.05)
    put(at, n * e, g * 0.6)


def shake(at, g=0.025):
    t = t_(0.06); put(at, np.diff(rng.standard_normal(len(t) + 1)) * np.sin(np.pi * t / 0.06) ** 2, g)


def whistle(at, m, d, g=0.12):
    t = t_(d); f = hz(m) * (1 + 0.008 * np.sin(2 * np.pi * 6 * t) * np.minimum(t / 0.15, 1)) * (1 - 0.03 * np.exp(-t / 0.03))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.03 * np.diff(rng.standard_normal(len(t) + 1))
    put(at, x * np.minimum(t / 0.025, 1) * np.minimum((d - t) / 0.05, 1), g)


def bell(at, m, g=0.09):  # music box, for the freeze
    t = t_(1.1); f = hz(m)
    put(at, (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.35) + 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.09)) * np.minimum(t / 0.003, 1), g)


CHORDS = (((67, 72, 76, 79), 48), ((69, 72, 76, 81), 45), ((69, 72, 77, 81), 41), ((67, 71, 74, 79), 43))  # C Am F G
HOOK = ((0, 76, .4), (.5, 79, .4), (1, 84, .7), (2, 81, .4), (2.5, 79, .4), (3, 76, .8))


def groove(a, b, drums=1.0, strums=1.0):
    k = int(np.ceil(a / BEAT - 1e-6))
    while k * BEAT < b - 0.15:
        at = k * BEAT; notes, root = CHORDS[(k // 4) % 4]
        bass(at, root + (7 if k % 4 == 2 else 0), 0.28)
        strum(at, notes, 0.07 * strums)
        strum(at + BEAT / 2, notes, 0.05 * strums, up=True)
        if drums:
            (kick(at, 0.4 * drums) if k % 2 == 0 else clap(at, 0.11 * drums))
            shake(at + BEAT * 0.25, 0.02 * drums); shake(at + BEAT * 0.75, 0.03 * drums)
        k += 1


# the guess: full beat from frame 0, then it stops dead before "Nope"
groove(0, NOPE - 0.7)
for beat, m, d in HOOK[:3]:
    whistle(beat * BEAT, m, d, 0.07)
for k, m in enumerate((72, 73, 74)):  # tiptoe up while we wait
    put(NOPE - 0.65 + k * 0.2, pluck(m, 0.2), 0.16)
strum(NOPE + 0.42, CHORDS[0][0], 0.16); kick(NOPE + 0.42, 0.5)
groove(NOPE + 0.5, NEWTON - 0.05, drums=0.6)
# Newton: the band steps aside for the effects, then one old-fashioned flourish
for k, m in enumerate((60, 67, 72, 76)):
    put(NEWTON + k * 0.19, pluck(m, 0.2), 0.05)
groove(SUN, DIE - 0.3, drums=0.5, strums=0.8)
for k, m in enumerate((72, 74, 76, 79, 81, 84)):  # "the Sun just got tiny"
    put(w("B03.2", 7) - 0.1 + k * 0.07, pluck(m, 0.25), 0.1)
for beat, m, d in HOOK:  # the lap: the hook comes back
    whistle(LAP + beat * BEAT, m, d, 0.05)
# you still die: thin out, then a cold music box in the dark
for k, m in enumerate((69, 67, 65)):
    put(DIE + k * 0.55, pluck(m, 0.5), 0.12); bass(DIE + k * 0.55, m - 24, 0.2)
for k, m in enumerate((88, 84, 81, 83, 88, 91)):
    if DARK + k * 0.42 < B["B04.2"]["start"] - 0.2:
        bell(DARK + k * 0.42, m)
# "sucked in? Nah." and back into the groove for the loop
groove(NAH + 0.45, N / SR)
for beat, m, d in HOOK[:3]:
    whistle(NAH + 0.5 + beat * BEAT, m, d * 0.8, 0.09)

fx = np.zeros(N)
if SFX.exists():
    s = sf.read(SFX)[0][:, 0][: int((SUN - NEWTON) * SR)].copy()
    s[-2400:] *= np.linspace(1, 0, 2400)
    i = int(NEWTON * SR); fx[i:i + len(s)] = s

# duck the music under the voice: fast down, slower back
hop = 480
env = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, N, hop)])
talk = (env > 0.015).astype(float)
g, cur = np.empty_like(talk), 0.0
for i, v in enumerate(np.maximum.reduce([np.roll(talk, -k) for k in range(5)])):
    cur += (v - cur) * (0.45 if v > cur else 0.06); g[i] = cur
duck = np.interp(np.arange(N), np.arange(len(g)) * hop, 1 - g)  # 1 = silence from the voice, 0 = talking
rms = lambda v: np.sqrt(np.mean(v[np.abs(v) > 1e-4] ** 2))
music *= rms(voice) / rms(music) * 10 ** (-6 / 20)       # in the gaps
music_ducked = music * (10 ** (-7 / 20) + (1 - 10 ** (-7 / 20)) * duck)  # a further 7 dB down under speech
fx *= rms(voice) / max(np.abs(fx).max(), 1e-9) * 1.6
mix = voice + music_ducked + fx
meter = pyloudnorm.Meter(SR)
mix *= 10 ** ((-14 - meter.integrated_loudness(np.stack([mix, mix], 1))) / 20)
sf.write(OUT / "mix_pre.wav", np.stack([mix, mix], 1), SR, subtype="FLOAT")
sf.write(OUT / "music_only.wav", music / np.abs(music).max() * 0.7, SR, subtype="PCM_16")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(V / "build/voice_only/youtube.mp4"), "-i", str(OUT / "mix_pre.wav"), "-map", "0:v", "-map", "1:a",
                "-af", "alimiter=limit=0.78:level=false:attack=3:release=60", "-ar", str(SR), "-c:v", "copy", "-c:a", "aac", "-b:a", "224k",
                "-shortest", str(OUT / "with_music.mp4")], check=True)
(OUT / "mix_pre.wav").unlink()
talking = np.repeat(talk, hop)[:N] > 0
print(f"voice over music while talking: {20 * np.log10(rms(voice[talking]) / rms(music_ducked[talking])):.1f} dB")
