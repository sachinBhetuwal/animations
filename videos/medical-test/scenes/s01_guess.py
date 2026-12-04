"""S01, the guess (B01.1-B01.3): the opening the user approved (board/motion.py), as a build scene."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD / "board"), str(VD), str(VD.parents[1])]

import motion as S01
import kit.short as ks


class S01Guess(ks.Short3D):
    construct = S01.MotionPreview.construct
