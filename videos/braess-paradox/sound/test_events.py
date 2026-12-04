"""Test only, version 3: short sounds timed to what moves on screen; a soft held chord (no
motif) under the opening and the last line; B2 as in its sample for the town. Leaves the main
soundtrack files alone; everything goes to build/sound_test/.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/test_events.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "scenes")]
import make_beat as B  # noqa: E402
import sketches as S  # noqa: E402
from common import CLOCK as T  # noqa: E402
from sketches import N, R, VD, W, add, db, edge, filt, mix, room, tt  # noqa: E402

import routes  # noqa: E402

OUT = VD / "build" / "sound_test"
rng = np.random.default_rng(3)
b = T.b
speech_rms = float(np.sqrt(np.mean(S.voice[S.mask > 0.5] ** 2)))


def norm(y):
    y = np.stack([y, y], 1) if y.ndim == 1 else y
    return edge(y / (np.abs(y).max() + 1e-9), 0.002, 0.02)


def tick():
    t = tt(0.07)
    return norm(np.sin(2 * np.pi * 1500 * t) * np.exp(-t * 110) + 0.4 * rng.standard_normal(len(t)) * np.exp(-t * 400))


def pop(step):
    """Something arrives: a short upward blip, higher with each step."""
    t = tt(0.16)
    f = 330 * 2 ** (step / 12) * (1 + 0.8 * np.clip(t / 0.05, 0, 1))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 28))


def tone(note, d=0.7):
    """A number settles: a soft glassy note."""
    t = tt(d)
    f = S.hz(note)
    y = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * q) for k, a, q in
            ((1, 1.0, 5), (2.0, 0.35, 8), (3.01, 0.18, 13)))
    return norm(y)


def chord(notes, d=1.2):
    return norm(sum(tone(n, d) for n in notes))


def sweep(d, lo, hi):
    """Air moving: noise through a band that glides from lo to hi."""
    n = int(d * R)
    x = rng.standard_normal(n)
    out = np.zeros(n)
    step = 480
    for i in range(0, n - step, step // 2):
        f = lo * (hi / lo) ** (i / n)
        seg = filt(x[max(i - 960, 0): i + step + 960], "bandpass", [f * 0.75, f * 1.35])
        off = i - max(i - 960, 0)
        out[i: i + step] += seg[off: off + step] * np.hanning(step)
    return norm(out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5)


def thud():
    t = tt(0.5)
    f = 55 + 120 * np.exp(-t * 30)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 9)
    y += 0.6 * filt(rng.standard_normal(len(t)), "bandpass", [150, 1500]) * np.exp(-t * 35)
    return norm(np.tanh(1.5 * y))


def buzz():
    t = tt(0.55)
    y = sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (98.0, 103.8))
    return norm(filt(y, "lowpass", 900) * np.exp(-t * 4))


def pad():
    """A soft low chord, breathing slowly: under the opening, and from the last line round into
    frame 0, so the loop joins."""
    time = np.arange(N) / R
    y = np.zeros((N, 2))
    for note, amp in ((50, 1.0), (57, 0.7), (62, 0.55), (65, 0.4)):
        for c, cents in enumerate((-4, 4)):
            f = round(S.hz(note) * 2 ** (cents / 1200) * N / R) * R / N  # whole cycles: seamless
            for k, a in ((1, 1.0), (2, 0.25), (3, 0.08)):
                y[:, c] += amp * a * np.sin(2 * np.pi * f * k * time + note + k)
    y *= (0.85 + 0.15 * np.sin(2 * np.pi * round(0.35 * N / R) * time * R / N))[:, None]
    back = W("B05.3", "sometimes") - 0.25
    on = np.maximum(np.clip((S.A_END - time) / 0.3, 0, 1), np.clip((time - back) / 0.8, 0, 1))
    return (y * on[:, None]).astype(np.float32)


def sample_part(t):
    """B2 as it was in the sample: D while explaining, F with the rim when something lands."""
    if B.D65 <= t < S.BS("B03.1") or B.LAND <= t < B.TRAP or t >= B.BACK:
        return 41, "8", (0,), True
    if S.BS("B03.1") <= t < B.LAND:
        return 38, None, (), False
    return 38, "8", (0,), False


# the picture changes this long after the code's key (the signs' lamps roll over 0.28 s)
LAG = {"barriers": 0.07, "45": 0.14, "20": 0.14, "40": 0.14, "sum part": 0.14, "65": 0.14, "80": 0.14,
       "85": 0.14, "65 again": 0.14, "sign counts": 0.14, "sign climbs": 0.14, "car on bridge": 0.14,
       "bridges turn red": 0.14, "40 flashes": 0.14}
BIG = {"barriers", "road lands", "65", "80", "85", "65 again"}


def events():
    bus = np.zeros((N, 2), np.float32)
    log = []

    def put(t, x, level, name):
        """level: the sound's peak in dB against the voice's speech RMS."""
        t += LAG.get(name, 0.0)
        spoken = S.mask[int(t * R): int((t + 0.25) * R)].mean() > 0.4
        if spoken and name not in BIG:
            level -= 3
        add(bus, t, x, speech_rms * db(level))
        log.append((t, name))

    slam = B.hit("slam_metal.mp3", 0.8, 0.5, lp=5000, hp=90, onset=0.55)
    # the city
    for t in (B.SLAM1, B.SLAM2):
        put(t, thud(), 6, "barriers")
        put(t, slam, 0, "barriers")
    put(W("B01.1", "got") - 0.1, sweep(0.7, 300, 2600), -2, "traffic loosens")
    put(W("B01.3", "but"), sweep(1.3, 1800, 250), -2, "city to town")
    # two ways
    put(W("B02.2", "narrow"), pop(7), -1, "bridge")
    put(W("B02.2", "narrow") + 0.22, pop(12), -1, "bridge")
    put(W("B02.2", "long"), sweep(0.8, 400, 1600), -4, "long roads")
    put(W("B02.3", "45"), tone(76), -3, "45")
    for i, t in enumerate((b("B02.3") + 4.55, *(x + 0.02 for x in routes.ENTER[1:]))):
        put(t, pop(2 * i), -1, "sign counts")
    put(W("B02.4", "split"), sweep(0.6, 500, 2000), -5, "split")
    put(W("B02.4", "20"), tone(74), -4, "20")
    for word, nth, note in (("20", 1, 74), ("45", 0, 78)):
        put(W("B02.4", word, nth), tone(note), -2, "sum part")
    put(B.D65, chord((74, 78, 81)), 1, "65")
    # the shortcut
    put(B.LAND - 0.75, sweep(0.75, 3000, 300), -4, "road falls")
    put(B.LAND, thud(), 7, "road lands")
    put(b("B03.1") + 7.35, sweep(0.45, 700, 5000), -2, "car flicks over")
    for t, step in ((b("B03.3") + 0.35, 4), (b("B03.3") + 1.8, 7), (W("B03.3", "40") - 0.25, 12)):
        put(t, pop(step), -3, "sign climbs")
    put(W("B03.3", "45"), tone(78), -5, "45")
    put(W("B03.4", "shortcut"), sweep(0.5, 600, 3000), -3, "you turn")
    start = W("B03.4", "everyone")
    for i in range(6):
        put(start + 0.12 * i, pop(i), -7 + 0.4 * i, "everyone follows")
    # the trap
    twice = W("B04.3", "twice")
    for k in range(3):
        put(twice + 0.25 + 0.9 * k, pop(7 + 3 * k), -1, "car on bridge")
    put(W("B04.3", "becomes"), buzz(), -2, "bridges turn red")
    put(b("B04.4") + 0.35, tone(70), -3, "40")
    put(W("B04.4", "40"), tone(70), -3, "40")
    that = W("B04.4", "that")
    for off in (0.45, 0.85, 1.45, 1.85):
        put(that + off, tick(), -4, "65 blinks")
    put(B.D80 - 0.5, sweep(0.5, 300, 2500), -3, "into 80")
    put(B.D80, chord((62, 65, 68)), 2, "80")
    put(B.D80, thud(), 4, "80")
    flash = W("B04.5", "40")
    for k in range(4):
        put(flash + 0.3 * k, tick(), -5, "40 flashes")
    put(W("B04.5", "45"), tone(70), -3, "45")
    put(B.D85, chord((61, 64, 67)), 2, "85")
    put(B.D85, thud(), 4, "85")
    # one road less
    put(B.SPLIT, sweep(0.6, 500, 2000), -4, "split")
    put(B.SPLIT + 0.9, chord((69, 76), 0.9), -8, "bridges clear")
    put(B.TWENTY - 0.05, tone(74), -4, "20")
    put(B.BACK, chord((74, 78, 81, 86), 1.6), 2, "65 again")
    put(W("B05.2", "42nd") - 0.1, sweep(1.3, 250, 1800), -3, "back to city")
    put(W("B05.3", "less") + 0.15, sweep(0.6, 400, 2200), -3, "barriers lift")
    return room(filt(bus, "lowpass", 7000), 0.8, 0.12), log


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    time = np.arange(N) / R
    B.part, B.B_END = sample_part, W("B05.3", "sometimes") - 0.2
    B.BLOCKS[-1] = (B.BACK, B.B_END)
    opening, pulse = pad(), B.pulse()
    voice_l = S.VOICE_LUFS
    # quieter than the main version, so the event sounds are in front of it
    for cue, under, a, z in ((opening, 17.0, 0, S.A_END), (pulse, 15.5, S.BS("B02.1"), B.B_END)):
        cue *= db(voice_l - under - B.under_speech(cue, a, z))
    # the beat also steps aside where the counting sounds carry the picture
    gate = np.ones(N)
    for t0, t1 in ((routes.ENTER[0] - 0.15, routes.ENTER[-1] + 0.4),
                   (W("B04.3", "twice"), W("B04.3", "becomes") + 0.8)):
        gate *= 1 - np.clip(np.minimum(time - t0, t1 - time) / 0.12 + 0.5, 0, 1)
    fx, log = events()
    full = S.voice + (opening + pulse * gate[:, None]) * (db(2.5) ** (1 - S.duck))[:, None] + fx
    raw, wav = OUT / "raw.wav", OUT / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    gain = -14.0 - mix.lufs(full)
    limit = min(10 ** ((-1.8 - gain) / 20), 1.0)
    lim = OUT / "limited.wav"
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    m4a, mp4 = OUT / "braess_events_v3.m4a", OUT / "braess_events_v3.mp4"
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "256k", str(m4a)], check=True)
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(VD / "build" / "final" / "braess-paradox_draft4_view.mp4"),
                    "-i", str(m4a), "-map", "0:v", "-map", "1:a", "-c", "copy", str(mp4)], check=True)
    for f in (raw, lim, wav):
        f.unlink()
    print(f"{len(log)} event sounds; (LUFS, peak) {mix.true_peak(m4a)}; effects under speech "
          f"{voice_l - mix.lufs(fx[(S.mask > 0.5) & (np.abs(fx).max(1) > 1e-4)]):.1f} dB")
    print(", ".join(f"{t:.1f} {n}" for t, n in sorted(log)))
