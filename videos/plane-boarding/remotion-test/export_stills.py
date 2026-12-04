"""Export the data the 2D hero stills need (Remotion + PixiJS): both race cabins at the 2:10 mark.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/export_stills.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import cabin as K
import race as RC

CLOCK = 130
REAL = {"btf": 414, "random": 284, "steffen": 216}


def state(meth):
    tick = round(CLOCK / REAL[meth] * RC.duration(meth))
    sn = RC.run(meth)[tick]
    aisle = []
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        stow = i == seat[0] and left is not None
        blocked = not stow and i < K.ROWS and sn.aisle[i + 1] is not None
        y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
        aisle.append({"id": RC.seed_of(seat), "y": y, "side": -1 if seat[1] in "ABC" else 1,
                      "state": "stow" if stow else "jam" if blocked else "walk",
                      "lift": 0 if not stow else round(1 - left / max(total, 1), 3)})
    seated = [{"id": RC.seed_of(s), "row": s[0], "seat": s[1]} for s in sn.seated]
    waiting = [RC.seed_of(s) for s in sn.waiting]
    return {"seated": seated, "aisle": aisle, "waiting": waiting}


colors = {RC.seed_of((r, s)): RC.shirt((r, s)) for r in range(1, K.ROWS + 1) for s in "ABCDEF"}
out = {"rows": K.ROWS, "row_y": [K.row_y(r) for r in range(1, K.ROWS + 1)], "seat_x": K.SEAT_X,
       "front": K.Y_FRONT, "back": K.Y_BACK, "entry": K.ENTRY_Y, "colors": colors, "clock": "2:10",
       "race": {m: state(m) for m in ("btf", "random")}}
(HERE / "public").mkdir(exist_ok=True)
json.dump(out, open(HERE / "public" / "stills.json", "w"))
print({m: (len(v["seated"]), len(v["aisle"]), len(v["waiting"])) for m, v in out["race"].items()})
