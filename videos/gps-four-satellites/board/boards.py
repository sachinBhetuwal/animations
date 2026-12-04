"""Boards = the tracker world (scenes/common.py) at each beat's key state, in the final renderer.

    python -m kit.stills videos/gps-four-satellites/board/boards.py Board_B04_2 end out.png
    python board/render_boards.py   -> board/frames/B*.png + boards sheets

STATES[beat] = (view name, tracker values at the beat's key moment, TOP text or None).
The animatic (board/animatic.py) tweens from state to state on the real voice.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "scenes"), str(HERE.parent), str(HERE.parents[2])]

import manimgx as m

import os
m.config.pixel_width, m.config.pixel_height = (1080, 1920) if os.environ.get('BOARD_HI') else (540, 960)
import common as C  # noqa: E402

m.config.background_color = C.LOOK.background

ALL3 = dict(sat1=1, sat2=1, sat3=1)
ALL4 = dict(sat1=1, sat2=1, sat3=1, sat4=1)
LOCAL = dict(local=1, earth_lights=0)
SPH3 = dict(sph1=1, sph2=1, sph3=1)

STATES = {
    "B01.1": ("hook", dict(**ALL4, wf1=1, wfa1=0.6, wf2=1, wfa2=0.6, wf3=1, wfa3=0.6), None),
    "B01.2": ("hook", dict(**ALL4, wf4=1, wfa4=0.8), ("WHEN?", "time")),
    "B02.1": ("constellation", dict(**ALL4, others=1, rings=1, altbar=1, orbit=0.3), ("20,200 km", "text")),
    "B02.2": ("sat1", dict(**ALL4, dim2=0.35, dim3=0.35, dim4=0.35, clock_atomic=1, wf1=0.3, wfa1=1), None),
    "B02.3": ("range1", dict(**ALL4, clock_atomic=1, wf1=1, wfa1=0.5, wf2=1, wfa2=0.4), None),
    "B03.1": ("range1", dict(**ALL4, dim2=0.35, dim3=0.35, dim4=0.35, wf1=0.7, wfa1=1), ("68.3 ms", "time")),
    "B03.2": ("range1", dict(**ALL4, dim2=0.35, dim3=0.35, dim4=0.35, wf1=1, wfa1=1, line1=1), ("= 20,483 km", "text")),
    "B03.3": ("sphere1", dict(**ALL4, dim2=0.35, dim3=0.35, dim4=0.35, sph1=1), None),
    "B04.1": ("meet", dict(**ALL3, sph1=1, sph2=1, ring12=1), None),
    "B04.2": ("meet", dict(**ALL3, **SPH3, ring12=1, pts=1, far=1), None),
    "B04.3": ("ground", dict(**ALL3, **SPH3, **LOCAL, tr1=1, tr2=1, tr3=1), None),
    "B04.4": ("ground", dict(**ALL3, **SPH3, **LOCAL, tr1=1, tr2=1, tr3=1), None),
    "B05.1": ("ground", dict(**ALL3, **SPH3, **LOCAL, tr1=1, tr2=1, tr3=1, clock_atomic=1, clock_phone=1), None),
    "B05.2": ("ground", dict(**ALL3, **SPH3, **LOCAL, tr1=1, tr2=1, tr3=1, clock_atomic=1, clock_phone=1, bias=10),
              ("1 µs = 300 m", "text")),
    "B05.3": ("gap", dict(**ALL3, **SPH3, **LOCAL, tr1=1, tr2=1, tr3=1, clock_atomic=1, clock_phone=1, bias=10,
                          fix=1, you=0, you_ghost=1), None),
    "B06.1": ("gap", dict(**ALL4, **SPH3, sph4=1, **LOCAL, tr1=1, tr2=1, tr3=1, tr4=1, clock_phone=1, bias=10,
                          fix=1, you=0, you_ghost=1), None),
    "B06.2": ("gap", dict(**ALL4, **SPH3, sph4=1, **LOCAL, tr1=1, tr2=1, tr3=1, tr4=1, clock_phone=1, bias=10,
                          fix=1, gap=1, you=0, you_ghost=1), ("?", "error")),
    "B06.3": ("fix", dict(**ALL4, **SPH3, sph4=1, **LOCAL, tr1=1, tr2=1, tr3=1, tr4=1, clock_phone=1, bias=0,
                          fix=0, gap=0, you=1), None),
    "B06.4": ("fix", dict(**ALL4, **LOCAL, tr1=1, tr2=1, tr3=1, tr4=1, clock_phone=1, axes=1), ("x  y  z  t", "text")),
    "B06.5": ("bonus", dict(**ALL4, clock_atomic=1, clock_phone=1, phone_lock=1, threads=1), None),
    "B07.1": ("relativity", dict(sat1=1, clock_atomic=1), ("+45 µs   −7 µs", "time")),
    "B07.2": ("relativity", dict(sat1=1, clock_atomic=1), ("+38 µs / day", "time")),
    "B07.3": ("hook", dict(**ALL4, clock_atomic=0), ("10.22999999543 MHz", "time")),
    "B08.1": ("hook", dict(**ALL4, wf1=0.08, wfa1=1, wf2=0.05, wfa2=1, wf3=0.1, wfa3=1), None),
}


def top_text(spec):
    if spec is None:
        return None
    s, role = spec
    col = {"time": C.GOLD, "error": C.RED, "text": C.LOOK.highlight}[role]
    t = C.text(s, 60, col)
    return t.move_to(C.layout.TOP.center + m.DOWN * 0.1)


def state(beat):
    v, vals, top = STATES[beat]
    st = C.view_values(v)
    st.update(vals)
    return st, top


def _make(beat):
    class _B(m.ThreeDScene):
        def construct(self):
            st, top = state(beat)
            C.World(self, st)
            C.clocks(self)
            t = top_text(top)
            if t is not None:
                self.add_fixed_in_frame_mobjects(t)
            from kit import captions, layout
            from kit import script as KS

            sc = KS.parse(HERE.parent / "script" / "script.md")
            words = sc.beats[beat].text.split()
            chunk = captions.chunks_text(words, C.LOOK.captions)[0] if hasattr(captions, "chunks_text") else words[:6]
            self.add_fixed_in_frame_mobjects(captions.chunk_mobject(chunk, None, C.LOOK.captions)
                                             .move_to(layout.CAPTION.center))
            tag = C.text(beat, 26, "#FFFFFF", "MEDIUM").to_corner(m.UL, buff=0.25)
            self.add_fixed_in_frame_mobjects(tag)
            self.wait(0.1)
    _B.__name__ = "Board_" + beat.replace(".", "_")
    return _B


for _b in STATES:
    globals()["Board_" + _b.replace(".", "_")] = _make(_b)
