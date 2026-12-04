"""Animatic (Gate D): each board held for its beat on the voice, with burned-in captions and the
script's silent holds (NOTE: HOLD) after their beats. Every [span] flashes a cue dot on its words.

VOICE=edge (default until the Gemini read-through exists) uses the Edge read-through voice from
the voice cache (no requests); VOICE=project uses project.toml's [voice] (Gemini Sadaltager).

    $env:VID_PROFILE='draft'; python -m manimgx render videos/newton-moon/board/animatic.py Animatic -o videos/newton-moon/build/animatic.mp4 --preset ultrafast
"""

import os
import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]

import kit.short as ks

ks.configure(__file__, "draft")

import manimgx as m

from boards import HOLDS, Boards, note  # noqa: E402  (boards.py sits beside this file)


class Animatic(ks._ShortMixin, Boards):
    def setup(self):
        super().setup()
        if os.environ.get("VOICE", "edge") == "edge":
            from kit.narrate import DEFAULT_VOICE, EdgeVoice, load_lexicon

            lex = self.vdir / "script" / "lexicon.yaml"
            self.base_voice = EdgeVoice(name=DEFAULT_VOICE, rate=-8, pitch=0,
                                        lexicon=load_lexicon(lex) if lex.exists() else ())

    def board(self, beat, txt, *mobs, k=0):
        for mob in list(self.mobjects):
            if mob is not self._caption:
                self.remove(mob)
        stage = m.Group(*mobs)
        tip = note(beat, txt).set_opacity(0.6)
        cue = m.Dot(radius=0.1, color=self.look.q("pull")).next_to(tip, m.DOWN, buff=0.2).to_edge(m.LEFT, buff=0.4)
        self.remove(self._caption)
        self.add(stage, tip, cue, self._caption)  # caption last: always on top of the board
        spans = self.script.beats[beat].spans
        anims = [m.Indicate(cue, scale_factor=2.6, color=self.look.highlight) for _ in range(spans)]
        self.beat(beat, *anims, hold=HOLDS.get(beat, self.hold))
