"""Draft 3 soundtrack on the re-cut picture: the new Puck take, the approved 'A, tide' music re-laid on
the new words, and the old event sounds moved to wherever their footage now plays.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    systemd-run --user --scope -q -p MemoryMax=4G -- env PYTHONPATH=. MOON_PROFILE=final $PY videos/moon-leaving/recut/sound.py

Needs recut/map.json (recut.py). Writes build/recut/master.wav and build/recut/mixed.mp4.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import fftconvolve

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD / "sound"), str(HERE)]
sys.argv = sys.argv[:1]
import soundtrack as S  # noqa: E402  (old timeline: old beats, old voice)
import feels as F  # noqa: E402
from kit import mix  # noqa: E402
import recut as RC  # noqa: E402

R = S.R
MAP = np.array(json.loads((HERE / "map.json").read_text())["old_t"])
FPS = 30
NEWN = int(len(MAP) / FPS * R)
TNEW = (np.arange(len(MAP)) + 0.5) / FPS


def remap_all(t_old, tol=0.06):
    """Every new time at which the re-cut shows old time t_old (footage can be reused)."""
    out = []
    for i in range(len(MAP) - 1):
        a, b = MAP[i], MAP[i + 1]
        if abs(b - a) > 0.5:  # a cut, not motion
            continue
        lo, hi = min(a, b) - tol, max(a, b) + tol
        if lo <= t_old <= hi:
            f = 0.0 if abs(b - a) < 1e-6 else np.clip((t_old - a) / (b - a), 0, 1)
            t = TNEW[i] + f / FPS
            if not out or t - out[-1] > 0.3:
                out.append(t)
    return out


def events():
    """The old event sounds, each placed wherever its old moment now plays."""
    orig = S.add
    dropped = []

    def add(bus, t, x, g=1.0, pan=0.0):
        ts = remap_all(t)
        if not ts:
            dropped.append(round(t, 2))
        for tn in ts:
            orig(bus, tn, x, g, pan)

    S.add = add
    try:
        fx, log = S.events()
    finally:
        S.add = orig
    return fx[:NEWN], dropped


def nw(beat, word, nth=1):
    return RC.nw(beat, word, nth)


def bs(beat):
    return RC.NEW[beat]["start"]


def blocks(end):
    step = 60 / F.FEELS["A"][1] / 4
    moon = ((6, 0), (10, 3), (22, 2), (26, 7))
    ret = end - 2 * 16 * step
    return [
        (0.0, nw("B01.2", "Wait.") - 0.05, "hook", 38, moon),
        (nw("B01.2", "Wait."), nw("B01.2", "Closer"), "walk", 38, ()),
        (nw("B01.2", "Closer"), nw("B01.3", "Farther.") - 0.1, "guess", 38, ()),
        (nw("B01.3", "Farther."), nw("B01.3", "it"), "drive", 41, ()),
        (nw("B01.3", "it"), bs("B02.1"), "walk", 38, ()),
        (bs("B02.1"), nw("B02.1", "bulges"), "walk", 38, ()),
        (nw("B02.1", "bulges"), nw("B02.1", "Those") - 0.1, "tide", 41, ()),
        (nw("B02.1", "Those"), bs("B03.1"), "hook", 41, ()),
        (bs("B03.1"), nw("B03.1", "drags"), "walk", 38, ()),
        (nw("B03.1", "drags"), bs("B03.2"), "drive", 38, ()),
        (bs("B03.2"), nw("B03.2", "forward."), "tide", 36, ()),
        (nw("B03.2", "forward."), nw("B03.2", "wins."), "drive", 41, ()),
        (nw("B03.2", "wins."), bs("B04.1"), "hook", 43, ()),
        (bs("B04.1"), nw("B04.1", "Picture"), "guess", 38, ()),
        (nw("B04.1", "Picture"), nw("B04.1", "Fire"), "walk", 38, ()),
        (nw("B04.1", "Fire"), bs("B04.2"), "drive", 40, ()),
        (bs("B04.2"), nw("B04.2", "and", 2), "tide", 38, ()),
        (nw("B04.2", "and", 2), bs("B05.1"), "drive", 43, ()),
        (bs("B05.1"), nw("B05.1", "No.") + 0.3, "thin", 36, ()),
        (nw("B05.1", "No.") + 0.3, nw("B05.1", "and"), "walk", 41, ()),
        (nw("B05.1", "and"), bs("B05.2"), "tide", 35, ()),
        (bs("B05.2"), ret, "walk", 38, ()),
        (ret, end, "hook", 38, ()),
    ]


# the music's reveal hits (feels.py's list, old beat/word) -> the new moments
REVEALS = {("B01.2", "Sun"): ("B01.1", "moving"), ("B03.1", "sea"): ("B01.3", "Farther."),
           ("B02.2", "moved"): ("B01.3", "grow."), ("B03.2", "bulges"): ("B02.1", "bulges"),
           ("B04.2", "forward"): ("B03.2", "forward."), ("B04.2", "wins"): ("B03.2", "wins."),
           ("B05.2", "it"): ("B04.2", "slower.")}


def music(end):
    F.N = NEWN
    S_music, S_W = S.music, S.W
    S.music = lambda: (None, blocks(end))
    S.W = lambda beat, word, nth=1: nw(*REVEALS[(beat, word)])
    try:
        return F.music("A")[:NEWN]
    finally:
        S.music, S.W = S_music, S_W


def main():
    end = NEWN / R
    v, sr = sf.read(VD / "sound/voice_take/take.wav", dtype="float32", always_2d=True)
    assert sr == R, sr
    voice = np.zeros((NEWN, 2), np.float32)
    v = v[:NEWN]
    voice[: len(v)] = v if v.shape[1] == 2 else np.repeat(v, 2, 1)
    time = np.arange(NEWN) / R
    mask = np.zeros(NEWN, np.float32)
    for b in RC.NEW.values():
        for _, a, e in b["words"]:
            mask[int(max(a - 0.06, 0) * R):int((e + 0.12) * R)] = 1
    k = int(0.18 * R)
    mask = np.clip(fftconvolve(mask, np.ones(k) / k, mode="same"), 0, 1)
    vl = mix.lufs(voice[mask > 0.5])
    bed = music(end)
    bed *= S.db(vl - 14.0 - mix.lufs(bed[mask > 0.5]))
    bed *= np.maximum(S.db(4.0) ** (1 - mask), 1 + (S.db(3.0) - 1) * np.clip((1.2 - time) / 0.4, 0, 1))[:, None]
    fx, dropped = events()
    fx *= S.db(vl - 15.0 - mix.lufs(fx[np.abs(fx).max(1) > 1e-3]))
    fx *= (S.db(-3.0) ** mask)[:, None]
    full = voice + bed + fx
    out = VD / "build/recut"
    raw, lim, wav = out / "raw.wav", out / "limited.wav", out / "master.wav"
    sf.write(raw, full.astype(np.float32), R, subtype="FLOAT")
    limit = min(10 ** ((-1.8 - (-14.0 - mix.lufs(full))) / 20), 1.0)
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(raw), "-af",
                    f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={R}",
                    "-c:a", "pcm_f32le", str(lim)], check=True)
    mix.loudnorm(lim, wav, tp=-1.5)
    for f_ in (raw, lim):
        f_.unlink(missing_ok=True)
    subprocess.run([S.ffmpeg(), "-v", "error", "-y", "-i", str(out / "picture.mp4"), "-i", str(wav), "-map", "0:v",
                    "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-shortest",
                    str(out / "mixed.mp4")], check=True)
    print("mixed:", out / "mixed.mp4", "| LUFS/peak", mix.true_peak(out / "mixed.mp4"),
          "| event sounds dropped (old moment not in the re-cut):", len(dropped))


if __name__ == "__main__":
    main()
