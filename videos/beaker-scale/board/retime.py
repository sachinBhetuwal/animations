"""The shots were choreographed on the first take. This maps its times onto the current take, word
by word, so every visual event stays on its word.  old = build/v2/beat_timings.json"""
import json
from pathlib import Path
import numpy as np
import soundfile as sf

V = Path(__file__).resolve().parents[1]
OLD = json.loads((V / "build/v2/beat_timings.json").read_text())
NEW = json.loads((V / "board/beat_timings.json").read_text())
info = sf.info(V / "sound/audition/Puck/take.wav")
_last = [w for w in NEW[-1]["words"] if w[2] is not None][-1][2]
DUR = round(min(info.duration + 0.4, _last + 0.7) * 30) / 30
THEN = NEW[-1]["words"][12][1]          # "Then tell me": the closing question starts
CLOSE = THEN - 0.2

pairs = []
for o, n in zip(OLD, NEW):
    pairs.append((o["start"], n["start"]))
    words = list(zip(o["words"], n["words"]))
    if o["beat"] == "B06.1":
        words = words[:12]
    pairs += [(a[1], b[1]) for a, b in words if a[1] is not None and b[1] is not None]
pairs += [(111.30, CLOSE), (117.23, DUR)]


def _mono(ps):
    out = []
    for a, b in sorted(ps):
        if not out or (a > out[-1][0] + 1e-3 and b > out[-1][1] + 1e-3):
            out.append((a, b))
    return np.array(out).T


_o, _n = _mono(pairs)
warp = lambda t: float(np.interp(t, _o, _n))      # old time -> new
unwarp = lambda t: float(np.interp(t, _n, _o))    # new time -> old

# the closing shot was keyed on its own take (clip time = word time + 0.15)
_e = json.loads((V / "sound/audition/Puck_ending/words.json").read_text())
_c = _mono([(0.0, 0.0)] + [(a[1] + 0.15, b[1] - CLOSE) for a, b in zip(_e, NEW[-1]["words"][12:]) if b[1] is not None]
           + [(9.2, DUR - CLOSE)])
close_unwarp = lambda t: float(np.interp(t, _c[1], _c[0]))

# old start and end of each 3D shot
SHOTS = {"B021": (6.63, 13.30), "B031": (13.30, 19.38), "B041": (52.45, 70.96), "B042": (70.96, 76.57),
         "B051": (76.57, 79.10), "B052b": (98.10, 102.80)}
