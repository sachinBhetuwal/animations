"""The town's bed and sounds; the beat carries on from the opening. python sound/s02_track.py"""
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
src = (HERE / "hook_track.py").read_text()
ns = {"__file__": str(HERE / "hook_track.py")}
exec(src[:src.index("beat = 60 / 100")].replace("SR, DUR = 48000, 14.5", "SR, DUR = 48000, 11.95"), ns)
put, kick, hat, pluck, thud, tick, whoosh = (ns[k] for k in ("put", "kick", "hat", "pluck", "thud", "tick", "whoosh"))
SR, DUR, out = ns["SR"], ns["DUR"], ns["out"]
OPENING = 14.52
beat = 60 / 100
k = int(np.ceil(OPENING / beat))
while k * beat - OPENING < DUR - 0.05:
    t = k * beat - OPENING
    put(t, kick(), 0.22)
    if t + beat / 2 < DUR:
        put(t + beat / 2, hat(), 0.05)
    put(t, pluck([110, 110, 130.8, 98][(k // 2) % 4]), 0.07)
    k += 1
put(0.02, whoosh(0.6), 0.24)
for r in range(25):  # rows landing
    put(0.62 + r * 0.050, tick(900 + 30 * r), 0.09)
put(0.55, thud(), 0.18)
put(2.16, whoosh(0.7), 0.14)  # the ripple
put(3.74, tick(1500), 0.2)
put(4.62, whoosh(0.7), 0.16)  # push in
put(4.75, thud(), 0.50)
put(4.75, pluck(220, 0.8), 0.16)
put(6.15, whoosh(0.5), 0.14)
t = np.arange(int(1.15 * SR)) / SR  # the scanner's hum, falling
put(6.575, np.sin(2 * np.pi * np.cumsum(720 - 300 * t) / SR) * np.sin(np.pi * t / 1.15) ** 0.5, 0.07)
put(8.40, whoosh(0.35), 0.22)
for k in range(24):
    put(8.81 + k * 0.056, tick(1700 + 35 * k), 0.07)
put(10.97, thud(), 0.34)
put(11.75, whoosh(0.2), 0.2)
sf.write(HERE / "s02_track.wav", (out * 0.55).astype(np.float32), SR)
