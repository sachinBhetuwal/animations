r"""Underscore auditions: each candidate cue under the real narration of the section it would
score, music loudness-matched ~16 dB under the voice, 0.5 s fades. Writes build\audition\*.m4a.

    .venv\Scripts\python.exe videos\honest-map\sound\make_auditions.py

Roles and track offsets were picked from the energy/pulse maps (sound_design.md).
"""

import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import pyloudnorm as pyln

HERE = Path(__file__).resolve().parent
VD = HERE.parent
MUS = VD / "assets" / "music"
OUT = VD / "build" / "audition"
FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 48000
UNDER = 16.0  # dB under the voice

# (file tag, section label, video t0, t1, track, track offset s)
AUDITIONS = [
    ("A1_hook_hitman", "S01-S02 hook", 0.0, 25.4, "hitman.mp3", 0.0),
    ("A2_hook_volatile_reaction", "S01-S02 hook", 0.0, 25.4, "volatile_reaction.mp3", 0.0),
    ("B1_build_movement_proposition", "S03 Mercator", 25.3, 46.2, "movement_proposition.mp3", 8.0),
    ("B2_build_impact_moderato", "S03 Mercator", 25.3, 46.2, "impact_moderato.mp3", 4.0),
    ("C1_reveal_impact_intermezzo", "S04-S05 reveal", 46.1, 87.5, "impact_intermezzo.mp3", 0.0),
    ("C2_reveal_impact_andante", "S04-S05 reveal", 46.1, 87.5, "impact_andante.mp3", 40.0),
    ("D1_tension_interloper", "S06 the price", 87.5, 96.4, "interloper.mp3", 76.0),
    ("E1_resolve_impact_lento", "S07 Equal Earth", 96.3, 117.8, "impact_lento.mp3", 120.0),
    ("E2_resolve_impact_andante", "S07 Equal Earth", 96.3, 117.8, "impact_andante.mp3", 52.0),
]


def decode(path, t0=0.0, dur=None):
    cmd = [FF, "-v", "error", "-ss", f"{t0:.3f}", "-i", str(path)]
    if dur:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


meter = pyln.Meter(SR)
OUT.mkdir(parents=True, exist_ok=True)
for tag, label, t0, t1, track, off in AUDITIONS:
    v = decode(VD / "build" / "draft" / "stitched.mp4", t0, t1 - t0)
    mu = decode(MUS / track, off, t1 - t0)
    n = min(len(v), len(mu))
    v, mu = v[:n], mu[:n]
    lv, lm = meter.integrated_loudness(v), meter.integrated_loudness(mu)
    mu *= 10 ** ((lv - UNDER - lm) / 20)
    f = int(0.5 * SR)
    ramp = np.linspace(0, 1, f)[:, None]
    mu[:f] *= ramp
    mu[-f:] *= ramp[::-1]
    mix = v + mu
    mix *= 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
    mix = np.clip(mix, -0.98, 0.98)
    dst = OUT / f"{tag}.m4a"
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "aac", "-b:a", "256k", str(dst)],
                   input=mix.astype(np.float32).tobytes(), check=True)
    print(f"{dst.name:42s} {label:16s} {t1 - t0:5.1f} s  {track} @ {off:.0f} s")
