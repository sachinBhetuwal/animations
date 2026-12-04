"""Export the boarding sims and the voice beat timings for the Remotion build.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/export_sim.py
public/sim.json: {method: {ticks: [ {id: [x, y, state, side, lift_or_k]} ]}}  (cabin metres; queue -> k)
public/beats.json: the beat list from board/beat_timings.json"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import cabin as K
import race as RC


def tick_state(sn):
    out = {}
    for seat in sn.seated:
        x, y, _ = K.seat_pos(*seat)
        out[RC.seed_of(seat)] = [round(float(x), 3), round(float(y), 3), "sit", 0, 0]
    for i, p in enumerate(sn.aisle):
        if p is None:
            continue
        seat, left, total = p
        y = K.row_y(i) + 0.15 if i > 0 else K.ENTRY_Y
        side = -1 if seat[1] in "ABC" else 1
        if i == seat[0] and left is not None:
            out[RC.seed_of(seat)] = [round(side * 0.06, 3), round(y, 3), "stow", side, round(1 - left / max(total, 1), 3)]
        else:
            blocked = i < K.ROWS and sn.aisle[i + 1] is not None
            out[RC.seed_of(seat)] = [0.0, round(y, 3), "jam" if blocked else "walk", 0, 0]
    for k, seat in enumerate(sn.waiting):
        out[RC.seed_of(seat)] = [0, 0, "queue", 0, k]
    return out


sim = {m: {"ticks": [tick_state(sn) for sn in RC.run(m)]} for m in ("btf", "random", "steffen")}
json.dump(sim, open(HERE / "public" / "sim.json", "w"), separators=(",", ":"))
shutil.copy(HERE.parent / "board" / "beat_timings.json", HERE / "public" / "beats.json")
shutil.copy(HERE.parent / "sound" / "voice_take" / "take.wav", HERE / "public" / "voice.wav")
print({m: len(v["ticks"]) for m, v in sim.items()}, (HERE / "public" / "sim.json").stat().st_size)
