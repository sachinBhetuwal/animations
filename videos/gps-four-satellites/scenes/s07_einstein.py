"""S07 · Einstein's correction (B07.1-B07.3): +45 / -7 / +38 µs a day; clocks tuned slow; photo card."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
import kit.short as ks

ks.configure(__file__)

import manimgx as m
import numpy as np

import common as C

CARD_IN = np.array([-0.75, C.layout.TOP.center[1] - 0.95, 0])
CARD_OUT = CARD_IN + np.array([-6.0, 0, 0])


class S07Einstein(ks.Short3D):
    def construct(self):
        C.start(self, "S06Fourth")
        C.top(self, "top_grav", "+45 µs", C.GOLD, 64, dx=-1.6)
        C.top(self, "top_speed", "−7 µs", "#9FB4D8", 64, dx=1.15)
        C.top(self, "top_net", "+38 µs / day", C.GOLD, 72, dy=0.32)
        C.top(self, "top_km", "> 10 km of error / day", C.RED, 40, dy=-0.55)
        C.top(self, "top_f0", "10.23 MHz", C.GOLD, 72)
        C.top(self, "top_f1", "10.22999999543 MHz", C.GOLD, 60, dy=0.25)
        C.top(self, "top_f1b", "set slow before launch", "#C8CEDA", 36, dy=-0.45)

        b = "B07.1"
        C.beat(self, b, C.to(self, run_time=0.5, rate_func=m.rush_from, top_grav=1.0),
               C.to(self, run_time=0.5, rate_func=m.rush_from, top_speed=1.0),
               at=[(0.0, m.AnimationGroup(C.CamMove(self, "relativity", run_time=3.2, rate_func=m.ease_in_out_cubic),
                                          C.to(self, run_time=0.8, threads=0.0, clock_phone=0.0, phone_lock=0.0),
                                          C.later(1.0, C.to(self, run_time=1.0, sat2=0.0, sat3=0.0, sat4=0.0))))],
               hold=0.2)

        b = "B07.2"
        C.beat(self, b,
               m.AnimationGroup(C.to(self, run_time=0.4, top_grav=0.0, top_speed=0.0),
                                C.later(0.2, C.to(self, run_time=0.5, rate_func=m.rush_from, top_net=1.0))),
               C.to(self, run_time=0.5, top_km=1.0),
               at=[(0.0, C.CamMove(self, C.view(C.VIEWS["relativity"]["eye"], C.VIEWS["relativity"]["target"],
                                                C.VIEWS["relativity"]["zoom"] * 0.85, C.VIEWS["relativity"]["fd"],
                                                C.VIEWS["relativity"]["screen"]), run_time=8.0, rate_func=m.linear))],
               hold=0.2)

        card = C.photo_card(C.HERE.parent / "assets" / "media" / "einstein_portrait.png",
                            "Photo: F. Schmutzer, 1921 (public domain)", height=2.0)
        card.move_to(CARD_OUT)
        self.camera.add_fixed_in_frame_mobjects(card)
        self.add(card)

        b = "B07.3"
        C.beat(self, b,
               m.Succession(m.AnimationGroup(C.to(self, run_time=0.4, top_net=0.0, top_km=0.0),
                                             C.to(self, run_time=0.4, top_f0=1.0)),
                            m.AnimationGroup(C.to(self, run_time=0.4, top_f0=0.0),
                                             C.to(self, run_time=0.5, top_f1=1.0, top_f1b=1.0))),
               m.AnimationGroup(C.to(self, run_time=0.3, top_f1=0.0, top_f1b=0.0),
                                card.animate(run_time=0.6, rate_func=m.ease_out_cubic).move_to(CARD_IN),
                                C.CamMove(self, "hook", run_time=3.0, rate_func=m.ease_in_out_cubic),
                                C.later(0.8, C.to(self, run_time=1.2, sat1=1.0, sat2=1.0, sat3=1.0, sat4=1.0,
                                                  clock_atomic=0.0))),
               hold=0.3)
        self.save_state(**C.tracker_state(self), card=1.0)
