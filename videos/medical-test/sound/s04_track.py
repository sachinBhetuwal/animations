"""The answer's bed and sounds; the beat carries on and hushes before 9%. python sound/s04_track.py"""
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
src = (HERE / "hook_track.py").read_text()
ns = {"__file__": str(HERE / "hook_track.py")}
exec(src[:src.index("beat = 60 / 100")].replace("SR, DUR = 48000, 14.5", "SR, DUR = 48000, 16.5"), ns)
put, kick, hat, pluck, thud, tick, whoosh = (ns[k] for k in ("put", "kick", "hat", "pluck", "thud", "tick", "whoosh"))
SR, DUR, out = ns["SR"], ns["DUR"], ns["out"]
BEFORE = 14.52 + 11.94 + 11.27
beat = 60 / 100
k = int(np.ceil(BEFORE / beat))
while k * beat - BEFORE < DUR - 0.05:
    t = k * beat - BEFORE
    if not 8.0 < t < 9.4:  # the hush before the number
        put(t, kick(), 0.22)
        if t + beat / 2 < DUR:
            put(t + beat / 2, hat(), 0.05)
        put(t, pluck([110, 110, 130.8, 98][(k // 2) % 4]), 0.07)
    k += 1
put(0.35, whoosh(0.9), 0.24)
for i in range(11):
    put(0.55 + 0.085 * i, whoosh(0.3), 0.09)
    put(1.50 + 0.085 * i, tick(900 + 60 * i), 0.11)
    put(2.75 + 0.085 * i, tick(1500 + 70 * i), 0.12)
put(2.75, thud(), 0.22)
put(4.55, thud(), 0.42)
put(4.55, pluck(220, 0.8), 0.16)
put(6.92, thud(), 0.28)
put(7.42, whoosh(0.45), 0.26)  # the strike
t = np.arange(int(0.7 * SR)) / SR  # a riser into the answer
put(8.70, np.sin(2 * np.pi * np.cumsum(180 + 520 * (t / 0.7) ** 2) / SR) * (t / 0.7) ** 2, 0.10)
put(9.43, thud(), 0.75)
for f in (262, 330, 392, 523):
    put(9.43, pluck(f, 1.1), 0.12)
for i in range(3):
    put(10.60 + 0.12 * i, thud(), 0.16)
put(11.08, pluck(784, 0.6), 0.2)
put(11.20, pluck(1047, 0.7), 0.2)
put(11.68, whoosh(0.6), 0.22)
for r in range(7):
    put(12.45 + 0.17 * r, tick(900 + 50 * r), 0.12)
for i in range(24):
    put(14.40 + i * 0.052, tick(520 - 6 * i), 0.14)
for i in range(6):
    put(15.75 + i * 0.058, tick(2200 + 80 * i), 0.09)
put(15.60, thud(), 0.3)
sf.write(HERE / "s04_track.wav", (out * 0.55).astype(np.float32), SR)
