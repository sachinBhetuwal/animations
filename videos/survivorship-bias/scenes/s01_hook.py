"""S01 · Hook (B01.1-B01.3, 0.0-5.91 s): the bomber comes home holed; armour drops in to ask
where it should go; it is too heavy to put everywhere, and one plate is left hovering.

The motion is common.Stage, approved at Gate C. This scene runs it from video time 0 and saves
`t_end` and `carry`, from which S02 takes the same stage on (see common.drive).
"""

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2])]

import common as C  # sets the render profile (before manimgx) and blocks new Gemini requests
import kit.short as ks
import manimgx as m

BEATS = {"B01.1": 0.0, "B01.2": C.B2, "B01.3": C.B3}  # the times Stage's motion is cued to


class S01Hook(ks.Short3D):
    hold = 0.1

    def construct(self) -> None:
        C.drive(self, C.Stage(self))
        for beat, at in BEATS.items():
            assert abs(self.time - at) < 0.02, f"{beat} starts at {self.time:.3f} s, its motion at {at}"
            self.beat(beat)
        assert abs(self.time - C.B4) < 0.02, f"S01 ends at {self.time:.3f} s, B02.1's motion starts at {C.B4}"
        fps = m.config.frame_rate
        frames = math.ceil(self.time * fps - 1e-6) + 1  # what the clip holds (179 at 30 fps)
        self.save_state(t_end=C.B4, carry=frames / fps - C.B4)
