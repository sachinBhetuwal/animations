"""The ending's bed and sounds; the beat carries on and thins out into the loop. python sound/s05_track.py"""
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
src = (HERE / "hook_track.py").read_text()
ns = {"__file__": str(HERE / "hook_track.py")}
exec(src[:src.index("beat = 60 / 100")].replace("SR, DUR = 48000, 14.5", "SR, DUR = 48000, 28.13"), ns)
put, kick, hat, pluck, thud, tick, whoosh = (ns[k] for k in ("put", "kick", "hat", "pluck", "thud", "tick", "whoosh"))
SR, DUR, out = ns["SR"], ns["DUR"], ns["out"]
BEFORE = 14.52 + 11.94 + 11.27 + 16.46
T2, T3, T4 = 5.4, 15.735, 22.67
beat = 60 / 100
k = int(np.ceil(BEFORE / beat))
while k * beat - BEFORE < DUR - 0.2:
    t = k * beat - BEFORE
    if not T2 + 8.2 < t < T2 + 9.55:  # a second hush, before 90%
        put(t, kick(), 0.22 if t < DUR - 2 else 0.14)
        if t + beat / 2 < DUR - 0.1:
            put(t + beat / 2, hat(), 0.05)
        put(t, pluck([110, 110, 130.8, 98][(k // 2) % 4]), 0.07)
    k += 1
put(0.35, whoosh(0.6), 0.22)
put(0.81, thud(), 0.28)
put(1.47, whoosh(0.3), 0.22)
put(2.45, thud(), 0.18)
for r in range(25):
    put(2.55 + 0.022 * r, tick(900 + 30 * r), 0.07)
put(3.24, pluck(392, 0.6), 0.18)
for i in range(11):
    put(4.20 + 0.055 * i, tick(1500 + 70 * i), 0.11)
put(4.64, pluck(587, 0.7), 0.18)
put(T2 + 0.15, whoosh(0.6), 0.2)
for r in range(10):
    put(T2 + 1.25 + 0.17 * r, thud(), 0.11)
    put(T2 + 1.25 + 0.17 * r, tick(1000 + 90 * r), 0.09)
put(T2 + 3.85, thud(), 0.2)
t = np.arange(int(1.55 * SR)) / SR  # the second scanner, a different hum
put(T2 + 6.55, np.sin(2 * np.pi * np.cumsum(520 - 240 * t / 1.55) / SR) * np.sin(np.pi * t / 1.55) ** 0.5, 0.08)
t = np.arange(int(0.8 * SR)) / SR
put(T2 + 8.79, np.sin(2 * np.pi * np.cumsum(200 + 560 * (t / 0.8) ** 2) / SR) * (t / 0.8) ** 2, 0.10)
put(T2 + 9.62, thud(), 0.7)
for f in (294, 370, 440, 587):
    put(T2 + 9.62, pluck(f, 1.1), 0.12)
put(T3 - 0.05, whoosh(0.6), 0.2)
for r in range(5):
    put(T3 + 0.60 + 0.11 * r, tick(900 + 60 * r), 0.1)
for i in range(10):
    put(T3 + 2.08 + 0.11 * i, pluck(330 + 22 * i, 0.3), 0.10)
put(T3 + 3.35, thud(), 0.2)
for at, a, b in ((T3 + 4.45, 330, 520), (T3 + 5.95, 520, 780)):
    t = np.arange(int(0.65 * SR)) / SR
    put(at, np.sin(2 * np.pi * np.cumsum(a + (b - a) * t / 0.65) / SR) * np.sin(np.pi * t / 0.65), 0.08)
put(T4 + 0.1, whoosh(0.7), 0.24)
put(T4 + 2.70, thud(), 0.4)
put(T4 + 3.75, pluck(523, 0.9), 0.2)
put(DUR - 0.75, whoosh(0.6), 0.2)
sf.write(HERE / "s05_track.wav", (out * 0.55).astype(np.float32), SR)
