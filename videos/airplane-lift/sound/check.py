"""Numbers for the airplane-lift mix (after `vid mix airplane-lift final`).

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/airplane-lift/sound/check.py [final]
"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from kit import mix  # noqa: E402

R = mix.RATE
VD = Path(__file__).resolve().parents[1]
P = sys.argv[1] if len(sys.argv) > 1 else "final"
M = VD / "build" / "mix"
info = json.loads((VD / "build" / "beat" / f"beat_info_{P}.json").read_text())
rep = json.loads((M / f"report_{P}.json").read_text())
beats, _ = mix.timeline(VD, P)
voice = mix.decode_stereo(VD / "build" / P / "stitched.mp4")
N = len(voice)
mask, _ = mix.speech_mask(beats, N)
sp = mask > 0
music = sf.read(M / f"music_{P}.wav", dtype="float32")[0]
sfx = sf.read(M / f"sfx_{P}.wav", dtype="float32")[0]
subj = sf.read(VD / "build" / "beat" / f"subject_stem_{P}.wav", dtype="float32")[0]
pre = sf.read(M / f"premaster_{P}.wav", dtype="float32")[0]
master = sf.read(M / f"master_{P}.wav", dtype="float32")[0]
other = music + sfx


def rms(x):
    return 20 * np.log10(np.sqrt(np.mean(np.square(x, dtype=np.float64))) + 1e-12)


def f(x, kind, hz):
    return sosfiltfilt(butter(4, hz, kind, fs=R, output="sos"), x, axis=0)


def cut(x, a, b):
    return x[int(a * R):int(b * R)]


print("report", {k: rep[k] for k in ("integrated_lufs", "true_peak_dbtp", "loudnorm_linear", "music_under_speech_db")})
print("premaster peak before limiter", round(float(np.abs(pre).max()), 3))

print("\nstops (beat + subject + effects, dBFS RMS; peak)")
for a, b in info["stops"]:
    x = cut(other, a, b - 0.004)
    print(f"  {a:6.2f}-{b:6.2f}  rms {rms(x):7.1f}  peak {20 * np.log10(np.abs(x).max() + 1e-12):7.1f}")

# onsets: the first 1 ms frame in drop +-80 ms whose level jumps most over the 20 ms before it
print("\ndrops (beat + effects onset vs the picture/word time)")
e = np.sqrt(np.convolve((other ** 2).mean(1), np.ones(48) / 48, "same"))
stop_ends = [b for _, b in info["stops"]]
for name, t in info["drops"].items():
    lo, hi = int((t - 0.08) * R), int((t + 0.08) * R)
    if name in ("wrong", "happen", "tilt"):          # out of a dead stop: first sound
        i = lo + int(np.argmax(e[lo:hi] > 0.004))
    else:
        step = 48
        idx = np.arange(lo, hi, step)
        jump = [e[j:j + 5 * step].mean() - e[j - 20 * step:j].mean() for j in idx]
        i = int(idx[int(np.argmax(jump))])
    print(f"  {name:8s} {t:7.3f}  onset {i / R:7.3f}  {1000 * (i / R - t):+5.0f} ms")

v_l = mix.lufs(voice[sp])
whump_free = np.ones(N, bool)
for n in ("wrong", "happen", "up1", "up2"):
    t = info["drops"][n]
    whump_free[int((t - 0.05) * R):int((t + 1.15) * R)] = False
a_sub, a_sfx = f(subj, "high", 200), f(sfx, "high", 200)
alive = np.ones(N, bool)
for a, b in info["stops"]:
    alive[int(a * R):int(b * R)] = False
print("\nsubject stem above 200 Hz, against the voice (LUFS)")
print("  under speech            ", round(mix.lufs(a_sub[sp & alive]) - v_l, 1))
print("  in gaps (not in stops)  ", round(mix.lufs(a_sub[~sp & alive]) - v_l, 1))
print("  in the mix, under speech, without WHUMP windows", round(mix.lufs(a_sfx[sp & alive & whump_free]) - v_l, 1))
v5 = mix.lufs(f(voice, "high", 500)[sp])
print("  subject above 500 Hz, under speech, vs voice above 500 Hz", round(mix.lufs(f(subj, "high", 500)[sp & alive]) - v5, 1))
print("  beat above 200 Hz under speech", round(mix.lufs(f(music, "high", 200)[sp & alive]) - v_l, 1))
print("  everything but the voice, under speech", round(mix.lufs(other[sp & alive]) - v_l, 1))
v_ref = rms(f(voice, "high", 200)[sp])
print("\nsubject by passage (RMS above 200 Hz vs speech RMS above 200 Hz)")
for name, a, b in (("hook tunnel", 0.1, 2.3), ("race diagram", 4.9, 11.8), ("paper (sky)", 15.1, 18.0),
                   ("jet", 18.2, 20.0), ("smoke on", 21.5, 23.1), ("puff race", 23.2, 29.8), ("river", 34.8, 42.3),
                   ("splash", 43.15, 43.85), ("stroke", 44.5, 45.4), ("surge", 46.1, 47.0), ("payoff", 52.0, 53.2),
                   ("speed-up", 53.5, 55.5), ("Cessna", 60.4, 65.0), ("paper (tunnel)", 67.2, 69.0),
                   ("roll", 72.4, 73.8), ("inverted", 77.3, 80.2), ("loop line", 85.0, 87.5)):
    print(f"  {name:15s} {rms(cut(a_sub, a, b)) - v_ref:6.1f}")

print("\n1-4 kHz, voice over everything else while each word is spoken (dB)")
vb, ob = f(voice, "bandpass", [1000, 4000]), f(other, "bandpass", [1000, 4000])
rows = []
for b in beats:
    for w, a, z in b["words"]:
        m = rms(cut(vb, a, z)) - rms(cut(ob, a, z))
        rows.append((m, round(a, 2), w))
vals = np.array([r[0] for r in rows])
print("  all words in one:", round(rms(vb[sp]) - rms(ob[sp]), 1), " median", round(float(np.median(vals)), 1),
      " 10th pct", round(float(np.percentile(vals, 10)), 1), " under 10 dB:", int((vals < 10).sum()), "of", len(vals))
for m, t, w in sorted(rows)[:8]:
    print(f"    {m:5.1f}  {t:6.2f}  {w}")

print("\nbeat balance (dB RMS): 35-80", round(rms(f(music, "bandpass", [35, 80])), 1),
      " 80-250", round(rms(f(music, "bandpass", [80, 250])), 1), " 1.5-4.5k", round(rms(f(music, "bandpass", [1500, 4500])), 1))
print("\nseam (beat + subject + effects)")
k = int(0.05 * R)
print("  last 50 ms", round(rms(other[-k:]), 1), " first 50 ms", round(rms(other[:k]), 1))
sub_k = int(0.2 * R)
print("  subject last / first 200 ms", round(rms(subj[-sub_k:]), 1), round(rms(subj[:sub_k]), 1))
d = np.abs(np.diff(np.concatenate([other[-4800:], other[:4800]])[:, 0]))
print("  step at the wrap", round(float(d[4799]), 5), " 99th percentile step nearby", round(float(np.percentile(d, 99)), 5))
lead = 144                                   # the limiter's delay (samples)
print("  limiter delay: drops land", 1000 * lead / R, "ms later in the master")
d = np.abs(np.diff(np.concatenate([master[-4800:], master[:4800]])[:, 0]))
print("  master: step at the wrap", round(float(d[4799]), 5), " 99th percentile", round(float(np.percentile(d, 99)), 5))
