"""Gate C hero stills, one per section.
    python -m kit.stills videos/medical-test/board/lookdev.py HeroS01 end videos/medical-test/board/hero_s01.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *  # noqa: F403

COLS, ROWS, CW, CH, X0, Y0 = 40, 25, 20.4, 33.0, 72, 500
SICK = (11, 27)
FALSE = [(2, 6), (4, 33), (6, 17), (9, 3), (10, 36), (14, 12), (16, 24), (18, 8), (20, 31), (22, 19)]


def cell(r, c):
    return X0 + CW * (c + 0.5), Y0 + CH * (r + 0.5)


class HeroS01(m.Scene):
    def construct(self):
        self.add(desk(), shadow(520, 800, 470, 700, 70, 180, 38))
        self.add(rect(520, 800, 470, 700, "#05070A", r=76), rect(486, 766, 470, 700, "#EEF2F7", r=60),
                 rect(150, 34, 470, 346, "#05070A", r=17))
        self.add(text("Your test result", 40, 470, 440, "#5B6678", "MEDIUM"),
                 rect(400, 150, 470, 590, X["ink"], r=26), text("POSITIVE", 76, 470, 590, Q("positive")),
                 text("Rare disease", 40, 470, 720, X["ink"]),
                 text("1 in 1,000 people have it", 40, 470, 800, "#5B6678", "MEDIUM"),
                 text("Test accuracy", 36, 470, 900, "#5B6678", "MEDIUM"), text("99%", 100, 470, 990, X["ink"]))
        for s, x, a in (("99%", 200, -5), ("half", 470, 2), ("under 10%", 740, -3)):
            self.add(slip([(s, 56 if len(s) < 6 else 42, 4, X["ink"])], x, 1215, 245, 150, a))


class HeroS03(m.Scene):
    def construct(self):
        self.add(desk(), rect(850, 860, 480, 912, "#0B0F17", r=28, opacity=0.62))
        for r in range(ROWS):
            for c in range(COLS):
                x, y = cell(r, c)
                if (r, c) == SICK or (r, c) in FALSE:
                    continue
                self.add(person(x, y, 25, Q("healthy"), opacity=0.55))
        for r, c in FALSE:
            self.add(person(*cell(r, c), 54, Q("positive")))
        self.add(person(*cell(*SICK), 40, Q("sick"), ring=True))
        self.add(slip([("1,000 people", 52, -34, X["ink"]), ("test wrong: 1 in 100", 38, 36, X["ink"])], 440, 345, 560, 170, -2))


class HeroS04(m.Scene):
    def construct(self):
        self.add(desk(), rect(850, 520, 480, 720, "#0B0F17", r=28, opacity=0.62))
        spots = [(140 + 136 * k, 600) for k in range(6)] + [(208 + 136 * k, 840) for k in range(5)]
        for k, (x, y) in enumerate(spots):
            self.add(person(x, y, 128, Q("sick") if k == 7 else Q("positive"), ring=k == 7))
        self.add(slip([("11 tested positive", 46, -92, X["ink"]), ("1 really has it", 46, -24, "#C4343C"),
                       ("about 9%", 96, 76, X["ink"])], 470, 1160, 620, 320, 2))
        self.add(slip([("99%", 90, 0, "#8A8F99")], 760, 360, 270, 160, 6),
                 m.Line(P(645, 405), P(875, 315), color="#C4343C", stroke_width=12))


class HeroS05(m.Scene):
    def construct(self):
        self.add(desk(), rect(850, 680, 480, 792, "#0B0F17", r=28, opacity=0.62))
        for row in range(10):
            for k in range(11):
                x, y = 100 + 76 * k, 495 + 66 * row
                if k == 0:
                    self.add(person(x, y, 52, Q("sick"), ring=True))
                elif (row, k) == (6, 7):
                    self.add(person(x, y, 52, Q("positive")))
                else:
                    self.add(person(x, y, 52, X["cleared"]))
        self.add(slip([("10 groups, tested again", 40, -52, X["ink"]), ("still lit: 10 sick, 1 healthy", 40, 4, X["ink"]),
                       ("about 90%", 56, 62, "#C4343C")], 470, 1225, 640, 195, -1))


class HeroS02(m.Scene):
    def construct(self):
        self.add(desk(), rect(850, 860, 480, 912, "#0B0F17", r=28, opacity=0.62))
        for r in range(ROWS):
            for c in range(COLS):
                if (r, c) != SICK:
                    self.add(person(*cell(r, c), 25, Q("healthy"), opacity=0.85))
        self.add(person(*cell(*SICK), 46, Q("sick"), ring=True))
        self.add(slip([("1,000 people", 56, -34, X["ink"]), ("about 1 has it", 46, 38, "#C4343C")], 440, 345, 520, 175, 2))
