"""The false alarms' bed and sounds; the beat carries on from the town. python sound/s03_track.py"""
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
src = (HERE / "hook_track.py").read_text()
ns = {"__file__": str(HERE / "hook_track.py")}
exec(src[:src.index("beat = 60 / 100")].replace("SR, DUR = 48000, 14.5", "SR, DUR = 48000, 11.3"), ns)
put, kick, hat, pluck, thud, tick, whoosh = (ns[k] for k in ("put", "kick", "hat", "pluck", "thud", "tick", "whoosh"))
SR, DUR, out = ns["SR"], ns["DUR"], ns["out"]
BEFORE = 14.52 + 11.94
beat = 60 / 100
k = int(np.ceil(BEFORE / beat))
while k * beat - BEFORE < DUR - 0.05:
    t = k * beat - BEFORE
    put(t, kick(), 0.22 if t < 2.46 or t > 2.9 else 0.0)  # the beat drops a hit before "everyone else"
    if t + beat / 2 < DUR:
        put(t + beat / 2, hat(), 0.05)
    put(t, pluck([110, 110, 130.8, 98][(k // 2) % 4]), 0.07)
    k += 1
put(0.25, whoosh(0.7), 0.16)
put(0.82, thud(), 0.36)
put(0.82, pluck(880, 0.7), 0.16)
put(1.04, pluck(880, 0.7), 0.09)
put(2.46, whoosh(0.85), 0.2)
put(2.96, thud(), 0.30)
put(4.37, tick(1400), 0.2)
for k in range(14):  # counting the healthy
    put(4.31 + k * 0.07, tick(1100 + 40 * k), 0.08)
put(6.21, whoosh(0.4), 0.2)  # the frame drops
put(6.55, thud(), 0.30)
scale = [440, 494, 523, 587, 659, 698, 784, 880, 988, 1047]
for i, f in enumerate(scale):  # ten alarms, each a step higher
    t = 7.31 if i == 0 else 8.86 + 0.20 * (i - 1)
    put(t, pluck(f, 0.45), 0.17)
    put(t, tick(2 * f), 0.10)
put(10.50, thud(), 0.45)
sf.write(HERE / "s03_track.wav", (out * 0.55).astype(np.float32), SR)
