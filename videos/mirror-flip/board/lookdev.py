"""Gate C hero stills, one per section.
    python -m kit.stills videos/mirror-flip/board/lookdev.py HeroS01 end videos/mirror-flip/board/hero_s01.png
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mirror_world import *  # noqa: F403

LOW = (-1.45, -3.5, 0.95)  # the card held low to one side, so its reflection stands clear


class HeroS01(m.ThreeDScene):
    def construct(self):
        setup(self)
        self.add(card(LOW, TURN_SIDE), mirror())
        self.wait(0.1)


class HeroS02(m.ThreeDScene):
    def construct(self):
        setup(self)
        # at the eye, the card turned over its top hides its own reflection
        self.add(card((0.0, -2.6, 2.1), TURN_OVER, w=3.6, h=2.1, reflection=False), mirror())
        for label, px, size, a in (("backwards", 210, 46, -4), ("upside down", 475, 40, 2), ("normal", 740, 50, -2)):
            im = Image.new("RGB", (520, 280), "white")
            ImageDraw.Draw(im).text((260, 140), label, font=w3.font(size * 2 - 8, "ExtraBold"), fill=w3.INK, anchor="mm")
            x = (px - 475) / 135 * 0.98
            self.add(plate((x, -4.3, 0.6), 1.85, 1.0, image=im))
        self.wait(0.1)


class HeroS03(m.ThreeDScene):
    def construct(self):
        setup(self)
        self.add(card(LOW, TURN_OVER), mirror())
        self.wait(0.1)


class HeroS04(m.ThreeDScene):
    def construct(self):
        setup(self)
        self.add(clear_sheet((-1.45, -3.5, 0.95)), mirror())
        self.wait(0.1)


class HeroS05(m.ThreeDScene):
    def construct(self):
        setup(self, phi=66, theta=-58, zoom=0.95, aim=(0.0, -0.2, 1.4))
        x, y = -0.4, -2.4
        self.add(figure(x, y, arm="forward"), figure(x, y, arm="forward", mirrored=True))
        self.add(arrow((x, y + 1.35, 0.92), (x, -0.12, 0.92), "#E0343A"), mirror(),
                 arrow((x, -y - 1.35, 0.92), (x, 0.16, 0.92), "#E0343A"))
        self.wait(0.1)


class HeroS06(m.ThreeDScene):
    def construct(self):
        setup(self, phi=60, aim=(0.0, -0.8, 1.4))
        # you, your reflection, and a real person who walked round and turned to face you
        self.add(figure(-1.9, -3.0), figure(-1.9, -3.0, mirrored=True), mirror(),
                 figure(1.45, -3.0, turn="towards", color="#7A5FD0"))
        self.wait(0.1)
