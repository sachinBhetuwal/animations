"""SNN · <Section title> (BNN.1–BNN.k): one line on what this section shows.

Template for videos/<slug>/scenes/sNN_<name>.py. See videos/sphere-area/scenes/ for real ones.
"""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]  # the workspace root (kit)
import kit.short as ks

ks.configure(__file__)  # 9:16 profile from VID_PROFILE, look.py importable: before manimgx

import manimgx as m

from common import Hero, setup_camera  # this video's shared objects (scenes/common.py)
from kit import sfx


class S02Example(ks.Short3D):  # literally "(ks.Short2D)" or "(ks.Short3D)": kit.build greps for it
    def construct(self) -> None:
        st = self.load_state("S01Hook")  # the previous scene's end state (render it first)
        setup_camera(self, st)  # 3D: same camera as the previous scene's last frame
        hero = Hero().add_to(self)  # rebuild exactly what the previous scene ended with

        # one animation per [span] in the beat's VO, in order
        self.beat("B02.1", m.AnimationGroup(hero.ballg.animate.shift(0.5 * m.UP), sfx.whoosh(0.8)))

        label = m.MathTex(r"2\pi r h", font_size=self.look.type_scale["label"], color=self.look.q("ball_area"))
        self.camera.add_fixed_in_frame_mobjects(label)  # 3D: pin WITHOUT adding; Write adds it on its span
        # Write starts invisible, so it is safe in a later span. Indicate/TransformFromCopy are not:
        # they add their mobject at the beat's start, so never use them on something not yet shown.
        self.beat("B02.2", m.Write(label))

        self.save_state(label=1.0)  # always: the next scene and the build cache need it
