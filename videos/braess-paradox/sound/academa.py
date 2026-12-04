"""Test soundtrack after @AcademaAI's openings: a beat from frame 0, bass notes that change with
the story, a thin pitched line on top, short sounds on what moves (test_events.events). Our own
synthesis plus the CC0 drums on disk. Writes only to build/sound_test/.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/academa.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "scenes")]
import make_beat as B  # noqa: E402  (story times only)
import sketches as S  # noqa: E402
import test_events as E  # noqa: E402
from sketches import N, R, VD, W, add, db, edge, filt, mix, room, tt  # noqa: E402

OUT, NAME = E.OUT, "braess_academa_v2"
END = N / R
BEAT = 60 / 104
STEP = BEAT / 4
rng = np.random.default_rng(11)


def kick():
    t = tt(0.42)
    f = 46 + 130 * np.exp(-t * 34)
    y = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 8.5)
    y += 0.25 * filt(rng.standard_normal(len(t)), "highpass", 1500) * np.exp(-t * 260)
    return E.norm(np.tanh(1.8 * y))


def low(note, d):
    """A held bass note with enough upper harmonics to be heard on a phone."""
    t = tt(d)
    f = S.hz(note)
    y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1.0), (2, 0.55), (3, 0.28), (4, 0.14)))
    y = np.tanh(1.4 * y) * np.exp(-t * 1.6) * np.clip((d - t) / 0.05, 0, 1)
    return E.norm(y)


def line(note, d, frm=None):
    """The thin line: a pure voice that slides into its note."""
    t = tt(d)
    f = S.hz(note) * (1 if frm is None else (S.hz(frm) / S.hz(note)) ** np.exp(-t * 22))
    ph = 2 * np.pi * np.cumsum(f * np.ones(len(t)) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / R
    y = (np.sin(ph) + 0.18 * np.sin(2 * ph)) * np.exp(-t * 3.2) * np.clip((d - t) / 0.08, 0, 1)
    return E.norm(y)


def rise(d, note):
    """Tension into a reveal: a note climbing an octave, swelling."""
    t = tt(d)
    ph = 2 * np.pi * np.cumsum(S.hz(note) * 2 ** (t / d)) / R
    y = sum(np.sin(k * ph) / k for k in range(1, 6)) * (t / d) ** 2
    return E.norm(filt(y, "lowpass", 2500))


# style: (kick steps, rim steps, hat every n steps or 0, bass (step, semitones, length in steps))
STYLES = {
    "full": ((0, 6, 8), (4, 12), 2, ((0, 0, 5), (6, 0, 2), (8, 3, 4), (14, -2, 2))),
    "walk": ((0, 10), (12,), 2, ((0, 0, 7), (10, 7, 5))),
    "drive": ((0, 4, 8, 12), (4, 12), 1, ((0, 0, 3), (3, 0, 3), (6, 12, 2), (8, 0, 3), (11, 3, 3), (14, 5, 2))),
    "heavy": ((0, 3, 8), (12,), 2, ((0, 0, 8), (8, 1, 4), (12, 0, 4))),
    "thin": ((0,), (), 4, ((0, 0, 14),)),
}


def music():
    T = E.T
    asked = S.A_END
    land, d65, d80, d85, back = B.LAND, B.D65, B.D80, B.D85, B.BACK
    ret = END - 2 * 4 * BEAT  # two whole bars ending on the seam
    # (from, to, style, root MIDI, line notes over two bars as (step, semitones over root + 36))
    ask = ((6, 0), (10, 3), (22, 1), (26, 7))
    blocks = [
        (0.0, asked, "full", 38, ask),
        (asked + 0.05, S.BS("B02.1"), "thin", 38, ()),
        (S.BS("B02.1"), d65 - 0.75, "walk", 38, ((14, 7), (30, 10))),
        (d65, S.BS("B03.1"), "full", 41, ((6, 4), (22, 7))),
        (S.BS("B03.1"), land - 0.8, "thin", 38, ()),
        (land, S.BS("B04.1"), "drive", 41, ((6, 0), (14, 4), (22, 7), (30, 12))),
        (S.BS("B04.1"), d80 - 0.65, "heavy", 36, ((12, 6), (28, 8))),
        (d80, d85 - 0.65, "walk", 38, ((14, 3),)),
        (d85, W("B04.6", "them") + 0.4, "heavy", 35, ((12, 6),)),
        (B.SLAM2, back - 0.65, "walk", 38, ((6, 0), (14, 3), (22, 7), (30, 10))),
        (back, ret - 1.3, "drive", 41, ((6, 4), (14, 7), (22, 12), (30, 16))),
        (ret, END, "full", 38, ask),
    ]
    bus = np.zeros((N + 2 * R, 2), np.float32)
    lines = sorted(x["start"] for x in S.beats)
    moves = (0, -2, 3, -4)
    on = np.zeros(len(bus), np.float32)
    K = kick()
    for t0, t1, style, root, tune in blocks:
        kicks, rims, every, bassline = STYLES[style]
        part = np.zeros_like(bus)
        k = 0
        while (t := t0 + k * STEP) < t1 - 0.04:
            s = k % 16
            if s in kicks:
                add(part, t, K, db(-3 if s == 0 else -7))
            if s in rims:
                add(part, t, S.RIM[s // 12], db(-5))
            if every and k % every == 0:
                add(part, t, S.HAT[k % 4], db(-7 if s % 4 == 2 else -12))
            if s == 0 or k == 0:  # only changes on a bar line
                said = sum(x <= t + 2 * STEP for x in lines) - sum(x <= t0 + 2 * STEP for x in lines)
                move = 0 if t0 in (0.0, ret) else moves[said % 4]
            for at, semi, ln in bassline:
                if s == at:
                    add(part, t, low(root + move + semi, ln * STEP), db(-6))
            # a soft off-beat chord: the part of the harmony a phone can play
            if style != "thin" and s in (2, 10):
                for iv in (0, 7, 15):
                    add(part, t, line(root + move + 24 + iv, 1.6 * STEP), db(-20))
            # "everyone follows": little ticks join one by one, like cars
            if t0 == land and t > W("B03.4", "everyone"):
                n = min((t - W("B03.4", "everyone")) / 6, 1.0)
                if rng.random() < n:
                    add(part, t + STEP / 2, S.HAT[(k + 1) % 4], db(-17 + 5 * n))
            # a three-hit pickup into the next part
            if style != "thin" and t1 < END and t1 - 3 * STEP - 0.04 <= t:
                add(part, t, S.RIM[k % 2], db(-12 + 3 * (3 - (t1 - t) / STEP)))
            for at, semi in tune:
                if k % 32 == at:
                    add(part, t, line(root + 36 + semi, 3.5 * STEP, root + 36 + semi - 2), db(-9))
            k += 1
        a, z = int(t0 * R), min(int(t1 * R), N)
        gate = np.zeros(len(bus), np.float32)
        tail = len(bus) - z if t1 >= END else 0
        gate[a:z + tail] = 1
        if not tail:
            f = int(0.03 * R)
            gate[z - f:z] = np.linspace(1, 0, f)
        bus += part * gate[:, None]
        on[a:z] = 1
    for hit, note in ((d65, 50), (land, 50), (d80, 48), (d85, 47), (back, 50)):
        add(bus, hit - 1.25, rise(1.0, note), db(-9))
    add(bus, ret - 1.3, rise(1.28, 50), db(-11))
    add(bus, W("B04.6", "them") + 0.5, low(35, B.SLAM2 - W("B04.6", "them") - 0.7), db(-10))
    wet = room(bus, 0.7, 0.1)
    out = wet[:N].copy()
    out[: len(wet) - N] += wet[N:]  # the last bar's tail wraps into frame 0
    return out.astype(np.float32), blocks


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    time = np.arange(N) / R
    bed, blocks = music()
    bed *= db(S.VOICE_LUFS - 13.0 - B.under_speech(bed, 0, END))
    # forward in the pauses and for the first beat; aside where the counting sounds carry the picture
    lift = db(4.0) ** (1 - S.duck)
    lift = np.maximum(lift, 1 + (db(3.0) - 1) * np.clip((1.2 - time) / 0.4, 0, 1))
    gate = np.ones(N)
    for t0, t1 in ((E.routes.ENTER[0] - 0.15, E.routes.ENTER[-1] + 0.4),
                   (W("B04.3", "twice"), W("B04.3", "becomes") + 0.8)):
        gate *= 1 - 0.6 * np.clip(np.minimum(time - t0, t1 - time) / 0.12 + 0.5, 0, 1)
    bed *= (lift * gate)[:, None]
    fx, log = E.events()
    full = S.voice + bed + fx
    raw, lim, wav = OUT / "raw.wav", OUT / "limited.wav", OUT / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    limit = min(10 ** ((-1.8 - (-14.0 - mix.lufs(full))) / 20), 1.0)
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    m4a, mp4 = OUT / f"{NAME}.m4a", OUT / f"{NAME}.mp4"
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(wav), "-c:a", "aac", "-b:a", "256k", str(m4a)], check=True)
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(VD / "build" / "final" / "braess-paradox_draft4_view.mp4"),
                    "-i", str(m4a), "-map", "0:v", "-map", "1:a", "-c", "copy", str(mp4)], check=True)
    spoken = S.mask > 0.5
    head = time < 3
    print("(LUFS, peak)", mix.true_peak(m4a), "seconds", round(len(mix.decode_stereo(m4a)) / R, 3))
    for label, x in (("music", bed), ("effects", fx)):
        sel = spoken & (np.abs(x).max(1) > 1e-4)
        print(f"{label} under speech {S.VOICE_LUFS - mix.lufs(x[sel]):.1f} dB, above 200 Hz "
              f"{S.VOICE_LUFS - mix.lufs(filt(x, 'highpass', 200)[sel]):.1f} dB")
    print("first 50 ms music peak", round(float(np.abs(bed[: R // 20]).max()), 3),
          "overall music peak", round(float(np.abs(bed).max()), 3))
    print("blocks", ", ".join(f"{a:.2f}-{z:.2f} {s}" for a, z, s, *_ in blocks))
    for f in (raw, lim, wav):
        f.unlink()
    pic = OUT / f"{NAME}.png"
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(m4a), "-lavfi",
                    "showspectrumpic=s=1600x700:scale=log:fscale=log:legend=1", str(pic)], check=True)
