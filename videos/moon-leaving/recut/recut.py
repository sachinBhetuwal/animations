"""Draft 3 picture by re-editing the published clean footage (no new rendering).

The user (2026-11-30): "keep the old look and reuse footage if we can with new script".
Source: build/final/stitched.mp4 (the published picture, no captions, no sound).
Every output frame at time t (new voice timeline) shows the source frame at time warp(t).
Reused beats are word-warped: words said in both takes are pinned together, so animations still
land on their words. The hook (B01.x) is assembled from hand-picked pieces.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    systemd-run --user --scope -q -p MemoryMax=4G -- env PYTHONPATH=. $PY videos/moon-leaving/recut/recut.py plan
    systemd-run --user --scope -q -p MemoryMax=4G -- env PYTHONPATH=. $PY videos/moon-leaving/recut/recut.py render

Writes recut/map.json (new time -> old time, per frame) and build/recut/picture.mp4.
"""

from __future__ import annotations

import difflib
import io
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

VD = Path(__file__).resolve().parents[1]
FPS = 30
W, H = 720, 1280
SRC = VD / "build/final/stitched.mp4"
OUT = VD / "build/recut/picture.mp4"
SCENES = [("S01Hook", 13.57), ("S02Proof", 21.07), ("S03Tide", 23.53), ("S04Lead", 21.37), ("S05Out", 19.63),
          ("S06End", 16.33)]
SRC_LEN = sum(d for _, d in SCENES)


def ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def norm(w):
    return re.sub(r"[^a-z']", "", w.lower())


def old_beats():
    """Old beats with absolute words (stitched timeline)."""
    out, off = {}, 0.0
    for cls, dur in SCENES:
        for b in json.loads((VD / f"build/beats/{cls}.json").read_text()):
            out[b["beat"]] = dict(start=off + b["start"], end=off + b["end"],
                                  words=[(w, off + s, off + e) for w, s, e in b["words"]])
        off += dur
    return out


def new_beats():
    d = json.loads((VD / "sound/voice_take/cut_report.json").read_text())
    return {b["beat"]: dict(start=b["from"], end=b["to"], words=[tuple(w) for w in b["words"]]) for b in d}


OLD, NEW = old_beats(), new_beats()
TAKE_END = max(b["end"] for b in NEW.values())
TAIL = 0.6  # hold after the last word, as the old video did
DUR = TAKE_END + TAIL


def nw(beat, word, nth=1):
    """Start time of the nth occurrence of `word` in a new beat."""
    k = 0
    for w, s, e in NEW[beat]["words"]:
        if norm(w) == norm(word):
            k += 1
            if k == nth:
                return s
    raise KeyError((beat, word, nth))


def word_warp(new_id, old_id, min_gap=1.4, old_end=None):
    """Anchors (new_t, old_t) pinning words both takes share, thinned to >= min_gap s apart."""
    n, o = NEW[new_id], OLD[old_id]
    a = [norm(w) for w, _, _ in n["words"]]
    b = [norm(w) for w, _, _ in o["words"]]
    anc = [(n["start"], o["start"])]
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            anc.append((n["words"][blk.a + k][1], o["words"][blk.b + k][1]))
    anc.append((n["end"], old_end if old_end is not None else o["end"]))
    anc.sort()
    keep = [anc[0]]
    for p in anc[1:-1]:
        if p[0] - keep[-1][0] >= min_gap and p[1] > keep[-1][1] + 0.05:
            keep.append(p)
    if anc[-1][0] - keep[-1][0] < min_gap * 0.5 and len(keep) > 1:
        keep.pop()
    keep.append(anc[-1])
    return keep


def plan():
    """List of pieces: (new_t0, new_t1, [(new_t, old_t), ...]); a cut between pieces."""
    P = []

    def piece(t0, t1, o0, o1):
        P.append((t0, t1, [(t0, o0), (t1, o1)]))

    # B01.1 "The tide on this beach is slowly moving the Moon." -> frame 0 and its push-in, before the
    # dotted line appears (old ~2.9 s)
    b2 = NEW["B01.2"]["start"]
    piece(0.0, nw("B01.2", "Wait."), 0.0, 2.75)
    # "Wait. Isn't it the other way round?" -> the end beach (Moon over the sea, calm)
    t_moon = nw("B01.2", "The")
    piece(nw("B01.2", "Wait."), t_moon, 108.2, 109.6)
    # "The Moon pulls on the sea, and that's what makes the tide." -> the tide running up the beach
    t_and = nw("B01.2", "And")
    piece(t_moon, t_and, 37.0, 39.95)
    # "And gravity only pulls things together. So if the sea pulls back on the Moon," -> end beach, lift
    t_which = nw("B01.2", "which")
    piece(t_and, t_which, 109.6, 114.9)
    # "which way should the Moon go?" -> frame 0 again as the dotted line draws to the Moon
    t_closer = nw("B01.2", "Closer")
    piece(t_which, t_closer, 1.6, 3.6)
    # "Closer to us, or farther away?" + the held pause -> slow drift over the held line (no shrink yet)
    t_far = nw("B01.3", "Farther.")
    piece(t_closer, t_far, 3.6, 4.55)
    # B01.3 "Farther." -> the Moon shrinks in place (old 'drifting away')
    t_astro = nw("B01.3", "Astronauts")
    piece(t_far, t_astro, 4.6, 7.4)
    # "Astronauts left mirrors up there," -> the reflector on the Moon
    t_and3 = nw("B01.3", "and")
    piece(t_astro, t_and3, 15.0, 17.6)
    # "and lasers bouncing off them show" -> the beam from Earth to the Moon
    t_it = nw("B01.3", "it")
    piece(t_and3, t_it, 22.0, 24.4)
    # "it creeps away every year, about as fast as your fingernails grow." -> old B02.2 (word-warped)
    # (old B02.2 goes on to "two metres away", which draft 3 dropped: stop after "grow.")
    o = OLD["B02.2"]
    grow = next(e for w, _, e in o["words"] if norm(w) == "grow")
    P.append((t_it, NEW["B01.3"]["end"],
              [(t_it, o["words"][3][1])] + [p for p in word_warp("B01.3", "B02.2", old_end=grow + 0.3)
                                            if p[0] > t_it + 0.5]))
    # the rest: same wording, word-warped
    for new_id, old_id, old_end in [("B02.1", "B03.2", None), ("B03.1", "B04.1", None), ("B03.2", "B04.2", None),
                                    ("B04.1", "B05.1", None), ("B04.2", "B05.2", 99.15), ("B05.1", "B06.1", 107.95),
                                    ("B05.2", "B06.2", None)]:
        P.append((NEW[new_id]["start"], NEW[new_id]["end"], word_warp(new_id, old_id, old_end=old_end)))
    # the last piece runs on past the last word (the tail), on the old video's own ending
    t0, t1, anc = P[-1]
    P[-1] = (t0, DUR, anc[:-1] + [(t1, anc[-1][1]), (DUR, min(SRC_LEN - 1 / FPS, anc[-1][1] + TAIL))])
    return P


def frame_map(P):
    m = []
    for i in range(int(round(DUR * FPS))):
        t = (i + 0.5) / FPS
        for t0, t1, anc in P:
            if t0 <= t < t1 or (t1 == P[-1][1] and t >= t0):
                xs, ys = zip(*anc)
                m.append(float(np.interp(t, xs, ys)))
                break
        else:
            raise ValueError(f"no piece covers t={t:.2f}")
    return m


def report(P):
    for t0, t1, anc in P:
        xs, ys = np.array([a[0] for a in anc]), np.array([a[1] for a in anc])
        sp = np.diff(ys) / np.maximum(np.diff(xs), 1e-6)
        print(f"{t0:7.2f}-{t1:7.2f}  old {ys[0]:7.2f}-{ys[-1]:7.2f}  speed {sp.min():.2f}..{sp.max():.2f}")


def render(m):
    OUT.parent.mkdir(parents=True, exist_ok=True)
    need = sorted(set(int(np.floor(t * FPS)) for t in m) | set(int(np.floor(t * FPS)) + 1 for t in m))
    need_s = set(need)
    store = {}
    dec = subprocess.Popen([ffmpeg(), "-v", "error", "-i", str(SRC), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           stdout=subprocess.PIPE)
    i = 0
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        if i in need_s:
            b = io.BytesIO()
            Image.frombuffer("RGB", (W, H), buf).save(b, "JPEG", quality=96)
            store[i] = b.getvalue()
        i += 1
    dec.wait()
    last = i - 1
    enc = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                            "-pix_fmt", "yuv420p", str(OUT)], stdin=subprocess.PIPE)

    def get(k):
        k = min(max(k, 0), last)
        while k not in store:
            k -= 1
        return np.asarray(Image.open(io.BytesIO(store[k])), np.float32)

    for t in m:
        x = t * FPS - 0.5
        k = int(np.floor(x)); a = x - k
        f = get(k) if a < 0.15 else get(k + 1) if a > 0.85 else get(k) * (1 - a) + get(k + 1) * a
        enc.stdin.write(np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"{OUT}: {len(m) / FPS:.2f} s")


if __name__ == "__main__":
    P = plan()
    report(P)
    m = frame_map(P)
    (VD / "recut/map.json").write_text(json.dumps({"fps": FPS, "old_t": [round(x, 4) for x in m]}))
    if sys.argv[1:] == ["render"]:
        render(m)
