"""Animatic (Gate D): each board held for its beat on the real voice, with burned-in captions.
Every [span] pulses the board on its words, so you can judge where motion will land.

    $env:VID_PROFILE='draft'; python -m manimgx render videos/honest-map/board/animatic.py Animatic -o videos/honest-map/build/animatic.mp4 --preset ultrafast
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]

import kit.short as ks

ks.configure(__file__, "draft")

import manimgx as m

from boards import Boards, note  # noqa: E402  (boards.py sits beside this file)


class Animatic(ks._ShortMixin, Boards):
    def board(self, beat, txt, *mobs, k=0):
        for mob in list(self.mobjects):
            if mob is not self._caption:
                self.remove(mob)
        stage = m.VGroup(*mobs)
        tip = note(beat, txt).set_opacity(0.6)
        # Span cue: a gold dot that flashes on each [span]'s words. Pulsing the whole board
        # recoloured the maps to solid cream mid-beat.
        cue = m.Dot(radius=0.1, color=self.look.q("area")).next_to(tip, m.DOWN, buff=0.2).to_edge(m.LEFT, buff=0.4)
        self.add(stage, tip, cue)
        spans = self.script.beats[beat].spans
        anims = [m.Indicate(cue, scale_factor=2.6, color=self.look.highlight) for _ in range(spans)]
        self.beat(beat, *anims)
