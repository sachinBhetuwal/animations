"""Export 10 s of the random-boarding sim for the engine tests (Remotion and Blender).
Positions in metres, cabin coordinates: x across (seats at +-0.5..1.4), y along (front +6.3, back -5.5).
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/export_hook.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import cabin as K
import race as RC
from look import LOOK

FPS, SECONDS = 30, 10
TICKS = 150          # sim ticks shown in the 10 s


def at(tick):
    sn = RC.run("random")[tick]
    out = {}
    for seat in sn.seated:
        x, y, _ = K.seat_pos(*seat)
        out[RC.seed_of(seat)] = [x, y, "sit", 0]
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
        side = -1 if seat[1] in "ABC" else 1
        if i == seat[0] and left is not None:
            out[RC.seed_of(seat)] = [0.0, y, "stow", side, 1 - left / max(total, 1)]
        else:
            blocked = i < K.ROWS and sn.aisle[i + 1] is not None
            out[RC.seed_of(seat)] = [0.0, y, "jam" if blocked else "walk", 0]
    for k, seat in enumerate(sn.waiting[:30]):  # the line outside: from the door forward along +y
        out[RC.seed_of(seat)] = [0.0, K.Y_FRONT + 0.6 + 0.62 * k, "queue", 0]
    return out


seats = {RC.seed_of((r, s)): RC.shirt((r, s)) for r in range(1, K.ROWS + 1) for s in "ABCDEF"}
frames = []
for f in range(FPS * SECONDS):
    t = f / (FPS * SECONDS) * TICKS
    a, b = at(int(t)), at(min(int(t) + 1, TICKS))
    k = t - int(t)
    fr = {}
    for sid in set(a) | set(b):
        pa, pb = a.get(sid), b.get(sid)
        if pa and pb:
            p = [pa[0] + (pb[0] - pa[0]) * k, pa[1] + (pb[1] - pa[1]) * k] + pb[2:]
        else:
            p = pa or pb
        fr[sid] = [round(p[0], 3), round(p[1], 3)] + p[2:]
    frames.append(fr)
json.dump({"fps": FPS, "rows": K.ROWS, "row_y": [K.row_y(r) for r in range(1, K.ROWS + 1)],
           "seat_x": K.SEAT_X, "front": K.Y_FRONT, "back": K.Y_BACK, "colors": seats,
           "palette": {"gold": LOOK.q("stow"), "red": LOOK.q("wait")}, "frames": frames},
          open(HERE / "hook.json", "w"))
print(HERE / "hook.json", len(frames), "frames")
