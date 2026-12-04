"""Animatic (Gate D): the board states, tweened beat to beat on the real voice with real captions.

    $env:VID_PROFILE='draft'; .\.venv\Scripts\python.exe -m manimgx render videos\gps-four-satellites\board\animatic.py Animatic -o videos\gps-four-satellites\build\animatic.mp4 --preset ultrafast
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]
import kit.short as ks  # noqa: E402

ks.configure(HERE.parent / "scenes" / "common.py")

import manimgx as m  # noqa: E402

import boards as B  # noqa: E402
import common as C  # noqa: E402


class Animatic(ks.Short3D):
    def construct(self):
        first = list(B.STATES)[0]
        st, _ = B.state(first)
        C.World(self, st)
        C.clocks(self)
        tops = {}
        for b, (_, _, top) in B.STATES.items():
            t = B.top_text(top)
            if t is not None:
                key = "top_" + b.replace(".", "_")
                tops[b] = key
                C.fade_text(self, t, key)
        prev_top = None
        for b in B.STATES:
            v, vals, _ = B.STATES[b]
            n = self.script.beats[b].spans
            moves = [C.CamMove(self, v, run_time=1.2, rate_func=m.smooth)]
            full = {**C.DEFAULTS, **vals}
            moves.append(C.to(self, run_time=1.2, **{k: full[k] for k in full if k in self.T and
                                                       k not in ("ex", "ey", "ez", "tx", "ty", "tz", "lz", "fd", "sx", "sy",
                                                                 "drift")}))
            if prev_top:
                moves.append(C.to(self, run_time=0.4, **{prev_top: 0.0}))
            if b in tops:
                moves.append(C.later(0.6, C.to(self, run_time=0.5, **{tops[b]: 1.0})))
            prev_top = tops.get(b)
            spans = [m.Wait(0.05) for _ in range(n)]
            C.beat(self, b, *spans, at=[(0.0, m.AnimationGroup(*moves))])
        self.save_state(**C.tracker_state(self))
