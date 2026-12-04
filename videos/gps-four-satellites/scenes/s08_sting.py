"""S08 · Sting (B08.1): three for where, one for when; ends on S01's frame 0 (loop)."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m

import common as C
from s07_einstein import CARD_IN, CARD_OUT

FRAME0 = dict(wf1=0.35, wf2=0.25, wf3=0.45)
SPEED = 0.36  # S01's wavefront speed (radius fraction / s)


class S08Sting(ks.Short3D):
    def construct(self):
        C.start(self, "S07Einstein")
        card = C.photo_card(C.HERE.parent / "assets" / "media" / "einstein_portrait.png",
                            "Photo: F. Schmutzer, 1921 (public domain)", height=2.0)
        card.move_to(CARD_IN)
        self.camera.add_fixed_in_frame_mobjects(card)
        self.add(card)
        C.top(self, "top_end1", "3 for where", C.LOOK.highlight, 64, dy=0.32)
        C.top(self, "top_end2", "1 for when", C.GOLD, 64, dy=-0.4)

        b = "B08.1"
        s_one = C.wt(self, b, "one for when")
        C.beat(self, b,
               m.AnimationGroup(C.to(self, run_time=0.01, wf4=0.0, wfa4=1.0),
                                C.later(0.02, C.to(self, run_time=1.2, rate_func=m.linear, wf4=1.0)),
                                C.to(self, run_time=0.4, rate_func=m.rush_from, top_end2=1.0)),
               at=[(0.0, m.AnimationGroup(card.animate(run_time=0.6, rate_func=m.ease_in_cubic).move_to(CARD_OUT),
                                          C.CamMove(self, "hook", run_time=1.0),
                                          C.later(0.3, C.to(self, run_time=0.4, top_end1=1.0))))],
               hold=0.0)
        # tail: everything settles back to frame 0. The three wavefronts relaunch from their satellites
        # at S01's speed so they pass through S01's frame-0 radii exactly at the cut.
        tail = max(FRAME0[k] for k in FRAME0) / SPEED
        launches = []
        for k in (1, 2, 3):
            r0 = FRAME0[f"wf{k}"]
            d = r0 / SPEED
            launches.append(C.later(tail - d, m.AnimationGroup(
                C.to(self, run_time=0.01, **{f"wf{k}": 0.0, f"wfa{k}": 1.0}),
                C.later(0.01, C.to(self, run_time=d - 0.01, rate_func=m.linear, **{f"wf{k}": r0})))))
        self.play(m.AnimationGroup(*launches,
                                   C.to(self, run_time=min(0.6, tail), top_end1=0.0, top_end2=0.0, wfa4=0.0),
                                   C.later(0.2, C.to(self, run_time=0.8, sat4=0.0)),
                                   C.to(self, run_time=tail, rate_func=m.linear)))
        self.save_state(**C.tracker_state(self))
