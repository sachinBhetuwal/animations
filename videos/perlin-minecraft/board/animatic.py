"""Animatic (Gate D): each board held for its beat on the real voice, with burned-in captions.
Every [span] pulses the board on its words, so you can judge where motion will land.

    $env:VID_PROFILE='draft'; python -m manimgx render videos/perlin-minecraft/board/animatic.py Animatic -o videos/perlin-minecraft/build/animatic.mp4 --preset ultrafast
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]

import kit.short as ks

ks.configure(__file__, "draft")

import manimgx as m

from boards import Boards, tag  # noqa: E402  (boards.py sits beside this file)


class Animatic(ks._ShortMixin, Boards):
    def board(self, beat, note, *mobs):
        for mob in list(self.mobjects):
            if mob is not self._caption:
                self.remove(mob)
        stage = m.Group(*mobs)  # Group, not VGroup: some boards hold ImageMobjects (maps, slices)
        self.add(stage, tag(beat, note).set_opacity(0.6))
        spans = self.script.beats[beat].spans
        anims = [m.Indicate(stage, scale_factor=1.04, color=self.look.highlight) for _ in range(spans)]
        self.beat(beat, *anims)
