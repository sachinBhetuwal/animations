"""Gate C hero stills (light studio, 3D), one per section.
    python -m kit.stills videos/medical-test/board/lookdev3d.py HeroS01 end videos/medical-test/board/hero_s01.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from world3d import *  # noqa: F403

COLS, ROWS, CW, CH, X0, Y0 = 40, 25, 20.6, 33.0, 62, 520
SICK = (11, 27)
FALSE = [(2, 6), (4, 33), (6, 17), (9, 3), (10, 36), (14, 12), (16, 24), (18, 8), (20, 31), (22, 19)]


def cell(r, c):
    return X0 + CW * (c + 0.5), Y0 + CH * (r + 0.5)


class HeroS01(m.ThreeDScene):
    def construct(self):
        setup(self, phi=24)
        self.add(phone(475, 690, 900, -4))
        for s, x, a, size in (("99%", 200, -6, 66), ("half", 470, 2, 66), ("under 10%", 740, -3, 40)):
            self.add(slip([(s, size, 0, INK)], x, 1245, 245, 150, a))
        self.wait(0.1)


class Town(m.ThreeDScene):
    tested = False

    def construct(self):
        setup(self, phi=30)
        lit = FALSE if self.tested else []
        plain = [cell(r, c) for r in range(ROWS) for c in range(COLS) if (r, c) != SICK and (r, c) not in lit]
        self.add(people(plain, 27, "#A9BDD6" if self.tested else BLUE, 8))
        if lit:
            self.add(people([cell(*p) for p in lit], 52, AMBER, 20))
            self.add(*[halo(*cell(*p), 24, AMBER, 4) for p in lit])
        self.add(people([cell(*SICK)], 56, RED, 24), halo(*cell(*SICK), 34, INK, 6))
        second = ("test wrong: 1 in 100", 42, 38, INK) if self.tested else ("about 1 has it", 46, 38, RED)
        self.add(slip([("1,000 people", 60, -34, INK), second], 460, 360, 540, 180, -2))
        self.wait(0.1)


class HeroS02(Town):
    pass


class HeroS03(Town):
    tested = True


class HeroS04(m.ThreeDScene):
    def construct(self):
        setup(self, phi=30)
        spots = [(115 + 142 * k, 620) for k in range(6)] + [(186 + 142 * k, 840) for k in range(5)]
        self.add(people([p for k, p in enumerate(spots) if k != 7], 135, AMBER, 40))
        self.add(people([spots[7]], 135, RED, 40), halo(*spots[7], 66, INK, 9))
        self.add(slip([("99%", 92, 0, "#9298A3")], 760, 360, 270, 165, 6, strike=True))
        self.add(slip([("11 tested positive", 50, -96, INK), ("1 really has it", 50, -28, RED),
                       ("about 9%", 106, 78, INK)], 470, 1140, 640, 340, 1.5))
        self.wait(0.1)


class HeroS05(m.ThreeDScene):
    def construct(self):
        setup(self, phi=30)
        sick, left, out = [], [], []
        for row in range(10):
            for k in range(11):
                p = (100 + 76 * k, 500 + 66 * row)
                (sick if k == 0 else left if (row, k) == (6, 7) else out).append(p)
        self.add(people(sick, 58, RED, 24), people(left, 58, AMBER, 24), people(out, 52, CLEARED, 16))
        self.add(*[halo(*p, 31, INK, 5) for p in sick], halo(*left[0], 31, AMBER, 5))
        self.add(slip([("10 groups, tested again", 44, -58, INK), ("still lit: 10 sick, 1 healthy", 44, 2, INK),
                       ("about 90%", 62, 66, RED)], 470, 1235, 650, 205, -1))
        self.wait(0.1)
