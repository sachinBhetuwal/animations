"""S03 (B03.1–4): the shortcut drops in; you take it, and so does everyone."""

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
from common import film, ks  # sets the profile before manimgx is configured


class S03Shortcut(ks.Short3D):
    def construct(self) -> None:
        film(self, ('B03.1', 'B03.2', 'B03.3', 'B03.4'))
